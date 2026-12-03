"""File để người trong nhóm rà nhãn bộ phản ánh thật (không có kết quả của mô hình) và đọc lại kết quả rà.

    python ra_nhan.py lap     # lập docs/kiem-thu/RaNhan_PhanAnh_Hue.xlsx (không ghi đè file đã có)
    python ra_nhan.py nhap    # đọc file đã rà -> nguoi_ra.json, in số câu giữ / sửa / bỏ và mức thống nhất
Sau khi nhap: chạy cap_nhat_nhan.py rồi cham_thuc_te.py.
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

from cham_thuc_te import c, che_them, gan

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "docs" / "kiem-thu" / "RaNhan_PhanAnh_Hue_v2.xlsx"
GOC = HERE / "ra_goc.json"     # nhãn AI lúc lập file rà
TU_GAN = 50          # số câu để trống nhãn, một người tự gắn
NGUY = {True: "có", False: "không", None: "không chấm"}
LOAI, MUC = list(c.LOAI_VI.values()), list(c.MUC_VI.values())
MA_LOAI, MA_MUC = {v: k for k, v in c.LOAI_VI.items()}, {v: k for k, v in c.MUC_VI.items()}
MA_NGUY = {v: k for k, v in NGUY.items()}
HUONG_DAN = [
    ("Việc cần làm", "Đọc từng câu người dân viết, xem loại, mức ưu tiên, nguy hiểm mà AI gắn. Đúng thì chọn Giữ. Sai thì chọn Sửa và điền cột cần sửa (cột đúng để trống). Câu không nêu sự cố nào thì chọn Bỏ. Không chắc thì chọn Hỏi lại."),
    ("Làm theo thứ tự", "Trang “Tự gắn 50 câu”: một người tự gắn ở cột Lần 1, không xem nhãn AI. Cột Lần 2 (không bắt buộc) là cùng người gắn lại, không phải người thứ hai."),
    ("Rà chưa hết cũng dùng được", "Thứ tự câu đã xáo ngẫu nhiên. Rà từ trên xuống, dừng ở đâu thì phần đã rà vẫn là mẫu ngẫu nhiên của cả bộ."),
    ("Không nhìn kết quả mô hình", "File này không có kết quả của suco5 và mô hình gốc. Không mở ThucTe_PhanAnh_Hue.xlsx cho đến khi rà xong."),
    ("Ghi người rà, ngày rà", "Gõ ở dòng đầu rồi kéo xuống. Câu chưa đọc thì để trống, không kéo cột Kết luận hàng loạt."),
    ("Cột Gần chung cư", "“có” là sự cố cũng gặp ở chung cư, để lọc. Máy đánh dấu bằng luật; câu trống vẫn rà như thường, không chọn Bỏ vì lý do này."),
    ("Loại: Nước", "Cấp nước, thoát nước, cống, hố ga, rò rỉ, ngập."),
    ("Loại: Điện", "Đèn, dây điện, tủ điện, đồng hồ điện, mất điện."),
    ("Loại: Thiết bị", "Thang máy, máy lạnh, máy móc trong nhà."),
    ("Loại: Kết cấu", "Tường, trần, cửa, kính, lan can, nắp cống, sụt lún."),
    ("Loại: Vệ sinh", "Rác, mùi hôi, bụi, khói, chất thải."),
    ("Loại: Côn trùng", "Tổ ong, muỗi, chuột, gián."),
    ("Loại: Mạng", "Dây cáp, dây mạng, internet, sóng điện thoại."),
    ("Loại: Khác", "Ồn, cây xanh, chó thả rông, đậu xe, việc không thuộc các loại trên."),
    ("Nhiều loại", "Một câu có thể thuộc nhiều loại (nước thải có mùi: Nước / Vệ sinh / Khác). Mô hình chọn một trong các loại đó là tính đúng."),
    ("Mức: Khẩn cấp", "Đang đe doạ người, tài sản: rò điện, chập cháy, nổ."),
    ("Mức: Cao", "Mất hẳn một dịch vụ thiết yếu (mất điện, mất nước, vỡ ống) hoặc dễ gây thương tích (mất nắp cống, cây nghiêng, dây đứt sà đường)."),
    ("Mức: Trung bình", "Gây bất tiện: đèn hỏng, tắc cống, rác, ồn."),
    ("Mức: Thấp", "Việc nhỏ, góp ý, đề nghị lắp thêm, chỉnh giờ bật đèn."),
    ("Nguy hiểm: có", "Có nguy cơ cháy nổ, điện giật, ngạt, thương tích."),
    ("Nguy hiểm: không", "Không có nguy cơ trên."),
    ("Nguy hiểm: không chấm", "Câu không đủ rõ để nói có hay không; câu này không tính khi chấm nguy hiểm."),
]
NHAP = PatternFill("solid", fgColor="FFF7DB")


def bo():
    return [json.loads(x) for x in (HERE / "bo_thuc_te.jsonl").read_text(encoding="utf8").splitlines()]


def thu_tu():
    ds = sorted(bo(), key=lambda x: x["id"])
    random.Random(30112026).shuffle(ds)
    return ds[:TU_GAN], ds[TU_GAN:]


def trang(wb, ten, cot, dong, rong, nhap, chon):
    ws = wb.create_sheet(ten)
    ws.append(cot)
    for d in dong:
        ws.append(d)
    n = len(dong) + 1
    for i, (o, w) in enumerate(zip(ws[1], rong)):
        o.font, o.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F4E79")
        o.alignment = Alignment(wrap_text=True, vertical="center")
        ws.column_dimensions[o.column_letter].width = w
        for r in range(2, n + 1):
            x = ws.cell(r, i + 1)
            x.alignment = Alignment(wrap_text=True, vertical="top")
            if i + 1 in nhap:
                x.fill = NHAP
    for cs, gia_tri in chon:
        dv = DataValidation(type="list", formula1='"' + ",".join(gia_tri) + '"', allow_blank=True, showErrorMessage=True, error="Chọn giá trị trong danh sách")
        ws.add_data_validation(dv)
        for ch in cs:
            dv.add(f"{ch}2:{ch}{n}")
    return ws


def lap():
    if OUT.exists():
        sys.exit(f"Đã có {OUT}; không ghi đè vì có thể đang rà. Đổi tên file cũ trước nếu muốn lập lại.")
    tu_gan, con = thu_tu()
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Hướng dẫn"
    for a in HUONG_DAN:
        ws.append(a)
    ws.column_dimensions["A"].width, ws.column_dimensions["B"].width = 30, 110
    for a, b in ws.iter_rows():
        a.font, b.alignment, a.alignment = Font(bold=True), Alignment(wrap_text=True, vertical="top"), Alignment(vertical="top")

    ma = lambda x: f"HUE{x['id']:04d}"
    gc = lambda x: "có" if gan(x["text"]) else ""
    ws = trang(wb, "Tự gắn 50 câu", ["Mã", "Gần chung cư", "Nội dung người dân viết", "Lần 1: loại", "Lần 1: mức", "Lần 1: nguy hiểm",
                                    "Lần 2: loại", "Lần 2: mức", "Lần 2: nguy hiểm", "Ghi chú"],
               [[ma(x), gc(x), che_them(x["text"])] + [None] * 7 for x in tu_gan], [10, 9, 95, 14, 14, 14, 14, 14, 14, 24], range(4, 11),
               [("DG", LOAI), ("EH", MUC), ("FI", list(NGUY.values()))])
    ws.freeze_panes = "D2"
    ws = trang(wb, "Rà nhãn", ["Mã", "Gần chung cư", "Nội dung người dân viết", "AI gắn: loại", "AI gắn: mức", "AI gắn: nguy hiểm", "Kết luận", "Sửa loại", "Sửa loại (thêm)",
                               "Sửa mức", "Sửa nguy hiểm", "Người rà", "Ngày rà", "Ghi chú", "Bài gốc"],
               [[ma(x), gc(x), che_them(x["text"]), " / ".join(c.LOAI_VI[k] for k in x["category"]), c.MUC_VI[x["priority"]], NGUY[x["dangerous"]]] + [None] * 8 + [x["duong_dan"]]
                for x in con], [10, 9, 85, 18, 12, 12, 11, 13, 13, 13, 13, 16, 12, 24, 30], range(7, 15),
               [("G", ["Giữ", "Sửa", "Bỏ", "Hỏi lại"]), ("HI", LOAI), ("J", MUC), ("K", list(NGUY.values()))])
    ws.freeze_panes = "D2"
    ws.auto_filter.ref = f"A1:O{len(con) + 1}"
    for r in range(2, len(con) + 2):
        ws.cell(r, 15).hyperlink = ws.cell(r, 15).value
        ws.cell(r, 13).number_format = "dd/mm/yyyy"

    td = wb.create_sheet("Tiến độ", 1)
    v = f"'Rà nhãn'!$G$2:$G${len(con) + 1}"
    for d in [("Số câu phải rà", f"=COUNTA('Rà nhãn'!$A$2:$A${len(con) + 1})"), ("Đã rà", f"=COUNTA({v})"), ("Tỉ lệ đã rà", "=B2/B1"),
              ("Giữ", f'=COUNTIF({v},"Giữ")'), ("Sửa", f'=COUNTIF({v},"Sửa")'), ("Bỏ", f'=COUNTIF({v},"Bỏ")'), ("Hỏi lại", f'=COUNTIF({v},"Hỏi lại")'),
              ("Tỉ lệ nhãn AI được giữ", '=IF(B4+B5+B6=0,"chưa có",B4/(B4+B5+B6))'),
              ("Sửa nhưng chưa điền gì", f"=SUMPRODUCT(({v}=\"Sửa\")*('Rà nhãn'!$H$2:$H${len(con) + 1}&'Rà nhãn'!$I$2:$I${len(con) + 1}&'Rà nhãn'!$J$2:$J${len(con) + 1}&'Rà nhãn'!$K$2:$K${len(con) + 1}=\"\"))"),
              ("Đã rà nhưng thiếu người rà hoặc ngày", f"=SUMPRODUCT(({v}<>\"\")*(('Rà nhãn'!$L$2:$L${len(con) + 1}=\"\")+('Rà nhãn'!$M$2:$M${len(con) + 1}=\"\")>0))"),
              ("Tự gắn: lần 1", f"=COUNTA('Tự gắn 50 câu'!$D$2:$D${TU_GAN + 1})"), ("Tự gắn: lần 2", f"=COUNTA('Tự gắn 50 câu'!$G$2:$G${TU_GAN + 1})")]:
        td.append(d)
    td.column_dimensions["A"].width, td.column_dimensions["B"].width = 42, 14
    td["B3"].number_format = td["B8"].number_format = "0.0%"
    wb.save(OUT)
    GOC.write_text(json.dumps({ma(x): {k: x[k] for k in ("ma", "category", "priority", "dangerous")} for x in tu_gan + con}, ensure_ascii=False), encoding="utf8")
    print(OUT, len(tu_gan), len(con))


def doc_ra(p=OUT):
    """{ma: None (bỏ) | [loại, mức, nguy]} của các câu đã rà, số đếm, các lỗi điền."""
    wb = openpyxl.load_workbook(p, data_only=True)
    goc = json.loads(GOC.read_text(encoding="utf8"))
    ra, dem, loi = {}, Counter(), []
    cot = lambda ws, *ten: [[o.value for o in ws[1]].index(t) for t in ten]
    k = cot(wb["Rà nhãn"], "Mã", "Kết luận", "Sửa loại", "Sửa loại (thêm)", "Sửa mức", "Sửa nguy hiểm", "Người rà", "Ngày rà")
    for d in ([h[i] for i in k] for h in wb["Rà nhãn"].iter_rows(min_row=2, values_only=True)):
        x, kl = goc.get(d[0]), d[1]
        if not kl or not x:
            continue
        if str(d[6] or "").startswith("AI"):     # dòng AI rà không tính là người rà
            dem["AI rà"] += 1
            continue
        dem[kl] += 1
        if not d[6] or not d[7]:
            loi.append(f"{d[0]}: thiếu người rà hoặc ngày rà")
        if kl == "Bỏ":
            ra[x["ma"]] = None
        elif kl == "Giữ":
            ra[x["ma"]] = [x["category"], x["priority"], x["dangerous"]]
        elif kl == "Sửa":
            if not any(d[2:6]):
                loi.append(f"{d[0]}: chọn Sửa nhưng chưa điền")
                continue
            loai = [MA_LOAI[k] for k in d[2:4] if k] or x["category"]
            ra[x["ma"]] = [loai, MA_MUC[d[4]] if d[4] else x["priority"], MA_NGUY[d[5]] if d[5] else x["dangerous"]]
    hop = Counter()
    k = cot(wb["Tự gắn 50 câu"], "Mã", "Lần 1: loại", "Lần 1: mức", "Lần 1: nguy hiểm", "Lần 2: loại", "Lần 2: mức", "Lần 2: nguy hiểm")
    for d in ([h[i] for i in k] for h in wb["Tự gắn 50 câu"].iter_rows(min_row=2, values_only=True)):
        x = goc.get(d[0])
        n1, n2 = d[1:4], d[4:7]
        for ten, n in (("1", n1), ("2", n2)):
            if x and all(n):
                hop[f"lần {ten}: số câu"] += 1
                hop[f"lần {ten} – AI: loại"] += MA_LOAI[n[0]] in x["category"]
                hop[f"lần {ten} – AI: mức"] += MA_MUC[n[1]] == x["priority"]
                hop[f"lần {ten} – AI: nguy hiểm"] += MA_NGUY[n[2]] == x["dangerous"]
        if x and all(n1) and all(n2):
            hop["hai lần: số câu"] += 1
            for i, ten in enumerate(("loại", "mức", "nguy hiểm")):
                hop[f"hai lần: cùng {ten}"] += n1[i] == n2[i]
    return ra, dem, hop, loi


def nhap():
    ra, dem, hop, loi = doc_ra()
    print(*loi[:20], sep="\n")
    if loi:
        print(f"{len(loi)} lỗi điền")
    (HERE / "nguoi_ra.json").write_text(json.dumps({"nhan": ra, "dem": dem, "tu_gan": hop}, ensure_ascii=False, indent=0), encoding="utf8")
    print("đã rà", sum(dem.values()), dict(dem), dict(hop))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    {"lap": lap, "nhap": nhap}[sys.argv[1]]()
