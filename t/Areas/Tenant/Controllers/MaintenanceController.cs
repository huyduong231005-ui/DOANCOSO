using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using t.Areas.Tenant.Models;
using t.Data;
using t.Infrastructure.Ai;
using t.Infrastructure.Billing;
using t.Infrastructure.Maintenance;
using t.Models.Entities;

namespace t.Areas.Tenant.Controllers;

public class MaintenanceController : TenantBaseController
{
    // Bấm gửi hai lần (mạng chậm, tải lại trang) trong khoảng này với cùng tiêu đề và mô tả thì mở yêu cầu đã có.
    private static readonly TimeSpan DuplicateWindow = TimeSpan.FromMinutes(2);

    private readonly MaintenanceTriageQueue _queue;
    private readonly MaintenanceWorkflow _workflow;

    public MaintenanceController(AppDbContext db, MaintenanceTriageQueue queue, MaintenanceWorkflow workflow) : base(db)
    {
        _queue = queue;
        _workflow = workflow;
    }

    /// <summary>Trang chi tiết hỏi định kỳ khi yêu cầu còn chờ AI phân loại; xong thì tải lại để hiện kết quả.</summary>
    public async Task<IActionResult> TriageStatus(int id)
    {
        var pending = await MyRequests().Where(x => x.Id == id).Select(x => (bool?)x.AiPending).FirstOrDefaultAsync();
        if (!pending.HasValue) return NotFound();
        return Json(new { pending = pending.Value || _queue.IsPending(id) });
    }

    public async Task<IActionResult> Index(MaintenanceStatus? status, int page = 1)
    {
        SetActiveNav("maintenance");
        SetBreadcrumb(("Báo sự cố", null));

        const int pageSize = 20;
        var query = MyRequests();
        if (status.HasValue) query = query.Where(m => m.Status == status.Value);

        var total = await query.CountAsync();
        var rows = await query
            .OrderByDescending(m => m.ReportedAt)
            .Skip((page - 1) * pageSize).Take(pageSize)
            .Select(m => new TenantMaintenanceRow
            {
                Id = m.Id, RequestNumber = m.RequestNumber, Title = m.Title,
                Category = m.Category, Priority = m.Priority, Status = m.Status,
                ReportedAt = m.ReportedAt
            }).ToListAsync();

        ViewBag.Status = status;
        ViewBag.Pager = new t.Areas.Admin.Models.PageInfo
        {
            Page = page, PageSize = pageSize, TotalCount = total,
            Url = pp => Url.Action(nameof(Index), new { status, page = pp }) ?? "#"
        };
        return View(rows);
    }

    public async Task<IActionResult> Details(int id)
    {
        SetActiveNav("maintenance");
        var r = await MyRequests()
            .Include(x => x.Apartment).ThenInclude(a => a!.Building)
            .Include(x => x.CommonBuilding)
            .Include(x => x.AssignedTo)
            .Include(x => x.Photos)
            .Include(x => x.History)
            .AsSplitQuery()
            .FirstOrDefaultAsync(x => x.Id == id);
        if (r == null) return NotFound();
        SetBreadcrumb(("Báo sự cố", Url.Action(nameof(Index))), (r.RequestNumber, null));
        ViewBag.NextStatuses = MaintenanceWorkflow.NextStatuses(r, WorkflowActor.Resident, CurrentUserId);
        ViewBag.PendingQuestion = PendingQuestion(r);
        ViewBag.Triaging = r.AiPending || _queue.IsPending(r.Id);
        return View(r);
    }

