using Microsoft.EntityFrameworkCore;
using t.Data;
using t.Infrastructure.Localization;
using t.Models.Entities;

namespace t.Infrastructure.Maintenance;

/// <summary>Ai đang thao tác trên yêu cầu sự cố. System = AI điều phối / tác vụ nền.</summary>
public enum WorkflowActor
{
    Resident,
    Technician,
    Manager,
    System
}

/// <summary>
/// Nơi duy nhất đổi trạng thái yêu cầu sự cố. Mọi màn hình (quản lý, kỹ thuật viên, cư dân, AI điều phối)
/// đều đi qua đây nên quy tắc nghiệp vụ, mốc thời gian, hạn SLA và lịch sử luôn nhất quán.
/// </summary>
public class MaintenanceWorkflow
{
    // Bảng chuyển trạng thái (BR-SC-03): (từ, sang) → ai được làm.
    private static readonly Dictionary<(MaintenanceStatus From, MaintenanceStatus To), WorkflowActor[]> Rules = new()
    {
        [(MaintenanceStatus.Open, MaintenanceStatus.Acknowledged)] = new[] { WorkflowActor.Manager, WorkflowActor.System },
        [(MaintenanceStatus.Open, MaintenanceStatus.Rejected)] = new[] { WorkflowActor.Manager },
        [(MaintenanceStatus.Open, MaintenanceStatus.Cancelled)] = new[] { WorkflowActor.Resident, WorkflowActor.Manager },
        [(MaintenanceStatus.Acknowledged, MaintenanceStatus.InProgress)] = new[] { WorkflowActor.Technician, WorkflowActor.Manager },
        [(MaintenanceStatus.Acknowledged, MaintenanceStatus.Rejected)] = new[] { WorkflowActor.Manager },
        [(MaintenanceStatus.Acknowledged, MaintenanceStatus.Cancelled)] = new[] { WorkflowActor.Resident, WorkflowActor.Manager },
        [(MaintenanceStatus.InProgress, MaintenanceStatus.OnHold)] = new[] { WorkflowActor.Technician, WorkflowActor.Manager },
        [(MaintenanceStatus.InProgress, MaintenanceStatus.Resolved)] = new[] { WorkflowActor.Technician, WorkflowActor.Manager },
        [(MaintenanceStatus.OnHold, MaintenanceStatus.InProgress)] = new[] { WorkflowActor.Technician, WorkflowActor.Manager },
        [(MaintenanceStatus.Resolved, MaintenanceStatus.Closed)] = new[] { WorkflowActor.Resident, WorkflowActor.Manager, WorkflowActor.System },
        [(MaintenanceStatus.Resolved, MaintenanceStatus.InProgress)] = new[] { WorkflowActor.Resident, WorkflowActor.Manager },
    };

    // Chuyển trạng thái nào bắt buộc ghi lý do / kết quả.
    private static readonly HashSet<(MaintenanceStatus, MaintenanceStatus)> NoteRequired = new()
    {
        (MaintenanceStatus.Open, MaintenanceStatus.Rejected),
        (MaintenanceStatus.Acknowledged, MaintenanceStatus.Rejected),
        (MaintenanceStatus.InProgress, MaintenanceStatus.OnHold),
        (MaintenanceStatus.Resolved, MaintenanceStatus.InProgress),
    };

    /// <summary>Số ngày chờ cư dân xác nhận sau khi đã xử lý; quá hạn thì hệ thống tự đóng (BR-SC-15).</summary>
    public const int ConfirmDays = 3;

    /// <summary>Ghi chú lịch sử khi cư dân trả lời câu hỏi của Ban quản lý.</summary>
    public const string AddInfoNote = "Cư dân bổ sung thông tin";

    /// <summary>Đầu ghi chú của dòng lịch sử giao việc; báo cáo KPI nhận ra lần giao (lại) bằng chuỗi này.</summary>
    public const string AssignNotePrefix = "Giao cho ";

