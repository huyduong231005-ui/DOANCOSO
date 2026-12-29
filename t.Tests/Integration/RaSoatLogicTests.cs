using System.Net;
using System.Text.RegularExpressions;
using Microsoft.AspNetCore.Identity;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.DependencyInjection.Extensions;
using t.Areas.Admin.Controllers;
using t.Data;
using t.Infrastructure.Billing;
using t.Infrastructure.Email;
using t.Infrastructure.Maintenance;
using t.Models.Entities;

namespace t.Tests.Integration;

/// <summary>
/// Rà soát 14/12/2026: mỗi test khẳng định hành vi ĐÚNG; test nào đỏ là lỗi có thật trong mã hiện tại.
/// </summary>
public sealed class RaSoatLogicTests : IClassFixture<TestWebApplicationFactory>
{
    private static readonly Regex TokenRegex =
        new("name=\"__RequestVerificationToken\"[^>]*value=\"([^\"]+)\"", RegexOptions.Compiled | RegexOptions.IgnoreCase);

    private readonly WebApplicationFactory<Program> _factory;

    public RaSoatLogicTests(TestWebApplicationFactory factory) =>
        _factory = factory.WithWebHostBuilder(b => b.ConfigureServices(s =>
        {
            s.RemoveAll<IEmailSender>();
            s.AddSingleton<IEmailSender, NullSender>();
        }));

    // L1: ảnh sự cố là chuỗi URL cư dân gửi lên, trang quản lý in vào <a href>: phải chỉ nhận ảnh đã tải lên hệ thống.
    [Fact]
    public void L1_PhotosFrom_OnlyAcceptsUploadedFiles()
    {
        var urls = "javascript:alert(document.domain),JaVaScRiPt:alert(1),data:text/html;base64,PHNjcmlwdD4=,/uploads/maintenance/202612/a.jpg";
        var photos = MaintenanceWorkflow.PhotosFrom(urls, MaintenancePhotoStage.Report, "u").Select(p => p.Url).ToList();
        Assert.Equal(new[] { "/uploads/maintenance/202612/a.jpg" }, photos);
    }

    // L2: yêu cầu đang tạm dừng (chưa quá hạn lúc dừng) không được tính là quá hạn SLA.
    [Fact]
    public async Task L2_PausedRequest_IsNotOverdue()
    {
        using var scope = _factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var now = DateTime.UtcNow;
        var r = await NewRequestAsync(db, MaintenanceStatus.OnHold, due: now.AddHours(-1), reportedAt: now.AddHours(-5));
        db.MaintenanceStatusChanges.Add(new MaintenanceStatusChange
            { MaintenanceRequestId = r.Id, ToStatus = MaintenanceStatus.OnHold, ChangedAt = now.AddHours(-3), Note = "Chờ vật tư" });
        await db.SaveChangesAsync();

        Assert.False(await db.MaintenanceRequests.Where(x => x.Id == r.Id).AnyAsync(MaintenanceWorkflow.IsOverdue(now)));
    }

    // L3: giao lại thợ trong lúc tạm dừng ghi một dòng lịch sử "Tạm dừng" mới; khi chạy lại phải dời hạn theo
    // lúc bắt đầu dừng, không theo lúc giao lại.
    [Fact]
    public async Task L3_Resume_ExtendsDueByWholePause_EvenAfterReassign()
    {
        using var scope = _factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var now = DateTime.UtcNow;
        var due = now.AddHours(2);
        var r = await NewRequestAsync(db, MaintenanceStatus.OnHold, due, now.AddHours(-12));
        db.MaintenanceStatusChanges.AddRange(
            new MaintenanceStatusChange { MaintenanceRequestId = r.Id, ToStatus = MaintenanceStatus.OnHold, ChangedAt = now.AddHours(-10), Note = "Chờ vật tư" },
            new MaintenanceStatusChange { MaintenanceRequestId = r.Id, Event = MaintenanceEvent.Assigned, ToStatus = MaintenanceStatus.OnHold, ChangedAt = now.AddHours(-1), Note = "Giao cho thợ khác" });
        await db.SaveChangesAsync();

        var manager = await db.Users.Where(u => u.Email == "quanly@luxehaven.vn").Select(u => u.Id).SingleAsync();
        Assert.Null(await new MaintenanceWorkflow(db).TransitionAsync(r, MaintenanceStatus.InProgress, WorkflowActor.Manager, manager));
        Assert.InRange(r.DueAt!.Value - due, TimeSpan.FromHours(9.9), TimeSpan.FromHours(10.1));
    }

