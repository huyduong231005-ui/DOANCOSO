using System.Globalization;
using System.Text.Json;
using t.Infrastructure.Time;
using t.Models.Entities;

namespace t.Infrastructure.Localization;

/// <summary>Một thông tin trong dòng nhật ký; Old, New là null khi bản ghi không có giá trị.</summary>
public record AuditChange(string Label, string? Old, string? New);

/// <summary>Đổi JSON trước, sau của nhật ký thành bảng nhãn tiếng Việt để người quản lý đọc được.</summary>
public static class AuditChanges
{
    /// <summary>Cột kỹ thuật, không có ích cho người đọc (đã có người thao tác và thời điểm ở đầu trang).</summary>
    public static readonly HashSet<string> Hidden = new()
    {
        "Id", "Xmin", "RowVersion", "ConcurrencyStamp", "SecurityStamp", "NormalizedEmail", "NormalizedUserName", "NormalizedName",
        "CreatedAt", "CreatedBy", "UpdatedAt", "UpdatedBy", "DeletedAt", "DeletedBy", "PhoneNumberConfirmed", "TwoFactorEnabled",
        "LockoutEnabled", "RawModelJson", "AiTriageJson",
        // Cột của phiên bản cũ, còn trong nhật ký đã ghi.
        "Slug", "ThumbnailUrl", "ImageUrl", "AvatarUrl", "Icon", "Currency", "SortOrder", "RegionId", "ManagerId", "Provider"
    };

    /// <summary>Cột giữ mã của bảng khác; trang nhật ký đổi mã thành tên khi tìm được.</summary>
    public static readonly HashSet<string> UserKeys = new()
        { "UserId", "AssignedToId", "ReporterId", "ChangedById", "LandlordId", "Reviewer", "CompletedBy" };

