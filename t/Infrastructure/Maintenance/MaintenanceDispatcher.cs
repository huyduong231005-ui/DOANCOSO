using System.Net;
using Microsoft.EntityFrameworkCore;
using t.Data;
using t.Infrastructure.Ai;
using t.Infrastructure.Email;
using t.Infrastructure.Localization;
using t.Models.Entities;

namespace t.Infrastructure.Maintenance;

/// <summary>
/// Sau khi yêu cầu sự cố được lưu: chọn thợ theo loại sự cố, gán, rồi gửi cho mỗi vai trò đúng loại thư của mình.
/// <list type="bullet">
/// <item>Thợ: thư giao việc khi được giao, thư khi việc đã báo xong bị mở lại.</item>
/// <item>Cư dân: thư khi cần họ trả lời (mô tả mơ hồ) hoặc khi có kết quả (đã xử lý, từ chối).</item>
/// <item>Quản lý: thư khi cần ra tay (không có thợ phù hợp, mô tả mơ hồ) hoặc cần theo dõi (khẩn cấp, AI nghi nguy hiểm, cư dân báo chưa khắc phục).</item>
/// <item>Quản trị viên: thư về hệ thống (mô hình AI không phản hồi), và nhận thay khi chưa có quản lý nào.</item>
/// </list>
/// Mọi lỗi chỉ ghi log: yêu cầu của cư dân đã lưu, không được hỏng vì email.
/// </summary>
public class MaintenanceDispatcher
{
    /// <summary>Ghi chú lịch sử khi hệ thống tự giao việc.</summary>
    public const string AutoAssignNote = "Hệ thống điều phối theo loại sự cố";

    // ponytail: mô hình chỉ có một loại "structural" nên tách thợ mộc / nhôm kính bằng từ khóa.
    // Sai khi mô tả không dấu dùng "kinh" theo nghĩa khác ("kinh khung"); muốn chắc thì thêm
    // loại riêng vào prompt và train lại.
    private static readonly string[] GlassWords = { "kinh", "nhom", "cua-so", "cua-lua" };

    // ponytail: chặn bằng biến tĩnh để Ollama tắt lâu không sinh một thư cho mỗi sự cố.
    // Mất khi app khởi động lại; cần bền hơn thì lưu thời điểm vào DB.
    private static readonly TimeSpan AiAlertInterval = TimeSpan.FromMinutes(30);
    private static DateTime _lastAiAlertUtc = DateTime.MinValue;

    private readonly AppDbContext _db;
    private readonly IEmailSender _email;
    private readonly ILogger<MaintenanceDispatcher> _log;
    private readonly MaintenanceWorkflow _workflow;

    public MaintenanceDispatcher(AppDbContext db, IEmailSender email, ILogger<MaintenanceDispatcher> log)
    {
        _db = db;
        _email = email;
        _log = log;
        _workflow = new MaintenanceWorkflow(db);
    }

    /// <summary>Role của thợ xử lý loại sự cố này. Null = không có thợ chuyên trách, quản lý xử lý.</summary>
    public static string? RoleFor(MaintenanceCategory category, string description) => category switch
    {
        MaintenanceCategory.Electrical => SeedData.RoleElectrician,
        MaintenanceCategory.Plumbing => SeedData.RolePlumber,
        MaintenanceCategory.Appliance => SeedData.RoleAcTechnician,
        MaintenanceCategory.Structural => IsGlassWork(description) ? SeedData.RoleGlazier : SeedData.RoleCarpenter,
        _ => null,
    };

