using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Infrastructure;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.DependencyInjection.Extensions;
using t.Data;
using t.Infrastructure.Billing;
using t.Infrastructure.Email;

namespace t.Tests.Integration;

/// <summary>Ca chỉ có nghĩa trên PostgreSQL thật (khoá dòng, trigger, CHECK, độ dài cột): thiếu TEST_PG thì báo bỏ qua, không báo đạt.</summary>
public sealed class PgFactAttribute : FactAttribute
{
    public PgFactAttribute() => Skip = LyDoBoQua;

    internal static string? LyDoBoQua => string.IsNullOrWhiteSpace(Environment.GetEnvironmentVariable("TEST_PG"))
        ? "Cần TEST_PG trỏ tới máy chủ PostgreSQL dùng để thử."
        : null;
}

public sealed class PgTheoryAttribute : TheoryAttribute
{
    public PgTheoryAttribute() => Skip = PgFactAttribute.LyDoBoQua;
}

public class TestWebApplicationFactory : WebApplicationFactory<Program>
{
    private static readonly IServiceProvider InMemoryProvider =
        new ServiceCollection()
            .AddEntityFrameworkInMemoryDatabase()
            .BuildServiceProvider();
    /// <summary>Mật khẩu tài khoản mẫu, sinh mới mỗi lần chạy nên không nằm trong mã nguồn.</summary>
    public static readonly string DemoPassword = "a1" + Guid.NewGuid().ToString("N");

    private readonly string _databaseName = $"tests-{Guid.NewGuid():N}";

    protected virtual string EnvironmentName => "Testing";

    protected override void ConfigureWebHost(IWebHostBuilder builder)
    {
        builder.UseEnvironment(EnvironmentName);
        // appsettings.json bật AI (Ollama:BaseUrl); test không gọi hay tự bật Ollama thật.
        builder.ConfigureAppConfiguration(config => config.AddInMemoryCollection(
            new Dictionary<string, string?> { ["Ollama:BaseUrl"] = "", ["Demo:Password"] = DemoPassword }));
        builder.ConfigureServices(services =>
        {
            services.RemoveAll<DbContextOptions<AppDbContext>>();
            services.RemoveAll<IDbContextOptionsConfiguration<AppDbContext>>();
            services.RemoveAll<AppDbContext>();
            // Tiến trình lập hoá đơn lúc khởi động sửa cùng hoá đơn với ca thử (tranh chấp khoá lạc quan);
            // ca thử gọi thẳng InvoiceGenerator nên không cần tiến trình này.
            services.Remove(services.Single(d => d.ImplementationType == typeof(InvoiceGenerationService)));
            // Tiến trình nhắc nợ cũng vậy: gửi thư cho hoá đơn mẫu đúng hạn hôm nay, làm ca đếm thư đạt hay trượt tuỳ ngày.
            services.Remove(services.Single(d => d.ImplementationType == typeof(NotificationReminderService)));

            // Đặt biến môi trường TEST_PG (chuỗi kết nối PostgreSQL) để chạy cả bộ test trên CSDL thật:
            // mỗi factory một CSDL tạm, có đủ migration, ràng buộc CHECK và trigger; xoá khi xong.
            var pg = Environment.GetEnvironmentVariable("TEST_PG");
            if (!string.IsNullOrWhiteSpace(pg))
            {
                _pgConnection = new Npgsql.NpgsqlConnectionStringBuilder(pg) { Database = _databaseName }.ConnectionString;
                services.AddDbContext<AppDbContext>(options => options.UseNpgsql(_pgConnection));
                return;
            }

            services.AddDbContext<AppDbContext>(options =>
                options.UseInMemoryDatabase(_databaseName)
                    .UseInternalServiceProvider(InMemoryProvider));
        });
    }

    private string? _pgConnection;

    protected override void Dispose(bool disposing)
    {
        base.Dispose(disposing);
        if (!disposing || _pgConnection == null) return;
        var admin = new Npgsql.NpgsqlConnectionStringBuilder(_pgConnection) { Database = "postgres", Pooling = false };
        Npgsql.NpgsqlConnection.ClearAllPools();
        using var conn = new Npgsql.NpgsqlConnection(admin.ConnectionString);
        conn.Open();
        using var cmd = new Npgsql.NpgsqlCommand($"DROP DATABASE IF EXISTS \"{_databaseName}\" WITH (FORCE)", conn);
        cmd.ExecuteNonQuery();
    }
}
