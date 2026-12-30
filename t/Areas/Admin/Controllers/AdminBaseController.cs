using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.Filters;
using t.Data;

namespace t.Areas.Admin.Controllers;

// Vai trò mở cửa khu quản trị; từng phân hệ còn kiểm tra mã quyền trong VaiTro_Quyen bằng [Permission].
// Bảng điều khiển, báo cáo, điện nước, tải ảnh chưa có mã quyền riêng nên chỉ cần vai trò.
[Area("Admin")]
[Authorize(Roles = "Admin,Manager")]
public abstract class AdminBaseController : Controller
{
    protected readonly AppDbContext Db;

    protected AdminBaseController(AppDbContext db) => Db = db;

    /// <summary>Phần mà mỗi controller thuộc về: mục trên thanh bên và trang cha trên đường dẫn.</summary>
    private static readonly Dictionary<string, (string Nav, string Home, string Label)> Sections = new()
    {
        ["Projects"] = ("projects", "Projects", "Khu & toà nhà"),
        ["Buildings"] = ("projects", "Projects", "Khu & toà nhà"),
        ["Apartments"] = ("apartments", "Apartments", "Căn hộ"),
        ["Invoices"] = ("invoices", "Invoices", "Hoá đơn"),
        ["Maintenance"] = ("maintenance", "Maintenance", "Sự cố & bảo trì"),
        ["Utilities"] = ("utilities", "Utilities", "Chỉ số điện, nước"),
        ["Users"] = ("users", "Users", "Tài khoản & phân quyền"),
    };

    /// <summary>Đặt sẵn mục đang chọn, để biểu mẫu bị trả về vì có ô sai vẫn biết mình đang ở đâu.</summary>
    public override void OnActionExecuting(ActionExecutingContext context)
    {
        if (Sections.TryGetValue(ControllerContext.ActionDescriptor.ControllerName, out var s))
        {
            SetActiveNav(s.Nav);
            ViewData["Section"] = (s.Label, Url.Action("Index", s.Home));
        }
        base.OnActionExecuting(context);
    }

    protected void SetBreadcrumb(params (string Text, string? Url)[] crumbs)
    {
        ViewData["Breadcrumbs"] = crumbs.ToList();
    }

    protected void SetActiveNav(string key) => ViewData["ActiveNav"] = key;

    /// <summary>
    /// Lưu; nếu người khác vừa sửa cùng hoá đơn / thanh toán (khoá lạc quan xmin) thì không lưu gì và báo tải lại
    /// thay vì lỗi 500 hoặc ghi đè số tiền của người kia.
    /// </summary>
    protected async Task<bool> TrySaveAsync()
    {
        try
        {
            await Db.SaveChangesAsync();
            return true;
        }
        catch (Microsoft.EntityFrameworkCore.DbUpdateConcurrencyException)
        {
            Db.ChangeTracker.Clear();
            TempData["Danger"] = "Dữ liệu vừa được người khác cập nhật. Tải lại trang rồi thao tác lại.";
            return false;
        }
        catch (Microsoft.EntityFrameworkCore.DbUpdateException ex) when (t.Infrastructure.Billing.BillingRules.PaymentGuard(ex))
        {
            Db.ChangeTracker.Clear();
            TempData["Danger"] = "Số tiền vượt công nợ hiện tại. Chưa ghi nhận giao dịch, vui lòng tải lại hoá đơn.";
            return false;
        }
    }

    protected IActionResult RedirectToLocalOrDefault(string? returnUrl, string fallbackUrl)
    {
        return !string.IsNullOrEmpty(returnUrl) && Url.IsLocalUrl(returnUrl)
            ? Redirect(returnUrl)
            : Redirect(fallbackUrl);
    }

}
