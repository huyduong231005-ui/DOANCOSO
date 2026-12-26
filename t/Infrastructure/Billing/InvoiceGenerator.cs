using Microsoft.EntityFrameworkCore;
using t.Data;
using t.Infrastructure.Time;
using t.Models.Entities;

namespace t.Infrastructure.Billing;

public record InvoiceResult(bool Success, string Message, int? InvoiceId = null);

public class InvoiceGenerator
{
    /// <summary>Số ngày cư dân có để thanh toán kể từ ngày lập hoá đơn.</summary>
    public const int PaymentTermDays = 7;

    private readonly AppDbContext _db;
    private readonly ILogger<InvoiceGenerator> _log;

    public InvoiceGenerator(AppDbContext db, ILogger<InvoiceGenerator> log)
    {
        _db = db;
        _log = log;
    }

    public static int ToBillingMonth(DateTime d) => d.Year * 100 + d.Month;

    /// <summary>
    /// Hoá đơn phí tháng của một căn, mỗi loại dịch vụ một dòng: phí quản lý (số lượng = diện tích),
    /// điện/nước (số lượng = lượng dùng theo chỉ số kỳ này) và dịch vụ căn đăng ký (số lượng = số đăng ký).
    /// Đơn giá lấy từ bảng LoaiDichVu và chốt vào dòng.
    /// </summary>
    public async Task<InvoiceResult> GenerateMonthlyInvoiceAsync(int apartmentId, DateTime forDate, CancellationToken ct = default, int? servicePeriod = null)
    {
        var billingMonth = servicePeriod ?? ToBillingMonth(forDate);
        if (!BillingRules.IsPeriod(billingMonth)) return new(false, "Kỳ dịch vụ không hợp lệ.");
        var apt = await _db.Apartments
            .Include(a => a.UtilityReadings.Where(r => r.BillingMonth == billingMonth)).ThenInclude(r => r.UtilityType)
            .Include(a => a.RecurringCharges)
            .FirstOrDefaultAsync(a => a.Id == apartmentId, ct);
        if (apt == null) return new(false, "Không tìm thấy căn hộ.");
        if (apt.Condition == ApartmentCondition.NotHandedOver) return new(false, $"Căn {apt.UnitCode} chưa bàn giao, chưa thu phí.");

        // ponytail: kiểm tra-rồi-ghi; hai lần phát hành đồng thời bị chỉ mục UX_HoaDon_PhiThang_MoiKy chặn lần sau.
        var existing = await _db.Invoices.AnyAsync(UtilityReading.BillingInvoice(apartmentId, billingMonth), ct);
        if (existing) return new(false, $"Căn {apt.UnitCode} đã có hoá đơn tháng {billingMonth % 100:00}/{billingMonth / 100}.");

        // Lập khi chưa có chỉ số thì hoá đơn thiếu tiền nước, điện và kỳ đó bị khoá không nhập chỉ số được nữa.
        if (await AwaitingReadings(billingMonth).AnyAsync(a => a.Id == apartmentId, ct))
            return new(false, $"Căn {apt.UnitCode} chưa có chỉ số đồng hồ kỳ {billingMonth % 100:00}/{billingMonth / 100}. "
                + "Ghi chỉ số rồi lập hoá đơn; đồng hồ hỏng thì ghi chỉ số mới bằng chỉ số cũ.");

        // Hạn = ngày lập + 7: lập đúng ngày lập phí thì bằng ngày đó + 7; lập muộn (bù kỳ, lập tay)
        // vẫn đủ 7 ngày, không sinh ra đã quá hạn rồi bị tính phí trễ.
        var dueDate = forDate.Date.AddDays(PaymentTermDays);

        var items = new List<InvoiceItem>();
        var invalidLine = false;
        void Add(UtilityType type, decimal qty)
        {
            if (qty > 0 && !BillingRules.ValidLine(qty, type.DefaultRate))
            {
                invalidLine = true;
                return;
            }
            if (qty > 0)
                items.Add(new InvoiceItem
                {
                    UtilityTypeId = type.Id, UtilityType = type, Quantity = qty, UnitPrice = type.DefaultRate,
                    LineTotal = BillingRules.RoundDong(qty * type.DefaultRate)
                });
        }

        foreach (var type in await _db.UtilityTypes.Where(t => t.Method == BillingMethod.ByArea).ToListAsync(ct))
            Add(type, (decimal)apt.Area);
        foreach (var r in apt.UtilityReadings.Where(r => r.BillingMonth == billingMonth).OrderBy(r => r.UtilityTypeId))
            Add(r.UtilityType, r.Consumption);
        foreach (var c in apt.RecurringCharges.OrderBy(c => c.UtilityTypeId))
            Add(c.UtilityType, c.Quantity);

        if (invalidLine || !ValidItems(items)) return new(false, $"Căn {apt.UnitCode} không có khoản phí hợp lệ trong kỳ.");

        var subTotal = items.Sum(x => x.LineTotal);
        var invoice = new Invoice
        {
            InvoiceNumber = await BillingNumberGenerator.NextInvoiceNumberAsync(_db, billingMonth, ct),
            ApartmentId = apt.Id,
            Kind = InvoiceKind.Monthly,
            BillingMonth = billingMonth,
            IssueDate = forDate,
            DueDate = dueDate,
            SubTotal = subTotal,
            Total = subTotal,
            Balance = subTotal,
            Status = InvoiceStatus.Issued,
            Items = items
        };
        _db.Invoices.Add(invoice);
        if (!await BillingRules.SaveNumberedAsync(_db, "IX_HoaDon_SoHoaDon",
            async () => { invoice.InvoiceNumber = await BillingNumberGenerator.NextInvoiceNumberAsync(_db, billingMonth, ct); }, ct))
            return new(false, "Hoá đơn vừa được lập hoặc số chứng từ bị trùng. Vui lòng tải lại để kiểm tra.");

        _log.LogInformation("Generated invoice {Number} for apartment {ApartmentId} ({Total} VND)", invoice.InvoiceNumber, apt.Id, subTotal);
        return new(true, $"Đã tạo hoá đơn {invoice.InvoiceNumber} ({subTotal:N0} đ).", invoice.Id);
    }

