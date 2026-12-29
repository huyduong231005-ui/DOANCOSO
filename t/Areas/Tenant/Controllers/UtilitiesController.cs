using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using t.Data;

namespace t.Areas.Tenant.Controllers;

public class UtilitiesController : TenantBaseController
{
    public UtilitiesController(AppDbContext db) : base(db) { }

    public async Task<IActionResult> Index()
    {
        SetActiveNav("utilities");
        SetBreadcrumb(("Chỉ số điện, nước", null));

        // Hoá đơn phí tháng của các căn nạp một lần (EF gắn vào Apartment.Invoices cho cờ "đã tính tiền"),
        // không Include cho từng dòng chỉ số.
        await Db.Invoices.Where(i => MyApartmentIds().Contains(i.ApartmentId)
                                     && i.Kind == t.Models.Entities.InvoiceKind.Monthly
                                     && i.Status != t.Models.Entities.InvoiceStatus.Cancelled).LoadAsync();
        var rows = await Db.UtilityReadings
            .Include(r => r.UtilityType)
            .Include(r => r.Apartment)
            .Where(r => MyApartmentIds().Contains(r.ApartmentId))
            .OrderByDescending(r => r.BillingMonth).ThenBy(r => r.UtilityType.Name)
            .ToListAsync();
        return View(rows);
    }
}