    // L4: cư dân bổ sung thông tin rồi AI tự giao: KPI "việc AI giao được giữ nguyên" phải tính là giữ nguyên.
    [Fact]
    public async Task L4_Kpi_AddInfoRow_IsNotAReassignment()
    {
        int buildingId;
        using (var scope = _factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            var now = DateTime.UtcNow;
            var r = await NewRequestAsync(db, MaintenanceStatus.Acknowledged, now.AddHours(20), now.AddMinutes(-5));
            buildingId = (await db.Apartments.FindAsync(r.ApartmentId))!.BuildingId;
            var resident = r.ReporterId;
            db.MaintenanceStatusChanges.AddRange(
                new MaintenanceStatusChange { MaintenanceRequestId = r.Id, ToStatus = MaintenanceStatus.Open, ChangedById = resident, ChangedAt = now.AddMinutes(-5), Note = "Tạo yêu cầu" },
                new MaintenanceStatusChange { MaintenanceRequestId = r.Id, Event = MaintenanceEvent.InfoAdded, ToStatus = MaintenanceStatus.Open, ChangedById = resident, ChangedAt = now.AddMinutes(-3), Note = MaintenanceWorkflow.AddInfoNote },
                new MaintenanceStatusChange { MaintenanceRequestId = r.Id, Event = MaintenanceEvent.Assigned, ToStatus = MaintenanceStatus.Acknowledged, ChangedById = null, ChangedAt = now.AddMinutes(-2), Note = "Giao cho Thợ: " + MaintenanceDispatcher.AutoAssignNote });
            await db.SaveChangesAsync();
        }
        using var s2 = _factory.Services.CreateScope();
        var controller = new ReportsController(s2.ServiceProvider.GetRequiredService<AppDbContext>());
        var kpi = (MaintenanceKpiSummary)((ViewResult)await controller.Maintenance(null, null, buildingId)).Model!;

        Assert.Equal(1, kpi.Total);
        Assert.Equal(1, kpi.AutoAssignedCount);
        Assert.True(kpi.AutoKeptRate == 1.0, $"Tỉ lệ AI giao được giữ nguyên = {kpi.AutoKeptRate}, đúng phải là 1");
    }

