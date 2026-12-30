using Microsoft.AspNetCore.Identity;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using t.Areas.Admin.Models;
using t.Data;
using t.Models.Entities;

namespace t.Areas.Admin.Controllers;

[t.Infrastructure.Security.Permission("users.view", "users.manage")]
public class UsersController : AdminBaseController
{
    private readonly UserManager<AppUser> _userManager;
    private readonly RoleManager<IdentityRole> _roleManager;
    private readonly t.Infrastructure.Email.IEmailSender _email;
    private readonly ILogger<UsersController> _log;

    public UsersController(AppDbContext db, UserManager<AppUser> userManager, RoleManager<IdentityRole> roleManager,
        t.Infrastructure.Email.IEmailSender email, ILogger<UsersController> log) : base(db)
    {
        _email = email;
        _log = log;
        _userManager = userManager;
        _roleManager = roleManager;
    }

    public async Task<IActionResult> Index(string? q, string? role, int page = 1)
    {
        SetActiveNav("users");
        SetBreadcrumb(("Tài khoản & phân quyền", null));

        const int pageSize = 25;
        var query = _userManager.Users.AsQueryable();
        if (!string.IsNullOrWhiteSpace(q))
            query = query.Where(u => (u.Email != null && u.Email.ToLower().Contains(q.ToLower())) || u.FullName.ToLower().Contains(q.ToLower()) || (u.PhoneNumber != null && u.PhoneNumber.ToLower().Contains(q.ToLower())));
        else
            // Người chỉ có hồ sơ liên hệ (chưa có email đăng nhập) nằm ở trang Cư dân; tìm theo tên hoặc số điện thoại thì vẫn ra.
            query = query.Where(u => u.Email != null);
        // Lọc vai trò trong câu truy vấn, trước khi chia trang (lọc sau thì trang thiếu dòng và tổng sai).
        if (!string.IsNullOrEmpty(role))
            query = query.Where(u => Db.UserRoles.Any(ur => ur.UserId == u.Id && Db.Roles.Any(r => r.Id == ur.RoleId && r.Name == role)));

        var total = await query.CountAsync();
        var users = await query.OrderByDescending(u => u.CreatedAt).ThenBy(u => u.Id)
            .Skip((page - 1) * pageSize).Take(pageSize)
            .ToListAsync();

        // Vai trò và căn đang ở của cả trang: hai truy vấn thay vì hai truy vấn cho mỗi người.
        var ids = users.Select(u => u.Id).ToList();
        var rolesOf = (await (from ur in Db.UserRoles
                              join r in Db.Roles on ur.RoleId equals r.Id
                              where ids.Contains(ur.UserId)
                              select new { ur.UserId, r.Name }).ToListAsync())
            .ToLookup(x => x.UserId, x => x.Name!);
        var unitsOf = (await Db.ApartmentResidents.Where(r => ids.Contains(r.UserId) && r.MoveOutDate == null)
                .Select(r => new { r.UserId, r.Apartment.UnitCode }).ToListAsync())
            .ToLookup(x => x.UserId, x => x.UnitCode);

        var rows = users.Select(u => new UserListVm
        {
            Id = u.Id, Email = u.Email ?? "", FullName = u.FullName,
            Phone = u.PhoneNumber,
            LockedOut = u.LockoutEnd != null && u.LockoutEnd > DateTimeOffset.UtcNow,
            CreatedAt = u.CreatedAt,
            Roles = rolesOf[u.Id].OrderBy(x => x).ToList(),
            ApartmentCodes = unitsOf[u.Id].Any() ? string.Join(", ", unitsOf[u.Id]) : null
        }).ToList();

        ViewBag.Q = q; ViewBag.Role = role;
        ViewBag.CanManage = await HttpContext.RequestServices
            .GetRequiredService<t.Infrastructure.Security.PermissionService>().HasAsync(User, "users.manage");
        ViewBag.AllRoles = await _roleManager.Roles.Select(r => r.Name!).ToListAsync();
        ViewBag.Pager = new PageInfo
        {
            Page = page, PageSize = pageSize, TotalCount = total,
            Url = pp => Url.Action(nameof(Index), new { q, role, page = pp }) ?? "#"
        };
        return View(rows);
    }

