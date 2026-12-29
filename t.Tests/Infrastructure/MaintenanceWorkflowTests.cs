using Microsoft.EntityFrameworkCore;
using t.Infrastructure.Maintenance;
using t.Models.Entities;

namespace t.Tests.Infrastructure;

/// <summary>Bảng chuyển trạng thái sự cố (BR-SC-03…06): ai được làm gì, ở trạng thái nào.</summary>
public class MaintenanceWorkflowTests
{
    private const string Tech = "tech-1";

    private static MaintenanceRequest Req(MaintenanceStatus status, string? assignee = Tech) =>
        new() { Status = status, AssignedToId = assignee };

    // BR-SC-03: quản lý, khi đủ người phụ trách, lý do và kết quả, đi được đúng 11 trên 56 cặp (từ, sang).
    [Fact]
    public void EveryStatusPair_IsAllowedOnlyByTheTransitionTable()
    {
        var allowed = new HashSet<(MaintenanceStatus, MaintenanceStatus)>
        {
            (MaintenanceStatus.Open, MaintenanceStatus.Acknowledged),
            (MaintenanceStatus.Open, MaintenanceStatus.Rejected),
            (MaintenanceStatus.Open, MaintenanceStatus.Cancelled),
            (MaintenanceStatus.Acknowledged, MaintenanceStatus.InProgress),
            (MaintenanceStatus.Acknowledged, MaintenanceStatus.Rejected),
            (MaintenanceStatus.Acknowledged, MaintenanceStatus.Cancelled),
            (MaintenanceStatus.InProgress, MaintenanceStatus.OnHold),
            (MaintenanceStatus.InProgress, MaintenanceStatus.Resolved),
            (MaintenanceStatus.OnHold, MaintenanceStatus.InProgress),
            (MaintenanceStatus.Resolved, MaintenanceStatus.Closed),
            (MaintenanceStatus.Resolved, MaintenanceStatus.InProgress),
        };
        var pairs = (from a in Enum.GetValues<MaintenanceStatus>()
                     from b in Enum.GetValues<MaintenanceStatus>()
                     where a != b
                     select (a, b)).ToList();

        Assert.Equal(56, pairs.Count);
        Assert.All(pairs, p => Assert.Equal(allowed.Contains(p),
            MaintenanceWorkflow.Check(Req(p.a), p.b, WorkflowActor.Manager, "manager-1", "lý do", "kết quả") == null));
    }

    [Fact]
    public void Technician_StartsOwnAssignedJob()
    {
        Assert.Null(MaintenanceWorkflow.Check(Req(MaintenanceStatus.Acknowledged), MaintenanceStatus.InProgress,
            WorkflowActor.Technician, Tech, null, null));
    }

    [Fact]
    public void Technician_CannotTouchJobAssignedToSomeoneElse()
    {
        Assert.NotNull(MaintenanceWorkflow.Check(Req(MaintenanceStatus.Acknowledged, "tech-2"), MaintenanceStatus.InProgress,
            WorkflowActor.Technician, Tech, null, null));
    }

    [Fact]
    public void Technician_CannotRejectOrClose()
    {
        Assert.NotNull(MaintenanceWorkflow.Check(Req(MaintenanceStatus.Acknowledged), MaintenanceStatus.Rejected,
            WorkflowActor.Technician, Tech, "lý do", null));
        Assert.NotNull(MaintenanceWorkflow.Check(Req(MaintenanceStatus.Resolved), MaintenanceStatus.Closed,
            WorkflowActor.Technician, Tech, null, null));
    }

    [Fact]
    public void Resolve_RequiresResolutionNote()
    {
        var r = Req(MaintenanceStatus.InProgress);
        Assert.NotNull(MaintenanceWorkflow.Check(r, MaintenanceStatus.Resolved, WorkflowActor.Technician, Tech, null, "  "));
        Assert.Null(MaintenanceWorkflow.Check(r, MaintenanceStatus.Resolved, WorkflowActor.Technician, Tech, null, "Đã thay vòi"));
    }