    // L5: hoàn hết tiền của hoá đơn thì hoá đơn phải hoặc thu lại được, hoặc huỷ được; không được kẹt.
    [Fact]
    public async Task L5_FullyRefundedInvoice_IsNotADeadEnd()
    {
        int invId;
        using (var scope = _factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            var apt = await NewApartmentAsync(db);
            invId = (await scope.ServiceProvider.GetRequiredService<InvoiceGenerator>()
                .GenerateMonthlyInvoiceAsync(apt.Id, new DateTime(2032, 3, 1))).InvoiceId!.Value;
        }
        using var admin = await ClientAsync("admin@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        var page = $"/Admin/Invoices/Details/{invId}";
        var total = await InvoiceAsync(invId);
        await admin.PostAsync("/Admin/Invoices/RecordPayment", Form(await TokenAsync(admin, page),
            new() { ["InvoiceId"] = invId.ToString(), ["Amount"] = total.Total.ToString("0"), ["Method"] = "0" }));
        int payId;
        using (var scope = _factory.Services.CreateScope())
            payId = (await scope.ServiceProvider.GetRequiredService<AppDbContext>().Payments.SingleAsync(p => p.InvoiceId == invId)).Id;
        await admin.PostAsync($"/Admin/Payments/Refund/{payId}", Form(await TokenAsync(admin, "/Admin/Payments"), new()));
        var afterRefund = await InvoiceAsync(invId);

        await admin.PostAsync($"/Admin/Invoices/Cancel/{invId}", Form(await TokenAsync(admin, page), new() { ["reason"] = "Lập sai" }));
        var afterCancel = await InvoiceAsync(invId);

        // Hoàn hết thì hoá đơn trở lại còn nợ (thu lại được) và huỷ được nếu lập sai.
        Assert.NotEqual(InvoiceStatus.Refunded, afterRefund.Status);
        Assert.Equal(afterRefund.Total, afterRefund.Balance);
        Assert.Equal(InvoiceStatus.Cancelled, afterCancel.Status);
    }

    // Hai người cùng ghi tiền một hoá đơn: người lưu sau phải bị chặn, không ghi đè số đã thu của người trước.
    [PgFact]
    public async Task L12_ConcurrentInvoiceUpdate_IsRejected()
    {
        int invId;
        using (var scope = _factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            var apt = await NewApartmentAsync(db);
            invId = (await scope.ServiceProvider.GetRequiredService<InvoiceGenerator>()
                .GenerateMonthlyInvoiceAsync(apt.Id, new DateTime(2032, 5, 1))).InvoiceId!.Value;
        }
        using var s1 = _factory.Services.CreateScope();
        using var s2 = _factory.Services.CreateScope();
        var db1 = s1.ServiceProvider.GetRequiredService<AppDbContext>();
        var db2 = s2.ServiceProvider.GetRequiredService<AppDbContext>();
        var a = await db1.Invoices.SingleAsync(i => i.Id == invId);
        var b = await db2.Invoices.SingleAsync(i => i.Id == invId);
        a.AmountPaid += 100_000;
        await db1.SaveChangesAsync();
        b.AmountPaid += 200_000;

        await Assert.ThrowsAsync<DbUpdateConcurrencyException>(() => db2.SaveChangesAsync());
    }

    // Quản lý đổi mức ưu tiên sau khi yêu cầu đã được dời hạn do tạm dừng: phần đã dời phải được giữ.
    [Fact]
    public async Task L13_Reclassify_KeepsPauseExtension()
    {
        using var scope = _factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var reported = DateTime.UtcNow.AddHours(-1);
        var medium = SlaPolicy.Defaults.Single(p => p.Priority == MaintenancePriority.Medium).ResolveMinutes;
        var high = SlaPolicy.Defaults.Single(p => p.Priority == MaintenancePriority.High).ResolveMinutes;
        var r = await NewRequestAsync(db, MaintenanceStatus.InProgress, reported.AddMinutes(medium).AddHours(3), reported); // đã dời 3 giờ
        r.Priority = MaintenancePriority.Medium;
        await db.SaveChangesAsync();

        Assert.Null(await new MaintenanceWorkflow(db).ReclassifyAsync(r, r.Category, MaintenancePriority.High));

        Assert.Equal(reported.AddMinutes(high).AddHours(3), r.DueAt!.Value, TimeSpan.FromSeconds(1));
    }

    // L6: xoá một loại dịch vụ đã có trên hoá đơn cũ thì dòng của hoá đơn cũ không được biến mất.
    [Fact]
    public async Task L6_DeletingServiceType_KeepsOldInvoiceLines()
    {
        int invId, typeId;
        using (var scope = _factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            var apt = await NewApartmentAsync(db);
            var type = new UtilityType { Code = "T" + Guid.NewGuid().ToString("N")[..6], Name = "Gửi xe đạp", Unit = "xe", DefaultRate = 50_000, Method = BillingMethod.BySubscription };
            db.UtilityTypes.Add(type);
            await db.SaveChangesAsync();
            typeId = type.Id;
            db.RecurringCharges.Add(new RecurringCharge { ApartmentId = apt.Id, UtilityTypeId = typeId, Quantity = 1 });
            await db.SaveChangesAsync();
            invId = (await scope.ServiceProvider.GetRequiredService<InvoiceGenerator>()
                .GenerateMonthlyInvoiceAsync(apt.Id, new DateTime(2032, 4, 1))).InvoiceId!.Value;
        }
        using var admin = await ClientAsync("admin@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        await admin.PostAsync($"/Admin/Utilities/DeleteType/{typeId}", Form(await TokenAsync(admin, "/Admin/Utilities/Types"), new()));

        using var check = _factory.Services.CreateScope();
        var inv = await check.ServiceProvider.GetRequiredService<AppDbContext>().Invoices.Include(i => i.Items).SingleAsync(i => i.Id == invId);
        Assert.Equal(inv.SubTotal, inv.Items.Sum(i => i.LineTotal));
    }

    // L7: lọc người dùng theo vai trò phải lọc trước khi chia trang.
    [Fact]
    public async Task L7_UsersFilteredByRole_ShowsMatchingUsersOnFirstPage()
    {
        using var admin = await ClientAsync("admin@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        var html = await admin.GetStringAsync("/Admin/Users?role=Admin");
        Assert.Contains("<div class=\"row-meta\">admin@luxehaven.vn</div>", html);
        Assert.Single(Regex.Matches(html, "<div class=\"row-title\">")); // chỉ một tài khoản Quản trị
    }

    // Trang phân quyền chỉ có cột Quản trị và Quản lý; lưu trang không được xoá quyền đã cấp cho vai trò khác.
    [Fact]
    public async Task SavingRoleMatrix_KeepsGrantsOfRolesNotShown()
    {
        using var scope = _factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var roleId = await db.Roles.Where(r => r.Name == SeedData.RoleTenant).Select(r => r.Id).SingleAsync();
        var grant = new RolePermission { RoleId = roleId, PermissionId = await db.Permissions.Where(p => p.Code == "invoices.view").Select(p => p.Id).SingleAsync() };
        db.RolePermissions.Add(grant);
        await db.SaveChangesAsync();
        // Gửi lại đúng các ô đang đánh dấu để không làm đổi quyền của ca khác.
        using var admin = await ClientAsync("admin@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        var html = await admin.GetStringAsync("/Admin/Roles");
        var form = Regex.Matches(html, "<input type=\"checkbox\" name=\"(perm_[^\"]+)\"[^>]*\\schecked").ToDictionary(m => m.Groups[1].Value, _ => "on");
        Assert.NotEmpty(form);
        form["__RequestVerificationToken"] = await TokenAsync(admin, "/Admin/Roles");
        var before = await db.RolePermissions.CountAsync();

        var res = await admin.PostAsync("/Admin/Roles/Save", new FormUrlEncodedContent(form));

        Assert.True((int)res.StatusCode < 400);
        Assert.Equal(before, await db.RolePermissions.CountAsync());
        Assert.True(await db.RolePermissions.AsNoTracking().AnyAsync(x => x.RoleId == roleId && x.PermissionId == grant.PermissionId));
    }

    // L8: tài khoản thợ đã bị khoá không được hệ thống tự giao việc.
    [Fact]
    public async Task L8_LockedTechnician_IsNotAutoAssigned()
    {
        using var scope = _factory.Services.CreateScope();
        var users = scope.ServiceProvider.GetRequiredService<UserManager<AppUser>>();
        var glazier = (await users.FindByEmailAsync("tho.nhomkinh@luxehaven.vn"))!;
        await users.SetLockoutEndDateAsync(glazier, DateTimeOffset.UtcNow.AddYears(50));
        try
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            var r = await NewRequestAsync(db, MaintenanceStatus.Open, DateTime.UtcNow.AddDays(1), DateTime.UtcNow);
            r.Category = MaintenanceCategory.Structural;
            r.Description = "Kính cửa sổ phòng khách bị nứt";
            await db.SaveChangesAsync();

            await scope.ServiceProvider.GetRequiredService<MaintenanceDispatcher>().DispatchAsync(r, null);

            Assert.NotEqual(glazier.Id, r.AssignedToId);
        }
        finally
        {
            await users.SetLockoutEndDateAsync(glazier, null);
        }
    }

    // L9: dữ liệu dài hơn cột CSDL phải bị chặn ở form, không thành lỗi 500 (chỉ thấy khi chạy trên PostgreSQL).
    [PgFact]
    public async Task L9_TooLongInput_IsRejectedNotServerError()
    {
        int aptId;
        using (var scope = _factory.Services.CreateScope())
            aptId = (await NewApartmentAsync(scope.ServiceProvider.GetRequiredService<AppDbContext>())).Id;
        using var admin = await ClientAsync("admin@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        var res = await admin.PostAsync("/Admin/Apartments/AddResident", Form(await TokenAsync(admin, $"/Admin/Apartments/Details/{aptId}"), new()
        {
            ["ApartmentId"] = aptId.ToString(), ["FullName"] = new string('A', 120), ["Role"] = "Owner",
            ["Phone"] = "0900 000 000 000 000 000 0000", ["MoveInDate"] = "2026-01-01"
        }));
        Assert.NotEqual(HttpStatusCode.InternalServerError, res.StatusCode);
    }

    // L10: mã căn trùng với căn ở toà khác phải báo lỗi trên form, không thành lỗi 500 (chỉ mục duy nhất toàn hệ thống).
    [PgFact]
    public async Task L10_DuplicateUnitCodeInOtherBuilding_IsRejectedNotServerError()
    {
        int otherBuilding; string code;
        using (var scope = _factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            var a = await NewApartmentAsync(db);
            code = a.UnitCode;
            otherBuilding = (await NewApartmentAsync(db)).BuildingId;
        }
        using var admin = await ClientAsync("admin@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        var res = await admin.PostAsync("/Admin/Apartments/Edit", Form(await TokenAsync(admin, "/Admin/Apartments/Create"), new()
        {
            ["Id"] = "0", ["UnitCode"] = code, ["BuildingId"] = otherBuilding.ToString(), ["FloorNumber"] = "1",
            ["Area"] = "50", ["Bedrooms"] = "1", ["Condition"] = "0"
        }));
        Assert.NotEqual(HttpStatusCode.InternalServerError, res.StatusCode);
    }

    // L11: ảnh cư dân tải lên lúc chạy phải xem được qua URL hệ thống trả về.
    [Fact]
    public async Task L11_UploadedPhoto_IsServed()
    {
        using var admin = await ClientAsync("admin@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        var token = await TokenAsync(admin, "/Admin/Maintenance/Create");
        using var form = new MultipartFormDataContent();
        var png = Convert.FromBase64String("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==");
        form.Add(new ByteArrayContent(png), "file", "a.png");
        form.Add(new StringContent(token), "__RequestVerificationToken");
        var up = await admin.PostAsync("/admin/uploads/maintenance", form);
        Assert.Equal(HttpStatusCode.OK, up.StatusCode);
        var url = Regex.Match(await up.Content.ReadAsStringAsync(), "\"url\":\"([^\"]+)\"").Groups[1].Value;

        var get = await admin.GetAsync(url);
        File.Delete(Path.Combine(_factory.Services.GetRequiredService<Microsoft.AspNetCore.Hosting.IWebHostEnvironment>().WebRootPath, url.TrimStart('/')));
        Assert.Equal(HttpStatusCode.OK, get.StatusCode);
    }

    // L14: cư dân gửi thanh toán trước khi hết ân hạn mà quản lý chưa duyệt thì không bị phí trễ;
    // gửi sau khi hết ân hạn, hoặc bị từ chối, thì vẫn bị.
    [Fact]
    public async Task L14_PendingPaymentWithinGrace_IsNotCharged()
    {
        var today = t.Infrastructure.Time.VnTime.Today;
        using var scope = _factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var gen = scope.ServiceProvider.GetRequiredService<InvoiceGenerator>();
        // Ân hạn mặc định 7 ngày. Thanh toán được tạo hôm nay.
        var onTime = await OverdueInvoiceAsync(db, gen, today.AddDays(-3), PaymentStatus.Pending);
        var late = await OverdueInvoiceAsync(db, gen, today.AddDays(-10), PaymentStatus.Pending);
        var rejected = await OverdueInvoiceAsync(db, gen, today.AddDays(-3), PaymentStatus.Failed);

        await gen.ApplyLateFeesAsync(today.AddDays(10));

        Assert.Equal(0, (await InvoiceAsync(onTime)).LateFee);
        Assert.True((await InvoiceAsync(late)).LateFee > 0, "Gửi thanh toán sau ân hạn vẫn phải bị phí trễ");
        Assert.True((await InvoiceAsync(rejected)).LateFee > 0, "Thanh toán bị từ chối không được miễn phí trễ");
    }

    // L15: phí trễ của toà không được đặt quá 8%.
    [Fact]
    public void L15_LateFeePercent_IsCapped()
    {
        var vm = new t.Areas.Admin.Models.BuildingEditVm { Code = "X", ProjectId = 1, DefaultLateFeePercent = 50 };
        var errors = new List<System.ComponentModel.DataAnnotations.ValidationResult>();
        Assert.False(System.ComponentModel.DataAnnotations.Validator.TryValidateObject(
            vm, new System.ComponentModel.DataAnnotations.ValidationContext(vm), errors, validateAllProperties: true));
        Assert.Contains(errors, e => e.MemberNames.Contains(nameof(vm.DefaultLateFeePercent)));
    }

    // L16: đánh dấu quá hạn hàng loạt không được đụng tới hoá đơn chưa đến hạn.
    [Fact]
    public async Task L16_BulkMarkOverdue_SkipsInvoicesNotYetDue()
    {
        int invId;
        using (var scope = _factory.Services.CreateScope())
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            var apt = await NewApartmentAsync(db);
            invId = (await scope.ServiceProvider.GetRequiredService<InvoiceGenerator>()
                .GenerateMonthlyInvoiceAsync(apt.Id, new DateTime(2032, 6, 1))).InvoiceId!.Value;
        }
        using var admin = await ClientAsync("admin@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        await admin.PostAsync("/Admin/Invoices/BulkMarkOverdue", Form(await TokenAsync(admin, "/Admin/Invoices"),
            new() { ["ids"] = invId.ToString() }));

        Assert.NotEqual(InvoiceStatus.Overdue, (await InvoiceAsync(invId)).Status);
    }

