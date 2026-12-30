using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using System.Security.Claims;
using t.Data;
using t.Infrastructure.Residents;
using t.Infrastructure.Security;
using t.Infrastructure.Storage;

namespace t.Areas.Admin.Controllers;

[Area("Admin")]
[Authorize]
[Route("admin/uploads")]
public class UploadsController : Controller
{
    // Self-service roles (Host/Tenant) may only upload to these folders; everything else is staff-only.
    private static readonly HashSet<string> SelfServiceFolders =
        new(StringComparer.OrdinalIgnoreCase) { "maintenance" };

    private readonly FileStorageService _storage;

    public UploadsController(FileStorageService storage) => _storage = storage;

    private bool IsAuthorizedForFolder(string folder)
    {
        if (User.IsInRole("Admin") || User.IsInRole("Manager"))
            return true;
        return SelfServiceFolders.Contains(folder) &&
               (User.IsInRole("Tenant") || t.Areas.Staff.Controllers.JobsController.StaffRoles.Split(',').Any(User.IsInRole));
    }

    /// <summary>
    /// Mở ảnh sự cố: người xử lý sự cố, thợ được giao, người báo và người cùng căn. Đây là đường duy nhất tới tệp trong wwwroot/uploads.
    /// shortcut: ảnh vừa tải lên, chưa gắn với yêu cầu nào, thì ai đăng nhập và biết tên tệp ngẫu nhiên cũng mở được
    /// (biểu mẫu cần để xem trước); muốn chặt hơn thì ghi lại người tải lên.
    /// </summary>
    [AcceptVerbs("GET", "HEAD", Route = "/uploads/{**path}")]
    public async Task<IActionResult> Photo(string path, [FromServices] AppDbContext db, [FromServices] PermissionService permissions)
    {
        var file = _storage.UploadedPath(path ?? "");
        if (file == null) return NotFound();
        var url = "/uploads/" + path;
        if (!await permissions.HasAsync(User, "maintenance.manage"))
        {
            var me = User.FindFirstValue(ClaimTypes.NameIdentifier)!;
            // Xét theo yêu cầu gắn ảnh đầu tiên (kể cả đã xoá): gắn lại địa chỉ ảnh của người khác vào yêu cầu của mình không mở được ảnh.
            var owner = await db.MaintenancePhotos.IgnoreQueryFilters().Where(p => p.Url == url)
                .OrderBy(p => p.Id).Select(p => (int?)p.MaintenanceRequestId).FirstOrDefaultAsync();
            var allowed = owner == null
                || await db.RequestsVisibleTo(me).AnyAsync(r => r.Id == owner)
                || await db.MaintenanceRequests.AnyAsync(r => r.Id == owner && r.AssignedToId == me);
            if (!allowed) return NotFound();
        }
        Response.Headers.CacheControl = "private, no-cache";
        new Microsoft.AspNetCore.StaticFiles.FileExtensionContentTypeProvider().TryGetContentType(file, out var type);
        return PhysicalFile(file, type!);
    }

    [HttpPost("{folder}")]
    [ValidateAntiForgeryToken]
    [RequestSizeLimit(15 * 1024 * 1024)]
    public async Task<IActionResult> Upload(string folder, IFormFile file, CancellationToken ct)
    {
        if (!IsAuthorizedForFolder(folder)) return Forbid();
        var r = await _storage.SaveAsync(file, folder, ct);
        if (!r.Success) return BadRequest(new { error = r.Error });
        return Ok(new { url = r.Url, size = r.Size });
    }

    [HttpPost("multi/{folder}")]
    [ValidateAntiForgeryToken]
    [RequestSizeLimit(50 * 1024 * 1024)]
    public async Task<IActionResult> UploadMany(string folder, IFormFileCollection files, CancellationToken ct)
    {
        if (!IsAuthorizedForFolder(folder)) return Forbid();
        var results = new List<object>();
        foreach (var f in files)
        {
            var r = await _storage.SaveAsync(f, folder, ct);
            results.Add(new { name = f.FileName, success = r.Success, url = r.Url, error = r.Error });
        }
        return Ok(new { items = results });
    }
}
