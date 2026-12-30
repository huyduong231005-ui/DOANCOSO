using System.Net;
using System.Text.RegularExpressions;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Identity;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.AspNetCore.Routing;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using t.Data;
using t.Infrastructure.Maintenance;
using t.Infrastructure.Residents;
using t.Infrastructure.Time;
using t.Models.Entities;

namespace t.Tests.Integration;

/// <summary>Phân quyền báo cáo và điện nước, ảnh sự cố, tên trên hợp đồng, ngày vào ở, thư viện biểu đồ.</summary>
/// <remarks>Chạy ở chế độ Development: chỉ chế độ này có đường dự phòng tự phục vụ mọi tệp trong wwwroot.</remarks>
public sealed class AccessAndRecordTests(DevelopmentWebApplicationFactory factory) : IClassFixture<DevelopmentWebApplicationFactory>
{
    private static readonly Regex TokenRegex = new("name=\"__RequestVerificationToken\"[^>]*value=\"([^\"]+)\"", RegexOptions.Compiled);
    private static readonly byte[] Png = Convert.FromBase64String("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==");

    [Fact]
    public async Task RevokedPermission_BlocksReportsAndUtilities()
    {
        using var manager = await LoginAsync("quanly@luxehaven.vn");
        var typeId = await WithDbAsync(db => db.UtilityTypes.Select(x => x.Id).FirstAsync());
        var money = new[] { "/Admin/Reports/Finance", "/Admin/Reports/Arrears", "/Admin/Utilities", "/Admin/Utilities/Bulk", "/Admin/Utilities/Types", $"/Admin/Utilities/EditType/{typeId}" };
        foreach (var url in money) Assert.Equal(HttpStatusCode.OK, (await manager.GetAsync(url)).StatusCode);

        var removed = await RevokeAsync("invoices.issue");
        try
        {
            // Còn quyền xem thì mở được trang nhưng không sửa được đơn giá.
            Assert.Equal(HttpStatusCode.OK, (await manager.GetAsync("/Admin/Utilities/Types")).StatusCode);
            AssertDenied(await PostAsync(manager, "/Admin/Utilities/EditType", $"/Admin/Utilities/EditType/{typeId}",
                new() { ["Id"] = typeId.ToString(), ["Code"] = "X", ["Name"] = "X", ["DefaultRate"] = "1" }));

            removed.AddRange(await RevokeAsync("invoices.view"));
            foreach (var url in money) AssertDenied(await manager.GetAsync(url));
            var home = await manager.GetStringAsync("/Admin/Dashboard");
            foreach (var link in new[] { "/Admin/Utilities", "/Admin/Reports/Finance", "/Admin/Reports/Arrears", "revenueMonthChart" }) Assert.DoesNotContain(link, home);
            Assert.DoesNotContain("/Admin/Reports/Finance", await manager.GetStringAsync("/Admin/Reports/Occupancy"));

            removed.AddRange(await RevokeAsync("apartments.view"));
            removed.AddRange(await RevokeAsync("maintenance.manage"));
            AssertDenied(await manager.GetAsync("/Admin/Reports/Occupancy"));
            AssertDenied(await manager.GetAsync("/Admin/Reports/Maintenance"));
            Assert.DoesNotContain("/Admin/Reports", await manager.GetStringAsync("/Admin/Dashboard"));
        }
        finally
        {
            await WithDbAsync(async db =>
            {
                db.RolePermissions.AddRange(removed.Select(x => new RolePermission { RoleId = x.RoleId, PermissionId = x.PermissionId }));
                return await db.SaveChangesAsync();
            });
        }
    }

