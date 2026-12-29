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

    /// <summary>Id các căn mà người dùng hiện tại đang cư trú (tài khoản được BQL liên kết).</summary>
    protected IQueryable<int> MyApartmentIds()
    {
        var uid = CurrentUserId;
        return Db.ApartmentResidents
            .Where(r => r.UserId == uid && r.MoveOutDate == null && r.ConfirmedAt != null)
            .Select(r => r.ApartmentId);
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
