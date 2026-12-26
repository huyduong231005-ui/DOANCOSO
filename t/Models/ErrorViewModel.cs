namespace t.Models;

public class ErrorViewModel
{
    public string? RequestId { get; set; }

    /// <summary>Mã HTTP khi trang được gọi cho phản hồi lỗi không có nội dung (404, 400…); null khi có ngoại lệ.</summary>
    public int? StatusCode { get; set; }

    public bool ShowRequestId => !string.IsNullOrEmpty(RequestId);
}
