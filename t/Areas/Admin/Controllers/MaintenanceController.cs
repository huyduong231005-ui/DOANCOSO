using System.Security.Claims;
using Microsoft.AspNetCore.Identity;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using t.Areas.Admin.Models;
using t.Data;
using t.Infrastructure.Billing;
using t.Infrastructure.Localization;
using t.Infrastructure.Maintenance;
using t.Models.Entities;

namespace t.Areas.Admin.Controllers;

[t.Infrastructure.Security.Permission("maintenance.manage")]
public class MaintenanceController : AdminBaseController
{
    private static readonly string[] TechnicianRoles =
    {
        SeedData.RoleElectrician, SeedData.RolePlumber, SeedData.RoleAcTechnician, SeedData.RoleCarpenter, SeedData.RoleGlazier
    };

    private readonly UserManager<AppUser> _userManager;
    private readonly InvoiceGenerator _invoiceGen;
    private readonly MaintenanceWorkflow _workflow;
    private readonly MaintenanceDispatcher _dispatcher;

    public MaintenanceController(AppDbContext db, UserManager<AppUser> userManager, InvoiceGenerator invoiceGen,
        MaintenanceWorkflow workflow, MaintenanceDispatcher dispatcher) : base(db)
    {
        _dispatcher = dispatcher;
        _userManager = userManager;
        _invoiceGen = invoiceGen;
        _workflow = workflow;
    }

    private string? Me => User.FindFirstValue(ClaimTypes.NameIdentifier);

