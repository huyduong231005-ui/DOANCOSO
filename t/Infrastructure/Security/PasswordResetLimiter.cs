using System.Threading.RateLimiting;

namespace t.Infrastructure.Security;

/// <summary>
/// Giới hạn thư đặt lại mật khẩu theo từng hộp thư, để không ai dùng trang Quên mật khẩu làm ngập hộp thư người khác.
/// shortcut: đếm trong bộ nhớ, khởi động lại là đếm lại từ đầu; chạy nhiều máy chủ thì chuyển sang bộ đếm dùng chung.
/// </summary>
public sealed class PasswordResetLimiter : IDisposable
{
    public const int MaxMails = 3;
    public const int WindowMinutes = 15;

    private readonly PartitionedRateLimiter<string> _limiter = PartitionedRateLimiter.Create<string, string>(email =>
        RateLimitPartition.GetFixedWindowLimiter(email, _ => new FixedWindowRateLimiterOptions
        {
            PermitLimit = MaxMails, Window = TimeSpan.FromMinutes(WindowMinutes)
        }));

    public bool TryAcquire(string normalizedEmail)
    {
        using var lease = _limiter.AttemptAcquire(normalizedEmail);
        return lease.IsAcquired;
    }

    public void Dispose() => _limiter.Dispose();
}
