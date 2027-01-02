using System.Net;
using System.Text.RegularExpressions;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using t.Data;
using t.Infrastructure.Maintenance;
using t.Models.Entities;

namespace t.Tests.Integration;

/// <summary>
/// Quy trình sự cố đầu-cuối qua giao diện: cư dân báo → hệ thống giao thợ đúng chuyên môn → thợ xử lý trên cổng
/// kỹ thuật → cư dân xác nhận và đánh giá. Kèm các luồng bị chặn theo quy tắc nghiệp vụ.
/// </summary>
public sealed partial class MaintenanceFlowTests : IClassFixture<TestWebApplicationFactory>
{
    private static readonly Regex TokenRegex =
        new("name=\"__RequestVerificationToken\"[^>]*value=\"([^\"]+)\"", RegexOptions.Compiled | RegexOptions.IgnoreCase);

    private readonly TestWebApplicationFactory _factory;

    public MaintenanceFlowTests(TestWebApplicationFactory factory) => _factory = factory;

    [Fact]
    public async Task Resident_Reports_SystemAssignsPlumber_PlumberResolves_ResidentConfirmsWithRating()
    {
        using var resident = await ClientAsync("renter@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        var id = await ReportAsync(resident, "Vòi nước bếp rỉ nước", "Vòi rửa chén rỉ nước liên tục ở chân vòi.", commonArea: false);

        var r = await LoadAsync(id);
        Assert.Equal(MaintenanceStatus.Acknowledged, r.Status);           // hệ thống đã giao
        Assert.False(r.AiPending);
        var triage = Assert.Single(r.Triages);
        Assert.NotNull(triage.FinalCategory);
        Assert.Contains("Điều phối: Chọn ", triage.Detail);
        Assert.Contains("thợ nước.", triage.Detail);                      // quản lý đọc dòng này: tên nghề, tên dấu hiệu bằng tiếng Việt
        Assert.DoesNotContain("None", triage.Detail);
        Assert.DoesNotContain("Plumber", triage.Detail);
        Assert.Contains(r.History, h => h.Event == MaintenanceEvent.Assigned && h.ChangedById == null);
        Assert.NotNull(r.DueAt);                                          // có hạn SLA
        Assert.Equal("tho.nuoc@luxehaven.vn", await EmailOfAsync(r.AssignedToId));

        using var plumber = await ClientAsync("tho.nuoc@luxehaven.vn", TestWebApplicationFactory.DemoPassword, expectRedirectTo: "/staff/jobs");
        Assert.Contains($"/Staff/Jobs/Details/{id}\"", await plumber.GetStringAsync("/Staff/Jobs"), StringComparison.OrdinalIgnoreCase);

        // Thợ điện không thấy việc của thợ nước (BR-SC-04).
        using var electrician = await ClientAsync("tho.dien@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        Assert.Equal(HttpStatusCode.NotFound, (await electrician.GetAsync($"/Staff/Jobs/Details/{id}")).StatusCode);

        await PostAsync(plumber, $"/Staff/Jobs/Details/{id}", "/Staff/Jobs/ChangeStatus",
            new() { ["id"] = id.ToString(), ["status"] = ((int)MaintenanceStatus.InProgress).ToString() });
        // Báo hoàn tất mà không ghi kết quả thì bị chặn (BR-SC-06).
        await PostAsync(plumber, $"/Staff/Jobs/Details/{id}", $"/Staff/Jobs/Resolve/{id}", new() { ["resolutionNote"] = " " });
        Assert.Equal(MaintenanceStatus.InProgress, (await LoadAsync(id)).Status);

        await PostAsync(plumber, $"/Staff/Jobs/Details/{id}", $"/Staff/Jobs/Resolve/{id}",
            new() { ["resolutionNote"] = "Thay ron cao su chân vòi", ["photoUrls"] = "/uploads/maintenance/sau-sua.jpg" });
        r = await LoadAsync(id);
        Assert.Equal(MaintenanceStatus.Resolved, r.Status);
        Assert.Contains(r.Photos, p => p.Stage == MaintenancePhotoStage.Result);

        await PostAsync(resident, $"/Tenant/Maintenance/Details/{id}", "/Tenant/Maintenance/ChangeStatus",
            new() { ["id"] = id.ToString(), ["status"] = ((int)MaintenanceStatus.Closed).ToString(), ["rating"] = "5", ["note"] = "Nhanh" });
        r = await LoadAsync(id);
        Assert.Equal(MaintenanceStatus.Closed, r.Status);
        Assert.Equal(5, r.Rating);
        Assert.Equal(
            new MaintenanceStatus?[] { null, MaintenanceStatus.Open, MaintenanceStatus.Acknowledged, MaintenanceStatus.InProgress, MaintenanceStatus.Resolved },
            MaintenanceStatusChange.WithFrom(r.History).Select(x => x.From));
    }

    [Fact]
    public async Task Resident_CannotCancelOnceWorkHasStarted()
    {
        using var resident = await ClientAsync("renter@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        var id = await ReportAsync(resident, "Ống thoát sàn tắc", "Nước thoát sàn nhà tắm chảy rất chậm.", commonArea: false);
        using var plumber = await ClientAsync("tho.nuoc@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        await PostAsync(plumber, $"/Staff/Jobs/Details/{id}", "/Staff/Jobs/ChangeStatus",
            new() { ["id"] = id.ToString(), ["status"] = ((int)MaintenanceStatus.InProgress).ToString() });

        await PostAsync(resident, $"/Tenant/Maintenance/Details/{id}", "/Tenant/Maintenance/ChangeStatus",
            new() { ["id"] = id.ToString(), ["status"] = ((int)MaintenanceStatus.Cancelled).ToString(), ["note"] = "Thôi" });

        Assert.Equal(MaintenanceStatus.InProgress, (await LoadAsync(id)).Status);
    }

    [Fact]
    public async Task Resident_ReportsCommonArea_OfOwnBuilding()
    {
        using var resident = await ClientAsync("renter@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        var id = await ReportAsync(resident, "Đèn hành lang tắt", "Đèn hành lang tầng 12 tắt cả dãy.", commonArea: true, location: "Hành lang tầng 12");

        var r = await LoadAsync(id);
        Assert.Null(r.ApartmentId);
        Assert.Equal("Hành lang tầng 12", r.Location);
        using var scope = _factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var ownBuilding = await db.Apartments.Where(a => a.UnitCode == "A-12.05").Select(a => a.BuildingId).SingleAsync();
        Assert.Equal(ownBuilding, r.CommonBuildingId);
    }

    [Fact]
    public async Task Resident_AnswersFollowUpQuestion_ThenRequestIsDispatched()
    {
        using var resident = await ClientAsync("renter@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        // Loại Khác không có thợ nên yêu cầu còn ở Mới gửi; gắn câu hỏi như khi AI thấy mô tả mơ hồ.
        var id = await ReportAsync(resident, "Nhà hư", "Nhà em bị hư rồi.", commonArea: false, category: MaintenanceCategory.Other);
        await EditAsync(id, r =>
        {
            r.Category = MaintenanceCategory.Plumbing;
            r.Triages.Add(new TriageRecord { RawModelJson = """{"category":"plumbing","priority":"medium","is_dangerous":false,"need_more_info":true,"follow_up_question":"Hư cái gì ạ?"}""" });
        });
        Assert.Contains("Hư cái gì ạ?", WebUtility.HtmlDecode(await resident.GetStringAsync($"/Tenant/Maintenance/Details/{id}")));

        await PostAsync(resident, $"/Tenant/Maintenance/Details/{id}", $"/Tenant/Maintenance/AddInfo/{id}",
            new() { ["info"] = "Vòi bồn rửa rỉ nước" });
        await WaitTriagedAsync(id);

        var r = await LoadAsync(id);
        Assert.Contains("Vòi bồn rửa rỉ nước", r.Description);
        Assert.Equal(MaintenanceStatus.Acknowledged, r.Status);
        Assert.Contains(r.History, h => h.Event == MaintenanceEvent.InfoAdded);

        // Đã giao thợ thì không còn câu hỏi chờ trả lời: lần gửi sau bị chặn.
        await PostAsync(resident, $"/Tenant/Maintenance/Details/{id}", $"/Tenant/Maintenance/AddInfo/{id}", new() { ["info"] = "Thêm lần hai" });
        Assert.DoesNotContain("Thêm lần hai", (await LoadAsync(id)).Description);
    }

    [Fact]
    public async Task UnconfirmedRequest_IsClosedBySystemAfterThreeDays()
    {
        using var resident = await ClientAsync("renter@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        var old = await ReportAsync(resident, "Vòi rỉ 1", "Vòi rỉ nước.", commonArea: false);
        var recent = await ReportAsync(resident, "Vòi rỉ 2", "Vòi rỉ nước.", commonArea: false);
        var now = DateTime.UtcNow;
        foreach (var (id, days) in new[] { (old, 4), (recent, 1) })
        {
            await EditAsync(id, r => r.Status = MaintenanceStatus.InProgress);
            await EditAsync(id, r =>
            {
                r.Status = MaintenanceStatus.Resolved;
                r.ResolutionNote = "Đã thay ron";
                r.History.Add(new MaintenanceStatusChange { ToStatus = MaintenanceStatus.Resolved, ChangedAt = now.AddDays(-days) });
            });
        }

        using (var scope = _factory.Services.CreateScope())
            await MaintenanceOverdueAlertService.CloseUnconfirmedAsync(scope.ServiceProvider.GetRequiredService<AppDbContext>(), now);

        var closed = await LoadAsync(old);
        Assert.Equal(MaintenanceStatus.Closed, closed.Status);
        Assert.Null(closed.Rating);
        Assert.Contains(closed.History, h => h.ToStatus == MaintenanceStatus.Closed && h.ChangedById == null);
        Assert.Equal(MaintenanceStatus.Resolved, (await LoadAsync(recent)).Status);
    }

    [Fact]
    public async Task UrgentGasReport_ShowsSafetyAdvice_AndStaysWithManagers()
    {
        using var resident = await ClientAsync("renter@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        var id = await ReportAsync(resident, "Mùi gas", "Bếp có mùi gas rất nặng.", commonArea: false);

        var r = await LoadAsync(id);
        Assert.Equal(MaintenancePriority.Urgent, r.Priority);
        Assert.Null(r.AssignedToId);
        Assert.Contains("114", await resident.GetStringAsync($"/Tenant/Maintenance/Details/{id}"));
    }

    // Cư dân bấm gửi hai lần (mạng chậm, tải lại trang): không tạo hai yêu cầu, lần sau mở yêu cầu đã có.
    [Fact]
    public async Task DoubleSubmit_OpensExistingRequest_AndTriageStatusAnswersOwnerOnly()
    {
        using var resident = await ClientAsync("renter@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        var first = await ReportAsync(resident, "Ống xả máy giặt rò", "Ống xả máy giặt rò nước ra sàn.", commonArea: false);
        var second = await ReportAsync(resident, "Ống xả máy giặt rò", "Ống xả máy giặt rò nước ra sàn.", commonArea: false);
        Assert.Equal(first, second);

        Assert.Contains("\"pending\":false", await resident.GetStringAsync($"/Tenant/Maintenance/TriageStatus/{first}"));
        Assert.Equal(HttpStatusCode.NotFound, (await resident.GetAsync("/Tenant/Maintenance/TriageStatus/999999")).StatusCode);
    }

    // ── helpers ──

    [Fact]
    public async Task Admin_can_review_decisions_configure_dispatch_and_confirm_related_incidents()
    {
        using var resident = await ClientAsync("renter@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        var first = await ReportAsync(resident, "Mất điện hành lang R2", "Mất điện ở hành lang R2.", true, "Hành lang R2", MaintenanceCategory.Electrical);
        var second = await ReportAsync(resident, "Cúp điện hành lang R2", "Cúp điện cả khu vực hành lang R2.", true, "Hành lang R2", MaintenanceCategory.Electrical);
        using var admin = await ClientAsync("admin@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        var html = await admin.GetStringAsync($"/Admin/Maintenance/Details/{first}");
        Assert.DoesNotContain("· " + SeedData.RoleGlazier, System.Net.WebUtility.HtmlDecode(html)); // danh sách thợ hiện tên vai trò tiếng Việt
        Assert.Contains("Nhật ký phân loại AI", html);
        Assert.Contains((await LoadAsync(second)).RequestNumber, html);
        Assert.Contains("Xác nhận liên kết", html);
        await PostAsync(admin, $"/Admin/Maintenance/Details/{first}", "/Admin/Maintenance/LinkIncident",
            new() { ["id"] = first.ToString(), ["otherId"] = second.ToString() });
        var linked = await LoadAsync(first);
        Assert.Equal(first, (await LoadAsync(second)).IncidentRootId);
        var group = await admin.GetStringAsync($"/Admin/Maintenance?incidentGroupId={first}");
        Assert.Contains(linked.RequestNumber, group);
        Assert.Contains((await LoadAsync(second)).RequestNumber, group);
        Assert.Equal(2, Regex.Matches(group, $"Nhóm #{first}<").Count);
        // Gom nhóm là việc nội bộ: cư dân không thấy số yêu cầu của người khác trong tiến độ của mình.
        Assert.DoesNotContain((await LoadAsync(second)).RequestNumber, await resident.GetStringAsync($"/Tenant/Maintenance/Details/{first}"));
        await PostAsync(admin, $"/Admin/Maintenance/Details/{second}", "/Admin/Maintenance/UnlinkIncident",
            new() { ["id"] = second.ToString() });
        Assert.Null((await LoadAsync(second)).IncidentRootId);
        var settings = await admin.GetStringAsync("/Admin/Maintenance/DispatchSettings");
        Assert.Contains("Điều phối kỹ thuật viên", settings);
        Assert.Contains("Điểm điều phối", settings);
        using var scope = _factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var user = await db.Users.SingleAsync(x => x.Email == "tho.dien@luxehaven.vn");
        await PostAsync(admin, "/Admin/Maintenance/DispatchSettings", "/Admin/Maintenance/SaveDispatchProfile",
            new() { ["userId"] = user.Id, ["available"] = "true", ["start"] = "00:00", ["end"] = "00:00",
                ["maxActive"] = "100", ["existing"] = "false", ["xmin"] = "0" });
        Assert.Equal(100, (await db.TechnicianDispatchProfiles.FindAsync(user.Id))?.MaxActive);
    }

    /// <summary>Nhiều người báo trong cùng một lúc thì số yêu cầu dễ trùng: không ai được nhận trang lỗi, không mất yêu cầu nào.</summary>
    [PgFact]
    public async Task ManyReportsAtOnce_AllSaved_WithDistinctNumbers()
    {
        const int count = 16;
        using var resident = await ClientAsync("renter@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        var token = await TokenAsync(resident, "/Tenant/Maintenance/Create");

        var responses = await Task.WhenAll(Enumerable.Range(1, count).Select(i => resident.PostAsync("/Tenant/Maintenance/Create", Form(token, new()
        {
            ["Title"] = $"Báo cùng lúc {i}", ["Description"] = $"Vòi nước số {i} rỉ nước.", ["CommonArea"] = "false",
            ["Category"] = ((int)MaintenanceCategory.Plumbing).ToString(), ["Priority"] = ((int)MaintenancePriority.Medium).ToString()
        }))));

        Assert.All(responses, r => Assert.Equal(HttpStatusCode.Redirect, r.StatusCode));
        using var scope = _factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var saved = await db.MaintenanceRequests.Where(r => r.Title.StartsWith("Báo cùng lúc ")).Select(r => new { r.Id, r.RequestNumber }).ToListAsync();
        Assert.Equal(count, saved.Count);
        Assert.Equal(count, saved.Select(r => r.RequestNumber).Distinct().Count());
        var ids = saved.Select(r => r.Id.ToString()).ToList();
        Assert.Equal(count, await db.AuditLogs.CountAsync(a => a.EntityName == nameof(MaintenanceRequest) && a.Action == AuditAction.Create && ids.Contains(a.EntityKey!)));
    }

    private async Task<int> ReportAsync(HttpClient resident, string title, string description, bool commonArea, string? location = null,
        MaintenanceCategory category = MaintenanceCategory.Plumbing)
    {
        var token = await TokenAsync(resident, "/Tenant/Maintenance/Create");
        var res = await resident.PostAsync("/Tenant/Maintenance/Create", Form(token, new()
        {
            ["Title"] = title, ["Description"] = description,
            ["Category"] = ((int)category).ToString(), ["Priority"] = ((int)MaintenancePriority.Medium).ToString(),
            ["CommonArea"] = commonArea ? "true" : "false", ["Location"] = location ?? ""
        }));
        Assert.Equal(HttpStatusCode.Redirect, res.StatusCode);
        var m = Regex.Match(res.Headers.Location!.OriginalString, @"/Details/(\d+)");
        Assert.True(m.Success, "Không chuyển tới trang chi tiết: " + res.Headers.Location);
        var id = int.Parse(m.Groups[1].Value);
        await WaitTriagedAsync(id);
        return id;
    }

    /// <summary>Phân loại và giao thợ chạy nền sau khi lưu: chờ hàng đợi xong rồi mới kiểm tra kết quả.</summary>
    private async Task WaitTriagedAsync(int id)
    {
        var queue = _factory.Services.GetRequiredService<MaintenanceTriageQueue>();
        for (var i = 0; i < 200 && queue.IsPending(id); i++) await Task.Delay(50);
        Assert.False(queue.IsPending(id), $"Yêu cầu {id} vẫn chờ phân loại sau 10 giây.");
    }

    private async Task<MaintenanceRequest> LoadAsync(int id)
    {
        using var scope = _factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        return await db.MaintenanceRequests.AsNoTracking()
            .Include(x => x.History).Include(x => x.Photos).Include(x => x.Triages)
            .SingleAsync(x => x.Id == id);
    }

    private async Task EditAsync(int id, Action<MaintenanceRequest> edit)
    {
        using var scope = _factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        edit(await db.MaintenanceRequests.Include(x => x.History).SingleAsync(x => x.Id == id));
        await db.SaveChangesAsync();
    }

    private async Task<string?> EmailOfAsync(string? userId)
    {
        using var scope = _factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        return await db.Users.Where(u => u.Id == userId).Select(u => u.Email).SingleOrDefaultAsync();
    }

    private async Task<HttpClient> ClientAsync(string email, string password, string? expectRedirectTo = null)
    {
        var client = _factory.CreateClient(new WebApplicationFactoryClientOptions { AllowAutoRedirect = false });
        var token = await TokenAsync(client, "/Home/Login");
        var res = await client.PostAsync("/Home/Login", Form(token, new() { ["Email"] = email, ["Password"] = password, ["RememberMe"] = "false" }));
        Assert.Equal(HttpStatusCode.Redirect, res.StatusCode);
        if (expectRedirectTo != null) Assert.Equal(expectRedirectTo, res.Headers.Location!.OriginalString);
        return client;
    }

    private static async Task PostAsync(HttpClient client, string pageWithToken, string url, Dictionary<string, string> fields)
    {
        var res = await client.PostAsync(url, Form(await TokenAsync(client, pageWithToken), fields));
        Assert.Equal(HttpStatusCode.Redirect, res.StatusCode);
    }

    private static async Task<string> TokenAsync(HttpClient client, string path)
    {
        var res = await client.GetAsync(path);
        res.EnsureSuccessStatusCode();
        var m = TokenRegex.Match(await res.Content.ReadAsStringAsync());
        Assert.True(m.Success, $"Không thấy anti-forgery token ở {path}");
        return m.Groups[1].Value;
    }

    private static FormUrlEncodedContent Form(string token, Dictionary<string, string> fields)
    {
        fields["__RequestVerificationToken"] = token;
        return new FormUrlEncodedContent(fields);
    }
}
