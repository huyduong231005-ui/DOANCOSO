namespace t.Models.Entities;

/// <summary>
/// Bảng NhatKyPhanLoai: mỗi dòng là một lần hệ thống phân loại yêu cầu (mô hình AI, hoặc chỉ luật an toàn khi khẩn cấp),
/// kèm kết quả quản lý duyệt lần phân loại đó làm mẫu huấn luyện. Approved = null là chưa duyệt.
/// </summary>
public class TriageRecord
{
    public int Id { get; set; }
    public int MaintenanceRequestId { get; set; }
    public MaintenanceRequest MaintenanceRequest { get; set; } = null!;
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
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
    /// <summary>Câu ghi trong Detail khi mô hình không báo nguy hiểm nhưng cũng không chắc.</summary>
    public const string SuspicionNote = "AI nghi có nguy cơ mất an toàn, cần quản lý xem lại.";
    public bool SuspectedDanger => Detail.Contains(SuspicionNote);

    public bool? Approved { get; set; }
    public string? Reviewer { get; set; }
    public DateTime? ReviewedAt { get; set; }
    public string? TrainingText { get; set; }
    public string? TrainingSummary { get; set; }
    public MaintenanceCategory? ReviewCategory { get; set; }
    public MaintenancePriority? ReviewPriority { get; set; }
    public bool? Dangerous { get; set; }
    public string? Handler { get; set; }
    public string? Question { get; set; }
    public uint Xmin { get; set; }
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
