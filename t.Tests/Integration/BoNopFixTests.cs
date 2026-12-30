using System.Net;
using System.Text;
using System.Text.RegularExpressions;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Logging.Abstractions;
using t.Data;
using t.Infrastructure.Billing;
using t.Infrastructure.Email;
using t.Infrastructure.Time;
using t.Models.Entities;

namespace t.Tests.Integration;

/// <summary>Các lỗi tìm thấy khi rà bộ nộp ngày 26/12/2026: mỗi ca khẳng định hành vi đúng sau khi sửa.</summary>
public sealed class BoNopFixTests : IClassFixture<TestWebApplicationFactory>
{
    private static readonly Regex TokenRegex =
        new("name=\"__RequestVerificationToken\"[^>]*value=\"([^\"]+)\"", RegexOptions.Compiled | RegexOptions.IgnoreCase);

    private readonly TestWebApplicationFactory _factory;
    public BoNopFixTests(TestWebApplicationFactory factory) => _factory = factory;

    [Fact]
    public async Task NotFound_ShowsPageInsteadOfBlank()
    {
        using var client = NewClient();
        var res = await client.GetAsync("/khong-co-trang-nay");
        Assert.Equal(HttpStatusCode.NotFound, res.StatusCode);
        Assert.Contains("Không tìm thấy trang", await res.Content.ReadAsStringAsync());
    }

    // Liên kết trong thư đặt lại mật khẩu lấy theo tên máy chủ của yêu cầu: tên lạ phải bị từ chối trước khi tới đó.
    [Fact]
    public async Task UnknownHostHeader_IsRejected()
    {
        using var client = NewClient();
        using var req = new HttpRequestMessage(HttpMethod.Get, "/Home/ForgotPassword");
        req.Headers.Host = "ke-gian.example";
        Assert.Equal(HttpStatusCode.BadRequest, (await client.SendAsync(req)).StatusCode);
    }

    [Theory]
    [InlineData("trang.png", "<!doctype html><script>alert(1)</script>")]
    [InlineData("tai-lieu.pdf", "%PDF-1.7 abcdefghijklmnop")]
    public async Task Upload_RejectsFilesThatAreNotImages(string name, string content)
    {
        using var admin = await AdminAsync();
        using var form = new MultipartFormDataContent
        {
            { new ByteArrayContent(Encoding.UTF8.GetBytes(content)), "file", name },
            { new StringContent(await TokenAsync(admin, "/Admin/Maintenance/Create")), "__RequestVerificationToken" }
        };
        Assert.Equal(HttpStatusCode.BadRequest, (await admin.PostAsync("/admin/uploads/maintenance", form)).StatusCode);
    }

    [Fact]
    public async Task DraftEmails_AreSavedOutsideWebRoot()
    {
        var env = _factory.Services.GetRequiredService<IWebHostEnvironment>();
        var subject = Guid.NewGuid().ToString("N");
        await new LoggingEmailSender(NullLogger<LoggingEmailSender>.Instance, env).SendAsync("a@b.test", subject, "liên kết đặt lại mật khẩu");
        var saved = Assert.Single(Directory.GetFiles(env.ContentRootPath, $"*{subject}*", SearchOption.AllDirectories));
        File.Delete(saved);
        Assert.False(saved.StartsWith(env.WebRootPath, StringComparison.OrdinalIgnoreCase));
    }

    // Lập phí tháng khi chưa ghi đồng hồ từng bỏ sót tiền nước và khoá luôn kỳ đó.
    [Fact]
    public async Task MonthlyInvoice_WaitsForMeterReading()
    {
        using var scope = _factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var gen = scope.ServiceProvider.GetRequiredService<InvoiceGenerator>();
        var (apt, water) = await ApartmentWithReadingAsync(db, 203301, 404);
        var forDate = new DateTime(2033, 2, 1);

        var early = await gen.GenerateMonthlyInvoiceAsync(apt.Id, forDate);
        Assert.False(early.Success);
        Assert.Contains("chưa có chỉ số", early.Message);
        Assert.Equal(1, await gen.AwaitingReadings(203302).CountAsync(a => a.BuildingId == apt.BuildingId));

        db.UtilityReadings.Add(new UtilityReading { ApartmentId = apt.Id, UtilityTypeId = water.Id, BillingMonth = 203302, PreviousReading = 404, CurrentReading = 414 });
        await db.SaveChangesAsync();
        var ready = await gen.GenerateMonthlyInvoiceAsync(apt.Id, forDate);
        Assert.True(ready.Success, ready.Message);
        Assert.Contains(await db.InvoiceItems.Where(i => i.InvoiceId == ready.InvoiceId).ToListAsync(),
            i => i.UtilityTypeId == water.Id && i.Quantity == 10);
    }

