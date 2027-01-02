using t.Infrastructure.Maintenance;
using t.Models.Entities;

namespace t.Infrastructure.Localization;

/// <summary>
/// Extension method Vi() ánh xạ enum sang nhãn tiếng Việt để hiển thị trên view.
/// Mục tiêu: không hiển thị tên enum tiếng Anh ở bất kỳ trang user-facing nào.
/// </summary>
public static class VietnameseLabels
{
    public static string Vi(this BuildingStatus s) => s switch
    {
        BuildingStatus.Active => "Đang vận hành",
        BuildingStatus.UnderMaintenance => "Đang bảo trì",
        BuildingStatus.Closed => "Đã đóng",
        _ => s.ToString()
    };

    public static string Vi(this ApartmentCondition c) => c switch
    {
        ApartmentCondition.HandedOver => "Đã bàn giao",
        ApartmentCondition.NotHandedOver => "Chưa bàn giao",
        ApartmentCondition.UnderMaintenance => "Đang sửa chữa",
        _ => c.ToString()
    };

    public static string Vi(this ApartmentOccupancy o) => o switch
    {
        ApartmentOccupancy.Vacant => "Để trống",
        ApartmentOccupancy.NotHandedOver => "Chưa bàn giao",
        ApartmentOccupancy.Occupied => "Đang ở",
        ApartmentOccupancy.UnderMaintenance => "Đang sửa chữa",
        _ => o.ToString()
    };

    /// <summary>Tên hiển thị của vai trò đăng nhập (tên trong CSDL giữ tiếng Anh vì mã kiểm quyền dùng chúng).</summary>
    public static string RoleVi(string role) => role switch
    {
        t.Data.SeedData.RoleAdmin => "Quản trị viên",
        t.Data.SeedData.RoleManager => "Quản lý BQL",
        t.Data.SeedData.RoleTenant => "Cư dân",
        t.Data.SeedData.RoleElectrician => "Thợ điện",
        t.Data.SeedData.RolePlumber => "Thợ nước",
        t.Data.SeedData.RoleAcTechnician => "Thợ máy lạnh",
        t.Data.SeedData.RoleCarpenter => "Thợ mộc",
        t.Data.SeedData.RoleGlazier => "Thợ nhôm kính",
        _ => role
    };

    /// <summary>Dấu hiệu nguy hiểm luật từ khoá tìm thấy, ghi trong nhật ký phân loại.</summary>
    public static string Vi(this Hazard h) => h switch
    {
        Hazard.Gas => "rò gas",
        Hazard.Trapped => "có người mắc kẹt",
        Hazard.Fire => "cháy, khói",
        Hazard.Electric => "điện nguy hiểm",
        Hazard.Flood => "nước tràn lan rộng",
        Hazard.Injury => "nguy cơ gây thương tích",
        _ => "không thấy dấu hiệu nguy hiểm"
    };

    /// <summary>Tên đối tượng trong nhật ký hệ thống (nhật ký lưu tên lớp C#, kể cả lớp đã bỏ như Floor, Region).</summary>
    public static string EntityVi(string entity) => entity switch
    {
        "Apartment" => "Căn hộ",
        "ApartmentResident" => "Cư trú",
        "Contract" => "Hợp đồng",
        "AppUser" => "Người dùng",
        "Building" => "Toà nhà",
        "Project" => "Khu",
        "Region" => "Khu vực (cũ)",
        "Floor" => "Tầng (cũ)",
        "IdentityRole" => "Vai trò",
        "IdentityUserRole`1" => "Gán vai trò",
        "Permission" => "Quyền",
        "RolePermission" => "Quyền của vai trò",
        "Invoice" => "Hoá đơn",
        "InvoiceItem" => "Dòng hoá đơn",
        "Payment" => "Thanh toán",
        "RecurringCharge" => "Đăng ký dịch vụ",
        "UtilityType" => "Loại dịch vụ",
        "UtilityReading" => "Chỉ số điện nước",
        "MaintenanceRequest" => "Yêu cầu sự cố",
        "MaintenanceStatusChange" => "Lịch sử sự cố",
        "MaintenancePhoto" => "Ảnh sự cố",
        "SlaPolicy" => "Mức ưu tiên",
        "TriageRecord" => "Nhật ký phân loại sự cố",
        "TechnicianDispatchProfile" => "Hồ sơ thợ",
        "InspectionPlan" => "Lịch kiểm tra",
        _ => entity
    };

    public static string Vi(this ResidentRole r) => r switch
    {
        ResidentRole.Owner => "Chủ sở hữu",
        ResidentRole.Tenant => "Người thuê",
        ResidentRole.Member => "Thành viên",
        _ => r.ToString()
    };

