using System.Text.Json;
using System.Text.RegularExpressions;
using Microsoft.EntityFrameworkCore;
using t.Data;
using t.Infrastructure.Ai;
using t.Models.Entities;

namespace t.Infrastructure.Intelligence;

public record ReviewRow(int Id, int RequestId, string Number, string? Model, DateTime At,
    MaintenanceCategory? ModelCategory, MaintenancePriority? ModelPriority,
    MaintenanceCategory Category, MaintenancePriority Priority, bool? Approved);
public record ReviewPage(List<ReviewRow> Items, string Filter, int Page, int Total, int Approved);
public record ReviewForm(MaintenanceDecision Decision, MaintenanceReview? Current);

public class ReviewInput
{
    public int Id { get; set; }
    public uint RequestVersion { get; set; }
    public int ReviewId { get; set; }
    public uint ReviewVersion { get; set; }
    public string? Text { get; set; }
    public string? Summary { get; set; }
    public string? Handler { get; set; }
    public string? Question { get; set; }
    public MaintenanceCategory? Category { get; set; }
    public MaintenancePriority? Priority { get; set; }
    public bool? Dangerous { get; set; }
    public bool Confirm { get; set; }
    public string? ActionType { get; set; }
}

public static class Feedback
{
    // Conservative second check. A human still has to remove names, locations and contextual identifiers.
    private static readonly Regex Identifier = new(
        @"[\p{N}@]|https?://|www\.|\b(?:căn hộ|phòng số|số nhà|đường phố|địa chỉ|chung cư|liên hệ|tòa nhà|toà nhà|tầng|zalo|email|sđt|số điện thoại|tôi tên|tên tôi|anh|chị|ông|bà|cô|chú)\b|[\p{Cc}\p{Cf}]",
        RegexOptions.IgnoreCase | RegexOptions.CultureInvariant | RegexOptions.NonBacktracking);
    public static bool IsClean(string? value) => !string.IsNullOrWhiteSpace(value) && !Identifier.IsMatch(value.Normalize());
    public static string? Validate(ReviewInput input)
    {
        if (!input.Confirm) return "Cần xác nhận đã kiểm tra nhãn và loại thông tin nhận dạng.";
        if (input.Category == null || !Enum.IsDefined(input.Category.Value) || input.Priority == null ||
            !Enum.IsDefined(input.Priority.Value) || input.Dangerous == null ||
            !MaintenanceTriageService.Handlers.Contains(input.Handler)) return "Hãy chọn đầy đủ nhãn hợp lệ.";
        if (input.Text?.Trim().Length is not (>= 8 and <= 1000) || input.Summary?.Trim().Length is not (>= 3 and <= 200)
            || input.Question?.Length > 200) return "Kiểm tra độ dài mô tả, tóm tắt và câu hỏi.";
        if (input.Summary!.Split((char[]?)null, StringSplitOptions.RemoveEmptyEntries).Length > 20)
            return "Tóm tắt tối đa 20 từ theo định dạng huấn luyện.";
        if (!IsClean(input.Text) || !IsClean(input.Summary) ||
            (!string.IsNullOrWhiteSpace(input.Question) && !IsClean(input.Question)))
            return "Còn chữ số, liên hệ, vị trí hoặc dấu hiệu nhận dạng. Hãy viết lại ngắn gọn và ẩn danh.";
        return null;
    }

    public static IQueryable<MaintenanceDecision> Latest(AppDbContext db) =>
        db.MaintenanceDecisions.AsNoTracking().Where(x => x.Kind == MaintenanceDecisionKind.AiTriage
            && !x.MaintenanceRequest.AiPending && x.ModelCategory != null && x.ModelPriority != null
            && !x.MaintenanceRequest.Decisions.Any(d => d.Id > x.Id &&
                (d.Kind == MaintenanceDecisionKind.AiTriage || d.Kind == MaintenanceDecisionKind.AdditionalInfo)));

    // A new human correction invalidates an older export approval until the sample is checked again.
    public static IQueryable<MaintenanceReview> Exportable(AppDbContext db)
    {
        var latest = Latest(db);
        return db.MaintenanceReviews.AsNoTracking().Where(x => x.Approved &&
            latest.Any(d => d.Id == x.DecisionId) &&
            !x.Decision.MaintenanceRequest.Decisions.Any(d =>
                d.Kind == MaintenanceDecisionKind.ManagerCorrection && d.CreatedAt >= x.ReviewedAt));
    }

    public static string? JsonLine(MaintenanceReview review)
    {
        if (!review.Approved || !IsClean(review.TrainingText) || !IsClean(review.TrainingSummary)
            || (!string.IsNullOrEmpty(review.Question) && !IsClean(review.Question))
            || !MaintenanceTriageService.Handlers.Contains(review.Handler)
            || !Enum.IsDefined(review.Category) || !Enum.IsDefined(review.Priority)) return null;
        return JsonSerializer.Serialize(new
        {
            text = review.TrainingText, category = review.Category.ToString().ToLowerInvariant(),
            handler = review.Handler, priority = review.Priority.ToString().ToLowerInvariant(),
            is_dangerous = review.Dangerous, need_more_info = !string.IsNullOrWhiteSpace(review.Question),
            follow_up_question = review.Question ?? "", summary = review.TrainingSummary
        });
    }
}
