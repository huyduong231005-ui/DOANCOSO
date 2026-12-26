using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using t.Data;
using t.Infrastructure.Maintenance;
using t.Models.Entities;
using static t.Models.Entities.MaintenancePriority;
using static t.Models.Entities.MaintenanceStatus;
using static t.Infrastructure.Maintenance.WorkflowActor;

namespace t.Tests.Integration;

public sealed partial class MaintenanceFlowTests
{
    private sealed class ScenarioClock(DateTime start) : TimeProvider
    {
        public int Minutes { get; set; }
        public override DateTimeOffset GetUtcNow() => new(DateTime.SpecifyKind(start.AddMinutes(Minutes),DateTimeKind.Utc));
    }

    private async Task<int> AssignedPlumbing()
    {
        using var client=await ClientAsync("renter@luxehaven.vn",TestWebApplicationFactory.DemoPassword);
        return await ReportAsync(client,"Ống nước "+Guid.NewGuid().ToString("N"),"Van bếp bị rò nước.",false);
    }

    [Fact]
    public async Task Safety_MultiplePauses_ReassignAndEscalate()
    {
        int id=await AssignedPlumbing();
        using var scope=_factory.Services.CreateScope();
        var db=scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var r=await db.MaintenanceRequests.SingleAsync(x=>x.Id==id);
        var admin=await db.Users.SingleAsync(x=>x.Email=="admin@luxehaven.vn");
        var tech=await db.Users.SingleAsync(x=>x.Id==r.AssignedToId);
        var clock=new ScenarioClock(r.ReportedAt){Minutes=5};
        var wf=new MaintenanceWorkflow(db,clock);
        Assert.Null(await wf.TransitionAsync(r,InProgress,Technician,tech.Id));
        clock.Minutes=10;
        Assert.NotNull(await wf.TransitionAsync(r,OnHold,Technician,tech.Id," "));
        Assert.Null(await wf.TransitionAsync(r,OnHold,Technician,tech.Id,"Chờ vật tư"));
        clock.Minutes=30;
        Assert.Null(await wf.AssignAsync(r,tech,Manager,admin.Id,"Bổ sung phân công"));
        clock.Minutes=40;
        Assert.Null(await wf.TransitionAsync(r,InProgress,Technician,tech.Id));
        Assert.Equal(r.ReportedAt.AddMinutes(1440+30),r.DueAt!.Value,TimeSpan.FromSeconds(1));
        clock.Minutes=50;
        Assert.Null(await wf.TransitionAsync(r,OnHold,Manager,admin.Id,"Cư dân hẹn lại"));
        clock.Minutes=65;
        Assert.Null(await wf.ReclassifyAsync(r,r.Category,Urgent,actorId:admin.Id));
        var final=await LoadAsync(id);
        Assert.Equal(InProgress,final.Status);
        Assert.Equal(Urgent,final.Priority);
        Assert.Equal(final.ReportedAt.AddMinutes(120+30+15),final.DueAt!.Value,TimeSpan.FromSeconds(1));
        Assert.Equal(3,final.History.Count(h=>h.ToStatus==OnHold && h.Event!=MaintenanceEvent.Reclassified));
        Assert.Contains(final.History,h=>h.ToStatus==InProgress && h.ChangedById==admin.Id && h.Note!.Contains("Khẩn cấp"));
        Assert.NotNull(await wf.TransitionAsync(r,OnHold,Manager,admin.Id,"Chờ"));
        Assert.False(MaintenanceWorkflow.OverdueWithHistory(final,final.DueAt.Value));
        Assert.True(MaintenanceWorkflow.OverdueWithHistory(final,final.DueAt.Value.AddSeconds(1)));
    }

    [Theory]
    [InlineData(-1,false)]
    [InlineData(0,false)]
    [InlineData(1,true)]
    public async Task Safety_HoldBoundary_AgreesWithKpiAndPostgres(int offset,bool expected)
    {
        int id=await AssignedPlumbing();
        using var scope=_factory.Services.CreateScope();
        var db=scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var r=await db.MaintenanceRequests.SingleAsync(x=>x.Id==id);
        var clock=new ScenarioClock(r.ReportedAt){Minutes=5};
        var wf=new MaintenanceWorkflow(db,clock);
        Assert.Null(await wf.TransitionAsync(r,InProgress,Technician,r.AssignedToId));
        clock.Minutes=1440+offset;
        Assert.Null(await wf.TransitionAsync(r,OnHold,Technician,r.AssignedToId,"Chờ vật tư"));
        var now=r.ReportedAt.AddMinutes(1500);
        var query=db.MaintenanceRequests.Where(x=>x.Id==id);
        var loaded=await LoadAsync(id);
        Assert.Equal(expected,await query.AnyAsync(MaintenanceWorkflow.IsOverdue(now)));
        Assert.Equal(expected,MaintenanceWorkflow.OverdueWithHistory(loaded,now));
        var pauses=await MaintenanceWorkflow.PauseStartsAsync(query);
        var row=new MaintenanceKpiRow{Status=OnHold,DueAt=loaded.DueAt,ReportedAt=r.ReportedAt,PausedAt=pauses[id]};
        Assert.Equal(expected?1:0,MaintenanceKpi.Compute(new[]{row},now).OverdueNow);
        clock.Minutes=1500;
        Assert.Null(await wf.TransitionAsync(r,InProgress,Technician,r.AssignedToId));
        Assert.Equal(expected,await query.AnyAsync(MaintenanceWorkflow.IsOverdue(now)));
        Assert.Equal(r.ReportedAt.AddMinutes(1500-offset),r.DueAt!.Value,TimeSpan.FromSeconds(1));
    }

    [Fact]
    public async Task Safety_ConcurrentResumeAddsTimeOnlyOnce()
    {
        int id=await AssignedPlumbing();
        using var scope=_factory.Services.CreateScope();
        using var otherScope=_factory.Services.CreateScope();
        var db=scope.ServiceProvider.GetRequiredService<AppDbContext>();
        var other=otherScope.ServiceProvider.GetRequiredService<AppDbContext>();
        var r=await db.MaintenanceRequests.SingleAsync(x=>x.Id==id);
        var clock=new ScenarioClock(r.ReportedAt){Minutes=3};
        var wf=new MaintenanceWorkflow(db,clock);
        Assert.Null(await wf.TransitionAsync(r,InProgress,Technician,r.AssignedToId));
        clock.Minutes=10;
        Assert.Null(await wf.TransitionAsync(r,OnHold,Technician,r.AssignedToId,"Chờ"));
        var stale=await other.MaintenanceRequests.SingleAsync(x=>x.Id==id);
        clock.Minutes=30;
        Assert.Null(await wf.TransitionAsync(r,InProgress,Technician,r.AssignedToId));
        var error=await new MaintenanceWorkflow(other,clock).TransitionAsync(stale,InProgress,Technician,stale.AssignedToId);
        Assert.NotNull(error);
        var final=await LoadAsync(id);
        Assert.Equal(final.ReportedAt.AddMinutes(1440+20),final.DueAt!.Value,TimeSpan.FromSeconds(1));
        Assert.Equal(2,final.History.Count(h=>h.ToStatus==InProgress));
    }
}
