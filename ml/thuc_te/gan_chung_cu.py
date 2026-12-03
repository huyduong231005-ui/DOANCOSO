"""Câu nào gần với sự cố ở chung cư: luật chỉ đọc nội dung người dân viết, không dùng nhãn và không dùng kết quả mô hình."""
import json
import re
import sys
from pathlib import Path

# Việc chỉ có ngoài phố, hoặc do cơ sở sản xuất, kinh doanh, công trình công cộng.
XA = [
    r"đèn (điện )?(đường|chiếu sáng|led|công viên|đỏ|cao áp|pha)|điện (đường|chiếu sáng)|chiếu sáng|cột đèn|trụ đèn|bóng đèn|bóng điện|đèn",
    r"\bcây (?!atm)|cành cây|cắt tỉa|bụi tre",
    r"nhà máy|xưởng|công ty|xí nghiệp|lò (đúc|gạch|mỳ|mì|bánh)|cơ sở (sản xuất|kinh doanh|chế biến|làm|may|chạm|đóng|đá|mây|chăn)|trang trại|chăn nuôi|nuôi (heo|lợn|bò|trâu|vịt|gà)|khu công nghiệp|bãi trung chuyển",
    r"quán|nhà hàng|karaoke (số|tại)|bar\b|club|homestay|khách sạn",
    r"\bsông\b|\bhồ\b|kênh|\bkhe\b|\bhói\b|đập |bờ kè|bãi biển|\bbiển (hải|thuận)|ruộng|đồng ruộng",
    r"\bchợ\b|công viên|phố đi bộ|bến (thuyền|xe)|đại nội|lăng |chùa|\bđình\b|nghĩa trang|mộ |trường (tiểu học|mầm non|thcs|trung học|đại học)|bệnh viện|ga huế|\batm\b",
    r"quốc lộ|tỉnh lộ|ql ?\d|lòng đường|lề đường|tuyến đường|ngập (đường|lụt)|ngập|ứ đọng|thoát nước (cho|của) (tuyến|đường)|vỉa hè|giao thông|đường sắt|đường ray|\bcầu\b",
    r"loa phường|\bmương|trụ điện|cột điện|trung thế|cao thế|500 ?k|trạm biến áp|tuyến điện",
    r"chó|gia súc|bò |dê |trâu",
    r"(đổ|vứt|vất|bỏ|xả) (trộm )?rác|rác.{0,30}(bừa bãi|trái quy định|không đúng nơi)|bãi rác|xà bần|rác thải xây dựng|điểm tập kết|xe (ben|tải|rác)|đốt rác",
]
_XA = [re.compile(x) for x in XA]
CHUNG_CU = re.compile(r"chung cư|căn hộ|toà nhà|tòa nhà|cư dân|ban quản lý (chung|toà|tòa)")


def gan(text):
    t = text.lower()
    return bool(CHUNG_CU.search(t)) or not any(x.search(t) for x in _XA)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ds = [json.loads(x) for x in Path(__file__).with_name("bo_thuc_te.jsonl").read_text(encoding="utf8").splitlines()]
    assert gan("Chung cư bị mất nước, cây đổ ngoài đường") and gan("Nhà em bị rò ống nước") and not gan("Đèn đường không sáng")
    import random
    from collections import Counter
    g = [x for x in ds if gan(x["text"])]
    print(len(g), Counter("/".join(x["category"]) for x in g).most_common(12))
    random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
    for ten, nhom in (("GẦN", g), ("XA", [x for x in ds if not gan(x["text"])])):
        for x in random.sample(nhom, 40):
            print(ten, x["ma"], "/".join(k[:4] for k in x["category"]), "|", x["text"].replace("\n", " ")[:150])
