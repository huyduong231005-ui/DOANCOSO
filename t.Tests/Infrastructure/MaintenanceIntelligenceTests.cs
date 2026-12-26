using Microsoft.EntityFrameworkCore;
using t.Data;
using t.Infrastructure.Maintenance;
using t.Models.Entities;

namespace t.Tests.Infrastructure;

public class MaintenanceIntelligenceTests
{
    private static DateTime Now => new(2026, 12, 21, 3, 0, 0, DateTimeKind.Utc);

    [Fact]
    public void Dispatch_prefers_local_staff_but_avoids_risky_queue()
    {
        var local = new AppUser { Id = "a", FullName = "Local" };
        var remote = new AppUser { Id = "b", FullName = "Remote" };
        var localProfile = new TechnicianDispatchProfile { UserId = local.Id, BuildingId = 7 };
        var remoteProfile = new TechnicianDispatchProfile { UserId = remote.Id, BuildingId = 8 };
        var localEmpty = MaintenanceDispatchScoring.Evaluate(local, localProfile, [], 7, Now);
        var remoteEmpty = MaintenanceDispatchScoring.Evaluate(remote, remoteProfile, [], 7, Now);
        Assert.Equal(local.Id, MaintenanceDispatchScoring.Rank([remoteEmpty, localEmpty])[0].UserId);
        var risky = new MaintenanceRequest { Priority = MaintenancePriority.Urgent, DueAt = Now.AddMinutes(15) };
        var localBusy = MaintenanceDispatchScoring.Evaluate(local, localProfile, [risky], 7, Now);
        Assert.Equal(remote.Id, MaintenanceDispatchScoring.Rank([remoteEmpty, localBusy])[0].UserId);
        Assert.Equal(1, localBusy.SlaRisk);
    }

    [Fact]
    public void Dispatch_filters_unavailable_off_shift_and_capacity()
    {
        var user = new AppUser { Id = "a", FullName = "A" };
        var profile = new TechnicianDispatchProfile { Available = false };
        Assert.False(MaintenanceDispatchScoring.Evaluate(user, profile, [], 1, Now).Eligible);
        profile.Available = true; profile.StartMinute = 22 * 60; profile.EndMinute = 6 * 60;
        Assert.False(MaintenanceDispatchScoring.Evaluate(user, profile, [], 1, Now).Eligible);
        Assert.True(MaintenanceDispatchScoring.InShift(23 * 60, profile.StartMinute, profile.EndMinute));
        Assert.True(MaintenanceDispatchScoring.InShift(2 * 60, profile.StartMinute, profile.EndMinute));
        profile.StartMinute = 0; profile.EndMinute = 0; profile.MaxActive = 1;
        Assert.False(MaintenanceDispatchScoring.Evaluate(user, profile, [new MaintenanceRequest()], 1, Now).Eligible);
    }

    [Fact]
    public void Group_detects_vietnamese_shared_outage_but_requires_same_floor_and_safe_active_status()
    {
        MaintenanceRequest Ticket(int id, int building, int floor, string description) => new()
        {
            Id = id, ApartmentId = id, Apartment = new Apartment { Id = id, BuildingId = building, FloorNumber = floor },
            ReportedAt = Now, Category = MaintenanceCategory.Electrical, Priority = MaintenancePriority.High,
            Title = "Sự cố", Description = description
        };
        var a = Ticket(1, 3, 5, "Cúp điện, căn hộ mất điện");
        var b = Ticket(2, 3, 5, "Khong co dien, cả căn bị mất điện");
        Assert.NotNull(MaintenanceIncidentMatching.Compare(a, b));
        Assert.Null(MaintenanceIncidentMatching.Compare(a, Ticket(3, 4, 5, "Mất điện")));
        Assert.Null(MaintenanceIncidentMatching.Compare(a, Ticket(3, 3, 6, "Mất điện")));
        b.Priority = MaintenancePriority.Urgent;
        Assert.Null(MaintenanceIncidentMatching.Compare(a, b));
        b.Priority = MaintenancePriority.High; b.ReportedAt = Now.AddHours(25);
        Assert.Null(MaintenanceIncidentMatching.Compare(a, b));
    }

    [Fact]
    public void Group_does_not_merge_private_unrelated_repairs_or_hazards()
    {
        var a = new MaintenanceRequest { Id = 1, ApartmentId = 1, Apartment = new Apartment { BuildingId = 3, FloorNumber = 5 },
            Category = MaintenanceCategory.Electrical, Description = "Ổ cắm bị hỏng không dùng được", ReportedAt = Now };
        var b = new MaintenanceRequest { Id = 2, ApartmentId = 2, Apartment = new Apartment { BuildingId = 3, FloorNumber = 5 },
            Category = a.Category, Description = a.Description, ReportedAt = Now };
        Assert.Null(MaintenanceIncidentMatching.Compare(a, b));
        b.ApartmentId = 1; b.Description = "Ổ cắm bị chập điện và phát tia lửa";
        a.Description = b.Description;
        Assert.Null(MaintenanceIncidentMatching.Compare(a, b));
    }

