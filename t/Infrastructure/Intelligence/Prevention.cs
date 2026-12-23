using Microsoft.EntityFrameworkCore;
using t.Data;
using t.Infrastructure.Time;
using t.Models.Entities;

namespace t.Infrastructure.Intelligence;

public record Signal(int Id, int BuildingId, int? Floor, MaintenanceCategory Category, DateTime At, int? GroupId);
public record Hotspot(int BuildingId, int? Floor, MaintenanceCategory Category, int Current, int Previous,
    int Days, int LastId, bool Repeat, bool Rising);
public record Deadline(int Id, string Number, MaintenancePriority Priority, DateTime Due, string? Assignee);
public record PreventionPage(List<Hotspot> Zones, List<Deadline> Warnings, List<InspectionPlan> Plans,
    Dictionary<int, string> Buildings, int? BuildingId, DateTime Now, int WarningCount);

public static class Prevention
{
    public static List<Hotspot> Analyze(IEnumerable<Signal> events, DateTime now)
    {
        var start = now.AddDays(-7);
        return events.Where(x => x.At > now.AddDays(-14) && x.At <= now)
            .GroupBy(x => new { x.BuildingId, x.Floor, x.Category })
            .Select(g =>
            {
                var distinct = g.GroupBy(x => x.GroupId is int group ? -(long)group : x.Id)
                    .Select(c => c.OrderBy(x => x.At).First()).OrderByDescending(x => x.At).ToList();
                var current = distinct.Where(x => x.At > start).ToList();
                var days = current.Select(x => VnTime.FromUtc(x.At).Date).Distinct().Count();
                var previous = distinct.Count - current.Count;
                return new Hotspot(g.Key.BuildingId, g.Key.Floor, g.Key.Category, current.Count, previous,
                    days, distinct.First().Id, current.Count >= 3 && days >= 2,
                    current.Count >= 3 && current.Count >= 2 * previous && current.Count - previous >= 2);
            }).Where(x => x.Current > 0).OrderByDescending(x => x.Repeat || x.Rising)
            .ThenByDescending(x => x.Current).ThenBy(x => x.BuildingId).ThenBy(x => x.Floor).ToList();
    }

    public static IQueryable<MaintenanceRequest> InBuilding(AppDbContext db, int? buildingId) =>
        db.MaintenanceRequests.AsNoTracking().Where(r => !buildingId.HasValue || r.CommonBuildingId == buildingId ||
            (r.Apartment != null && r.Apartment.BuildingId == buildingId));

    public static async Task<List<Hotspot>> ZonesAsync(AppDbContext db, int? buildingId, DateTime now, CancellationToken ct)
    {
        var from = now.AddDays(-14);
        var events = await InBuilding(db, buildingId)
            .Where(x => x.ReportedAt > from && x.ReportedAt <= now && (x.CommonBuildingId != null || x.Apartment != null)
                && x.Status != MaintenanceStatus.Cancelled && x.Status != MaintenanceStatus.Rejected && !x.AiPending)
            .Select(x => new Signal(x.Id, x.CommonBuildingId ?? x.Apartment!.BuildingId,
                x.Apartment == null ? null : x.Apartment.FloorNumber, x.Category, x.ReportedAt, x.IncidentGroupId))
            .ToListAsync(ct);
        return Analyze(events, now);
    }

    public static IQueryable<MaintenanceRequest> AtRisk(IQueryable<MaintenanceRequest> rows, DateTime now)
    {
        var soon = now.AddHours(2);
        return rows.Where(x => (x.Status == MaintenanceStatus.Open || x.Status == MaintenanceStatus.Acknowledged
            || x.Status == MaintenanceStatus.InProgress) && x.DueAt != null && x.DueAt <= soon);
    }
}
