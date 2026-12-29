using t.Models.Entities;

namespace t.Infrastructure.Localization;

/// <summary>
/// Lớp CSS của nhãn trạng thái, dùng chung cho mọi trang. Chỉ việc cần để mắt mới có màu (vàng: sắp tới hạn, chưa ai nhận;
/// đỏ: quá hạn, khẩn cấp); tình trạng bình thường là chữ thường, việc đã khép lại là chữ xám.
/// </summary>
public static class StatusTone
{
    private const string Plain = "pill", Quiet = "pill pill-neutral", Warn = "pill pill-warning", Bad = "pill pill-danger";

    public static string Tone(this InvoiceStatus s) => s switch
    {
        InvoiceStatus.Overdue => Bad,
        InvoiceStatus.Paid or InvoiceStatus.Cancelled or InvoiceStatus.Refunded or InvoiceStatus.Draft => Quiet,
        _ => Plain
    };

    public static string Tone(this PaymentStatus s) => s switch
    {
        PaymentStatus.Pending => Warn,
        PaymentStatus.Succeeded => Plain,
        _ => Quiet
    };

    public static string Tone(this MaintenanceStatus s) => s switch
    {
        MaintenanceStatus.Open => Warn,
        MaintenanceStatus.Closed or MaintenanceStatus.Rejected or MaintenanceStatus.Cancelled => Quiet,
        _ => Plain
    };

    public static string Tone(this MaintenancePriority p) => p switch
    {
        MaintenancePriority.Urgent => Bad,
        MaintenancePriority.High => Warn,
        _ => Plain
    };

    public static string Tone(this ApartmentOccupancy o) => o switch
    {
        ApartmentOccupancy.Occupied => Plain,
        ApartmentOccupancy.UnderMaintenance => Warn,
        _ => Quiet
    };

    public static string Tone(this ContractState s) => s switch
    {
        ContractState.Expiring => Warn,
        ContractState.Expired => Bad,
        ContractState.Active => Plain,
        _ => Quiet
    };
}
