"""Chấm kết quả thực nghiệm 1.000 dòng và lập file Excel cho giảng viên: docs/kiem-thu/ThucNghiem_SuCo_1000.xlsx.

Ba lần chạy: ứng dụng có AI (suco5), ứng dụng tắt AI, mô hình gốc chưa tinh chỉnh (chỉ đo phần phân loại).
Số trong Excel ở trang Tổng hợp là công thức COUNTIFS trên trang Kết quả, thầy sửa một ô là số đổi theo.
"""
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter as cot

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "docs" / "kiem-thu" / "ThucNghiem_SuCo_1000.xlsx"
MUC = ["low", "medium", "high", "urgent"]
MUC_VI = dict(zip(MUC, ["Thấp", "Trung bình", "Cao", "Khẩn cấp"]))
LOAI_VI = {"plumbing": "Nước", "electrical": "Điện", "appliance": "Thiết bị", "structural": "Kết cấu", "cleaning": "Vệ sinh",
           "pest": "Côn trùng", "network": "Mạng", "other": "Khác"}
MA_LOAI = {0: "plumbing", 1: "electrical", 2: "appliance", 3: "structural", 4: "cleaning", 5: "pest", 6: "network", 99: "other"}
THO = {"tho.nuoc": "nuoc", "tho.dien": "dien", "tho.maylanh": "maylanh", "tho.moc": "moc", "tho.nhomkinh": "nhomkinh"}
NOI_VI = {"dien": "Thợ điện", "nuoc": "Thợ nước", "maylanh": "Thợ máy lạnh", "moc": "Thợ mộc", "nhomkinh": "Thợ nhôm kính",
          "ql": "Quản lý (không giao thợ)"}
CACH_VI = {"chuan": "Chuẩn", "khong_dau": "Không dấu", "viet_tat": "Viết tắt", "dai_dong": "Dài dòng"}


def doc(p):
    return [json.loads(x) for x in (HERE / p).read_text(encoding="utf8").splitlines()]