    public async Task<IActionResult> Suggest(string? q, int limit = 8)
    {
        if (string.IsNullOrWhiteSpace(q)) return Json(Array.Empty<object>());
        q = q.Trim();
        var rows = await _userManager.Users
            .Where(u => (u.Email != null && u.Email.ToLower().Contains(q.ToLower())) || u.FullName.ToLower().Contains(q.ToLower()) || (u.PhoneNumber != null && u.PhoneNumber.ToLower().Contains(q.ToLower())))
            .OrderByDescending(u => u.CreatedAt)
            .Take(limit)
            .Select(u => new
            {
                title = u.FullName,
                subtitle = u.Email + (u.Email != null && u.PhoneNumber != null ? ", " : "") + u.PhoneNumber,
                url = Url.Action(nameof(Edit), new { id = u.Id }) ?? "#",
                icon = "person"
            })
            .ToListAsync();
        return Json(rows);
    }

    /// <summary>Vai trò gán được khi tạo tài khoản: cư dân tạo từ trang căn hộ kèm hồ sơ cư trú, không tạo ở đây.</summary>
    private Task<List<string>> StaffRolesAsync() =>
        _roleManager.Roles.Where(r => r.Name != SeedData.RoleTenant).Select(r => r.Name!).OrderBy(n => n).ToListAsync();

    [t.Infrastructure.Security.Permission("users.manage")]
    public async Task<IActionResult> Create()
    {
        SetActiveNav("users");
        SetBreadcrumb(("Tài khoản & phân quyền", Url.Action(nameof(Index))), ("Thêm nhân viên", null));
        return View(nameof(Edit), new UserEditVm { AllRoles = await StaffRolesAsync() });
    }

    /// <summary>Tạo tài khoản quản lý hoặc kỹ thuật viên chưa có mật khẩu; người đó tự đặt mật khẩu qua liên kết trong thư.</summary>
    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> Create(UserEditVm input)
    {
        SetActiveNav("users");
        ModelState.Remove(nameof(input.Id));
        input.Id = "";
        input.AllRoles = await StaffRolesAsync();
        if (input.SelectedRoles.Count == 0 || input.SelectedRoles.Except(input.AllRoles).Any())
            ModelState.AddModelError(nameof(input.SelectedRoles), "Chọn ít nhất một vai trò nhân viên.");
        if (!ModelState.IsValid) return View(nameof(Edit), input);

        var u = t.Infrastructure.Residents.PendingAccounts.New(input.FullName, input.Phone, input.Email, null);
        u.EmailConfirmed = true;
        await using var tx = Db.Database.IsRelational() ? await Db.Database.BeginTransactionAsync() : null;
        var created = await _userManager.CreateAsync(u);
        if (created.Succeeded) created = await _userManager.AddToRolesAsync(u, input.SelectedRoles);
        if (!created.Succeeded)
        {
            ModelState.AddModelError(nameof(input.Email), created.Errors.Any(e => e.Code is "DuplicateEmail" or "DuplicateUserName")
                ? $"Email {input.Email} đã được tài khoản khác sử dụng."
                : string.Join(" · ", created.Errors.Select(e => e.Description)));
            return View(nameof(Edit), input);
        }
        if (tx != null) await tx.CommitAsync();

        var link = Url.Action("ResetPassword", "Home",
            new { area = "", email = u.Email, token = await _userManager.GeneratePasswordResetTokenAsync(u) }, Request.Scheme)!;
        try
        {
            await _email.SendAsync(u.Email!, "Tài khoản nhân viên Ban quản lý",
                $"<p>Chào {System.Net.WebUtility.HtmlEncode(u.FullName)},</p><p>Ban quản lý đã tạo tài khoản làm việc cho bạn.</p>" +
                $"<p><a href=\"{System.Net.WebUtility.HtmlEncode(link)}\">Đặt mật khẩu để đăng nhập</a></p>" +
                "<p>Liên kết có hiệu lực một ngày. Quá hạn thì dùng mục Quên mật khẩu ở trang đăng nhập.</p>");
            TempData["Success"] = $"Đã tạo tài khoản {u.FullName} và gửi thư đặt mật khẩu tới {u.Email}.";
        }
        catch (Exception ex)
        {
            _log.LogWarning(ex, "Could not send staff account email");
            TempData["Warning"] = $"Đã tạo tài khoản {u.FullName} nhưng chưa gửi được thư. Nhắc người đó dùng mục Quên mật khẩu.";
        }
        return RedirectToAction(nameof(Index));
    }