    /// <summary>
    /// Căn chưa lập được phí tháng của kỳ vì thiếu chỉ số: đồng hồ đã có chỉ số ở kỳ trước nhưng kỳ này chưa ghi.
    /// Căn chưa từng ghi chỉ số (căn trống, dịch vụ không thu theo đồng hồ) không bị chặn.
    /// </summary>
    public IQueryable<Apartment> AwaitingReadings(int period) =>
        _db.Apartments.Where(a => a.Condition != ApartmentCondition.NotHandedOver
            && !a.Invoices.Any(i => i.BillingMonth == period && i.Kind == InvoiceKind.Monthly && i.Status != InvoiceStatus.Cancelled)
            && a.UtilityReadings.Any(r => r.BillingMonth < period && r.UtilityType.Method == BillingMethod.ByMeter
                && !a.UtilityReadings.Any(x => x.UtilityTypeId == r.UtilityTypeId && x.BillingMonth == period)));

    /// <summary>Phát hành phí tháng cho mọi căn đã bàn giao của một toà. Trả về số hoá đơn tạo được.</summary>
    public async Task<int> GenerateForBuildingAsync(int buildingId, DateTime forDate, CancellationToken ct = default, int? servicePeriod = null)
    {
        var ids = await _db.Apartments
            .Where(a => a.BuildingId == buildingId && a.Condition != ApartmentCondition.NotHandedOver)
            .Select(a => a.Id)
            .ToListAsync(ct);
        var generated = 0;
        foreach (var id in ids)
        {
            // Một căn lỗi không được chặn cả toà; bỏ entity lỗi khỏi context rồi làm căn tiếp theo.
            try
            {
                if ((await GenerateMonthlyInvoiceAsync(id, forDate, ct, servicePeriod)).Success) generated++;
            }
            catch (DbUpdateException ex)
            {
                _log.LogError(ex, "Monthly invoice failed for apartment {ApartmentId}", id);
                _db.ChangeTracker.Clear();
            }
        }
        return generated;
    }