    // Khớp độ dài cột LichSuYeuCau.GhiChu và YeuCauBaoTri.KetQuaXuLy.
    private const int MaxNote = 1000, MaxResolution = 2000;

    private readonly AppDbContext _db;

    private readonly TimeProvider _clock;
    public MaintenanceWorkflow(AppDbContext db, TimeProvider? clock = null)
    {
        _db = db;
        _clock = clock ?? TimeProvider.System;
    }

    /// <summary>Các trạng thái kế tiếp mà người này được chuyển sang (để hiện nút trên giao diện).</summary>
    public static IReadOnlyList<MaintenanceStatus> NextStatuses(MaintenanceRequest r, WorkflowActor actor, string? userId) =>
        Rules.Where(kv => kv.Key.From == r.Status && Check(r, kv.Key.To, actor, userId, "x", "x") == null)
             .Select(kv => kv.Key.To).ToList();

    /// <summary>Lý do không được chuyển, hoặc null nếu hợp lệ. Không đụng DB nên dùng được trong unit test.</summary>
    public static string? Check(MaintenanceRequest r, MaintenanceStatus to, WorkflowActor actor, string? userId,
        string? note, string? resolutionNote)
    {
        if (!Rules.TryGetValue((r.Status, to), out var allowed))
            return $"Không thể chuyển từ \"{r.Status.Vi()}\" sang \"{to.Vi()}\".";
        if (!allowed.Contains(actor))
            return $"Bạn không có quyền chuyển yêu cầu sang \"{to.Vi()}\".";
        // BR-SC-04: kỹ thuật viên chỉ thao tác trên việc được giao cho mình.
        if (actor == WorkflowActor.Technician && (userId == null || r.AssignedToId != userId))
            return "Yêu cầu này không được giao cho bạn.";
        if (to == MaintenanceStatus.OnHold && r.Priority == MaintenancePriority.Urgent)
            return "Không tạm dừng yêu cầu khẩn cấp. Hãy báo ban quản lý để tiếp tục xử lý.";
        if (to == MaintenanceStatus.InProgress && r.AssignedToId == null)
            return "Phải giao cho kỹ thuật viên trước khi bắt đầu xử lý.";
        // BR-SC-06: hoàn tất phải có kết quả xử lý.
        if (to == MaintenanceStatus.Resolved && string.IsNullOrWhiteSpace(resolutionNote ?? r.ResolutionNote))
            return "Phải ghi kết quả xử lý trước khi hoàn tất.";
        if (NoteRequired.Contains((r.Status, to)) && string.IsNullOrWhiteSpace(note))
            return "Phải ghi lý do.";
        if (note?.Trim().Length > MaxNote)
            return $"Ghi chú dài quá {MaxNote} ký tự.";
        if (resolutionNote?.Trim().Length > MaxResolution)
            return $"Kết quả xử lý dài quá {MaxResolution} ký tự.";
        return null;
    }

