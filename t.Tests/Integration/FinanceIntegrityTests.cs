using System.Data.Common;
using System.Net;
using System.Text.RegularExpressions;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Identity;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Diagnostics;
using Microsoft.Extensions.DependencyInjection;
using t.Data;
using t.Infrastructure.Billing;
using t.Infrastructure.Time;
using t.Models.Entities;
using Xunit.Abstractions;

namespace t.Tests.Integration;

// Force two real HTTP requests to read before either starts writing.
// This interceptor exists only in the isolated test host.
// Thao tác cần cấp số xin khoá rồi mới lưu, nên hai lượt gặp nhau ngay trước khoá; các thao tác khác gặp ở SaveChanges.
public sealed class FinanceGate : SaveChangesInterceptor, IDbCommandInterceptor
{
    public string? LastFailure { get; private set; }
    public override Task SaveChangesFailedAsync(DbContextErrorEventData data, CancellationToken ct = default)
    {
        if(data.Exception.GetBaseException() is Npgsql.PostgresException e)
            LastFailure = $"{e.SqlState} {e.ConstraintName} {e.Where}";
        return Task.CompletedTask;
    }
    private TaskCompletionSource? release;
    private int arrivals;
    private bool hold;
    public int Arrivals => Volatile.Read(ref arrivals);
    // holdFirst: lần lưu đầu tiên đọc xong thì dừng tới khi gọi Release, các lần sau đi qua. Dùng để ép thứ tự ghi.
    public void Arm(bool holdFirst = false)
    {
        LastFailure = null;
        hold = holdFirst;
        arrivals = 0;
        release = new(TaskCreationOptions.RunContinuationsAsynchronously);
    }
    public void Release() => release?.TrySetResult();
    public override async ValueTask<InterceptionResult<int>> SavingChangesAsync(
        DbContextEventData data, InterceptionResult<int> result, CancellationToken ct = default)
    {
        var gate = release;
        if (gate == null || gate.Task.IsCompleted || data.Context == null) return result;
        await MeetAsync(gate, data.Context, ct);
        return result;
    }
    public async ValueTask<InterceptionResult<int>> NonQueryExecutingAsync(
        DbCommand command, CommandEventData data, InterceptionResult<int> result, CancellationToken ct = default)
    {
        var gate = release;
        if (gate != null && !gate.Task.IsCompleted && data.Context != null && command.CommandText.Contains("pg_advisory_xact_lock"))
            await MeetAsync(gate, data.Context, ct);
        return result;
    }
    private async Task MeetAsync(TaskCompletionSource gate, DbContext db, CancellationToken ct)
    {
        if (!db.ChangeTracker.Entries().Any(x => x.Entity is Payment or Invoice && x.State is (EntityState.Modified or EntityState.Added)))
            return;
        var order = Interlocked.Increment(ref arrivals);
        if (hold && order > 1) return;
        if (order == 2) gate.TrySetResult();
        await gate.Task.WaitAsync(TimeSpan.FromSeconds(15), ct);
    }
}

public sealed class FinanceFactory : TestWebApplicationFactory
{
    public FinanceGate Gate { get; } = new();
    protected override void ConfigureWebHost(IWebHostBuilder builder)
    {
        base.ConfigureWebHost(builder);
        builder.ConfigureServices(services => services.ConfigureDbContext<AppDbContext>(options => options.AddInterceptors(Gate)));
    }
}

