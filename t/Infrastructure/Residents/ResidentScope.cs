using t.Data;
using t.Models.Entities;

namespace t.Infrastructure.Residents;

/// <summary>Phạm vi dữ liệu của một cư dân; cổng cư dân và chỗ mở ảnh sự cố cùng dùng nên không lệch nhau.</summary>
public static class ResidentScope
{
    /// <summary>Các lần cư trú hiện tại của người dùng (tài khoản được BQL liên kết và đã xác nhận).</summary>
    public static IQueryable<ApartmentResident> StaysOf(this AppDbContext db, string? userId) =>
        db.ApartmentResidents.Where(r => r.UserId == userId && r.MoveOutDate == null && r.ConfirmedAt != null);

    /// <summary>Yêu cầu cư dân được xem: tự gửi, hoặc của căn trong thời gian mình ở (các thành viên cùng hộ thấy của nhau).</summary>
    public static IQueryable<MaintenanceRequest> RequestsVisibleTo(this AppDbContext db, string? userId)
    {
        var stays = db.StaysOf(userId);
        // ReportedAt lưu UTC, ngày vào ở là ngày Việt Nam (UTC+7, không đổi giờ mùa hè).
        return db.MaintenanceRequests.Where(m => m.ReporterId == userId
            || stays.Any(r => r.ApartmentId == m.ApartmentId && r.MoveInDate <= m.ReportedAt.AddHours(7)));
    }
}
