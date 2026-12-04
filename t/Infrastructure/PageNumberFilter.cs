using Microsoft.AspNetCore.Mvc.Filters;

namespace t.Infrastructure;

/// <summary>
/// Trang danh sách nhận số trang từ URL (?page=…). Số nhỏ hơn 1 làm Skip âm và EF ném lỗi 500,
/// nên đưa về trang 1 cho mọi action có tham số "page" thay vì kẹp ở từng controller.
/// </summary>
public class PageNumberFilter : IActionFilter
{
    public void OnActionExecuting(ActionExecutingContext context)
    {
        if (context.ActionArguments.TryGetValue("page", out var value) && value is int page && page < 1)
            context.ActionArguments["page"] = 1;
    }

    public void OnActionExecuted(ActionExecutedContext context) { }
}
