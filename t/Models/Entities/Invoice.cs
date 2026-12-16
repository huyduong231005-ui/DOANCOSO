using t.Models.Entities.Common;

namespace t.Models.Entities;

public enum InvoiceStatus
{
    Draft = 0,
    Issued = 1,
    PartiallyPaid = 2,
    Paid = 3,
    Overdue = 4,
    Cancelled = 5,
    Refunded = 6
}

public enum InvoiceKind
{
    Monthly = 0,
    LateFee = 2,
    OneOff = 3
}

public class Invoice : BaseEntity
{
    public string InvoiceNumber { get; set; } = string.Empty;

    public int ApartmentId { get; set; }
    public Apartment Apartment { get; set; } = null!;

    public InvoiceKind Kind { get; set; } = InvoiceKind.Monthly;
    public int BillingMonth { get; set; }

    public DateTime IssueDate { get; set; } = DateTime.UtcNow;
    public DateTime DueDate { get; set; }

    public decimal SubTotal { get; set; }
    public decimal LateFee { get; set; }
    public decimal Total { get; set; }
    public decimal AmountPaid { get; set; }
    public decimal Balance { get; set; }

    public InvoiceStatus Status { get; set; } = InvoiceStatus.Draft;
    public string? Note { get; set; }

    /// <summary>Hoá đơn phí sửa chữa: yêu cầu sự cố sinh ra nó (null với hoá đơn khác).</summary>
    public int? MaintenanceRequestId { get; set; }
    public MaintenanceRequest? MaintenanceRequest { get; set; }

    public ICollection<InvoiceItem> Items { get; set; } = new List<InvoiceItem>();
    public ICollection<Payment> Payments { get; set; } = new List<Payment>();

    /// <summary>Khoá lạc quan: cột hệ thống xmin của PostgreSQL, chặn hai người cùng ghi nhận tiền một hoá đơn.</summary>
    public uint Xmin { get; set; }

    /// <summary>
    /// Tính lại tổng, còn nợ và trạng thái sau khi thu tiền, hoàn tiền hoặc sửa dòng (CSDL cũng tự tính tổng và còn nợ
    /// khi lưu; gán ở đây để kiểm tra ngay). Hoàn tiền đưa hoá đơn về trạng thái còn nợ để thu lại hoặc huỷ, không
    /// để hoá đơn kẹt ở "Đã hoàn". Nháp và Đã huỷ giữ nguyên.
    /// </summary>
    public void RefreshPaymentStatus(DateTime today)
    {
        Total = SubTotal + LateFee;
        Balance = Math.Max(0, Total - AmountPaid);
        if (Status is InvoiceStatus.Draft or InvoiceStatus.Cancelled) return;
        Status = Balance == 0 && Total > 0 ? InvoiceStatus.Paid
            : DueDate.Date < today ? InvoiceStatus.Overdue
            : AmountPaid > 0 ? InvoiceStatus.PartiallyPaid
            : InvoiceStatus.Issued;
    }
}