    // Trả đúng hạn, ban quản lý hoàn tiền sau hạn: phí trễ chỉ tính nếu quá ân hạn kể từ ngày hoàn.
    [Fact]
    public async Task LateFee_CountsFromRefundDate()
    {
        var today = VnTime.Today;
        using var scope = _factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var gen = scope.ServiceProvider.GetRequiredService<InvoiceGenerator>();
        var apt = await NewApartmentAsync(db);
        var id = (await gen.GenerateMonthlyInvoiceAsync(apt.Id, today.AddDays(-60))).InvoiceId!.Value;
        var inv = await db.Invoices.SingleAsync(i => i.Id == id);
        db.Payments.Add(new Payment
        {
            PaymentNumber = "TT-BN-" + Guid.NewGuid().ToString("N")[..8], InvoiceId = id, Amount = inv.Total,
            Status = PaymentStatus.Refunded, PaidAt = today.AddDays(-58), RefundedAmount = inv.Total, RefundedAt = DateTime.UtcNow
        });
        await db.SaveChangesAsync();
        db.ChangeTracker.Clear();

        await gen.ApplyLateFeesAsync(today.AddDays(1));
        Assert.Equal(0, (await db.Invoices.AsNoTracking().SingleAsync(i => i.Id == id)).LateFee);

        await gen.ApplyLateFeesAsync(today.AddDays(apt.Building.DefaultLateFeeAfterDays + 1));
        Assert.True((await db.Invoices.AsNoTracking().SingleAsync(i => i.Id == id)).LateFee > 0);
    }

    [Fact]
    public async Task RepairServiceCode_CannotBeChanged()
    {
        int id;
        using (var scope = _factory.Services.CreateScope())
            id = (await scope.ServiceProvider.GetRequiredService<AppDbContext>().UtilityTypes.SingleAsync(x => x.Code == UtilityType.RepairCode)).Id;
        using var admin = await AdminAsync();
        await PostAsync(admin, "/Admin/Utilities/EditType", $"/Admin/Utilities/EditType/{id}", new()
            { ["Id"] = id.ToString(), ["Code"] = "SUA", ["Name"] = "Sửa chữa", ["Unit"] = "lần", ["DefaultRate"] = "0", ["Method"] = "PerUse" });

        using var check = _factory.Services.CreateScope();
        Assert.Equal(UtilityType.RepairCode, (await check.ServiceProvider.GetRequiredService<AppDbContext>().UtilityTypes.SingleAsync(x => x.Id == id)).Code);
    }

    [Fact]
    public async Task EditReading_RejectsWrongPreviousReading_UnlessMeterReplaced()
    {
        int aptId, typeId;
        using (var scope = _factory.Services.CreateScope())
        {
            var (apt, water) = await ApartmentWithReadingAsync(scope.ServiceProvider.GetRequiredService<AppDbContext>(), 203301, 404);
            (aptId, typeId) = (apt.Id, water.Id);
        }
        using var admin = await AdminAsync();
        Dictionary<string, string> Fields(bool replaced) => new()
        {
            ["Id"] = "0", ["ApartmentId"] = aptId.ToString(), ["UtilityTypeId"] = typeId.ToString(), ["BillingMonth"] = "203302",
            ["PreviousReading"] = "0", ["CurrentReading"] = "12", ["MeterReplaced"] = replaced ? "true" : "false"
        };

        var wrong = await PostAsync(admin, "/Admin/Utilities/EditReading", "/Admin/Utilities/CreateReading", Fields(false));
        Assert.Contains("404", await wrong.Content.ReadAsStringAsync());
        Assert.Equal(0, await ReadingCountAsync(aptId, 203302));

        await PostAsync(admin, "/Admin/Utilities/EditReading", "/Admin/Utilities/CreateReading", Fields(true));
        Assert.Equal(1, await ReadingCountAsync(aptId, 203302));
    }

