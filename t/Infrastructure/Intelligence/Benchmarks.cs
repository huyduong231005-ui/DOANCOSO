using System.Text.Json;
using t.Infrastructure.Ai;
using t.Models.Entities;

namespace t.Infrastructure.Intelligence;

public record ClassMetrics(string Label, int Count, int Predicted, double? Precision, double? Recall, double? F1);
public record BenchmarkRun(string Model, string Source, string Digest, int Valid, int Correct, int Priority,
    int Urgent, int Detected, int FalseUrgent, int Danger, int Caught, int Negatives, int FalseAlarm,
    double? Seconds, double? P95, int Timed, int[][] Matrix, ClassMetrics[] Classes, double MacroF1);
public record Benchmark(string Key, int Count, int Single, int Apartments, string Source, string Digest, BenchmarkRun[] Runs)
{
    private static readonly Lazy<Benchmark[]> Data = new(() =>
    {
        using var stream = typeof(Benchmark).Assembly.GetManifestResourceStream("LuxeHaven.Benchmark.json");
        return JsonSerializer.Deserialize<Benchmark[]>(stream!)!;
    });
    public static IReadOnlyList<Benchmark> Reports => Data.Value;
}
public record OperationalMetrics(int Processed, int Valid, int Reviewed, int Changed, double? MeanMs);
public record LiveResult(string Input, MaintenanceTriage? Prediction, MaintenanceCategory Applied,
    MaintenancePriority Priority, long Milliseconds, string? Error);
public record EvaluationPage(Benchmark Report, BenchmarkRun Selected, string? ConfiguredModel,
    OperationalMetrics Metrics, LiveResult? Trial);