    /// <summary>
    /// Đổi trạng thái: kiểm tra quy tắc, cập nhật mốc thời gian và hạn SLA, ghi lịch sử, lưu DB.
    /// Trả về lỗi nghiệp vụ (null = thành công).
    /// </summary>
    public async Task<string?> TransitionAsync(MaintenanceRequest r, MaintenanceStatus to, WorkflowActor actor,
        string? userId, string? note = null, string? resolutionNote = null, CancellationToken ct = default)
    {
        var error = Check(r, to, actor, userId, note, resolutionNote);
        if (error != null) return error;

        var now = _clock.GetUtcNow().UtcDateTime;
        var from = r.Status;

        // Tạm dừng không tính vào hạn: khi chạy lại thì dời hạn thêm đúng khoảng đã dừng.
        if (from == MaintenanceStatus.OnHold && r.DueAt != null)
        {
            var pausedAt = await _db.MaintenanceRequests.Where(x => x.Id == r.Id).Select(PauseStartedAt).FirstOrDefaultAsync(ct);
            if (pausedAt == null || pausedAt.Value > now)
                return "Thiếu hoặc sai thời điểm tạm dừng. Kiểm tra lịch sử trước khi tiếp tục.";
            r.DueAt = r.DueAt.Value + (now - pausedAt.Value);
        }

        switch (to)
        {
            // Mốc tiếp nhận / giải quyết / đóng là dòng lịch sử ghi bên dưới (không lưu cột riêng).
            case MaintenanceStatus.Resolved:
                if (!string.IsNullOrWhiteSpace(resolutionNote)) r.ResolutionNote = resolutionNote.Trim();
                break;
            case MaintenanceStatus.Rejected:
                r.ResolutionNote = "Từ chối: " + note!.Trim();
                break;
        }

        if (actor == WorkflowActor.Resident && to == MaintenanceStatus.Closed && r.Rating is >= 1 and <= 5)
            r.Decisions.Add(new MaintenanceDecision
            {
                Kind = MaintenanceDecisionKind.ResidentFeedback, ActorId = userId,
                Detail = $"Cư dân xác nhận hoàn tất, đánh giá {r.Rating}/5. {r.RatingComment}"
            });
        r.Status = to;
        if (to != MaintenanceStatus.Open) r.AiPending = false;
        AddHistory(r, to, userId, note, now);
        return await SaveOrConflictAsync(ct);
    }

    public const string ConflictMessage = "Yêu cầu vừa được người khác cập nhật. Tải lại trang để xem trạng thái mới rồi thao tác lại.";

    /// <summary>
    /// Lưu; nếu người khác vừa sửa cùng yêu cầu (xmin đã đổi) hoặc trigger CSDL chặn chuyển trạng thái
    /// thì không lưu gì (cả trạng thái lẫn lịch sử nằm chung một giao dịch) và trả thông báo thay vì lỗi 500.
    /// </summary>
    private async Task<string?> SaveOrConflictAsync(CancellationToken ct)
    {
        try
        {
            await _db.SaveChangesAsync(ct);
            return null;
        }
        catch (DbUpdateException ex) when (ex is DbUpdateConcurrencyException
                                           || ex.InnerException is Npgsql.PostgresException { SqlState: "P0001" })
        {
            _db.ChangeTracker.Clear();
            return ConflictMessage;
        }
    }

    /// <summary>
    /// Giao (hoặc giao lại) cho kỹ thuật viên. Yêu cầu mới gửi chuyển sang "Đã tiếp nhận".
    /// AI điều phối (System) chỉ được giao yêu cầu còn ở trạng thái mới gửi.
    /// </summary>
    public async Task<string?> AssignAsync(MaintenanceRequest r, AppUser assignee, WorkflowActor actor, string? userId,
        string? note = null, CancellationToken ct = default, MaintenanceDecision? decision = null)
    {
        if (actor is not (WorkflowActor.Manager or WorkflowActor.System))
            return "Chỉ quản lý mới được giao việc.";
        if (!MaintenanceRequest.ActiveStatuses.Contains(r.Status))
            return $"Không thể giao việc khi yêu cầu đang ở trạng thái {r.Status.Vi()}.";
        if (actor == WorkflowActor.System && r.Status != MaintenanceStatus.Open)
            return "Hệ thống chỉ tự giao yêu cầu mới gửi.";

        var text = AssignNotePrefix + assignee.FullName + (string.IsNullOrWhiteSpace(note) ? "" : ": " + note.Trim());
        if (text.Length > MaxNote) return $"Ghi chú giao việc dài quá {MaxNote} ký tự.";
        r.Decisions.Add(decision ?? new MaintenanceDecision
        {
            Kind = actor == WorkflowActor.System ? MaintenanceDecisionKind.AutoDispatch : MaintenanceDecisionKind.ManualDispatch,
            ActorId = userId, Detail = $"Giao cho {assignee.FullName}. {note}",
            FinalCategory = r.Category, FinalPriority = r.Priority
        });
        r.AiPending = false;
        r.AssignedToId = assignee.Id;
        if (r.Status == MaintenanceStatus.Open)
            return await TransitionAsync(r, MaintenanceStatus.Acknowledged, actor, userId, text, ct: ct);

        AddHistory(r, r.Status, userId, text);
        return await SaveOrConflictAsync(ct);
    }

