using Microsoft.AspNetCore.Identity;
using Microsoft.EntityFrameworkCore;
using t.Infrastructure.Maintenance;
using t.Models.Entities;

namespace t.Data;

/// <summary>
/// Sự cố đã xong trong khoảng ba tháng, để báo cáo thời hạn xử lý và gợi ý phòng ngừa có số liệu khi dùng thử.
/// Toàn bộ là dữ liệu mô phỏng: nội dung lấy từ danh sách dưới đây, thời gian và người xử lý sinh ngẫu nhiên.
/// </summary>
internal static class SeedIncidentHistory
{
    private const int Count = 96, NewestDaysAgo = 8, OldestDaysAgo = 92;

    private record Sample(MaintenanceCategory Category, MaintenancePriority Priority, string Title, string Description, string Result, string? Area = null);

    private static readonly Sample[] Samples =
    {
        new(MaintenanceCategory.Plumbing, MaintenancePriority.Medium, "Bồn cầu xả không trôi", "Bồn cầu phòng ngủ chính xả nước rút rất chậm từ tối qua.", "Thông tắc đường thoát, thử xả lại năm lần."),
        new(MaintenanceCategory.Plumbing, MaintenancePriority.Medium, "Chậu rửa bếp rỉ nước", "Nước nhỏ giọt dưới chậu rửa, phải để xô hứng.", "Thay ống xi phông và gioăng nối."),
        new(MaintenanceCategory.Plumbing, MaintenancePriority.Low, "Vòi sen chảy yếu", "Vòi sen nước chảy yếu hơn các vòi khác trong nhà.", "Vệ sinh đầu sen và lưới lọc."),
        new(MaintenanceCategory.Plumbing, MaintenancePriority.High, "Vỡ ống nước ban công", "Ống cấp nước ngoài ban công bị nứt, nước phun ra liên tục.", "Khoá van nhánh, thay đoạn ống bị nứt."),
        new(MaintenanceCategory.Plumbing, MaintenancePriority.Medium, "Sàn nhà tắm thoát nước chậm", "Tắm xong nước đọng trên sàn khoảng mười phút mới rút.", "Vệ sinh phễu thoát sàn, thông đường ống."),
        new(MaintenanceCategory.Electrical, MaintenancePriority.Medium, "Đèn phòng khách nhấp nháy", "Đèn trần phòng khách nhấp nháy vào buổi tối.", "Thay bộ nguồn đèn và siết lại đầu nối."),
        new(MaintenanceCategory.Electrical, MaintenancePriority.High, "Aptomat bếp nhảy liên tục", "Cứ bật bếp từ là aptomat nhánh bếp nhảy.", "Thay aptomat nhánh bếp, đo lại dòng tải."),
        new(MaintenanceCategory.Electrical, MaintenancePriority.Low, "Công tắc hành lang bị kẹt", "Công tắc đèn lối vào bấm không ăn, phải bấm nhiều lần.", "Thay công tắc mới."),
        new(MaintenanceCategory.Electrical, MaintenancePriority.Medium, "Chuông cửa không kêu", "Khách bấm chuông nhưng trong nhà không nghe tiếng.", "Thay chuông và kiểm tra dây tín hiệu."),
        new(MaintenanceCategory.Electrical, MaintenancePriority.Medium, "Đèn hành lang không sáng", "Hai bóng đèn hành lang không sáng, buổi tối đi lại khó.", "Thay hai bóng đèn và một chấn lưu.", "Hành lang tầng {0}"),
        new(MaintenanceCategory.Appliance, MaintenancePriority.Medium, "Máy lạnh không mát", "Máy lạnh phòng ngủ chạy cả đêm vẫn không mát.", "Vệ sinh dàn lạnh, nạp thêm môi chất."),
        new(MaintenanceCategory.Appliance, MaintenancePriority.Low, "Máy lạnh kêu to", "Cục nóng ngoài ban công rung và kêu to khi chạy.", "Cân chỉnh chân đế, thay đệm cao su."),
        new(MaintenanceCategory.Appliance, MaintenancePriority.Medium, "Máy nước nóng không nóng", "Bật máy nước nóng nửa tiếng nước vẫn lạnh.", "Thay rơ le nhiệt, thử lại đạt nhiệt độ cài đặt."),
        new(MaintenanceCategory.Structural, MaintenancePriority.Medium, "Cửa phòng ngủ bị xệ", "Cửa gỗ phòng ngủ bị xệ, cạ xuống sàn khi mở.", "Chỉnh bản lề, bào lại cạnh dưới cánh cửa."),
        new(MaintenanceCategory.Structural, MaintenancePriority.Low, "Tủ bếp bong bản lề", "Cánh tủ bếp trên bong một bên bản lề.", "Bắt lại bản lề, thay vít nở."),
        new(MaintenanceCategory.Structural, MaintenancePriority.Medium, "Kính cửa sổ bị nứt", "Tấm kính cửa sổ phòng khách có vết nứt dài ở góc dưới.", "Đo và thay tấm kính mới."),
        new(MaintenanceCategory.Structural, MaintenancePriority.Low, "Khoá cửa ban công lỏng", "Khoá cửa nhôm kính ban công lỏng, gạt không chắc.", "Thay lõi khoá, chỉnh lại ray."),
        new(MaintenanceCategory.Structural, MaintenancePriority.High, "Tay vịn cầu thang bộ bị lỏng", "Tay vịn cầu thang bộ lung lay khi bám vào.", "Hàn lại chân tay vịn và siết bu lông.", "Cầu thang bộ tầng {0}"),
    };