    [t.Infrastructure.Security.Permission("users.manage")]
    public async Task<IActionResult> Edit(string id)
    {
        SetActiveNav("users");
        var u = await _userManager.FindByIdAsync(id);
        if (u == null) return NotFound();
        SetBreadcrumb(("Tài khoản & phân quyền", Url.Action(nameof(Index))), (u.FullName, null));

        var roles = await _userManager.GetRolesAsync(u);
        var allRoles = await _roleManager.Roles.Select(r => r.Name!).ToListAsync();
        var vm = new UserEditVm
        {
            Id = u.Id, Email = u.Email!, FullName = u.FullName,
            Phone = u.PhoneNumber,
            LockedOut = u.LockoutEnd != null && u.LockoutEnd > DateTimeOffset.UtcNow,
            SelectedRoles = roles.ToList(), AllRoles = allRoles
        };
        return View(vm);
    }

    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> Edit(UserEditVm input)
    {
        if (!ModelState.IsValid)
        {
            input.AllRoles = await _roleManager.Roles.Select(r => r.Name!).ToListAsync();
            return View(input);
        }

        var u = await _userManager.FindByIdAsync(input.Id);
        if (u == null) return NotFound();
        if (u.Id == _userManager.GetUserId(User) && !input.SelectedRoles.Contains(SeedData.RoleAdmin)
            && await _userManager.IsInRoleAsync(u, SeedData.RoleAdmin))
        {
            TempData["Danger"] = "Không thể tự bỏ vai trò quản trị của chính mình.";
            return RedirectToAction(nameof(Index));
        }

        // Vai trò phải là vai trò có thật (AddToRolesAsync với tên lạ ném lỗi 500).
        var allRoles = await _roleManager.Roles.Select(r => r.Name!).ToListAsync();
        if (input.SelectedRoles.Except(allRoles).Any())
        {
            TempData["Danger"] = "Vai trò không hợp lệ.";
            return RedirectToAction(nameof(Edit), new { id = input.Id });
        }

        u.FullName = input.FullName;
        u.PhoneNumber = input.Phone;

        if (!string.Equals(u.Email, input.Email, StringComparison.OrdinalIgnoreCase))
        {
            u.Email = input.Email;
            u.UserName = input.Email;
            u.NormalizedEmail = input.Email.ToUpperInvariant();
            u.NormalizedUserName = input.Email.ToUpperInvariant();
        }

        var updated = await _userManager.UpdateAsync(u);
        if (!updated.Succeeded)
        {
            TempData["Danger"] = updated.Errors.Any(e => e.Code is "DuplicateEmail" or "DuplicateUserName")
                ? $"Email {input.Email} đã được tài khoản khác sử dụng."
                : string.Join(" · ", updated.Errors.Select(e => e.Description));
            return RedirectToAction(nameof(Edit), new { id = input.Id });
        }

        var current = await _userManager.GetRolesAsync(u);
        var toAdd = input.SelectedRoles.Except(current);
        var toRemove = current.Except(input.SelectedRoles);
        if (toAdd.Any()) await _userManager.AddToRolesAsync(u, toAdd);
        if (toRemove.Any()) await _userManager.RemoveFromRolesAsync(u, toRemove);

        TempData["Success"] = "Đã cập nhật người dùng.";
        return RedirectToAction(nameof(Index));
    }

    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> ToggleLock(string id)
    {
        var u = await _userManager.FindByIdAsync(id);
        if (u == null) return NotFound();
        if (u.Id == _userManager.GetUserId(User))
        {
            TempData["Danger"] = "Không thể tự khoá tài khoản đang đăng nhập.";
            return RedirectToAction(nameof(Index));
        }
        var locked =u.LockoutEnd != null && u.LockoutEnd > DateTimeOffset.UtcNow;
        await _userManager.SetLockoutEnabledAsync(u, true);
        await _userManager.SetLockoutEndDateAsync(u, locked ? null : DateTimeOffset.UtcNow.AddYears(50));
        // Đổi tem bảo mật để phiên đang đăng nhập của tài khoản bị khoá hết hiệu lực ở lần kiểm tra kế tiếp.
        if (!locked) await _userManager.UpdateSecurityStampAsync(u);
        TempData["Success"] = locked ? "Đã mở khoá tài khoản." : "Đã khoá tài khoản.";
        return RedirectToAction(nameof(Index));
    }
}
