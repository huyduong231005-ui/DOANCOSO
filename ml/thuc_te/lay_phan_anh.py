"""Lấy phản ánh công khai của người dân từ cổng Phản ánh hiện trường Huế (tuongtac.hue.gov.vn) cho mục đích nghiên cứu.

Chậm (4 giây một trang), gặp lỗi thì nghỉ lâu dần, lỗi liên tiếp thì dừng, chỉ giữ nội dung phản ánh, chuyên mục, cơ quan xử lý, ngày và đường dẫn.
Số điện thoại, email, biển số, số nhà, tên người tự xưng được che trước khi ghi. Không lấy ảnh, không lấy tài khoản người gửi.
    python lay_phan_anh.py danh_sach     # -> danh_sach.jsonl
    python lay_phan_anh.py noi_dung      # -> phan_anh.jsonl (chạy lại thì lấy tiếp phần còn thiếu)
"""
import html
import http.cookiejar
import json
import random
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

from gan_nhan import nhan

HERE = Path(__file__).resolve().parent
GOC = "https://tuongtac.hue.gov.vn"
CHUYEN_MUC = {"ha-tang-do-thi-a3": 60, "moi-truong-a1": 60, "dich-vu-hanh-chinh-cong-ich-su-nghiep-a4": 60,
              "rac-thai-a99": 12, "khac-a5": 40, "trat-tu-do-thi-a28": 20}
NGHI = 4.0

class Trinh:
    def __init__(self):
        self.o = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
        self.o.addheaders = [("User-Agent", "Mozilla/5.0 (nghien cuu sinh vien; doc trang cong khai)")]

    def mo(self, duong, du_lieu=None):
        time.sleep(NGHI)
        d = urllib.parse.urlencode(du_lieu).encode() if du_lieu else None
        return self.o.open(GOC + urllib.parse.quote(duong, safe="/%?=&"), d, timeout=40).read().decode("utf8", "ignore")