    /// <summary>Lưu phần cư dân bổ sung (đã gộp vào yêu cầu) kèm một dòng lịch sử; hạn tính lại vì mức ưu tiên có thể đổi.</summary>
    public async Task<string?> SaveAddedInfoAsync(MaintenanceRequest r, string? userId, CancellationToken ct = default)
    {
        if (r.DueAt == null || _db.Entry(r).Property(x => x.Priority).OriginalValue != r.Priority)
            await RecalculateDueAsync(r, ct);
        AddHistory(r, r.Status, userId, AddInfoNote);
        return await SaveOrConflictAsync(ct);
    }

    /// <summary>Gắn hạn SLA và ghi lịch sử "tạo yêu cầu". Gọi trước lần SaveChanges đầu tiên của yêu cầu mới.</summary>
    public async Task InitializeNewAsync(MaintenanceRequest r, string? userId, CancellationToken ct = default)
    {
        await RecalculateDueAsync(r, ct);
        r.History.Add(new MaintenanceStatusChange
        {
            ToStatus = r.Status, ChangedById = userId, ChangedAt = r.ReportedAt, Note = "Tạo yêu cầu"
        });
    }

    /// <summary>Quản lý đổi loại / mức ưu tiên; hạn tính lại theo mức mới (giữ phần đã được dời do tạm dừng).</summary>
    public async Task<string?> ReclassifyAsync(MaintenanceRequest r, MaintenanceCategory category, MaintenancePriority priority,
        CancellationToken ct = default, MaintenanceDecision? decision = null, string? actorId = null, string? reason = null, bool verified = false)
    {
        if (!MaintenanceRequest.ActiveStatuses.Contains(r.Status))
            return $"Yêu cầu đang ở trạng thái {r.Status.Vi()}, không phân loại lại được.";
        if (reason?.Trim().Length > 500) return "Lý do không được vượt quá 500 ký tự.";
        if (!Enum.IsDefined(category) || !Enum.IsDefined(priority)) return "Loại hoặc mức ưu tiên không hợp lệ.";
        var lower = priority < r.Priority;
        if (lower && (decision != null || string.IsNullOrWhiteSpace(actorId) || !verified || string.IsNullOrWhiteSpace(reason)))
            return "Chỉ ban quản lý được hạ mức ưu tiên sau khi xác minh và ghi lý do.";
        if (priority == MaintenancePriority.Urgent && r.Status == MaintenanceStatus.OnHold && r.AssignedToId == null)
            return "Giao người xử lý trước khi tiếp tục yêu cầu đang tạm dừng.";
        r.Decisions.Add(decision ?? new MaintenanceDecision
        {
            Kind = MaintenanceDecisionKind.ManagerCorrection, ActorId = actorId,
            BeforeCategory = r.Category, BeforePriority = r.Priority, FinalCategory = category, FinalPriority = priority,
            Detail = (lower ? "Ban quản lý đã xác minh trước khi hạ mức. " : "Quản lý xác nhận hoặc điều chỉnh phân loại. ") + (string.IsNullOrWhiteSpace(reason) ? "" : reason.Trim())
        });
        if (decision?.Kind != MaintenanceDecisionKind.AiTriage) r.AiPending = false;
        // Even a no-op classification must check the request row version before appending evidence.
        _db.Entry(r).Property(x => x.AiPending).IsModified = true;
        var changed = r.Priority != priority;
        r.Category = category;
        r.Priority = priority;
        if (changed) await RecalculateDueAsync(r, ct);
        if (priority == MaintenancePriority.Urgent && r.Status == MaintenanceStatus.OnHold)
            return await TransitionAsync(r, MaintenanceStatus.InProgress, WorkflowActor.Manager,
                actorId, "Tiếp tục ngay khi nâng lên Khẩn cấp.", ct: ct);
        return await SaveOrConflictAsync(ct);
    }