    public static readonly Dictionary<string, string> Labels = new()
    {
        // Khu, toà, căn, người ở
        ["Name"] = "Tên", ["Address"] = "Địa chỉ", ["Code"] = "Mã", ["ProjectId"] = "Khu", ["BuildingId"] = "Toà", ["ApartmentId"] = "Căn hộ",
        ["UnitCode"] = "Mã căn", ["FloorNumber"] = "Tầng", ["Floor"] = "Tầng", ["Area"] = "Diện tích (m²)", ["Bedrooms"] = "Phòng ngủ",
        ["Condition"] = "Tình trạng căn", ["DefaultBillingDay"] = "Ngày chốt kỳ", ["DefaultLateFeeAfterDays"] = "Ân hạn (ngày)",
        ["DefaultLateFeePercent"] = "Phí trễ (%)", ["UserId"] = "Người dùng", ["Role"] = "Vai trò trong căn", ["RoleId"] = "Vai trò",
        ["IsPrimary"] = "Đại diện căn", ["MoveInDate"] = "Ngày vào ở", ["MoveOutDate"] = "Ngày chuyển đi", ["ConfirmedAt"] = "Xác nhận lúc",
        ["IsDeleted"] = "Đã xoá", ["Status"] = "Trạng thái", ["Note"] = "Ghi chú", ["Description"] = "Mô tả",
        // Hợp đồng
        ["ResidentId"] = "Mã lần cư trú", ["LandlordId"] = "Chủ căn cho thuê", ["Number"] = "Số hợp đồng", ["StartDate"] = "Bắt đầu", ["EndDate"] = "Kết thúc",
        ["MonthlyRent"] = "Tiền thuê mỗi tháng (đ)", ["EndedOn"] = "Chấm dứt ngày", ["EndReason"] = "Lý do chấm dứt", ["ScanPath"] = "Bản quét",
        // Tài khoản
        ["FullName"] = "Họ tên", ["Email"] = "Email", ["UserName"] = "Tên đăng nhập", ["PhoneNumber"] = "Số điện thoại", ["IdNumber"] = "Số giấy tờ",
        ["PasswordHash"] = "Mật khẩu", ["EmailConfirmed"] = "Đã xác nhận email", ["LockoutEnd"] = "Khoá đến", ["AccessFailedCount"] = "Số lần nhập sai",
        ["PermissionId"] = "Mã quyền", ["DisplayName"] = "Tên hiển thị", ["Module"] = "Phân hệ",
        // Hoá đơn, thanh toán, dịch vụ
        ["InvoiceId"] = "Mã bản ghi hoá đơn", ["InvoiceNumber"] = "Số hoá đơn", ["Kind"] = "Loại hoá đơn", ["BillingMonth"] = "Kỳ", ["IssueDate"] = "Ngày lập",
        ["DueDate"] = "Hạn thanh toán", ["SubTotal"] = "Tiền phí (đ)", ["LateFee"] = "Phí trễ (đ)", ["Total"] = "Tổng cộng (đ)", ["AmountPaid"] = "Đã thu (đ)",
        ["Balance"] = "Còn nợ (đ)", ["ReminderSentTo"] = "Đã gửi thư nhắc tới", ["UtilityTypeId"] = "Dịch vụ", ["Quantity"] = "Số lượng", ["UnitPrice"] = "Đơn giá (đ)", ["LineTotal"] = "Thành tiền (đ)",
        ["PaymentNumber"] = "Số thanh toán", ["Amount"] = "Số tiền (đ)", ["Method"] = "Hình thức", ["PaidAt"] = "Thanh toán lúc",
        ["TransactionRef"] = "Mã giao dịch", ["RefundedAmount"] = "Đã hoàn (đ)", ["RefundedAt"] = "Hoàn lúc", ["Unit"] = "Đơn vị", ["DefaultRate"] = "Đơn giá (đ)",
        ["PreviousReading"] = "Chỉ số cũ", ["CurrentReading"] = "Chỉ số mới", ["ReadAt"] = "Ghi số lúc",
        // Sự cố
        ["RequestNumber"] = "Mã yêu cầu", ["Title"] = "Tiêu đề", ["Category"] = "Loại sự cố", ["Priority"] = "Mức ưu tiên", ["Location"] = "Vị trí",
        ["CommonBuildingId"] = "Khu vực chung của toà", ["ReporterId"] = "Người báo", ["AssignedToId"] = "Người phụ trách", ["ReportedAt"] = "Báo lúc",
        ["DueAt"] = "Hạn xử lý", ["ActualCost"] = "Chi phí (đ)", ["ChargeToTenant"] = "Thu phí của căn", ["ResolutionNote"] = "Kết quả xử lý",
        ["Rating"] = "Đánh giá (sao)", ["RatingComment"] = "Nhận xét", ["IncidentRootId"] = "Gộp vào yêu cầu số", ["AiPending"] = "Chờ AI phân loại",
        ["MaintenanceRequestId"] = "Mã bản ghi yêu cầu", ["ToStatus"] = "Trạng thái mới", ["ChangedAt"] = "Lúc", ["ChangedById"] = "Người thực hiện", ["Event"] = "Sự kiện",
        ["Url"] = "Tệp ảnh", ["Stage"] = "Giai đoạn ảnh", ["UploadedAt"] = "Tải lên lúc", ["Timestamp"] = "Lúc",
        ["ResponseMinutes"] = "Tiếp nhận trong (phút)", ["ResolveMinutes"] = "Xong trong (phút)",
        ["Available"] = "Tự nhận việc", ["StartMinute"] = "Bắt đầu ca", ["EndMinute"] = "Kết thúc ca", ["MaxActive"] = "Số việc tối đa",
        // AI, lịch kiểm tra
        ["Detail"] = "Diễn giải", ["ModelName"] = "Mô hình AI", ["ModelCategory"] = "Loại do AI chọn", ["ModelPriority"] = "Mức do AI chọn",
        ["BeforeCategory"] = "Loại trước đó", ["BeforePriority"] = "Mức trước đó", ["FinalCategory"] = "Loại áp dụng", ["FinalPriority"] = "Mức áp dụng",
        ["Dangerous"] = "Nguy hiểm", ["Handler"] = "Nhóm xử lý", ["Question"] = "Câu hỏi lại", ["LatencyMs"] = "Thời gian AI trả lời (ms)", ["Approved"] = "Đã duyệt",
        ["Reviewer"] = "Người duyệt", ["ReviewedAt"] = "Duyệt lúc", ["ReviewCategory"] = "Loại đã duyệt", ["ReviewPriority"] = "Mức đã duyệt",
        ["TrainingText"] = "Mô tả đã che", ["TrainingSummary"] = "Tóm tắt mẫu", ["Scheduled"] = "Ngày kiểm tra", ["CompletedAt"] = "Hoàn thành lúc",
        ["CompletedBy"] = "Người hoàn thành", ["Result"] = "Kết quả",
        // Cột của phiên bản cũ, còn trong nhật ký đã ghi
        ["Phone"] = "Số điện thoại", ["Bathrooms"] = "Phòng tắm", ["HouseDirection"] = "Hướng nhà", ["FloorId"] = "Mã tầng", ["FloorCount"] = "Số tầng",
        ["Label"] = "Tên tầng", ["Occupancy"] = "Tình trạng ở", ["ManagementFeePerM2"] = "Phí quản lý mỗi m² (đ)", ["ShortDescription"] = "Giới thiệu",
        ["LastLoginAt"] = "Đăng nhập gần nhất", ["Discount"] = "Giảm trừ (đ)", ["Tax"] = "Thuế (đ)", ["IsRecurring"] = "Hoá đơn hằng tháng",
        ["AcknowledgedAt"] = "Tiếp nhận lúc", ["ResolvedAt"] = "Xử lý xong lúc", ["ClosedAt"] = "Đóng lúc", ["EstimatedCost"] = "Chi phí dự kiến (đ)",
        ["PhotoUrls"] = "Ảnh", ["FromStatus"] = "Trạng thái cũ", ["IsActive"] = "Đang dùng", ["Billed"] = "Đã tính tiền", ["Consumption"] = "Đã dùng",
        ["Rate"] = "Đơn giá (đ)", ["BillingMode"] = "Cách tính"
    };

