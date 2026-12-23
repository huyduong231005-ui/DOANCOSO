using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using t.Infrastructure.Ai;
using Xunit.Abstractions;

namespace t.Tests.Infrastructure;

/// <summary>Ca gọi mô hình thật: chỉ chạy khi LUXE_TEST_OLLAMA trỏ tới Ollama đang mở, không tự bật máy chủ hay tải mô hình.</summary>
public sealed class OllamaFactAttribute : FactAttribute
{
    public OllamaFactAttribute()
    {
        if (string.IsNullOrWhiteSpace(Environment.GetEnvironmentVariable("LUXE_TEST_OLLAMA")))
            Skip = "Cần LUXE_TEST_OLLAMA trỏ tới Ollama đang chạy trên máy.";
    }
}

public class LocalInferenceTests(ITestOutputHelper output)
{
    [OllamaFact]
    [Trait("Category", "LiveOllama")]
    public async Task LocalOllama_returns_valid_triage()
    {
        var host = Environment.GetEnvironmentVariable("LUXE_TEST_OLLAMA");
        Assert.True(Uri.TryCreate(host, UriKind.Absolute, out var uri) && uri.IsLoopback);
        using var services = new ServiceCollection().AddLogging().AddHttpClient()
            .AddSingleton<IConfiguration>(new ConfigurationBuilder().AddInMemoryCollection(
                new Dictionary<string, string?> { ["Ollama:BaseUrl"] = host, ["Ollama:Model"] = "qwen3-suco7",
                    ["Ollama:JsonMode"] = "true", ["Ollama:TimeoutSeconds"] = "120" }).Build())
            .AddTransient<MaintenanceTriageService>().BuildServiceProvider();
        var ai = services.GetRequiredService<MaintenanceTriageService>();
        foreach (var text in new[] { "Vòi rửa chén trong bếp vẫn nhỏ nước dù đã khóa chặt.",
            "Ổ điện ở phòng khách đang bốc khói và có tia lửa.", "Wifi cả căn mất kết nối từ sáng nay." })
        {
            var clock = System.Diagnostics.Stopwatch.StartNew();
            var result = await ai.TriageAsync(text);
            Assert.NotNull(result);
            output.WriteLine($"{result.Category} / {result.Priority} / dangerous={result.IsDangerous} / {clock.ElapsedMilliseconds} ms");
        }
    }
}
