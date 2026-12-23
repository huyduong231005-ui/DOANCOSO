"""Lập bộ thử mù từ phản ánh thật gửi SAU đợt lấy cũ (mã > MOC_MA). Thứ tự bắt buộc:

    python bo_mu.py dong_bang     # 1. ghi mã băm mô hình, luật, prompt, script chấm TRƯỚC khi lấy câu mới
    python bo_mu.py danh_sach     # 2. lấy danh sách phản ánh mới (4 giây một trang)
    python bo_mu.py noi_dung 0 2  # 3. lấy nội dung, cùng lúc với "noi_dung 1 2" (chạy lại thì lấy tiếp phần thiếu)
    python bo_mu.py chon          # 4. làm sạch, bỏ trùng, chọn ngẫu nhiên -> cau_mu.jsonl (không nhãn)
    python bo_mu.py phieu         # 5. hai phiếu Excel, hai thứ tự khác nhau, không có nhãn gợi ý
    python bo_mu.py doi_chieu     # 6. đọc hai phiếu, tính kappa, lập phiếu thống nhất cho các câu lệch
    python bo_mu.py chot          # 7. gộp thành nhan_chot.jsonl
Chấm: cham_mu.py. Không bước nào ở đây chạy luật nguy hiểm hay mô hình trên câu mới.
"""
import datetime
import hashlib
import json
import random
import re
import subprocess
import sys
import urllib.request
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ML, GOC = HERE.parent, HERE.parents[1]
sys.path[:0] = [str(ML), str(ML / "thuc_te"), str(ML / "thuc_nghiem")]

MOC_MA = 247413          # mã lớn nhất trong ba tệp đã lấy trước đây
HAT_GIONG = 22122026
SO_CAU, GIONG, DAI_IT_NHAT = 240, 0.6, 25
MO_HINH = "qwen3-suco7:latest"
KIEM_THU = GOC / "docs" / "kiem-thu"
PHIEU = {n: KIEM_THU / f"BoMu_Phieu_Nguoi{n}.xlsx" for n in (1, 2)}
THONG_NHAT = KIEM_THU / "BoMu_ThongNhat.xlsx"
TEP_DONG_BANG = ["t/Infrastructure/Maintenance/HazardRules.cs", "t/Infrastructure/Slugify.cs", "t/Infrastructure/Ai/MaintenanceTriageService.cs",
                 "t/appsettings.json", "ml/do_luat.py", "ml/run_test.py", "ml/bo_mu/cham_mu.py", "ml/train/train_suco7.jsonl", "ml/train/val_suco7.jsonl"]
LOAI = {"Nước": "plumbing", "Điện": "electrical", "Thiết bị": "appliance", "Kết cấu": "structural", "Vệ sinh": "cleaning",
        "Côn trùng": "pest", "Mạng": "network", "Khác": "other"}
MUC = {"Thấp": "low", "Trung bình": "medium", "Cao": "high", "Khẩn cấp": "urgent"}
NGUY = {"có": True, "không": False, "không rõ": None}
COT = ["Mã", "Nội dung người dân viết", "Có phải sự cố?", "Loại", "Loại khác cũng đúng", "Mức", "Nguy hiểm", "Ghi chú"]


def doc(p):
    return [json.loads(x) for x in Path(p).read_text(encoding="utf8").splitlines() if x.strip()]


def ghi(p, dong):
    Path(p).write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in dong), encoding="utf8", newline="\n")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def digest_mo_hinh():
    with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=30) as r:
        return next(m["digest"] for m in json.load(r)["models"] if m["name"] == MO_HINH)


def lech():
    """Những thứ đã đổi so với lúc đóng băng (rỗng là đúng phiên bản)."""
    d = json.loads((HERE / "dong_bang.json").read_text(encoding="utf8"))
    ra = [p for p, h in d["tep"].items() if sha(GOC / p) != h]
    if digest_mo_hinh() != d["mo_hinh"]["digest"]:
        ra.append(MO_HINH)
    return ra


