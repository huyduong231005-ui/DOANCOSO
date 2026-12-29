using System.Net;
using System.Text;
using System.Text.RegularExpressions;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Identity;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using t.Data;
using t.Infrastructure.Residents;
using t.Infrastructure.Time;
using t.Models.Entities;

namespace t.Tests.Integration;

/// <summary>Hợp đồng của cư dân: ký với ban quản lý, hoặc người thuê ký với chủ căn.</summary>
public sealed class ContractFlowTests(TestWebApplicationFactory factory) : IClassFixture<TestWebApplicationFactory>
{
    private static readonly Regex TokenRegex = new("name=\"__RequestVerificationToken\"[^>]*value=\"([^\"]+)\"", RegexOptions.Compiled);
    private static readonly DateTime Today = VnTime.Today;

    [Fact]
    public async Task LeaseFromOwner_StoresLandlordAndTerm_AndReusesSameLandlord()
    {
        using var admin = await AdminAsync();
        var (first, second) = (await ResidentAsync(ResidentRole.Tenant), await ResidentAsync(ResidentRole.Tenant));
        var (owner, phone) = ("Chủ căn " + Guid.NewGuid().ToString("N")[..8], "0912" + Random.Shared.Next(100000, 999999));

        var page = await FollowAsync(admin, await SaveAsync(admin, first, Lease(owner, phone)));
        Assert.Contains("Thời hạn 2 năm", page);
        Assert.Contains(owner, page);
        // Cùng tên, cùng số (viết cách khác) là cùng một chủ căn, không thêm người thứ hai.
        await SaveAsync(admin, second, Lease(owner, phone.Insert(4, " ")));

        var a = Assert.Single(await ContractsAsync(first));
        var b = Assert.Single(await ContractsAsync(second));
        Assert.Equal((Today, Today.AddYears(2).AddDays(-1), 12_000_000m), (a.StartDate, a.EndDate, a.MonthlyRent));
        Assert.NotNull(a.LandlordId);
        Assert.Equal(a.LandlordId, b.LandlordId);
        Assert.Contains(a.Number, await admin.GetStringAsync($"/Admin/Contracts/Details/{a.Id}"));
    }

    [Fact]
    public async Task OwnerContract_CanBeOpenEnded_ButLeaseNeedsEndDate()
    {
        using var admin = await AdminAsync();
        var (owner, tenant) = (await ResidentAsync(ResidentRole.Owner), await ResidentAsync(ResidentRole.Tenant));
        await SaveAsync(admin, owner, new() { ["EndDate"] = "" });
        await SaveAsync(admin, tenant, new() { ["EndDate"] = "" });

        var c = Assert.Single(await ContractsAsync(owner));
        Assert.Null(c.EndDate);
        Assert.Null(c.LandlordId);
        Assert.Empty(await ContractsAsync(tenant));
    }

    [Fact]
    public async Task InvalidContracts_AreRejected()
    {
        using var admin = await AdminAsync();
        var tenant = await ResidentAsync(ResidentRole.Tenant);
        await SaveAsync(admin, tenant, new() { ["Number"] = "TRUNG-" + tenant });
        var saved = Assert.Single(await ContractsAsync(tenant));

        // Trùng thời gian; trùng số; kết thúc trước khi bắt đầu.
        await SaveAsync(admin, tenant, new() { ["StartDate"] = Iso(saved.EndDate!.Value), ["EndDate"] = Iso(saved.EndDate.Value.AddYears(1)) });
        await SaveAsync(admin, tenant, new() { ["Number"] = saved.Number, ["StartDate"] = Iso(saved.EndDate.Value.AddDays(1)), ["EndDate"] = Iso(saved.EndDate.Value.AddYears(1)) });
        Assert.Single(await ContractsAsync(tenant));

        var other = await ResidentAsync(ResidentRole.Tenant);
        await SaveAsync(admin, other, new() { ["StartDate"] = Iso(Today), ["EndDate"] = Iso(Today.AddDays(-1)) });
        await SaveAsync(admin, other, new() { ["FromOwner"] = "true", ["LandlordName"] = "" });
        Assert.Empty(await ContractsAsync(other));

        // Thành viên trong hộ không ký riêng; chủ sở hữu không thuê lại từ chủ căn.
        var (member, owner) = (await ResidentAsync(ResidentRole.Member), await ResidentAsync(ResidentRole.Owner));
        await SaveAsync(admin, member, new());
        await SaveAsync(admin, owner, Lease("Người khác", "0900000009"));
        Assert.Empty(await ContractsAsync(member));
        Assert.Empty(await ContractsAsync(owner));
    }

