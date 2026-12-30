using System.Net;
using System.Text.RegularExpressions;
using Microsoft.AspNetCore.Identity;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.DependencyInjection.Extensions;
using t.Data;
using t.Infrastructure.Email;
using t.Infrastructure.Residents;
using t.Infrastructure.Time;
using t.Models.Entities;

namespace t.Tests.Integration;

/// <summary>Các lỗi tìm được khi rà ngày 30/12/2026: dữ liệu của người ở trước, thư nhắc nợ, thư mở lại sự cố, quên mật khẩu.</summary>
public sealed class PrivacyAndMailTests : IClassFixture<TestWebApplicationFactory>
{
    private static readonly Regex TokenRegex = new("name=\"__RequestVerificationToken\"[^>]*value=\"([^\"]+)\"", RegexOptions.Compiled);
    private readonly WebApplicationFactory<Program> _factory;
    private readonly Mailbox _mail = new();

    public PrivacyAndMailTests(TestWebApplicationFactory factory) =>
        _factory = factory.WithWebHostBuilder(b => b.ConfigureServices(s =>
        {
            s.RemoveAll<IEmailSender>();
            s.AddSingleton<IEmailSender>(_mail);
        }));

    [Fact]
    public async Task NewResident_SeesOnlyDataSinceMoveIn()
    {
        using var scope = _factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var today = VnTime.Today;
        var apt = await ApartmentAsync(db);
        var owner = await ResidentAsync(scope, apt, today.AddYears(-1));
        var former = await ResidentAsync(scope, apt, today.AddYears(-1), movedOut: today.AddDays(-60));
        var newcomer = await ResidentAsync(scope, apt, today.AddDays(-5));
        var old = InvoiceOf(apt, today.AddDays(-90), Month(today.AddDays(-90)));
        var backfilled = InvoiceOf(apt, today, Month(today.AddDays(-90))); // lập bù sau khi người mới vào, cho kỳ của người cũ
        var mine = InvoiceOf(apt, today, Month(today));
        db.Invoices.AddRange(old, backfilled, mine);
        var oldRequest = RequestOf(apt, former.UserId, "Chuyện riêng của người cũ", DateTime.UtcNow.AddDays(-90));
        // 23 giờ hôm trước ngày vào ở và 1 giờ sáng ngày vào ở theo giờ Việt Nam: cùng một ngày UTC.
        var justBefore = RequestOf(apt, former.UserId, "Báo trước nửa đêm", VnTime.ToUtc(newcomer.MoveInDate.AddHours(-1)));
        var justAfter = RequestOf(apt, owner.UserId, "Báo sau nửa đêm", VnTime.ToUtc(newcomer.MoveInDate.AddHours(1)));
        db.MaintenanceRequests.AddRange(oldRequest, justBefore, justAfter);
        // Phí sửa chữa lập hôm nay cho sự cố của người cũ: ghi chú có tiêu đề và kết quả xử lý của họ.
        var oldRepair = InvoiceOf(apt, today, Month(today));
        oldRepair.MaintenanceRequest = oldRequest;
        var myRepair = InvoiceOf(apt, today, Month(today));
        myRepair.MaintenanceRequest = justAfter;
        db.Invoices.AddRange(oldRepair, myRepair);
        var water = await db.UtilityTypes.FirstAsync(x => x.Method == BillingMethod.ByMeter);
        db.UtilityReadings.Add(new UtilityReading { ApartmentId = apt.Id, UtilityTypeId = water.Id, BillingMonth = Month(today.AddDays(-90)), PreviousReading = 1, CurrentReading = 98765 });
        await db.SaveChangesAsync();

        using var client = await LoginAsync(newcomer.User.Email!);
        foreach (var hidden in new[] { old, backfilled, oldRepair })
        {
            foreach (var page in new[] { "Details", "Pdf", "Qr" })
                Assert.Equal(HttpStatusCode.NotFound, (await client.GetAsync($"/Tenant/Invoices/{page}/{hidden.Id}")).StatusCode);
            var pay = await PostAsync(client, "/Tenant/Invoices/SubmitPayment", "/Tenant/Profile", new() { ["InvoiceId"] = hidden.Id.ToString(), ["Amount"] = "1000", ["Method"] = "BankTransfer" });
            Assert.Equal(HttpStatusCode.NotFound, pay.StatusCode);
        }
        foreach (var hidden in new[] { oldRequest, justBefore })
            Assert.Equal(HttpStatusCode.NotFound, (await client.GetAsync($"/Tenant/Maintenance/Details/{hidden.Id}")).StatusCode);
        Assert.Equal(HttpStatusCode.OK, (await client.GetAsync($"/Tenant/Maintenance/Details/{justAfter.Id}")).StatusCode);
        Assert.Equal(HttpStatusCode.OK, (await client.GetAsync($"/Tenant/Invoices/Details/{mine.Id}")).StatusCode);
        Assert.Equal(HttpStatusCode.OK, (await client.GetAsync($"/Tenant/Invoices/Details/{myRepair.Id}")).StatusCode);
        foreach (var page in new[] { "/Tenant/Dashboard", "/Tenant/Invoices", "/Tenant/Maintenance" })
        {
            var html = WebUtility.HtmlDecode(await client.GetStringAsync(page));
            Assert.DoesNotContain(old.InvoiceNumber, html);
            Assert.DoesNotContain(backfilled.InvoiceNumber, html);
            Assert.DoesNotContain(oldRepair.InvoiceNumber, html);
            Assert.DoesNotContain(oldRequest.Title, html);
        }
        var due = Regex.Match(await client.GetStringAsync("/Tenant/Dashboard"), "due-sum\">([^<]+)<").Groups[1].Value;
        Assert.Equal("2000", Regex.Replace(WebUtility.HtmlDecode(due), @"\D", ""));
        Assert.DoesNotContain("98765", Regex.Replace(await client.GetStringAsync("/Tenant/Utilities"), "[.,]", ""));

        // Người ở suốt từ trước vẫn thấy đủ lịch sử của căn.
        using var ownerClient = await LoginAsync(owner.User.Email!);
        Assert.Equal(HttpStatusCode.OK, (await ownerClient.GetAsync($"/Tenant/Invoices/Details/{old.Id}")).StatusCode);
        Assert.Equal(HttpStatusCode.OK, (await ownerClient.GetAsync($"/Tenant/Maintenance/Details/{oldRequest.Id}")).StatusCode);
        Assert.Contains("98765", Regex.Replace(await ownerClient.GetStringAsync("/Tenant/Utilities"), "[.,]", ""));
    }