    [Fact]
    public async Task IncidentPhoto_OpensOnlyForPeopleOfThatRequest()
    {
        var root = factory.Services.GetRequiredService<IWebHostEnvironment>().WebRootPath;
        var url = $"/uploads/maintenance/{DateTime.UtcNow:yyyyMM}/{Guid.NewGuid():N}.png";
        var path = Path.Combine(root, url.TrimStart('/'));
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        await File.WriteAllBytesAsync(path, Png);
        try
        {
            var reporter = await ResidentAsync();
            var housemate = await ResidentAsync(reporter.ApartmentId);
            var stranger = await ResidentAsync();
            var clients = new Dictionary<string, HttpClient>();
            foreach (var email in new[] { reporter.User.Email!, housemate.User.Email!, stranger.User.Email!, "tho.dien@luxehaven.vn", "tho.nuoc@luxehaven.vn", "quanly@luxehaven.vn" })
                clients[email] = await LoginAsync(email);
            using var guest = NewClient();

            // Vừa tải lên, chưa gửi yêu cầu: người đang điền biểu mẫu phải xem trước được, khách thì không.
            Assert.Equal(HttpStatusCode.OK, (await clients[reporter.User.Email!].GetAsync(url)).StatusCode);
            Assert.NotEqual(HttpStatusCode.OK, (await guest.GetAsync(url)).StatusCode);

            var requestId = await WithDbAsync(async db =>
            {
                var r = new MaintenanceRequest
                {
                    RequestNumber = "T-" + Code(), ApartmentId = reporter.ApartmentId, ReporterId = reporter.UserId, Title = "Ổ cắm cháy", Description = "Ổ cắm cháy",
                    Status = MaintenanceStatus.Acknowledged, ReportedAt = DateTime.UtcNow, AssignedToId = (await db.Users.FirstAsync(u => u.Email == "tho.dien@luxehaven.vn")).Id
                };
                r.Photos.Add(new MaintenancePhoto { Url = url, Stage = MaintenancePhotoStage.Report });
                db.MaintenanceRequests.Add(r);
                await db.SaveChangesAsync();
                return r.Id;
            });

            async Task<string> OpenedByAsync(string address)
            {
                var opened = new List<string>();
                foreach (var (email, client) in clients)
                    if ((await client.GetAsync(address)).StatusCode == HttpStatusCode.OK) opened.Add(email);
                return string.Join(",", opened);
            }
            Assert.Equal($"{reporter.User.Email},{housemate.User.Email},tho.dien@luxehaven.vn,quanly@luxehaven.vn", await OpenedByAsync(url));
            var res = await clients[reporter.User.Email!].GetAsync(url);
            Assert.Equal("image/png", res.Content.Headers.ContentType!.MediaType);
            Assert.True(res.Headers.CacheControl!.Private);
            Assert.Equal(Png, await res.Content.ReadAsByteArrayAsync());

            // Windows không phân biệt hoa thường và bỏ qua dấu thừa trong đường dẫn: các cách viết khác không được lách.
            var other = clients[stranger.User.Email!];
            foreach (var trick in new[] { url.Replace("maintenance", "MAINTENANCE"), url.ToUpperInvariant(), url + ".", url + "%20", url.Replace("maintenance/", "maintenance//"),
                         url.Replace("maintenance/", "maintenance/%2e/"), url.Replace("maintenance/", "x/%2e%2e/maintenance/"), url.Replace("maintenance/", "maintenance%5c"), "/" + url, url.Replace("uploads/", "uploads./"), url.Replace("uploads/", "uploads%20/"), url.Replace("/uploads/", "/%2e/uploads/") })
            {
                Assert.NotEqual(HttpStatusCode.OK, (await other.GetAsync("http://localhost" + trick)).StatusCode);
                Assert.NotEqual(HttpStatusCode.OK, (await guest.GetAsync("http://localhost" + trick)).StatusCode);
            }

            // Biết địa chỉ rồi gắn ảnh của người khác vào yêu cầu của mình cũng không mở được.
            await WithDbAsync(async db =>
            {
                var mine = new MaintenanceRequest { RequestNumber = "T-" + Code(), ApartmentId = stranger.ApartmentId, ReporterId = stranger.UserId, Title = "Thử", Description = "Thử", ReportedAt = DateTime.UtcNow };
                mine.Photos.Add(new MaintenancePhoto { Url = url, Stage = MaintenancePhotoStage.Report });
                db.MaintenanceRequests.Add(mine);
                return await db.SaveChangesAsync();
            });
            Assert.NotEqual(HttpStatusCode.OK, (await other.GetAsync(url)).StatusCode);

            // Yêu cầu bị xoá thì ảnh không trở lại thành "chưa gắn với yêu cầu nào".
            await WithDbAsync(async db =>
            {
                db.MaintenanceRequests.Remove(await db.MaintenanceRequests.FirstAsync(r => r.Id == requestId));
                return await db.SaveChangesAsync();
            });
            Assert.Equal("quanly@luxehaven.vn", await OpenedByAsync(url));
            foreach (var c in clients.Values) c.Dispose();
        }
        finally { File.Delete(path); }
    }

    /// <summary>Ảnh có sẵn lúc build từng nằm trong danh mục tệp tĩnh, nên mở được mà không qua kiểm quyền.</summary>
    [Fact]
    public void UploadedPhotos_AreNotServedAsStaticAssets()
    {
        var patterns = factory.Services.GetServices<EndpointDataSource>().SelectMany(s => s.Endpoints).OfType<RouteEndpoint>().Select(e => e.RoutePattern.RawText ?? "");
        Assert.DoesNotContain(patterns, p => p.TrimStart('/').StartsWith("uploads/", StringComparison.OrdinalIgnoreCase) && !p.Contains('{'));
    }

