namespace t.Models.Entities;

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