    [Fact]
    public async Task BulkReading_RejectsNegative_AndIgnoresPostedPreviousReading()
    {
        int aptId, typeId, buildingId;
        using (var scope = _factory.Services.CreateScope())
        {
            var (apt, water) = await ApartmentWithReadingAsync(scope.ServiceProvider.GetRequiredService<AppDbContext>(), 203301, 404);
            (aptId, typeId, buildingId) = (apt.Id, water.Id, apt.BuildingId);
        }
        using var admin = await AdminAsync();
        Task<HttpResponseMessage> Save(string current) => PostAsync(admin, "/Admin/Utilities/Bulk", "/Admin/Utilities/Bulk", new()
        {
            ["BuildingId"] = buildingId.ToString(), ["UtilityTypeId"] = typeId.ToString(), ["BillingMonth"] = "203302",
            ["Rows[0].ApartmentId"] = aptId.ToString(), ["Rows[0].UnitCode"] = "x", ["Rows[0].PreviousReading"] = "0", ["Rows[0].CurrentReading"] = current
        });

        Assert.Equal(HttpStatusCode.Redirect, (await Save("-5")).StatusCode);
        Assert.Equal(0, await ReadingCountAsync(aptId, 203302));

        await Save("420");
        using var check = _factory.Services.CreateScope();
        var saved = await check.ServiceProvider.GetRequiredService<AppDbContext>().UtilityReadings.SingleAsync(r => r.ApartmentId == aptId && r.BillingMonth == 203302);
        Assert.Equal(404, saved.PreviousReading);
    }

    // Quản trị tạo tài khoản thợ, người đó đặt mật khẩu qua thư rồi đăng nhập được. Thư nháp không mở được qua web.
    [Fact]
    public async Task CreateStaff_SendsPasswordLink_ThatWorks()
    {
        var email = $"tho.{Guid.NewGuid():N}@luxehaven.vn";
        using var admin = await AdminAsync();
        await PostAsync(admin, "/Admin/Users/Create", "/Admin/Users/Create", new()
            { ["FullName"] = "Thợ mới", ["Email"] = email, ["Phone"] = "0900000000", ["SelectedRoles"] = SeedData.RolePlumber });

        var dir = Path.Combine(_factory.Services.GetRequiredService<IWebHostEnvironment>().ContentRootPath, "dev-emails");
        var file = Directory.GetFiles(dir).OrderByDescending(File.GetCreationTimeUtc).First(f => File.ReadAllText(f).Contains(email));
        var link = WebUtility.HtmlDecode(Regex.Match(await File.ReadAllTextAsync(file), "href=\"([^\"]+)\"").Groups[1].Value);

        using var client = NewClient();
        Assert.Equal(HttpStatusCode.NotFound, (await client.GetAsync("/dev-emails/" + Path.GetFileName(file))).StatusCode);
        File.Delete(file);
        var path = new Uri(link).PathAndQuery;
        var token = System.Web.HttpUtility.ParseQueryString(new Uri(link).Query)["token"]!;
        await PostAsync(client, "/Home/ResetPassword", path, new()
            { ["Email"] = email, ["Token"] = token, ["NewPassword"] = "ThoMoi@123", ["ConfirmPassword"] = "ThoMoi@123" });
        var login = await PostAsync(client, "/Home/Login", "/Home/Login", new() { ["Email"] = email, ["Password"] = "ThoMoi@123", ["RememberMe"] = "false" });
        Assert.Equal("/staff/jobs", login.Headers.Location?.OriginalString);
    }

    [Fact]
    public async Task CreateStaff_RejectsResidentRole()
    {
        var email = $"cudan.{Guid.NewGuid():N}@luxehaven.vn";
        using var admin = await AdminAsync();
        await PostAsync(admin, "/Admin/Users/Create", "/Admin/Users/Create", new()
            { ["FullName"] = "Cư dân", ["Email"] = email, ["SelectedRoles"] = SeedData.RoleTenant });
        using var check = _factory.Services.CreateScope();
        Assert.False(await check.ServiceProvider.GetRequiredService<AppDbContext>().Users.AnyAsync(u => u.Email == email));
    }

    [Fact]
    public async Task DemoAccounts_AreOff_UntilPasswordIsSet()
    {
        using var factory = new NoDemoPasswordFactory();
        using var client = factory.CreateClient(new() { AllowAutoRedirect = false });
        Dictionary<string, string> login = new()
            { ["Email"] = "admin@luxehaven.vn", ["Password"] = TestWebApplicationFactory.DemoPassword, ["RememberMe"] = "false" };
        Assert.Null((await PostAsync(client, "/Home/Login", "/Home/Login", login)).Headers.Location);
        using (var scope = factory.Services.CreateScope())
            Assert.False(await scope.ServiceProvider.GetRequiredService<AppDbContext>().Users.AnyAsync(u => u.PasswordHash != null));

        factory.Services.GetRequiredService<IConfiguration>()["Demo:Password"] = TestWebApplicationFactory.DemoPassword;
        await SeedData.InitializeAsync(factory.Services);
        Assert.NotNull((await PostAsync(client, "/Home/Login", "/Home/Login", login)).Headers.Location);
        using var after = factory.Services.CreateScope();
        Assert.Equal(11, await after.ServiceProvider.GetRequiredService<AppDbContext>().Users.CountAsync(u => u.PasswordHash != null));
    }

