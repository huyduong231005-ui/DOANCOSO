using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using t.Areas.Admin.Models;
using t.Data;
using t.Infrastructure.Residents;
using t.Infrastructure.Security;
using t.Infrastructure.Storage;
using t.Infrastructure.Time;
using t.Models.Entities;

namespace t.Areas.Admin.Controllers;

/// <summary>Hợp đồng của cư dân: ký với ban quản lý, hoặc người thuê ký với chủ căn.</summary>
[Permission("residents.view", "residents.manage")]
public class ContractsController : AdminBaseController
{
    public const string ScanFolder = "hop-dong";
    private readonly FileStorageService _storage;

    public ContractsController(AppDbContext db, FileStorageService storage) : base(db) => _storage = storage;

    public async Task<IActionResult> Index(string? q, ContractView view = ContractView.Current, int? buildingId = null, bool? fromOwner = null, int page = 1)
    {
        SetActiveNav("contracts");
        SetBreadcrumb(("Cư dân", Url.Action("Index", "Residents")), ("Hợp đồng", null));
        const int pageSize = 25;
        var today = VnTime.Today;

        var key = q?.Trim().ToLower() ?? "";
        List<ContractRow> model;
        int total;
        var skip = (Math.Max(page, 1) - 1) * pageSize;
        if (view == ContractView.Missing)
        {
            var people = Db.ResidentsWithoutContract().Where(r => (buildingId == null || r.Apartment.BuildingId == buildingId)
                && (key == "" || r.User.FullName.ToLower().Contains(key) || r.Apartment.UnitCode.ToLower().Contains(key)));
            total = await people.CountAsync();
            // Người thuê lên trước: hợp đồng thuê có hạn nên cần ghi sớm hơn.
            model = await people.OrderByDescending(r => r.Role == ResidentRole.Tenant).ThenBy(r => r.Apartment.UnitCode).ThenBy(r => r.Id)
                .Skip(skip).Take(pageSize).Select(r => new ContractRow
                {
                    ResidentId = r.Id, FullName = r.User.FullName, Role = r.Role, UnitCode = r.Apartment.UnitCode, MoveInDate = r.MoveInDate
                }).ToListAsync();
        }
        else
        {
            var rows = ContractsOf(view, today).Where(c => (buildingId == null || c.Resident.Apartment.BuildingId == buildingId)
                && (fromOwner == null || (c.LandlordId != null) == fromOwner)
                && (key == "" || c.Number.ToLower().Contains(key) || c.Resident.User.FullName.ToLower().Contains(key)
                    || c.Resident.Apartment.UnitCode.ToLower().Contains(key)
                    || (c.Landlord != null && c.Landlord.FullName.ToLower().Contains(key))));
            total = await rows.CountAsync();
            // Sắp hết hạn lên trước, không thời hạn xuống cuối; danh sách đã kết thúc thì bản mới nhất lên trước.
            var ordered = view == ContractView.Closed
                ? rows.OrderByDescending(c => c.EndedOn ?? c.EndDate).ThenBy(c => c.Id)
                : rows.OrderBy(c => c.EndDate ?? DateTime.MaxValue.Date).ThenBy(c => c.Id);
            model = await ordered.Skip(skip).Take(pageSize).Select(c => new ContractRow
            {
                ContractId = c.Id, ResidentId = c.ResidentId, FullName = c.Resident.User.FullName, Role = c.Resident.Role,
                UnitCode = c.Resident.Apartment.UnitCode, MoveInDate = c.Resident.MoveInDate,
                LandlordName = c.Landlord == null ? null : c.Landlord.FullName,
                StartDate = c.StartDate, EndDate = c.EndDate, EndedOn = c.EndedOn, MonthlyRent = c.MonthlyRent
            }).ToListAsync();
        }

        ViewBag.Counts = new Dictionary<ContractView, int>
        {
            [ContractView.Current] = await ContractsOf(ContractView.Current, today).CountAsync(),
            [ContractView.Expiring] = await Db.ExpiringContracts(today).CountAsync(),
            [ContractView.Lapsed] = await Db.LapsedContracts(today).CountAsync(),
            [ContractView.Missing] = await Db.ResidentsWithoutContract().CountAsync()
        };
        ViewBag.Buildings = await Db.Buildings.OrderBy(b => b.Code).ToListAsync();
        ViewBag.Q = q; ViewBag.View = view; ViewBag.BuildingId = buildingId; ViewBag.FromOwner = fromOwner;
        ViewBag.Pager = new PageInfo
        {
            Page = page, PageSize = pageSize, TotalCount = total,
            Url = p => Url.Action(nameof(Index), new { q, view, buildingId, fromOwner, page = p }) ?? "#"
        };
        return View(model);
    }