    public async Task<IActionResult> Index(string? q, MaintenanceStatus? status, MaintenancePriority? priority,
        MaintenanceCategory? category, int? buildingId, bool overdue = false, bool closed = false, int page = 1, int? incidentGroupId = null)
    {
        SetActiveNav("maintenance");
        SetBreadcrumb(("Sự cố & bảo trì", null));

        const int pageSize = 25;
        var now = DateTime.UtcNow;
        var query = Db.MaintenanceRequests.AsNoTracking().AsQueryable();

        if (!string.IsNullOrWhiteSpace(q))
            query = query.Where(r => r.RequestNumber.ToLower().Contains(q.ToLower()) || r.Title.ToLower().Contains(q.ToLower()) || r.Description.ToLower().Contains(q.ToLower())
                || (r.Apartment != null && r.Apartment.UnitCode.ToLower().Contains(q.ToLower())) || (r.Location != null && r.Location.ToLower().Contains(q.ToLower())));
        // Mặc định chỉ hiện việc còn phải làm. Khi tìm theo chữ hoặc xem một nhóm thì tìm trong mọi yêu cầu, kể cả đã đóng.
        if (status.HasValue) query = query.Where(r => r.Status == status.Value);
        else if (closed) query = query.Where(r => r.Status == MaintenanceStatus.Closed || r.Status == MaintenanceStatus.Rejected || r.Status == MaintenanceStatus.Cancelled);
        else if (!overdue && string.IsNullOrWhiteSpace(q) && incidentGroupId == null)
            query = query.Where(r => MaintenanceRequest.ActiveStatuses.Contains(r.Status));
        if (priority.HasValue) query = query.Where(r => r.Priority == priority.Value);
        if (category.HasValue) query = query.Where(r => r.Category == category.Value);
        if (buildingId.HasValue)
            query = query.Where(r => (r.Apartment != null && r.Apartment.BuildingId == buildingId.Value) || r.CommonBuildingId == buildingId.Value);
        if (overdue) query = query.Where(MaintenanceWorkflow.IsOverdue(now));
        if (incidentGroupId.HasValue) query = query.Where(r => r.Id == incidentGroupId || r.IncidentRootId == incidentGroupId);

        var total = await query.CountAsync();
        var rows = await query
            .OrderByDescending(r => closed ? 0 : (int)r.Priority).ThenByDescending(r => r.ReportedAt)
            .Skip((page - 1) * pageSize).Take(pageSize)
            .Select(r => new MaintenanceListVm
            {
                Id = r.Id, RequestNumber = r.RequestNumber, Title = r.Title, IncidentGroupId = r.IncidentRootId ?? (r.IncidentMembers.Any() ? (int?)r.Id : null), AiPending = r.AiPending,
                ApartmentId = r.ApartmentId,
                UnitCode = r.Apartment != null ? r.Apartment.UnitCode : null,
                Location = r.Location,
                BuildingName = r.Apartment != null ? "Toà " + r.Apartment.Building.Code : r.CommonBuilding != null ? "Toà " + r.CommonBuilding.Code : null,
                ReporterName = r.Reporter != null ? r.Reporter.FullName : null,
                AssignedToName = r.AssignedTo != null ? r.AssignedTo.FullName : null,
                Category = r.Category, Priority = r.Priority, Status = r.Status,
                ReportedAt = r.ReportedAt, ResolvedAt = (r.Status == MaintenanceStatus.Resolved || r.Status == MaintenanceStatus.Closed ? r.History.Where(h => h.ToStatus == MaintenanceStatus.Resolved && h.Event == MaintenanceEvent.StatusChange).Max(h => (DateTime?)h.ChangedAt) : null), DueAt = r.DueAt
            }).ToListAsync();
        // Yêu cầu đang tạm dừng: cần lúc bắt đầu dừng để biết có thật sự quá hạn không.
        var pageIds = rows.Where(x => x.Status == MaintenanceStatus.OnHold).Select(x => x.Id).ToList();
        if (pageIds.Count > 0)
        {
            var paused = await MaintenanceWorkflow.PauseStartsAsync(Db.MaintenanceRequests.Where(x => pageIds.Contains(x.Id)));
            foreach (var row in rows) row.PausedAt = paused.GetValueOrDefault(row.Id);
        }

        ViewBag.IncidentGroupId = incidentGroupId;
        ViewBag.Q = q; ViewBag.Status = status; ViewBag.Priority = priority;
        ViewBag.Category = category; ViewBag.BuildingId = buildingId; ViewBag.Overdue = overdue; ViewBag.Closed = closed;
        ViewBag.Buildings = await Db.Buildings.AsNoTracking().OrderBy(b => b.Code).ToListAsync();
        ViewBag.Pager = new PageInfo
        {
            Page = page, PageSize = pageSize, TotalCount = total,
            Url = pp => Url.Action(nameof(Index), new { q, status, priority, category, buildingId, overdue, closed, page = pp, incidentGroupId }) ?? "#"
        };

        var counts = await Db.MaintenanceRequests
            .GroupBy(r => r.Status)
            .Select(g => new { g.Key, Count = g.Count() })
            .ToDictionaryAsync(x => x.Key, x => x.Count);
        ViewBag.StatusCounts = counts;
        ViewBag.OverdueCount = await Db.MaintenanceRequests.CountAsync(MaintenanceWorkflow.IsOverdue(now));
        return View(rows);
    }

    public async Task<IActionResult> Suggest(string? q, int limit = 8)
    {
        if (string.IsNullOrWhiteSpace(q)) return Json(Array.Empty<object>());
        q = q.Trim();
        var raw = await Db.MaintenanceRequests
            .Where(r => r.RequestNumber.ToLower().Contains(q.ToLower()) || r.Title.ToLower().Contains(q.ToLower()) || r.Description.ToLower().Contains(q.ToLower())
                || (r.Apartment != null && r.Apartment.UnitCode.ToLower().Contains(q.ToLower())))
            .OrderByDescending(r => r.ReportedAt)
            .Take(limit)
            .Select(r => new { r.Id, r.RequestNumber, r.Title, Place = r.Apartment != null ? r.Apartment.UnitCode : r.Location, r.Priority, r.Status })
            .ToListAsync();
        return Json(raw.Select(r => new
        {
            title = r.RequestNumber + " · " + r.Title,
            subtitle = r.Place + " · " + r.Priority.Vi() + " · " + r.Status.Vi(),
            url = Url.Action(nameof(Details), new { id = r.Id }) ?? "#",
            icon = "build"
        }));
    }

