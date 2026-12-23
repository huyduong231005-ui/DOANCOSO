namespace t.Models.Entities;

// A review belongs to one inference. Later descriptions / decisions cannot silently replace its labels.
public sealed class MaintenanceReview
{
    public int Id { get; set; }
    public int DecisionId { get; set; }
    public MaintenanceDecision Decision { get; set; } = null!;
    public bool Approved { get; set; }
    public string Reviewer { get; set; } = "";
    public DateTime ReviewedAt { get; set; }
    public string? TrainingText { get; set; }
    public string? TrainingSummary { get; set; }
    public MaintenanceCategory Category { get; set; }
    public MaintenancePriority Priority { get; set; }
    public bool Dangerous { get; set; }
    public string? Handler { get; set; }
    public string? Question { get; set; }
    public uint Xmin { get; set; }
}

public sealed class InspectionPlan
{
    public int Id { get; set; }
    public int BuildingId { get; set; }
    public int? Floor { get; set; }
    public MaintenanceCategory Category { get; set; }
    public DateOnly Scheduled { get; set; }
    public string CreatedBy { get; set; } = "";
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
    public string? CompletedBy { get; set; }
    public DateTime? CompletedAt { get; set; }
    public string? Result { get; set; }
    public uint Xmin { get; set; }
}
