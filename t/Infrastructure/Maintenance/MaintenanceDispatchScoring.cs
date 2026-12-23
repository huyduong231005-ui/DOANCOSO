using Microsoft.EntityFrameworkCore;
using t.Data;
using t.Models.Entities;

namespace t.Infrastructure.Maintenance;

public sealed record DispatchCandidate(string UserId, string Name, int OpenJobs, int WeightedLoad, int SlaRisk,
    int Score, bool Eligible, string Reason);

public static class MaintenanceDispatchScoring
{
    public static bool InShift(int minute, int start, int end) =>
        start == end || (start < end ? minute >= start && minute < end : minute >= start || minute < end);

    public static DispatchCandidate Evaluate(AppUser user, TechnicianDispatchProfile? profile,
        IReadOnlyCollection<MaintenanceRequest> jobs, int? buildingId, DateTime nowUtc)
    {
        var minute = (int)nowUtc.AddHours(7).TimeOfDay.TotalMinutes;
        var active = jobs.Where(j => MaintenanceRequest.ActiveStatuses.Contains(j.Status)).ToList();
        var weighted = active.Sum(j => j.Status == MaintenanceStatus.OnHold ? 1 : j.Priority switch
        {
            MaintenancePriority.Urgent => 4, MaintenancePriority.High => 3, MaintenancePriority.Medium => 2, _ => 1
        });
        var risk = active.Count(j => j.Status != MaintenanceStatus.OnHold &&
            j.DueAt.HasValue && j.DueAt.Value <= nowUtc.AddHours(2));
        var local = buildingId.HasValue && profile?.BuildingId == buildingId;
        var score = 100 + (local ? 20 : 0) - 5 * weighted - 10 * risk;
        var blocked = profile == null ? null
            : !profile.Available ? "Không sẵn sàng"
            : !InShift(minute, profile.StartMinute, profile.EndMinute) ? "Ngoài ca làm việc"
            : active.Count >= profile.MaxActive ? "Đã đủ tải công việc"
            : null;
        var reason = blocked ?? $"{(local ? "Ưu tiên đúng toà; " : "")}{active.Count} việc đang mở, tải có trọng số {weighted}, {risk} việc gần/quá hạn SLA";
        return new(user.Id, user.FullName, active.Count, weighted, risk, score, blocked == null, reason);
    }

    public static IReadOnlyList<DispatchCandidate> Rank(IEnumerable<DispatchCandidate> candidates) =>
        candidates.OrderByDescending(c => c.Eligible).ThenByDescending(c => c.Score)
            .ThenBy(c => c.OpenJobs).ThenBy(c => c.UserId, StringComparer.Ordinal).ToList();

    public static async Task<IReadOnlyList<DispatchCandidate>> ForRequestAsync(AppDbContext db, MaintenanceRequest req,
        IReadOnlyList<AppUser> staff, CancellationToken ct = default)
    {
        if (staff.Count == 0) return Array.Empty<DispatchCandidate>();
        var ids = staff.Select(s => s.Id).ToList();
        var profiles = await db.TechnicianDispatchProfiles.AsNoTracking()
            .Where(p => ids.Contains(p.UserId)).ToDictionaryAsync(p => p.UserId, ct);
        var jobs = await db.MaintenanceRequests.AsNoTracking()
            .Where(m => m.AssignedToId != null && ids.Contains(m.AssignedToId)
                && m.Id != req.Id && MaintenanceRequest.ActiveStatuses.Contains(m.Status)).ToListAsync(ct);
        var building = req.CommonBuildingId;
        if (req.ApartmentId.HasValue)
            building = await db.Apartments.Where(a => a.Id == req.ApartmentId.Value)
                .Select(a => (int?)a.BuildingId).FirstOrDefaultAsync(ct);
        var lookup = jobs.ToLookup(j => j.AssignedToId);
        var now = DateTime.UtcNow;
        return Rank(staff.Select(s => Evaluate(s, profiles.GetValueOrDefault(s.Id), lookup[s.Id].ToList(), building, now)));
    }
}
