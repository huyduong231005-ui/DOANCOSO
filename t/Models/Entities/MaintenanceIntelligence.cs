namespace t.Models.Entities;

public enum MaintenanceDecisionKind
{
    Intake, AiTriage, ManagerCorrection, AutoDispatch, ManualDispatch, GroupLinked, GroupUnlinked, AdditionalInfo, ResidentFeedback
}

/// <summary>Append-only business evidence. Not a model confidence estimate.</summary>
public class MaintenanceDecision
{
    public int Id { get; set; }
    public int MaintenanceRequestId { get; set; }
    public MaintenanceRequest MaintenanceRequest { get; set; } = null!;
    public MaintenanceDecisionKind Kind { get; set; }
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
    public string? ActorId { get; set; }
    public MaintenanceCategory? BeforeCategory { get; set; }
    public MaintenancePriority? BeforePriority { get; set; }
    public MaintenanceCategory? ModelCategory { get; set; }
    public MaintenancePriority? ModelPriority { get; set; }
    public MaintenanceCategory? FinalCategory { get; set; }
    public MaintenancePriority? FinalPriority { get; set; }
    public string? ModelName { get; set; }
    public string? RawModelJson { get; set; }
    public int? LatencyMs { get; set; }
    public string Detail { get; set; } = "";
}

/// <summary>Optional configuration. Staff without a profile keep the original global coverage.</summary>
public class TechnicianDispatchProfile
{
    public string UserId { get; set; } = "";
    public bool Available { get; set; } = true;
    public int? BuildingId { get; set; }
    public int StartMinute { get; set; }
    public int EndMinute { get; set; } = 1440;
    public int MaxActive { get; set; } = 10;
    public uint Xmin { get; set; }
}

/// <summary>Confirmed related incident; member requests retain their own status, SLA and ownership.</summary>
public class MaintenanceIncidentGroup
{
    public int Id { get; set; }
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
    public string? CreatedById { get; set; }
    public int Revision { get; set; }
    public List<MaintenanceRequest> Requests { get; set; } = new();
}