    /// <summary>
    /// Hạn hoàn tất = lúc báo + thời hạn của mức ưu tiên + thời gian đã tạm dừng. Gọi lại khi mức ưu tiên đổi:
    /// giữ tổng thời gian các lần tạm dừng đã kết thúc.
    /// </summary>
    public async Task RecalculateDueAsync(MaintenanceRequest r, CancellationToken ct = default)
    {
        var sla = await _db.SlaPolicies.FindAsync(new object[] { r.Priority }, ct);
        var paused = TimeSpan.Zero;
        var entry = _db.Entry(r);
        if (entry.State is not (EntityState.Added or EntityState.Detached) && r.DueAt != null)
        {
            // Chính sách SLA có thể đổi. Đếm các khoảng đã đóng trong lịch sử,
            // không đếm giao lại việc hoặc nhắc việc trong cùng lần dừng.
            var events = await _db.MaintenanceStatusChanges.AsNoTracking()
                .Where(h => h.MaintenanceRequestId == r.Id).OrderBy(h => h.ChangedAt).ThenBy(h => h.Id)
                .Select(h => new { h.ToStatus, h.ChangedAt }).ToListAsync(ct);
            DateTime? start = null;
            foreach (var h in events)
            {
                if (h.ToStatus == MaintenanceStatus.OnHold) start ??= h.ChangedAt;
                else if (start.HasValue)
                {
                    paused += h.ChangedAt - start.Value;
                    start = null;
                }
            }
            if (events.Count == 0)
            {
                // Tương thích với hồ sơ cũ không có lịch sử.
                var oldPriority = entry.Property(x => x.Priority).OriginalValue;
                var oldSla = await _db.SlaPolicies.FindAsync(new object[] { oldPriority }, ct);
                if (oldSla != null)
                    paused = r.DueAt.Value - r.ReportedAt.AddMinutes(oldSla.ResolveMinutes);
                if (paused < TimeSpan.Zero) paused = TimeSpan.Zero;
            }
        }
        r.DueAt = sla == null ? null : r.ReportedAt.AddMinutes(sla.ResolveMinutes) + paused;
    }

