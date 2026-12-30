using System.Text.Encodings.Web;
using System.Text.Unicode;
using Microsoft.AspNetCore.Identity;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.WebEncoders;
using t.Application.Commands.Auth;
using t.Application.Queries.Auth;
using t.Data;
using t.Infrastructure.Audit;
using t.Infrastructure.Billing;
using t.Infrastructure.Email;
using t.Infrastructure.Pdf;
using t.Infrastructure.Security;
using t.Infrastructure.Storage;
using t.Models.Entities;

// PostgreSQL: cho phép DateTime.Kind=Unspecified hoặc Local map vào "timestamp with time zone"
// như hành vi EF Core 5/Npgsql 5 cũ. Tránh phải sửa hàng loạt DateTime → UTC trong code.
AppContext.SetSwitch("Npgsql.EnableLegacyTimestampBehavior", true);

// Nạp file .env (không commit) thành biến môi trường, để nhập cấu hình bí mật trên máy dev cho dễ.
// Mỗi dòng dạng TÊN=giá trị; dòng trống, dòng bắt đầu bằng # và giá trị rỗng được bỏ qua.
// Tìm ở thư mục hiện tại (chạy từ t/) rồi t/.env (chạy từ thư mục gốc repo).
var envFile = new[] { ".env", Path.Combine("t", ".env") }.FirstOrDefault(File.Exists);
if (envFile != null)
{
    foreach (var line in File.ReadAllLines(envFile))
    {
        var eq = line.IndexOf('=');
        if (eq <= 0 || line.TrimStart().StartsWith('#')) continue;
        var value = line[(eq + 1)..].Trim();
        if (value.Length > 0) Environment.SetEnvironmentVariable(line[..eq].Trim(), value);
    }
}

var builder = WebApplication.CreateBuilder(args);

// On Windows, the host adds an EventLog logger provider by default. It throws
// ObjectDisposedException during shutdown if any logger writes after the provider
// has been disposed (a noisy red "BackgroundService failed" stack trace that has
// nothing to do with the actual app). Drop it — Console + Debug are enough for dev.
if (OperatingSystem.IsWindows())
    builder.Logging.AddFilter<Microsoft.Extensions.Logging.EventLog.EventLogLoggerProvider>(null, LogLevel.None);

// ── Database ──
builder.Services.AddDbContext<AppDbContext>(options =>
    options.UseNpgsql(builder.Configuration.GetConnectionString("DefaultConnection")));

// ── Identity ──
builder.Services.AddIdentity<AppUser, IdentityRole>(options =>
{
    options.Password.RequireDigit = true;
    options.Password.RequiredLength = 6;
    options.Password.RequireNonAlphanumeric = false;
    options.Password.RequireUppercase = false;
    options.SignIn.RequireConfirmedEmail = false;
    options.User.RequireUniqueEmail = true; // một người một tài khoản (khớp chỉ mục duy nhất EmailIndex)
})
.AddEntityFrameworkStores<AppDbContext>()
.AddDefaultTokenProviders();

builder.Services.ConfigureApplicationCookie(options =>
{
    options.LoginPath = "/Home/Login";
    options.LogoutPath = "/Home/Logout";
    // Không trỏ về Login: trang Login tự đăng xuất, người dùng sẽ bị văng ra mà không biết vì sao.
    options.AccessDeniedPath = "/Home/AccessDenied";
});

// Phiên đăng nhập được đối chiếu tem bảo mật mỗi phút (mặc định 30 phút): tài khoản bị khoá hoặc đổi
// mật khẩu sẽ bị đăng xuất khỏi mọi phiên cũ trong vòng một phút.
builder.Services.Configure<SecurityStampValidatorOptions>(o => o.ValidationInterval = TimeSpan.FromMinutes(1));
builder.Services.AddScoped<t.Infrastructure.Security.PermissionService>();
builder.Services.AddSingleton<t.Infrastructure.Security.PasswordResetLimiter>();
builder.Services.AddHttpContextAccessor();
builder.Services.AddScoped<ICurrentUserService, CurrentUserService>();

builder.Services.Configure<WebEncoderOptions>(opt =>
    opt.TextEncoderSettings = new TextEncoderSettings(UnicodeRanges.All));

builder.Services.AddSingleton<Microsoft.AspNetCore.Mvc.DataAnnotations.IValidationAttributeAdapterProvider,
                              t.Infrastructure.Localization.VietnameseValidationAttributeAdapterProvider>();
