using t.Infrastructure.Payments;

namespace t.Tests.Infrastructure;

public class VietQrTests
{
    // Hai chuỗi chuẩn lấy bằng cách giải mã ảnh của img.vietqr.io (ngày 15/12/2026) cho cùng tài khoản thử:
    // có số tiền thì là mã động (010212), không có số tiền là mã tĩnh (010211); "-" trong nội dung bị bỏ.
    [Theory]
    [InlineData(1047000, "TT HD-202612-0106",
        "00020101021238540010A00000072701240006970422011001234567890208QRIBFTTA5303704540710470005802VN62190815TT HD2026120106630437F1")]
    [InlineData(0, "TT HD-1",
        "00020101021138540010A00000072701240006970422011001234567890208QRIBFTTA53037045802VN62100806TT HD16304FAFF")]
    public void Payload_MatchesVietQrIoByteForByte(decimal amount, string memo, string expected)
    {
        Assert.Equal(expected, VietQrService.Payload("970422", "0123456789", amount, memo));
    }

    [Fact]
    public void Crc16_IsCcittFalse()
    {
        Assert.Equal(0x29B1, VietQrService.Crc16("123456789")); // giá trị kiểm tra chuẩn của CRC-16/CCITT-FALSE
    }

    [Theory]
    [InlineData("TT HD-202612-0106", "TT HD2026120106")]
    [InlineData("Thanh toán phí   tháng 12 – căn A-12.05", "Thanh toan phi thang 12 c")]
    [InlineData("Đóng tiền điện", "Dong tien dien")]
    [InlineData("<script>alert(1)</script>", "scriptalert1script")]
    [InlineData("   ", "")]
    [InlineData(null, "")]
    public void SanitizeMemo_KeepsOnlyUnaccentedLettersDigitsSpaces(string? memo, string expected)
    {
        var s = VietQrService.SanitizeMemo(memo);
        Assert.Equal(expected, s);
        Assert.True(s.Length <= VietQrService.MaxMemoLength);
    }

    [Fact]
    public void Payload_RejectsAccountWithSymbols()
    {
        Assert.Throws<ArgumentException>(() => VietQrService.Payload("970422", "0123-456", 1000, "x"));
    }

    [Fact]
    public void Svg_AndPng_AreWellFormed()
    {
        var payload = VietQrService.Payload("970422", "0123456789", 1000, "TT HD1");
        var svg = VietQrService.Svg(payload, "Mã \"QR\" <thử>");
        Assert.StartsWith("<svg role=\"img\" aria-label=\"Mã &quot;QR&quot; &lt;thử&gt;\" class=\"qr-svg\"", svg);
        Assert.Contains("viewBox", svg);
        Assert.DoesNotContain("<script", svg);
        var png = VietQrService.Png(payload);
        Assert.Equal(new byte[] { 0x89, 0x50, 0x4E, 0x47 }, png[..4]);
    }
}