    public async Task<IActionResult> Details(int id)
    {
        SetActiveNav("maintenance");
        var r = await Db.MaintenanceRequests
            .Include(x => x.Apartment).ThenInclude(a => a!.Building)
            .Include(x => x.Apartment).ThenInclude(a => a!.Residents)
            .Include(x => x.CommonBuilding)
            .Include(x => x.Reporter).Include(x => x.AssignedTo)
            .Include(x => x.Photos)
            .Include(x => x.History).ThenInclude(h => h.ChangedBy)
            .Include(x => x.Triages)
            .AsSplitQuery()
            .FirstOrDefaultAsync(x => x.Id == id);
        if (r == null) return NotFound();
        SetBreadcrumb(("Sự cố & bảo trì", Url.Action(nameof(Index))), (r.RequestNumber, null));

        var matcher = new MaintenanceIncidentMatching(Db);
        ViewBag.RelatedIncidents = await matcher.CandidatesAsync(r);
        ViewBag.IncidentMembers = await MaintenanceIncidentMatching.MembersOf(Db, r.IncidentRootId ?? id).AsNoTracking()
            .Include(x => x.Apartment).Where(x => x.Id != id).OrderBy(x => x.ReportedAt).ToListAsync();
        ViewBag.Staff = await StaffOptionsAsync();
        ViewBag.NextStatuses = MaintenanceWorkflow.NextStatuses(r, WorkflowActor.Manager, Me);
        ViewBag.RepairInvoice = await Db.Invoices
            .Where(i => i.MaintenanceRequestId == id && i.Status != InvoiceStatus.Cancelled)
            .Select(i => new HostOption { Id = i.Id.ToString(), Label = i.InvoiceNumber }).FirstOrDefaultAsync();
        return View(r);
    }

    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> LinkIncident(int id, int otherId)
    {
        var error = await new MaintenanceIncidentMatching(Db).LinkAsync(id, otherId, Me, HttpContext.RequestAborted);
        Flash(error, "Đã liên kết yêu cầu vào nhóm sự cố. Mỗi yêu cầu vẫn có tiến độ riêng.");
        return RedirectToAction(nameof(Details), new { id });
    }

    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> UnlinkIncident(int id)
    {
        var error = await new MaintenanceIncidentMatching(Db).UnlinkAsync(id, Me, HttpContext.RequestAborted);
        Flash(error, "Đã tách yêu cầu khỏi nhóm.");
        return RedirectToAction(nameof(Details), new { id });
    }

    public async Task<IActionResult> DispatchSettings()
    {
        SetActiveNav("maintenance");
        SetBreadcrumb(("Sự cố & bảo trì", Url.Action(nameof(Index))), ("Điều phối kỹ thuật viên", null));
        var rows = await TechnicianAccounts().OrderBy(x => x.FullName).ToListAsync();
        var ids = rows.Select(x => x.Id).ToList();
        var profiles = await Db.TechnicianDispatchProfiles.AsNoTracking().Where(x => ids.Contains(x.UserId))
            .ToDictionaryAsync(x => x.UserId);
        ViewBag.Buildings = await Db.Buildings.AsNoTracking().OrderBy(b => b.Code).ToListAsync();
        ViewBag.Sla = await Db.SlaPolicies.AsNoTracking().OrderByDescending(x => x.Priority).ToListAsync();
        return View(rows.Select(x => new DispatchProfileRow(x.Id, x.FullName, profiles.GetValueOrDefault(x.Id))).ToList());
    }

    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> SaveDispatchProfile(string userId, bool available, int? buildingId,
        string start, string end, int maxActive, uint xmin, bool existing)
    {
        if (!ModelState.IsValid || string.IsNullOrWhiteSpace(userId)
            || !await TechnicianAccounts().AnyAsync(u => u.Id == userId)
            || (buildingId.HasValue && !await Db.Buildings.AnyAsync(b => b.Id == buildingId.Value))
            || !TimeOnly.TryParseExact(start, "HH:mm", out var starts)
            || !TimeOnly.TryParseExact(end, "HH:mm", out var ends)
            || maxActive is < 1 or > 100)
        {
            Flash("Cấu hình không hợp lệ. Kiểm tra ca làm, toà nhà và số việc tối đa (1–100).", "");
            return RedirectToAction(nameof(DispatchSettings));
        }
        var profile = await Db.TechnicianDispatchProfiles.FindAsync(userId);
        if ((profile != null) != existing || (profile != null && profile.Xmin != xmin))
        {
            Flash(MaintenanceWorkflow.ConflictMessage, "");
            return RedirectToAction(nameof(DispatchSettings));
        }
        if (profile == null)
        {
            profile = new TechnicianDispatchProfile { UserId = userId };
            Db.TechnicianDispatchProfiles.Add(profile);
        }
        profile.Available = available;
        profile.BuildingId = buildingId;
        profile.StartMinute = starts.Hour * 60 + starts.Minute;
        profile.EndMinute = ends.Hour * 60 + ends.Minute;
        profile.MaxActive = maxActive;
        try { await Db.SaveChangesAsync(); Flash(null, "Đã lưu cấu hình điều phối."); }
        catch (DbUpdateException)
        {
            Db.ChangeTracker.Clear();
            Flash(MaintenanceWorkflow.ConflictMessage, "");
        }
        return RedirectToAction(nameof(DispatchSettings));
    }