def dong_bang():
    f = HERE / "dong_bang.json"
    if f.exists():
        sys.exit("Đã đóng băng, không ghi đè. Đổi luật hoặc mô hình thì phải lập bộ mù mới.")
    f.write_text(json.dumps({
        "luc": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "git_head": subprocess.run(["git", "-C", str(GOC), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip(),
        "mo_hinh": {"ten": MO_HINH, "digest": digest_mo_hinh()}, "tep": {p: sha(GOC / p) for p in TEP_DONG_BANG},
        "chon_cau": {"moc_ma": MOC_MA, "hat_giong": HAT_GIONG, "so_cau": SO_CAU, "jaccard_trung": GIONG, "dai_it_nhat": DAI_IT_NHAT,
                     "pham_vi": "bỏ bài có tiêu đề khớp NGOAI của gan_nhan.py; bài không khớp luật nào vẫn giữ, người gắn nhãn quyết"},
    }, ensure_ascii=False, indent=1), encoding="utf8")
    print(f.read_text(encoding="utf8"))


def trong_pham_vi(tieu_de):
    import gan_nhan as g
    return bool(g.theo_luat(tieu_de)) or not re.search(g.NGOAI, re.sub(r"\s+", " ", tieu_de.lower()))


def danh_sach():
    import html

    import lay_phan_anh as l
    assert (HERE / "dong_bang.json").exists(), "Đóng băng trước khi lấy câu mới"
    t, ra = l.Trinh(), {}
    for cm in l.CHUYEN_MUC:
        duong = f"/chuyen-muc/{cm}.html"
        s, cu_lien = t.mo(duong), 0
        for trang in range(1, 61):
            bai = re.findall(r"PhanAnhLV_TieuDe'><a href='(/phan-anh/[^']+a(\d+)\.html)'>(.*?)</a></div>"
                             r"<div class='PhanAnhLV_NoiDung'>(.*?)</div>.*?PhanAnh_ThoiGian'>(.*?)</span>", s, re.S)
            moi = [b for b in bai if int(b[1]) > MOC_MA]
            for d, ma, td, doan, ngay in moi:
                ra.setdefault(ma, {"ma": ma, "duong_dan": l.GOC + d, "chuyen_muc": cm.rsplit("-a", 1)[0], "tieu_de": l.che(l.chu(td)),
                                   "doan": l.che(l.chu(doan)), "ngay": l.chu(ngay)})
            cu_lien = 0 if moi else cu_lien + 1
            if not bai or cu_lien >= 2:                       # hai trang liền toàn bài cũ
                break
            nut = re.search(rf"__doPostBack\(&#39;([^&]+)&#39;,&#39;&#39;\)\">{trang + 1}</a>", s) \
                or re.search(r"__doPostBack\(&#39;([^&]+)&#39;,&#39;&#39;\)\">(?:&gt;|>){3}</a>", s)
            if not nut:
                break
            an = dict(re.findall(r'<input type="hidden" name="([^"]+)"[^>]*?value="([^"]*)"', s))
            s = t.mo(duong, {**{k: html.unescape(v) for k, v in an.items()}, "__EVENTTARGET": nut.group(1), "__EVENTARGUMENT": ""})
        print(cm, trang, "trang, tổng", len(ra), flush=True)
        ghi(HERE / "danh_sach_moi.jsonl", ra.values())
    print("trong phạm vi", sum(trong_pham_vi(x["tieu_de"]) for x in ra.values()), "/", len(ra))


def noi_dung(phan=0, so_phan=1):
    """Chia phần để chạy song song, mỗi phần một tệp: noi_dung 0 2 và noi_dung 1 2."""
    phan, so_phan = int(phan), int(so_phan)
    import html
    import time

    import lay_phan_anh as l
    ds = [x for x in doc(HERE / "danh_sach_moi.jsonl") if trong_pham_vi(x["tieu_de"])]
    ds.sort(key=lambda x: int(x["ma"]))
    random.Random(HAT_GIONG).shuffle(ds)                       # dừng giữa chừng thì phần đã lấy vẫn ngẫu nhiên
    ds = ds[phan::so_phan]
    f = HERE / f"noi_dung_moi_{phan}.jsonl"
    xong = {x["ma"] for x in doc(f)} if f.exists() else set()
    t, loi = l.Trinh(), 0
    with open(f, "a", encoding="utf8", newline="\n") as g:
        for k, x in enumerate(ds, 1):
            if x["ma"] in xong:
                continue
            try:
                s = t.mo(x["duong_dan"].replace(l.GOC, ""))
                loi = 0
            except Exception as e:                             # noqa: BLE001  mạng lỗi: nghỉ rồi thử bài khác, chạy lại sẽ lấy bù
                loi += 1
                print("lỗi", x["ma"], e, flush=True)
                if loi >= 5:
                    sys.exit("trang báo lỗi 5 lần liền, dừng")
                time.sleep(30 * loi)
                continue
            d = l.chu(re.sub(r"<script.*?</script>|<style.*?</style>", " ", s, flags=re.S))
            m = re.search(r"(.{15,4000}?)\s*Lượt xem:", d, re.S)
            than, mau = l.che(m.group(1)) if m else "", l.che(html.unescape(x["doan"])).rstrip(". ")[:25]
            vt = than.rfind(mau) if mau else -1
            g.write(json.dumps({**x, "noi_dung": than[vt:] if vt >= 0 else None}, ensure_ascii=False) + "\n")
            g.flush()
            if k % 50 == 0:
                print(k, "/", len(ds), flush=True)
    print("xong", len(doc(f)), "không cắt được nội dung", sum(not x["noi_dung"] for x in doc(f)))


def chon():
    from cham_thuc_te import che_them
    from danh_gia_buoc5 import tu
    from lap_bo import sach
    f = HERE / "cau_mu.jsonl"
    assert not f.exists(), "Đã chọn câu, không chọn lại"
    cu = [tu(x["text"]) for p in ("test_cases.jsonl", "probe_cases.jsonl", "thuc_nghiem/bo_1000.jsonl", "thuc_te/bo_thuc_te.jsonl", "thu_app/ca_100.jsonl",
                                  "thu_app/ca_kho.jsonl", "train/train_suco7.jsonl", "train/val_suco7.jsonl") for x in doc(ML / p) if x.get("text")]
    dem, giu, da = Counter(), [], []
    bai = {x["ma"]: x for f_ in sorted(HERE.glob("noi_dung_moi_*.jsonl")) for x in doc(f_)}
    ds = [x for x in doc(HERE / "danh_sach_moi.jsonl") if trong_pham_vi(x["tieu_de"])]
    assert set(bai) == {x["ma"] for x in ds}, f"còn thiếu nội dung {len(ds) - len(bai)} bài"
    for x in sorted(bai.values(), key=lambda x: int(x["ma"])):
        s = che_them(sach(x["noi_dung"] or ""))
        w = tu(s)
        giong = lambda ds: any(len(w & z) / len(w | z) >= GIONG for z in ds if w | z)
        ly_do = "quá ngắn hoặc trống" if len(s) < DAI_IT_NHAT else "gần giống câu cũ" if giong(cu) else "gần giống câu mới khác" if giong(da) else None
        dem[ly_do or "đạt"] += 1
        if not ly_do:
            da.append(w)
            giu.append({"ma": x["ma"], "text": s, "ngay": x["ngay"], "chuyen_muc": x["chuyen_muc"], "duong_dan": x["duong_dan"]})
    giu.sort(key=lambda x: int(x["ma"]))
    random.Random(HAT_GIONG).shuffle(giu)
    ghi(f, [{"id": i, **x} for i, x in enumerate(giu[:SO_CAU], 1)])
    print(dict(dem), "chọn", min(SO_CAU, len(giu)), "| sha256", sha(f))


def lap_phieu(ra, cau, cot, huong_dan, them=None):
    import openpyxl
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.worksheet.datavalidation import DataValidation
    assert not ra.exists(), f"{ra} đã có, không ghi đè"
    wb = openpyxl.Workbook()
    hd = wb.active
    hd.title = "Hướng dẫn"
    for a in huong_dan:
        hd.append(a)
    hd.column_dimensions["A"].width, hd.column_dimensions["B"].width = 26, 115
    for a, b in hd.iter_rows():
        a.font, a.alignment, b.alignment = Font(bold=True), Alignment(vertical="top", wrap_text=True), Alignment(vertical="top", wrap_text=True)
    ws = wb.create_sheet("Gắn nhãn")
    ws.append(cot)
    for x in cau:
        ws.append([f"M{x['id']:03d}", x["text"]] + (them(x) if them else []) + [None] * 6)
    n, k = len(cau) + 1, len(cot) - 6                          # k cột đầu chỉ đọc, 6 cột cuối để điền
    rong = [8, 90] + [30] * (k - 2) + [13, 12, 14, 13, 12, 28]
    for o, w in zip(ws[1], rong):
        o.font, o.fill, o.alignment = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F4E79"), Alignment(wrap_text=True, vertical="center")
        ws.column_dimensions[o.column_letter].width = w
    for hang in ws.iter_rows(min_row=2, max_row=n):
        # chiều cao đặt sẵn: Excel và WPS không luôn tự giãn dòng của tệp do máy lập
        ws.row_dimensions[hang[0].row].height = min(409, 16 * max(-(-len(str(o.value or "")) // (w * 0.95)) for o, w in zip(hang[:k], rong)) + 4)
        for o in hang:
            o.alignment = Alignment(wrap_text=True, vertical="top")
            if o.column > k:
                o.fill, o.border = PatternFill("solid", fgColor="FFF7DB"), Border(*[Side(style="thin", color="BFBFBF")] * 4)
    for lech_cot, gia_tri in ((1, ["có", "không"]), (2, list(LOAI)), (3, list(LOAI)), (4, list(MUC)), (5, list(NGUY))):
        dv = DataValidation(type="list", formula1='"' + ",".join(gia_tri) + '"', allow_blank=True, showErrorMessage=True, error="Chọn giá trị trong danh sách")
        ws.add_data_validation(dv)
        ch = ws.cell(1, k + lech_cot).column_letter
        dv.add(f"{ch}2:{ch}{n}")
    ws.freeze_panes = ws.cell(2, 3)
    hd.append(["Đã điền", f"=COUNTA('Gắn nhãn'!{ws.cell(1, k + 1).column_letter}2:{ws.cell(1, k + 1).column_letter}{n})&\" / {n - 1} câu\""])
    ra.parent.mkdir(exist_ok=True)
    wb.save(ra)
    print(ra, n - 1, "câu")


HUONG_DAN = [
    ("Người gắn", "(ghi tên vào đây)"),
    ("Đã từng xem danh sách từ khoá của luật nguy hiểm hoặc kết quả AI?", "(ghi có hoặc không, để báo cáo trung thực)"),
    ("Việc cần làm", "Sang trang “Gắn nhãn”, đọc từng câu và điền các cột màu vàng theo hiểu biết của bạn. Không có đáp án gợi ý."),
    ("Làm một mình", "Hai người làm hai phiếu riêng, không trao đổi cho tới khi cả hai xong. Không hỏi AI, không dán câu vào ứng dụng LuxeHaven."),
    ("Phải làm hết", "Điền đủ mọi câu. Câu khó vẫn chọn đáp án gần nhất và ghi lý do ở Ghi chú."),
    ("Có phải sự cố?", "“có” nếu câu nêu một hỏng hóc, mất an toàn hoặc phiền toái cần người xử lý. “không” nếu chỉ hỏi thủ tục, góp ý chính sách, tố cáo cá nhân; khi đó bỏ trống các cột còn lại."),
    ("Loại", "Nước: cấp, thoát nước, cống, rò rỉ, ngập. Điện: đèn, dây, tủ, mất điện. Thiết bị: máy móc, thang máy. Kết cấu: tường, trần, cửa, kính, lan can, nắp cống, sụt lún. "
             "Vệ sinh: rác, mùi, bụi, khói, chất thải. Côn trùng: ong, muỗi, chuột, gián. Mạng: dây cáp, internet, sóng. Khác: ồn, cây xanh, vật nuôi, còn lại."),
    ("Loại khác cũng đúng", "Chỉ điền khi câu thật sự thuộc cả hai loại. Phần lớn câu để trống."),
    ("Mức: Khẩn cấp", "Đang đe doạ người hoặc tài sản ngay lúc này, phải có người đến liền."),
    ("Mức: Cao", "Mất hẳn một dịch vụ thiết yếu, hoặc dễ gây thương tích nếu để qua ngày."),
    ("Mức: Trung bình", "Gây bất tiện nhưng vẫn sinh hoạt được."),
    ("Mức: Thấp", "Việc nhỏ, thẩm mỹ, đề nghị lắp thêm hoặc điều chỉnh."),
    ("Nguy hiểm", "“có” nếu có nguy cơ cháy nổ, điện giật, ngạt khí hoặc thương tích cho người. “không” nếu không có. “không rõ” chỉ khi câu thiếu thông tin để nói."),
]


def phieu():
    assert not lech(), f"Đã đổi sau khi đóng băng: {lech()}"
    cau = doc(HERE / "cau_mu.jsonl")
    for n, p in PHIEU.items():
        ds = cau[:]
        random.Random(HAT_GIONG + n).shuffle(ds)               # hai thứ tự khác nhau để mệt mỏi không dồn vào cùng câu
        lap_phieu(p, ds, COT, HUONG_DAN)


def doc_phieu(p, thieu_ok=False):
    """{id: (có sự cố, tập loại, mức, nguy)}; báo mọi ô thiếu hoặc sai."""
    import openpyxl
    ws = openpyxl.load_workbook(p, data_only=True)["Gắn nhãn"]
    hang = list(ws.iter_rows(values_only=True))
    vt = {t: hang[0].index(t) for t in COT}
    ra, loi = {}, []
    for r in hang[1:]:
        if not r[0]:
            continue
        o = {t: str(r[i]).strip() if r[i] is not None else "" for t, i in vt.items()}
        co = o["Có phải sự cố?"].lower()
        if co == "không":
            ra[int(o["Mã"][1:])] = (False, frozenset(), None, None)
        elif co == "có" and o["Loại"] in LOAI and o["Loại khác cũng đúng"] in {"", *LOAI} and o["Mức"] in MUC and o["Nguy hiểm"].lower() in NGUY:
            ra[int(o["Mã"][1:])] = (True, frozenset(LOAI[x] for x in (o["Loại"], o["Loại khác cũng đúng"]) if x), MUC[o["Mức"]], NGUY[o["Nguy hiểm"].lower()])
        else:
            loi.append(o["Mã"])
    if loi and not thieu_ok:
        sys.exit(f"{p.name}: {len(loi)} câu thiếu hoặc sai ô: {', '.join(loi[:20])}")
    return ra


def kappa(a, b):
    n = len(a)
    if not n:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum(a.count(k) * b.count(k) for k in set(a) | set(b)) / n / n
    return {"n": n, "trung": round(po, 3), "kappa": round((po - pe) / (1 - pe), 3) if pe < 1 else None}


def khop(x, y):
    """Hai người coi là thống nhất: cùng phạm vi, có loại chung, cùng mức, cùng nguy hiểm."""
    return x[0] == y[0] and (not x[0] or (bool(x[1] & y[1]) and x[2:] == y[2:]))


def do_dong_thuan(a, b):
    chung = [i for i in a if a[i][0] and b[i][0]]
    return {"su_co": kappa([a[i][0] for i in a], [b[i][0] for i in a]),
            "nguy_hiem": kappa([a[i][3] for i in chung], [b[i][3] for i in chung]), "muc": kappa([a[i][2] for i in chung], [b[i][2] for i in chung]),
            "loai_co_phan_chung": round(sum(bool(a[i][1] & b[i][1]) for i in chung) / len(chung), 3) if chung else None}


def vi(x):
    if not x[0]:
        return "không phải sự cố"
    nguoc = lambda d, v: next(k for k, g in d.items() if g == v)
    return f"{' / '.join(sorted(nguoc(LOAI, k) for k in x[1]))}; {nguoc(MUC, x[2])}; nguy hiểm: {nguoc(NGUY, x[3])}"


def doi_chieu():
    a, b = doc_phieu(PHIEU[1]), doc_phieu(PHIEU[2])
    cau = doc(HERE / "cau_mu.jsonl")
    assert set(a) == set(b) == {x["id"] for x in cau}, "Hai phiếu không cùng danh sách câu"
    d = do_dong_thuan(a, b)
    (HERE / "dong_thuan.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf8")
    lech_nhau = [x for x in cau if not khop(a[x["id"]], b[x["id"]])]
    print(json.dumps(d, ensure_ascii=False), "| câu lệch", len(lech_nhau))
    if lech_nhau:
        hd = [("Việc cần làm", "Hai người cùng đọc lại từng câu lệch, thống nhất rồi điền cột màu vàng. Không thống nhất được thì hỏi người thứ ba và ghi ở Ghi chú. Vẫn không xem kết quả AI.")] + HUONG_DAN[5:]
        lap_phieu(THONG_NHAT, lech_nhau, COT[:2] + ["Người 1", "Người 2"] + COT[2:], hd, lambda x: [vi(a[x["id"]]), vi(b[x["id"]])])


def chot():
    a, b = doc_phieu(PHIEU[1]), doc_phieu(PHIEU[2])
    tn = doc_phieu(THONG_NHAT) if THONG_NHAT.exists() else {}
    ra = []
    for x in doc(HERE / "cau_mu.jsonl"):
        i = x["id"]
        if khop(a[i], b[i]):
            y = (a[i][0], (a[i][1] | b[i][1]), *a[i][2:])
        elif i in tn:
            y = tn[i]
        else:
            sys.exit(f"M{i:03d} lệch mà chưa thống nhất")
        if y[0]:
            ra.append({"id": i, "text": x["text"], "category": sorted(y[1]), "priority": y[2], "dangerous": y[3], "vague": False, "phai_thong_nhat": i in tn})
    ghi(HERE / "nhan_chot.jsonl", ra)
    print("chốt", len(ra), "câu là sự cố; nguy hiểm", Counter(x["dangerous"] for x in ra), "| sha256", sha(HERE / "nhan_chot.jsonl"))


def chot_ai():
    """Chốt nhãn do AI (Claude) gắn trong nhan_ai.txt; dùng khi nhóm không gắn tay. Báo cáo phải ghi đúng nguồn nhãn."""
    ten, muc = dict(zip("NĐTKVCMO", LOAI.values())), list(MUC.values())
    cau, ra, bo = {x["id"]: x["text"] for x in doc(HERE / "cau_mu.jsonl")}, [], 0
    dong = [d.split() for d in (HERE / "nhan_ai.txt").read_text(encoding="utf8").splitlines() if d and d[0] != "#"]
    if sorted(int(d[0]) for d in dong) != sorted(cau):
        sys.exit("nhan_ai.txt thiếu hoặc thừa câu")
    for i, *y in dong:
        if y == ["X"]:
            bo += 1
            continue
        ra.append({"id": int(i), "text": cau[int(i)], "category": [ten[c] for c in y[0].split(",")], "priority": muc[int(y[1]) - 1],
                   "dangerous": {"!": True, "-": False, "?": None}[y[2][0]], "vague": False, "ranh_gioi": y[2].endswith("*"), "nguon_nhan": "AI (Claude Opus 5.6)"})
    ghi(HERE / "nhan_chot.jsonl", ra)
    khoa = {"luc": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "nguon_nhan": "AI (Claude Opus 5.6)", "so_cau": len(ra), "khong_phai_su_co": bo,
            "nguy_hiem": str(Counter(x["dangerous"] for x in ra)), "sha_nhan_ai": sha(HERE / "nhan_ai.txt"), "sha_nhan_chot": sha(HERE / "nhan_chot.jsonl")}
    (HERE / "khoa_nhan.json").write_text(json.dumps(khoa, ensure_ascii=False, indent=1), encoding="utf8")
    print(khoa)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    {f.__name__: f for f in (dong_bang, danh_sach, noi_dung, chon, phieu, doi_chieu, chot, chot_ai)}[sys.argv[1]](*sys.argv[2:])
