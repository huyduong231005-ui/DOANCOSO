using Microsoft.AspNetCore.Identity;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using t.Areas.Tenant.Models;
using t.Data;
using t.Infrastructure.Residents;
using t.Infrastructure.Storage;
using t.Models.Entities;

namespace t.Areas.Tenant.Controllers;

public class ProfileController : TenantBaseController
{
    private readonly UserManager<AppUser> _userManager;

    private readonly FileStorageService _storage;

    public ProfileController(AppDbContext db, UserManager<AppUser> userManager, FileStorageService storage) : base(db)
    {
        _storage = storage;
        _userManager = userManager;
    }

    public async Task<IActionResult> Index()
    {
        var u = await _userManager.GetUserAsync(User);
        if (u == null) return Unauthorized();
        var vm = new TenantProfileVm
        {
            FullName = u.FullName, Email = u.Email!,
            Phone = u.PhoneNumber
        };
        return await ShowAsync(vm);
    }

    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> Index(TenantProfileVm input)
    {
        if (!ModelState.IsValid) return await ShowAsync(input);
        var u = await _userManager.GetUserAsync(User);
        if (u == null) return Unauthorized();

        if (!await Db.IsNamedOnContractAsync(u.Id)) u.FullName = input.FullName.Trim();
        u.PhoneNumber = string.IsNullOrWhiteSpace(input.Phone) ? null : input.Phone.Trim();
        var result = await _userManager.UpdateAsync(u);
        if (!result.Succeeded)
        {
            TempData["Danger"] = "Không lưu được hồ sơ: " + string.Join(" · ", result.Errors.Select(e => e.Description));
            return RedirectToAction(nameof(Index));
        }

        TempData["Success"] = "Đã cập nhật hồ sơ.";
        return RedirectToAction(nameof(Index));
    }

    /// <summary>Mở bản quét hợp đồng do chính mình ký.</summary>
    public async Task<IActionResult> ContractScan(int id)
    {
        var c = await MyContracts().FirstOrDefaultAsync(x => x.Id == id);
        return c?.ScanPath == null ? NotFound() : t.Areas.Admin.Controllers.ContractsController.ScanFile(this, _storage, c);
    }

    private async Task<IActionResult> ShowAsync(TenantProfileVm vm)
    {
        SetActiveNav("profile");
        SetBreadcrumb(("Hồ sơ và hợp đồng", null));
        ViewBag.NameLocked = await Db.IsNamedOnContractAsync(CurrentUserId!);
        ViewBag.Contracts = await MyContracts().Include(c => c.Landlord).Include(c => c.Resident).ThenInclude(r => r.Apartment).ThenInclude(a => a.Building)
            .OrderByDescending(c => c.StartDate).ToListAsync();
        return View(nameof(Index), vm);
    }
}
