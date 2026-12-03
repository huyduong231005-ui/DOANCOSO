"""Gửi ca_100.jsonl qua giao diện cư dân của ứng dụng đang chạy (localhost), đọc kết quả trên trang chi tiết, chấm, rồi huỷ.
Cư dân luôn chọn loại "Khác", mức "Thấp" để thấy hệ thống (AI + luật từ khoá) tự xếp lại.

    python chay_app.py gui  <email> <mật khẩu>        # gửi các ca chưa gửi -> ket_qua.jsonl
    python chay_app.py huy  <email> <mật khẩu> [id…]  # huỷ các yêu cầu trong ket_qua.jsonl (và các id thêm)
    python chay_app.py cham                           # in bảng chấm
Đặt BO=kho để chạy bộ ca_kho.jsonl (kết quả ở ket_qua_kho.jsonl).
"""
import html
import http.cookiejar
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
GOC = "http://localhost:5073"
BO = os.environ.get("BO", "100")
CA_FILE = HERE / f"ca_{BO}.jsonl"
KQ = HERE / ("ket_qua.jsonl" if BO == "100" else f"ket_qua_{BO}.jsonl")
LOAI = {"Cấp / thoát nước": "plumbing", "Điện": "electrical", "Thiết bị": "appliance", "Kết cấu": "structural", "Vệ sinh": "cleaning",
        "Côn trùng": "pest", "Mạng / Internet": "network", "Khác": "other"}
MUC = {"Thấp": "low", "Trung bình": "medium", "Cao": "high", "Khẩn cấp": "urgent"}
HUY = 7          # MaintenanceStatus.Cancelled


def doc(p):
    return [json.loads(x) for x in p.read_text(encoding="utf8").splitlines() if x.strip()] if p.exists() else []


class TrinhDuyet:
    def __init__(self):
        self.mo = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

    def lay(self, duong):
        with self.mo.open(GOC + duong, timeout=120) as r:
            return r.geturl(), r.read().decode("utf8")

    def gui(self, duong, du_lieu, trang_co_form):
        ma = re.search(r'name="__RequestVerificationToken" type="hidden" value="([^"]+)"', trang_co_form).group(1)
        body = urllib.parse.urlencode({**du_lieu, "__RequestVerificationToken": ma}).encode()
        with self.mo.open(urllib.request.Request(GOC + duong, body), timeout=120) as r:
            return r.geturl(), r.read().decode("utf8")

    def dang_nhap(self, email, mk):
        _, t = self.lay("/Home/Login")
        url, _ = self.gui("/Home/Login", {"Email": email, "Password": mk, "RememberMe": "false"}, t)
        assert "/Home/Login" not in url, "đăng nhập không được"


def chu(trang):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", trang)))


def doc_chi_tiet(trang):
    c = chu(trang)
    m = re.search(r"Thông tin Loại (.+?) Mức độ (.+?) Nơi xảy ra", c, re.I)
    return {"loai": LOAI.get(m.group(1).strip()), "muc": MUC.get(m.group(2).strip()), "hoi_lai": "Ban quản lý cần thêm thông tin" in c,
            "canh_bao": "Việc nên làm ngay" in c, "trang_thai_huy": "Đã huỷ" in c}


def gui_het(email, mk):
    b = TrinhDuyet()
    b.dang_nhap(email, mk)
    xong = {x["id"] for x in doc(KQ)}
    for ca in doc(CA_FILE):
        if ca["id"] in xong:
            continue
        _, form = b.lay("/Tenant/Maintenance/Create")
        a = time.time()
        url, trang = b.gui("/Tenant/Maintenance/Create", {"Title": f"Thử AI {ca['id']:03d}: " + " ".join(ca["text"].split()[:7]), "Description": ca["text"],
                                                          "Category": "99", "Priority": "0", "CommonArea": "false", "Location": "", "PhotoUrls": ""}, form)
        m = re.search(r"/Details/(\d+)", url)
        assert m, f"ca {ca['id']}: không tạo được yêu cầu ({url})"
        kq = {"id": ca["id"], "yc": int(m.group(1)), "giay": round(time.time() - a, 1), **doc_chi_tiet(trang)}
        with KQ.open("a", encoding="utf8", newline="\n") as f:
            f.write(json.dumps(kq, ensure_ascii=False) + "\n")
        print(ca["id"], kq["yc"], kq["loai"], kq["muc"], "hỏi lại" if kq["hoi_lai"] else "", f"{kq['giay']}s", flush=True)


