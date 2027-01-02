using System.Collections.Concurrent;
using System.Diagnostics;
using System.Threading.Channels;
using Microsoft.EntityFrameworkCore;
using t.Data;
using t.Infrastructure.Ai;
using t.Infrastructure.Localization;
using t.Models.Entities;

namespace t.Infrastructure.Maintenance;

/// <summary>
/// Hàng đợi các yêu cầu sự cố chờ AI phân loại và điều phối. Cư dân bấm gửi là yêu cầu được lưu ngay theo lựa chọn
/// của họ; mô hình chạy trên GPU 4 GB có lúc mất vài chục giây nên không bắt cư dân đứng chờ.
/// </summary>
public class MaintenanceTriageQueue
{
    private readonly Channel<int> _channel = Channel.CreateUnbounded<int>();
    // Đếm số lần đang chờ của mỗi yêu cầu: cư dân bổ sung thông tin lúc lần trước còn gửi thư thì vẫn được xử lý lại.
    private readonly ConcurrentDictionary<int, int> _pending = new();

    private readonly Channel<int> _urgent = Channel.CreateUnbounded<int>();
    internal ChannelReader<int> UrgentReader => _urgent.Reader;

    public void Enqueue(int requestId, bool urgent = false)
    {
        _pending.AddOrUpdate(requestId, 1, (_, n) => n + 1);
        (urgent ? _urgent : _channel).Writer.TryWrite(requestId);
    }

    /// <summary>Yêu cầu còn chờ phân loại: trang chi tiết hiện "Đang phân loại" và hỏi lại cho tới khi xong.</summary>
    public bool IsPending(int requestId) => _pending.ContainsKey(requestId);

    internal ChannelReader<int> Reader => _channel.Reader;

    internal void Done(int requestId)
    {
        if (_pending.AddOrUpdate(requestId, 0, (_, n) => n - 1) <= 0)
            _pending.TryRemove(new KeyValuePair<int, int>(requestId, 0));
    }
}

/// <summary>
/// Lấy lần lượt từng yêu cầu trong hàng đợi: AI phân loại, áp loại và mức ưu tiên (BR-SC-10: AI lỗi thì giữ lựa chọn
/// của cư dân), rồi giao thợ và gửi thư. Một lần một yêu cầu vì chỉ có một GPU.
/// </summary>
public class MaintenanceTriageWorker : BackgroundService
{
    private readonly MaintenanceTriageQueue _queue;
    private readonly IServiceProvider _services;
    private readonly ILogger<MaintenanceTriageWorker> _log;

    public MaintenanceTriageWorker(MaintenanceTriageQueue queue, IServiceProvider services, ILogger<MaintenanceTriageWorker> log)
    {
        _queue = queue;
        _services = services;
        _log = log;
    }

    /// <summary>Loại và mức ưu tiên cuối cùng: mô hình (nếu có) rồi luật nguy hiểm (gas, cháy, điện, mắc kẹt).</summary>
    public static (MaintenanceCategory, MaintenancePriority) Classify(string description, MaintenanceCategory category,
        MaintenancePriority priority, MaintenanceTriage? triage)
    {
        var (byModel, raised) = MaintenanceTriageService.Apply(category, priority, triage);
        return HazardRules.Apply(byModel, raised, category, HazardRules.Detect(description));
    }

    // Hai luồng dùng scope khác nhau. Phiếu khẩn không xếp sau lượt suy luận đang chờ.
    protected override Task ExecuteAsync(CancellationToken stoppingToken) =>
        Task.WhenAll(RecoverPendingAsync(stoppingToken), ConsumeAsync(_queue.Reader, stoppingToken),
            ConsumeAsync(_queue.UrgentReader, stoppingToken));

    private async Task ConsumeAsync(ChannelReader<int> reader, CancellationToken stoppingToken)
    {
        try
        {
            await foreach (var id in reader.ReadAllAsync(stoppingToken))
            {
                try { await ProcessAsync(id, stoppingToken); }
                catch (Exception ex) when (ex is not OperationCanceledException || !stoppingToken.IsCancellationRequested)
                {
                    _log.LogError(ex, "Background triage failed for maintenance request {Id}", id);
                }
                finally { _queue.Done(id); }
            }
        }
        catch (OperationCanceledException) when (stoppingToken.IsCancellationRequested) { }
    }