    private IQueryable<Contract> ContractsOf(ContractView view, DateTime today) => view switch
    {
        ContractView.Expiring => Db.ExpiringContracts(today),
        ContractView.Lapsed => Db.LapsedContracts(today),
        ContractView.Closed => Db.Contracts.Where(c => c.EndedOn != null || c.EndDate < today),
        // Hợp đồng ký nối tiếp mà chưa tới ngày cũng là hợp đồng còn giá trị.
        _ => Db.Contracts.Where(c => c.EndedOn == null && (c.EndDate == null || c.EndDate >= today))
    };

    public async Task<IActionResult> Details(int id)
    {
        var c = await LoadAsync(id);
        if (c == null) return NotFound();
        SetPage(c.Resident, c.Number);
        ViewBag.History = await Db.Contracts.Where(x => x.ResidentId == c.ResidentId && x.Id != id)
            .OrderByDescending(x => x.StartDate).ToListAsync();
        return View(c);
    }

    /// <summary>Mở bản quét. Tệp nằm ngoài wwwroot nên đây là đường duy nhất, đi qua kiểm quyền của controller.</summary>
    public async Task<IActionResult> Scan(int id)
    {
        var c = await Db.Contracts.FirstOrDefaultAsync(x => x.Id == id);
        return c?.ScanPath == null ? NotFound() : ScanFile(this, _storage, c);
    }

    internal static IActionResult ScanFile(Controller page, FileStorageService storage, Contract c)
    {
        var path = storage.PrivatePath(ScanFolder, c.ScanPath!);
        if (!System.IO.File.Exists(path)) return page.NotFound();
        new Microsoft.AspNetCore.StaticFiles.FileExtensionContentTypeProvider().TryGetContentType(path, out var type);
        page.Response.Headers.CacheControl = "private, no-store";
        return page.PhysicalFile(path, type ?? "application/octet-stream");
    }