def huy_het(email, mk, them):
    b = TrinhDuyet()
    b.dang_nhap(email, mk)
    for yc in [x["yc"] for x in doc(KQ)] + them:
        _, t = b.lay(f"/Tenant/Maintenance/Details/{yc}")
        if "Đã huỷ" not in chu(t):
            _, t = b.gui("/Tenant/Maintenance/ChangeStatus", {"id": yc, "status": HUY, "note": ""}, t)
        print(yc, "đã huỷ" if doc_chi_tiet(t)["trang_thai_huy"] else "CHƯA HUỶ", flush=True)


def cham():
    sys.stdout.reconfigure(encoding="utf-8")
    ca = {x["id"]: x for x in doc(CA_FILE)}
    kq = doc(KQ)
    ro = [(ca[k["id"]], k) for k in kq if not ca[k["id"]]["vague"]]
    pt = lambda a, b: f"{a}/{b} ({100 * a / b:.1f}%)"
    print("Đúng loại          ", pt(sum(k["loai"] in c["category"] for c, k in ro), len(ro)))
    print("Đúng mức           ", pt(sum(k["muc"] == c["priority"] for c, k in ro), len(ro)))
    ng = [(c, k) for c, k in ro if c["dangerous"] is True]
    an = [(c, k) for c, k in ro if c["dangerous"] is False]
    print("Nguy hiểm -> Khẩn cấp", pt(sum(k["muc"] == "urgent" for c, k in ng), len(ng)))
    print("Không nguy hiểm, không Khẩn cấp", pt(sum(k["muc"] != "urgent" for c, k in an), len(an)))
    mh = [(ca[k["id"]], k) for k in kq if ca[k["id"]]["vague"]]
    print("Mơ hồ -> hỏi lại   ", pt(sum(k["hoi_lai"] for c, k in mh), len(mh)))
    print("Hỏi lại thừa       ", pt(sum(k["hoi_lai"] for c, k in ro), len(ro)))
    print("Thời gian gửi trung bình", round(sum(k["giay"] for k in kq) / len(kq), 1), "giây")
    kieu = sorted({c.get("kieu") for c in ca.values()} - {None})
    for t in kieu:                                    # bộ ca khó: chấm riêng từng kiểu bẫy
        r = [(c, k) for c, k in ro if c["kieu"] == t]
        if r:
            d = [(c, k) for c, k in r if c["dangerous"] is not None]
            print(f"  {t:16} loại {pt(sum(k['loai'] in c['category'] for c, k in r), len(r)):16} "
                  f"nguy hiểm đúng {pt(sum((k['muc'] == 'urgent') == c['dangerous'] for c, k in d), len(d)) if d else '–'}")
    print("\nCa sai:")
    for c, k in ro:
        sai = [s for s, d in (("loại", k["loai"] in c["category"]), ("mức", k["muc"] == c["priority"]),
                              ("nguy hiểm", c["dangerous"] is None or (k["muc"] == "urgent") == c["dangerous"])) if not d]
        if sai:
            print(f"  {c['id']:3} {'/'.join(sai):18} nhãn {c['category'][0]}/{c['priority']}{'!' if c['dangerous'] else ''} -> {k['loai']}/{k['muc']} | {c['text'][:80]}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    lenh = sys.argv[1]
    if lenh == "gui":
        gui_het(sys.argv[2], sys.argv[3])
    elif lenh == "huy":
        huy_het(sys.argv[2], sys.argv[3], [int(x) for x in sys.argv[4:]])
    else:
        cham()