    [Fact]
    public async Task SaveSla_ValidatesAndStores()
    {
        using var admin = await AdminAsync();
        Dictionary<string, string> Fields(int lowResolve) => new()
        {
            ["sla[0].Priority"] = "3", ["sla[0].ResponseMinutes"] = "15", ["sla[0].ResolveMinutes"] = "120",
            ["sla[1].Priority"] = "2", ["sla[1].ResponseMinutes"] = "30", ["sla[1].ResolveMinutes"] = "480",
            ["sla[2].Priority"] = "1", ["sla[2].ResponseMinutes"] = "120", ["sla[2].ResolveMinutes"] = "1440",
            ["sla[3].Priority"] = "0", ["sla[3].ResponseMinutes"] = "720", ["sla[3].ResolveMinutes"] = lowResolve.ToString()
        };
        async Task<int> LowAsync()
        {
            using var scope = _factory.Services.CreateScope();
            return (await scope.ServiceProvider.GetRequiredService<AppDbContext>().SlaPolicies.AsNoTracking().SingleAsync(x => x.Priority == MaintenancePriority.Low)).ResolveMinutes;
        }

        await PostAsync(admin, "/Admin/Maintenance/SaveSla", "/Admin/Maintenance/DispatchSettings", Fields(10)); // hoàn tất ngắn hơn phản hồi
        Assert.Equal(4320, await LowAsync());
        await PostAsync(admin, "/Admin/Maintenance/SaveSla", "/Admin/Maintenance/DispatchSettings", Fields(5760));
        Assert.Equal(5760, await LowAsync());
        await PostAsync(admin, "/Admin/Maintenance/SaveSla", "/Admin/Maintenance/DispatchSettings", Fields(4320));
    }