    /// <summary>
    /// Nhóm nên tiếp nhận một sự cố không có thợ chuyên trách, để gợi ý cho quản lý. Loại vệ sinh, côn trùng,
    /// mạng có nhóm cố định; loại "Khác" lấy theo mô hình. Null khi không có gợi ý.
    /// </summary>
    public static string? SuggestedHandler(MaintenanceCategory category, MaintenanceTriage? triage) => category switch
    {
        MaintenanceCategory.Cleaning => "Đội vệ sinh",
        MaintenanceCategory.Pest => "Đơn vị diệt côn trùng",
        MaintenanceCategory.Network => "Kỹ thuật mạng / nhà mạng",
        MaintenanceCategory.Other => triage?.Handler switch
        {
            "security" => "Bảo vệ",
            "building_engineering" => "Kỹ thuật toà nhà",
            "accounting" => "Kế toán",
            "cleaning_team" => "Đội vệ sinh",
            "pest_control" => "Đơn vị diệt côn trùng",
            "network_provider" => "Kỹ thuật mạng / nhà mạng",
            "management" => "Ban quản lý tự xử lý",
            _ => null,
        },
        _ => null,
    };

    /// <param name="aiUnavailable">Mô hình được bật nhưng không trả kết quả dùng được cho yêu cầu này.</param>
    public async Task DispatchAsync(MaintenanceRequest req, MaintenanceTriage? triage,
        bool aiUnavailable = false, CancellationToken ct = default)
    {
        try
        {
            // Mô tả mơ hồ thì loại do mô hình đoán không đáng tin: để quản lý hỏi lại trước khi giao thợ.
            // Riêng gas, người mắc kẹt: không hỏi lại, không giao thợ, quản lý phải điều người ngay.
            var hazard = HazardRules.DetectReport(req.Title, req.Description);
            var isVague = req.Priority != MaintenancePriority.Urgent && triage?.FollowUpQuestion != null && !HazardRules.NeedsManager(hazard);
            var role = isVague || HazardRules.NeedsManager(hazard) ? null : RoleFor(req.Category, req.Description);
            var staff = role == null ? new List<AppUser>() : await UsersInRoleAsync(role, ct);
            var ranked = await MaintenanceDispatchScoring.ForRequestAsync(_db, req, staff, ct);
            var selected = ranked.FirstOrDefault(c => c.Eligible);
            var assignee = selected == null ? null : staff.First(s => s.Id == selected.UserId);
            var rankingText = string.Join("\n", ranked.Select(c => $"{c.Name}: {(c.Eligible ? c.Score + " điểm" : "Không phù hợp")} — {c.Reason}"));
            // Lý do chọn (hoặc không chọn) thợ là phần cuối của lần phân loại vừa ghi.
            if (req.Triages.LastOrDefault() is { } record)
                record.Detail += "\nĐiều phối: " + (assignee != null ? $"Chọn {assignee.FullName}, {VietnameseLabels.RoleVi(role!).ToLowerInvariant()}."
                    : isVague ? "Chờ cư dân bổ sung thông tin."
                    : HazardRules.NeedsManager(hazard) ? "Chuyển quản lý do quy tắc nguy hiểm."
                    : "Không có kỹ thuật viên phù hợp; chuyển quản lý.")
                    + (rankingText == "" ? "" : "\n" + rankingText);
            if (assignee != null)
            {
                // Giao qua workflow để có mốc tiếp nhận và dòng lịch sử "hệ thống điều phối" (đo được tỉ lệ việc tự giao được giữ nguyên).
                var error = await _workflow.AssignAsync(req, assignee, WorkflowActor.System, null, AutoAssignNote, ct);
                if (error != null)
                {
                    _log.LogWarning("Auto-assign skipped for {RequestNumber}: {Error}", req.RequestNumber, error);
                    // Another actor may have claimed this request. Do not send stale notifications.
                    return;
                }
            }
            else
            {
                // No assignment; persist the reason and finish the durable pending state.
                req.AiPending = false;
                await _db.SaveChangesAsync(ct);
            }

            // Đọc DB xong hết rồi mới gửi: DbContext không dùng song song được.
            await _db.Entry(req).Reference(r => r.Apartment).LoadAsync(ct);
            await _db.Entry(req).Reference(r => r.CommonBuilding).LoadAsync(ct);
            await _db.Entry(req).Reference(r => r.Reporter).LoadAsync(ct);
            var admins = await UsersInRoleAsync(SeedData.RoleAdmin, ct);
            var managers = await UsersInRoleAsync(SeedData.RoleManager, ct);
            if (managers.Count == 0) managers = admins;

            var isUrgent = req.Priority == MaintenancePriority.Urgent;
            var tag = isUrgent ? "KHẨN CẤP - " : "";
            var label = $"{req.RequestNumber}: {req.Title.ReplaceLineEndings(" ")}";
            var details = BuildDetails(req, triage);
            var sends = new List<Task>();

            if (assignee != null)
                sends.Add(SendSafeAsync(new[] { assignee }, $"[Luxe Haven] {tag}Giao việc {label}",
                    "<p>Anh/chị được giao xử lý sự cố sau.</p>" + details, req.RequestNumber, ct));

            if (isVague && req.Reporter != null)
                sends.Add(SendSafeAsync(new[] { req.Reporter }, $"[Luxe Haven] Cần bổ sung thông tin {label}",
                    $"<p>Ban quản lý cần thêm thông tin để xử lý: <em>{E(triage!.FollowUpQuestion)}</em></p>" +
                    "<p>Vui lòng mở yêu cầu trên cổng cư dân và trả lời.</p>", req.RequestNumber, ct));

            var managerMail = ManagerMail(assignee, isVague, isUrgent, triage,
                HazardRules.Handler(hazard) ?? SuggestedHandler(req.Category, triage));
            if (managerMail != null)
                sends.Add(SendSafeAsync(managers, $"[Luxe Haven] {tag}{managerMail.Value.Subject} {label}",
                    managerMail.Value.Lead + details, req.RequestNumber, ct));

            if (aiUnavailable && DateTime.UtcNow - _lastAiAlertUtc >= AiAlertInterval)
            {
                _lastAiAlertUtc = DateTime.UtcNow;
                sends.Add(SendSafeAsync(admins, "[Luxe Haven] Mô hình phân loại sự cố không phản hồi",
                    $"<p>Yêu cầu <strong>{E(req.RequestNumber)}</strong> được lưu theo lựa chọn của cư dân vì mô hình AI không trả kết quả.</p>" +
                    "<p>Cần kiểm tra Ollama có đang chạy và mô hình trong cấu hình <code>Ollama:Model</code> đã được nạp.</p>" +
                    $"<p>Trong {AiAlertInterval.TotalMinutes:0} phút tới sẽ không gửi thêm thư này.</p>",
                    req.RequestNumber, ct));
            }

            // Gửi song song: mỗi lần kết nối SMTP mất vài giây, gửi lần lượt làm cư dân chờ lâu.
            await Task.WhenAll(sends);
        }
        catch (Exception ex)
        {
            _log.LogError(ex, "Maintenance dispatch failed for {RequestNumber}", req.RequestNumber);
        }
    }