    [Theory]
    [InlineData(MaintenanceStatus.Open, true)]
    [InlineData(MaintenanceStatus.Acknowledged, true)]
    [InlineData(MaintenanceStatus.InProgress, false)]
    [InlineData(MaintenanceStatus.OnHold, false)]
    [InlineData(MaintenanceStatus.Resolved, false)]
    public void Resident_CancelsOnlyBeforeWorkStarts(MaintenanceStatus status, bool allowed)
    {
        var error = MaintenanceWorkflow.Check(Req(status), MaintenanceStatus.Cancelled, WorkflowActor.Resident, "resident", null, null);
        Assert.Equal(allowed, error == null);
    }

    [Fact]
    public void StartWork_RequiresAssignee()
    {
        Assert.NotNull(MaintenanceWorkflow.Check(Req(MaintenanceStatus.Acknowledged, assignee: null), MaintenanceStatus.InProgress,
            WorkflowActor.Manager, "manager", null, null));
    }

    [Fact]
    public void Reject_And_Hold_RequireReason()
    {
        Assert.NotNull(MaintenanceWorkflow.Check(Req(MaintenanceStatus.Open), MaintenanceStatus.Rejected, WorkflowActor.Manager, "m", "", null));
        Assert.NotNull(MaintenanceWorkflow.Check(Req(MaintenanceStatus.InProgress), MaintenanceStatus.OnHold, WorkflowActor.Technician, Tech, null, null));
        Assert.Null(MaintenanceWorkflow.Check(Req(MaintenanceStatus.InProgress), MaintenanceStatus.OnHold, WorkflowActor.Technician, Tech, "Chờ mua van", null));
    }

    [Theory]
    [InlineData(MaintenanceStatus.Closed)]
    [InlineData(MaintenanceStatus.Rejected)]
    [InlineData(MaintenanceStatus.Cancelled)]
    public void FinalStates_HaveNoWayOut(MaintenanceStatus final)
    {
        Assert.Empty(MaintenanceWorkflow.NextStatuses(Req(final), WorkflowActor.Manager, "m"));
    }

    [Fact]
    public void Resident_ConfirmsOrReopensResolvedJob()
    {
        var next = MaintenanceWorkflow.NextStatuses(Req(MaintenanceStatus.Resolved), WorkflowActor.Resident, "resident");
        Assert.Equal(new[] { MaintenanceStatus.Closed, MaintenanceStatus.InProgress }.OrderBy(s => s), next.OrderBy(s => s));
    }

    [Fact]
    public async Task OnHoldTime_IsAddedToDueDate_WhenWorkResumes()
    {
        await using var db = new t.Data.AppDbContext(new DbContextOptionsBuilder<t.Data.AppDbContext>()
            .UseInMemoryDatabase($"workflow-{Guid.NewGuid():N}").Options);
        var due = DateTime.UtcNow.AddHours(4);
        var r = new MaintenanceRequest { RequestNumber = "MR-T", ApartmentId = 1, ReporterId = "nguoi-bao", Status = MaintenanceStatus.OnHold, AssignedToId = Tech, DueAt = due };
        db.MaintenanceRequests.Add(r);
        await db.SaveChangesAsync();
        db.MaintenanceStatusChanges.Add(new MaintenanceStatusChange
        {
            MaintenanceRequestId = r.Id, ToStatus = MaintenanceStatus.OnHold,
            ChangedAt = DateTime.UtcNow.AddHours(-2), Note = "Chờ vật tư"
        });
        await db.SaveChangesAsync();

        var error = await new MaintenanceWorkflow(db).TransitionAsync(r, MaintenanceStatus.InProgress, WorkflowActor.Technician, Tech);

        Assert.Null(error);
        Assert.InRange(r.DueAt!.Value - due, TimeSpan.FromMinutes(119), TimeSpan.FromMinutes(121)); // dời hạn ~2 giờ đã dừng
    }

    [Fact]
    public void PhotosFrom_SplitsCommaListIntoRows()
    {
        var photos = MaintenanceWorkflow.PhotosFrom(" /uploads/a.jpg, /uploads/b.jpg ,,/uploads/a.jpg", MaintenancePhotoStage.Report, "u").ToList();
        Assert.Equal(new[] { "/uploads/a.jpg", "/uploads/b.jpg" }, photos.Select(p => p.Url));
        Assert.All(photos, p => Assert.Equal(MaintenancePhotoStage.Report, p.Stage));
    }
}