public sealed class FinanceIntegrityTests(FinanceFactory factory, ITestOutputHelper log) : IClassFixture<FinanceFactory>
{
    private static string Key() => Guid.NewGuid().ToString("N");
    private static string Detail(int id) => $"/Admin/Invoices/Details/{id}";
    private static async Task<string> Token(HttpClient client, string page)
    {
        string html = await client.GetStringAsync(page);
        var token = Regex.Match(html, "name=\"__RequestVerificationToken\"[^>]*value=\"([^\"]+)\"");
        Assert.True(token.Success, $"No CSRF token at {page}");
        return WebUtility.HtmlDecode(token.Groups[1].Value);
    }
    private static async Task<HttpResponseMessage> Post(HttpClient client, string action, string token, Dictionary<string,string> fields)
    {
        fields["__RequestVerificationToken"] = token;
        using var content = new FormUrlEncodedContent(fields);
        var response = await client.PostAsync(action, content);
        Assert.Equal(HttpStatusCode.Redirect, response.StatusCode);
        return response;
    }
    private async Task<HttpClient> Client(string role = SeedData.RoleManager, int? apartmentId = null)
    {
        using var scope = factory.Services.CreateScope();
        var mgr = scope.ServiceProvider.GetRequiredService<UserManager<AppUser>>();
        var email = Key() + "@example.invalid";
        var user = new AppUser { UserName = email, Email = email, EmailConfirmed = true, FullName = role + " test" };
        string password = "Demo-" + Key() + "!aA9";
        Assert.True((await mgr.CreateAsync(user,password)).Succeeded);
        Assert.True((await mgr.AddToRoleAsync(user,role)).Succeeded);
        Assert.True(await mgr.IsInRoleAsync(user,role));
        if (apartmentId.HasValue)
        {
            var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            db.ApartmentResidents.Add(new ApartmentResident { ApartmentId = apartmentId.Value, UserId = user.Id,
                MoveInDate = VnTime.Today, ConfirmedAt = DateTime.UtcNow, IsPrimary = true, Role = ResidentRole.Owner });
            await db.SaveChangesAsync();
        }
        var client = factory.CreateClient(new WebApplicationFactoryClientOptions { AllowAutoRedirect = false });
        using var login = await Post(client, "/Home/Login", await Token(client,"/Home/Login"), new() { ["Email"]=email, ["Password"]=password });
        return client;
    }
    private async Task<Invoice> Seed(params decimal[] amounts)
    {
        using var scope = factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        Assert.True(db.Database.IsNpgsql());
        Assert.NotEmpty(await db.Database.GetAppliedMigrationsAsync());
        var apt = new Apartment { UnitCode=Key(), BuildingId=await db.Buildings.Select(b=>b.Id).FirstAsync(), Area=60, FloorNumber=2, Condition=ApartmentCondition.HandedOver };
        var inv = new Invoice { InvoiceNumber=Key(), Apartment=apt, Kind=InvoiceKind.OneOff, IssueDate=VnTime.Today, DueDate=VnTime.Today.AddDays(7),
            BillingMonth=InvoiceGenerator.ToBillingMonth(VnTime.Today), SubTotal=100000, Status=InvoiceStatus.Issued };
        inv.Items.Add(new InvoiceItem { UtilityTypeId=await db.UtilityTypes.Select(t=>t.Id).FirstAsync(), Quantity=1, UnitPrice=100000 });
        foreach (decimal amount in amounts) inv.Payments.Add(new Payment { PaymentNumber=Key(), Amount=amount, Status=PaymentStatus.Pending });
        db.Invoices.Add(inv);
        await db.SaveChangesAsync();
        return inv;
    }
    private async Task<Invoice> Check(int id)
    {
        using var scope = factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var invoice = await db.Invoices.AsNoTracking().Include(i=>i.Items).Include(i=>i.Payments).AsSplitQuery().SingleAsync(i=>i.Id==id);
        var net = invoice.Payments.Where(p=>p.Status is PaymentStatus.Succeeded or PaymentStatus.Refunded or PaymentStatus.PartiallyRefunded)
            .Sum(p=>p.Amount-p.RefundedAmount);
        Assert.Equal(invoice.Items.Sum(i=>i.LineTotal),invoice.SubTotal);
        Assert.Equal(invoice.SubTotal+invoice.LateFee,invoice.Total);
        Assert.Equal(net,invoice.AmountPaid);
        Assert.InRange(net,0,invoice.Total);
        Assert.Equal(invoice.Total-net,invoice.Balance);
        log.WriteLine($"Subtotal={invoice.SubTotal}, late={invoice.LateFee}, net={net}, debt={invoice.Balance}, status={invoice.Status}, pending={invoice.Payments.Count(p=>p.Status==PaymentStatus.Pending)}");
        return invoice;
    }
    private async Task Race(bool same, bool fits)
    {
        var inv = same ? await Seed(60000) : await Seed(60000, fits ? 40000 : 60000);
        using var a = await Client();
        using var b = await Client();
        var ta = await Token(a,Detail(inv.Id));
        var tb = await Token(b,Detail(inv.Id));
        factory.Gate.Arm();
        HttpResponseMessage[] results;
        try { results = await Task.WhenAll(
            Post(a,"/Admin/Invoices/ApprovePayment",ta,new(){["paymentId"]=inv.Payments.First().Id.ToString()}),
            Post(b,"/Admin/Invoices/ApprovePayment",tb,new(){["paymentId"]=inv.Payments.Last().Id.ToString()}));
        }
        finally { log.WriteLine("PG diagnostic: " + (factory.Gate.LastFailure ?? "no server exception")); }
        foreach (var response in results) { Assert.Equal(Detail(inv.Id),response.Headers.Location?.OriginalString); response.Dispose(); }
        Assert.Equal(2,factory.Gate.Arrivals);
        var after = await Check(inv.Id);
        Assert.Single(after.Payments,x=>x.Status==PaymentStatus.Succeeded);
        Assert.Equal(same ? 0 : 1,after.Payments.Count(x=>x.Status==PaymentStatus.Pending));
        Assert.Equal(InvoiceStatus.PartiallyPaid,after.Status);
        Assert.NotNull(after.Payments.Single(x=>x.Status==PaymentStatus.Succeeded).PaidAt);
        using var scope = factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var ids = after.Payments.Select(p=>p.Id.ToString()).ToArray();
        var saved = await db.AuditLogs.Where(x=>x.EntityName==nameof(Payment) && ids.Contains(x.EntityKey) && x.Action==AuditAction.Update).CountAsync();
        Assert.Equal(1,saved);
        log.WriteLine($"Two Manager accounts, HTTP POST x2, concurrent saves={factory.Gate.Arrivals}, committed approval audits={saved}.");
        using var retry = await Post(a,"/Admin/Invoices/ApprovePayment",ta,new(){["paymentId"]=(same ? after.Payments.Single() : after.Payments.Single(p=>p.Status==PaymentStatus.Pending)).Id.ToString()});
        var final = await Check(inv.Id);
        Assert.Equal(fits ? 100000m : 60000m,final.AmountPaid);
        Assert.Equal(fits ? InvoiceStatus.Paid : InvoiceStatus.PartiallyPaid,final.Status);
    }
    [PgFact] public Task TwoManagers_SamePending_ExactlyOnce() => Race(true,false);
    [PgFact] public Task TwoManagers_TwoPending_OverLimit_RejectRetry() => Race(false,false);
    [PgFact] public Task TwoManagers_TwoValidPending_RetrySettlesExactly() => Race(false,true);

