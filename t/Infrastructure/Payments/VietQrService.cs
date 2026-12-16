using System.Globalization;
using System.Text;
using QRCoder;

namespace t.Infrastructure.Payments;

/// <summary>
/// Tạo mã VietQR ngay trong ứng dụng theo chuẩn EMVCo/NAPAS (dịch vụ chuyển nhanh QRIBFTTA tới số tài khoản):
/// không gọi img.vietqr.io nên mã hiện ngay, chạy được khi mất mạng và không gửi số tài khoản, số tiền cho bên thứ ba.
/// Trước đây lấy ảnh từ img.vietqr.io; dịch vụ đó đổi sang trả SVG dù đường dẫn là .png nên hoá đơn PDF mất mã QR.
/// Chuỗi dựng ra trùng từng ký tự với mã của img.vietqr.io (xem VietQrTests).
/// </summary>
public class VietQrService
{
    // Nội dung chuyển khoản: nhiều ngân hàng chỉ nhận chữ không dấu, số và khoảng trắng, tối đa 25 ký tự.
    public const int MaxMemoLength = 25;
    private const string NapasGuid = "A000000727";
    private const string TransferToAccount = "QRIBFTTA";

    // Giữ nguyên chữ tiếng Việt trong nhãn đọc màn hình, chỉ mã hoá ký tự đặc biệt của HTML (" < > &).
    private static readonly System.Text.Encodings.Web.HtmlEncoder LabelEncoder =
        System.Text.Encodings.Web.HtmlEncoder.Create(System.Text.Unicode.UnicodeRanges.All);

    private readonly IConfiguration _config;

    public VietQrService(IConfiguration config) => _config = config;

    public BankInfo? GetBank()
    {
        var bin = _config["Payment:Bank:BankBin"];
        var acc = _config["Payment:Bank:AccountNumber"];
        var name = _config["Payment:Bank:AccountName"];
        if (string.IsNullOrWhiteSpace(bin) || string.IsNullOrWhiteSpace(acc)) return null;
        return new BankInfo
        {
            BankBin = bin.Trim(),
            BankName = _config["Payment:Bank:BankName"] ?? "",
            AccountNumber = acc.Trim(),
            AccountName = name ?? ""
        };
    }

    /// <summary>Nội dung chuyển khoản của một hoá đơn, đúng như được mã hoá trong QR (vd. "TT HD2026120106").</summary>
    public static string MemoFor(string invoiceNumber) => SanitizeMemo("TT " + invoiceNumber);

    /// <summary>Chuỗi VietQR theo tài khoản cấu hình; null khi chưa cấu hình ngân hàng.</summary>
    public string? BuildPayload(decimal amount, string? memo)
    {
        var bank = GetBank();
        return bank == null ? null : Payload(bank.BankBin, bank.AccountNumber, amount, memo);
    }

    /// <summary>
    /// Dựng chuỗi EMVCo: 00 phiên bản, 01 tĩnh (11) / động có số tiền (12), 38 tài khoản thụ hưởng (GUID NAPAS, BIN, số
    /// tài khoản, dịch vụ QRIBFTTA), 53 tiền tệ 704, 54 số tiền, 58 quốc gia, 62/08 nội dung, 63 CRC16-CCITT.
    /// </summary>
    public static string Payload(string bankBin, string accountNumber, decimal? amount, string? memo)
    {
        if (!IsAlnum(bankBin) || !IsAlnum(accountNumber))
            throw new ArgumentException("BIN ngân hàng và số tài khoản chỉ gồm chữ và số.");
        string? amt = amount is > 0
            ? decimal.Round(amount.Value, 0, MidpointRounding.AwayFromZero).ToString("0", CultureInfo.InvariantCulture)
            : null;
        var sb = new StringBuilder()
            .Append(Tlv("00", "01"))
            .Append(Tlv("01", amt == null ? "11" : "12"))
            .Append(Tlv("38", Tlv("00", NapasGuid) + Tlv("01", Tlv("00", bankBin) + Tlv("01", accountNumber))
                              + Tlv("02", TransferToAccount)))
            .Append(Tlv("53", "704"));
        if (amt != null) sb.Append(Tlv("54", amt));
        sb.Append(Tlv("58", "VN"));
        var m = SanitizeMemo(memo);
        if (m.Length > 0) sb.Append(Tlv("62", Tlv("08", m)));
        sb.Append("6304");
        return sb.Append(Crc16(sb.ToString()).ToString("X4")).ToString();
    }

    /// <summary>Bỏ dấu (đ → d), chỉ giữ chữ, số, khoảng trắng; gộp khoảng trắng; cắt còn tối đa 25 ký tự.</summary>
    public static string SanitizeMemo(string? memo)
    {
        if (string.IsNullOrWhiteSpace(memo)) return "";
        var sb = new StringBuilder();
        foreach (var ch in memo.Replace('đ', 'd').Replace('Đ', 'D').Normalize(NormalizationForm.FormD))
        {
            if (char.IsAsciiLetterOrDigit(ch)) sb.Append(ch);
            else if (char.IsWhiteSpace(ch) && sb.Length > 0 && sb[^1] != ' ') sb.Append(' ');
        }
        var s = sb.ToString().Trim();
        return s.Length <= MaxMemoLength ? s : s[..MaxMemoLength].TrimEnd();
    }

    /// <summary>Mã QR dạng SVG co giãn theo khung (viewBox), nhúng thẳng vào trang.</summary>
    public static string Svg(string payload, string label)
    {
        using var gen = new QRCodeGenerator();
        using var data = gen.CreateQrCode(payload, QRCodeGenerator.ECCLevel.M);
        var svg = new SvgQRCode(data).GetGraphic(8, "#000000", "#ffffff", true, SvgQRCode.SizingMode.ViewBoxAttribute);
        svg = svg[svg.IndexOf("<svg", StringComparison.Ordinal)..];
        var attrs = $"<svg role=\"img\" aria-label=\"{LabelEncoder.Encode(label)}\" class=\"qr-svg\"";
        return attrs + svg["<svg".Length..];
    }

    /// <summary>Mã QR dạng PNG cho hoá đơn PDF.</summary>
    public static byte[] Png(string payload)
    {
        using var gen = new QRCodeGenerator();
        using var data = gen.CreateQrCode(payload, QRCodeGenerator.ECCLevel.M);
        return new PngByteQRCode(data).GetGraphic(10);
    }

    /// <summary>CRC-16/CCITT-FALSE (đa thức 0x1021, khởi tạo 0xFFFF) như EMVCo quy định cho trường 63.</summary>
    public static ushort Crc16(string s)
    {
        ushort crc = 0xFFFF;
        foreach (var b in Encoding.ASCII.GetBytes(s))
        {
            crc ^= (ushort)(b << 8);
            for (var i = 0; i < 8; i++)
                crc = (crc & 0x8000) != 0 ? (ushort)((crc << 1) ^ 0x1021) : (ushort)(crc << 1);
        }
        return crc;
    }

    private static string Tlv(string id, string value)
    {
        if (value.Length > 99) throw new ArgumentException($"Trường {id} dài quá 99 ký tự.");
        return id + value.Length.ToString("00", CultureInfo.InvariantCulture) + value;
    }

    private static bool IsAlnum(string s) => s.Length > 0 && s.All(char.IsAsciiLetterOrDigit);

    public class BankInfo
    {
        public string BankBin { get; set; } = "";
        public string BankName { get; set; } = "";
        public string AccountNumber { get; set; } = "";
        public string AccountName { get; set; } = "";
    }
}
