using System.Globalization;
using System.Text;
using System.Text.RegularExpressions;
using Microsoft.EntityFrameworkCore;
using t.Data;
using t.Models.Entities;

namespace t.Infrastructure.Maintenance;

public sealed record RelatedIncident(MaintenanceRequest Request, int Score, string Reason);

/// <summary>Explainable matching heuristic, not a trained semantic embedding or probability.</summary>
public class MaintenanceIncidentMatching(AppDbContext db)
{
    private static readonly TimeSpan Window = TimeSpan.FromHours(24);
    private static readonly HashSet<string> StopWords = new(StringComparer.Ordinal)
    { "toi", "nha", "can", "ho", "bi", "dang", "cua", "co", "va", "la", "nhu", "mong", "giup", "voi",
      "quan", "ly", "kiem", "tra", "su", "co", "bao", "khac", "phuc", "xin", "trong", "nay", "tai" };
    private static readonly (string Name, string[] Phrases)[] SharedSignatures =
    {
        ("Mất điện", ["mat dien", "cup dien", "khong co dien", "ngat dien"]),
        ("Mất nước", ["mat nuoc", "cup nuoc", "khong co nuoc", "nuoc khong chay"]),
        ("Mất kết nối mạng", ["mat mang", "mat internet", "mat wifi", "khong co mang", "wifi khong ket noi"]),
    };

    public static string Normalize(string? text)
    {
        var sb = new StringBuilder();
        foreach (var ch in (text ?? "").ToLowerInvariant().Replace('đ', 'd').Normalize(NormalizationForm.FormD))
            if (CharUnicodeInfo.GetUnicodeCategory(ch) != UnicodeCategory.NonSpacingMark)
                sb.Append(ch);
        return Regex.Replace(sb.ToString(), "[^a-z0-9]+", " ").Trim();
    }

    private static HashSet<string> Tokens(string normalized) => normalized.Split(' ', StringSplitOptions.RemoveEmptyEntries)
        .Where(x => x.Length >= 2 && !StopWords.Contains(x)).ToHashSet(StringComparer.Ordinal);
    private static string? Signature(string text) => SharedSignatures.FirstOrDefault(s =>
        s.Phrases.Any(p => (" " + text + " ").Contains(" " + p + " ", StringComparison.Ordinal))).Name;
    private static int? BuildingOf(MaintenanceRequest r) => r.CommonBuildingId ?? r.Apartment?.BuildingId;
    private static bool SafeAndActive(MaintenanceRequest r) =>
        MaintenanceRequest.ActiveStatuses.Contains(r.Status) && r.Priority != MaintenancePriority.Urgent
        && HazardRules.Detect(r.Title + " " + r.Description) == Hazard.None;

    public static RelatedIncident? Compare(MaintenanceRequest anchor, MaintenanceRequest other)
    {
        if (anchor.Id == other.Id || !SafeAndActive(anchor) || !SafeAndActive(other)
            || anchor.Category != other.Category || BuildingOf(anchor) == null || BuildingOf(anchor) != BuildingOf(other)
            || (anchor.ReportedAt - other.ReportedAt).Duration() > Window) return null;
        var a = Normalize(anchor.Title + " " + anchor.Description);
        var b = Normalize(other.Title + " " + other.Description);
        var sig = Signature(a);
        var sameSignature = sig != null && sig == Signature(b);
        var sameApartment = anchor.ApartmentId.HasValue && anchor.ApartmentId == other.ApartmentId;
        var sameCommon = anchor.CommonBuildingId.HasValue && other.CommonBuildingId.HasValue
            && Normalize(anchor.Location).Length > 0 && Normalize(anchor.Location) == Normalize(other.Location);
        var sameFloor = anchor.Apartment != null && other.Apartment != null
            && anchor.Apartment.FloorNumber == other.Apartment.FloorNumber;
        // Don't infer a shared root cause across distinct private apartments merely from generic text.
        if (!sameApartment && !sameCommon && !(sameFloor && sameSignature)) return null;

        var ta = Tokens(a); var tb = Tokens(b);
        var intersection = ta.Intersect(tb).Count();
        var union = ta.Union(tb).Count();
        var score = union == 0 ? 0 : (int)Math.Round(100.0 * intersection / union);
        if (sameSignature)
            return new(other, Math.Max(score, 85), $"{sig}; {(sameFloor ? "cùng tầng" : "cùng vị trí")}, cùng toà, trong 24 giờ.");
        if (intersection < 3 || score < 55) return null;
        return new(other, score, $"Nội dung có {intersection} từ khóa chung; cùng vị trí, cùng loại, trong 24 giờ.");
    }