    [Fact]
    public async Task Renewal_ContinuesAfterOldContract_AndClearsLapsedList()
    {
        using var admin = await AdminAsync();
        var tenant = await ResidentAsync(ResidentRole.Tenant, Today.AddYears(-1).AddDays(-10));
        await SaveAsync(admin, tenant, new() { ["StartDate"] = Iso(Today.AddYears(-1).AddDays(-10)), ["EndDate"] = Iso(Today.AddDays(-11)) });
        var old = Assert.Single(await ContractsAsync(tenant));
        var unit = await UnitCodeAsync(tenant);
        Assert.Contains(unit, await admin.GetStringAsync($"/Admin/Contracts?view=Lapsed&q={unit}"));

        var form = await admin.GetStringAsync($"/Admin/Contracts/Create?residentId={tenant}&renewId={old.Id}");
        Assert.Contains($"value=\"{Iso(Today.AddDays(-10))}\"", Regex.Match(form, "<input[^>]*name=\"StartDate\"[^>]*>").Value);
        await SaveAsync(admin, tenant, new() { ["StartDate"] = Iso(Today.AddDays(-10)), ["EndDate"] = Iso(Today.AddDays(-11).AddYears(1)) });

        Assert.Equal(2, (await ContractsAsync(tenant)).Count);
        Assert.DoesNotContain($">{unit}<", await admin.GetStringAsync($"/Admin/Contracts?view=Lapsed&q={unit}"));
    }

    [Fact]
    public async Task EndingEarly_NeedsReasonAndPastDate_AndMoveOutEndsTheRest()
    {
        using var admin = await AdminAsync();
        var (tenant, leaver) = (await ResidentAsync(ResidentRole.Tenant, Today.AddDays(-30)), await ResidentAsync(ResidentRole.Tenant, Today.AddDays(-30)));
        foreach (var r in new[] { tenant, leaver })
            await SaveAsync(admin, r, new() { ["StartDate"] = Iso(Today.AddDays(-30)), ["EndDate"] = Iso(Today.AddDays(300)) });
        var c = Assert.Single(await ContractsAsync(tenant));
        var page = $"/Admin/Contracts/Details/{c.Id}";
        Task EndAsync(DateTime on, string reason) => PostAsync(admin, "/Admin/Contracts/End", page, new() { ["id"] = c.Id.ToString(), ["endedOn"] = Iso(on), ["reason"] = reason });

        await EndAsync(Today, "");
        await EndAsync(Today.AddDays(1), "Trả nhà sớm");
        await EndAsync(Today.AddDays(-31), "Trả nhà sớm");
        Assert.Null(Assert.Single(await ContractsAsync(tenant)).EndedOn);
        await EndAsync(Today.AddDays(-1), "Trả nhà sớm");
        Assert.Equal(Today.AddDays(-1), Assert.Single(await ContractsAsync(tenant)).EndedOn);

        await PostAsync(admin, "/Admin/Apartments/MoveOut", $"/Admin/Apartments/Details/{await ApartmentIdAsync(leaver)}", new() { ["residentId"] = leaver.ToString() });
        var closed = Assert.Single(await ContractsAsync(leaver));
        Assert.Equal(Today, closed.EndedOn);
        Assert.False(string.IsNullOrWhiteSpace(closed.EndReason));
        // Người đã chuyển đi không lập được hợp đồng mới.
        Assert.Equal(HttpStatusCode.NotFound, (await admin.GetAsync($"/Admin/Contracts/Create?residentId={leaver}")).StatusCode);
    }

