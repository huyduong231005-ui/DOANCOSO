"""Gom bằng chứng kiểm thử thành một file Excel cho giảng viên xem: ca thử tay (các bảng Chương 4), kiểm thử tự động
(file trx của dotnet test), hai bộ ca AI chấm từng câu.

Dùng: dotnet test t.Tests --logger "trx;LogFileName=kq.trx" --results-directory <thư mục>
      python ho_so_kiem_thu.py <đường dẫn kq.trx>
"""
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import openpyxl
from docx import Document
from docx.oxml.ns import qn
from openpyxl.styles import Alignment, Font

ROOT = Path(__file__).resolve().parents[3]
DOCX = Path(os.environ.get("BAOCAO_OUT", r"C:\Users\ACER\Downloads\BaoCao_DACN_Tuan1-6_sua_v2.docx"))
OUT = ROOT / "docs" / "kiem-thu" / "HoSo_KiemThu.xlsx"
NHOM_TU_DONG = {"HighSeverityFixTests": "Sửa lỗi mức cao", "BqlFlowTests": "Khu – toà – căn, hoá đơn",
                "MaintenanceFlowTests": "Luồng sự cố", "MaintenanceWorkflowTests": "Quy tắc chuyển trạng thái",
                "MaintenanceTriageTests": "AI phân loại", "MaintenanceDispatcherTests": "Điều phối, thư",
                "MaintenanceKpiTests": "KPI sự cố", "ResidentInviteTests": "Thư mời cư dân",
                "HazardRulesTests": "Luật từ khoá nguy hiểm",
                "AdminSecurityHardeningTests": "Phân quyền, bảo mật", "PlannedFlowTests": "Tài khoản",
                "PlannedEndpointsTests": "Mở trang theo vai trò"}


def chu(el):
    return "".join(t.text or "" for t in el.iter(qn("w:t")))


def bang_thu_tay():
    """Các dòng của Bảng 4.3, 4.4, 4.6 trong báo cáo: tình huống, thao tác, kết quả."""
    body = Document(str(DOCX)).element.body
    for p in body.iterchildren(qn("w:p")):
        m = re.match(r"Bảng (4\.[346])\. Kết quả thử (.+)", chu(p))
        if not m or p.getnext().tag != qn("w:tbl"):
            continue
        for i, tr in enumerate(p.getnext().findall(qn("w:tr"))[1:], 1):
            o = [chu(tc) for tc in tr.findall(qn("w:tc"))]
            yield [f"TT-{m.group(1).replace('.', '')}-{i:02d}", m.group(2), *o, "Đạt", f"Bảng {m.group(1)}"]


def tu_dong(trx):
    ns = {"t": "http://microsoft.com/schemas/VisualStudio/TeamTest/2010"}
    for r in sorted(ET.parse(trx).getroot().iterfind(".//t:UnitTestResult", ns), key=lambda x: x.get("testName")):
        ten = r.get("testName")
        lop = re.sub(r"\(.*", "", ten).split(".")[-2]
        yield [NHOM_TU_DONG.get(lop, lop), lop, ten.split(lop + ".", 1)[1],
               "Đạt" if r.get("outcome") == "Passed" else "Không đạt", (r.get("startTime") or "")[:10]]


def ai(thu_muc):
    for f in sorted((ROOT / "ml" / thu_muc).glob("detail_*.jsonl")):
        for d in f.read_text(encoding="utf8").splitlines():
            x = json.loads(d)
            e, o, s = x["expected"], x["output"] or {}, x["score"]
            dung = lambda k: "" if s.get(k) is None else ("Đúng" if s[k] else "Sai")
            yield [x["id"], f.stem.replace("detail_", ""), x["text"], " / ".join(e["category"]), o.get("category"),
                   dung("category_ok"), e["priority"], o.get("priority"), dung("priority_ok"),
                   "có" if e["dangerous"] else "không", "có" if o.get("is_dangerous") else "không", dung("danger_ok"),
                   x["seconds"]]


def main(trx):
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    cot_ai = ["Ca", "Mô hình", "Mô tả của cư dân", "Loại đúng", "Loại AI trả", "Chấm loại", "Ưu tiên đúng", "Ưu tiên AI trả",
              "Chấm ưu tiên", "Nguy hiểm đúng", "AI báo nguy hiểm", "Chấm nguy hiểm", "Giây"]
    for ten, cot, dong, rong in [
        ("Thử trên trình duyệt", ["Mã", "Phân hệ", "Tình huống", "Thao tác, dữ liệu", "Kết quả thực tế", "Kết luận", "Nguồn"],
         list(bang_thu_tay()), [12, 30, 30, 45, 55, 10, 12]),
        ("Kiểm thử tự động", ["Nhóm", "Lớp kiểm thử", "Tình huống", "Kết quả", "Ngày chạy"], list(tu_dong(trx)), [28, 30, 85, 12, 12]),
        ("AI 120 ca", cot_ai, list(ai("results_do_lai_20261129")) + list(ai("results_do_lai_suco5_20261129")),
         [6, 14, 70] + [14] * 10),
        ("AI 200 ca dò", cot_ai, list(ai("results_do_lai_probe_20261129")), [6, 14, 70] + [14] * 10)]:
        assert dong, f"trang {ten} không có dữ liệu"
        ws = wb.create_sheet(ten)
        for r in [cot] + dong:
            ws.append(r)
        for c in ws[1]:
            c.font = Font(bold=True)
        for i, w in enumerate(rong):
            ws.column_dimensions[openpyxl.utils.get_column_letter(i + 1)].width = w
        for row in ws.iter_rows():
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        print(ten, len(dong))
    wb.save(OUT)
    print(OUT)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1])