    /// <summary>
    /// Ô tải ảnh trên form trả về danh sách URL cách nhau dấu phẩy; mỗi URL thành một dòng AnhSuCo.
    /// Chỉ nhận ảnh đã tải lên hệ thống (/uploads/...) hoặc liên kết http(s): URL được in vào thẻ &lt;a href&gt;
    /// trên trang quản lý, nhận "javascript:" là để cư dân chạy mã trong phiên của quản lý.
    /// </summary>
    public static IEnumerable<MaintenancePhoto> PhotosFrom(string? urls, MaintenancePhotoStage stage, string? userId) =>
        (urls ?? "").Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries)
            .Where(u => u.Length <= 500 && IsSafePhotoUrl(u))
            .Distinct()
            .Select(u => new MaintenancePhoto { Url = u, Stage = stage });

    private static bool IsSafePhotoUrl(string u) =>
        (u.StartsWith("/uploads/", StringComparison.Ordinal) && !u.Contains("..") && !u.Contains('\\'))
        || (Uri.TryCreate(u, UriKind.Absolute, out var abs) && (abs.Scheme == Uri.UriSchemeHttps || abs.Scheme == Uri.UriSchemeHttp));

    /// <summary>
    /// Lúc bắt đầu lần tạm dừng hiện tại: dòng "Tạm dừng" sớm nhất sau dòng cuối cùng không phải tạm dừng.
    /// Không lấy dòng "Tạm dừng" mới nhất vì giao lại thợ, cảnh báo quá hạn trong lúc dừng cũng ghi dòng cùng trạng thái.
    /// </summary>
    public static readonly System.Linq.Expressions.Expression<Func<MaintenanceRequest, DateTime?>> PauseStartedAt =
        r => r.History
            .Where(h => h.ToStatus == MaintenanceStatus.OnHold
                        && h.ChangedAt > (r.History.Where(p => p.ToStatus != MaintenanceStatus.OnHold).Max(p => (DateTime?)p.ChangedAt) ?? DateTime.MinValue))
            .Min(h => (DateTime?)h.ChangedAt);

    /// <summary>Lúc bắt đầu tạm dừng của các yêu cầu đang tạm dừng trong <paramref name="requests"/>, theo Id.</summary>
    public static async Task<Dictionary<int, DateTime?>> PauseStartsAsync(IQueryable<MaintenanceRequest> requests, CancellationToken ct = default)
    {
        var onHold = requests.Where(r => r.Status == MaintenanceStatus.OnHold).OrderBy(r => r.Id);
        // Đọc mã phiếu và mốc dừng trong cùng truy vấn để không ghép lệch hai danh sách.
        return await onHold.Select(r => new
        {
            r.Id,
            Start = r.History.Where(h => h.ToStatus == MaintenanceStatus.OnHold &&
                h.ChangedAt > (r.History.Where(p => p.ToStatus != MaintenanceStatus.OnHold)
                    .Max(p => (DateTime?)p.ChangedAt) ?? DateTime.MinValue)).Min(h => (DateTime?)h.ChangedAt)
        }).ToDictionaryAsync(x => x.Id, x => x.Start, ct);
    }

    /// <summary>Cùng quy tắc với <see cref="IsOverdue"/> cho dữ liệu đã đọc vào bộ nhớ.</summary>
    public static bool PausedBeforeDue(MaintenanceStatus status, DateTime? pausedAt, DateTime? dueAt) =>
        status == MaintenanceStatus.OnHold && pausedAt != null && pausedAt <= dueAt;

    /// <summary>
    /// Đang mở và đã quá hạn hoàn tất (dùng trong truy vấn). Đang tạm dừng thì hạn chưa chạy: chỉ tính quá hạn khi
    /// đã quá hạn từ trước lúc dừng (không còn dòng tạm dừng nào của lần dừng này nằm trước hạn).
    /// </summary>
    public static System.Linq.Expressions.Expression<Func<MaintenanceRequest, bool>> IsOverdue(DateTime now) =>
        r => r.DueAt != null && r.DueAt < now &&
             (r.Status == MaintenanceStatus.Open || r.Status == MaintenanceStatus.Acknowledged ||
              r.Status == MaintenanceStatus.InProgress ||
              (r.Status == MaintenanceStatus.OnHold && !r.History.Any(h => h.ToStatus == MaintenanceStatus.OnHold
                  && h.ChangedAt <= r.DueAt
                  && h.ChangedAt > (r.History.Where(p => p.ToStatus != MaintenanceStatus.OnHold).Max(p => (DateTime?)p.ChangedAt) ?? DateTime.MinValue))));

    // Chỉ gọi khi đã nạp History. Dùng cùng biểu thức với bộ lọc và cảnh báo.
    private static readonly Func<MaintenanceRequest,DateTime?> CurrentPause = PauseStartedAt.Compile();
    public static bool OverdueWithHistory(MaintenanceRequest r, DateTime now) =>
        MaintenanceRequest.ActiveStatuses.Contains(r.Status) && r.DueAt < now &&
        !(r.Status == MaintenanceStatus.OnHold && PausedBeforeDue(r.Status, CurrentPause(r), r.DueAt));

    private void AddHistory(MaintenanceRequest r, MaintenanceStatus to, string? userId, string? note, DateTime? changedAt = null) =>
        _db.MaintenanceStatusChanges.Add(new MaintenanceStatusChange
        {
            MaintenanceRequestId = r.Id, MaintenanceRequest = r, ToStatus = to,
            ChangedById = userId, ChangedAt = changedAt ?? _clock.GetUtcNow().UtcDateTime, Note = string.IsNullOrWhiteSpace(note) ? null : note.Trim()
        });
}
