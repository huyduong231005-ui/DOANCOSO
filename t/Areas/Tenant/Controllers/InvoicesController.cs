using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using t.Areas.Tenant.Models;
using t.Data;
using t.Infrastructure.Billing;
using t.Infrastructure.Localization;
using t.Infrastructure.Pdf;
using t.Models.Entities;

namespace t.Areas.Tenant.Controllers;

public class InvoicesController : TenantBaseController
{
    private readonly InvoicePdfGenerator _pdfGen;
    private readonly t.Infrastructure.Payments.VietQrService _qr;
    public InvoicesController(AppDbContext db, InvoicePdfGenerator pdfGen, t.Infrastructure.Payments.VietQrService qr) : base(db)
    {
        _pdfGen = pdfGen;
        _qr = qr;
    }

    /// <summary>
    /// Ảnh PNG mã VietQR của số còn nợ: cư dân mở hoá đơn ngay trên điện thoại thì không quét được màn hình của
    /// chính máy đó, nên lưu ảnh rồi chọn "quét từ ảnh" trong app ngân hàng.
    /// </summary>
    public async Task<IActionResult> Qr(int id)
    {
        var inv = await Db.Invoices.AsNoTracking()
            .FirstOrDefaultAsync(i => i.Id == id && MyApartmentIds().Contains(i.ApartmentId));
        if (inv == null) return NotFound();
        // Cùng điều kiện với khung "Quét VietQR" ở trang chi tiết.
        var payload = inv.Balance > 0 && inv.Status is not (InvoiceStatus.Draft or InvoiceStatus.Cancelled or InvoiceStatus.Refunded)
            ? _qr.BuildPayload(inv.Balance, t.Infrastructure.Payments.VietQrService.MemoFor(inv.InvoiceNumber))
            : null;
        if (payload == null) return NotFound();
        return File(t.Infrastructure.Payments.VietQrService.Png(payload), "image/png", $"VietQR-{inv.InvoiceNumber}.png");
    }

    public async Task<IActionResult> Pdf(int id)
    {
        var uid = CurrentUserId;
        var inv = await Db.Invoices
            .Include(i => i.Apartment).ThenInclude(a => a.Building).ThenInclude(b => b.Project)
            .Include(i => i.Apartment).ThenInclude(a => a.Residents)
            .Include(i => i.Items)
            .Include(i => i.Payments)
            .AsSplitQuery()
            .FirstOrDefaultAsync(i => i.Id == id && (MyApartmentIds().Contains(i.ApartmentId)));
        if (inv == null) return NotFound();
        if (inv.Status == InvoiceStatus.Draft) return BadRequest("Hoá đơn chưa phát hành.");
        var bytes = await _pdfGen.GenerateAsync(inv, HttpContext.RequestAborted);
        return File(bytes, "application/pdf", $"{inv.InvoiceNumber}.pdf");
    }

    public async Task<IActionResult> Index(string? q, InvoiceStatus? status, int page = 1)
    {
        SetActiveNav("invoices");
        SetBreadcrumb(("Hoá đơn", null));

        const int pageSize = 20;
        var uid = CurrentUserId;
        var query = Db.Invoices.Where(i => (MyApartmentIds().Contains(i.ApartmentId)) && i.Status != InvoiceStatus.Draft);

        if (status.HasValue) query = query.Where(i => i.Status == status.Value);
        if (!string.IsNullOrWhiteSpace(q))
        {
            var keyword = q.Trim();
            query = query.Where(i => i.InvoiceNumber.ToLower().Contains(keyword.ToLower()));
        }

        var total = await query.CountAsync();
        var rows = await query
            .OrderByDescending(i => i.IssueDate)
            .Skip((page - 1) * pageSize).Take(pageSize)
            .Select(i => new TenantInvoiceRow
            {
                Id = i.Id, InvoiceNumber = i.InvoiceNumber,
                Kind = i.Kind, BillingMonth = i.BillingMonth,
                DueDate = i.DueDate, Total = i.Total, Balance = i.Balance, Status = i.Status
            }).ToListAsync();

        ViewBag.Q = q;
        ViewBag.Status = status;
        ViewBag.SumDue = await query
            .Where(i => i.Status == InvoiceStatus.Issued ||
                        i.Status == InvoiceStatus.PartiallyPaid ||
                        i.Status == InvoiceStatus.Overdue)
            .SumAsync(i => i.Balance);
        ViewBag.Pager = new t.Areas.Admin.Models.PageInfo
        {
            Page = page, PageSize = pageSize, TotalCount = total,
            Url = pp => Url.Action(nameof(Index), new { q, status, page = pp }) ?? "#"
        };
        return View(rows);
    }

