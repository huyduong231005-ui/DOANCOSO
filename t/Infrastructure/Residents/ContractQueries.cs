using Microsoft.EntityFrameworkCore;
using t.Data;
using t.Models.Entities;

namespace t.Infrastructure.Residents;

/// <summary>Ba nhóm hợp đồng cần ban quản lý xử lý; trang Hợp đồng và Trang chính cùng dùng nên số liệu luôn khớp.</summary>
public static class ContractQueries
{
    /// <summary>
    /// Người này đứng tên một hợp đồng (người ký hoặc chủ căn cho thuê). Hợp đồng lấy tên từ NguoiDung, nên họ không tự đổi tên
    /// được nữa; tên sai thì quản trị viên sửa ở trang Tài khoản, có ghi nhật ký.
    /// </summary>
    public static Task<bool> IsNamedOnContractAsync(this AppDbContext db, string userId) =>
        db.Contracts.AnyAsync(c => c.Resident.UserId == userId || c.LandlordId == userId);

    // Đã ký hợp đồng nối tiếp thì hợp đồng cũ không cần nhắc nữa.
    private static IQueryable<Contract> OpenLatest(this AppDbContext db) => db.Contracts.Where(c =>
        c.EndedOn == null && c.Resident.MoveOutDate == null
        && !c.Resident.Contracts.Any(n => n.EndedOn == null && n.StartDate > c.StartDate));

    public static IQueryable<Contract> ExpiringContracts(this AppDbContext db, DateTime today)
    {
        var limit = today.AddDays(Contract.ExpiringDays);
        return db.OpenLatest().Where(c => c.StartDate <= today && c.EndDate >= today && c.EndDate <= limit);
    }

    /// <summary>Hợp đồng đã hết hạn nhưng người ký vẫn đang ở.</summary>
    public static IQueryable<Contract> LapsedContracts(this AppDbContext db, DateTime today) =>
        db.OpenLatest().Where(c => c.EndDate < today);

    /// <summary>
    /// Chủ sở hữu, người thuê đang ở mà chưa có hợp đồng nào. Thành viên đi theo hợp đồng của người ký; hai người cùng
    /// đứng tên chủ (hoặc cùng thuê) một căn chỉ cần một người ký.
    /// </summary>
    public static IQueryable<ApartmentResident> ResidentsWithoutContract(this AppDbContext db) =>
        db.ApartmentResidents.Where(r => r.MoveOutDate == null && r.Role != ResidentRole.Member
            && !db.Contracts.Any(c => c.EndedOn == null && c.Resident.MoveOutDate == null
                && c.Resident.ApartmentId == r.ApartmentId && c.Resident.Role == r.Role));
}
