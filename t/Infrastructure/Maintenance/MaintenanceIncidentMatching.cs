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
            .Where(r => r.Id != anchor.Id && r.IncidentRootId == null && !r.IncidentMembers.Any() && r.Category == anchor.Category
                && r.Priority != MaintenancePriority.Urgent && MaintenanceRequest.ActiveStatuses.Contains(r.Status)
                && r.ReportedAt >= min && r.ReportedAt <= max
                && (r.CommonBuildingId == building || (r.Apartment != null && r.Apartment.BuildingId == building)))
            .OrderByDescending(r => r.ReportedAt).Take(300).ToListAsync(ct);
        var existingMembers = await MembersOf(db, anchor.IncidentRootId ?? anchor.Id).AsNoTracking().Include(r => r.Apartment)
            .Where(r => r.Id != anchor.Id).ToListAsync(ct);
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
        if (match == null || other.IncidentRootId.HasValue || await db.MaintenanceRequests.AnyAsync(r => r.IncidentRootId == otherId, ct))
            return "Hai yêu cầu không còn phù hợp để liên kết hoặc yêu cầu đã thuộc nhóm khác.";
        var rootId = anchor.IncidentRootId ?? anchor.Id;
        var existing = await MembersOf(db, rootId).Include(r => r.Apartment).Where(r => r.Id != anchor.Id).ToListAsync(ct);
        if (existing.Count >= 29 || existing.Any(r => Compare(r, other) == null))
            return "Yêu cầu không phù hợp với tất cả thành viên hiện tại hoặc nhóm đã đầy.";
        other.IncidentRootId = rootId;
        // Ghi lại cả yêu cầu đang xem và yêu cầu gốc để hai người cùng sửa một nhóm thì người sau phải tải lại.
        Touch(anchor);
        if (existing.FirstOrDefault(r => r.Id == rootId) is { } root) Touch(root);
        AddEvent(anchor, MaintenanceEvent.GroupLinked, actor, $"Liên kết với {other.RequestNumber}. {match.Reason}");
        AddEvent(other, MaintenanceEvent.GroupLinked, actor, $"Liên kết với {anchor.RequestNumber}. {match.Reason}");
        return await SaveAsync(ct);
    }

    public async Task<string?> UnlinkAsync(int id, string? actor, CancellationToken ct = default)
    {
        var r = await db.MaintenanceRequests.FindAsync([id], ct);
        if (r == null) return "Không tìm thấy yêu cầu.";
        var members = await db.MaintenanceRequests.Where(x => x.IncidentRootId == id).OrderBy(x => x.Id).ToListAsync(ct);
        if (r.IncidentRootId == null && members.Count == 0) return "Yêu cầu không thuộc nhóm.";
        r.IncidentRootId = null;
        Touch(r);
        // Tách đúng yêu cầu gốc: thành viên báo sớm nhất làm gốc mới, nhóm còn lại giữ nguyên.
        foreach (var m in members) m.IncidentRootId = m.Id == members[0].Id ? null : members[0].Id;
        AddEvent(r, MaintenanceEvent.GroupUnlinked, actor, "Tách khỏi nhóm sự cố, không đổi trạng thái hay hạn xử lý.");
        return await SaveAsync(ct);
    }

    /// <summary>Mọi yêu cầu trong nhóm có yêu cầu gốc này, kể cả yêu cầu gốc.</summary>
    public static IQueryable<MaintenanceRequest> MembersOf(AppDbContext db, int rootId) =>
        db.MaintenanceRequests.Where(r => r.Id == rootId || r.IncidentRootId == rootId);

    private void Touch(MaintenanceRequest r) => db.Entry(r).Property(x => x.IncidentRootId).IsModified = true;

    private void AddEvent(MaintenanceRequest r, MaintenanceEvent kind, string? actor, string note) =>
        r.History.Add(new MaintenanceStatusChange { Event = kind, ToStatus = r.Status, ChangedById = actor, Note = note });

    private async Task<string?> SaveAsync(CancellationToken ct)
    {
        try { await db.SaveChangesAsync(ct); return null; }
        catch (DbUpdateConcurrencyException) { db.ChangeTracker.Clear(); return MaintenanceWorkflow.ConflictMessage; }
    }
}