    // The database flag is the durable queue. Re-scan after a restart or a transient processing error.
    private async Task RecoverPendingAsync(CancellationToken ct)
    {
        using var timer = new PeriodicTimer(TimeSpan.FromSeconds(30));
        try
        {
            do
            {
                try
                {
                    using var scope = _services.CreateScope();
                    var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
                    var ids = await db.MaintenanceRequests.AsNoTracking()
                        .Where(r => r.AiPending && r.Status == MaintenanceStatus.Open && r.AssignedToId == null)
                        .OrderBy(r => r.ReportedAt).Select(r => new { r.Id, r.Priority }).ToListAsync(ct);
                    foreach (var row in ids)
                        if (!_queue.IsPending(row.Id)) _queue.Enqueue(row.Id, row.Priority == MaintenancePriority.Urgent);
                }
                catch (Exception ex) when (ex is not OperationCanceledException || !ct.IsCancellationRequested)
                {
                    _log.LogWarning(ex, "Could not recover pending triage; will retry.");
                }
            } while (await timer.WaitForNextTickAsync(ct));
        }
        catch (OperationCanceledException) when (ct.IsCancellationRequested) { }
    }

    private async Task ProcessAsync(int id, CancellationToken ct)
    {
        using var scope = _services.CreateScope();
        var sp = scope.ServiceProvider;
        var db = sp.GetRequiredService<AppDbContext>();
        var ai = sp.GetRequiredService<MaintenanceTriageService>();

        var r = await db.MaintenanceRequests.FirstOrDefaultAsync(x => x.Id == id, ct);
        if (!Untouched(r)) return;
        var description = r!.Description;
        var clock = Stopwatch.StartNew();
        var hazard = HazardRules.DetectReport(r.Title, description);
        var bypass = r.Priority == MaintenancePriority.Urgent || hazard != Hazard.None;
        var triage = bypass ? null : await ai.TriageAsync(description, ct);
        clock.Stop();
        ct.ThrowIfCancellationRequested();

        // Trong lúc chờ mô hình, quản lý có thể đã giao việc hoặc cư dân đã huỷ: khi đó không ghi đè.
        await db.Entry(r).ReloadAsync(ct);
        if (!Untouched(r) || r.Description != description) return;
        var (suggested, level) = MaintenanceTriageService.Apply(r.Category, r.Priority, triage);
        var (category, priority) = HazardRules.Apply(suggested, level, r.Category, hazard);
        var record = new TriageRecord
        {
            BeforeCategory = r.Category, BeforePriority = r.Priority,
            ModelName = bypass || !ai.IsEnabled ? null : sp.GetRequiredService<IConfiguration>()["Ollama:Model"],
            ModelCategory = triage?.Category, ModelPriority = triage?.Priority,
            RawModelJson = triage?.RawJson, LatencyMs = (int)Math.Min(clock.ElapsedMilliseconds, int.MaxValue),
            FinalCategory = category, FinalPriority = priority,
            Detail = (bypass ? "Chuyển khẩn trực tiếp, không gọi AI." : triage != null
                    ? "Mô hình trả kết quả hợp lệ." + (triage.SuspectedDanger ? " " + TriageRecord.SuspicionNote : "")
                : ai.IsEnabled ? "Mô hình không phản hồi hợp lệ; giữ phân loại đầu vào và luật an toàn."
                : "AI tắt; giữ phân loại đầu vào và luật an toàn.")
                + $" Luật an toàn: {hazard.Vi()}."
        };
        var error = await new MaintenanceWorkflow(db).ReclassifyAsync(r, category, priority, ct, record);
        if (error != null)
        {
            _log.LogWarning("Triage result not saved for {RequestNumber}: {Error}", r.RequestNumber, error);
            return;
        }
        await sp.GetRequiredService<MaintenanceDispatcher>()
            .DispatchAsync(r, triage, aiUnavailable: !bypass && triage == null && ai.IsEnabled, ct);
    }

    private static bool Untouched(MaintenanceRequest? r) =>
        r != null && r.AiPending && r.Status == MaintenanceStatus.Open && r.AssignedToId == null;
}
