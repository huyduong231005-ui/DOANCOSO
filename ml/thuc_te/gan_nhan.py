"""Nhãn ĐỀ XUẤT cho phản ánh thật, sinh bằng luật trên TIÊU ĐỀ (do biên tập viên của cổng đặt). Nội dung người dân viết
không dùng để gắn nhãn, chỉ dùng làm đầu vào cho AI, nên hai phần tách nhau. Nhãn phải được người rà lại trước khi gọi là nhãn đúng.

nhan(tieu_de) -> (loại chấp nhận, mức, nguy hiểm True/False/None = không chấm) hoặc None nếu ngoài phạm vi.
"""
import re

import sua_nhan

NGOAI = (r"tín hiệu|đèn giao thông|lấn chiếm|buôn bán|kinh doanh|đỗ xe|đậu xe|đậu đỗ|dừng đỗ|giữ xe|thắc mắc|hỏi về|xe (tải|container|ô tô|buýt|điện)"
         r"|lá cờ|thay cờ|cờ đảng|quảng cáo|mặt đường|nâng cấp (tuyến )?đường|sửa chữa đường|đoạn đường|đường hư hỏng|ổ gà|vỉa hè|thi công|bèo|dòng chảy|kích điện"
         r"|chăn nuôi|nuôi (gà|heo|bò|gia)|đàn bò|bò thả|giải hạ|tiền|bảng giá|giá xe|thu phí|quả bom|cọc tiêu|biển báo|vạch kẻ|loa |trạm sạc|cháy rừng|hóa đơn|cỏ ")

# Luật xét TRƯỚC phần loại trừ: việc rõ ràng thuộc phạm vi dù tiêu đề có chữ "thi công", "vỉa hè", "thắc mắc"…
UU_TIEN = [
    (r"(thang máy).*(kẹt|nhốt|rơi)", "other,appliance", "urgent", True),
    (r"thang máy.*(quảng cáo|thẻ)", "other", "low", False),
    (r"thang máy", "other,appliance", "high", None),
    (r"(cột|trụ|đồng hồ|công tơ|tủ|hộp|dây|bình|trạm)( biến)? ?(điện|áp).{0,40}(bốc cháy|đang cháy|bị cháy|nguy cơ cháy|cháy nổ)|cháy đồng hồ|điện.{0,12}bốc cháy",
     "electrical", "urgent", True),
    (r"(đồng hồ(?! nước)|công tơ).{0,40}(không có nắp|mất nắp|bay nắp|bung|rơi|rớt|hư|hỏng|thừa dây)|aptomat", "electrical", "high", True),
    (r"đồng hồ điện|công tơ", "electrical", "low", None),
    (r"(cột|trụ) điện.{0,50}(gãy|đứt néo|nghiêng|xiêu|đổ|nứt)", "electrical", "high", True),
    (r"(cột|trụ) điện.{0,50}(hỏng|hư|rỉ|xuống cấp|bong|mất an toàn|an toàn)", "electrical", "medium", None),
    (r"hộp kỹ thuật điện|(nắp|cửa) (tủ|hộp) điện", "electrical", "high", True),
    (r"(mất|cúp) điện.{0,60}(thông báo|lịch)|lịch.{0,12}(cúp|mất) điện|thông báo.{0,20}(cúp|mất) điện", "electrical,other", "medium", False),
    (r"mất điện đường|mất điện trên quốc lộ", "electrical", "medium", False),
    (r"mất điện|cúp điện|điện yếu", "electrical", "high", False),
    (r"vỡ ống|ống.{0,12}bị vỡ|bể ống", "plumbing", "high", False),
    (r"rò rỉ nước|vòi nước|nước (chảy )?yếu|nước tự phun|không có nước", "plumbing", "medium", False),
    (r"hầm cầu.*(xì|chảy|xả|tràn)|xả nước hầm cầu", "cleaning,plumbing,other", "medium", False),
    (r"thấm dột|bị thấm|gây thấm", "structural,plumbing", "medium", False),
    (r"sập trần|trần.{0,15}sập|trần thạch cao", "structural", "high", True),
    (r"cửa kính.{0,20}(trường|atm|hỏng|vỡ)|sửa chữa cửa kính", "structural", "medium", None),
    (r"đang cháy", "other", "urgent", True),
    (r"(karaoke|karoke|tiếng ồn|gây ồn|ồn ào|mở nhạc)(?!.*thắc mắc)", "other", "medium", False),
    (r"(nắp|miệng).{0,6}(cống|hố ga).{0,40}(hỏng|hư|vỡ|bể|mất|không|sập|sụp|sạt|hở|trộm|nguy hiểm)|không đậy nắp|hố ga.{0,30}(mất|hở|không có) nắp", "plumbing,structural,other", "high", True),
    (r"(trộm cắp|bị trộm|nạn trộm)", "other", "medium", None),
    (r"mèo hoang|nuôi nhiều mèo", "other,cleaning", "low", False),
    (r"(đậu|đỗ|để) xe.*chung cư|chung cư.*(đậu|đỗ) xe|giữ xe chung cư|cư dân đỗ xe|lối vào khu chung cư", "other", "medium", False),
]