    public static async Task AddAsync(AppDbContext ctx, UserManager<AppUser> userMgr, List<Apartment> apartments, DateTime now)
    {
        var rng = new Random(20261226); // riêng với phần còn lại của dữ liệu mẫu để không làm đổi hoá đơn, cư dân đã sinh
        var staff = new Dictionary<string, string>();
        foreach (var role in new[] { SeedData.RoleElectrician, SeedData.RolePlumber, SeedData.RoleAcTechnician, SeedData.RoleCarpenter, SeedData.RoleGlazier })
            if ((await userMgr.GetUsersInRoleAsync(role)).FirstOrDefault() is { } user) staff[role] = user.Id;

        var unitOf = apartments.ToDictionary(a => a.Id);
        var residents = await ctx.ApartmentResidents.AsNoTracking().IgnoreAutoIncludes()
            .Where(r => r.IsPrimary && r.MoveOutDate == null).OrderBy(r => r.ApartmentId)
            .Select(r => new { r.ApartmentId, r.UserId, r.MoveInDate }).ToListAsync();
        var sequence = new Dictionary<int, int>();

        // Từ cũ đến mới để số yêu cầu tăng theo thời gian báo.
        var dates = Enumerable.Range(0, Count)
            .Select(_ => now.Date.AddDays(-rng.Next(NewestDaysAgo, OldestDaysAgo + 1)).AddMinutes(rng.Next(0, 14 * 60))).Order().ToList();
        foreach (var reported in dates)
        {
            var sample = Samples[rng.Next(Samples.Length)];
            var living = residents.Where(r => r.MoveInDate < reported).ToList();
            if (living.Count == 0 || !staff.TryGetValue(MaintenanceDispatcher.RoleFor(sample.Category, sample.Title + " " + sample.Description)!, out var worker)) continue;
            var reporter = living[rng.Next(living.Count)];
            var unit = unitOf[reporter.ApartmentId];
            var month = reported.Year * 100 + reported.Month;
            sequence[month] = sequence.GetValueOrDefault(month, FirstNumber) + 1;
            ctx.MaintenanceRequests.Add(Build(sample, unit, reporter.UserId, worker, reported, $"YC-{month}-{sequence[month]:0000}", rng));
        }
    }

    // Số 0001–0099 của mỗi tháng dành cho các sự cố đang mở của dữ liệu mẫu.
    private const int FirstNumber = 100;

    private static MaintenanceRequest Build(Sample sample, Apartment unit, string reporterId, string workerId, DateTime reported, string number, Random rng)
    {
        var sla = SlaPolicy.Defaults.Single(p => p.Priority == sample.Priority);
        var request = new MaintenanceRequest
        {
            RequestNumber = number, ReporterId = reporterId,
            ApartmentId = sample.Area == null ? unit.Id : null,
            CommonBuildingId = sample.Area == null ? null : unit.BuildingId,
            Location = sample.Area == null ? null : string.Format(sample.Area, unit.FloorNumber),
            Title = sample.Title, Description = sample.Description,
            Category = sample.Category, Priority = sample.Priority,
            ReportedAt = reported, DueAt = reported.AddMinutes(sla.ResolveMinutes)
        };
        void Step(MaintenanceStatus to, DateTime at, string? by, string note)
        {
            request.Status = to;
            request.History.Add(new MaintenanceStatusChange { ToStatus = to, ChangedAt = at, ChangedById = by, Note = note });
        }
        Step(MaintenanceStatus.Open, reported, reporterId, "Tạo yêu cầu (dữ liệu mô phỏng)");

        var acknowledged = reported.AddMinutes(sla.ResponseMinutes * (rng.NextDouble() < 0.9 ? 0.1 + 0.8 * rng.NextDouble() : 1.2 + rng.NextDouble()));
        var ending = rng.NextDouble();
        if (ending < 0.05)
        {
            Step(MaintenanceStatus.Cancelled, reported.AddMinutes(5), reporterId, "Đã tự xử lý được");
            return request;
        }
        if (ending < 0.09)
        {
            Step(MaintenanceStatus.Rejected, acknowledged, null, "Hạng mục do chủ căn tự lắp thêm, không thuộc phạm vi bảo trì");
            return request;
        }

        request.AssignedToId = workerId;
        Step(MaintenanceStatus.Acknowledged, acknowledged, null, "Giao kỹ thuật viên");
        var resolved = reported.AddMinutes(sla.ResolveMinutes * (rng.NextDouble() < 0.88 ? 0.35 + 0.55 * rng.NextDouble() : 1.1 + 0.5 * rng.NextDouble()));
        if (resolved < acknowledged.AddMinutes(30)) resolved = acknowledged.AddMinutes(30);
        var started = acknowledged + (resolved - acknowledged) * 0.3;
        Step(MaintenanceStatus.InProgress, started, workerId, "Bắt đầu xử lý");
        if (rng.NextDouble() < 0.12)
        {
            var pause = TimeSpan.FromHours(rng.Next(4, 20));
            var pausedAt = started + (resolved - started) * 0.5;
            Step(MaintenanceStatus.OnHold, pausedAt, workerId, "Chờ vật tư");
            Step(MaintenanceStatus.InProgress, pausedAt + pause, workerId, "Đã có vật tư");
            request.DueAt += pause; // thời gian tạm dừng được cộng vào hạn (LB05)
            resolved += pause;
        }
        request.ResolutionNote = sample.Result;
        request.ActualCost = rng.NextDouble() < 0.4 ? rng.Next(5, 60) * 10_000 : 0;
        Step(MaintenanceStatus.Resolved, resolved, workerId, sample.Result);
        Step(MaintenanceStatus.Closed, resolved.AddHours(rng.Next(2, 40)), reporterId, "Người báo xác nhận đã xong");
        if (rng.NextDouble() < 0.7) request.Rating = rng.NextDouble() < 0.8 ? rng.Next(4, 6) : rng.Next(2, 4);
        return request;
    }
}
