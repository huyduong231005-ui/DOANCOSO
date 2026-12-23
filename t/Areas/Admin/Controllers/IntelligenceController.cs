using System.Diagnostics;
using System.Security.Claims;
using System.Text;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using t.Data;
using t.Infrastructure.Ai;
using t.Infrastructure.Intelligence;
using t.Infrastructure.Maintenance;
using t.Infrastructure.Time;
using t.Models.Entities;

namespace t.Areas.Admin.Controllers;

[t.Infrastructure.Security.Permission("maintenance.manage")]
[ResponseCache(NoStore = true, Location = ResponseCacheLocation.None)]
public class IntelligenceController(AppDbContext db, MaintenanceTriageService ai, IConfiguration config)
    : AdminBaseController(db)
{
    private static readonly SemaphoreSlim TrialSlot = new(1, 1);
    private string Actor => User.FindFirstValue(ClaimTypes.NameIdentifier)!;
    private CancellationToken Ct => HttpContext.RequestAborted;

    private void Header(string label)
    {
        SetActiveNav("intelligence");
        SetBreadcrumb(("Sự cố & bảo trì", Url.Action("Index", "Maintenance")), (label, null));
        ViewData["Title"] = label;
    }

    [HttpGet]
    public Task<IActionResult> Index(string? dataset, string? model) => Evaluate(dataset, model, null);

    private async Task<IActionResult> Evaluate(string? dataset, string? model, LiveResult? trial)
    {
        Header("Đánh giá AI");
        var report = Benchmark.Reports.FirstOrDefault(x => x.Key == dataset) ?? Benchmark.Reports[0];
        var run = report.Runs.FirstOrDefault(x => x.Model == model) ?? report.Runs.Last();
        var since = DateTime.UtcNow.AddDays(-30);
        var events = Db.MaintenanceDecisions.AsNoTracking()
            .Where(x => x.Kind == MaintenanceDecisionKind.AiTriage && x.CreatedAt >= since);
        var totals = await events.GroupBy(x => 1).Select(g => new
        {
            Count = g.Count(), Valid = g.Count(x => x.ModelCategory != null),
            Ms = g.Where(x => x.ModelCategory != null).Average(x => (double?)x.LatencyMs)
        }).FirstOrDefaultAsync(Ct);
        var checkedRows = await Feedback.Latest(Db).Where(d => d.CreatedAt >= since &&
            d.MaintenanceRequest.Decisions.Any(e => e.Kind == MaintenanceDecisionKind.ManagerCorrection && e.Id > d.Id))
            .Select(d => new { d.ModelCategory, d.ModelPriority, d.MaintenanceRequest.Category, d.MaintenanceRequest.Priority })
            .ToListAsync(Ct);
        var metrics = new OperationalMetrics(totals?.Count ?? 0, totals?.Valid ?? 0, checkedRows.Count,
            checkedRows.Count(x => x.ModelCategory != x.Category || x.ModelPriority != x.Priority), totals?.Ms);
        return View("Index", new EvaluationPage(report, run, config["Ollama:Model"], metrics, trial));
    }

    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> Trial(string? dataset, string? model, string? text)
    {
        var input = text?.Trim() ?? "";
        if (input.Length is < 5 or > 1000 || !Feedback.IsClean(input))
            return await Evaluate(dataset, model, new("", null, default, default, 0, "Dùng mô tả giả lập 5–1000 ký tự, không kèm số hay thông tin nhận dạng."));
        if (!ai.IsEnabled || !Uri.TryCreate(config["Ollama:BaseUrl"], UriKind.Absolute, out var endpoint) || !endpoint.IsLoopback)
            return await Evaluate(dataset, model, new(input, null, default, default, 0, "Chưa bật Ollama cục bộ. Không gửi dữ liệu đi."));
        if (await Db.MaintenanceRequests.AnyAsync(x => x.AiPending && x.Status == MaintenanceStatus.Open, Ct)
            || !await TrialSlot.WaitAsync(0, Ct))
            return await Evaluate(dataset, model, new(input, null, default, default, 0, "Mô hình đang bận. Ưu tiên xử lý yêu cầu cư dân."));
        LiveResult result;
        try
        {
            using var timeout = CancellationTokenSource.CreateLinkedTokenSource(Ct);
            timeout.CancelAfter(TimeSpan.FromSeconds(60));
            var clock = Stopwatch.StartNew();
            var prediction = await ai.TriageAsync(input, timeout.Token);
            Ct.ThrowIfCancellationRequested();
            var (category, priority) = MaintenanceTriageWorker.Classify(input, MaintenanceCategory.Other, MaintenancePriority.Low, prediction);
            result = new(input, prediction, category, priority, clock.ElapsedMilliseconds,
                prediction == null ? "Không nhận được phản hồi hợp lệ. Kiểm tra Ollama và tên mô hình." : null);
        }
        finally { TrialSlot.Release(); }
        return await Evaluate(dataset, model, result);
    }

    [HttpGet]
    public async Task<IActionResult> Samples(string? filter, int page = 1)
    {
        Header("Duyệt phản hồi");
        var mode = filter is "approved" or "rejected" or "all" ? filter : "pending";
        var approved = Feedback.Exportable(Db);
        var candidates = Feedback.Latest(Db);
        var rejected = Db.MaintenanceReviews.Where(x => !x.Approved);
        candidates = mode switch
        {
            "approved" => candidates.Where(d => approved.Any(x => x.DecisionId == d.Id)),
            "rejected" => candidates.Where(d => rejected.Any(x => x.DecisionId == d.Id)),
            "pending" => candidates.Where(d => !approved.Any(x => x.DecisionId == d.Id) && !rejected.Any(x => x.DecisionId == d.Id)),
            _ => candidates
        };
        var total = await candidates.CountAsync(Ct);
        page = Math.Clamp(page, 1, Math.Max(1, (total + 19) / 20));
        var batch = await candidates.OrderByDescending(d => d.Id).Skip((page - 1) * 20).Take(20)
            .Select(d => new { d.Id, d.MaintenanceRequestId, d.MaintenanceRequest.RequestNumber, d.ModelName,
                d.CreatedAt, d.ModelCategory, d.ModelPriority, d.MaintenanceRequest.Category, d.MaintenanceRequest.Priority,
                Approved = approved.Any(x => x.DecisionId == d.Id), Rejected = rejected.Any(x => x.DecisionId == d.Id) })
            .ToListAsync(Ct);
        var items = batch.Select(d => new ReviewRow(d.Id, d.MaintenanceRequestId, d.RequestNumber, d.ModelName,
            d.CreatedAt, d.ModelCategory, d.ModelPriority, d.Category, d.Priority, d.Approved ? true : d.Rejected ? false : null)).ToList();
        return View(new ReviewPage(items, mode, page, total, await approved.CountAsync(Ct)));
    }

    [HttpGet]
    public async Task<IActionResult> Review(int id)
    {
        Header("Kiểm duyệt mẫu");
        var d = await Feedback.Latest(Db).Include(x => x.MaintenanceRequest).SingleOrDefaultAsync(x => x.Id == id, Ct);
        if (d == null) return NotFound();
        var review = await Db.MaintenanceReviews.AsNoTracking().SingleOrDefaultAsync(x => x.DecisionId == id, Ct);
        return View(new ReviewForm(d, review));
    }

    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> SaveReview(ReviewInput input)
    {
        var decision = await Feedback.Latest(Db).Include(x => x.MaintenanceRequest).SingleOrDefaultAsync(x => x.Id == input.Id, Ct);
        if (decision == null) return NotFound();
        var current = await Db.MaintenanceReviews.SingleOrDefaultAsync(x => x.DecisionId == input.Id, Ct);
        var approve = input.ActionType == "approve";
        if (!ModelState.IsValid || input.ActionType is not ("approve" or "reject") ||
            (current?.Id ?? 0) != input.ReviewId || (current?.Xmin ?? 0) != input.ReviewVersion ||
            decision.MaintenanceRequest.Xmin != input.RequestVersion)
            return Conflict(MaintenanceWorkflow.ConflictMessage);
        if (approve && Feedback.Validate(input) is string reason)
        {
            Header("Kiểm duyệt mẫu");
            TempData["Danger"] = reason;
            ViewBag.Attempt = input;
            return View("Review", new ReviewForm(decision, current));
        }
        // Reserve the submitted request version during the same transaction as the review.
        // A concurrent edit must make this approval fail, even if it changes no review fields.
        Db.Attach(decision.MaintenanceRequest);
        Db.Entry(decision.MaintenanceRequest).Property(x => x.AiPending).IsModified = true;
        var row = current ?? new MaintenanceReview { DecisionId = input.Id };
        if (current == null) Db.MaintenanceReviews.Add(row);
        row.Approved = approve;
        row.ReviewedAt = DateTime.UtcNow;
        row.Reviewer = Actor;
        row.TrainingText = approve ? input.Text!.Trim() : null;
        row.TrainingSummary = approve ? input.Summary!.Trim() : null;
        row.Handler = approve ? input.Handler : null;
        row.Question = approve ? input.Question?.Trim() : null;
        row.Category = input.Category ?? decision.MaintenanceRequest.Category;
        row.Priority = input.Priority ?? decision.MaintenanceRequest.Priority;
        row.Dangerous = input.Dangerous ?? false;
        try { await Db.SaveChangesAsync(Ct); }
        catch (DbUpdateException ex) when (ConflictOrDuplicate(ex)) { return Conflict(MaintenanceWorkflow.ConflictMessage); }
        TempData["Success"] = approve ? "Đã duyệt mẫu cho lần xuất tiếp theo." : "Đã loại mẫu khỏi tập xuất.";
        return RedirectToAction(nameof(Samples));
    }

    private static bool ConflictOrDuplicate(DbUpdateException ex) => ex is DbUpdateConcurrencyException ||
        ex.InnerException is Npgsql.PostgresException { SqlState: "23505" };

    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> Export()
    {
        var lines = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        await foreach (var row in Feedback.Exportable(Db).OrderBy(r => r.Id).AsAsyncEnumerable().WithCancellation(Ct))
        {
            if (Feedback.JsonLine(row) is not string json) continue;
            if (lines.TryGetValue(row.TrainingText!, out var prior) && prior != json)
                return Conflict("Có mô tả trùng nhưng nhãn hoặc tóm tắt khác nhau. Hãy rà lại các mẫu đã duyệt.");
            lines[row.TrainingText!] = json;
        }
        if (lines.Count == 0)
        {
            TempData["Danger"] = "Chưa có mẫu đủ điều kiện để xuất.";
            return RedirectToAction(nameof(Samples));
        }
        return File(Encoding.UTF8.GetBytes(string.Join("\n", lines.Values) + "\n"), "application/x-ndjson",
            $"luxehaven-reviewed-{DateTime.UtcNow:yyyyMMdd-HHmmss}.jsonl");
    }

    [HttpGet]
    public async Task<IActionResult> Prevent(int? buildingId)
    {
        Header("Bảo trì chủ động");
        var now = DateTime.UtcNow;
        var buildings = await Db.Buildings.AsNoTracking().OrderBy(b => b.Code).ToDictionaryAsync(b => b.Id, b => b.Code, Ct);
        if (buildingId.HasValue && !buildings.ContainsKey(buildingId.Value)) return NotFound();
        var zones = await Prevention.ZonesAsync(Db, buildingId, now, Ct);
        var risk = Prevention.AtRisk(Prevention.InBuilding(Db, buildingId), now);
        var warnings = await risk.OrderBy(x => x.DueAt).ThenByDescending(x => x.Priority).Take(30)
            .Select(x => new Deadline(x.Id, x.RequestNumber, x.Priority, x.DueAt!.Value,
                x.AssignedTo == null ? null : x.AssignedTo.FullName)).ToListAsync(Ct);
        var plans = Db.InspectionPlans.AsNoTracking().Where(x => !buildingId.HasValue || x.BuildingId == buildingId);
        var open = await plans.Where(x => x.CompletedAt == null).OrderBy(x => x.Scheduled).ToListAsync(Ct);
        open.AddRange(await plans.Where(x => x.CompletedAt != null).OrderByDescending(x => x.CompletedAt).Take(10).ToListAsync(Ct));
        return View(new PreventionPage(zones, warnings, open, buildings, buildingId, now, await risk.CountAsync(Ct)));
    }

    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> Schedule(int buildingId, int? floor, MaintenanceCategory category, DateOnly scheduled)
    {
        var today = DateOnly.FromDateTime(VnTime.Today);
        if (!ModelState.IsValid || scheduled < today || scheduled > today.AddDays(90) || !Enum.IsDefined(category)
            || !await Db.Buildings.AnyAsync(b => b.Id == buildingId, Ct)) return BadRequest("Ngày hoặc khu vực không hợp lệ.");
        var zones = await Prevention.ZonesAsync(Db, buildingId, DateTime.UtcNow, Ct);
        if (!zones.Any(z => z.Floor == floor && z.Category == category && (z.Repeat || z.Rising)))
            return Conflict("Cảnh báo đã thay đổi. Hãy tải lại trang.");
        if (await Db.InspectionPlans.AnyAsync(x => x.BuildingId == buildingId && x.Floor == floor &&
            x.Category == category && x.CompletedAt == null, Ct)) return Conflict("Khu vực này đã có lịch kiểm tra.");
        Db.InspectionPlans.Add(new InspectionPlan { BuildingId = buildingId, Floor = floor, Category = category,
            Scheduled = scheduled, CreatedBy = Actor });
        try { await Db.SaveChangesAsync(Ct); }
        catch (DbUpdateException ex) when (ConflictOrDuplicate(ex)) { return Conflict("Đã có lịch kiểm tra."); }
        TempData["Success"] = "Đã lên lịch kiểm tra.";
        return RedirectToAction(nameof(Prevent), new { buildingId });
    }

    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> Complete(int id, string? result, uint version)
    {
        if (!ModelState.IsValid || result?.Trim().Length is not (>= 3 and <= 500)) return BadRequest("Cần ghi kết quả kiểm tra.");
        var plan = await Db.InspectionPlans.FindAsync([id], Ct);
        if (plan == null) return NotFound();
        if (plan.CompletedAt != null || plan.Xmin != version) return Conflict(MaintenanceWorkflow.ConflictMessage);
        plan.CompletedAt = DateTime.UtcNow;
        plan.CompletedBy = Actor;
        plan.Result = result.Trim();
        if (await TrySaveAsync()) TempData["Success"] = "Đã ghi nhận kết quả kiểm tra.";
        return RedirectToAction(nameof(Prevent), new { buildingId = plan.BuildingId });
    }
}