    private const int MaxSlaMinutes = 30 * 24 * 60;

    /// <summary>Đổi thời hạn theo mức ưu tiên. Chỉ áp cho yêu cầu mới hoặc yêu cầu đổi mức sau đó; hạn đã báo với người dùng giữ nguyên.</summary>
    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> SaveSla(List<SlaPolicy> sla)
    {
        var current = await Db.SlaPolicies.ToListAsync();
        if (sla.Count != current.Count || sla.DistinctBy(x => x.Priority).Count() != current.Count
            || sla.Any(x => current.All(c => c.Priority != x.Priority) || x.ResponseMinutes < 1
                            || x.ResolveMinutes < x.ResponseMinutes || x.ResolveMinutes > MaxSlaMinutes))
        {
            Flash("Thời hạn không hợp lệ: phản hồi từ 1 phút, hoàn tất không ngắn hơn phản hồi và tối đa 30 ngày.", "");
            return RedirectToAction(nameof(DispatchSettings));
        }
        foreach (var row in current)
        {
            var input = sla.Single(x => x.Priority == row.Priority);
            row.ResponseMinutes = input.ResponseMinutes;
            row.ResolveMinutes = input.ResolveMinutes;
        }
        await Db.SaveChangesAsync();
        Flash(null, "Đã lưu thời hạn xử lý. Yêu cầu đang mở giữ hạn cũ.");
        return RedirectToAction(nameof(DispatchSettings));
    }

    private IQueryable<AppUser> TechnicianAccounts()
    {
        var now = DateTimeOffset.UtcNow;
        return (from u in Db.Users
                join ur in Db.UserRoles on u.Id equals ur.UserId
                join role in Db.Roles on ur.RoleId equals role.Id
                where TechnicianRoles.Contains(role.Name!) && (u.LockoutEnd == null || u.LockoutEnd < now)
                select u).Distinct();
    }

