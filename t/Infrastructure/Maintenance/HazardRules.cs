using t.Models.Entities;

namespace t.Infrastructure.Maintenance;

/// <summary>Nguy hiểm nhận ra được bằng từ khoá trong mô tả của cư dân.</summary>
public enum Hazard
{
    None,
    Gas,
    Trapped,
    Fire,
    Electric
}

/// <summary>
/// Luật từ khoá cho sự cố nguy hiểm: lưới đỡ khi mô hình AI tắt hoặc lỗi. Riêng rò gas và người mắc kẹt luôn theo luật,
/// vì không loại sự cố nào có thợ phù hợp cho hai việc này. Luật chỉ nâng mức, không hạ.
/// </summary>
public static class HazardRules
{
    // Thứ tự là thứ tự ưu tiên khi mô tả có nhiều dấu hiệu. So theo chữ không dấu nên hiểu cả mô tả gõ không dấu.
    private static readonly (Hazard Hazard, string[] Phrases)[] Rules =
    {
        (Hazard.Gas, new[] { "mui-gas", "hoi-gas", "khi-gas", "ro-gas", "xi-gas", "ro-ri-gas", "gas-ro", "gas-xi", "gas-bi-ro", "gas-bi-xi" }),
        (Hazard.Trapped, new[] { "mac-ket", "bi-nhot", "nhot-trong", "ket-trong-thang", "co-nguoi-ben-trong", "trong-thang-co" }),
        (Hazard.Fire, new[] { "boc-chay", "phat-chay", "hoa-hoan", "chay-no", "boc-khoi", "khoi-boc", "khoi-den" }),
        (Hazard.Electric, new[] { "chap-dien", "ro-dien", "giat-dien", "dien-giat", "toe-lua", "tia-lua", "xet-lua", "mui-khet" }),
    };

    // "không còn mùi gas", "hết rò điện": nói đã hết thì không tính. Chỉ xét ngay trước cụm từ.
    private static readonly string[] Denials = { "khong", "ko", "k", "chua", "het" };
    private static readonly string[] Fillers = { "con", "co", "bi", "thay", "nghe" };

    public static Hazard Detect(string? description)
    {
        // Slugify bỏ hẳn ký tự xuống dòng, hai chữ ở hai dòng sẽ dính nhau: đổi thành dấu cách trước.
        var words = Slugify.Make(string.Join(' ', (description ?? "").Split((char[]?)null, StringSplitOptions.RemoveEmptyEntries))).Split('-');
        foreach (var (hazard, phrases) in Rules)
            if (phrases.Any(p => IsStated(words, p.Split('-'))))
                return hazard;
        return Hazard.None;
    }

    /// <summary>Gộp luật với kết quả sau bước AI. <paramref name="tenantCategory"/> là loại cư dân tự chọn.</summary>
    public static (MaintenanceCategory Category, MaintenancePriority Priority) Apply(MaintenanceCategory category,
        MaintenancePriority priority, MaintenanceCategory tenantCategory, Hazard hazard, bool aiAnswered)
    {
        if (hazard == Hazard.None || (aiAnswered && !NeedsManager(hazard))) return (category, priority);
        // Cư dân không chọn loại thì gas, mắc kẹt để loại Khác: loại AI đoán sẽ chỉ sang thợ điện hoặc thợ nước.
        return (NeedsManager(hazard) ? tenantCategory : category, MaintenancePriority.Urgent);
    }

    /// <summary>Không có thợ phù hợp, quản lý phải điều người ngay.</summary>
    public static bool NeedsManager(Hazard hazard) => hazard is Hazard.Gas or Hazard.Trapped;

    /// <summary>Nơi nên chuyển, ghi trong thư cho quản lý.</summary>
    public static string? Handler(Hazard hazard) => hazard switch
    {
        Hazard.Gas => "Kỹ thuật toà nhà và đơn vị cung cấp gas",
        Hazard.Trapped => "Kỹ thuật toà nhà và bảo vệ",
        _ => null,
    };

    /// <summary>Việc cư dân nên làm ngay trong lúc chờ, hiện trên trang chi tiết của sự cố khẩn cấp.</summary>
    public static string Advice(MaintenanceRequest r) => Detect(r.Description) switch
    {
        Hazard.Gas => "Khoá van gas, mở cửa cho thoáng, không bật tắt công tắc điện và không dùng lửa. Mùi nặng thì ra ngoài và gọi 114.",
        Hazard.Trapped => "Giữ bình tĩnh, bấm chuông hoặc điện thoại trong thang máy, không tự cạy cửa. Có người bị thương hoặc khó thở thì gọi 115, cần cứu hộ thì gọi 114.",
        Hazard.Fire => "Đưa mọi người ra khỏi khu vực có khói, không dùng thang máy và gọi 114 ngay.",
        Hazard.Electric => "Ngắt cầu dao nếu với tới an toàn, không chạm vào thiết bị hay chỗ ướt. Có cháy thì gọi 114, có người bị điện giật thì gọi 115.",
        _ => r.Category == MaintenanceCategory.Plumbing
            ? "Khoá van nước, ngắt điện khu vực bị ướt nếu với tới an toàn. Có nguy hiểm cho người thì gọi 114 hoặc 115."
            : "Tránh xa khu vực nguy hiểm và báo người xung quanh. Cháy hoặc cần cứu hộ gọi 114, cấp cứu gọi 115.",
    };

    private static bool IsStated(string[] words, string[] phrase)
    {
        for (var i = 0; i + phrase.Length <= words.Length; i++)
        {
            if (!words.AsSpan(i, phrase.Length).SequenceEqual(phrase)) continue;
            var before = i - 1;
            if (before >= 0 && Fillers.Contains(words[before])) before--;
            if (before < 0 || !Denials.Contains(words[before])) return true;
        }
        return false;
    }
}