    /// <summary>Hoá đơn phát sinh (sửa chữa, khoản khác): mỗi dòng là một loại dịch vụ, cùng loại thì cộng số lượng.</summary>
    public async Task<InvoiceResult> GenerateOneOffInvoiceAsync(int apartmentId, string title, IReadOnlyList<(int utilityTypeId, decimal qty, decimal unitPrice)> lines, DateTime dueDate, string? note = null, int? maintenanceRequestId = null, CancellationToken ct = default, int? servicePeriod = null)
    {
        if (!await _db.Apartments.AnyAsync(a => a.Id == apartmentId, ct)) return new(false, "Không tìm thấy căn hộ.");
        if (maintenanceRequestId != null)
        {
            var existing = await _db.Invoices
                .Where(i => i.MaintenanceRequestId == maintenanceRequestId && i.Status != InvoiceStatus.Cancelled)
                .Select(i => i.InvoiceNumber).FirstOrDefaultAsync(ct);
            if (existing != null) return new(false, $"yêu cầu này đã có hoá đơn sửa chữa {existing}");
        }
        if (lines == null || lines.Count == 0) return new(false, "Hoá đơn phải có ít nhất một dòng.");
        var typeIds = lines.Select(l => l.utilityTypeId).Distinct().ToList();
        if (await _db.UtilityTypes.CountAsync(t => typeIds.Contains(t.Id), ct) != typeIds.Count)
            return new(false, "Có dòng chọn loại dịch vụ không tồn tại.");

        var now = VnTime.Now;
        var period = servicePeriod ?? ToBillingMonth(now);
        if (!BillingRules.IsPeriod(period)) return new(false, "Kỳ dịch vụ không hợp lệ.");
        if (dueDate.Date < now.Date) return new(false, "Hạn thanh toán đã qua.");
        if (lines.Any(l => !BillingRules.ValidLine(l.qty, l.unitPrice)))
            return new(false, "Số lượng cần tối đa hai chữ số thập phân và đơn giá phải là số đồng nguyên.");
        var items = MergeLines(lines);
        if (!ValidItems(items)) return new(false, "Tổng tiền hoặc số lượng vượt giới hạn hoặc bằng 0.");
        var subTotal = items.Sum(x => x.LineTotal);
        var invoice = new Invoice
        {
            InvoiceNumber = await BillingNumberGenerator.NextOneOffInvoiceNumberAsync(_db, ct),
            ApartmentId = apartmentId,
            Kind = InvoiceKind.OneOff,
            BillingMonth = period,
            IssueDate = now,
            DueDate = dueDate,
            SubTotal = subTotal,
            Total = subTotal,
            Balance = subTotal,
            Status = InvoiceStatus.Issued,
            Note = note,
            MaintenanceRequestId = maintenanceRequestId,
            Items = items
        };
        _db.Invoices.Add(invoice);
        if (!await BillingRules.SaveNumberedAsync(_db, "IX_HoaDon_SoHoaDon",
            async () => { invoice.InvoiceNumber = await BillingNumberGenerator.NextOneOffInvoiceNumberAsync(_db, ct); }, ct))
            return new(false, "Hoá đơn vừa được lập hoặc số chứng từ bị trùng. Vui lòng tải lại để kiểm tra.");
        _log.LogInformation("Generated OneOff invoice {Number} for apartment {ApartmentId} ({Total} VND, '{Title}')", invoice.InvoiceNumber, apartmentId, subTotal, title);
        return new(true, $"Đã tạo hoá đơn {invoice.InvoiceNumber} ({subTotal:N0} đ).", invoice.Id);
    }

    /// <summary>
    /// Gộp các dòng nhập tay thành dòng hoá đơn: mỗi loại dịch vụ một dòng (khoá chính của bảng chi tiết).
    /// Cùng loại thì cộng số lượng nếu cùng đơn giá; khác đơn giá thì gộp thành số lượng 1 với đơn giá = tổng tiền.
    /// </summary>
    public static List<InvoiceItem> MergeLines(IEnumerable<(int utilityTypeId, decimal qty, decimal unitPrice)> lines) =>
        lines.GroupBy(l => l.utilityTypeId).Select(g =>
        {
            var sameRate = g.Select(l => l.unitPrice).Distinct().Count() == 1;
            var qty = sameRate ? g.Sum(l => l.qty) : 1m;
            var price = sameRate ? g.First().unitPrice : g.Sum(l => BillingRules.RoundDong(l.qty * l.unitPrice));
            return new InvoiceItem { UtilityTypeId = g.Key, Quantity = qty, UnitPrice = price, LineTotal = BillingRules.RoundDong(qty * price) };
        }).ToList();

    public static bool ValidItems(IReadOnlyList<InvoiceItem> items) =>
        items.Count > 0 && items.All(x => BillingRules.ValidLine(x.Quantity, x.UnitPrice))
        && items.Sum(x => x.LineTotal) is > 0 and <= BillingRules.MaxMoney;

    public async Task<int> GenerateForBillingDayAsync(DateTime asOf, CancellationToken ct = default)
    {
        // "<=" chứ không "==": máy chủ tắt đúng ngày chốt thì lần chạy sau trong tháng vẫn bù được kỳ đó.
        // Chạy lại không sinh trùng vì GenerateMonthlyInvoiceAsync bỏ qua căn đã có hoá đơn kỳ này.
        // ponytail: tắt suốt phần còn lại của tháng thì kỳ đó vẫn lỡ; cần thì bù thêm tháng trước khi sang tháng mới.
        var buildingIds = await _db.Buildings
            .Where(b => b.DefaultBillingDay <= asOf.Day && b.Status == BuildingStatus.Active)
            .Select(b => b.Id)
            .ToListAsync(ct);

        var generated = 0;
        foreach (var id in buildingIds)
            generated += await GenerateForBuildingAsync(id, asOf, ct);
        _log.LogInformation("Auto-generated {Count} invoices for billing day {Day}", generated, asOf.Day);
        return generated;
    }

