using System.Security.Claims;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using t.Data;
using t.Models.Entities;

namespace t.Areas.Tenant.Controllers;

[Area("Tenant")]
[Authorize(Roles = "Tenant,Admin,Manager")]
public abstract class TenantBaseController : Controller
{
    protected readonly AppDbContext Db;

    protected TenantBaseController(AppDbContext db) => Db = db;

    protected string? CurrentUserId => User.FindFirstValue(ClaimTypes.NameIdentifier);

    protected void SetBreadcrumb(params (string Text, string? Url)[] crumbs)
    {
        ViewData["Breadcrumbs"] = crumbs.ToList();
    }

    protected void SetActiveNav(string key) => ViewData["ActiveNav"] = key;

    /// <summary>Các lần cư trú hiện tại của người dùng (tài khoản được BQL liên kết và đã xác nhận).</summary>
    private IQueryable<ApartmentResident> MyStays()
    {
        var uid = CurrentUserId;
        return Db.ApartmentResidents.Where(r => r.UserId == uid && r.MoveOutDate == null && r.ConfirmedAt != null);
    }

    /// <summary>Id các căn mà người dùng hiện tại đang cư trú. Dữ liệu của căn thì lấy qua MyInvoices, MyReadings, MyRequests.</summary>
    protected IQueryable<int> MyApartmentIds() => MyStays().Select(r => r.ApartmentId);

    // Ba truy vấn dưới chỉ trả dữ liệu từ ngày người dùng vào ở: hoá đơn, chỉ số, sự cố trước đó là của người ở trước.

    /// <summary>Hoá đơn của căn trong thời gian mình ở; cùng điều kiện với ApartmentResident.Covers.</summary>
    protected IQueryable<Invoice> MyInvoices()
    {
        var stays = MyStays();
        return Db.Invoices.Where(i => stays.Any(r => r.ApartmentId == i.ApartmentId && r.MoveInDate <= i.IssueDate
            && r.MoveInDate.Year * 100 + r.MoveInDate.Month <= i.BillingMonth
            && (i.MaintenanceRequestId == null || r.MoveInDate <= i.MaintenanceRequest!.ReportedAt.AddHours(7))));
    }

    protected IQueryable<UtilityReading> MyReadings()
    {
        var stays = MyStays();
        return Db.UtilityReadings.Where(x => stays.Any(r => r.ApartmentId == x.ApartmentId
            && r.MoveInDate.Year * 100 + r.MoveInDate.Month <= x.BillingMonth));
    }

    /// <summary>Yêu cầu cư dân được xem: tự gửi, hoặc của căn trong thời gian mình ở (các thành viên cùng hộ thấy của nhau).</summary>
    protected IQueryable<MaintenanceRequest> MyRequests()
    {
        var uid = CurrentUserId;
        var stays = MyStays();
        // ReportedAt lưu UTC, ngày vào ở là ngày Việt Nam (UTC+7, không đổi giờ mùa hè).
        return Db.MaintenanceRequests.Where(m => m.ReporterId == uid
            || stays.Any(r => r.ApartmentId == m.ApartmentId && r.MoveInDate <= m.ReportedAt.AddHours(7)));
    }

    /// <summary>Hợp đồng do chính người dùng ký ở căn đang ở. Người cùng nhà không xem được của nhau.</summary>
    protected IQueryable<Contract> MyContracts()
    {
        var uid = CurrentUserId;
        return Db.Contracts.Where(c => c.Resident.UserId == uid && c.Resident.MoveOutDate == null && c.Resident.ConfirmedAt != null);
    }

    protected Task<Apartment?> GetMyApartmentAsync() => MyApartments().FirstOrDefaultAsync();

    protected IQueryable<Apartment> MyApartments() =>
        Db.Apartments
            .Include(a => a.Building).ThenInclude(b => b.Project)
            .Where(a => MyApartmentIds().Contains(a.Id))
            .OrderBy(a => a.Id);
}