    /// <summary>Thư giao việc khi quản lý giao (hoặc giao lại) bằng tay: thợ nhận cùng thư như khi hệ thống tự giao.</summary>
    public async Task NotifyAssigneeAsync(MaintenanceRequest req, AppUser assignee, CancellationToken ct = default)
    {
        try
        {
            await _db.Entry(req).Reference(r => r.Apartment).LoadAsync(ct);
            await _db.Entry(req).Reference(r => r.CommonBuilding).LoadAsync(ct);
            await _db.Entry(req).Reference(r => r.Reporter).LoadAsync(ct);
            await LoadSafetyCheckAsync(req, ct);
            var tag = req.Priority == MaintenancePriority.Urgent ? "KHẨN CẤP - " : "";
            await SendSafeAsync(new[] { assignee }, $"[Luxe Haven] {tag}Giao việc {req.RequestNumber}: {req.Title.ReplaceLineEndings(" ")}",
                "<p>Anh/chị được giao xử lý sự cố sau.</p>" + BuildDetails(req, null), req.RequestNumber, ct);
        }
        catch (Exception ex)
        {
            _log.LogError(ex, "Assign mail failed for {RequestNumber}", req.RequestNumber);
        }
    }

    /// <summary>
    /// Thư báo kết quả cho người báo: đã xử lý (cần xác nhận) hoặc bị từ chối. Trạng thái khác không gửi,
    /// nên gọi được sau mọi lần chuyển trạng thái.
    /// </summary>
    public async Task NotifyReporterAsync(MaintenanceRequest req, CancellationToken ct = default)
    {
        var mail = req.Status switch
        {
            MaintenanceStatus.Resolved => ((string, string)?)("Đã xử lý",
                $"<p>Sự cố đã được xử lý. Vui lòng xác nhận hoặc báo chưa khắc phục trên cổng cư dân trong " +
                $"{MaintenanceWorkflow.ConfirmDays} ngày; quá hạn này yêu cầu tự đóng.</p>"),
            MaintenanceStatus.Rejected => ("Từ chối", "<p>Ban quản lý không tiếp nhận yêu cầu này.</p>"),
            _ => null,
        };
        if (mail == null) return;
        try
        {
            await _db.Entry(req).Reference(r => r.Reporter).LoadAsync(ct);
            if (req.Reporter == null) return;
            await SendSafeAsync(new[] { req.Reporter },
                $"[Luxe Haven] {mail.Value.Item1} {req.RequestNumber}: {req.Title.ReplaceLineEndings(" ")}",
                mail.Value.Item2 + $"<p style=\"white-space:pre-wrap\">{E(req.ResolutionNote)}</p>", req.RequestNumber, ct);
        }
        catch (Exception ex)
        {
            _log.LogError(ex, "Reporter mail failed for {RequestNumber}", req.RequestNumber);
        }
    }