    [Fact]
    public async Task Scan_OpensOnlyForSignerAndManager_AndRejectsHtml()
    {
        using var admin = await AdminAsync();
        var signer = await ResidentAsync(ResidentRole.Tenant, login: true);
        await SaveAsync(admin, signer, new(), ("gia.pdf", "<!doctype html><script>alert(1)</script>"));
        Assert.Empty(await ContractsAsync(signer));

        await SaveAsync(admin, signer, new(), ("hop-dong.pdf", "%PDF-1.7 bản quét thử"));
        var c = Assert.Single(await ContractsAsync(signer));
        var env = factory.Services.GetRequiredService<IWebHostEnvironment>();
        var file = Assert.Single(Directory.GetFiles(env.ContentRootPath, c.ScanPath!, SearchOption.AllDirectories));
        try
        {
            Assert.False(file.StartsWith(env.WebRootPath, StringComparison.OrdinalIgnoreCase));
            var scan = await admin.GetAsync($"/Admin/Contracts/Scan/{c.Id}");
            Assert.Equal((HttpStatusCode.OK, "application/pdf"), (scan.StatusCode, scan.Content.Headers.ContentType?.MediaType));

            var own = $"/Tenant/Profile/ContractScan/{c.Id}";
            using var me = await LoginAsync(EmailOf(signer), TestWebApplicationFactory.DemoPassword);
            using var neighbour = await LoginAsync("renter4@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
            using var guest = NewClient();
            Assert.Equal(HttpStatusCode.OK, (await me.GetAsync(own)).StatusCode);
            Assert.Contains(own, await me.GetStringAsync("/Tenant/Profile"));
            Assert.Equal(HttpStatusCode.NotFound, (await neighbour.GetAsync(own)).StatusCode);
            Assert.NotEqual(HttpStatusCode.OK, (await neighbour.GetAsync($"/Admin/Contracts/Scan/{c.Id}")).StatusCode);
            Assert.Equal(HttpStatusCode.Redirect, (await guest.GetAsync(own)).StatusCode);
            Assert.Equal(HttpStatusCode.NotFound, (await guest.GetAsync($"/App_Data/hop-dong/{c.ScanPath}")).StatusCode);
        }
        finally { File.Delete(file); }
    }

    [Theory]
    [InlineData("Current")]
    [InlineData("Expiring")]
    [InlineData("Lapsed")]
    [InlineData("Missing")]
    [InlineData("Closed")]
    public async Task EveryList_Renders(string view)
    {
        using var admin = await AdminAsync();
        Assert.Contains("Thêm hợp đồng", await admin.GetStringAsync($"/Admin/Contracts?view={view}&q=a&page=1"));
    }

    // Liên kết ở trang Chờ duyệt từng dùng mã thanh toán nên mở nhầm hoá đơn khác.
    [Fact]
    public async Task PendingPayments_LinkToTheirOwnInvoice()
    {
        int invoiceId;
        string number;
        using (var scope = factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            var invoice = await db.Invoices.Where(i => i.Status == InvoiceStatus.Issued && !i.Payments.Any()).OrderByDescending(i => i.Id).FirstAsync();
            db.Payments.Add(new Payment { InvoiceId = invoice.Id, PaymentNumber = "TT-" + Guid.NewGuid().ToString("N")[..10], Amount = 1000, Status = PaymentStatus.Pending, PaidAt = DateTime.UtcNow });
            await db.SaveChangesAsync();
            (invoiceId, number) = (invoice.Id, invoice.InvoiceNumber);
        }
        using var admin = await AdminAsync();
        Assert.Contains($"href=\"/Admin/Invoices/Details/{invoiceId}\">{number}<", await admin.GetStringAsync("/Admin/Invoices/PendingPayments"));
    }

    [PgFact]
    public async Task TwoManagersAtOnce_CannotCreateOverlappingContracts()
    {
        var tenant = await ResidentAsync(ResidentRole.Tenant);
        using var one = await AdminAsync();
        using var two = await AdminAsync();
        await Task.WhenAll(SaveAsync(one, tenant, new() { ["Number"] = $"A-{tenant}" }), SaveAsync(two, tenant, new() { ["Number"] = $"B-{tenant}" }));
        Assert.Single(await ContractsAsync(tenant));
    }

    // ── helpers ──

    private static string Iso(DateTime d) => d.ToString("yyyy-MM-dd");
    private static string EmailOf(int residentId) => $"hopdong{residentId}@example.invalid";

    private static Dictionary<string, string> Lease(string owner, string phone) => new()
    {
        ["FromOwner"] = "true", ["LandlordName"] = owner, ["LandlordPhone"] = phone, ["MonthlyRent"] = "12000000", ["EndDate"] = Iso(Today.AddYears(2).AddDays(-1))
    };

    private async Task<int> ResidentAsync(ResidentRole role, DateTime? movedIn = null, bool login = false)
    {
        using var scope = factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var code = "H" + Guid.NewGuid().ToString("N")[..6];
        var r = new ApartmentResident
        {
            Apartment = new Apartment
            {
                Building = new Building { Code = code, ProjectId = (await db.Projects.FirstAsync()).Id },
                FloorNumber = 1, UnitCode = code + "-01.01", Area = 50, Condition = ApartmentCondition.HandedOver
            },
            User = PendingAccounts.New("Người " + code, null, null, null), Role = role, IsPrimary = true, MoveInDate = movedIn ?? Today,
            ConfirmedAt = login ? DateTime.UtcNow : null
        };
        db.ApartmentResidents.Add(r);
        await db.SaveChangesAsync();
        if (!login) return r.Id;

        var users = scope.ServiceProvider.GetRequiredService<UserManager<AppUser>>();
        var u = (await users.FindByIdAsync(r.UserId))!;
        (u.UserName, u.Email, u.EmailConfirmed) = (EmailOf(r.Id), EmailOf(r.Id), true);
        Assert.True((await users.UpdateAsync(u)).Succeeded);
        Assert.True((await users.AddPasswordAsync(u, TestWebApplicationFactory.DemoPassword)).Succeeded);
        Assert.True((await users.AddToRoleAsync(u, SeedData.RoleTenant)).Succeeded);
        return r.Id;
    }

    private async Task<List<Contract>> ContractsAsync(int residentId)
    {
        using var scope = factory.Services.CreateScope();
        return await scope.ServiceProvider.GetRequiredService<AppDbContext>().Contracts.AsNoTracking().Where(c => c.ResidentId == residentId).OrderBy(c => c.StartDate).ToListAsync();
    }

    private async Task<int> ApartmentIdAsync(int residentId)
    {
        using var scope = factory.Services.CreateScope();
        return await scope.ServiceProvider.GetRequiredService<AppDbContext>().ApartmentResidents.Where(r => r.Id == residentId).Select(r => r.ApartmentId).SingleAsync();
    }

    private async Task<string> UnitCodeAsync(int residentId)
    {
        using var scope = factory.Services.CreateScope();
        return await scope.ServiceProvider.GetRequiredService<AppDbContext>().ApartmentResidents.Where(r => r.Id == residentId).Select(r => r.Apartment.UnitCode).SingleAsync();
    }

    /// <summary>Gửi form lập hợp đồng: mặc định ký với ban quản lý một năm từ hôm nay, ô nào cần khác thì truyền vào.</summary>
    private static async Task<HttpResponseMessage> SaveAsync(HttpClient client, int residentId, Dictionary<string, string> changes, (string Name, string Content)? scan = null)
    {
        var fields = new Dictionary<string, string>
        {
            ["Id"] = "0", ["ResidentId"] = residentId.ToString(), ["Number"] = "HD-" + Guid.NewGuid().ToString("N")[..12], ["FromOwner"] = "false",
            ["StartDate"] = Iso(Today), ["EndDate"] = Iso(Today.AddYears(1).AddDays(-1)), ["__RequestVerificationToken"] = await TokenAsync(client, "/Admin/Maintenance/Create")
        };
        using var form = new MultipartFormDataContent();
        foreach (var (key, value) in fields.Concat(changes).GroupBy(x => x.Key).Select(g => g.Last())) form.Add(new StringContent(value), key);
        if (scan is { } s) form.Add(new ByteArrayContent(Encoding.UTF8.GetBytes(s.Content)), "Scan", s.Name);
        return await client.PostAsync("/Admin/Contracts/Edit", form);
    }

    private static async Task<string> FollowAsync(HttpClient client, HttpResponseMessage response)
    {
        Assert.Equal(HttpStatusCode.Redirect, response.StatusCode);
        return WebUtility.HtmlDecode(await client.GetStringAsync(response.Headers.Location));
    }

    private HttpClient NewClient() => factory.CreateClient(new WebApplicationFactoryClientOptions { AllowAutoRedirect = false });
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
