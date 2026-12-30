namespace t.Infrastructure.Storage;

public class FileStorageService
{
    private const long MaxBytes = 10 * 1024 * 1024;

    private readonly IWebHostEnvironment _env;
    private readonly ILogger<FileStorageService> _log;

    public FileStorageService(IWebHostEnvironment env, ILogger<FileStorageService> log)
    {
        _env = env;
        _log = log;
    }

    public async Task<UploadResult> SaveAsync(IFormFile file, string folder, CancellationToken ct = default)
    {
        var (header, error) = await ReadHeaderAsync(file, ct);
        if (error != null) return UploadResult.Fail(error);
        var ext = ImageExtension(header);
        if (ext == null) return UploadResult.Fail("Chỉ nhận ảnh JPG, PNG, WebP hoặc GIF.");

        var safeFolder = string.Concat((folder ?? "misc").Where(c => char.IsLetterOrDigit(c) || c is '-' or '_'));
        if (string.IsNullOrEmpty(safeFolder)) safeFolder = "misc";

        var monthBucket = DateTime.UtcNow.ToString("yyyyMM");
        var relDir = Path.Combine("uploads", safeFolder, monthBucket).Replace('\\', '/');
        var absDir = Path.Combine(_env.WebRootPath, relDir);
        Directory.CreateDirectory(absDir);

        var fileName = $"{Guid.NewGuid():N}{ext}";
        var absPath = Path.Combine(absDir, fileName);
        await using (var stream = File.Create(absPath))
            await file.CopyToAsync(stream, ct);

        var url = "/" + Path.Combine(relDir, fileName).Replace('\\', '/');
        _log.LogInformation("Uploaded {File} ({Size} bytes) → {Url}", file.FileName, file.Length, url);
        return UploadResult.Ok(url, file.Length);
    }

    /// <summary>
    /// Lưu giấy tờ có thông tin cá nhân (bản quét hợp đồng) vào App_Data, ngoài wwwroot nên không có địa chỉ công khai.
    /// Trả về tên tệp; mở lại bằng <see cref="PrivatePath"/> sau khi trang gọi đã kiểm quyền.
    /// </summary>
    public async Task<UploadResult> SavePrivateAsync(IFormFile file, string folder, CancellationToken ct = default)
    {
        var (header, error) = await ReadHeaderAsync(file, ct);
        if (error != null) return UploadResult.Fail(error);
        var ext = header.AsSpan().StartsWith("%PDF-"u8) ? ".pdf" : ImageExtension(header);
        if (ext == null) return UploadResult.Fail("Chỉ nhận tệp PDF hoặc ảnh JPG, PNG, WebP, GIF.");

        var name = $"{Guid.NewGuid():N}{ext}";
        var path = PrivatePath(folder, name);
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        await using (var stream = File.Create(path))
            await file.CopyToAsync(stream, ct);
        return UploadResult.Ok(name, file.Length);
    }

    /// <summary>
    /// Tệp ảnh ứng với địa chỉ do SaveAsync trả về, hoặc null. Chỉ nhận đúng dạng thư-mục/tháng/tên: Windows mở được cùng một tệp
    /// qua nhiều cách viết (chữ hoa, dấu chấm cuối, "..") nên nhận rộng hơn là lách được kiểm quyền theo địa chỉ.
    /// </summary>
    public string? UploadedPath(string path)
    {
        if (!System.Text.RegularExpressions.Regex.IsMatch(path, @"\A[a-z0-9_-]+/[0-9]{6}/[0-9a-f]{32}\.(jpg|png|gif|webp)\z")) return null;
        var file = Path.Combine(_env.WebRootPath, "uploads", path);
        return File.Exists(file) ? file : null;
    }

    public string PrivatePath(string folder, string name) =>
        Path.Combine(_env.ContentRootPath, "App_Data", folder, Path.GetFileName(name));

    private static async Task<(byte[] Header, string? Error)> ReadHeaderAsync(IFormFile? file, CancellationToken ct)
    {
        var header = new byte[12];
        if (file == null || file.Length == 0) return (header, "File rỗng.");
        if (file.Length > MaxBytes) return (header, $"File vượt quá {MaxBytes / 1024 / 1024} MB.");
        await using var input = file.OpenReadStream();
        await input.ReadAtLeastAsync(header, header.Length, throwOnEndOfStream: false, ct);
        return (header, null);
    }

    /// <summary>Đuôi tệp lấy theo nội dung, không theo tên người dùng gửi: tệp HTML đổi tên thành .png bị từ chối.</summary>
    public static string? ImageExtension(ReadOnlySpan<byte> header) =>
        header.StartsWith((ReadOnlySpan<byte>)[0xFF, 0xD8, 0xFF]) ? ".jpg"
        : header.StartsWith((ReadOnlySpan<byte>)[0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A]) ? ".png"
        : header.StartsWith("GIF8"u8) ? ".gif"
        : header.StartsWith("RIFF"u8) && header.Length >= 12 && header[8..12].SequenceEqual("WEBP"u8) ? ".webp"
        : null;
}

public record UploadResult(bool Success, string? Url, long Size, string? Error)
{
    public static UploadResult Ok(string url, long size) => new(true, url, size, null);
    public static UploadResult Fail(string error) => new(false, null, 0, error);
}
