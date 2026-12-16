using System.Diagnostics;

namespace t.Infrastructure.Ai;

/// <summary>
/// Giữ mô hình phân loại luôn nạp sẵn trong Ollama để không ai phải mồi tay trước khi dùng.
/// Ollama chạy trên chính máy này (BaseUrl là 127.0.0.1/localhost) mà chưa bật thì tự chạy <c>ollama serve</c>
/// một lần, và tắt lại khi web dừng nếu chính web đã bật nó.
/// Gọi lại định kỳ vì Ollama có thể được bật sau web hoặc khởi động lại giữa chừng; khi mô hình
/// đã nạp, mỗi lần gọi chỉ mất vài mili giây.
/// </summary>
public class OllamaWarmUpService : BackgroundService
{
    // ponytail: Ollama khởi động lại thì tối đa 2 phút đầu yêu cầu còn bị nạp chậm; muốn bằng 0 thì
    // phải theo dõi tiến trình Ollama, chưa cần.
    private static readonly TimeSpan Interval = TimeSpan.FromMinutes(2);
    // Sau khi tự bật Ollama: thử lại dày hơn cho đến khi mô hình nạp xong (nạp lần đầu ~10-15 giây).
    private static readonly TimeSpan StartupRetry = TimeSpan.FromSeconds(3);
    private const int StartupRetries = 40;

    private readonly IServiceProvider _services;
    private readonly IConfiguration _config;
    private readonly ILogger<OllamaWarmUpService> _log;
    private Process? _ollama;

    public OllamaWarmUpService(IServiceProvider services, IConfiguration config, ILogger<OllamaWarmUpService> log)
    {
        _services = services;
        _config = config;
        _log = log;
    }

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        var wasReady = false;
        var triedStart = false;
        var fastRetries = 0;
        while (!stoppingToken.IsCancellationRequested)
        {
            using (var scope = _services.CreateScope())
            {
                var triage = scope.ServiceProvider.GetRequiredService<MaintenanceTriageService>();
                if (!triage.IsEnabled) return;
                var ready = await triage.WarmUpAsync(stoppingToken);
                if (!ready && !triedStart)
                {
                    triedStart = true;
                    if (TryStartLocalOllama()) fastRetries = StartupRetries;
                }
                // Chỉ ghi log khi đổi trạng thái để log không bị lặp mỗi 2 phút.
                if (ready && !wasReady) _log.LogInformation("Ollama model {Model} is loaded and ready for triage.", _config["Ollama:Model"]);
                if (!ready && wasReady) _log.LogWarning("Ollama is not reachable; next triage will fall back or load slowly.");
                if (!ready && !wasReady && fastRetries == 0) _log.LogInformation("Ollama not reachable yet; will retry warm-up.");
                if (ready) fastRetries = 0;
                wasReady = ready;
            }

            var delay = fastRetries > 0 ? StartupRetry : Interval;
            if (fastRetries > 0) fastRetries--;
            try { await Task.Delay(delay, stoppingToken); }
            catch (OperationCanceledException) { break; }
        }
    }

    /// <summary>Chạy <c>ollama serve</c> ẩn nếu BaseUrl trỏ về máy này. False khi Ollama ở máy khác hoặc không chạy được.</summary>
    private bool TryStartLocalOllama()
    {
        if (!Uri.TryCreate(_config["Ollama:BaseUrl"], UriKind.Absolute, out var url) || !url.IsLoopback) return false;
        try
        {
            var start = new ProcessStartInfo("ollama", "serve")
            {
                UseShellExecute = false,
                CreateNoWindow = true,
                // Ollama ghi log rất nhiều; đọc rồi bỏ để log của web không bị lấp và tiến trình không bị nghẽn.
                RedirectStandardOutput = true,
                RedirectStandardError = true,
            };
            _ollama = Process.Start(start);
            if (_ollama == null) return false;
            _ollama.OutputDataReceived += (_, _) => { };
            _ollama.ErrorDataReceived += (_, _) => { };
            _ollama.BeginOutputReadLine();
            _ollama.BeginErrorReadLine();
            _log.LogInformation("Ollama was not running; started 'ollama serve' (pid {Pid}).", _ollama.Id);
            return true;
        }
        catch (Exception ex) when (ex is System.ComponentModel.Win32Exception or InvalidOperationException)
        {
            _log.LogWarning("Could not start Ollama automatically ({Message}). Install Ollama or start it manually.", ex.Message);
            return false;
        }
    }

    public override async Task StopAsync(CancellationToken cancellationToken)
    {
        await base.StopAsync(cancellationToken);
        // Chỉ tắt Ollama do chính web bật; Ollama người dùng tự mở thì để nguyên.
        if (_ollama is { HasExited: false })
        {
            _ollama.Kill(entireProcessTree: true);
            _log.LogInformation("Stopped the Ollama process started by the web app.");
        }
        _ollama?.Dispose();
    }
}