    public async Task<IReadOnlyList<RelatedIncident>> CandidatesAsync(MaintenanceRequest anchor, CancellationToken ct = default)
    {
        var building = BuildingOf(anchor);
        if (building == null || !SafeAndActive(anchor)) return Array.Empty<RelatedIncident>();
        var min = anchor.ReportedAt - Window; var max = anchor.ReportedAt + Window;
        var candidates = await db.MaintenanceRequests.AsNoTracking().Include(r => r.Apartment)
            .Where(r => r.Id != anchor.Id && r.IncidentGroupId == null && r.Category == anchor.Category
                && r.Priority != MaintenancePriority.Urgent && MaintenanceRequest.ActiveStatuses.Contains(r.Status)
                && r.ReportedAt >= min && r.ReportedAt <= max
                && (r.CommonBuildingId == building || (r.Apartment != null && r.Apartment.BuildingId == building)))
            .OrderByDescending(r => r.ReportedAt).Take(300).ToListAsync(ct);
        var existingMembers = anchor.IncidentGroupId == null ? new List<MaintenanceRequest>() :
            await db.MaintenanceRequests.AsNoTracking().Include(r => r.Apartment)
                .Where(r => r.IncidentGroupId == anchor.IncidentGroupId && r.Id != anchor.Id).ToListAsync(ct);
        if (existingMembers.Count >= 29) return Array.Empty<RelatedIncident>();
        return candidates.Where(r => existingMembers.All(m => Compare(m, r) != null))
            .Select(r => Compare(anchor, r)).OfType<RelatedIncident>()
            .OrderByDescending(x => x.Score).ThenByDescending(x => x.Request.ReportedAt).Take(10).ToList();
    }

    public async Task<string?> LinkAsync(int anchorId, int otherId, string? actor, CancellationToken ct = default)
    {
        var rows = await db.MaintenanceRequests.Include(r => r.Apartment)
            .Where(r => r.Id == anchorId || r.Id == otherId).ToListAsync(ct);
        var anchor = rows.FirstOrDefault(r => r.Id == anchorId);
        var other = rows.FirstOrDefault(r => r.Id == otherId);
        if (anchor == null || other == null) return "Không tìm thấy yêu cầu.";
        var match = Compare(anchor, other);
        if (match == null || other.IncidentGroupId.HasValue)
            return "Hai yêu cầu không còn phù hợp để liên kết hoặc yêu cầu đã thuộc nhóm khác.";
        if (anchor.IncidentGroupId.HasValue)
        {
            var currentGroup = await db.MaintenanceIncidentGroups.FindAsync([anchor.IncidentGroupId.Value], ct);
            if (currentGroup == null) return "Nhóm không còn tồn tại.";
            var existing = await db.MaintenanceRequests.Include(r => r.Apartment)
                .Where(r => r.IncidentGroupId == anchor.IncidentGroupId && r.Id != anchor.Id).ToListAsync(ct);
            if (existing.Count >= 29 || existing.Any(r => Compare(r, other) == null))
                return "Yêu cầu không phù hợp với tất cả thành viên hiện tại hoặc nhóm đã đầy.";
            currentGroup.Revision++;
            other.IncidentGroupId = anchor.IncidentGroupId;
            // Check the anchor's concurrency token even if its membership remains the same.
            db.Entry(anchor).Property(r => r.IncidentGroupId).IsModified = true;
        }
        else
        {
            var group = new MaintenanceIncidentGroup { CreatedById = actor };
            db.MaintenanceIncidentGroups.Add(group);
            anchor.IncidentGroup = group;
            other.IncidentGroup = group;
        }
        anchor.Decisions.Add(LinkDecision(other, actor, match.Reason));
        other.Decisions.Add(LinkDecision(anchor, actor, match.Reason));
        return await SaveAsync(ct);
    }

    public async Task<string?> UnlinkAsync(int id, string? actor, CancellationToken ct = default)
    {
        var r = await db.MaintenanceRequests.FindAsync([id], ct);
        if (r?.IncidentGroupId == null) return "Yêu cầu không thuộc nhóm.";
        var groupId = r.IncidentGroupId;
        var group = await db.MaintenanceIncidentGroups.FindAsync([groupId.Value], ct);
        if (group == null) return "Nhóm không còn tồn tại.";
        group.Revision++;
        r.IncidentGroupId = null;
        r.Decisions.Add(new MaintenanceDecision { Kind = MaintenanceDecisionKind.GroupUnlinked, ActorId = actor,
            Detail = $"Quản lý tách yêu cầu khỏi nhóm #{groupId}. Không đổi trạng thái hay SLA." });
        return await SaveAsync(ct);
    }

    private static MaintenanceDecision LinkDecision(MaintenanceRequest other, string? actor, string reason) => new()
    {
        Kind = MaintenanceDecisionKind.GroupLinked, ActorId = actor,
        Detail = $"Quản lý xác nhận liên kết với {other.RequestNumber}. {reason}"
    };

    private async Task<string?> SaveAsync(CancellationToken ct)
    {
        try { await db.SaveChangesAsync(ct); return null; }
        catch (DbUpdateConcurrencyException) { db.ChangeTracker.Clear(); return MaintenanceWorkflow.ConflictMessage; }
    }
}
