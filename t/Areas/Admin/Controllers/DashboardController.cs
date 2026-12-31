using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using t.Areas.Admin.Models;
using t.Data;
using t.Infrastructure.Billing;
using t.Infrastructure.Maintenance;
using t.Infrastructure.Residents;
using t.Infrastructure.Security;
using t.Infrastructure.Time;
using t.Models.Entities;

namespace t.Areas.Admin.Controllers;

public class DashboardController : AdminBaseController
{
    private readonly InvoiceGenerator _invoiceGen;
    private readonly PermissionService _permissions;

    public DashboardController(AppDbContext db, InvoiceGenerator invoiceGen, PermissionService permissions) : base(db)
    {
        _invoiceGen = invoiceGen;
        _permissions = permissions;
    }

    public async Task<IActionResult> Index()
    {
        SetActiveNav("dashboard");
        SetBreadcrumb(("Trang chính", null));

        var today = VnTime.Today;
        var month = new DateTime(today.Year, today.Month, 1);
        var firstMonth = month.AddMonths(-11);
        // Thực thu = đã trả trừ đã hoàn, gồm cả thanh toán đã hoàn một phần. PaidAt lưu UTC nên gom theo tháng Việt Nam ở bộ nhớ.
        var firstMonthUtc = VnTime.ToUtc(firstMonth);
        var collected = (await Db.Payments
                .Where(p => (p.Status == PaymentStatus.Succeeded || p.Status == PaymentStatus.PartiallyRefunded) && p.PaidAt >= firstMonthUtc)
                .Select(p => new { p.PaidAt, Net = p.Amount - p.RefundedAmount })
                .ToListAsync())
            .GroupBy(p => { var d = VnTime.FromUtc(p.PaidAt!.Value); return new DateTime(d.Year, d.Month, 1); })
            .ToDictionary(g => g.Key, g => g.Sum(p => p.Net));

        return View(new DashboardViewModel
        {
            Work = await WorkAsync(today),
            UnitsTotal = await Db.Apartments.CountAsync(),
            UnitsOccupied = await Db.Apartments.CountAsync(Apartment.IsOccupied),
            MaintenanceOpen = await Db.MaintenanceRequests.CountAsync(m => MaintenanceRequest.ActiveStatuses.Contains(m.Status)),
            CollectedThisMonth = collected.GetValueOrDefault(month),
            Outstanding = await Unpaid().SumAsync(i => (decimal?)i.Balance) ?? 0m,
            // Toà mới vận hành: bỏ các tháng trống ở đầu, vẫn giữ ít nhất 6 tháng.
            CollectedByMonth = Enumerable.Range(0, 12).Select(i => firstMonth.AddMonths(i))
                .SkipWhile(m => m < month.AddMonths(-5) && !collected.ContainsKey(m))
                .Select(m => new MonthlyFinanceRow { Month = m, Paid = collected.GetValueOrDefault(m) }).ToList()
        });
    }

    private IQueryable<Invoice> Unpaid() => Db.Invoices.Where(i =>
        i.Status == InvoiceStatus.Issued || i.Status == InvoiceStatus.PartiallyPaid || i.Status == InvoiceStatus.Overdue);

    /// <summary>Việc đang chờ ban quản lý, gấp trước. Chỉ hiện việc có thật và người xem có quyền làm.</summary>
    private async Task<List<WorkItem>> WorkAsync(DateTime today)
    {
        var work = new List<WorkItem>();
        void Add(int count, string tone, string title, string detail, string? url)
        {
            if (count > 0) work.Add(new WorkItem(count, tone, title, detail, url ?? "#"));
        }
        var maintenance = await _permissions.HasAsync(User, "maintenance.manage");
        var invoices = await _permissions.HasAsync(User, "invoices.view");
        var residents = await _permissions.HasAsync(User, "residents.view");

        if (maintenance)
        {
            var overdue = Db.MaintenanceRequests.Where(MaintenanceWorkflow.IsOverdue(DateTime.UtcNow));
            var oldest = await overdue.OrderBy(m => m.DueAt).Select(m => m.Title).FirstOrDefaultAsync();
            Add(await overdue.CountAsync(), "bad", "Sự cố quá hạn xử lý", $"Trễ lâu nhất: {oldest}",
                Url.Action("Index", "Maintenance", new { overdue = true }));
        }
        if (invoices)
        {
            var late = Unpaid().Where(i => i.Balance > 0 && i.DueDate < today);
            Add(await late.Select(i => i.ApartmentId).Distinct().CountAsync(), "bad", "Căn nợ quá hạn",
                $"Tổng {await late.SumAsync(i => (decimal?)i.Balance) ?? 0m:N0} đ", Url.Action("Index", "Apartments", new { debt = true }));
        }
        if (residents)
            Add(await Db.LapsedContracts(today).CountAsync(), "bad", "Hợp đồng đã hết hạn mà người vẫn ở", "Gia hạn hoặc ghi nhận chuyển đi",
                Url.Action("Index", "Contracts", new { view = ContractView.Lapsed }));
        if (maintenance)
            Add(await Db.MaintenanceRequests.CountAsync(m => m.Status == MaintenanceStatus.Open), "warn", "Sự cố mới chưa tiếp nhận",
                "Cư dân đang chờ phản hồi", Url.Action("Index", "Maintenance", new { status = MaintenanceStatus.Open }));
        if (invoices)
        {
            var pending = Db.Payments.Where(p => p.Status == PaymentStatus.Pending);
            Add(await pending.CountAsync(), "warn", "Thanh toán chờ duyệt",
                $"Tổng {await pending.SumAsync(p => (decimal?)p.Amount) ?? 0m:N0} đ, đối chiếu sao kê rồi duyệt", Url.Action("PendingPayments", "Invoices"));
        }
        if (residents)
        {
            var expiring = Db.ExpiringContracts(today);
            var next = await expiring.OrderBy(c => c.EndDate).Select(c => new { c.Resident.Apartment.UnitCode, c.EndDate }).FirstOrDefaultAsync();
            Add(await expiring.CountAsync(), "warn", $"Hợp đồng hết hạn trong {Contract.ExpiringDays} ngày tới",
                $"Gần nhất: căn {next?.UnitCode}, ngày {next?.EndDate:dd/MM/yyyy}", Url.Action("Index", "Contracts", new { view = ContractView.Expiring }));
        }
        if (invoices)
            Add(await _invoiceGen.AwaitingReadings(InvoiceGenerator.ToBillingMonth(today)).CountAsync(), "warn",
                $"Căn chưa ghi chỉ số tháng {today.Month}", "Ghi xong mới lập được hoá đơn tháng", Url.Action("Bulk", "Utilities"));
        if (residents)
            Add(await Db.ResidentsWithoutContract().CountAsync(), "", "Chủ căn, người thuê chưa có hợp đồng", "Lập hợp đồng để biết thời hạn ở",
                Url.Action("Index", "Contracts", new { view = ContractView.Missing }));
        return work;
    }
}
