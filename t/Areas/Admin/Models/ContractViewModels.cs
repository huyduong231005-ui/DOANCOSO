using System.ComponentModel.DataAnnotations;
using Microsoft.AspNetCore.Mvc.ModelBinding;
using t.Models.Entities;

namespace t.Areas.Admin.Models;

public enum ContractView
{
    Current,
    Expiring,
    Lapsed,
    Missing,
    Closed
}

/// <summary>Một dòng danh sách; dòng "chưa có hợp đồng" chỉ có người và căn (ContractId = null).</summary>
public class ContractRow
{
    public int? ContractId { get; set; }
    public int ResidentId { get; set; }
    public string FullName { get; set; } = string.Empty;
    public ResidentRole Role { get; set; }
    public string UnitCode { get; set; } = string.Empty;
    public string? LandlordName { get; set; }
    public DateTime StartDate { get; set; }
    public DateTime? EndDate { get; set; }
    public DateTime? EndedOn { get; set; }
    public decimal? MonthlyRent { get; set; }
    public DateTime MoveInDate { get; set; }
}

public class ContractEditVm : IValidatableObject
{
    public int Id { get; set; }
    public int ResidentId { get; set; }
    [Required(ErrorMessage = "Nhập số hợp đồng."), StringLength(40)] public string Number { get; set; } = string.Empty;

    /// <summary>true: người thuê ký với chủ căn; false: ký với ban quản lý.</summary>
    public bool FromOwner { get; set; }
    [StringLength(100)] public string? LandlordName { get; set; }
    [StringLength(20)] public string? LandlordPhone { get; set; }

    public DateTime StartDate { get; set; }
    public DateTime? EndDate { get; set; }
    [Range(1, 999_999_999_999, ErrorMessage = "Tiền thuê phải lớn hơn 0.")] public decimal? MonthlyRent { get; set; }
    [StringLength(1000)] public string? Note { get; set; }
    public IFormFile? Scan { get; set; }

    [BindNever] public ApartmentResident? Resident { get; set; }
    [BindNever] public bool HasScan { get; set; }

    public IEnumerable<ValidationResult> Validate(ValidationContext context)
    {
        if (StartDate.Year is < 1990 or > 2100)
            yield return new("Ngày bắt đầu không hợp lệ.", [nameof(StartDate)]);
        if (EndDate < StartDate)
            yield return new("Ngày kết thúc phải sau ngày bắt đầu.", [nameof(EndDate)]);
        if (EndDate?.Year > 2200)
            yield return new("Ngày kết thúc không hợp lệ.", [nameof(EndDate)]);
        if (FromOwner && string.IsNullOrWhiteSpace(LandlordName))
            yield return new("Nhập họ tên chủ căn cho thuê.", [nameof(LandlordName)]);
    }
}
