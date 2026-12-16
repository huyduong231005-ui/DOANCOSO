using System.Collections.Concurrent;
using System.Threading.Channels;
using Microsoft.EntityFrameworkCore;
using t.Data;
using t.Infrastructure.Ai;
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

    public void Enqueue(int requestId)
    {
        _pending.AddOrUpdate(requestId, 1, (_, n) => n + 1);
        _channel.Writer.TryWrite(requestId);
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
// ponytail: hàng đợi nằm trong bộ nhớ. Web khởi động lại lúc còn yêu cầu chờ thì yêu cầu đó không được tự giao thợ,
// nằm ở "Mới gửi" trên trang Bảo trì để quản lý giao tay. Cần bền hơn thì thêm cột đánh dấu đã phân loại và nạp lại lúc khởi động.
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

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        try
        {
            await foreach (var id in _queue.Reader.ReadAllAsync(stoppingToken))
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

    private async Task ProcessAsync(int id, CancellationToken ct)
    {
        using var scope = _services.CreateScope();
        var sp = scope.ServiceProvider;
        var db = sp.GetRequiredService<AppDbContext>();
        var ai = sp.GetRequiredService<MaintenanceTriageService>();

        var r = await db.MaintenanceRequests.FirstOrDefaultAsync(x => x.Id == id, ct);
        if (!Untouched(r)) return;
        var triage = await ai.TriageAsync(r!.Description, ct);

        // Trong lúc chờ mô hình, quản lý có thể đã giao việc hoặc cư dân đã huỷ: khi đó không ghi đè.
        await db.Entry(r).ReloadAsync(ct);
        if (!Untouched(r)) return;
        var (category, priority) = Classify(r.Description, r.Category, r.Priority, triage);
        r.AiTriageJson = triage?.RawJson;
        var error = await new MaintenanceWorkflow(db).ReclassifyAsync(r, category, priority, ct);
        if (error != null)
        {
            _log.LogWarning("Triage result not saved for {RequestNumber}: {Error}", r.RequestNumber, error);
            return;
        }
        await sp.GetRequiredService<MaintenanceDispatcher>()
            .DispatchAsync(r, triage, aiUnavailable: triage == null && ai.IsEnabled, ct);
    }

    private static bool Untouched(MaintenanceRequest? r) =>
        r != null && r.Status == MaintenanceStatus.Open && r.AssignedToId == null;
}
