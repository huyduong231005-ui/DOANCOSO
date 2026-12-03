"""Tìm thêm bài trong toàn kho của cổng Huế bằng ô tìm kiếm, cho các loại sự cố mà trang chuyên mục còn thiếu. Ghi tim_kiem.jsonl."""
import html
import json
import re
import sys
import urllib.parse
from pathlib import Path

import lay_phan_anh as l

HERE = Path(__file__).resolve().parent
# từ khoá -> số trang tối đa (khoảng 17 bài một trang)
TU_KHOA = {"chung cư": 15, "thang máy": 8, "căn hộ": 5, "cư dân": 5, "ban quản lý chung cư": 4, "toà nhà": 4, "mất nước": 10, "nước yếu": 6,
           "nước đục": 5, "vỡ ống nước": 6, "rò rỉ nước": 8, "ống nước": 6, "nước sinh hoạt": 6, "cống nghẹt": 5, "tắc cống": 6, "hầm cầu": 4,
           "nhà vệ sinh": 8, "thấm dột": 4, "mất điện": 10, "cúp điện": 6, "chập điện": 6, "rò điện": 6, "điện giật": 4, "nhiễm điện": 4, "cháy nổ": 5,
           "cháy dây điện": 4, "tủ điện": 5, "đồng hồ điện": 5, "đồng hồ nước": 5, "mùi gas": 4, "khói": 6, "trần sập": 4, "bong tróc": 5, "nứt tường": 5,
           "sập": 4, "lan can": 5, "cửa kính": 3, "kính vỡ": 4, "mất internet": 4, "wifi": 5, "mạng yếu": 4, "sóng điện thoại": 5, "dây mạng": 5, "chuột": 6,
           "muỗi": 5, "gián": 3, "tổ ong": 8, "rắn": 4, "chó thả rông": 4, "mèo": 4, "ruồi": 4, "rác tồn đọng": 5, "mùi hôi": 8, "tiếng ồn": 8, "karaoke": 5,
           "trộm": 5, "an ninh trật tự": 4, "bãi giữ xe": 4, "hầm giữ xe": 3, "máy lạnh": 4, "điều hòa": 4, "hồ bơi": 4, "đồ chơi trẻ em": 4, "xích đu": 3,
           "máy tập thể dục": 5, "nắp cống": 8, "nắp hố ga": 6, "cây đổ": 6, "cây ngã": 5, "báo cháy": 3, "phòng cháy": 5, "bình chữa cháy": 3, "đèn cầu thang": 3,
           "đèn hành lang": 3, "hóa đơn tiền nước": 5, "hóa đơn tiền điện": 5, "phí quản lý": 4, "ngập nước": 5}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ra, f = {}, HERE / "tim_kiem.jsonl"
    xong = set()
    if f.exists():
        for x in map(json.loads, f.read_text(encoding="utf8").splitlines()):
            ra[x["ma"]] = x
            xong.add(x["tu_khoa"])
    for q, so_trang in TU_KHOA.items():
        if q in xong:
            continue
        t = l.Trinh()
        an_ = lambda s: {k: html.unescape(v) for k, v in re.findall(r'<input type="hidden" name="([^"]+)"[^>]*?value="([^"]*)"', s)}
        s, duong, gui = t.mo("/default"), "/default", {"txtTuKhoa": q, "btnTim": "Tìm"}
        moi = 0
        for trang in range(1, so_trang + 1):
            s = t.mo(duong, {**an_(s), **gui})
            for m in re.finditer(r"TimKiem_TieuDe'><a href='(/phan-anh/[^']+a(\d+)\.html)'>(.*?)</a></div><div class='TimKiem_NoiDung'>(.*?)</div>", s, re.S):
                td, doan = l.chu(m.group(3)), l.chu(m.group(4))
                # ô tìm kiếm trả cả bài chỉ khớp một chữ: chỉ giữ bài có đủ cụm từ
                if q in (td + " " + doan).lower() and m.group(2) not in ra:
                    ra[m.group(2)] = {"ma": m.group(2), "duong_dan": l.GOC + m.group(1), "chuyen_muc": "tìm: " + q, "tieu_de": l.che(td),
                                      "doan": l.che(doan), "ngay": None, "tu_khoa": q}
                    moi += 1
            nut = re.search(rf"__doPostBack\(&#39;([^&]+)&#39;,&#39;&#39;\)\">{trang + 1}</a>", s) \
                or re.search(r"__doPostBack\(&#39;([^&]+)&#39;,&#39;&#39;\)\">>>></a>", s)
            if not nut:
                break
            duong, gui = "/tim-kiem.html", {"__EVENTTARGET": nut.group(1), "__EVENTARGUMENT": ""}
        print(q, trang, "trang, mới", moi, "tổng", len(ra), flush=True)
        f.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in ra.values()), encoding="utf8")


if __name__ == "__main__":
    main()
