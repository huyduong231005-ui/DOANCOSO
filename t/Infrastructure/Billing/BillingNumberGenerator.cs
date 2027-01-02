using Microsoft.EntityFrameworkCore;
using t.Data;
using t.Infrastructure.Time;

namespace t.Infrastructure.Billing;

/// <summary>
/// Số kế tiếp của hoá đơn, thanh toán, yêu cầu sự cố: số lớn nhất theo tiền tố (tháng hoặc ngày) cộng một.
/// Hai người lấy cùng lúc sẽ ra cùng một số, nên phải lưu qua <see cref="BillingRules.SaveNumberedAsync"/>.
/// Số của dòng đã xoá mềm vẫn chiếm chỗ trong chỉ mục duy nhất nên phải tính cả (IgnoreQueryFilters).
/// </summary>
public static class BillingNumberGenerator
{
    public const string MaintenanceIndex = "IX_YeuCauSuCo_SoYeuCau";

    public static async Task<string> NextInvoiceNumberAsync(AppDbContext db, int billingMonth, CancellationToken ct = default)
    {
        var prefix = $"HD-{billingMonth}-";
        return await NextWithPrefixAsync(prefix,
            await db.Invoices.IgnoreQueryFilters().Where(i => i.InvoiceNumber.StartsWith(prefix))
                              .Select(i => i.InvoiceNumber).ToListAsync(ct));
    }

    public static async Task<string> NextOneOffInvoiceNumberAsync(AppDbContext db, CancellationToken ct = default)
    {
        var prefix = $"HD-{VnTime.Now:yyyyMM}-";
        return await NextWithPrefixAsync(prefix,
            await db.Invoices.IgnoreQueryFilters().Where(i => i.InvoiceNumber.StartsWith(prefix))
                              .Select(i => i.InvoiceNumber).ToListAsync(ct));
    }

    public static async Task<string> NextMaintenanceNumberAsync(AppDbContext db, CancellationToken ct = default)
    {
        var prefix = $"YC-{VnTime.Now:yyyyMM}-";
        return await NextWithPrefixAsync(prefix,
            await db.MaintenanceRequests.IgnoreQueryFilters().Where(r => r.RequestNumber.StartsWith(prefix))
                                          .Select(r => r.RequestNumber).ToListAsync(ct));
    }

    public static async Task<string> NextPaymentNumberAsync(AppDbContext db, CancellationToken ct = default)
    {
        var prefix = $"PT-{VnTime.Now:yyyyMMdd}-";
        return await NextWithPrefixAsync(prefix,
            await db.Payments.IgnoreQueryFilters().Where(p => p.PaymentNumber.StartsWith(prefix))
                              .Select(p => p.PaymentNumber).ToListAsync(ct));
    }

    private static Task<string> NextWithPrefixAsync(string prefix, List<string> existing)
    {
        var max = existing
            .Select(s => int.TryParse(s.AsSpan(prefix.Length), out var v) ? v : 0)
            .DefaultIfEmpty(0)
            .Max();
        return Task.FromResult(prefix + (max + 1).ToString("0000"));
    }
}