    /// <summary>
    /// Sửa cả lô hoá đơn rồi lưu một lần. Có người thu tiền, sửa hoá đơn trong lúc đó thì cả lô bị từ chối:
    /// bỏ dữ liệu cũ, đọc lại và tính lại trên số nợ mới, để một hoá đơn không chặn các hoá đơn khác.
    /// </summary>
    private async Task<int> SaveBatchAsync(Func<Task<int>> change, CancellationToken ct)
    {
        // ponytail: thử tối đa 3 lần rồi để lượt nền kế tiếp làm lại; bận hơn thế thì tách lưu từng hoá đơn.
        for (var attempt = 1; ; attempt++)
        {
            var count = await change();
            try
            {
                if (count > 0) await _db.SaveChangesAsync(ct);
                return count;
            }
            catch (DbUpdateConcurrencyException) when (attempt < 3)
            {
                _log.LogWarning("Invoices changed while billing was running, retrying (attempt {Attempt})", attempt);
                _db.ChangeTracker.Clear();
            }
        }
    }

    public async Task<int> ApplyLateFeesAsync(DateTime asOf, CancellationToken ct = default)
    {
        var applied = await SaveBatchAsync(() => AddLateFeesAsync(asOf, ct), ct);
        _log.LogInformation("Applied late fee to {Count} invoices", applied);
        return applied;
    }

    private async Task<int> AddLateFeesAsync(DateTime asOf, CancellationToken ct)
    {
        var due = await _db.Invoices
            .Include(i => i.Apartment).ThenInclude(a => a.Building)
            .Include(i => i.Payments.Where(p => p.Status == PaymentStatus.Pending || p.RefundedAt != null))
            .Where(i => (i.Status == InvoiceStatus.Issued || i.Status == InvoiceStatus.PartiallyPaid || i.Status == InvoiceStatus.Overdue)
                        && i.Balance > 0
                        && i.DueDate < asOf
                        && i.LateFee == 0)
            .ToListAsync(ct);

        var applied = 0;
        foreach (var inv in due)
        {
            var building = inv.Apartment.Building;
            // Ban quản lý hoàn tiền sau hạn thì khoản nợ mới có từ ngày hoàn: tính ngày trễ từ đó, không phạt người đã trả đúng hạn.
            var refundedAt = inv.Payments.Max(p => p.RefundedAt);
            var owedFrom = refundedAt.HasValue && VnTime.FromUtc(refundedAt.Value).Date > inv.DueDate.Date
                ? VnTime.FromUtc(refundedAt.Value).Date : inv.DueDate;
            if (asOf <= owedFrom || (asOf - owedFrom).TotalDays < building.DefaultLateFeeAfterDays) continue;
            // Cư dân đã gửi thanh toán trước ngày bắt đầu tính phí trễ mà quản lý chưa duyệt: chưa phạt.
            // Lần chạy sau sẽ xét lại: được duyệt đủ thì hết nợ, bị từ chối thì cộng phí như thường.
            var firstFeeDay = owedFrom.Date.AddDays(Math.Max(building.DefaultLateFeeAfterDays, 1));
            // Lọc lại trạng thái: Include có lọc không bỏ các thanh toán context đã theo dõi từ trước.
            if (inv.Payments.Any(p => p.Status == PaymentStatus.Pending && VnTime.FromUtc(p.CreatedAt).Date < firstFeeDay)) continue;

            var fee = BillingRules.RoundDong(inv.Balance * building.DefaultLateFeePercent / 100m);
            // LateFee lives in its own column, not as an InvoiceItem — otherwise EditItems
            // would double-count it (SubTotal already includes the line + Total adds LateFee again).
            if (fee <= 0 || fee > BillingRules.MaxMoney - inv.SubTotal) continue;
            inv.LateFee = fee;
            inv.Total += fee;
            inv.Balance += fee;
            inv.Status = InvoiceStatus.Overdue;
            applied++;
        }
        return applied;
    }

    /// <summary>Hoá đơn còn nợ đã qua hạn thanh toán chuyển sang Quá hạn.</summary>
    public Task<int> MarkOverdueInvoicesAsync(DateTime asOf, CancellationToken ct = default) => SaveBatchAsync(async () =>
    {
        var toMark = await _db.Invoices
            .Where(i => (i.Status == InvoiceStatus.Issued || i.Status == InvoiceStatus.PartiallyPaid)
                        && i.Balance > 0
                        && i.DueDate < asOf)
            .ToListAsync(ct);
        foreach (var inv in toMark) inv.Status = InvoiceStatus.Overdue;
        return toMark.Count;
    }, ct);
}