    /// <summary>Dòng hiện theo thứ tự khai báo nhãn ở trên; cột không có nhãn xuống cuối.</summary>
    private static readonly Dictionary<string, int> Order = Labels.Keys.Select((k, i) => (k, i)).ToDictionary(x => x.k, x => x.i);

    private static readonly CultureInfo Vi = CultureInfo.GetCultureInfo("vi-VN");

    /// <param name="nameOf">Đổi mã (tên cột, giá trị) thành tên hiển thị; trả null thì in nguyên mã.</param>
    public static List<AuditChange> Read(AuditLog log, Func<string, string, string?> nameOf)
    {
        var before = Parse(log.OldValues);
        var after = Parse(log.NewValues);
        var type = typeof(AuditLog).Assembly.GetType($"{typeof(AuditLog).Namespace}.{log.EntityName}");
        return before.Keys.Union(after.Keys)
            .Where(k => !Hidden.Contains(k) && !(k == "IsDeleted" && log.Action == AuditAction.Create))
            .OrderBy(k => Order.GetValueOrDefault(k, int.MaxValue))
            .Select(k => new AuditChange(Labels.GetValueOrDefault(k, k), Show(k, before), Show(k, after)))
            .Where(c => c.Old != null || c.New != null)
            .ToList();

        string? Show(string key, Dictionary<string, JsonElement> values) =>
            values.TryGetValue(key, out var v) ? Format(type, key, v, nameOf) : null;
    }

    public static Dictionary<string, JsonElement> Parse(string? json) =>
        string.IsNullOrEmpty(json) ? new() : JsonSerializer.Deserialize<Dictionary<string, JsonElement>>(json) ?? new();

    private static string? Format(Type? entity, string key, JsonElement v, Func<string, string, string?> nameOf)
    {
        if (v.ValueKind == JsonValueKind.Null) return null;
        if (v.ValueKind is JsonValueKind.True or JsonValueKind.False) return v.GetBoolean() ? "Có" : "Không";
        if (v.ValueKind == JsonValueKind.String)
        {
            var s = v.GetString()!;
            if (s.Length == 0) return null;
            if (key.EndsWith("Id") || UserKeys.Contains(key)) return nameOf(key, s) ?? s;
            if (s.Length >= 10 && s[4] == '-' && DateTimeOffset.TryParse(s, CultureInfo.InvariantCulture, DateTimeStyles.AssumeUniversal, out var at))
                return at.TimeOfDay == TimeSpan.Zero ? at.ToString("dd/MM/yyyy") : VnTime.FromUtc(at.UtcDateTime).ToString("HH:mm dd/MM/yyyy");
            return s;
        }
        if (v.ValueKind != JsonValueKind.Number) return v.ToString();
        if (key.EndsWith("Id")) return nameOf(key, v.ToString()) ?? v.ToString();

        var type = entity?.GetProperty(key)?.PropertyType;
        type = type == null ? null : Nullable.GetUnderlyingType(type) ?? type;
        if (type is { IsEnum: true } && v.TryGetInt32(out var code)) return EnumVi(Enum.ToObject(type, code));
        var number = v.GetDecimal();
        return key switch
        {
            "BillingMonth" => $"{(int)number % 100:00}/{(int)number / 100}",
            "StartMinute" or "EndMinute" => $"{(int)number / 60:00}:{(int)number % 60:00}",
            _ => number.ToString("#,0.##", Vi)
        };
    }

    private static string EnumVi(object value) => value switch
    {
        BuildingStatus x => x.Vi(), ApartmentCondition x => x.Vi(), ResidentRole x => x.Vi(),
        InvoiceStatus x => x.Vi(), InvoiceKind x => x.Vi(), BillingMethod x => x.Vi(), PaymentStatus x => x.Vi(), PaymentMethod x => x.Vi(),
        MaintenanceCategory x => x.Vi(), MaintenancePriority x => x.Vi(), MaintenanceStatus x => x.Vi(), MaintenanceEvent x => x.Vi(),
        MaintenancePhotoStage x => x == MaintenancePhotoStage.Report ? "Lúc báo" : "Sau khi sửa",
        _ => value.ToString()!
    };
}
