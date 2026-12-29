using System.Linq.Expressions;
using t.Models.Entities.Common;

namespace t.Models.Entities;

public enum ContractState
{
    Upcoming,
    Active,
    Expiring,
    Expired,
    Ended
}

/// <summary>
/// Hợp đồng của một người cư trú (bảng HopDong). Bên ký là người cư trú (CuTru, từ đó biết căn và vai trò trong hộ);
/// bên kia là chủ căn cho thuê (LandlordId) hoặc ban quản lý khi LandlordId để trống.
/// Loại hợp đồng, số năm và tình trạng đều suy ra từ các cột này nên không lưu.
/// Gia hạn là lập hợp đồng mới nối tiếp, nên giữ được lịch sử giá thuê và thời hạn từng lần ký.
/// </summary>
public class Contract : BaseEntity
{
    /// <summary>Còn từng này ngày thì ban quản lý được nhắc gia hạn.</summary>
    public const int ExpiringDays = 30;

    public string Number { get; set; } = string.Empty;

    public int ResidentId { get; set; }
    public ApartmentResident Resident { get; set; } = null!;

    /// <summary>Chủ căn đứng ra cho thuê; null là hợp đồng ký với ban quản lý.</summary>
    public string? LandlordId { get; set; }
    public AppUser? Landlord { get; set; }

    public DateTime StartDate { get; set; }
    /// <summary>Ngày cuối cùng còn hiệu lực; null là không thời hạn (chỉ chủ căn ký với ban quản lý).</summary>
    public DateTime? EndDate { get; set; }
    public decimal? MonthlyRent { get; set; }

    public DateTime? EndedOn { get; set; }
    public string? EndReason { get; set; }

    /// <summary>Bản quét, lưu ngoài wwwroot vì có thông tin cá nhân; chỉ mở được qua trang có kiểm quyền.</summary>
    public string? ScanPath { get; set; }
    public string? Note { get; set; }

    public static Expression<Func<Contract, bool>> InForce(DateTime today) =>
        c => c.EndedOn == null && c.StartDate <= today && (c.EndDate == null || c.EndDate >= today);

    public ContractState StateOn(DateTime today) =>
        EndedOn != null ? ContractState.Ended
        : StartDate > today ? ContractState.Upcoming
        : EndDate == null ? ContractState.Active
        : EndDate < today ? ContractState.Expired
        : EndDate <= today.AddDays(ExpiringDays) ? ContractState.Expiring
        : ContractState.Active;

    /// <summary>Hai khoảng thời gian có ngày chung không; đầu mút null là không thời hạn.</summary>
    public static bool Overlaps(DateTime start1, DateTime? end1, DateTime start2, DateTime? end2) =>
        (end2 == null || start1 <= end2) && (end1 == null || start2 <= end1);

    /// <summary>"1 năm", "2 năm 6 tháng", "không thời hạn": tính từ ngày bắt đầu tới hết ngày kết thúc.</summary>
    public static string TermText(DateTime start, DateTime? end)
    {
        if (end is not { } last) return "không thời hạn";
        var after = last.AddDays(1);
        var months = (after.Year - start.Year) * 12 + after.Month - start.Month;
        if (start.AddMonths(months) > after) months--;
        var days = (after - start.AddMonths(months)).Days;
        var parts = new[] { (months / 12, "năm"), (months % 12, "tháng"), (days, "ngày") };
        return string.Join(" ", parts.Where(p => p.Item1 > 0).Select(p => $"{p.Item1} {p.Item2}"));
    }
}
