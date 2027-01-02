using System.Collections.Concurrent;
using System.Globalization;
using Microsoft.EntityFrameworkCore;
using Npgsql;
using t.Data;
using t.Models.Entities;

namespace t.Infrastructure.Billing;

public static class BillingRules
{
    // ChiTietHoaDon: numeric(18,2) cho số lượng, numeric(18,0) cho giá và tiền.
    public const decimal MaxMoney = 999_999_999_999_999_999m;
    public static bool WholeDong(decimal amount) =>
        amount >= 0 && amount <= MaxMoney && amount == decimal.Truncate(amount);

    public static decimal RoundDong(decimal value) =>
        decimal.Round(value, 0, MidpointRounding.AwayFromZero);

    public static bool ValidLine(decimal qty, decimal price) =>
        qty is > 0 and <= 9_999_999_999_999_999.99m && decimal.Round(qty, 2) == qty
        && WholeDong(price) && (price == 0 || qty <= MaxMoney / price);

    public static bool TryPeriod(string? text, DateTime issueDate, out int month)
    {
        month = InvoiceGenerator.ToBillingMonth(issueDate);
        if (text == null) return true; // Tác vụ cũ không truyền kỳ: dùng tháng lập.
        if (!DateTime.TryParseExact(text + "-01", "yyyy-MM-dd", CultureInfo.InvariantCulture,
                DateTimeStyles.None, out var serviceDate)) return false;
        month = InvoiceGenerator.ToBillingMonth(serviceDate);
        return IsPeriod(month);
    }
    public static bool IsPeriod(int month) => month is >= 100001 and <= 999912 && month % 100 is >= 1 and <= 12;

    public static bool PaymentGuard(DbUpdateException ex) =>
        ex.GetBaseException() is PostgresException pg &&
        ((pg.SqlState == "P0001" && pg.Where?.Contains("fn_kiem_tra_tong_thanh_toan", StringComparison.Ordinal) == true)
        || (pg.SqlState == PostgresErrorCodes.CheckViolation && pg.ConstraintName == "CK_HoaDon_DaThu"));

    // Mỗi loại số một hàng chờ trong bộ nhớ: người chờ chưa mở kết nối nên đông người gửi cùng lúc không làm cạn kết nối CSDL.
    private static readonly ConcurrentDictionary<string, SemaphoreSlim> Turns = new();

    // Lấy số và ghi trong cùng một giao dịch có khoá riêng cho từng loại số: người sau đợi người trước ghi xong
    // mới lấy số nên không trùng, kể cả khi chạy nhiều máy chủ. Vẫn thử lại khi đụng đúng chỉ mục số, phòng số được ghi ngoài hàm này.
    // Một lần lưu có thể gồm cả bước bổ sung khóa thật vào nhật ký sau khi PostgreSQL sinh ID.
    public static async Task<bool> SaveNumberedAsync(AppDbContext db, string index,
        Func<Task> nextNumber, CancellationToken ct = default)
    {
        var turn = Turns.GetOrAdd(index, _ => new SemaphoreSlim(1, 1));
        await turn.WaitAsync(ct);
        try { return await SaveInTurnAsync(db, index, nextNumber, ct); }
        finally { turn.Release(); }
    }

    private static async Task<bool> SaveInTurnAsync(AppDbContext db, string index, Func<Task> nextNumber, CancellationToken ct)
    {
        for (var attempt = 0; ; attempt++)
        {
            try
            {
                await using var tx = db.Database.IsRelational() && db.Database.CurrentTransaction == null
                    ? await db.Database.BeginTransactionAsync(ct) : null;
                if (db.Database.IsRelational())
                {
                    await db.Database.ExecuteSqlAsync($"SELECT pg_advisory_xact_lock(hashtext({index}))", ct);
                    await nextNumber();
                }
                await db.SaveChangesAsync(ct);
                if (tx != null) await tx.CommitAsync(ct);
                return true;
            }
            catch (DbUpdateException ex) when (ex.GetBaseException() is PostgresException
                       { SqlState: PostgresErrorCodes.UniqueViolation } pg &&
                       (pg.ConstraintName == index || pg.ConstraintName is "UX_HoaDon_PhiThang_MoiKy" or "UX_HoaDon_SuaChua_MoiYeuCau"))
            {
                if (pg.ConstraintName != index || attempt >= 2)
                {
                    db.ChangeTracker.Clear();
                    return false;
                }
                // Lần ghi trước đã rollback. SaveChanges sẽ tạo lại nhật ký.
                foreach (var log in db.ChangeTracker.Entries<AuditLog>().Where(x=>x.State==EntityState.Added).ToArray())
                    log.State=EntityState.Detached;
            }
        }
    }
}