    [Fact]
    public async Task Reminder_OneFailedMail_DoesNotStopOthers_AndNobodyIsRemindedTwiceADay()
    {
        using var scope = _factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var people = new List<string>();
        for (var i = 0; i < 3; i++)
        {
            var apt = await ApartmentAsync(db);
            people.Add((await ResidentAsync(scope, apt, VnTime.Today.AddYears(-1))).User.Email!);
            db.Invoices.Add(InvoiceOf(apt, VnTime.Today.AddDays(-4), Month(VnTime.Today.AddDays(-4))));
            await db.SaveChangesAsync();
        }
        var mail = new Mailbox { Broken = people[1] };

        await NotificationReminderService.RunOnceAsync(db, mail, CancellationToken.None);
        Assert.Equal(new[] { 1, 0, 1 }, people.Select(mail.CountTo));

        // Lượt sau trong ngày (kể cả sau khi khởi động lại): chỉ gửi bù người chưa nhận được.
        mail.Broken = null;
        await NotificationReminderService.RunOnceAsync(db, mail, CancellationToken.None);
        Assert.Equal(new[] { 1, 1, 1 }, people.Select(mail.CountTo));
    }

    [Fact]
    public async Task Reminder_ForDebtBeforeMoveIn_DoesNotGoToNewResident()
    {
        using var scope = _factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var issued = VnTime.Today.AddDays(-14); // hạn sau 7 ngày: hôm nay trễ đúng 7 ngày, là ngày nhắc
        var empty = await ApartmentAsync(db);
        var newcomer = await ResidentAsync(scope, empty, VnTime.Today.AddDays(-2));
        var shared = await ApartmentAsync(db);
        var owner = await ResidentAsync(scope, shared, VnTime.Today.AddYears(-1));
        var newHead = await ResidentAsync(scope, shared, VnTime.Today.AddDays(-2));
        // Người ở từ trước nhưng chưa bấm thư mời: email có thể do BQL gõ nhầm nên không được nhận số tiền nợ.
        var unconfirmedOnly = await ApartmentAsync(db);
        var unconfirmed = await ResidentAsync(scope, unconfirmedOnly, VnTime.Today.AddYears(-1));
        unconfirmed.ConfirmedAt = null;
        await ResidentAsync(scope, unconfirmedOnly, VnTime.Today.AddDays(-2));
        // Phí sửa chữa cho sự cố có trước khi người mới vào.
        var repair = InvoiceOf(empty, VnTime.Today.AddDays(-1), Month(VnTime.Today.AddDays(-1)));
        repair.DueDate = VnTime.Today.AddDays(3);
        repair.MaintenanceRequest = RequestOf(empty, owner.UserId, "Sự cố của người cũ", DateTime.UtcNow.AddDays(-30));
        db.Invoices.AddRange(InvoiceOf(empty, issued, Month(issued)), InvoiceOf(shared, issued, Month(issued)), InvoiceOf(unconfirmedOnly, issued, Month(issued)), repair);
        await db.SaveChangesAsync();
        var mail = new Mailbox();

        await NotificationReminderService.RunOnceAsync(db, mail, CancellationToken.None);

        Assert.Equal(0, mail.CountTo(newcomer.User.Email!));
        Assert.Equal(0, mail.CountTo(newHead.User.Email!));
        Assert.Equal(0, mail.CountTo(unconfirmed.User.Email!));
        Assert.Equal(1, mail.CountTo(owner.User.Email!));
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public async Task Reopening_NotifiesTechnician_AndManagerWhenResidentReports(bool byResident)
    {
        using var scope = _factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var apt = await ApartmentAsync(db);
        var resident = await ResidentAsync(scope, apt, VnTime.Today.AddYears(-1));
        var r = RequestOf(apt, resident.UserId, "Ổ cắm mất điện", DateTime.UtcNow.AddHours(-3));
        r.Status = MaintenanceStatus.Resolved;
        r.ResolutionNote = "Đã thay";
        r.AssignedToId = (await db.Users.FirstAsync(u => u.Email == "tho.dien@luxehaven.vn")).Id;
        r.History.Add(new MaintenanceStatusChange { ToStatus = MaintenanceStatus.Resolved, ChangedAt = DateTime.UtcNow.AddHours(-1) });
        db.MaintenanceRequests.Add(r);
        await db.SaveChangesAsync();

        var area = byResident ? "Tenant" : "Admin";
        using var client = await LoginAsync(byResident ? resident.User.Email! : "quanly@luxehaven.vn");
        await PostAsync(client, $"/{area}/Maintenance/ChangeStatus/{r.Id}", $"/{area}/Maintenance/Details/{r.Id}", new() { ["status"] = "InProgress", ["note"] = "Vẫn <b>chập chờn</b>" });

        var toTechnician = Assert.Single(_mail.To("tho.dien@luxehaven.vn"));
        Assert.Contains(r.RequestNumber, toTechnician.Subject);
        Assert.Contains("Vẫn <b>chập chờn</b>", WebUtility.HtmlDecode(toTechnician.Html));
        Assert.DoesNotContain("<b>chập", toTechnician.Html); // lý do do người dùng gõ phải được mã hoá
        Assert.Equal(byResident ? 1 : 0, _mail.CountTo("quanly@luxehaven.vn"));
    }

    [Fact]
    public async Task ForgotPassword_SendsAtMostThreeMailsPerMailbox()
    {
        using var client = NewClient();
        for (var i = 0; i < 6; i++)
        {
            var res = await PostAsync(client, "/Home/ForgotPassword", "/Home/ForgotPassword", new() { ["Email"] = i % 2 == 0 ? "renter@luxehaven.vn" : "RENTER@luxehaven.vn" });
            Assert.Contains("Kiểm tra hộp thư", WebUtility.HtmlDecode(await res.Content.ReadAsStringAsync()));
        }
        await PostAsync(client, "/Home/ForgotPassword", "/Home/ForgotPassword", new() { ["Email"] = "renter2@luxehaven.vn" });

        Assert.Equal(3, _mail.CountTo("renter@luxehaven.vn"));
        Assert.Equal(1, _mail.CountTo("renter2@luxehaven.vn"));
    }

    [Fact]
    public async Task ResetPassword_WithBadToken_DoesNotRevealWhetherEmailExists()
    {
        using var client = NewClient();
        var messages = new List<string>();
        foreach (var email in new[] { "renter@luxehaven.vn", "khong-co@luxehaven.vn" })
        {
            var res = await PostAsync(client, "/Home/ResetPassword", "/Home/ForgotPassword", new()
                { ["Email"] = email, ["Token"] = "sai", ["NewPassword"] = "MatKhau@123", ["ConfirmPassword"] = "MatKhau@123" });
            messages.Add(Regex.Match(WebUtility.HtmlDecode(await res.Content.ReadAsStringAsync()), "<li>([^<]+)</li>").Groups[1].Value);
        }
        Assert.Contains("không hợp lệ hoặc đã hết hạn", messages[0]);
        Assert.Equal(messages[0], messages[1]);
    }

    // ── helpers ──

    private sealed class Mailbox : IEmailSender
    {
        private readonly List<(string To, string Subject, string Html)> _sent = new();
        public string? Broken { get; set; }

        public Task SendAsync(string to, string subject, string htmlBody, CancellationToken ct = default)
        {
            if (Broken != null && to.Contains(Broken)) throw new InvalidOperationException("Hộp thư hỏng");
            lock (_sent) _sent.Add((to, subject, htmlBody));
            return Task.CompletedTask;
        }

        public List<(string To, string Subject, string Html)> To(string email)
        {
            lock (_sent) return _sent.Where(m => m.To.Contains(email, StringComparison.OrdinalIgnoreCase)).ToList();
        }

        public int CountTo(string email) => To(email).Count;
    }

    private static int Month(DateTime d) => d.Year * 100 + d.Month;
    private static string Code() => Guid.NewGuid().ToString("N")[..8];

    private static async Task<Apartment> ApartmentAsync(AppDbContext db)
    {
        var code = "R" + Code();
        var apt = new Apartment
        {
            Building = new Building { Code = code, ProjectId = (await db.Projects.FirstAsync()).Id },
            FloorNumber = 1, UnitCode = code + "-01.01", Area = 50, Condition = ApartmentCondition.HandedOver
        };
        db.Apartments.Add(apt);
        await db.SaveChangesAsync();
        return apt;
    }

    /// <summary>Người đăng nhập được; người đang ở vào sau cùng làm đại diện (CSDL bắt căn có người luôn có đúng một đại diện).</summary>
    private static async Task<ApartmentResident> ResidentAsync(IServiceScope scope, Apartment apt, DateTime moveIn, DateTime? movedOut = null)
    {
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        await using var tx = db.Database.IsRelational() ? await db.Database.BeginTransactionAsync() : null;
        if (movedOut == null)
            foreach (var other in await db.ApartmentResidents.Where(x => x.ApartmentId == apt.Id && x.IsPrimary).ToListAsync()) other.IsPrimary = false;
        await db.SaveChangesAsync();
        var r = new ApartmentResident
        {
            ApartmentId = apt.Id, User = PendingAccounts.New("Người thử", "0900000001", $"nguoi.{Code()}@example.invalid", null),
            Role = ResidentRole.Tenant, IsPrimary = movedOut == null, MoveInDate = moveIn, MoveOutDate = movedOut, ConfirmedAt = DateTime.UtcNow
        };
        db.ApartmentResidents.Add(r);
        await db.SaveChangesAsync();
        if (tx != null) await tx.CommitAsync();
        var users = scope.ServiceProvider.GetRequiredService<UserManager<AppUser>>();
        Assert.True((await users.AddPasswordAsync(r.User, TestWebApplicationFactory.DemoPassword)).Succeeded);
        Assert.True((await users.AddToRoleAsync(r.User, SeedData.RoleTenant)).Succeeded);
        return r;
    }

    private static Invoice InvoiceOf(Apartment apt, DateTime issued, int month) => new()
    {
        InvoiceNumber = "T-" + Code(), ApartmentId = apt.Id, Kind = InvoiceKind.OneOff, BillingMonth = month, IssueDate = issued, DueDate = issued.AddDays(7),
        SubTotal = 1000, Total = 1000, Balance = 1000, Status = InvoiceStatus.Issued
    };

    private static MaintenanceRequest RequestOf(Apartment apt, string reporterId, string title, DateTime reportedAt) => new()
    {
        RequestNumber = "T-" + Code(), ApartmentId = apt.Id, ReporterId = reporterId, Title = title, Description = title, Status = MaintenanceStatus.Open, ReportedAt = reportedAt
    };

    private HttpClient NewClient() => _factory.CreateClient(new WebApplicationFactoryClientOptions { AllowAutoRedirect = false });

    private async Task<HttpClient> LoginAsync(string email)
    {
        var client = NewClient();
        var res = await PostAsync(client, "/Home/Login", "/Home/Login", new() { ["Email"] = email, ["Password"] = TestWebApplicationFactory.DemoPassword, ["RememberMe"] = "false" });
        Assert.Equal(HttpStatusCode.Redirect, res.StatusCode);
        return client;
    }

    private static async Task<HttpResponseMessage> PostAsync(HttpClient client, string url, string formPage, Dictionary<string, string> fields)
    {
        var m = TokenRegex.Match(await client.GetStringAsync(formPage));
        Assert.True(m.Success, $"Không thấy anti-forgery token ở {formPage}");
        return await client.PostAsync(url, new FormUrlEncodedContent(new Dictionary<string, string>(fields) { ["__RequestVerificationToken"] = m.Groups[1].Value }));
    }
}