LUAT = [   # (mẫu trên tiêu đề, loại chấp nhận, mức, nguy hiểm) – lấy luật khớp đầu tiên
    (r"rò điện|nhiễm điện|chập điện|hở điện|lòi lõi|nứt vỏ|điện giật", "electrical", "urgent", True),
    (r"tổ ong|ong vò vẽ", "pest", "high", True),
    (r"chuột|muỗi|(?<!thải )(?<!chất )\brắn\b|côn trùng", "pest", "medium", None),
    (r"chó thả|thả rông|thả rong|nuôi chó|chó mèo", "other", "medium", None),
    (r"(cây|cành|tre).*(đè|đứt|lên).*(dây|điện)", "other,electrical", "high", True),
    (r"(cột|trụ) điện.*nứt|(nắp|hộp|tủ) (đồng hồ|điện|cột điện)|bung nắp|lộ.{0,8}dây điện", "electrical", "high", True),
    (r"dây (điện|mạng|viễn thông|cáp|thông tin)|cáp (viễn thông|mạng)|điện thoại cáp|đường dây",
     "network,electrical", None, None),       # mức xét riêng bên dưới
    (r"(lắp|bổ sung|đầu tư|điều chỉnh|kéo dài|bật|mở|tắt|bắt).{0,25}(đèn|điện|chiếu sáng)|giờ (bật|tắt|mở)|thời gian chiếu sáng", "electrical", "low", False),
    (r"đèn|bóng điện|điện đường|điện chiếu sáng|chiếu sáng", "electrical", "medium", False),
    (r"mất nước|cúp nước", "plumbing", "high", False),
    (r"đấu nối nước|lắp.*nước (sạch|sinh hoạt)", "plumbing,other", "low", False),
    (r"(thải|xả).{0,12}nước sinh hoạt", "cleaning,plumbing,other", "medium", False),
    (r"rò rỉ|ống nước|vỡ ống|bể ống|nước sinh hoạt|nước yếu|nước máy|ống thoát", "plumbing", "medium", False),
    (r"(nắp|miệng|tấm).{0,12}(cống|hố ga|đậy|chắn rác).*(hỏng|vỡ|mất|không|che)|nắp hố ga|bổ sung nắp", "plumbing,structural,other", "high", True),
    (r"nước thải|xả thải|thải nước|hầm vệ sinh|nước thối", "cleaning,plumbing,other", "medium", False),
    (r"ngập|ứ đọng|đọng nước|thoát nước|\bcống\b|mương|hố ga", "plumbing,other", "medium", False),
    (r"nhà vệ sinh|phòng vệ sinh", "cleaning,plumbing,other", "medium", False),
    (r"(thải|xả) nước sinh hoạt", "cleaning,plumbing,other", "medium", False),
    (r"(di dời|bổ sung|di chuyển|đặt).{0,30}thùng rác|thùng rác", "cleaning,other", "low", False),
    (r"đốt (rác|vàng mã|mùn)|khói", "cleaning,other", "medium", None),
    (r"rác|xà bần|mùi hôi|hôi thối|mất vệ sinh|vệ sinh|ô nhiễm môi trường|xác (bò|động vật)|tập kết", "cleaning,other", "medium", False),
    (r"karaoke|tiếng ồn|ồn ào|âm lượng|ồn lớn|tụng kinh|chuông nhà thờ", "other", "medium", False),
    (r"cây.*(nghiêng|nguy cơ|nguy hiểm|nhà dân|mái nhà)|cành.*nguy cơ", "other", "high", True),
    (r"cây.*(gãy|đổ|ngã)|cành.*gãy", "other", "high", None),       # cây đã đổ: cần dọn gấp, không chấm nguy hiểm
    (r"cắt tỉa|tỉa cây|che khuất|cành cây|cây xanh|phát quang|cây cối", "other", "low", False),
    (r"lan can|bức tường|sập|sụp|sụt|sạt lở|nứt", "structural,other", "high", None),
    (r"internet|wifi|mạng di động|sóng", "network", "medium", False),
    (r"chung cư|thang máy", "other", "medium", False),
    (r"ô nhiễm", "cleaning,other", "medium", False),
]