    [PgFact]
    public async Task Refund_InvalidTextCannotBecomeFullRefund()
    {
        var inv=await Seed(80000);
        using var a=await Client();
        var token=await Token(a,Detail(inv.Id));
        string id=inv.Payments.Single().Id.ToString();
        using var approved=await Post(a,"/Admin/Invoices/ApprovePayment",token,new(){["paymentId"]=id});
        using var bad=await Post(a,"/Admin/Payments/Refund",token,new(){["id"]=id,["amount"]="invalid"});
        Assert.Equal(80000m,(await Check(inv.Id)).AmountPaid);
        using var part=await Post(a,"/Admin/Payments/Refund",token,new(){["id"]=id,["amount"]="30000"});
        Assert.Equal(50000m,(await Check(inv.Id)).AmountPaid);
        using var excess=await Post(a,"/Admin/Payments/Refund",token,new(){["id"]=id,["amount"]="50001"});
        Assert.Equal(50000m,(await Check(inv.Id)).AmountPaid);
        using var full=await Post(a,"/Admin/Payments/Refund",token,new(){["id"]=id});
        var final=await Check(inv.Id);
        Assert.Equal(0m,final.AmountPaid);
        Assert.Equal(PaymentStatus.Refunded,final.Payments.Single().Status);
        Assert.Equal(InvoiceStatus.Issued,final.Status);
    }

