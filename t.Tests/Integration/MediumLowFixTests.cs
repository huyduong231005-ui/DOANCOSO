using System.Net;
using System.Text.RegularExpressions;
using Microsoft.AspNetCore.Identity;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using t.Data;
using t.Infrastructure.Billing;
using t.Infrastructure.Maintenance;
using t.Infrastructure.Time;
using t.Models.Entities;

namespace t.Tests.Integration;

/// <summary>Các lỗi mức trung bình và thấp ngày 06/11/2026 (biên bản T5, T6, L1, L3, L4, L5) và lỗi NV-04 ngày 27/11 trước đây chưa có ca chạy lại.</summary>
public sealed class MediumLowFixTests : IClassFixture<TestWebApplicationFactory>
{
    private const string Password = "Thu-Ca-Kiem-1!";
    private static readonly Regex TokenRegex = new("name=\"__RequestVerificationToken\"[^>]*value=\"([^\"]+)\"");
    private readonly WebApplicationFactory<Program> _factory;

    // Phiên đăng nhập được đối chiếu mỗi phút; ca thử đối chiếu ở mọi yêu cầu để khỏi chờ.
    public MediumLowFixTests(TestWebApplicationFactory factory) =>
        _factory = factory.WithWebHostBuilder(b => b.ConfigureServices(s =>
            s.PostConfigure<SecurityStampValidatorOptions>(o => o.ValidationInterval = TimeSpan.Zero)));

    [Fact]
    public async Task T5_ChangingEmailToOneInUse_ReportsErrorAndKeepsRoles()
    {
        var (id, email) = await NewUserAsync(SeedData.RoleTenant);
        var (_, taken) = await NewUserAsync(SeedData.RoleTenant);
        using var admin = await AdminAsync();

        await PostAsync(admin, "/Admin/Users/Edit", $"/Admin/Users/Edit/{id}",
            new() { ["Id"] = id, ["Email"] = taken, ["FullName"] = "Đổi thư", ["SelectedRoles"] = SeedData.RoleManager });

        // Thông báo nằm ở trang kế tiếp (TempData).
        Assert.Contains("đã được tài khoản khác sử dụng", WebUtility.HtmlDecode(await admin.GetStringAsync($"/Admin/Users/Edit/{id}")));
        using var scope = _factory.Services.CreateScope();
        var users = scope.ServiceProvider.GetRequiredService<UserManager<AppUser>>();
        var user = (await users.FindByIdAsync(id))!;
        Assert.Equal(email, user.Email);
        Assert.Equal(new[] { SeedData.RoleTenant }, await users.GetRolesAsync(user));
    }

    [Fact]
    public async Task T6_LockingAccount_EndsItsOpenSession()
    {
        var (id, email) = await NewUserAsync(SeedData.RoleManager);
        using var manager = await LoginAsync(email, Password);
        Assert.Equal(HttpStatusCode.OK, (await manager.GetAsync("/Admin/Invoices")).StatusCode);
        using var admin = await AdminAsync();

        await PostAsync(admin, $"/Admin/Users/ToggleLock/{id}", "/Admin/Users", new());

        var after = await manager.GetAsync("/Admin/Invoices");
        Assert.Equal(HttpStatusCode.Redirect, after.StatusCode);
        Assert.Contains("/Home/Login", after.Headers.Location!.OriginalString);
    }

    [Fact]
    public async Task L1_AuditLog_ShowsAndFiltersByVietnamTime()
    {
        var name = "ThuGio" + Guid.NewGuid().ToString("N")[..8];
        using (var scope = _factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            // 23:30 ngày 01/03 giờ UTC là 06:30 ngày 02/03 giờ Việt Nam.
            db.AuditLogs.Add(new AuditLog { EntityName = name, EntityKey = "1", Action = AuditAction.Update,
                Timestamp = new DateTime(2026, 3, 1, 23, 30, 0, DateTimeKind.Utc) });
            await db.SaveChangesAsync();
        }
        using var admin = await AdminAsync();

        Assert.Contains("06:30:00 02/03/2026", await admin.GetStringAsync($"/Admin/AuditLogs?entity={name}&from=2026-03-02&to=2026-03-02"));
        Assert.DoesNotContain("06:30:00 02/03/2026", await admin.GetStringAsync($"/Admin/AuditLogs?entity={name}&from=2026-03-01&to=2026-03-01"));
    }