    public async Task<IActionResult> Create()
    {
        SetActiveNav("maintenance");
        SetBreadcrumb(("Báo sự cố", Url.Action(nameof(Index))), ("Tạo yêu cầu", null));

        var apartments = await MyApartments().ToListAsync();
        if (apartments.Count == 0)
        {
            TempData["Danger"] = "Tài khoản chưa được Ban quản lý gắn với căn hộ nào nên chưa báo sự cố được.";
            return RedirectToAction(nameof(Index));
        }
        ViewBag.Apartments = apartments;
        return View(new CreateMaintenanceVm());
    }

    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> Create(CreateMaintenanceVm input)
    {
        // BR-SC-01: chỉ cư dân đang ở mới báo được, cho căn mình hoặc khu vực chung của toà mình.
        var apartments = await MyApartments().ToListAsync();
        if (apartments.Count == 0)
        {
            TempData["Danger"] = "Tài khoản chưa được Ban quản lý gắn với căn hộ nào.";
            return RedirectToAction(nameof(Index));
        }
        // Ở nhiều căn thì phải chọn đúng căn; chỉ có một căn thì biểu mẫu không gửi trường này.
        var apartment = input.ApartmentId is null or 0 ? apartments[0] : apartments.Find(a => a.Id == input.ApartmentId);
        if (apartment == null)
        {
            ModelState.AddModelError(nameof(input.ApartmentId), "Bạn không cư trú tại căn đã chọn.");
            apartment = apartments[0];
        }
        if (input.CommonArea && string.IsNullOrWhiteSpace(input.Location))
            ModelState.AddModelError(nameof(input.Location), "Ghi rõ vị trí khu vực chung (ví dụ: hành lang tầng 12).");
        if (!ModelState.IsValid)
        {
            ViewBag.Apartments = apartments;
            return View(input);
        }

        var since = DateTime.UtcNow - DuplicateWindow;
        var duplicateId = await Db.MaintenanceRequests
            .Where(m => m.ReporterId == CurrentUserId && m.ReportedAt >= since && m.Status != MaintenanceStatus.Cancelled
                        && m.Title == input.Title && m.Description == input.Description
                        && m.Priority >= input.Priority
                        && (input.CommonArea ? m.CommonBuildingId == apartment.BuildingId && m.Location == input.Location!.Trim()
                                             : m.ApartmentId == apartment.Id))
            .Select(m => (int?)m.Id).FirstOrDefaultAsync();
        if (duplicateId != null)
        {
            TempData["Info"] = "Yêu cầu này vừa được gửi, không tạo thêm bản trùng.";
            return RedirectToAction(nameof(Details), new { id = duplicateId });
        }

        // Lưu ngay theo lựa chọn của cư dân (đã nâng mức nếu có dấu hiệu nguy hiểm); AI phân loại và giao thợ chạy nền.
        var (category, priority) = HazardRules.Apply(input.Category, input.Priority, input.Category, HazardRules.DetectReport(input.Title, input.Description));

        var req = new MaintenanceRequest
        {
            RequestNumber = await BillingNumberGenerator.NextMaintenanceNumberAsync(Db),
            ApartmentId = input.CommonArea ? null : apartment.Id,
            CommonBuildingId = input.CommonArea ? apartment.BuildingId : null,
            Location = input.CommonArea ? input.Location!.Trim() : null,
            ReporterId = CurrentUserId,
            Title = input.Title,
            Description = input.Description,
            Category = category,
            Priority = priority,
            AiPending = true,
            Status = MaintenanceStatus.Open,
            ReportedAt = DateTime.UtcNow
        };
        req.Decisions.Add(new MaintenanceDecision
        {
            Kind = MaintenanceDecisionKind.Intake, ActorId = CurrentUserId,
            BeforeCategory = input.Category, BeforePriority = input.Priority,
            FinalCategory = category, FinalPriority = priority,
            Detail = $"Cư dân chọn loại / ưu tiên ban đầu. Quy tắc nguy hiểm: {HazardRules.DetectReport(input.Title, input.Description)}."
        });
        req.Photos.AddRange(MaintenanceWorkflow.PhotosFrom(input.PhotoUrls, MaintenancePhotoStage.Report, CurrentUserId));
        await _workflow.InitializeNewAsync(req, CurrentUserId);
        Db.MaintenanceRequests.Add(req);
        try { await Db.SaveChangesAsync(); }
        catch (DbUpdateException ex) when (BillingNumberGenerator.IsUniqueConstraintError(ex))
        {
            req.RequestNumber = await BillingNumberGenerator.NextMaintenanceNumberAsync(Db);
            await Db.SaveChangesAsync();
        }

        _queue.Enqueue(req.Id, req.Priority == MaintenancePriority.Urgent);
        TempData["Success"] = "Đã gửi yêu cầu. Ban quản lý sẽ phản hồi sớm.";
        return RedirectToAction(nameof(Details), new { id = req.Id });
    }