    [Fact]
    public async Task Link_and_unlink_preserve_individual_progress_and_record_audit()
    {
        await using var db = NewDb();
        MaintenanceRequest Ticket(string number) => new()
        {
            RequestNumber = number, ReporterId = "resident", CommonBuildingId = 3, Location = "Hành lang tầng 5",
            Title = "Mất điện", Description = "Mất điện ở hành lang tầng 5.", Category = MaintenanceCategory.Electrical,
            ReportedAt = Now, DueAt = Now.AddHours(8), Priority = MaintenancePriority.High, Status = MaintenanceStatus.Acknowledged
        };
        var a = Ticket("test-1"); var b = Ticket("test-2");
        db.AddRange(a, b); await db.SaveChangesAsync();
        var matcher = new MaintenanceIncidentMatching(db);
        Assert.Single(await matcher.CandidatesAsync(a));
        Assert.Null(await matcher.LinkAsync(a.Id, b.Id, "manager"));
        Assert.Null(a.IncidentRootId); // a là yêu cầu gốc của nhóm
        Assert.Equal(a.Id, b.IncidentRootId);
        Assert.Equal(MaintenanceStatus.Acknowledged, a.Status);
        Assert.Equal(Now.AddHours(8), b.DueAt);
        Assert.Equal(2, await db.MaintenanceStatusChanges.CountAsync(h => h.Event == MaintenanceEvent.GroupLinked));
        Assert.NotNull(await matcher.LinkAsync(a.Id, b.Id, "manager"));
        Assert.Null(await matcher.UnlinkAsync(b.Id, "manager"));
        Assert.Null(b.IncidentRootId);
        Assert.Single(await db.MaintenanceStatusChanges.Where(h => h.Event == MaintenanceEvent.GroupUnlinked).ToListAsync());
        Assert.NotNull(await matcher.UnlinkAsync(a.Id, "manager")); // còn một mình thì không còn là nhóm
    }

    [Fact]
    public async Task Unlinking_the_root_moves_the_group_to_the_next_member_and_groups_never_nest()
    {
        await using var db = NewDb();
        var rows = Enumerable.Range(1, 5).Select(i => new MaintenanceRequest
        {
            RequestNumber = "root-" + i, ReporterId = "resident", CommonBuildingId = 3, Location = "Hành lang tầng 5",
            Title = "Mất điện", Description = "Mất điện ở hành lang tầng 5.", Category = MaintenanceCategory.Electrical, ReportedAt = Now
        }).ToList();
        db.AddRange(rows); await db.SaveChangesAsync();
        var matcher = new MaintenanceIncidentMatching(db);
        Assert.Null(await matcher.LinkAsync(rows[0].Id, rows[1].Id, null));
        Assert.Null(await matcher.LinkAsync(rows[1].Id, rows[2].Id, null)); // liên kết từ một thành viên: vẫn trỏ về gốc
        Assert.Equal(rows[0].Id, rows[2].IncidentRootId);
        Assert.Null(await matcher.LinkAsync(rows[3].Id, rows[4].Id, null));
        Assert.NotNull(await matcher.LinkAsync(rows[0].Id, rows[3].Id, null)); // không gộp hai nhóm vào nhau
        Assert.Empty(await matcher.CandidatesAsync(rows[3])); // các yêu cầu còn lại đã thuộc nhóm khác

        Assert.Null(await matcher.UnlinkAsync(rows[0].Id, null));
        Assert.Null(rows[0].IncidentRootId);
        Assert.Null(rows[1].IncidentRootId);
        Assert.Equal(rows[1].Id, rows[2].IncidentRootId);
        Assert.Equal(2, await MaintenanceIncidentMatching.MembersOf(db, rows[1].Id).CountAsync());
    }

    [Fact]
    public async Task Internal_events_do_not_move_the_resolved_milestone()
    {
        await using var db = NewDb();
        var r = new MaintenanceRequest { RequestNumber = "moc-1", ReporterId = "resident", CommonBuildingId = 3, Location = "Sảnh",
            Status = MaintenanceStatus.Resolved, ResolutionNote = "Xong", ReportedAt = Now };
        r.History.Add(new MaintenanceStatusChange { ToStatus = MaintenanceStatus.Resolved, ChangedAt = Now.AddHours(1) });
        r.IncidentMembers.Add(new MaintenanceRequest { RequestNumber = "moc-2", ReporterId = "resident", CommonBuildingId = 3, Location = "Sảnh", ReportedAt = Now });
        db.Add(r); await db.SaveChangesAsync();
        Assert.Null(await new MaintenanceIncidentMatching(db).UnlinkAsync(r.Id, null));
        Assert.Equal(2, r.History.Count);
        Assert.Equal(Now.AddHours(1), r.ResolvedAt);
    }

    [Fact]
    public async Task Manager_correction_preserves_model_history_and_cancels_pending_auto_triage()
    {
        await using var db = NewDb();
        var r = new MaintenanceRequest { RequestNumber = "audit-1", ReporterId = "resident", CommonBuildingId = 3,
            Location = "Sảnh", Category = MaintenanceCategory.Plumbing, Priority = MaintenancePriority.Medium,
            AiPending = true };
        r.Triages.Add(new TriageRecord { ModelCategory = MaintenanceCategory.Plumbing,
            ModelPriority = MaintenancePriority.Medium, RawModelJson = "{\"category\":\"plumbing\"}", FinalCategory = MaintenanceCategory.Plumbing });
        db.Add(r); await db.SaveChangesAsync();
        Assert.Null(await new MaintenanceWorkflow(db).ReclassifyAsync(r, MaintenanceCategory.Electrical, MaintenancePriority.High, actorId: "manager"));
        Assert.False(r.AiPending);
        Assert.Equal(MaintenanceCategory.Electrical, r.Category);
        Assert.Equal(MaintenanceCategory.Plumbing, Assert.Single(await db.TriageRecords.ToListAsync()).ModelCategory);
        var correction = Assert.Single(await db.MaintenanceStatusChanges.ToListAsync());
        Assert.Equal(MaintenanceEvent.Reclassified, correction.Event);
        Assert.Equal("manager", correction.ChangedById);
        Assert.StartsWith("Cấp / thoát nước / Trung bình → Điện / Cao.", correction.Note);
    }

    private static AppDbContext NewDb() => new(new DbContextOptionsBuilder<AppDbContext>()
        .UseInMemoryDatabase(Guid.NewGuid().ToString()).Options);
}