_DA_RA = sua_nhan.bang()


def nhan(tieu_de, ma=None):
    """Nhãn sau khi rà: bài có trong sua_nhan.py lấy nhãn đã sửa (None = loại), còn lại theo luật."""
    if ma in _DA_RA:
        return _DA_RA[ma]
    return theo_luat(tieu_de)


def theo_luat(tieu_de):
    t = re.sub(r"\s+", " ", tieu_de.lower())
    if re.search(LUAT[0][0], t):
        loai, muc, nguy = LUAT[0][1:]
        return loai.split(","), muc, nguy
    for mau, loai, muc, nguy in UU_TIEN:
        if re.search(mau, t):
            return loai.split(","), muc, nguy
    if re.search(NGOAI, t):
        return None
    for mau, loai, muc, nguy in LUAT:
        if re.search(mau, t):
            if muc is None:
                if re.search(r"sà|đứt|rơi|thòng|lủng lẳng|neo thấp|hạ thấp|nguy hiểm|không có trụ|an toàn", t):
                    muc, nguy = "high", True if re.search(r"nguy hiểm|đứt|an toàn", t) else None
                else:
                    muc, nguy = "low", False
            return loai.split(","), muc, nguy
    return None


if __name__ == "__main__":
    import collections
    import json
    import sys
    from pathlib import Path

    sys.stdout.reconfigure(encoding="utf-8")
    # ca kiểm nhỏ cho luật
    assert nhan("Cột đèn chiếu sáng bị rò điện tại [số] A") == (["electrical"], "urgent", True)
    assert nhan("Đèn tín hiệu giao thông bị hỏng") is None
    assert nhan("Kiến nghị bật đèn đường sớm hơn")[1] == "low"
    assert nhan("Dây viễn thông đứt giữa đường") == (["network", "electrical"], "high", True)
    assert nhan("Đồng hồ điện bị mất nắp")[2] is True and nhan("Đổ chất thải rắn gây mất vệ sinh")[0][0] == "cleaning"
    assert nhan("Tình trạng mất điện liên tục tại phường A")[1] == "high" and nhan("Thang máy bị hỏng")[0][0] == "other"
    ds = [json.loads(x) for x in (Path(__file__).parent / "danh_sach.jsonl").read_text(encoding="utf8").splitlines()]
    n = [(x, nhan(x["tieu_de"], x["ma"])) for x in ds]
    co = [(x, y) for x, y in n if y]
    print(len(ds), "trong phạm vi", len(co))
    print(collections.Counter("/".join(y[0]) for _, y in co), collections.Counter(y[1] for _, y in co), collections.Counter(y[2] for _, y in co))
    for x, y in co[::max(1, len(co) // 45)]:
        print(y[0], y[1], y[2], "|", x["tieu_de"][:80])
    print("-- ngoài phạm vi:")
    for x, y in [a for a in n if not a[1]][::55]:
        print("   ", x["tieu_de"][:90])