    // ── helpers ──

    /// <summary>Hoá đơn còn nợ có hạn thanh toán cho trước, kèm một thanh toán (tạo lúc này) ở trạng thái cho trước.</summary>
    private static async Task<int> OverdueInvoiceAsync(AppDbContext db, InvoiceGenerator gen, DateTime dueDate,
        PaymentStatus paymentStatus)
    {
        var apt = await NewApartmentAsync(db);
        // Lập đúng ngày để hạn rơi vào dueDate (CSDL không cho hạn trước ngày lập).
        var invId = (await gen.GenerateMonthlyInvoiceAsync(apt.Id, dueDate.AddDays(-InvoiceGenerator.PaymentTermDays))).InvoiceId!.Value;
        var inv = await db.Invoices.SingleAsync(i => i.Id == invId);
        Assert.Equal(dueDate, inv.DueDate.Date);
        db.Payments.Add(new Payment
        {
            PaymentNumber = "TT-RS-" + Guid.NewGuid().ToString("N")[..8], InvoiceId = invId,
            Amount = inv.Balance, Status = paymentStatus
        });
        await db.SaveChangesAsync();
        return invId;
    }

    private static async Task<MaintenanceRequest> NewRequestAsync(AppDbContext db, MaintenanceStatus status, DateTime due, DateTime reportedAt)
    {
        var apt = await NewApartmentAsync(db);
        var reporter = await db.Users.Where(u => u.Email == "renter@luxehaven.vn").Select(u => u.Id).SingleAsync();
        var tech = await db.Users.Where(u => u.Email == "tho.moc@luxehaven.vn").Select(u => u.Id).SingleAsync();
        var r = new MaintenanceRequest
        {
            RequestNumber = "YC-RS-" + Guid.NewGuid().ToString("N")[..8], ApartmentId = apt.Id, ReporterId = reporter,
            Title = "Thử", Description = "Thử", Status = status, DueAt = due, ReportedAt = reportedAt,
            AssignedToId = status == MaintenanceStatus.Open ? null : tech,
        };
        db.MaintenanceRequests.Add(r);
        await db.SaveChangesAsync();
        return r;
    }

