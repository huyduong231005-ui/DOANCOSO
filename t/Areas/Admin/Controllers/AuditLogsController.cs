using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using t.Areas.Admin.Models;
using t.Data;
using t.Infrastructure.Localization;
using t.Models.Entities;

namespace t.Areas.Admin.Controllers;

[t.Infrastructure.Security.Permission("audit.view")]
public class AuditLogsController : AdminBaseController
{
    public AuditLogsController(AppDbContext db) : base(db) { }

    public async Task<IActionResult> Index(string? entity, AuditAction? action, string? user, DateTime? from, DateTime? to, int page = 1)
    {
        SetActiveNav("audit");
        SetBreadcrumb(("Nhật ký hệ thống", null));

        const int pageSize = 30;
        var query = Db.AuditLogs.AsQueryable();
        if (!string.IsNullOrWhiteSpace(entity)) query = query.Where(l => l.EntityName == entity);
        if (action.HasValue) query = query.Where(l => l.Action == action.Value);
        if (!string.IsNullOrWhiteSpace(user)) query = query.Where(l => Db.Users.Any(u => u.Id == l.UserId && u.FullName.ToLower().Contains(user.ToLower())));
        // Ngày lọc là ngày giờ Việt Nam, cột Timestamp lưu UTC; "đến ngày" tính trọn ngày đó.
        if (from.HasValue) { var f = t.Infrastructure.Time.VnTime.ToUtc(from.Value.Date); query = query.Where(l => l.Timestamp >= f); }
        if (to.HasValue) { var e = t.Infrastructure.Time.VnTime.ToUtc(to.Value.Date.AddDays(1)); query = query.Where(l => l.Timestamp < e); }

        var total = await query.CountAsync();
        var rows = await query
            .OrderByDescending(l => l.Timestamp)
            .Skip((page - 1) * pageSize).Take(pageSize)
            .Select(l => new AuditListVm
            {
                Id = l.Id, EntityName = l.EntityName, EntityKey = l.EntityKey,
                Action = l.Action, Timestamp = l.Timestamp, IpAddress = l.IpAddress,
                // Tên người thao tác lấy từ NguoiDung, nhật ký chỉ lưu mã người dùng.
                UserName = Db.Users.Where(u => u.Id == l.UserId).Select(u => u.FullName).FirstOrDefault()
            }).ToListAsync();

        ViewBag.Entity = entity; ViewBag.Action = action; ViewBag.User = user;
        ViewBag.From = from; ViewBag.To = to;
        ViewBag.EntityNames = await Db.AuditLogs.Select(l => l.EntityName).Distinct().OrderBy(x => x).ToListAsync();
        ViewBag.Pager = new PageInfo
        {
            Page = page, PageSize = pageSize, TotalCount = total,
            Url = pp => Url.Action(nameof(Index), new { entity, action, user, from, to, page = pp }) ?? "#"
        };
        return View(rows);
    }

    public async Task<IActionResult> Details(long id)
    {
        SetActiveNav("audit");
        var log = await Db.AuditLogs.FirstOrDefaultAsync(l => l.Id == id);
        if (log == null) return NotFound();
        SetBreadcrumb(("Nhật ký hệ thống", Url.Action(nameof(Index))), ("Chi tiết", null));
        ViewBag.UserName = await Db.Users.Where(u => u.Id == log.UserId).Select(u => u.FullName).FirstOrDefaultAsync();
        ViewBag.Changes = AuditChanges.Read(log, await NamesAsync(log));
        return View(log);
    }

    /// <summary>Tra tên người, căn, toà, khu, dịch vụ được nhắc tới trong dòng nhật ký, kể cả bản ghi đã xoá mềm.</summary>
    private async Task<Func<string, string, string?>> NamesAsync(AuditLog log)
    {
        var values = AuditChanges.Parse(log.OldValues).Concat(AuditChanges.Parse(log.NewValues)).ToList();
        string[] Of(Func<string, bool> key) => values.Where(v => key(v.Key)).Select(v => v.Value.ToString()).Distinct().ToArray();
        int[] Ids(params string[] keys) => Of(keys.Contains).Select(s => int.TryParse(s, out var n) ? n : 0).Where(n => n > 0).ToArray();

        var userIds = Of(AuditChanges.UserKeys.Contains);
        var roleIds = Of(k => k == "RoleId");
        int[] apartmentIds = Ids("ApartmentId"), buildingIds = Ids("BuildingId", "CommonBuildingId"), projectIds = Ids("ProjectId"), typeIds = Ids("UtilityTypeId");

        var users = await Db.Users.IgnoreQueryFilters().Where(u => userIds.Contains(u.Id)).ToDictionaryAsync(u => u.Id, u => u.FullName);
        var roles = await Db.Roles.Where(r => roleIds.Contains(r.Id)).ToDictionaryAsync(r => r.Id, r => VietnameseLabels.RoleVi(r.Name!));
        var apartments = await Db.Apartments.IgnoreQueryFilters().Where(a => apartmentIds.Contains(a.Id)).ToDictionaryAsync(a => a.Id.ToString(), a => a.UnitCode);
        var buildings = await Db.Buildings.IgnoreQueryFilters().Where(b => buildingIds.Contains(b.Id)).ToDictionaryAsync(b => b.Id.ToString(), b => b.Name);
        var projects = await Db.Projects.IgnoreQueryFilters().Where(p => projectIds.Contains(p.Id)).ToDictionaryAsync(p => p.Id.ToString(), p => p.Name);
        var types = await Db.UtilityTypes.IgnoreQueryFilters().Where(x => typeIds.Contains(x.Id)).ToDictionaryAsync(x => x.Id.ToString(), x => x.Name);

        return (key, id) => key switch
        {
            "ApartmentId" => apartments.GetValueOrDefault(id),
            "BuildingId" or "CommonBuildingId" => buildings.GetValueOrDefault(id),
            "ProjectId" => projects.GetValueOrDefault(id),
            "UtilityTypeId" => types.GetValueOrDefault(id),
            "RoleId" => roles.GetValueOrDefault(id),
            _ => AuditChanges.UserKeys.Contains(key) ? users.GetValueOrDefault(id) : null
        };
    }
}