    public async Task<IActionResult> Create(int? apartmentId)
    {
        SetActiveNav("maintenance");
        SetBreadcrumb(("Sự cố & bảo trì", Url.Action(nameof(Index))), ("Ghi sự cố", null));
        var vm = new MaintenanceEditVm
        {
            ApartmentId = apartmentId
        };
        await PopulateLookupsAsync(vm);
        return View("Edit", vm);
    }

    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> Edit(MaintenanceEditVm input)
    {
        // Đúng một nơi xảy ra: căn hộ, hoặc toà + vị trí khu vực chung (khớp CK_YeuCauSuCo_NoiXayRa).
        var isCommon = input.CommonArea ?? input.ApartmentId is null or 0;
        if (isCommon && (input.CommonBuildingId is null or 0 || string.IsNullOrWhiteSpace(input.Location)))
            ModelState.AddModelError(nameof(input.CommonBuildingId), "Chọn toà và ghi vị trí khu vực chung.");
        else if (!isCommon && input.ApartmentId is null or 0)
            ModelState.AddModelError(nameof(input.ApartmentId), "Chọn căn hộ xảy ra sự cố.");
        else if (isCommon ? !await Db.Buildings.AnyAsync(b => b.Id == input.CommonBuildingId)
                          : !await Db.Apartments.AnyAsync(a => a.Id == input.ApartmentId))
            ModelState.AddModelError(isCommon ? nameof(input.CommonBuildingId) : nameof(input.ApartmentId), "Căn hộ hoặc toà không tồn tại.");
        if (!string.IsNullOrEmpty(input.ReporterId) && !await Db.Users.AnyAsync(u => u.Id == input.ReporterId))
            ModelState.AddModelError(nameof(input.ReporterId), "Người báo không tồn tại.");
        if (!string.IsNullOrWhiteSpace(input.RequestNumber)
            && await Db.MaintenanceRequests.IgnoreQueryFilters().AnyAsync(r => r.RequestNumber == input.RequestNumber.Trim()))
            ModelState.AddModelError(nameof(input.RequestNumber), "Số yêu cầu đã tồn tại.");
        if (!ModelState.IsValid)
        {
            await PopulateLookupsAsync(input);
            return View(input);
        }

        var req = new MaintenanceRequest
        {
            RequestNumber = string.IsNullOrWhiteSpace(input.RequestNumber)
                ? await BillingNumberGenerator.NextMaintenanceNumberAsync(Db)
                : input.RequestNumber.Trim(),
            ReportedAt = DateTime.UtcNow,
            Status = MaintenanceStatus.Open,
            ApartmentId = isCommon ? null : input.ApartmentId,
            CommonBuildingId = isCommon ? input.CommonBuildingId : null,
            Location = isCommon ? input.Location!.Trim() : null,
            ReporterId = input.ReporterId ?? Me,
            Title = input.Title,
            Description = input.Description,
            Category = input.Category,
            Priority = HazardRules.Apply(input.Category, input.Priority, input.Category,
                HazardRules.DetectReport(input.Title, input.Description)).Priority,
        };
        req.Photos.AddRange(MaintenanceWorkflow.PhotosFrom(input.PhotoUrls, MaintenancePhotoStage.Report, Me));
        await _workflow.InitializeNewAsync(req, Me, chosen: input.Priority);
        Db.MaintenanceRequests.Add(req);

        var typed = !string.IsNullOrWhiteSpace(input.RequestNumber);      // số quản lý tự nhập thì giữ nguyên
        if (!await BillingRules.SaveNumberedAsync(Db, BillingNumberGenerator.MaintenanceIndex,
                async () => { if (!typed) req.RequestNumber = await BillingNumberGenerator.NextMaintenanceNumberAsync(Db); }))
        {
            ModelState.AddModelError(nameof(input.RequestNumber), "Số yêu cầu đã tồn tại.");
            await PopulateLookupsAsync(input);
            return View(input);
        }
        TempData["Success"] = "Đã tạo yêu cầu.";
        return RedirectToAction(nameof(Details), new { id = req.Id });
    }