def chu(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def che(s):
    s = re.sub(r"[\w.+-]+@[\w-]+\.\w+", "[email]", s)
    s = re.sub(r"(?<!\d)(?:\+?84|0)(?:[ .-]?\d){8,10}(?!\d)", "[số điện thoại]", s)
    s = re.sub(r"\b\d{2}[A-Z]\d?[ -]?\d{3}[. ]?\d{2}\b", "[biển số]", s)
    s = re.sub(r"(?i)\b(số nhà|nhà số|số|kiệt|ngõ|hẻm|lô|thửa|căn)\s+\d+[\w/.-]*", r"\1 [số]", s)
    s = re.sub(r"\b\d+[A-Z]?(?:/\d+[A-Z]?)+\b", "[số]", s)
    s = re.sub(r"\b(Tôi tên là|Tôi tên|Tên tôi là|Em tên là|Tôi là|Người gửi:?|Họ tên:?)\s+(?:[A-ZĐÀ-Ỹ][a-zđà-ỹ]+\s?){2,4}", r"\1 [tên] ", s)
    s = re.sub(r"\b\d{1,4}[A-Z]?\s+(?=[A-ZĐ][a-zđà-ỹ]+ [A-ZĐ])", "[số] ", s)      # "89 Phùng Hưng"
    return re.sub(r"\b(ông|bà|anh|chị)\s+((?:[A-ZĐÀ-Ỹ][a-zđà-ỹ]+\s?){2,4})", r"\1 [tên] ", s)


def danh_sach():
    t, ra = Trinh(), {}
    for cm, so_trang in CHUYEN_MUC.items():
        duong = f"/chuyen-muc/{cm}.html"
        s = t.mo(duong)
        for trang in range(1, so_trang + 1):
            truoc = len(ra)
            for m in re.finditer(r"PhanAnhLV_TieuDe'><a href='(/phan-anh/[^']+a(\d+)\.html)'>(.*?)</a></div>"
                                 r"<div class='PhanAnhLV_NoiDung'>(.*?)</div>.*?PhanAnh_ThoiGian'>(.*?)</span>", s, re.S):
                ra.setdefault(m.group(2), {"ma": m.group(2), "duong_dan": GOC + m.group(1), "chuyen_muc": cm.rsplit("-a", 1)[0],
                                           "tieu_de": chu(m.group(3)), "doan": chu(m.group(4)), "ngay": chu(m.group(5))})
            if len(ra) == truoc and trang > 1:
                break
            nut = re.search(rf"__doPostBack\(&#39;([^&]+)&#39;,&#39;&#39;\)\">{trang + 1}</a>", s)                 or re.search(r"__doPostBack\(&#39;([^&]+)&#39;,&#39;&#39;\)\">(?:&gt;){3}</a>|__doPostBack\(&#39;([^&]+)&#39;,&#39;&#39;\)\">>>></a>", s)
            if not nut:
                break
            an = dict(re.findall(r'<input type="hidden" name="([^"]+)"[^>]*?value="([^"]*)"', s))
            s = t.mo(duong, {**{k: html.unescape(v) for k, v in an.items()}, "__EVENTTARGET": next(g for g in nut.groups() if g), "__EVENTARGUMENT": ""})
        print(cm, trang, "trang, tổng", len(ra), flush=True)
        (HERE / "danh_sach.jsonl").write_text("".join(json.dumps({**x, "tieu_de": che(x["tieu_de"]), "doan": che(x["doan"])}, ensure_ascii=False) + "\n"
                                                      for x in ra.values()), encoding="utf8")


def chon(ds):
    """Mọi phản ánh trong phạm vi (gan_nhan), xáo trộn với hạt giống cố định để lấy được một phần vẫn đại diện."""
    # bài về chung cư, thang máy luôn giữ: đúng bối cảnh đề tài, nhãn rà tay
    ra = [x for x in ds if nhan(x["tieu_de"], x["ma"]) or re.search("chung cư|thang máy|căn hộ", (x["tieu_de"] + x["doan"]).lower())]
    random.Random(20261129).shuffle(ra)
    print("trong phạm vi", len(ra), flush=True)
    return ra


def noi_dung():
    ds = {}
    for f in ("tim_kiem.jsonl", "danh_sach.jsonl"):       # trùng thì lấy bản ở trang chuyên mục (có ngày)
        for x in map(json.loads, (HERE / f).read_text(encoding="utf8").splitlines()):
            ds[x["ma"]] = x
    ds = list(ds.values())
    ra = HERE / "phan_anh.jsonl"
    xong = {json.loads(x)["ma"] for x in ra.read_text(encoding="utf8").splitlines()} if ra.exists() else set()
    t, loi = Trinh(), 0
    with open(ra, "a", encoding="utf8", newline="\n") as f:
        for k, x in enumerate(chon(ds), 1):
            if x["ma"] in xong:
                continue
            try:
                s = t.mo(x["duong_dan"].replace(GOC, ""))
                loi = 0
            except Exception as e:
                loi += 1
                print("lỗi", x["ma"], e, flush=True)
                if loi >= 8:
                    sys.exit("trang báo lỗi 8 lần liền, dừng")
                time.sleep(60 * loi)          # trang đang quá tải hoặc giới hạn: nghỉ lâu dần rồi mới hỏi tiếp
                continue
            d = chu(re.sub(r"<script.*?</script>|<style.*?</style>", " ", s, flags=re.S))
            m = re.search(r"(.{15,4000}?)\s*Lượt xem:", d, re.S)
            td = html.unescape(re.sub(r"\.\.\.$", "", x["tieu_de"]))
            # phần trước "Lượt xem" còn lẫn menu: cắt từ đầu đoạn trích ở trang danh sách
            than = che(m.group(1)) if m else ""
            mau = che(x["doan"]).rstrip(". ")[:25]
            vt = than.rfind(mau) if mau else -1
            ngay = re.search(r"Ngày gửi:\s*([\d:]+ [\d/]+)", d)
            coq = re.search(r"Kết quả xử lý\s+(.{3,90}?)\s+(?:Kính gửi|Chào|Căn cứ|Ngày)", d)
            f.write(json.dumps({**x, "ngay": x["ngay"] or (ngay and ngay.group(1)), "tieu_de": td, "noi_dung": than[vt:] if vt >= 0 else None,
                                "co_quan": coq.group(1) if coq else None}, ensure_ascii=False) + "\n")
            f.flush()
            if k % 100 == 0:
                print(k, flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    {"danh_sach": danh_sach, "noi_dung": noi_dung}[sys.argv[1]]()