    [PgFact]
    public async Task HalfDong_LineMatchesPostgreSql()
    {
        using var scope=factory.Services.CreateScope();
        var db=scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var gen=scope.ServiceProvider.GetRequiredService<InvoiceGenerator>();
        var apt=await db.Apartments.Select(a=>a.Id).FirstAsync();
        int type=await db.UtilityTypes.Select(t=>t.Id).FirstAsync();
        var result=await gen.GenerateOneOffInvoiceAsync(apt,"Half",new[]{(type,0.50m,5m)},VnTime.Today.AddDays(7));
        Assert.True(result.Success);
        Assert.Equal(3m,(await Check(result.InvoiceId!.Value)).SubTotal);
    }

    [PgFact]
    public async Task TwoRequests_SubmitPending_ReserveAtMostBalance()
    {
        var inv=await Seed();
        using var tenant=await Client(SeedData.RoleTenant,inv.ApartmentId);
        var token=await Token(tenant,$"/Tenant/Invoices/Details/{inv.Id}");
        factory.Gate.Arm();
        Task<HttpResponseMessage> Submit() => Post(tenant,"/Tenant/Invoices/SubmitPayment",token,
            new(){["InvoiceId"]=inv.Id.ToString(),["Amount"]="60000",["Method"]="1"});
        var responses=await Task.WhenAll(Submit(),Submit());
        foreach (var response in responses) response.Dispose();
        Assert.Equal(2,factory.Gate.Arrivals);
        var invoice=await Check(inv.Id);
        Assert.Equal(60000m,Assert.Single(invoice.Payments).Amount);
        Assert.Equal(0m,invoice.AmountPaid);
    }

    [PgFact]
    public async Task TwoManagers_ConcurrentPartialRefunds_OnlyOneCommits()
    {
        var inv=await Seed(80000);
        using var a=await Client();
        using var b=await Client();
        var ta=await Token(a,Detail(inv.Id));
        var tb=await Token(b,Detail(inv.Id));
        string id=inv.Payments.Single().Id.ToString();
        using var approved=await Post(a,"/Admin/Invoices/ApprovePayment",ta,new(){["paymentId"]=id});
        factory.Gate.Arm();
        var responses=await Task.WhenAll(
            Post(a,"/Admin/Payments/Refund",ta,new(){["id"]=id,["amount"]="50000"}),
            Post(b,"/Admin/Payments/Refund",tb,new(){["id"]=id,["amount"]="50000"}));
        foreach(var response in responses) response.Dispose();
        Assert.Equal(2,factory.Gate.Arrivals);
        var after=await Check(inv.Id);
        Assert.Equal(50000m,after.Payments.Single().RefundedAmount);
        Assert.Equal(30000m,after.AmountPaid);
        Assert.Equal(70000m,after.Balance);
        Assert.Equal(PaymentStatus.PartiallyRefunded,after.Payments.Single().Status);
    }

    [PgFact]
    public async Task InvalidOrEmptyEdit_LeavesOriginalLine()
    {
        var inv=await Seed();
        using var a=await Client();
        var token=await Token(a,Detail(inv.Id));
        foreach(var quantity in new[]{"wrong","0.005","0"})
        {
            using var edit=await Post(a,"/Admin/Invoices/EditItems",token,new(){["InvoiceId"]=inv.Id.ToString(),
                ["Lines[0].UtilityTypeId"]=inv.Items.Single().UtilityTypeId.ToString(),
                ["Lines[0].Quantity"]=quantity,["Lines[0].UnitPrice"]="4"});
            Assert.Equal(100000m,(await Check(inv.Id)).SubTotal);
        }
    }