    /// <summary>Lập hợp đồng cho một người đang ở; có renewId thì điền sẵn theo hợp đồng cũ để gia hạn.</summary>
    [Permission("residents.manage")]
    public async Task<IActionResult> Create(int residentId, int? renewId)
    {
        var r = await FindResidentAsync(residentId);
        if (r == null) return NotFound();
        var today = VnTime.Today;
        var old = await Db.Contracts.Include(c => c.Landlord)
            .Where(c => c.ResidentId == residentId && (renewId == null || c.Id == renewId))
            .OrderByDescending(c => c.StartDate).FirstOrDefaultAsync();
        // Người thuê mới của căn thường ký với đúng chủ căn của lần thuê trước.
        var landlord = old?.Landlord ?? await Db.Contracts.Where(c => c.Resident.ApartmentId == r.ApartmentId && c.LandlordId != null)
                .OrderByDescending(c => c.StartDate).Select(c => c.Landlord).FirstOrDefaultAsync()
            ?? await Db.ApartmentResidents.Where(x => x.ApartmentId == r.ApartmentId && x.Role == ResidentRole.Owner)
                .OrderByDescending(x => x.MoveInDate).Select(x => x.User).FirstOrDefaultAsync();
        var start = old == null ? r.MoveInDate.Date
            : old.EndedOn == null && old.EndDate is { } last ? last.AddDays(1) : today;
        var months = old?.EndDate is { } end ? Math.Max(1, (int)Math.Round((end.AddDays(1) - old.StartDate).Days / 30.44)) : 12;
        var vm = new ContractEditVm
        {
            ResidentId = residentId,
            Number = await NextNumberAsync(r.Apartment.UnitCode, start.Year),
            FromOwner = r.Role == ResidentRole.Tenant && (old == null || old.LandlordId != null),
            LandlordName = r.Role == ResidentRole.Tenant ? landlord?.FullName : null,
            LandlordPhone = r.Role == ResidentRole.Tenant ? landlord?.PhoneNumber : null,
            StartDate = start,
            EndDate = r.Role == ResidentRole.Tenant || old?.EndDate != null ? start.AddMonths(months).AddDays(-1) : null,
            MonthlyRent = old?.MonthlyRent
        };
        return ShowForm(vm, r, null);
    }

    [Permission("residents.manage")]
    public async Task<IActionResult> Edit(int id)
    {
        var c = await LoadAsync(id);
        if (c == null) return NotFound();
        return ShowForm(new ContractEditVm
        {
            Id = c.Id, ResidentId = c.ResidentId, Number = c.Number,
            FromOwner = c.LandlordId != null, LandlordName = c.Landlord?.FullName, LandlordPhone = c.Landlord?.PhoneNumber,
            StartDate = c.StartDate, EndDate = c.EndDate, MonthlyRent = c.MonthlyRent, Note = c.Note
        }, c.Resident, c);
    }

    [HttpPost, ValidateAntiForgeryToken]
    [RequestSizeLimit(15 * 1024 * 1024)]
    public async Task<IActionResult> Edit(ContractEditVm input, CancellationToken ct)
    {
        var c = input.Id == 0 ? null : await LoadAsync(input.Id);
        if (input.Id != 0 && c == null) return NotFound();
        var r = c?.Resident ?? await FindResidentAsync(input.ResidentId);
        if (r == null) return NotFound();

        await using var tx = Db.Database.IsNpgsql() ? await Db.Database.BeginTransactionAsync(ct) : null;
        // Cùng khoá căn với việc ghi nhận chuyển đi, nên hai người thao tác một lúc không tạo ra hai hợp đồng chồng nhau.
        if (tx != null)
            await Db.Database.ExecuteSqlInterpolatedAsync($"""SELECT 1 FROM "CanHo" WHERE "CanHoId"={r.ApartmentId} FOR NO KEY UPDATE""", ct);
        await CheckAsync(input, r, c);
        if (!ModelState.IsValid) return ShowForm(input, r, c);

        string? oldScan = null, newScan = null;
        if (input.Scan != null)
        {
            var saved = await _storage.SavePrivateAsync(input.Scan, ScanFolder, ct);
            if (!saved.Success)
            {
                ModelState.AddModelError(nameof(input.Scan), saved.Error!);
                return ShowForm(input, r, c);
            }
            newScan = saved.Url;
            oldScan = c?.ScanPath;
        }

        var isNew = c == null;
        c ??= new Contract { ResidentId = r.Id };
        c.Number = input.Number.Trim();
        c.StartDate = input.StartDate.Date;
        c.EndDate = input.EndDate?.Date;
        c.MonthlyRent = r.Role == ResidentRole.Tenant ? input.MonthlyRent : null;
        c.Note = string.IsNullOrWhiteSpace(input.Note) ? null : input.Note.Trim();
        c.ScanPath = newScan ?? c.ScanPath;
        await SetLandlordAsync(c, input);
        if (isNew) Db.Contracts.Add(c);
        try
        {
            await Db.SaveChangesAsync(ct);
            if (tx != null) await tx.CommitAsync(ct);
        }
        catch (DbUpdateException ex) when (AppDbContext.IsContractNumberConflict(ex))
        {
            DeleteScan(newScan);
            if (newScan != null) c.ScanPath = oldScan;
            ModelState.AddModelError(nameof(input.Number), "Số hợp đồng này đã có.");
            return ShowForm(input, r, isNew ? null : c);
        }
        DeleteScan(oldScan);
        TempData["Success"] = isNew ? $"Đã lưu hợp đồng {c.Number}." : $"Đã cập nhật hợp đồng {c.Number}.";
        return RedirectToAction(nameof(Details), new { id = c.Id });
    }

