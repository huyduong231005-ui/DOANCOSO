using Microsoft.EntityFrameworkCore;
using t.Data;
using t.Infrastructure.Time;
using t.Models.Entities;

namespace t.Infrastructure.Email;

/// <summary>Sends reminders to the apartment representative: invoice due in 3 days, overdue invoices.</summary>
public class NotificationReminderService : BackgroundService
{
    private readonly IServiceProvider _services;
    private readonly ILogger<NotificationReminderService> _log;
    private static readonly TimeSpan TickInterval = TimeSpan.FromHours(12);
    /// <summary>Tên thông tin trong nhật ký hoá đơn đánh dấu đã gửi thư nhắc.</summary>
    private const string SentKey = "ReminderSentTo";

    public NotificationReminderService(IServiceProvider services, ILogger<NotificationReminderService> log)
    {
        _services = services;
        _log = log;
    }

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        _log.LogInformation("Notification reminder service started.");
        while (!stoppingToken.IsCancellationRequested)
        {
            try
            {
                using var scope = _services.CreateScope();
                var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
                var sender = scope.ServiceProvider.GetRequiredService<IEmailSender>();
                // Lượt nào cũng chạy: thư đã gửi trong ngày được bỏ qua, thư lỗi được gửi lại.
                await RunOnceAsync(db, sender, stoppingToken, _log);
            }
            catch (Exception ex)
            {
                _log.LogError(ex, "Reminder tick failed.");
            }

            try { await Task.Delay(TickInterval, stoppingToken); }
            catch (OperationCanceledException) { break; }
        }
    }

    /// <summary>
    /// Gửi các thư nhắc của hôm nay. Mỗi thư gửi xong ghi ngay một dòng nhật ký của hoá đơn để không gửi trùng khi chạy
    /// lại hoặc khởi động lại; một hộp thư lỗi không chặn những người sau.
    /// </summary>
    public static async Task RunOnceAsync(AppDbContext db, IEmailSender sender, CancellationToken ct, ILogger? log = null)
    {
        var now = VnTime.Today;
        var dueWithin = now.AddDays(3);

        // Nhắc một lần, đúng 3 ngày trước hạn (trước đây nhắc mỗi ngày trong 4 ngày liền).
        // ponytail: máy chủ tắt đúng ngày đó thì bỏ lỡ lần nhắc; cần chắc thì xét cả các ngày sau, dựa vào nhật ký đã gửi.
        var dueSoon = await db.Invoices
            .Include(i => i.Apartment).ThenInclude(a => a.Residents)
            .Include(i => i.MaintenanceRequest)
            .Where(i => (i.Status == InvoiceStatus.Issued || i.Status == InvoiceStatus.PartiallyPaid)
                        && i.Balance > 0 && i.DueDate == dueWithin)
            .ToListAsync(ct);
        var overdue = await db.Invoices
            .Include(i => i.Apartment).ThenInclude(a => a.Residents)
            .Include(i => i.MaintenanceRequest)
            .Where(i => (i.Status == InvoiceStatus.Issued || i.Status == InvoiceStatus.PartiallyPaid || i.Status == InvoiceStatus.Overdue)
                        && i.Balance > 0 && i.DueDate < now)
            .ToListAsync(ct);

        var todayUtc = VnTime.ToUtc(now);
        var sentToday = (await db.AuditLogs
            .Where(l => l.EntityName == nameof(Invoice) && l.Timestamp >= todayUtc && l.NewValues != null && l.NewValues.Contains(SentKey))
            .Select(l => l.EntityKey).ToListAsync(ct)).ToHashSet();

        foreach (var i in dueSoon.Concat(overdue))
        {
            var daysLate = (int)(now - i.DueDate).TotalDays;
            // Nhắc ngày đầu quá hạn rồi mỗi tuần một lần, không gửi mỗi ngày.
            if (daysLate > 1 && daysLate % 7 != 0) continue;
            if (sentToday.Contains(i.Id.ToString())) continue;
            // Người đại diện, nếu hoá đơn thuộc thời gian họ ở; không thì người khác trong căn đã ở từ lúc đó
            // và đã xác nhận thư mời (email chưa xác nhận có thể do gõ nhầm, BR-CD-02).
            // Nợ của người đã chuyển đi không nhắc người mới: ban quản lý xử lý ở trang Công nợ.
            var to = i.Apartment.Residents.Where(r => r.IsActive && r.Covers(i) && !string.IsNullOrEmpty(r.User.Email) && (r.IsPrimary || r.ConfirmedAt != null))
                .OrderByDescending(r => r.IsPrimary).ThenBy(r => r.Role).FirstOrDefault()?.User;
            if (to?.Email == null) continue;

            try
            {
                if (daysLate < 0)
                    await sender.SendAsync(to.Email, $"[Luxe Haven] Hoá đơn {i.InvoiceNumber} sắp đến hạn ({i.DueDate:dd/MM})",
                        BuildDueSoonHtml(i, to.FullName), ct);
                else
                    await sender.SendAsync(to.Email, $"[Luxe Haven] Hoá đơn {i.InvoiceNumber} đã trễ {daysLate} ngày",
                        BuildOverdueHtml(i, to.FullName, daysLate), ct);
            }
            catch (Exception ex) when (!ct.IsCancellationRequested)
            {
                log?.LogWarning(ex, "Could not send reminder for invoice {InvoiceNumber}", i.InvoiceNumber);
                continue;
            }
            db.AuditLogs.Add(new AuditLog
            {
                EntityName = nameof(Invoice), EntityKey = i.Id.ToString(), Action = AuditAction.Update,
                NewValues = System.Text.Json.JsonSerializer.Serialize(new Dictionary<string, string> { [SentKey] = to.Email })
            });
            // Thư đã đi thì phải ghi lại, kể cả khi ứng dụng đang tắt.
            await db.SaveChangesAsync(CancellationToken.None);
        }
    }

    private static string E(string? s) => System.Net.WebUtility.HtmlEncode(s ?? "");

    // Họ tên do cư dân tự sửa trên hồ sơ: mã hoá trước khi chèn vào HTML của thư.
    private static string BuildDueSoonHtml(Invoice i, string name) => $@"
<p>Xin chào {E(name)},</p>
<p>Hoá đơn <strong>{i.InvoiceNumber}</strong> của căn <strong>{E(i.Apartment.UnitCode)}</strong> đến hạn ngày <strong>{i.DueDate:dd/MM/yyyy}</strong>.</p>
<p>Số tiền cần thanh toán: <strong>{i.Balance:N0} đ</strong>.</p>
<p>Vui lòng đăng nhập cổng cư dân để xem chi tiết và thanh toán.</p>
<p>— Ban quản lý Luxe Haven</p>";

    private static string BuildOverdueHtml(Invoice i, string name, int daysLate) => $@"
<p>Xin chào {E(name)},</p>
<p>Hoá đơn <strong>{i.InvoiceNumber}</strong> của căn <strong>{E(i.Apartment.UnitCode)}</strong> đã quá hạn <strong>{daysLate} ngày</strong>.</p>
<p>Số tiền chưa thanh toán: <strong>{i.Balance:N0} đ</strong>.</p>
<p>Đề nghị quý cư dân thanh toán sớm để tránh phát sinh phí trễ hạn.</p>
<p>— Ban quản lý Luxe Haven</p>";
}