    /// <summary>
    /// Cư dân trả lời câu hỏi khi mô tả ban đầu quá mơ hồ: nối vào mô tả, phân loại lại trên mô tả đầy đủ rồi điều phối.
    /// Chỉ nhận khi yêu cầu còn chờ trả lời.
    /// </summary>
    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> AddInfo(int id, string? info)
    {
        var r = await MyRequests().FirstOrDefaultAsync(x => x.Id == id);
        if (r == null) return NotFound();
        var text = $"{r.Description}\n\nBổ sung: {info?.Trim()}";
        var error = PendingQuestion(r) == null ? "Yêu cầu này không còn chờ bổ sung thông tin."
            : string.IsNullOrWhiteSpace(info) ? "Ghi nội dung cần bổ sung."
            : text.Length > 2000 ? "Mô tả sau khi bổ sung dài quá 2000 ký tự, vui lòng viết ngắn lại."
            : null;
        if (error == null)
        {
            r.Description = text;
            // Bỏ câu hỏi cũ để cư dân không trả lời lần nữa trong lúc AI phân loại lại trên mô tả đầy đủ.
            r.AiTriageJson = null;
            var (category, priority) = HazardRules.Apply(r.Category, r.Priority, r.Category, HazardRules.DetectReport(r.Title, text));
            r.Decisions.Add(new MaintenanceDecision
            {
                Kind = MaintenanceDecisionKind.AdditionalInfo, ActorId = CurrentUserId,
                BeforeCategory = r.Category, BeforePriority = r.Priority, FinalCategory = category, FinalPriority = priority,
                Detail = $"Cư dân bổ sung mô tả, đánh giá lại. Quy tắc nguy hiểm: {HazardRules.DetectReport(r.Title, text)}."
            });
            (r.Category, r.Priority) = (category, priority);
            r.AiPending = true;
            error = await _workflow.SaveAddedInfoAsync(r, CurrentUserId);
            if (error == null) _queue.Enqueue(r.Id, r.Priority == MaintenancePriority.Urgent);
        }
        if (error == null) TempData["Success"] = "Đã gửi thông tin bổ sung.";
        else TempData["Danger"] = error;
        return RedirectToAction(nameof(Details), new { id });
    }

    /// <summary>Câu hỏi đang chờ cư dân trả lời; null khi đã giao thợ, đã xử lý hoặc sự cố nguy hiểm cần quản lý ngay.</summary>
    private static string? PendingQuestion(MaintenanceRequest r) =>
        r.Status == MaintenanceStatus.Open && r.AssignedToId == null && r.Priority != MaintenancePriority.Urgent && !HazardRules.NeedsManager(HazardRules.DetectReport(r.Title, r.Description))
            ? MaintenanceTriageService.Parse(r.AiTriageJson)?.FollowUpQuestion
            : null;

    /// <summary>Huỷ (trước khi kỹ thuật bắt đầu), xác nhận đã xong (kèm đánh giá) hoặc báo chưa khắc phục.</summary>
    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> ChangeStatus(int id, MaintenanceStatus status, string? note, int? rating)
    {
        var r = await MyRequests().FirstOrDefaultAsync(x => x.Id == id);
        if (r == null) return NotFound();
        if (status == MaintenanceStatus.Closed && rating is >= 1 and <= 5)
        {
            r.Rating = rating;
            r.RatingComment = string.IsNullOrWhiteSpace(note) ? null : note.Trim();
        }
        var error = await _workflow.TransitionAsync(r, status, WorkflowActor.Resident, CurrentUserId, note);
        if (error == null) TempData["Success"] = status switch
        {
            MaintenanceStatus.Cancelled => "Đã huỷ yêu cầu.",
            MaintenanceStatus.Closed => "Cảm ơn bạn đã xác nhận.",
            _ => "Đã báo Ban quản lý: sự cố chưa được khắc phục."
        };
        else TempData["Danger"] = error;
        return RedirectToAction(nameof(Details), new { id });
    }

    /// <summary>Yêu cầu cư dân được xem: tự gửi, hoặc của căn mình đang ở (các thành viên cùng hộ thấy của nhau).</summary>
    private IQueryable<MaintenanceRequest> MyRequests()
    {
        var uid = CurrentUserId;
        var aptIds = MyApartmentIds();
        return Db.MaintenanceRequests.Where(m =>
            m.ReporterId == uid || (m.ApartmentId != null && aptIds.Contains(m.ApartmentId.Value)));
    }
}