    [Fact]
    public async Task L3_PartlyPaidOverdueInvoice_StaysOverdue_AndResidentSeesOverdueSince()
    {
        var due = VnTime.Today.AddDays(-400); // cũ hơn mọi hoá đơn mẫu để trang chủ người dùng lấy đúng hạn này
        int invoiceId;
        using (var scope = _factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            var apartment = await db.Apartments.Where(a => a.UnitCode == "A-12.05").Select(a => a.Id).SingleAsync();
            var repair = await db.UtilityTypes.Where(x => x.Code == UtilityType.RepairCode).Select(x => x.Id).SingleAsync();
            var result = await scope.ServiceProvider.GetRequiredService<InvoiceGenerator>()
                .GenerateOneOffInvoiceAsync(apartment, "Phí thử", new[] { (repair, 1m, 500_000m) }, VnTime.Today.AddDays(7));
            invoiceId = result.InvoiceId!.Value;
            var invoice = await db.Invoices.SingleAsync(i => i.Id == invoiceId);
            invoice.IssueDate = due.AddDays(-7);
            invoice.DueDate = due;
            invoice.Status = InvoiceStatus.Overdue;
            await db.SaveChangesAsync();
        }
        using var admin = await AdminAsync();

        await PostAsync(admin, "/Admin/Invoices/RecordPayment", $"/Admin/Invoices/Details/{invoiceId}",
            new() { ["InvoiceId"] = $"{invoiceId}", ["Amount"] = "200000", ["Method"] = "1" });

        using (var scope = _factory.Services.CreateScope())
        {
            var saved = await scope.ServiceProvider.GetRequiredService<AppDbContext>().Invoices.AsNoTracking().SingleAsync(i => i.Id == invoiceId);
            Assert.Equal(200_000, saved.AmountPaid);
            Assert.Equal(InvoiceStatus.Overdue, saved.Status);
        }
        using var resident = await LoginAsync("renter@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        Assert.Contains("quá hạn từ " + due.ToString("dd/MM"), WebUtility.HtmlDecode(await resident.GetStringAsync("/Tenant")));
    }

    [Fact]
    public async Task L4_PrivacyPage_IsWrittenForThisSystem()
    {
        using var guest = _factory.CreateClient();
        var html = WebUtility.HtmlDecode(await guest.GetStringAsync("/Home/Privacy"));
        Assert.Contains("Dữ liệu hệ thống lưu", html);
        Assert.DoesNotContain("Use this page to detail", html);
    }

    [Fact]
    public async Task L5_UnknownRecordIds_AreRejectedNotServerError()
    {
        const string Missing = "2000000000";
        int project, building, meter;
        using (var scope = _factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            project = await db.Projects.Select(p => p.Id).FirstAsync();
            building = await db.Buildings.Select(b => b.Id).FirstAsync();
            meter = await db.UtilityTypes.Where(u => u.Method == BillingMethod.ByMeter).Select(u => u.Id).FirstAsync();
        }
        using var admin = await AdminAsync();
        const string page = "/Admin/Projects/Create";

        async Task<HttpStatusCode> Send(string path, Dictionary<string, string> fields) =>
            (await SendAsync(admin, path, page, fields)).StatusCode;

        Assert.Equal(HttpStatusCode.NotFound, await Send("/Admin/Projects/Edit", new() { ["Id"] = Missing, ["Name"] = "Khu", ["Address"] = "Địa chỉ" }));
        Assert.Equal(HttpStatusCode.NotFound, await Send("/Admin/Buildings/Edit", new() { ["Id"] = Missing, ["Code"] = "ZZ9", ["ProjectId"] = $"{project}",
            ["FloorCount"] = "2", ["DefaultBillingDay"] = "1", ["DefaultLateFeeAfterDays"] = "7", ["DefaultLateFeePercent"] = "2" }));
        Assert.Equal(HttpStatusCode.NotFound, await Send("/Admin/Apartments/Edit", new() { ["Id"] = Missing, ["UnitCode"] = "ZZ9-01.01",
            ["BuildingId"] = $"{building}", ["FloorNumber"] = "1", ["Area"] = "50", ["Bedrooms"] = "1", ["Condition"] = "0" }));
        Assert.Equal(HttpStatusCode.NotFound, await Send("/Admin/Utilities/EditType", new() { ["Id"] = Missing, ["Code"] = "ZZ9", ["Name"] = "Thử", ["DefaultRate"] = "1" }));
        // Căn không tồn tại: quay lại form kèm lỗi, không lưu chỉ số.
        Assert.Equal(HttpStatusCode.OK, await Send("/Admin/Utilities/EditReading", new() { ["Id"] = "0", ["ApartmentId"] = Missing, ["UtilityTypeId"] = $"{meter}",
            ["BillingMonth"] = "202601", ["PreviousReading"] = "0", ["CurrentReading"] = "1" }));
    }

    [Fact]
    public async Task NV4_OverdueAlertRow_IsHiddenFromResident_ButShownToManager()
    {
        int id;
        using (var scope = _factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            var now = DateTime.UtcNow;
            var request = new MaintenanceRequest
            {
                RequestNumber = "YC-NV4-" + Guid.NewGuid().ToString("N")[..6], Title = "Thử", Description = "Thử", Status = MaintenanceStatus.Acknowledged,
                ApartmentId = await db.Apartments.Where(a => a.UnitCode == "A-12.05").Select(a => a.Id).SingleAsync(),
                ReporterId = await db.Users.Where(u => u.Email == "renter@luxehaven.vn").Select(u => u.Id).SingleAsync(),
                ReportedAt = now.AddDays(-2), DueAt = now.AddHours(-1)
            };
            request.History.Add(new() { ToStatus = MaintenanceStatus.Open, ChangedAt = now.AddDays(-2) });
            request.History.Add(new() { ToStatus = MaintenanceStatus.Acknowledged, ChangedAt = now.AddDays(-1) });
            // Dòng cảnh báo giữ nguyên trạng thái; nếu không lọc, trang người dùng đọc nó thành "Đã phân công kỹ thuật viên".
            request.History.Add(new() { Event = MaintenanceEvent.OverdueAlert, ToStatus = MaintenanceStatus.Acknowledged, ChangedAt = now, Note = MaintenanceOverdueAlertService.AlertNote });
            db.MaintenanceRequests.Add(request);
            await db.SaveChangesAsync();
            id = request.Id;
        }
        using var resident = await LoginAsync("renter@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        using var admin = await AdminAsync();

        var seen = WebUtility.HtmlDecode(await resident.GetStringAsync($"/Tenant/Maintenance/Details/{id}"));
        Assert.Contains("Ban quản lý đã tiếp nhận", seen);
        Assert.DoesNotContain("Đã phân công kỹ thuật viên", seen);
        Assert.DoesNotContain(MaintenanceOverdueAlertService.AlertNote, seen);
        Assert.Contains(MaintenanceOverdueAlertService.AlertNote, WebUtility.HtmlDecode(await admin.GetStringAsync($"/Admin/Maintenance/Details/{id}")));
    }

    // ── helpers ──

    private async Task<(string Id, string Email)> NewUserAsync(string role)
    {
        using var scope = _factory.Services.CreateScope();
        var users = scope.ServiceProvider.GetRequiredService<UserManager<AppUser>>();
        var email = $"thu{Guid.NewGuid():N}@example.com";
        var user = new AppUser { UserName = email, Email = email, EmailConfirmed = true, FullName = "Tài khoản thử" };
        Assert.True((await users.CreateAsync(user, Password)).Succeeded);
        Assert.True((await users.AddToRoleAsync(user, role)).Succeeded);
        return (user.Id, email);
    }

    private Task<HttpClient> AdminAsync() => LoginAsync("admin@luxehaven.vn", TestWebApplicationFactory.DemoPassword);

    private async Task<HttpClient> LoginAsync(string email, string password)
    {
        var client = _factory.CreateClient(new WebApplicationFactoryClientOptions { AllowAutoRedirect = false });
        await PostAsync(client, "/Home/Login", "/Home/Login", new() { ["Email"] = email, ["Password"] = password, ["RememberMe"] = "false" });
        return client;
    }

    private static async Task PostAsync(HttpClient client, string path, string tokenPage, Dictionary<string, string> fields) =>
        Assert.Equal(HttpStatusCode.Redirect, (await SendAsync(client, path, tokenPage, fields)).StatusCode);

    private static async Task<HttpResponseMessage> SendAsync(HttpClient client, string path, string tokenPage, Dictionary<string, string> fields)
    {
        fields["__RequestVerificationToken"] = TokenRegex.Match(await client.GetStringAsync(tokenPage)).Groups[1].Value;
        return await client.PostAsync(path, new FormUrlEncodedContent(fields));
    }
}