    // Người ở hai căn chọn được căn xảy ra sự cố; căn không phải của mình thì bị từ chối.
    [Fact]
    public async Task Report_UsesChosenApartment_AndMoveOutWarnsAboutDebt()
    {
        int secondId, otherId, residentId;
        using (var scope = _factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            var second = await NewApartmentAsync(db);
            otherId = (await NewApartmentAsync(db)).Id;
            var resident = new ApartmentResident
            {
                ApartmentId = second.Id, UserId = (await db.Users.SingleAsync(u => u.Email == "renter3@luxehaven.vn")).Id,
                IsPrimary = true, MoveInDate = VnTime.Today.AddDays(-30), ConfirmedAt = DateTime.UtcNow
            };
            db.ApartmentResidents.Add(resident);
            await db.SaveChangesAsync();
            await scope.ServiceProvider.GetRequiredService<InvoiceGenerator>().GenerateMonthlyInvoiceAsync(second.Id, VnTime.Today);
            (secondId, residentId) = (second.Id, resident.Id);
        }
        using var renter = await LoginAsync("renter3@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        async Task<int> ReportAsync(int apartmentId)
        {
            await PostAsync(renter, "/Tenant/Maintenance/Create", "/Tenant/Maintenance/Create", new()
            {
                ["ApartmentId"] = apartmentId.ToString(), ["CommonArea"] = "false", ["Title"] = "Hỏng đèn", ["Description"] = "Đèn phòng khách không sáng",
                ["Category"] = "1", ["Priority"] = "1"
            });
            using var scope = _factory.Services.CreateScope();
            return await scope.ServiceProvider.GetRequiredService<AppDbContext>().MaintenanceRequests.CountAsync(r => r.ApartmentId == apartmentId);
        }
        Assert.Equal(1, await ReportAsync(secondId));
        Assert.Equal(0, await ReportAsync(otherId));

        using var admin = await AdminAsync();
        var page = $"/Admin/Apartments/Details/{secondId}";
        await PostAsync(admin, "/Admin/Apartments/MoveOut", page, new() { ["residentId"] = residentId.ToString() });
        Assert.Contains("Căn còn nợ", await admin.GetStringAsync(page));
    }

    // ── helpers ──

    // Biểu mẫu bị trả về vì có ô sai vẫn phải giữ mục đang chọn trên thanh bên và trang cha trên đường dẫn.
    [Theory]
    [InlineData("/Admin/Maintenance/Create", "/Admin/Maintenance/Edit", "Sự cố & bảo trì")]
    [InlineData("/Admin/Projects/Create", "/Admin/Projects/Edit", "Khu & toà nhà")]
    [InlineData("/Admin/Buildings/Create", "/Admin/Buildings/Edit", "Khu & toà nhà")]
    [InlineData("/Admin/Invoices/CreateOneOff", "/Admin/Invoices/CreateOneOff", "Hoá đơn")]
    [InlineData("/Admin/Utilities/CreateReading", "/Admin/Utilities/EditReading", "Chỉ số điện, nước")]
    public async Task InvalidForm_KeepsNavigationContext(string page, string post, string section)
    {
        using var admin = await AdminAsync();
        var res = await PostAsync(admin, post, page, new() { ["Title"] = "" });
        Assert.Equal(HttpStatusCode.OK, res.StatusCode);
        var html = WebUtility.HtmlDecode(await res.Content.ReadAsStringAsync());
        Assert.Contains("aria-current=\"page\"", Regex.Match(html, "<a class=\"nav-item\"[^>]*data-tip=\"" + section + "[^>]*>").Value);
        Assert.Matches("<li><a href=\"[^\"]+\">" + section + "</a></li>", html);
    }

    private static async Task<Apartment> NewApartmentAsync(AppDbContext db)
    {
        var code = "N" + Guid.NewGuid().ToString("N")[..6];
        var apt = new Apartment
        {
            Building = new Building { Code = code, ProjectId = (await db.Projects.FirstAsync()).Id },
            FloorNumber = 1, UnitCode = code + "-01.01", Area = 50, Condition = ApartmentCondition.HandedOver
        };
        db.Apartments.Add(apt);
        await db.SaveChangesAsync();
        return apt;
    }

    private static async Task<(Apartment Apt, UtilityType Water)> ApartmentWithReadingAsync(AppDbContext db, int month, decimal current)
    {
        var apt = await NewApartmentAsync(db);
        var water = await db.UtilityTypes.SingleAsync(x => x.Code == "NUOC");
        db.UtilityReadings.Add(new UtilityReading { ApartmentId = apt.Id, UtilityTypeId = water.Id, BillingMonth = month, PreviousReading = 390, CurrentReading = current });
        await db.SaveChangesAsync();
        return (apt, water);
    }

    private async Task<int> ReadingCountAsync(int apartmentId, int month)
    {
        using var scope = _factory.Services.CreateScope();
        return await scope.ServiceProvider.GetRequiredService<AppDbContext>().UtilityReadings.CountAsync(r => r.ApartmentId == apartmentId && r.BillingMonth == month);
    }

    private HttpClient NewClient() => _factory.CreateClient(new WebApplicationFactoryClientOptions { AllowAutoRedirect = false });
    private Task<HttpClient> AdminAsync() => LoginAsync("admin@luxehaven.vn", TestWebApplicationFactory.DemoPassword);

    private async Task<HttpClient> LoginAsync(string email, string password)
    {
        var client = NewClient();
        var res = await PostAsync(client, "/Home/Login", "/Home/Login", new() { ["Email"] = email, ["Password"] = password, ["RememberMe"] = "false" });
        Assert.Equal(HttpStatusCode.Redirect, res.StatusCode);
        return client;
    }

    private static async Task<HttpResponseMessage> PostAsync(HttpClient client, string url, string formPage, Dictionary<string, string> fields) =>
        await client.PostAsync(url, new FormUrlEncodedContent(new Dictionary<string, string>(fields) { ["__RequestVerificationToken"] = await TokenAsync(client, formPage) }));

    private static async Task<string> TokenAsync(HttpClient client, string path)
    {
        var m = TokenRegex.Match(await client.GetStringAsync(path));
        Assert.True(m.Success, $"Không thấy anti-forgery token ở {path}");
        return m.Groups[1].Value;
    }
}

/// <summary>Chạy như người vừa tải mã về, chưa đặt Demo:Password.</summary>
public sealed class NoDemoPasswordFactory : TestWebApplicationFactory
{
    protected override void ConfigureWebHost(Microsoft.AspNetCore.Hosting.IWebHostBuilder builder)
    {
        base.ConfigureWebHost(builder);
        builder.ConfigureAppConfiguration(config => config.AddInMemoryCollection(new Dictionary<string, string?> { ["Demo:Password"] = "" }));
    }
}