    private async Task CheckAsync(ContractEditVm input, ApartmentResident r, Contract? current)
    {
        if (current == null && await Db.ApartmentResidents.AnyAsync(x => x.Id == r.Id && x.MoveOutDate != null))
            ModelState.AddModelError("", $"{r.User.FullName} đã chuyển đi nên không lập hợp đồng mới được.");
        if (r.Role == ResidentRole.Member)
            ModelState.AddModelError("", "Thành viên trong hộ đi theo hợp đồng của chủ sở hữu hoặc người thuê.");
        if (r.Role == ResidentRole.Owner && input.FromOwner)
            ModelState.AddModelError(nameof(input.FromOwner), "Chủ sở hữu chỉ ký với ban quản lý.");
        if (input.FromOwner && Digits(input.LandlordPhone) is var phone && phone != "" && phone == Digits(r.User.PhoneNumber))
            ModelState.AddModelError(nameof(input.LandlordPhone), "Đây là số điện thoại của người thuê. Nhập số của chủ căn.");
        if (r.Role == ResidentRole.Tenant && input.EndDate == null)
            ModelState.AddModelError(nameof(input.EndDate), "Hợp đồng thuê phải có ngày kết thúc.");
        if (current?.EndedOn != null && input.EndDate < current.EndedOn)
            ModelState.AddModelError(nameof(input.EndDate), $"Hợp đồng đã chấm dứt ngày {current.EndedOn:dd/MM/yyyy}, ngày kết thúc không được trước ngày đó.");

        var number = input.Number?.Trim();
        if (await Db.Contracts.AnyAsync(c => c.Number == number && c.Id != input.Id))
            ModelState.AddModelError(nameof(input.Number), "Số hợp đồng này đã có.");
        // Hợp đồng đã chấm dứt chỉ là lịch sử, không cản hợp đồng khác.
        if (current?.EndedOn != null) return;
        var others = await Db.Contracts.Where(c => c.ResidentId == r.Id && c.Id != input.Id && c.EndedOn == null).ToListAsync();
        var clash = others.FirstOrDefault(c => Contract.Overlaps(input.StartDate, input.EndDate, c.StartDate, c.EndDate));
        if (clash != null)
            ModelState.AddModelError(nameof(input.StartDate), $"Trùng thời gian với hợp đồng {clash.Number} "
                + (clash.EndDate is { } end ? $"({clash.StartDate:dd/MM/yyyy} đến {end:dd/MM/yyyy})." : "(không thời hạn). Chấm dứt hợp đồng đó trước."));
    }

    /// <summary>Chủ căn đã có trong hệ thống (cùng tên, cùng số điện thoại) thì dùng lại, chưa có thì thêm người mới.</summary>
    private async Task SetLandlordAsync(Contract c, ContractEditVm input)
    {
        if (!input.FromOwner)
        {
            c.LandlordId = null;
            c.Landlord = null;
            return;
        }
        var name = input.LandlordName!.Trim();
        var phone = Digits(input.LandlordPhone);
        if (c.Landlord != null && c.Landlord.FullName == name && Digits(c.Landlord.PhoneNumber) == phone) return;
        var sameName = await Db.Users.Where(u => u.FullName.ToLower() == name.ToLower()).ToListAsync();
        c.Landlord = sameName.FirstOrDefault(u => phone != "" && Digits(u.PhoneNumber) == phone)
            ?? PendingAccounts.New(name, input.LandlordPhone, null, null);
    }