    /// <summary>Thư khi việc đã báo xong bị mở lại: thợ phụ trách phải quay lại; cư dân báo thì quản lý cũng nhận.</summary>
    public async Task NotifyReopenedAsync(MaintenanceRequest req, string? reason, bool byManager, CancellationToken ct = default)
    {
        try
        {
            await _db.Entry(req).Reference(r => r.Apartment).LoadAsync(ct);
            await _db.Entry(req).Reference(r => r.CommonBuilding).LoadAsync(ct);
            await _db.Entry(req).Reference(r => r.Reporter).LoadAsync(ct);
            await _db.Entry(req).Reference(r => r.AssignedTo).LoadAsync(ct);
            await LoadSafetyCheckAsync(req, ct);
            var to = new List<AppUser>();
            if (req.AssignedTo is { } assignee && !(assignee.LockoutEnd > DateTimeOffset.UtcNow)) to.Add(assignee);
            if (!byManager)
            {
                var managers = await UsersInRoleAsync(SeedData.RoleManager, ct);
                to.AddRange(managers.Count > 0 ? managers : await UsersInRoleAsync(SeedData.RoleAdmin, ct));
            }
            var tag = req.Priority == MaintenancePriority.Urgent ? "KHẨN CẤP - " : "";
            await SendSafeAsync(to, $"[Luxe Haven] {tag}Chưa khắc phục {req.RequestNumber}: {req.Title.ReplaceLineEndings(" ")}",
                $"<p>{(byManager ? "Ban quản lý" : "Cư dân")} báo sự cố chưa được khắc phục. Yêu cầu đã trở lại trạng thái Đang xử lý.</p>" +
                $"<p style=\"white-space:pre-wrap\">Lý do: {E(reason)}</p>" + BuildDetails(req, null), req.RequestNumber, ct);
        }
        catch (Exception ex)
        {
            _log.LogError(ex, "Reopen mail failed for {RequestNumber}", req.RequestNumber);
        }
    }