    [PgFact]
    public async Task MonthlyLateIssue_UsesServicePeriodAndActualIssueDate()
    {
        var seed=await Seed();
        var today=VnTime.Today;
        var period=today.AddMonths(-1);
        using var manager=await Client();
        var token=await Token(manager,Detail(seed.Id));
        var path=$"/Admin/Apartments/GenerateInvoice/{seed.ApartmentId}";
        foreach(var month in new[]{period.ToString("yyyy-MM"),period.ToString("yyyy-MM"),"2024-13"})
        {
            using var response=await Post(manager,path,token,new(){["period"]=month});
        }
        using var scope=factory.Services.CreateScope();
        var db=scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var inv=await db.Invoices.SingleAsync(i=>i.ApartmentId==seed.ApartmentId && i.Kind==InvoiceKind.Monthly);
        Assert.Equal(InvoiceGenerator.ToBillingMonth(period),inv.BillingMonth);
        Assert.Equal(today,inv.IssueDate);
        Assert.Equal(today.AddDays(7),inv.DueDate);
        await Check(inv.Id);
        log.WriteLine($"Period={inv.BillingMonth}, issued={inv.IssueDate:yyyy-MM-dd}, due={inv.DueDate:yyyy-MM-dd}");
    }


    [PgFact]
    public async Task DirectPayments_TwoManagers_OneReceipt_OneAudit()
    {
        var inv=await Seed();
        using var a=await Client();
        using var b=await Client();
        var ta=await Token(a,Detail(inv.Id));
        var tb=await Token(b,Detail(inv.Id));
        factory.Gate.Arm();
        Task<HttpResponseMessage> Submit(HttpClient c,string token) => Post(c,"/Admin/Invoices/RecordPayment",token,
            new(){["InvoiceId"]=inv.Id.ToString(),["Amount"]="60000",["Method"]="0"});
        var responses=await Task.WhenAll(Submit(a,ta),Submit(b,tb));
        foreach(var response in responses) response.Dispose();
        Assert.Equal(2,factory.Gate.Arrivals);
        var after=await Check(inv.Id);
        Assert.Equal(60000m,after.AmountPaid);
        var payment=Assert.Single(after.Payments);
        using var scope=factory.Services.CreateScope();
        var db=scope.ServiceProvider.GetRequiredService<AppDbContext>();
        Assert.Equal(1,await db.AuditLogs.CountAsync(l=>l.EntityName==nameof(Payment) && l.EntityKey==payment.Id.ToString() && l.Action==AuditAction.Create));
    }

    [PgFact]
    public async Task ApproveVsReject_ResultMatchesWinningDecision()
    {
        var inv=await Seed(100000);
        using var a=await Client();
        using var b=await Client();
        var ta=await Token(a,Detail(inv.Id));
        var tb=await Token(b,Detail(inv.Id));
        string id=inv.Payments.Single().Id.ToString();
        factory.Gate.Arm();
        var responses=await Task.WhenAll(
            Post(a,"/Admin/Invoices/ApprovePayment",ta,new(){["paymentId"]=id}),
            Post(b,"/Admin/Invoices/RejectPayment",tb,new(){["paymentId"]=id,["reason"]="Không khớp"}));
        foreach(var response in responses) response.Dispose();
        Assert.Equal(2,factory.Gate.Arrivals);
        var final=await Check(inv.Id);
        var p=Assert.Single(final.Payments);
        Assert.True(p.Status is PaymentStatus.Succeeded or PaymentStatus.Failed);
        Assert.Equal(p.Status==PaymentStatus.Succeeded ? 100000m : 0m,final.AmountPaid);
        Assert.Equal(p.Status==PaymentStatus.Succeeded ? InvoiceStatus.Paid : InvoiceStatus.Issued,final.Status);
    }