    private static string Digits(string? phone) => string.Concat((phone ?? "").Where(char.IsDigit));

    /// <summary>Chấm dứt trước hạn. Hợp đồng chưa tới ngày bắt đầu thì đây là huỷ.</summary>
    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> End(int id, DateTime endedOn, string? reason)
    {
        var c = await LoadAsync(id);
        if (c == null) return NotFound();
        var today = VnTime.Today;
        var first = c.StartDate < today ? c.StartDate : today;
        var error = c.StateOn(today) is ContractState.Ended or ContractState.Expired ? "Hợp đồng này đã kết thúc."
            : !ModelState.IsValid || endedOn.Date < first || endedOn.Date > today ? $"Ngày chấm dứt phải từ {first:dd/MM/yyyy} đến hôm nay."
            : string.IsNullOrWhiteSpace(reason) || reason.Length > 500 ? "Nhập lý do chấm dứt (tối đa 500 ký tự)."
            : null;
        if (error != null)
        {
            TempData["Danger"] = error;
            return RedirectToAction(nameof(Details), new { id });
        }
        c.EndedOn = endedOn.Date;
        c.EndReason = reason!.Trim();
        if (await TrySaveAsync()) TempData["Success"] = $"Đã chấm dứt hợp đồng {c.Number}.";
        return RedirectToAction(nameof(Details), new { id });
    }

    /// <summary>Xoá hợp đồng nhập nhầm (xoá mềm, nhật ký vẫn ghi).</summary>
    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> Delete(int id)
    {
        var c = await LoadAsync(id);
        if (c == null) return NotFound();
        Db.Contracts.Remove(c);
        if (!await TrySaveAsync()) return RedirectToAction(nameof(Details), new { id });
        TempData["Success"] = $"Đã xoá hợp đồng {c.Number}.";
        return RedirectToAction("Details", "Apartments", new { id = c.Resident.ApartmentId });
    }

    private Task<Contract?> LoadAsync(int id) =>
        Db.Contracts.Include(c => c.Landlord).Include(c => c.Resident).ThenInclude(r => r.Apartment).FirstOrDefaultAsync(c => c.Id == id);

    private Task<ApartmentResident?> FindResidentAsync(int id) =>
        Db.ApartmentResidents.Include(r => r.Apartment).FirstOrDefaultAsync(r => r.Id == id && r.MoveOutDate == null);

    private async Task<string> NextNumberAsync(string unitCode, int year)
    {
        var stem = $"HD-{unitCode}-{year}";
        var used = await Db.Contracts.Where(c => c.Number.StartsWith(stem)).Select(c => c.Number).ToListAsync();
        var next = stem;
        for (var i = 2; used.Contains(next); i++) next = $"{stem}-{i}";
        return next;
    }

    private void DeleteScan(string? name)
    {
        if (name != null) System.IO.File.Delete(_storage.PrivatePath(ScanFolder, name));
    }

    private ViewResult ShowForm(ContractEditVm vm, ApartmentResident r, Contract? current)
    {
        vm.Resident = r;
        vm.HasScan = current?.ScanPath != null;
        SetPage(r, vm.Id == 0 ? "Hợp đồng mới" : "Sửa hợp đồng");
        return View(nameof(Edit), vm);
    }

    private void SetPage(ApartmentResident r, string title)
    {
        SetActiveNav("contracts");
        SetBreadcrumb(("Hợp đồng", Url.Action(nameof(Index))),
            (r.Apartment.UnitCode, Url.Action("Details", "Apartments", new { id = r.ApartmentId })), (title, null));
    }
}