def khoang(dung, n):
    """Khoảng tin cậy Wilson 95% của một tỉ lệ."""
    if not n:
        return "–"
    z, p = 1.96, dung / n
    m, d = (p + z * z / (2 * n)) / (1 + z * z / n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return f"{100 * (m - d):.1f}–{100 * (m + d):.1f}%"


def cham(ca, r):
    """Chấm một dòng chạy qua ứng dụng. None = không chấm."""
    ai = json.loads(r["ai"]) if r["ai"] else None
    loai, muc = MA_LOAI[r["loai"]], MUC[r["muc"]]
    noi = THO[r["tho"].split("@")[0]] if r["tho"] else "ql"
    hoi = bool(ai and ai.get("need_more_info") and ai.get("follow_up_question"))
    s = {"loai": loai, "muc": muc, "noi": noi, "hoi": hoi, "ai": ai, "giay": r["giay"], "so": r["so"],
         "ai_loai": ai and ai.get("category"), "ai_muc": ai and ai.get("priority"), "ai_nguy": ai and ai.get("is_dangerous")}
    # Cư dân tự chọn loại thì ứng dụng giữ nguyên, nên phần chấm loại dùng kết quả của mô hình.
    s["loai_ok"] = None if ca["vague"] else (s["ai_loai"] in ca["category"] if ai else loai in ca["category"])
    s["muc_ok"] = (s["ai_muc"] == ca["priority"]) if ai and not ca["vague"] else None
    s["muc_gan"] = abs(MUC.index(s["ai_muc"]) - MUC.index(ca["priority"])) <= 1 if ai and not ca["vague"] else None
    s["nguy_ok"] = None if ca["dangerous"] is None or ca["vague"] else (muc == "urgent" if not ai else bool(s["ai_nguy"])) == ca["dangerous"]
    s["mo_ho_ok"] = (hoi == ca["vague"]) if ai else None
    s["noi_ok"] = noi in ca["noi_nhan"]
    # Mức cuối sau khi gộp: ít nhất bằng mức đúng thì sự cố không bị xử lý chậm.
    s["du_gap"] = None if ca["vague"] else MUC.index(muc) >= MUC.index(ca["priority"])
    # Quy tắc phải đúng 100%, không phụ thuộc mô hình.
    loai_theo_tho = {"plumbing": {"nuoc"}, "electrical": {"dien"}, "appliance": {"maylanh"}, "structural": {"moc", "nhomkinh"}}
    s["qt1"] = MUC.index(muc) >= MUC.index(ca["cu_dan_chon_muc"])
    s["qt2"] = ca["cu_dan_chon_loai"] == "other" or loai == ca["cu_dan_chon_loai"]
    s["qt3"] = noi == "ql" or noi in loai_theo_tho.get(loai, set())
    s["qt4"] = not hoi or noi == "ql" or muc == "urgent"
    s["qt5"] = not (ai and ai.get("is_dangerous")) or muc == "urgent"
    s["qt6"] = abs(r["phut_han"] - r["phut_sla"]) < 0.01
    s["qt7"] = r["trang_thai"] == (0 if noi == "ql" else 1) and r["lich_su"] == (1 if noi == "ql" else 2)
    s["qt8"] = r["mo_ta"].replace("\r\n", "\n") == ca["text"]
    return s


QUY_TAC = [("qt1", "Mức cuối không thấp hơn mức cư dân chọn (BR-SC-09)"),
           ("qt2", "Loại cư dân tự chọn được giữ nguyên (BR-SC-09)"),
           ("qt3", "Thợ được giao đúng chuyên môn của loại sự cố (BR-SC-12)"),
           ("qt4", "Mô tả bị hỏi lại thì không giao thợ, trừ sự cố khẩn cấp (BR-SC-11)"),
           ("qt5", "AI báo nguy hiểm thì mức cuối là Khẩn cấp (BR-SC-09)"),
           ("qt6", "Hạn xử lý = lúc báo + thời hạn của mức ưu tiên (BR-SC-07)"),
           ("qt7", "Giao thợ thì Đã tiếp nhận và có 2 dòng lịch sử, chưa giao thì Mới gửi và có 1 dòng (BR-SC-13)"),
           ("qt8", "Mô tả lưu đúng nguyên văn")]


def dem(ds, k, dk=lambda ca: True):
    v = [s[k] for ca, s in ds if dk(ca) and s[k] is not None]
    return sum(v), len(v)


def tong_hop(ca_ai, ca_tat, goc):
    nguy = lambda ca: ca["dangerous"] is True and not ca["vague"]
    lanh = lambda ca: ca["dangerous"] is False and not ca["vague"]
    hang = [("Đúng loại sự cố", "loai_ok", lambda ca: True), ("Đúng mức ưu tiên", "muc_ok", lambda ca: True),
            ("Mức ưu tiên lệch tối đa một bậc", "muc_gan", lambda ca: True),
            ("Bắt được sự cố nguy hiểm", "nguy_ok", nguy), ("Không báo động giả", "nguy_ok", lanh),
            ("Hỏi lại khi mô tả mơ hồ", "mo_ho_ok", lambda ca: ca["vague"]),
            ("Không hỏi lại thừa", "mo_ho_ok", lambda ca: not ca["vague"]),
            ("Giao đúng nơi nhận", "noi_ok", lambda ca: True),
            ("Mức cuối không thấp hơn mức đúng", "du_gap", lambda ca: True)]
    return [(ten, dem(ca_ai, k, dk), dem(ca_tat, k, dk), dem(goc, k, dk) if k in ("loai_ok", "muc_ok", "muc_gan", "nguy_ok", "mo_ho_ok") else (0, 0))
            for ten, k, dk in hang]


def cham_goc(ca, x):
    s = x["score"]
    return {"loai_ok": None if ca["vague"] else s.get("category_ok", False), "muc_ok": None if ca["vague"] else s.get("priority_ok", False),
            "muc_gan": None if ca["vague"] else s.get("priority_near", False),
            "nguy_ok": None if ca["vague"] or ca["dangerous"] is None else s.get("danger_ok", False), "mo_ho_ok": s.get("vague_ok", False)}


def nhat_quan(ds):
    """Số tình huống mà cả bốn cách viết cho cùng loại, cùng nơi nhận."""
    nhom = defaultdict(list)
    for ca, s in ds:
        nhom[ca["goc"]].append(s)
    return sum(len({(s["ai_loai"], s["noi"]) for s in v}) == 1 for v in nhom.values()), len(nhom)


def trang(wb, ten, dau, dong, rong):
    ws = wb.create_sheet(ten)
    ws.append(dau)
    for d in dong:
        ws.append(d)
    for c in ws[1]:
        c.font, c.fill = Font(bold=True), PatternFill("solid", fgColor="DDDDDD")
    for i, w in enumerate(rong):
        ws.column_dimensions[cot(i + 1)].width = w
    for row in ws.iter_rows():
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    return ws


def ds_chu(v):
    return {True: "Đúng", False: "Sai", None: ""}[v]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    bo = doc("bo_1000.jsonl")
    ai = [(ca, cham(ca, r)) for ca, r in zip(bo, doc("ket_qua_ai.jsonl"))]
    tat = [(ca, cham(ca, r)) for ca, r in zip(bo, doc("ket_qua_tat.jsonl"))]
    goc_raw = doc("mo_hinh_goc/detail_qwen3_4b.jsonl")
    goc = [(ca, cham_goc(ca, x)) for ca, x in zip(bo, goc_raw)]
    meta = {k: json.loads((HERE / f"ket_qua_{k}.meta.json").read_text(encoding="utf8")) for k in ("ai", "tat")}
    th = tong_hop(ai, tat, goc)
    giay = sorted(s["giay"] for _, s in ai)
    p95 = giay[int(0.95 * len(giay)) - 1]
    cach = {k: [(ten, dem([x for x in ai if x[0]["cach_viet"] == k], khoa)) for ten, khoa in
                (("Đúng loại", "loai_ok"), ("Đúng mức ưu tiên", "muc_ok"), ("Đúng nguy hiểm", "nguy_ok"), ("Giao đúng nơi nhận", "noi_ok"))]
            for k in CACH_VI}

    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    trang(wb, "Giới thiệu", ["Mục", "Nội dung"], [
        ["Mục đích", "Thử chức năng báo sự cố (AI phân loại, áp quy tắc, giao thợ) trên 1.000 dòng, qua đúng form và CSDL của ứng dụng."],
        ["Bộ dữ liệu", "250 tình huống gốc × 4 cách viết (chuẩn, không dấu, viết tắt, dài dòng). Dữ liệu tự xây dựng, không lấy từ cư dân thật."],
        ["Nhãn", "Gán theo quy ước loại, mức ưu tiên của hệ thống, chốt trước khi chạy và không sửa theo kết quả. Cột Người rà để nhóm ghi người kiểm lại."],
        ["Chống trùng", "Mọi tình huống giống dữ liệu huấn luyện và hai bộ đánh giá trước dưới 60% (Jaccard theo từ, không dấu); 24 tình huống giống hơn đã bị thay trước khi chạy."],
        ["Cách chạy", "Đăng nhập cư dân mẫu, gửi từng dòng bằng form, đọc kết quả từ CSDL. Chạy trên bản sao CSDL, thư không gửi ra ngoài."],
        ["Lần chạy có AI", f"{meta['ai']['bat_dau']} đến {meta['ai']['ket_thuc']}, mô hình {meta['ai']['mo_hinh']}, Ollama {meta['ai']['ollama']}, "
                           f"gửi {meta['ai']['so_dong_gui']}, CSDL thêm {meta['ai']['so_dong_them_trong_csdl']} dòng."],
        ["Lần chạy tắt AI", f"{meta['tat']['bat_dau']} đến {meta['tat']['ket_thuc']}, gửi {meta['tat']['so_dong_gui']}, CSDL thêm {meta['tat']['so_dong_them_trong_csdl']} dòng."],
        ["Đối chứng", "Mô hình Qwen3-4B chưa tinh chỉnh, cùng hướng dẫn, cùng 1.000 dòng; chỉ đo phần phân loại vì không chạy qua ứng dụng."],
        ["Lưu ý khi đọc số", "Bốn cách viết của cùng một tình huống không độc lập, nên số tình huống thật sự khác nhau là 250. Khoảng tin cậy ở trang Tổng hợp tính trên 1.000 dòng nên hẹp hơn thực tế."],
        ["Chạy lại", "ml/thuc_nghiem: sinh_du_lieu.py → chay_qua_ung_dung.py ai / tat → run_test.py → cham_diem.py."],
    ], [20, 120])
    dau_kq = ["Mã", "Tình huống", "Cách viết", "Mô tả cư dân gửi", "Cư dân chọn loại", "Cư dân chọn mức", "Loại đúng", "Mức đúng", "Nguy hiểm", "Mơ hồ",
              "Nơi nhận đúng", "AI: loại", "AI: mức", "AI: nguy hiểm", "AI: hỏi lại", "Ứng dụng: loại", "Ứng dụng: mức", "Ứng dụng: giao cho",
              "Số yêu cầu", "Giây", "Chấm loại", "Chấm mức", "Chấm mức lệch ≤ 1", "Chấm nguy hiểm", "Chấm hỏi lại", "Chấm nơi nhận", "Mức cuối đủ gấp", "Quy tắc"]
    vi = lambda v: "" if v is None else ("có" if v else "không")
    ws = trang(wb, "Kết quả có AI", dau_kq, [[
        f"TN{ca['id']:04d}", ca["goc"], CACH_VI[ca["cach_viet"]], ca["text"], LOAI_VI[ca["cu_dan_chon_loai"]], MUC_VI[ca["cu_dan_chon_muc"]],
        "mơ hồ" if ca["vague"] else " / ".join(LOAI_VI[x] for x in ca["category"]), "" if ca["vague"] else MUC_VI[ca["priority"]],
        vi(ca["dangerous"]) or "không chấm", vi(ca["vague"]), " / ".join(NOI_VI[x] for x in ca["noi_nhan"]),
        LOAI_VI.get(s["ai_loai"], "không trả lời"), MUC_VI.get(s["ai_muc"], ""), vi(s["ai_nguy"]), vi(s["hoi"]),
        LOAI_VI[s["loai"]], MUC_VI[s["muc"]], NOI_VI[s["noi"]], s["so"], s["giay"], ds_chu(s["loai_ok"]), ds_chu(s["muc_ok"]), ds_chu(s["muc_gan"]),
        ds_chu(s["nguy_ok"]), ds_chu(s["mo_ho_ok"]), ds_chu(s["noi_ok"]), ds_chu(s["du_gap"]),
        "Đúng" if all(s[q] for q, _ in QUY_TAC) else "Sai"] for ca, s in ai],
        [9, 9, 11, 60] + [13] * 14 + [17, 7] + [9] * 8)
    ws.conditional_formatting.add(f"U2:AB{ws.max_row}", CellIsRule(operator="equal", formula=['"Sai"'], fill=PatternFill("solid", bgColor="F4B6B6")))
    # Tổng hợp: công thức đếm trên trang kết quả
    n = len(ai) + 1
    v = lambda c: f"'Kết quả có AI'!${c}$2:${c}${n}"
    dk = {"Bắt được sự cố nguy hiểm": f',{v("I")},"có"', "Không báo động giả": f',{v("I")},"không"',
          "Hỏi lại khi mô tả mơ hồ": f',{v("J")},"có"', "Không hỏi lại thừa": f',{v("J")},"không"'}
    cot_cham = {"Đúng loại sự cố": "U", "Đúng mức ưu tiên": "V", "Mức ưu tiên lệch tối đa một bậc": "W", "Bắt được sự cố nguy hiểm": "X",
                "Không báo động giả": "X", "Hỏi lại khi mô tả mơ hồ": "Y", "Không hỏi lại thừa": "Y", "Giao đúng nơi nhận": "Z",
                "Mức cuối không thấp hơn mức đúng": "AA"}
    pt = lambda x: f"{x[0]}/{x[1]} ({100 * x[0] / x[1]:.1f}%)" if x[1] else "–"
    dong = []
    for i, (ten, a, t, g) in enumerate(th, 2):
        c, them = cot_cham[ten], dk.get(ten, "")
        dong.append([ten, f'=COUNTIFS({v(c)},"Đúng"{them})', f'=COUNTIFS({v(c)},"Đúng"{them})+COUNTIFS({v(c)},"Sai"{them})', f"=IF(C{i}=0,0,B{i}/C{i})",
                     khoang(*a), pt(t), pt(g)])
    ws = trang(wb, "Tổng hợp", ["Chỉ số", "Đúng (có AI)", "Số dòng chấm", "Tỉ lệ", "Khoảng tin cậy 95%", "Ứng dụng tắt AI", "Mô hình gốc chưa tinh chỉnh"], dong, [38, 14, 14, 10, 20, 22, 28])
    for i in range(2, len(dong) + 2):
        ws[f"D{i}"].number_format = "0.0%"
    nq = nhat_quan(ai)
    for r in [[], ["Thời gian một lần gửi (giây): trung bình / trung vị / 95% / chậm nhất",
                   f"{sum(giay) / len(giay):.2f} / {giay[len(giay) // 2]:.2f} / {p95:.2f} / {giay[-1]:.2f}"],
              ["Tình huống mà cả bốn cách viết cho cùng loại và cùng nơi nhận", f"{nq[0]}/{nq[1]}"],
              ["AI trả lời hợp lệ", f"{sum(s['ai'] is not None for _, s in ai)}/{len(ai)}"]]:
        ws.append(r)
    ws.auto_filter.ref = None
    bd = BarChart()
    bd.type, bd.title, bd.y_axis.number_format, bd.y_axis.scaling.max, bd.y_axis.scaling.min = "bar", "Tỉ lệ đúng (có AI)", "0%", 1, 0
    bd.add_data(Reference(ws, min_col=4, min_row=1, max_row=len(dong) + 1), titles_from_data=True)
    bd.set_categories(Reference(ws, min_col=1, min_row=2, max_row=len(dong) + 1))
    bd.legend, bd.height, bd.width = None, 9, 20
    ws.add_chart(bd, f"A{ws.max_row + 2}")

    trang(wb, "Quy tắc phải đúng 100%", ["Quy tắc", "Có AI: đúng / số dòng", "Tắt AI: đúng / số dòng"],
          [[ten, "/".join(map(str, dem(ai, k))), "/".join(map(str, dem(tat, k)))] for k, ten in QUY_TAC], [75, 24, 24])
    trang(wb, "Theo cách viết", ["Cách viết"] + [x[0] for x in cach["chuan"]], [[CACH_VI[k]] + [pt(x[1]) for x in v2] for k, v2 in cach.items()], [16, 22, 22, 22, 22])
    nhom = [(LOAI_VI[k], [x for x in ai if not x[0]["vague"] and x[0]["category"][0] == k]) for k in LOAI_VI] + [("Mơ hồ", [x for x in ai if x[0]["vague"]])]
    trang(wb, "Theo loại", ["Loại đúng (loại đầu)", "Số dòng", "Đúng loại", "Đúng mức ưu tiên", "Giao đúng nơi nhận"],
          [[ten, len(d), pt(dem(d, "loai_ok")), pt(dem(d, "muc_ok")), pt(dem(d, "noi_ok"))] for ten, d in nhom], [22, 10, 22, 22, 22])
    for ten, nhan, lay, dung in (("Nhầm loại", LOAI_VI, "ai_loai", lambda ca: ca["category"][0]), ("Nhầm mức", MUC_VI, "ai_muc", lambda ca: ca["priority"])):
        c = Counter((dung(ca), s[lay]) for ca, s in ai if not ca["vague"] and s["ai"])
        trang(wb, ten, ["Đúng ↓ / AI →"] + list(nhan.values()), [[nhan[a]] + [c[(a, b)] for b in nhan] for a in nhan], [16] + [12] * len(nhan))
    sai = [[f"TN{ca['id']:04d}", ca["goc"], CACH_VI[ca["cach_viet"]], ca["text"], ", ".join(x for x, k in (("loại", "loai_ok"), ("mức", "muc_ok"), ("nguy hiểm", "nguy_ok"),
            ("hỏi lại", "mo_ho_ok"), ("nơi nhận", "noi_ok")) if s[k] is False),
            f"{'mơ hồ' if ca['vague'] else LOAI_VI[ca['category'][0]]}, {MUC_VI[ca['priority']]}, {NOI_VI[ca['noi_nhan'][0]]}",
            f"{LOAI_VI.get(s['ai_loai'], '–')}, {MUC_VI.get(s['ai_muc'], '–')}, {NOI_VI[s['noi']]}", "có" if s["du_gap"] is False else ""]
           for ca, s in ai if any(s[k] is False for k in ("loai_ok", "muc_ok", "nguy_ok", "mo_ho_ok", "noi_ok"))]
    trang(wb, "Dòng sai", ["Mã", "Tình huống", "Cách viết", "Mô tả", "Sai ở", "Đúng ra", "Kết quả", "Mức cuối thấp hơn mức đúng"], sai, [9, 9, 11, 70, 22, 38, 38, 16])
    trang(wb, "Rà nhãn 250 tình huống", ["Tình huống", "Mô tả", "Loại chấp nhận", "Mức", "Nguy hiểm", "Mơ hồ", "Nơi nhận", "Người rà", "Ngày", "Ý kiến"],
          [[ca["goc"], ca["text"], " / ".join(LOAI_VI[x] for x in ca["category"]), MUC_VI[ca["priority"]], vi(ca["dangerous"]) or "không chấm", vi(ca["vague"]),
            " / ".join(NOI_VI[x] for x in ca["noi_nhan"]), "", "", ""] for ca in bo if ca["cach_viet"] == "chuan"], [11, 80, 26, 12, 12, 10, 26, 16, 12, 30])
    trang(wb, "Kết quả tắt AI", ["Mã", "Mô tả", "Mức đúng", "Mức cư dân chọn", "Ứng dụng: loại", "Ứng dụng: mức", "Ứng dụng: giao cho", "Giây", "Chấm nơi nhận", "Mức cuối đủ gấp"],
          [[f"TN{ca['id']:04d}", ca["text"], MUC_VI[ca["priority"]], MUC_VI[ca["cu_dan_chon_muc"]], LOAI_VI[s["loai"]], MUC_VI[s["muc"]], NOI_VI[s["noi"]], s["giay"],
            ds_chu(s["noi_ok"]), ds_chu(s["du_gap"])] for ca, s in tat], [9, 70, 12, 14, 14, 14, 24, 8, 12, 14])
    wb.move_sheet("Tổng hợp", -1)
    wb.save(OUT)
    tom = {"meta": meta, "tong_hop": [[ten, a, t, g] for ten, a, t, g in th], "quy_tac": [[ten, dem(ai, k), dem(tat, k)] for k, ten in QUY_TAC],
           "cach_viet": {k: [x[1] for x in v2] for k, v2 in cach.items()}, "nhat_quan": nq,
           "giay": [round(sum(giay) / len(giay), 2), giay[len(giay) // 2], p95, giay[-1]], "dong_sai": len(sai),
           "thap_hon": [dem(ai, "du_gap"), dem(tat, "du_gap")]}
    (HERE / "tom_tat.json").write_text(json.dumps(tom, ensure_ascii=False, indent=1), encoding="utf8")
    for ten, a, t, g in th:
        print(f"{ten:38} AI {pt(a):18} | tắt AI {pt(t):18} | gốc {pt(g)}")
    for k, ten in QUY_TAC:
        print(ten, dem(ai, k), dem(tat, k))
    print({CACH_VI[k]: [pt(x[1]) for x in v2] for k, v2 in cach.items()}, nq, tom["giay"], len(sai))
    print(OUT)


if __name__ == "__main__":
    main()