    // TG1–TG3 ở mục 2.5.3: gõ thẳng SQL, không qua ứng dụng.
    [PgFact]
    public async Task SqlGuard_RejectsBadStatusLockedReadingAndOverpayment()
    {
        var seed=await Seed(150000);
        using var scope=factory.Services.CreateScope();
        var db=scope.ServiceProvider.GetRequiredService<AppDbContext>();
        async Task Deny(FormattableString sql)
        {
            var e=await Assert.ThrowsAsync<Npgsql.PostgresException>(()=>db.Database.ExecuteSqlInterpolatedAsync(sql));
            Assert.Equal("P0001",e.SqlState);
            log.WriteLine($"Rejected: {e.MessageText}");
        }
        var request=new MaintenanceRequest { RequestNumber="SQL-"+Key()[..8], ApartmentId=seed.ApartmentId, Title="Thử", Description="Thử",
            ReporterId=await db.Users.Select(x=>x.Id).FirstAsync() };
        db.MaintenanceRequests.Add(request);
        var period=InvoiceGenerator.ToBillingMonth(VnTime.Today);
        var reading=new UtilityReading { ApartmentId=seed.ApartmentId, UtilityTypeId=await db.UtilityTypes.Select(t=>t.Id).FirstAsync(),
            BillingMonth=period, PreviousReading=0, CurrentReading=7 };
        db.UtilityReadings.Add(reading);
        db.Invoices.Add(new Invoice { InvoiceNumber=Key(), ApartmentId=seed.ApartmentId, Kind=InvoiceKind.Monthly, IssueDate=VnTime.Today,
            DueDate=VnTime.Today.AddDays(7), BillingMonth=period, Status=InvoiceStatus.Issued });
        await db.SaveChangesAsync();

        // TG1: Mới -> Hoàn tất không có trong bảng chuyển trạng thái.
        await Deny($"""UPDATE "YeuCauSuCo" SET "TrangThaiYeuCau"=3 WHERE "YeuCauSuCoId"={request.Id}""");
        // TG2: chỉ số của kỳ đã có hoá đơn phí tháng.
        await Deny($"""UPDATE "ChiSoDichVu" SET "ChiSoMoi"=8 WHERE "ChiSoDichVuId"={reading.Id}""");
        await Deny($"""DELETE FROM "ChiSoDichVu" WHERE "ChiSoDichVuId"={reading.Id}""");
        // TG3: duyệt khoản 150.000 cho hoá đơn 100.000.
        await Deny($"""UPDATE "ThanhToan" SET "TrangThaiThanhToan"=1 WHERE "ThanhToanId"={seed.Payments.Single().Id}""");
    }

    [PgFact]
    public async Task IssuingPreviousPeriod_UsesOnlyThatMeterReading()
    {
        var seed=await Seed();
        using var scope=factory.Services.CreateScope();
        var db=scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var gen=scope.ServiceProvider.GetRequiredService<InvoiceGenerator>();
        int type=await db.UtilityTypes.Where(t=>t.Method==BillingMethod.ByMeter).Select(t=>t.Id).FirstAsync();
        var today=VnTime.Today;
        var period=InvoiceGenerator.ToBillingMonth(today.AddMonths(-1));
        db.UtilityReadings.AddRange(
            new UtilityReading { ApartmentId=seed.ApartmentId, UtilityTypeId=type, BillingMonth=period, PreviousReading=0, CurrentReading=7 },
            new UtilityReading { ApartmentId=seed.ApartmentId, UtilityTypeId=type, BillingMonth=InvoiceGenerator.ToBillingMonth(today), PreviousReading=7, CurrentReading=18 });
        await db.SaveChangesAsync();
        var result=await gen.GenerateMonthlyInvoiceAsync(seed.ApartmentId,today,servicePeriod:period);
        Assert.True(result.Success,result.Message);
        var inv=await Check(result.InvoiceId!.Value);
        Assert.Equal(7m,inv.Items.Single(x=>x.UtilityTypeId==type).Quantity);
        Assert.Equal(period,inv.BillingMonth);
    }