    [Fact]
    public void PhotosFrom_RejectsLinksToOtherSites()
    {
        var photos = MaintenanceWorkflow.PhotosFrom("https://trang-khac.example/a.jpg,http://trang-khac.example/b.jpg,//trang-khac.example/c.jpg,/uploads/maintenance/202612/a.jpg", MaintenancePhotoStage.Report, "u");
        Assert.Equal("/uploads/maintenance/202612/a.jpg", Assert.Single(photos).Url);
    }

    [Fact]
    public async Task NameOnContract_CannotBeChangedByResident()
    {
        var signed = await ResidentAsync();
        var landlord = await ResidentAsync();
        var free = await ResidentAsync();
        var invited = await ResidentAsync(activated: false);
        await WithDbAsync(async db =>
        {
            db.Contracts.AddRange(
                new Contract { Number = "HD-" + Code(), ResidentId = signed.Id, LandlordId = landlord.UserId, StartDate = VnTime.Today, EndDate = VnTime.Today.AddYears(1), MonthlyRent = 1000 },
                new Contract { Number = "HD-" + Code(), ResidentId = invited.Id, StartDate = VnTime.Today, EndDate = VnTime.Today.AddYears(1) });
            return await db.SaveChangesAsync();
        });

        foreach (var (person, name) in new[] { (signed, "Người thử"), (landlord, "Người thử"), (free, "Tên Mới") })
        {
            using var client = await LoginAsync(person.User.Email!);
            await PostAsync(client, "/Tenant/Profile", "/Tenant/Profile", new() { ["FullName"] = "Tên Mới", ["Email"] = person.User.Email!, ["Phone"] = "0987654321" });
            var saved = await WithDbAsync(db => db.Users.FirstAsync(u => u.Id == person.UserId));
            Assert.Equal((name, "0987654321"), (saved.FullName, saved.PhoneNumber));
        }

        // Hợp đồng lập trước khi người thuê kích hoạt tài khoản: trang kích hoạt cũng không đổi được tên.
        using var scope = factory.Services.CreateScope();
        var token = scope.ServiceProvider.GetRequiredService<ResidentInvites>().CreateToken(invited);
        using var guest = NewClient();
        var page = "/Home/Register?invite=" + Uri.EscapeDataString(token);
        var res = await PostAsync(guest, page, page, new()
            { ["FullName"] = "Tên Mới", ["Email"] = invited.User.Email!, ["Phone"] = "0987654321", ["Password"] = "MatKhau@123", ["ConfirmPassword"] = "MatKhau@123" });
        Assert.Equal("/tenant", res.Headers.Location?.OriginalString);
        Assert.Equal("Người thử", await WithDbAsync(db => db.Users.Where(u => u.Id == invited.UserId).Select(u => u.FullName).FirstAsync()));
    }

    [Fact]
    public async Task MoveInDate_CanBeCorrected_AndDecidesWhatResidentSees()
    {
        var r = await ResidentAsync(moveIn: VnTime.Today);
        var issued = VnTime.Today.AddDays(-90);
        var invoiceId = await WithDbAsync(async db =>
        {
            var i = new Invoice { InvoiceNumber = "T-" + Code(), ApartmentId = r.ApartmentId, Kind = InvoiceKind.OneOff, BillingMonth = issued.Year * 100 + issued.Month,
                IssueDate = issued, DueDate = issued.AddDays(7), SubTotal = 1000, Total = 1000, Balance = 1000, Status = InvoiceStatus.Issued };
            db.Invoices.Add(i);
            db.Contracts.Add(new Contract { Number = "HD-" + Code(), ResidentId = r.Id, StartDate = VnTime.Today });
            await db.SaveChangesAsync();
            return i.Id;
        });
        using var tenant = await LoginAsync(r.User.Email!);
        using var manager = await LoginAsync("quanly@luxehaven.vn");
        var details = $"/Admin/Apartments/Details/{r.ApartmentId}";
        Task<HttpResponseMessage> ChangeAsync(string date) => PostAsync(manager, "/Admin/Apartments/ChangeMoveInDate", details, new() { ["residentId"] = r.Id.ToString(), ["moveInDate"] = date });
        Task<DateTime> StoredAsync() => WithDbAsync(db => db.ApartmentResidents.Where(x => x.Id == r.Id).Select(x => x.MoveInDate).FirstAsync());

        Assert.Equal(HttpStatusCode.NotFound, (await tenant.GetAsync($"/Tenant/Invoices/Details/{invoiceId}")).StatusCode);
        foreach (var bad in new[] { "", "khong-phai-ngay", VnTime.Today.AddDays(1).ToString("yyyy-MM-dd") })
        {
            await ChangeAsync(bad);
            Assert.Equal(VnTime.Today, await StoredAsync());
        }

        await ChangeAsync(issued.ToString("yyyy-MM-dd"));
        Assert.Equal(issued, await StoredAsync());
        Assert.Equal(HttpStatusCode.OK, (await tenant.GetAsync($"/Tenant/Invoices/Details/{invoiceId}")).StatusCode);
        Assert.Null(await WithDbAsync(db => db.Contracts.Where(c => c.ResidentId == r.Id).Select(c => c.EndedOn).FirstAsync()));
    }