    /// <summary>Quản lý đổi mức ưu tiên / loại: hạn SLA tính lại từ lúc báo.</summary>
    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> Reclassify(int id, MaintenanceCategory category, MaintenancePriority priority, string? reason, bool verified = false)
    {
        if (!ModelState.IsValid || !Request.Form.ContainsKey("priority") || !Request.Form.ContainsKey("category"))
        {
            TempData["Danger"] = "Vui lòng kiểm tra lại loại và mức ưu tiên.";
            return RedirectToAction(nameof(Details), new { id });
        }
        var r = await Db.MaintenanceRequests.FindAsync(id);
        if (r == null) return NotFound();
        var changed = r.Priority != priority;
        var error = await _workflow.ReclassifyAsync(r, category, priority, actorId: Me, reason: reason, verified: verified);
        Flash(error, changed ? "Đã phân loại lại, hạn xử lý được tính lại theo mức ưu tiên mới." : "Đã cập nhật loại sự cố.");
        return RedirectToAction(nameof(Details), new { id });
    }

    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> Assign(AssignMaintenanceVm input)
    {
        var r = await Db.MaintenanceRequests.FindAsync(input.Id);
        if (r == null) return NotFound();
        var assignee = await Db.Users.FindAsync(input.AssignedToId);
        if (assignee == null || !(await StaffOptionsAsync()).Any(s => s.Id == assignee.Id))
        {
            TempData["Danger"] = "Chỉ giao được cho kỹ thuật viên hoặc quản lý.";
            return RedirectToAction(nameof(Details), new { id = input.Id });
        }
        var error = await _workflow.AssignAsync(r, assignee, WorkflowActor.Manager, Me, input.Note);
        if (error == null) await _dispatcher.NotifyAssigneeAsync(r, assignee, HttpContext.RequestAborted);
        Flash(error, $"Đã giao cho {assignee.FullName}.");
        return RedirectToAction(nameof(Details), new { id = input.Id });
    }

    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> Resolve(ResolveMaintenanceVm input)
    {
        var r = await Db.MaintenanceRequests.FirstOrDefaultAsync(x => x.Id == input.Id);
        if (r == null) return NotFound();

        if (ModelState[nameof(input.ActualCost)]?.Errors.Count > 0 || !BillingRules.WholeDong(input.ActualCost))
        {
            TempData["Danger"] = "Chi phí phải là số đồng nguyên không âm.";
            return RedirectToAction(nameof(Details), new { id = input.Id });
        }
        r.ActualCost = input.ActualCost;
        r.ChargeToTenant = input.ChargeToTenant && r.ApartmentId != null;
        r.Photos.AddRange(MaintenanceWorkflow.PhotosFrom(input.PhotoUrls, MaintenancePhotoStage.Result, Me));
        var error = await _workflow.TransitionAsync(r, MaintenanceStatus.Resolved, WorkflowActor.Manager, Me,
            resolutionNote: input.ResolutionNote);
        if (error != null)
        {
            TempData["Danger"] = error;
            return RedirectToAction(nameof(Details), new { id = input.Id });
        }

        await _dispatcher.NotifyReporterAsync(r);
        // Lỗi trong căn do cư dân → tạo hoá đơn phát sinh cho căn (sự cố khu vực chung không tính cho ai).
        if (r.ChargeToTenant && input.ActualCost > 0)
        {
            var result = await CreateRepairInvoiceAsync(r, input.ActualCost);
            TempData["Success"] = result.Success
                ? "Đã hoàn tất. " + result.Message
                : "Đã hoàn tất (không lập được hoá đơn: " + result.Message + ").";
        }
        else
        {
            TempData["Success"] = "Đã hoàn tất.";
        }
        return RedirectToAction(nameof(Details), new { id = input.Id });
    }

    /// <summary>Thợ hoàn tất thì chỉ ghi kết quả; quản lý xem xong mới quyết định thu phí sửa chữa của căn (BR-SC-14).</summary>
    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> Charge(int id, decimal cost)
    {
        var r = await Db.MaintenanceRequests.FindAsync(id);
        if (r == null) return NotFound();
        var error = r.Status is not (MaintenanceStatus.Resolved or MaintenanceStatus.Closed)
                ? "Chỉ thu phí sửa chữa khi yêu cầu đã xử lý."
            : r.ApartmentId == null ? "Sự cố khu vực chung không tính phí cho căn nào."
            : cost <= 0 || !BillingRules.WholeDong(cost) ? "Chi phí phải là số đồng nguyên dương."
            : null;
        if (error != null)
        {
            Flash(error, "");
            return RedirectToAction(nameof(Details), new { id });
        }

        // Gán trước khi lập để chi phí và hoá đơn lưu chung một giao dịch; không lập được thì không lưu gì.
        r.ActualCost = cost;
        r.ChargeToTenant = true;
        var result = await CreateRepairInvoiceAsync(r, cost);
        Flash(result.Success ? null : "Không lập được hoá đơn: " + result.Message + ".", result.Message);
        return RedirectToAction(nameof(Details), new { id });
    }