    public static string Vi(this ContractState s) => s switch
    {
        ContractState.Upcoming => "Chưa bắt đầu",
        ContractState.Active => "Đang hiệu lực",
        ContractState.Expiring => "Sắp hết hạn",
        ContractState.Expired => "Đã hết hạn",
        ContractState.Ended => "Đã chấm dứt",
        _ => s.ToString()
    };

    public static string Vi(this InvoiceStatus s) => s switch
    {
        InvoiceStatus.Draft => "Bản nháp",
        InvoiceStatus.Issued => "Đã phát hành",
        InvoiceStatus.PartiallyPaid => "Trả một phần",
        InvoiceStatus.Paid => "Đã thanh toán",
        InvoiceStatus.Overdue => "Quá hạn",
        InvoiceStatus.Cancelled => "Đã huỷ",
        InvoiceStatus.Refunded => "Đã hoàn tiền",
        _ => s.ToString()
    };

    public static string Vi(this InvoiceKind k) => k switch
    {
        InvoiceKind.Monthly => "Phí dịch vụ tháng",
        InvoiceKind.LateFee => "Phí trễ hạn",
        InvoiceKind.OneOff => "Phát sinh",
        _ => k.ToString()
    };

    public static string Vi(this BillingMethod m) => m switch
    {
        BillingMethod.ByArea => "Theo diện tích",
        BillingMethod.ByMeter => "Theo chỉ số",
        BillingMethod.BySubscription => "Theo đăng ký",
        BillingMethod.PerUse => "Theo lần",
        _ => m.ToString()
    };

    public static string Vi(this PaymentStatus s) => s switch
    {
        PaymentStatus.Pending => "Chờ xác nhận",
        PaymentStatus.Succeeded => "Thành công",
        PaymentStatus.Failed => "Thất bại",
        PaymentStatus.Cancelled => "Đã huỷ",
        PaymentStatus.Refunded => "Đã hoàn",
        PaymentStatus.PartiallyRefunded => "Hoàn một phần",
        _ => s.ToString()
    };

    public static string Vi(this PaymentMethod m) => m switch
    {
        PaymentMethod.Cash => "Tiền mặt",
        PaymentMethod.BankTransfer => "Chuyển khoản",
        PaymentMethod.CreditCard => "Thẻ tín dụng",
        PaymentMethod.Wallet => "Ví điện tử",
        PaymentMethod.QrCode => "Quét QR",
        _ => m.ToString()
    };

    public static string Vi(this AuditAction a) => a switch
    {
        AuditAction.Create => "Tạo mới",
        AuditAction.Update => "Cập nhật",
        AuditAction.Delete => "Xoá cứng",
        AuditAction.SoftDelete => "Xoá mềm",
        AuditAction.Restore => "Khôi phục",
        AuditAction.Login => "Đăng nhập",
        AuditAction.Logout => "Đăng xuất",
        _ => a.ToString()
    };

    public static string Vi(this MaintenanceCategory c) => c switch
    {
        MaintenanceCategory.Plumbing => "Cấp / thoát nước",
        MaintenanceCategory.Electrical => "Điện",
        MaintenanceCategory.Appliance => "Thiết bị",
        MaintenanceCategory.Structural => "Kết cấu",
        MaintenanceCategory.Cleaning => "Vệ sinh",
        MaintenanceCategory.Pest => "Côn trùng",
        MaintenanceCategory.Network => "Mạng / Internet",
        MaintenanceCategory.Other => "Khác",
        _ => c.ToString()
    };

    public static string Vi(this MaintenancePriority p) => p switch
    {
        MaintenancePriority.Low => "Thấp",
        MaintenancePriority.Medium => "Trung bình",
        MaintenancePriority.High => "Cao",
        MaintenancePriority.Urgent => "Khẩn cấp",
        _ => p.ToString()
    };

    public static string Vi(this MaintenanceEvent e) => e switch
    {
        MaintenanceEvent.StatusChange => "Ghi nhận",
        MaintenanceEvent.Assigned => "Giao việc",
        MaintenanceEvent.Reclassified => "Sửa phân loại",
        MaintenanceEvent.InfoAdded => "Bổ sung thông tin",
        MaintenanceEvent.GroupLinked => "Gộp nhóm",
        MaintenanceEvent.GroupUnlinked => "Tách nhóm",
        MaintenanceEvent.OverdueAlert => "Nhắc quá hạn",
        _ => e.ToString()
    };

    public static string Vi(this MaintenanceStatus s) => s switch
    {
        MaintenanceStatus.Open => "Mới gửi",
        MaintenanceStatus.Acknowledged => "Đã tiếp nhận",
        MaintenanceStatus.InProgress => "Đang xử lý",
        MaintenanceStatus.Resolved => "Đã xử lý",
        MaintenanceStatus.Closed => "Đã đóng",
        MaintenanceStatus.Rejected => "Từ chối",
        MaintenanceStatus.OnHold => "Tạm dừng",
        MaintenanceStatus.Cancelled => "Đã huỷ",
        _ => s.ToString()
    };


}