builder.Services.AddControllersWithViews(options =>
{
    options.ModelMetadataDetailsProviders.Add(new t.Infrastructure.Localization.VietnameseValidationMessagesProvider());
    options.ModelBinderProviders.Insert(0, new t.Infrastructure.ModelBinding.InvariantNumberModelBinderProvider());
    options.Filters.Add<t.Infrastructure.PageNumberFilter>();

    var msg = options.ModelBindingMessageProvider;
    msg.SetMissingBindRequiredValueAccessor(name => $"Thiếu giá trị cho '{name}'.");
    msg.SetMissingKeyOrValueAccessor(() => "Giá trị bắt buộc.");
    msg.SetMissingRequestBodyRequiredValueAccessor(() => "Yêu cầu phải có nội dung.");
    msg.SetValueMustNotBeNullAccessor(value => $"Giá trị '{value}' không hợp lệ.");
    msg.SetAttemptedValueIsInvalidAccessor((value, name) => $"Giá trị '{value}' không hợp lệ cho trường '{name}'.");
    msg.SetUnknownValueIsInvalidAccessor(name => $"Giá trị không hợp lệ cho trường '{name}'.");
    msg.SetValueIsInvalidAccessor(value => $"Giá trị '{value}' không hợp lệ.");
    msg.SetValueMustBeANumberAccessor(name => $"Trường '{name}' phải là số.");
    msg.SetNonPropertyAttemptedValueIsInvalidAccessor(value => $"Giá trị '{value}' không hợp lệ.");
    msg.SetNonPropertyUnknownValueIsInvalidAccessor(() => "Giá trị không hợp lệ.");
    msg.SetNonPropertyValueMustBeANumberAccessor(() => "Giá trị phải là số.");
});
builder.Services.AddScoped<AuthCommandHandler>();
builder.Services.AddScoped<AuthQueryHandler>();
builder.Services.AddScoped<InvoiceGenerator>();
builder.Services.AddHostedService<InvoiceGenerationService>();
builder.Services.AddScoped<FileStorageService>();
builder.Services.AddHttpClient();
builder.Services.AddScoped<t.Infrastructure.Payments.VietQrService>();
builder.Services.AddScoped<t.Infrastructure.Ai.MaintenanceTriageService>();
builder.Services.AddHostedService<t.Infrastructure.Ai.OllamaWarmUpService>();
builder.Services.AddHostedService<t.Infrastructure.Maintenance.MaintenanceOverdueAlertService>();
builder.Services.AddScoped<InvoicePdfGenerator>();
builder.Services.AddScoped<t.Infrastructure.Maintenance.MaintenanceDispatcher>();
builder.Services.AddScoped<t.Infrastructure.Maintenance.MaintenanceWorkflow>();
builder.Services.AddSingleton<t.Infrastructure.Maintenance.MaintenanceTriageQueue>();
builder.Services.AddHostedService<t.Infrastructure.Maintenance.MaintenanceTriageWorker>();
builder.Services.AddScoped<t.Infrastructure.Residents.ResidentInvites>();
// Chưa cấu hình đủ Smtp:Host và Smtp:Password thì email chỉ ghi log và lưu vào thư mục dev-emails cạnh wwwroot (không mở được qua web).
if (string.IsNullOrWhiteSpace(builder.Configuration["Smtp:Host"]) || string.IsNullOrWhiteSpace(builder.Configuration["Smtp:Password"]))
    builder.Services.AddSingleton<IEmailSender, LoggingEmailSender>();
else
    builder.Services.AddSingleton<IEmailSender, SmtpEmailSender>();
builder.Services.AddHostedService<NotificationReminderService>();

var app = builder.Build();

// ── Seed Data ──
await SeedData.InitializeAsync(app.Services);

if (!app.Environment.IsDevelopment())
{
    app.UseExceptionHandler("/Home/Error");
    app.UseHsts();
}

// Mã lỗi không kèm nội dung (404, 400…) hiện trang báo lỗi thay cho trang trắng, giữ nguyên mã trả về.
app.UseStatusCodePagesWithReExecute("/Home/Error", "?code={0}");

app.UseHttpsRedirection();

// Tiêu đề bảo mật cho mọi phản hồi: chặn nhúng khung (lừa bấm duyệt/huỷ), chặn đoán kiểu tệp tải lên, không lộ đường dẫn sang trang ngoài.
// script-src: chỉ chạy tệp .js của ứng dụng và đúng tệp Chart.js trên CDN; script viết trong trang và onclick bị chặn,
// nên chữ người dùng nhập lỡ lọt ra HTML cũng không chạy được. Hành vi trang gắn bằng data-* trong wwwroot/js.
app.Use(async (ctx, next) =>
{
    var h = ctx.Response.Headers;
    h["X-Content-Type-Options"] = "nosniff";
    h["X-Frame-Options"] = "DENY";
    h["Referrer-Policy"] = "strict-origin-when-cross-origin";
    h["Content-Security-Policy"] = "script-src 'self' https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js; "
        + "frame-ancestors 'none'; object-src 'none'; base-uri 'self'; form-action 'self'";
    await next();
});

// MapStaticAssets chỉ phục vụ tệp có sẵn lúc dựng; ảnh người dùng tải lên sau đó phải phục vụ riêng.
var uploads = Path.Combine(app.Environment.WebRootPath, "uploads");
Directory.CreateDirectory(uploads);
app.UseStaticFiles(new StaticFileOptions
{
    FileProvider = new Microsoft.Extensions.FileProviders.PhysicalFileProvider(uploads),
    RequestPath = "/uploads"
});

app.UseRouting();

app.UseAuthentication();
app.UseAuthorization();

app.MapStaticAssets();
app.MapControllers();

app.MapControllerRoute(
    name: "areas",
    pattern: "{area:exists}/{controller=Dashboard}/{action=Index}/{id?}")
    .WithStaticAssets();

app.MapControllerRoute(
    name: "default",
    pattern: "{controller=Home}/{action=Index}/{id?}")
    .WithStaticAssets();

app.Run();

public partial class Program { }
