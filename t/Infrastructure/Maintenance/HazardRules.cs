using t.Models.Entities;

namespace t.Infrastructure.Maintenance;

/// <summary>Nguy hiểm nhận ra được bằng từ khoá trong mô tả của cư dân.</summary>
public enum Hazard
{
    None,
    Gas,
    Trapped,
    Fire,
    Electric,
    Injury,
    Flood
}

/// <summary>
/// Luật từ khoá cho sự cố nguy hiểm, chạy sau mô hình AI: mô tả có dấu hiệu nguy hiểm thì luôn lên Khẩn cấp, kể cả khi
/// mô hình bỏ sót hoặc đang tắt. Rò gas và người mắc kẹt còn giữ loại cư dân chọn, vì không thợ nào hợp với hai việc này.
/// Luật chỉ nâng mức, không hạ. Danh sách cụm từ được đo cùng mô hình bằng ml/do_luat.py: sửa ở đây thì sửa cả ở đó.
/// </summary>
public static class HazardRules
{
    // Thứ tự là thứ tự ưu tiên khi mô tả có nhiều dấu hiệu. So theo chữ không dấu nên hiểu cả mô tả gõ không dấu.
    private static readonly (Hazard Hazard, string[] Phrases)[] Rules =
    {
        (Hazard.Gas, new[] { "mui-ga", "ro-ri-ga", "xi-ga", "ro-khi-gas", "mui-gas", "hoi-gas", "khi-gas", "ro-gas", "xi-gas", "ro-ri-gas", "gas-ro", "gas-xi", "gas-bi-ro", "gas-bi-xi" }),
        (Hazard.Trapped, new[] { "ket-trong-thang-may", "nguoi-ket-trong-thang-may", "mac-ket", "bi-nhot", "nhot-trong", "ket-trong-thang", "co-nguoi-ben-trong", "trong-thang-co" }),
        (Hazard.Fire, new[] { "dam-chay", "khoi-day-dac", "co-khoi", "khong-thoat-duoc-vi-khoi", "dang-boc-chay", "boc-chay", "phat-chay", "hoa-hoan", "chay-no", "boc-khoi", "khoi-boc", "khoi-den", "xi-khoi", "chay-xem",
            "chay-den", "chay-nhua", "mui-nhua-chay", "tieng-no" }),
        (Hazard.Electric, new[] { "chap-dien", "ro-dien", "giat-dien", "dien-giat", "toe-lua", "tia-lua", "xet-lua", "khet", "bi-giat",
            "te-tay", "ho-dien", "ho-loi" }),
        (Hazard.Flood, new[] { "nuoc-tran-lan-rong", "ngap-nuoc-lan-rong", "nuoc-ngap-lan-rong", "nuoc-tran-vao-tu-dien", "ngap-ca-tang" }),
        (Hazard.Injury, new[] { "sap-roi", "sap-do", "sap-sap", "nguy-co-roi", "nguy-co-do", "nguy-co-sap", "vong-xuong", "manh-kinh",
            "kinh-vo", "vo-kinh", "mat-nap", "ong-vo-ve", "con-ran", "ran-doc" }),
    };

    // "không còn mùi gas", "hết rò điện": nói đã hết thì không tính. Chỉ xét ngay trước cụm từ.
    private static readonly string[] Denials = { "khong", "ko", "k", "chua", "het" };
    private static readonly string[] Fillers = { "con", "co", "bi", "thay", "nghe" };

    // Xét riêng hai trường để phủ định ở cuối tiêu đề không che mất mô tả.
    public static Hazard DetectReport(string? title, string? description)
    {
        var first = Detect(title);
        var second = Detect(description);
        if (NeedsManager(first)) return first;
        return second != Hazard.None ? second : first;
    }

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
        MaintenancePriority priority, MaintenanceCategory tenantCategory, Hazard hazard)
    {
        if (hazard == Hazard.None) return (category, priority);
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
    public static string Advice(MaintenanceRequest r) => DetectReport(r.Title, r.Description) switch
    {
        Hazard.Gas => "Khoá van gas, mở cửa cho thoáng, không bật tắt công tắc điện và không dùng lửa. Mùi nặng thì ra ngoài và gọi 114.",
        Hazard.Trapped => "Giữ bình tĩnh, bấm chuông hoặc điện thoại trong thang máy, không tự cạy cửa. Có người bị thương hoặc khó thở thì gọi 115, cần cứu hộ thì gọi 114.",
        Hazard.Fire => "Đưa mọi người ra khỏi khu vực có khói, không dùng thang máy và gọi 114 ngay.",
        Hazard.Electric => "Ngắt cầu dao nếu với tới an toàn, không chạm vào thiết bị hay chỗ ướt. Có cháy thì gọi 114, có người bị điện giật thì gọi 115.",
        Hazard.Injury => "Không đứng hoặc cho trẻ em lại gần chỗ nguy hiểm, không tự xử lý. Có người bị thương thì gọi 115.",
        _ => r.Category == MaintenanceCategory.Plumbing || DetectReport(r.Title, r.Description) == Hazard.Flood
            ? "Khoá van nước, ngắt điện khu vực bị ướt nếu với tới an toàn. Có nguy hiểm cho người thì gọi 114 hoặc 115."
            : "Tránh xa khu vực nguy hiểm và báo người xung quanh. Cháy hoặc cần cứu hộ gọi 114, cấp cứu gọi 115.",
    };

    private static bool IsStated(string[] words, string[] phrase)
    {
        for (var i = 0; i + phrase.Length <= words.Length; i++)
        {
            if (!words.AsSpan(i, phrase.Length).SequenceEqual(phrase)) continue;
            var before = i - 1;
            while (before >= 0 && Fillers.Contains(words[before])) before--;
            if (before < 0 || !Denials.Contains(words[before])) return true;
        }
        return false;
    }
}