    private async Task<Invoice> InvoiceAsync(int id)
    {
        using var scope = _factory.Services.CreateScope();
        return await scope.ServiceProvider.GetRequiredService<AppDbContext>().Invoices.AsNoTracking().SingleAsync(i => i.Id == id);
    }

    private static async Task<Apartment> NewApartmentAsync(AppDbContext db)
    {
        var code = "R" + Guid.NewGuid().ToString("N")[..6];
        var b = new Building { Code = code, ProjectId = (await db.Projects.FirstAsync()).Id, DefaultBillingDay = 1 };
        db.Buildings.Add(b);
        await db.SaveChangesAsync();
        var apt = new Apartment { BuildingId = b.Id, FloorNumber = 1, UnitCode = code + "-01.01", Area = 50 };
        db.Apartments.Add(apt);
        await db.SaveChangesAsync();
        return apt;
    }

    private async Task<HttpClient> ClientAsync(string email, string password)
    {
        var client = _factory.CreateClient(new WebApplicationFactoryClientOptions { AllowAutoRedirect = false });
        var res = await client.PostAsync("/Home/Login", Form(await TokenAsync(client, "/Home/Login"),
            new() { ["Email"] = email, ["Password"] = password, ["RememberMe"] = "false" }));
        Assert.Equal(HttpStatusCode.Redirect, res.StatusCode);
        return client;
    }

    private static async Task<string> TokenAsync(HttpClient client, string path)
    {
        var m = TokenRegex.Match(await client.GetStringAsync(path));
        Assert.True(m.Success, $"Không thấy anti-forgery token ở {path}");
        return m.Groups[1].Value;
    }

    private static FormUrlEncodedContent Form(string token, Dictionary<string, string> fields)
    {
        fields["__RequestVerificationToken"] = token;
        return new FormUrlEncodedContent(fields);
    }

    private sealed class NullSender : IEmailSender
    {
        public Task SendAsync(string to, string subject, string htmlBody, CancellationToken ct = default) => Task.CompletedTask;
    }
}