    [PgFact]
    public async Task OneOff_IndependentPeriod_AndMergedCharges()
    {
        var seed=await Seed();
        using var manager=await Client();
        var token=await Token(manager,"/Admin/Invoices/CreateOneOff");
        var today=VnTime.Today;
        var month=today.AddMonths(-2);
        var fields=new Dictionary<string,string>{ ["ApartmentId"]=seed.ApartmentId.ToString(),["Period"]=month.ToString("yyyy-MM"),
            ["DueDate"]=today.AddDays(5).ToString("yyyy-MM-dd"),["Title"]="Thử gộp" };
        for(int i=0;i<2;i++)
        {
            fields[$"Lines[{i}].UtilityTypeId"]=seed.Items.Single().UtilityTypeId.ToString();
            fields[$"Lines[{i}].Quantity"]="0.50";
            fields[$"Lines[{i}].UnitPrice"]="5";
        }
        using var response=await Post(manager,"/Admin/Invoices/CreateOneOff",token,fields);
        using var scope=factory.Services.CreateScope();
        var db=scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var id=await db.Invoices.Where(i=>i.ApartmentId==seed.ApartmentId && i.Id!=seed.Id).Select(i=>i.Id).SingleAsync();
        var final=await Check(id);
        Assert.Equal(InvoiceGenerator.ToBillingMonth(month),final.BillingMonth);
        Assert.Equal(today,final.IssueDate);
        Assert.Equal(5m,final.Total);
        Assert.Equal(1m,Assert.Single(final.Items).Quantity);
    }

    [PgFact]
    public async Task LateFee_UsesUnpaidBalance_OnlyOnce()
    {
        var inv=await Seed(60000);
        using var a=await Client();
        using var approve=await Post(a,"/Admin/Invoices/ApprovePayment",await Token(a,Detail(inv.Id)),
            new(){["paymentId"]=inv.Payments.Single().Id.ToString()});
        using var scope=factory.Services.CreateScope();
        var db=scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var gen=scope.ServiceProvider.GetRequiredService<InvoiceGenerator>();
        var building=await db.Buildings.SingleAsync(b=>b.Id==inv.Apartment.BuildingId);
        var row=await db.Invoices.SingleAsync(i=>i.Id==inv.Id);
        row.IssueDate=VnTime.Today.AddDays(-50);
        row.DueDate=VnTime.Today.AddDays(-40);
        await db.SaveChangesAsync();
        var expected=BillingRules.RoundDong(40000m*building.DefaultLateFeePercent/100m);
        Assert.True(expected>0);
        await gen.ApplyLateFeesAsync(VnTime.Today);
        await gen.ApplyLateFeesAsync(VnTime.Today);
        var after=await Check(inv.Id);
        Assert.Equal(expected,after.LateFee);
        Assert.Equal(40000m+expected,after.Balance);
        Assert.Equal(InvoiceStatus.Overdue,after.Status);
    }

    [PgFact]
    public async Task CancelledInvoice_NoCollectibleDebt_NoPendingPayment()
    {
        var inv=await Seed(40000);
        using var manager=await Client();
        using var cancel=await Post(manager,"/Admin/Invoices/Cancel",await Token(manager,Detail(inv.Id)),new(){["id"]=inv.Id.ToString()});
        var after=await Check(inv.Id);
        Assert.Equal(InvoiceStatus.Cancelled,after.Status);
        Assert.Equal(PaymentStatus.Cancelled,after.Payments.Single().Status);
        var html=WebUtility.HtmlDecode(await manager.GetStringAsync("/Admin/Invoices?q="+inv.InvoiceNumber));
        Assert.Contains("Còn nợ <b class=\"debt\">0</b>",html);
        Assert.Contains("Tổng có hiệu lực <b>0</b>",html);
    }

    [PgFact]
    public async Task TwoManagers_SameMonthlyInvoice_OnlyOneIssued()
    {
        var seed=await Seed();
        using var a=await Client();
        using var b=await Client();
        var ta=await Token(a,Detail(seed.Id));
        var tb=await Token(b,Detail(seed.Id));
        var path=$"/Admin/Apartments/GenerateInvoice/{seed.ApartmentId}";
        factory.Gate.Arm();
        var responses=await Task.WhenAll(Post(a,path,ta,new()),Post(b,path,tb,new()));
        foreach(var response in responses) response.Dispose();
        Assert.Equal(2,factory.Gate.Arrivals);
        using var scope=factory.Services.CreateScope();
        var db=scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var monthly=await db.Invoices.SingleAsync(i=>i.ApartmentId==seed.ApartmentId && i.Kind==InvoiceKind.Monthly);
        Assert.True((await Check(monthly.Id)).SubTotal>0);
    }