    private async Task<InvoiceResult> CreateRepairInvoiceAsync(MaintenanceRequest r, decimal cost)
    {
        var repairId = await Db.UtilityTypes.Where(x => x.Code == UtilityType.RepairCode).Select(x => x.Id).FirstOrDefaultAsync();
        if (repairId == 0) return new InvoiceResult(false, "chưa có loại dịch vụ sửa chữa trong bảng giá");
        return await _invoiceGen.GenerateOneOffInvoiceAsync(
            r.ApartmentId!.Value, $"Bảo trì {r.RequestNumber}", new[] { (repairId, 1m, cost) },
            t.Infrastructure.Time.VnTime.Today.AddDays(7),
            note: $"Sửa chữa {r.RequestNumber} — {r.Title}" + (string.IsNullOrWhiteSpace(r.ResolutionNote) ? "" : $". {r.ResolutionNote}"),
            maintenanceRequestId: r.Id);
    }

    /// <summary>Mọi chuyển trạng thái còn lại (tiếp nhận, bắt đầu, tạm dừng, đóng, từ chối, huỷ) đi qua workflow.</summary>
    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> ChangeStatus(int id, MaintenanceStatus status, string? note, string? returnUrl)
    {
        var r = await Db.MaintenanceRequests.FindAsync(id);
        if (r == null) return NotFound();
        var reopening = r.Status == MaintenanceStatus.Resolved && status == MaintenanceStatus.InProgress;
        var error = await _workflow.TransitionAsync(r, status, WorkflowActor.Manager, Me, note);
        if (error == null) await _dispatcher.NotifyReporterAsync(r);
        if (error == null && reopening) await _dispatcher.NotifyReopenedAsync(r, note, byManager: true);
        Flash(error, $"Đã chuyển sang: {status.Vi()}.");
        return RedirectToLocalOrDefault(returnUrl, Url.Action(nameof(Details), new { id })!);
    }

    private void Flash(string? error, string success)
    {
        if (error == null) TempData["Success"] = success;
        else TempData["Danger"] = error;
    }

    /// <summary>Người nhận việc: kỹ thuật viên các chuyên môn và quản lý.</summary>
    private Task<List<HostOption>> StaffOptionsAsync()
    {
        var roles = TechnicianRoles.Append(SeedData.RoleManager).ToArray();
        var now = DateTimeOffset.UtcNow;
        return (from u in Db.Users
                join ur in Db.UserRoles on u.Id equals ur.UserId
                join ro in Db.Roles on ur.RoleId equals ro.Id
                where roles.Contains(ro.Name!) && (u.LockoutEnd == null || u.LockoutEnd < now) // tài khoản bị khoá không nhận việc
                orderby u.FullName
                select new HostOption { Id = u.Id, Label = u.FullName + " · " + VietnameseLabels.RoleVi(ro.Name!) })
            .ToListAsync();
    }

    private async Task PopulateLookupsAsync(MaintenanceEditVm vm)
    {
        vm.Apartments = await Db.Apartments
            .OrderBy(a => a.Building.Code).ThenBy(a => a.UnitCode)
            .Select(a => new ApartmentOption { Id = a.Id, Label = a.UnitCode + " · " + "Toà " + a.Building.Code })
            .ToListAsync();
        vm.Buildings = await Db.Buildings.OrderBy(b => b.Code)
            .Select(b => new ApartmentOption { Id = b.Id, Label = "Toà " + b.Code })
            .ToListAsync();
        vm.Reporters = await _userManager.Users.OrderBy(u => u.FullName)
            .Select(u => new HostOption { Id = u.Id, Label = u.FullName + " · " + u.Email })
            .ToListAsync();
    }
}