    /// <summary>Thư cho quản lý, hoặc null khi sự cố thường đã giao được thợ và AI không nghi nguy hiểm (quản lý xem trên trang Bảo trì).</summary>
    private static (string Subject, string Lead)? ManagerMail(AppUser? assignee, bool isVague, bool isUrgent,
        MaintenanceTriage? triage, string? suggestedHandler)
    {
        if (assignee != null)
            return isUrgent
                ? ("Cần theo dõi", $"<p>Sự cố khẩn cấp, đã giao cho <strong>{E(assignee.FullName)}</strong>. Cần quản lý theo dõi.</p>")
                : triage?.SuspectedDanger == true
                ? ("Cần kiểm tra an toàn", $"<p>Đã giao cho <strong>{E(assignee.FullName)}</strong>, mức ưu tiên giữ nguyên. Mở yêu cầu để xác nhận hoặc nâng lên Khẩn cấp.</p>")
                : null;
        return isVague
            ? ("Cần hỏi lại cư dân", $"<p>Mô tả chưa đủ rõ nên chưa giao thợ. Cần hỏi lại cư dân: <em>{E(triage!.FollowUpQuestion)}</em></p>")
            : ("Cần phân công", "<p>Chưa có thợ chuyên trách nhận sự cố này. Cần quản lý phân công.</p>" +
                (suggestedHandler == null ? "" : $"<p>Đề xuất chuyển cho: <strong>{E(suggestedHandler)}</strong></p>"));
    }

    /// <summary>Một thư cho cả nhóm người nhận (không phải mỗi người một thư).</summary>
    private async Task SendSafeAsync(IEnumerable<AppUser> to, string subject, string html, string requestNumber, CancellationToken ct)
    {
        var addresses = string.Join(", ", to.Select(u => u.Email).Where(e => !string.IsNullOrWhiteSpace(e)).Distinct());
        if (addresses.Length == 0) return;
        try { await _email.SendAsync(addresses, subject, html, ct); }
        catch (Exception ex) { _log.LogWarning(ex, "Could not email {To} about {RequestNumber}", addresses, requestNumber); }
    }

    private static bool IsGlassWork(string description)
    {
        var slug = "-" + Slugify.Make(description) + "-";
        return GlassWords.Any(w => slug.Contains("-" + w + "-"));
    }

    // Tài khoản đang bị khoá (thợ nghỉ việc…) không được giao việc, không nhận thư.
    private Task<List<AppUser>> UsersInRoleAsync(string role, CancellationToken ct)
    {
        var now = DateTimeOffset.UtcNow;
        return (from u in _db.Users
                join ur in _db.UserRoles on u.Id equals ur.UserId
                join r in _db.Roles on ur.RoleId equals r.Id
                where r.Name == role && (u.LockoutEnd == null || u.LockoutEnd < now)
                orderby u.Email
                select u).ToListAsync(ct);
    }

    private static string E(string? s) => WebUtility.HtmlEncode(s ?? "");

    /// <summary>Nạp những gì NeedsSafetyCheck cần, để thư của thợ có lưu ý khi AI nghi nguy hiểm.</summary>
    private async Task LoadSafetyCheckAsync(MaintenanceRequest req, CancellationToken ct)
    {
        await _db.Entry(req).Collection(r => r.Triages).LoadAsync(ct);
        await _db.Entry(req).Collection(r => r.History).LoadAsync(ct);
    }

    private static string BuildDetails(MaintenanceRequest req, MaintenanceTriage? triage)
    {
        var reporter = req.Reporter;
        var phone = reporter?.PhoneNumber;
        var danger = triage?.IsDangerous == true || HazardRules.DetectReport(req.Title, req.Description) != Hazard.None
            ? "<p><strong>Cảnh báo: sự cố có nguy cơ gây mất an toàn.</strong></p>"
            : triage?.SuspectedDanger == true || req.NeedsSafetyCheck ? "<p><strong>AI nghi có nguy cơ mất an toàn. Kiểm tra trước khi xử lý.</strong></p>" : "";
        return $@"
<p>Yêu cầu <strong>{E(req.RequestNumber)}</strong> · {E(req.Category.Vi())} · Ưu tiên: <strong>{E(req.Priority.Vi())}</strong></p>
{danger}
<p>Nơi xảy ra: <strong>{E(req.PlaceLabel)}</strong>{(req.CommonBuilding != null ? " · " + E(req.CommonBuilding.Name) : "")}<br/>
Người báo: {E(reporter?.FullName)} · {E(phone)}</p>
<p><strong>{E(req.Title)}</strong></p>
<p style=""white-space:pre-wrap"">{E(req.Description)}</p>
<p>— Luxe Haven</p>";
    }
}
