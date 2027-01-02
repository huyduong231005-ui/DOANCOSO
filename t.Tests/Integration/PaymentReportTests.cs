using System.Net;
using System.Text.RegularExpressions;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using t.Areas.Admin.Controllers;
using t.Areas.Admin.Models;
using t.Data;
using t.Infrastructure.Billing;
using t.Infrastructure.Time;
using t.Models.Entities;

namespace t.Tests.Integration;

/// <summary>Số liệu báo cáo tài chính (UC21) và thông tin người dùng nhận khi khoản thanh toán bị từ chối.</summary>
public sealed class PaymentReportTests(TestWebApplicationFactory factory) : IClassFixture<TestWebApplicationFactory>
{
    private static readonly Regex TokenRegex = new("name=\"__RequestVerificationToken\"[^>]*value=\"([^\"]+)\"");

    // Phát hành 2.000.000, thu 1.200.000 rồi hoàn 200.000, còn 400.000 chờ duyệt; một hoá đơn 700.000 đã huỷ.
    [Fact]
    public async Task FinanceReport_CountsNetCollectedAndIgnoresCancelledInvoices()
    {
        var before = await FinanceAsync();
        var invoice = await OneOffAsync(2_000_000);
        var cancelled = await OneOffAsync(700_000);
        using var admin = await ClientAsync("admin@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        await PostAsync(admin, "/Admin/Invoices/RecordPayment", new() { ["InvoiceId"] = $"{invoice}", ["Amount"] = "1200000", ["Method"] = "1" });
        await PostAsync(admin, "/Admin/Payments/Refund", new() { ["id"] = $"{await PaymentIdAsync(invoice)}", ["amount"] = "200000" });
        await PostAsync(admin, $"/Admin/Invoices/Cancel/{cancelled}", new());
        using var resident = await ClientAsync("renter@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        await PostAsync(resident, "/Tenant/Invoices/SubmitPayment", new() { ["InvoiceId"] = $"{invoice}", ["Amount"] = "400000", ["Method"] = "1" });

        var after = await FinanceAsync();

        Assert.Equal(2_000_000, after.ThisMonthBilled - before.ThisMonthBilled);
        Assert.Equal(1_000_000, after.ThisMonthPaid - before.ThisMonthPaid);
        Assert.Equal(1_000_000, after.ThisMonthBilledCollected - before.ThisMonthBilledCollected);
        Assert.Equal(1_000_000, after.Outstanding - before.Outstanding);
        Assert.Equal(before.OverdueAmount, after.OverdueAmount);
        Assert.Equal(400_000, after.PendingPaymentsAmount - before.PendingPaymentsAmount);
        Assert.Equal(1, after.PendingPaymentsCount - before.PendingPaymentsCount);
        Assert.Equal(after.ThisMonthBilled, after.Months[^1].Billed);
        Assert.Equal(after.ThisMonthPaid, after.Months[^1].Paid);
        Assert.Equal(after.ThisMonthBilled, after.Kinds.Sum(k => k.Total));
    }

    [Fact]
    public async Task RejectedPayment_ShowsReasonToResident()
    {
        var invoice = await OneOffAsync(300_000);
        using var resident = await ClientAsync("renter@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        await PostAsync(resident, "/Tenant/Invoices/SubmitPayment", new() { ["InvoiceId"] = $"{invoice}", ["Amount"] = "300000", ["Method"] = "1" });
        using var admin = await ClientAsync("admin@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        await PostAsync(admin, "/Admin/Invoices/RejectPayment", new() { ["paymentId"] = $"{await PaymentIdAsync(invoice)}", ["reason"] = "Sai ma giao dich" });

        Assert.Contains("Sai ma giao dich", await resident.GetStringAsync($"/Tenant/Invoices/Details/{invoice}"));
    }

    /// <summary>Nhiều người gửi xác nhận chuyển khoản cùng lúc: mỗi khoản một số riêng, không khoản nào bị mất.</summary>
    [PgFact]
    public async Task ManyPaymentsAtOnce_AllSaved_WithDistinctNumbers()
    {
        var invoices = new List<int>();
        for (var i = 0; i < 12; i++) invoices.Add(await OneOffAsync(100_000));
        using var resident = await ClientAsync("renter@luxehaven.vn", TestWebApplicationFactory.DemoPassword);

        await Task.WhenAll(invoices.Select(id => PostAsync(resident, "/Tenant/Invoices/SubmitPayment",
            new() { ["InvoiceId"] = $"{id}", ["Amount"] = "100000", ["Method"] = "1" })));

        using var scope = factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var saved = await db.Payments.Where(p => invoices.Contains(p.InvoiceId)).Select(p => p.PaymentNumber).ToListAsync();
        Assert.Equal(invoices.Count, saved.Count);
        Assert.Equal(invoices.Count, saved.Distinct().Count());
    }

    [Fact]
    public async Task RejectPayment_WithoutReason_KeepsPaymentPending()
    {
        var invoice = await OneOffAsync(300_000);
        using var resident = await ClientAsync("renter@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        await PostAsync(resident, "/Tenant/Invoices/SubmitPayment", new() { ["InvoiceId"] = $"{invoice}", ["Amount"] = "300000", ["Method"] = "1" });
        using var admin = await ClientAsync("admin@luxehaven.vn", TestWebApplicationFactory.DemoPassword);
        var payment = await PaymentIdAsync(invoice);

        await PostAsync(admin, "/Admin/Invoices/RejectPayment", new() { ["paymentId"] = $"{payment}" });
        await PostAsync(admin, "/Admin/Invoices/RejectPayment", new() { ["paymentId"] = $"{payment}", ["reason"] = "   " });

        using var scope = factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        Assert.Equal(PaymentStatus.Pending, (await db.Payments.SingleAsync(p => p.Id == payment)).Status);
    }

    private async Task<FinanceDashboardVm> FinanceAsync()
    {
        using var scope = factory.Services.CreateScope();
        var result = await ActivatorUtilities.CreateInstance<ReportsController>(scope.ServiceProvider).Finance();
        return Assert.IsType<FinanceDashboardVm>(Assert.IsType<ViewResult>(result).Model);
    }

    private async Task<int> OneOffAsync(decimal amount)
    {
        using var scope = factory.Services.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var apartment = await db.Apartments.Where(a => a.UnitCode == "A-12.05").Select(a => a.Id).SingleAsync();
        var repair = await db.UtilityTypes.Where(x => x.Code == UtilityType.RepairCode).Select(x => x.Id).SingleAsync();
        var result = await scope.ServiceProvider.GetRequiredService<InvoiceGenerator>()
            .GenerateOneOffInvoiceAsync(apartment, "Phí thử", new[] { (repair, 1m, amount) }, VnTime.Today.AddDays(7));
        Assert.True(result.Success, result.Message);
        return result.InvoiceId!.Value;
    }

    private async Task<int> PaymentIdAsync(int invoiceId)
    {
        using var scope = factory.Services.CreateScope();
        return await scope.ServiceProvider.GetRequiredService<AppDbContext>().Payments
            .Where(p => p.InvoiceId == invoiceId).Select(p => p.Id).SingleAsync();
    }

    private async Task<HttpClient> ClientAsync(string email, string password)
    {
        var client = factory.CreateClient(new WebApplicationFactoryClientOptions { AllowAutoRedirect = false });
        await PostAsync(client, "/Home/Login", new() { ["Email"] = email, ["Password"] = password, ["RememberMe"] = "false" }, "/Home/Login");
        return client;
    }

    private static async Task PostAsync(HttpClient client, string path, Dictionary<string, string> fields, string? tokenPage = null)
    {
        tokenPage ??= path.StartsWith("/Tenant") ? "/Tenant/Maintenance/Create" : "/Admin/Projects/Create";
        fields["__RequestVerificationToken"] = TokenRegex.Match(await client.GetStringAsync(tokenPage)).Groups[1].Value;
        var response = await client.PostAsync(path, new FormUrlEncodedContent(fields));
        Assert.Equal(HttpStatusCode.Redirect, response.StatusCode);
    }
}
