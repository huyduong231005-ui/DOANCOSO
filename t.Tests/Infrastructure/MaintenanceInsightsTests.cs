using System.Text.Json;
using t.Infrastructure.Intelligence;
using t.Models.Entities;
using Microsoft.EntityFrameworkCore;
using t.Data;

namespace t.Tests.Infrastructure;

public sealed class MaintenanceInsightsTests
{
    [Fact]
    public void Saved_runs_have_consistent_denominators_and_confusion_counts()
    {
        Assert.Equal(2, Benchmark.Reports.Count);
        foreach(var report in Benchmark.Reports)
        {
            Assert.Equal(4, report.Runs.Length);
            foreach(var run in report.Runs)
            {
                Assert.Equal(report.Single, run.Matrix.Sum(row => row.Sum()));
                Assert.Equal(report.Single, run.Classes.Sum(c => c.Count));
                Assert.Equal(report.Count, run.Timed);
                Assert.InRange(run.Correct, 0, run.Valid);
                Assert.InRange(run.Caught, 0, run.Danger);
                Assert.InRange(run.FalseAlarm, 0, run.Negatives);
                Assert.Equal(run.MacroF1, run.Classes.Where(c => c.Count > 0).Average(c => c.F1!.Value), 8);
                for (var i=0;i<8;i++)
                {
                    var c=run.Classes[i];
                    Assert.Equal(c.Count,run.Matrix[i].Sum());
                    Assert.Equal(c.Predicted,run.Matrix.Sum(row => row[i]));
                    if(c.Count>0) Assert.Equal((double)run.Matrix[i][i]/c.Count,c.Recall!.Value,8);
                }
            }
        }
    }

    [Theory]
    [InlineData("Liên hệ người báo tại chung cư")]
    [InlineData("Căn A-02.03")]
    [InlineData("Gửi thư đến test@example.com")]
    [InlineData("Tôi tên Nguyễn Văn An")]
    [InlineData("http://example.com")]
    [InlineData("Số điện thoại không có")]
    public void Training_rejects_common_identifiers(string input)
    {
        Assert.False(Feedback.IsClean(input));
        Assert.Null(Feedback.JsonLine(new TriageRecord { Approved = true, TrainingText = "Vòi rỉ nước",
            ReviewCategory = MaintenanceCategory.Plumbing, ReviewPriority = MaintenancePriority.Low, TrainingSummary = input, Handler = "technician" }));
    }

    [Fact]
    public void Export_requires_consent_and_does_not_include_account_or_ticket()
    {
        var row = new TriageRecord { TrainingText = "Vòi chậu rửa rỉ nước", TrainingSummary = "Rò nước",
            ReviewCategory = MaintenanceCategory.Plumbing, ReviewPriority = MaintenancePriority.Low, Handler = "technician",
            Reviewer = "private-user", MaintenanceRequestId = 7654 };
        Assert.Null(Feedback.JsonLine(row));
        row.Approved = true;
        var json = Feedback.JsonLine(row)!;
        Assert.DoesNotContain("private-user", json);
        using var doc = JsonDocument.Parse(json);
        Assert.Equal(8, doc.RootElement.EnumerateObject().Count());
        Assert.Equal("plumbing",doc.RootElement.GetProperty("category").GetString());
        Assert.Null(Feedback.Validate(new ReviewInput { Text = row.TrainingText, Summary = row.TrainingSummary, Handler = row.Handler,
            Category = row.ReviewCategory, Priority = row.ReviewPriority, Dangerous = false, Confirm = true }));
    }

    [Fact]
    public void Signals_deduplicate_confirmed_groups_and_respect_floor_and_time_boundaries()
    {
        var now = new DateTime(2026,12,1,4,0,0,DateTimeKind.Utc);
        Signal New(int id, int days, int? group = null, int? floor = 1) =>
            new(id, 1, floor, MaintenanceCategory.Plumbing, now.AddDays(-days), group);
        var result = Prevention.Analyze([New(1,1),New(2,2,1),New(3,3),New(4,4),New(5,7),New(6,14),New(7,-1),New(8,0,null,2)],now);
        Assert.Equal(2,result.Count);
        Assert.Equal(3,result[0].Current);
        Assert.Equal(1,result[0].Previous);
        Assert.True(result[0].Repeat && result[0].Rising);
        Assert.False(result[1].Repeat || result[1].Rising);
    }

    [Fact]
    public async Task Deadline_warnings_skip_paused_finished_and_distant_jobs()
    {
        await using var db = new AppDbContext(new DbContextOptionsBuilder<AppDbContext>()
            .UseInMemoryDatabase(Guid.NewGuid().ToString()).Options);
        var now = DateTime.UtcNow;
        foreach(var status in Enum.GetValues<MaintenanceStatus>())
            db.Add(new MaintenanceRequest { Status=status, ReporterId="resident", DueAt=now.AddHours(2) });
        db.Add(new MaintenanceRequest { ReporterId="resident", DueAt=now.AddHours(3) });
        await db.SaveChangesAsync();
        Assert.Equal(3,await Prevention.AtRisk(db.MaintenanceRequests,now).CountAsync());
    }
}