    public async Task<IActionResult> Details(int id)
    {
        SetActiveNav("invoices");
        var uid = CurrentUserId;
        var inv = await Db.Invoices
            .Include(i => i.Apartment).ThenInclude(a => a.Building).ThenInclude(b => b.Project)
            .Include(i => i.Items)
            .Include(i => i.Payments)
            .AsSplitQuery()
            .FirstOrDefaultAsync(i => i.Id == id && (MyApartmentIds().Contains(i.ApartmentId)) && i.Status != InvoiceStatus.Draft);
        if (inv == null) return NotFound();
        SetBreadcrumb(("Hoá đơn", Url.Action(nameof(Index))), (inv.InvoiceNumber, null));
        return View(inv);
    }

    [HttpPost, ValidateAntiForgeryToken]
    public async Task<IActionResult> SubmitPayment(SubmitPaymentVm input)
    {
        var uid = CurrentUserId;
        var inv = await Db.Invoices
            .Include(i => i.Payments)
            .FirstOrDefaultAsync(i => i.Id == input.InvoiceId && (MyApartmentIds().Contains(i.ApartmentId)));
        if (inv == null) return NotFound();

        if (inv.Status is InvoiceStatus.Cancelled or InvoiceStatus.Paid or InvoiceStatus.Refunded or InvoiceStatus.Draft)
        {
            TempData["Danger"] = $"Hoá đơn ở trạng thái {inv.Status.Vi()} — không nhận thêm thanh toán.";
            return RedirectToAction(nameof(Details), new { id = input.InvoiceId });
        }
        if (input.Amount <= 0 || !BillingRules.WholeDong(input.Amount) || !ModelState.IsValid)
        {
            TempData["Danger"] = input.Amount <= 0 || !BillingRules.WholeDong(input.Amount) ? "Số tiền phải là số đồng nguyên dương."
                : string.Join(" · ", ModelState.Values.SelectMany(v => v.Errors).Select(e => e.ErrorMessage));
            return RedirectToAction(nameof(Details), new { id = input.InvoiceId });
        }

        // A tenant may submit multiple Pending payments only up to the remaining balance.
        var pendingTotal = inv.Payments.Where(p => p.Status == PaymentStatus.Pending).Sum(p => p.Amount);
        if (pendingTotal + input.Amount > inv.Balance)
        {
            TempData["Danger"] = $"Tổng các xác nhận đang chờ duyệt ({pendingTotal:N0}) cộng với số này vượt quá số còn nợ ({inv.Balance:N0}).";
            return RedirectToAction(nameof(Details), new { id = input.InvoiceId });
        }

        var payment = new Payment
        {
            PaymentNumber = await BillingNumberGenerator.NextPaymentNumberAsync(Db),
            InvoiceId = inv.Id,
            Amount = input.Amount,
            Method = input.Method,
            Status = PaymentStatus.Pending,
            TransactionRef = input.TransactionRef,
            Note = input.Note
        };
        Db.Payments.Add(payment);
        // Cùng đọc một số dư: chỉ một yêu cầu được lưu. xmin bảo vệ cả phiếu chờ
        // dù thao tác này chưa làm thay đổi số tiền thực thu.
        Db.Entry(inv).Property(x => x.UpdatedAt).IsModified = true;
        try
        {
            if (!await BillingRules.SaveNumberedAsync(Db, "IX_ThanhToan_SoThanhToan",
                async () => { payment.PaymentNumber = await BillingNumberGenerator.NextPaymentNumberAsync(Db); }))
            {
                TempData["Danger"] = "Chưa lưu được phiếu, vui lòng kiểm tra và gửi lại.";
                return RedirectToAction(nameof(Details), new { id = input.InvoiceId });
            }
        }
        catch (DbUpdateConcurrencyException)
        {
            Db.ChangeTracker.Clear();
            TempData["Danger"] = "Hoá đơn vừa thay đổi. Kiểm tra các khoản chờ duyệt trước khi gửi lại.";
            return RedirectToAction(nameof(Details), new { id = input.InvoiceId });
        }
        TempData["Success"] = "Đã gửi thông tin thanh toán. Ban quản lý sẽ xác nhận.";
        return RedirectToAction(nameof(Details), new { id = input.InvoiceId });
    }
}