    // Hoá đơn 100.000 đ quá hạn 40 ngày; phí trễ của toà phải khác 0 thì ca phí trễ mới có nghĩa.
    private async Task<(Invoice Invoice,decimal Percent)> SeedOverdue(params decimal[] amounts)
    {
        var inv=await Seed(amounts);
        using var scope=factory.Services.CreateScope();
        var db=scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var row=await db.Invoices.SingleAsync(i=>i.Id==inv.Id);
        row.IssueDate=VnTime.Today.AddDays(-50);
        row.DueDate=VnTime.Today.AddDays(-40);
        await db.SaveChangesAsync();
        var percent=await db.Buildings.Where(b=>b.Id==inv.Apartment.BuildingId).Select(b=>b.DefaultLateFeePercent).SingleAsync();
        Assert.True(percent>0);
        return (inv,percent);
    }
    private async Task RunBilling(Func<InvoiceGenerator,Task> step)
    {
        using var scope=factory.Services.CreateScope();
        await step(scope.ServiceProvider.GetRequiredService<InvoiceGenerator>());
    }

    // Tác vụ nền đọc hoá đơn xong thì quản lý duyệt 60.000 đ, sau đó tác vụ nền mới lưu.
    private async Task ApproveDuring(Func<InvoiceGenerator,Task> step,Invoice inv)
    {
        using var manager=await Client();
        var token=await Token(manager,Detail(inv.Id));
        factory.Gate.Arm(holdFirst:true);
        var billing=RunBilling(step);
        try
        {
            for(var i=0;i<100 && factory.Gate.Arrivals==0;i++) await Task.Delay(50);
            Assert.Equal(1,factory.Gate.Arrivals);
            using var approve=await Post(manager,"/Admin/Invoices/ApprovePayment",token,new(){["paymentId"]=inv.Payments.Single().Id.ToString()});
        }
        finally { factory.Gate.Release(); }
        await billing;
        Assert.Equal(60000m,(await Check(inv.Id)).AmountPaid);
    }

    [PgFact]
    public async Task LateFee_PaymentApprovedMeanwhile_EveryInvoiceStillCharged()
    {
        var (inv,percent)=await SeedOverdue(60000);
        var (other,_)=await SeedOverdue();
        await ApproveDuring(g=>g.ApplyLateFeesAsync(VnTime.Today),inv);
        Assert.Equal(BillingRules.RoundDong(40000m*percent/100m),(await Check(inv.Id)).LateFee);
        Assert.Equal(BillingRules.RoundDong(100000m*percent/100m),(await Check(other.Id)).LateFee);
    }

    [PgFact]
    public async Task MarkOverdue_PaymentApprovedMeanwhile_EveryInvoiceStillMarked()
    {
        var (inv,_)=await SeedOverdue(60000);
        var (other,_)=await SeedOverdue();
        await ApproveDuring(g=>g.MarkOverdueInvoicesAsync(VnTime.Today),inv);
        Assert.Equal(InvoiceStatus.Overdue,(await Check(inv.Id)).Status);
        Assert.Equal(InvoiceStatus.Overdue,(await Check(other.Id)).Status);
    }

    [PgFact]
    public async Task LateFee_TwoRunsAtOnce_ChargedOnce()
    {
        var (inv,percent)=await SeedOverdue();
        factory.Gate.Arm();
        await Task.WhenAll(RunBilling(g=>g.ApplyLateFeesAsync(VnTime.Today)),RunBilling(g=>g.ApplyLateFeesAsync(VnTime.Today)));
        Assert.Equal(2,factory.Gate.Arrivals);
        Assert.Equal(BillingRules.RoundDong(100000m*percent/100m),(await Check(inv.Id)).LateFee);
    }
}