    [Fact]
    public async Task RevenueChart_UsesLibraryShippedWithTheApp()
    {
        using var manager = await LoginAsync("quanly@luxehaven.vn");
        var res = await manager.GetAsync("/Admin/Dashboard");
        var html = await res.Content.ReadAsStringAsync();
        Assert.Contains("revenueMonthChart", html);
        var scripts = Regex.Matches(html, "<script[^>]*src=\"([^\"]+)\"").Select(m => m.Groups[1].Value).ToList();
        Assert.All(scripts, s => Assert.StartsWith("/", s));
        Assert.DoesNotContain("http", res.Headers.GetValues("Content-Security-Policy").Single());
        var chart = Assert.Single(scripts, s => s.Contains("chart.umd"));
        Assert.Contains("Chart.js v4.4.1", await manager.GetStringAsync(chart));
    }

    // ── helpers ──

    private static string Code() => Guid.NewGuid().ToString("N")[..8];

    private static void AssertDenied(HttpResponseMessage res)
    {
        Assert.Equal(HttpStatusCode.Redirect, res.StatusCode);
        Assert.Contains("/Home/AccessDenied", res.Headers.Location!.OriginalString);
    }

    private async Task<T> WithDbAsync<T>(Func<AppDbContext, Task<T>> work)
    {
        using var scope = factory.Services.CreateScope();
        return await work(scope.ServiceProvider.GetRequiredService<AppDbContext>());
    }

    private Task<List<(string RoleId, int PermissionId)>> RevokeAsync(string code) => WithDbAsync(async db =>
    {
        var rows = await db.RolePermissions.Where(x => x.Role.Name == SeedData.RoleManager && x.Permission.Code == code).ToListAsync();
        db.RolePermissions.RemoveRange(rows);
        await db.SaveChangesAsync();
        return rows.Select(x => (x.RoleId, x.PermissionId)).ToList();
    });

    /// <summary>Không có căn thì tạo căn mới; người đầu tiên của căn làm đại diện.</summary>
    private async Task<ApartmentResident> ResidentAsync(int? apartmentId = null, DateTime? moveIn = null, bool activated = true)
    {
        using var scope = factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var r = new ApartmentResident
        {
            User = PendingAccounts.New("Người thử", "0900000001", $"nguoi.{Code()}@example.invalid", null), Role = ResidentRole.Tenant,
            IsPrimary = apartmentId == null, MoveInDate = moveIn ?? VnTime.Today.AddYears(-1), ConfirmedAt = activated ? DateTime.UtcNow : null
        };
        if (apartmentId is { } id) r.ApartmentId = id;
        else
        {
            var code = "A" + Code();
            r.Apartment = new Apartment
            {
                Building = new Building { Code = code, ProjectId = (await db.Projects.FirstAsync()).Id },
                FloorNumber = 1, UnitCode = code + "-01.01", Area = 50, Condition = ApartmentCondition.HandedOver
            };
        }
        db.ApartmentResidents.Add(r);
        await db.SaveChangesAsync();
        if (!activated) return r;
        var users = scope.ServiceProvider.GetRequiredService<UserManager<AppUser>>();
        Assert.True((await users.AddPasswordAsync(r.User, TestWebApplicationFactory.DemoPassword)).Succeeded);
        Assert.True((await users.AddToRoleAsync(r.User, SeedData.RoleTenant)).Succeeded);
        return r;
    }

    private HttpClient NewClient() => factory.CreateClient(new WebApplicationFactoryClientOptions { AllowAutoRedirect = false });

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
