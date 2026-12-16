"""Bổ sung bảng có sẵn (09/12/2026, học cách trình bày của nhóm khác cùng GVHD).

- Bảng ràng buộc toàn vẹn (mục 2.5) thêm cột Loại theo cách phân loại quen thuộc: miền giá trị, liên thuộc tính,
  liên bộ, liên thuộc tính – liên quan hệ, liên bộ – liên quan hệ, thuộc tính tổng hợp, chu trình.
- Bảng thành phần kiến trúc (mục 3.5) ghi phiên bản cơ sở dữ liệu (các ô khác sửa bằng ra_van).
Chạy sau cau_truc_mau.sap_xep, khi tên bảng đã có số cuối.
"""
import copy

from docx.oxml.ns import qn

from gon_bao_cao import _la_muc_luc, _text

MG, LTT = "Miền giá trị", "Liên thuộc tính"
LOAI = {
    "Ràng buộc trên một bảng": {
        "RB01": MG, "RB02": MG, "RB03": f"{MG}; {LTT.lower()}", "RB04": f"{MG}; {LTT.lower()}",
        "RB05": f"{MG}; {LTT.lower()}", "RB06": LTT, "RB07": LTT, "RB08": MG, "RB09": MG,
        "RB10": f"{MG}; {LTT.lower()}", "RB11": f"{MG}; {LTT.lower()}", "RB12": MG,
        "RB13": f"{MG}; {LTT.lower()}"},
    "Ràng buộc liên bộ, liên quan hệ": {
        "LB01": "Chu trình", "LB02": "Liên thuộc tính – liên quan hệ",
        "LB03": "Liên thuộc tính", "LB04": "Liên bộ – liên quan hệ",
        "LB05": "Liên thuộc tính – liên quan hệ", "LB06": "Thuộc tính tổng hợp", "LB07": "Thuộc tính tổng hợp",
        "LB08": "Liên bộ – liên quan hệ", "LB09": "Liên bộ", "LB10": "Liên thuộc tính – liên quan hệ",
        "LB11": "Liên thuộc tính – liên quan hệ", "LB12": "Liên bộ – liên quan hệ",
        "LB13": "Liên bộ; liên thuộc tính – liên quan hệ", "LB14": "Liên thuộc tính – liên quan hệ",
        "LB15": "Liên bộ – liên quan hệ", "LB16": "Liên thuộc tính – liên quan hệ"},
}
# Tỉ lệ cột sau khi thêm cột Loại (cột cuối); bối cảnh đủ rộng cho tên bảng dài như NguoiDung_VaiTro.
TI_LE = {"Ràng buộc trên một bảng": [8, 20, 52, 20], "Ràng buộc liên bộ, liên quan hệ": [9, 23, 31, 18, 19]}


def _bang_sau(body, ten):
    cap = [p for p in body.iter(qn("w:p")) if not _la_muc_luc(p) and _text(p).endswith(". " + ten)
           and _text(p).startswith("Bảng ")]
    assert len(cap) == 1, (ten, len(cap))
    tbl = cap[0].getnext()
    assert tbl.tag == qn("w:tbl"), ten
    return tbl


def _o_moi(tc, chu, set_text):
    moi = copy.deepcopy(tc)
    ps = moi.findall(qn("w:p"))
    for p in ps[1:]:
        moi.remove(p)
    set_text(ps[0], chu)
    return moi


def them_cot_loai(body, set_text):
    for ten, loai in LOAI.items():
        tbl = _bang_sau(body, ten)
        cols = tbl.find(qn("w:tblGrid")).findall(qn("w:gridCol"))
        tong = sum(int(c.get(qn("w:w"))) for c in cols)
        cols[-1].addnext(copy.deepcopy(cols[-1]))
        rong = [str(tong * x // sum(TI_LE[ten])) for x in TI_LE[ten]]
        for c, w in zip(tbl.find(qn("w:tblGrid")).findall(qn("w:gridCol")), rong):
            c.set(qn("w:w"), w)
        gap = set()
        for k, tr in enumerate(tbl.findall(qn("w:tr"))):
            tcs = tr.findall(qn("w:tc"))
            ma = _text(tcs[0]).strip()
            chu = "Loại" if k == 0 else loai[ma]
            gap.add(ma)
            tcs[-1].addnext(_o_moi(tcs[-1], chu, set_text))
            for tc, w in zip(tr.findall(qn("w:tc")), rong):
                tc.find(qn("w:tcPr") + "/" + qn("w:tcW")).set(qn("w:w"), w)
        assert gap - {"Mã"} == set(loai), (ten, set(loai) ^ gap)
    return sum(map(len, LOAI.values()))


def phien_ban_csdl(body, set_text, chu="PostgreSQL 18"):
    tbl = _bang_sau(body, "Thành phần kiến trúc và trách nhiệm")
    o = [tr.findall(qn("w:tc")) for tr in tbl.findall(qn("w:tr"))]
    o = [r[1] for r in o if _text(r[0]).strip() == "Máy chủ cơ sở dữ liệu" and _text(r[1]).strip() == "PostgreSQL"]
    assert len(o) == 1, "không thấy ô PostgreSQL ở Bảng thành phần kiến trúc"
    set_text(o[0].find(qn("w:p")), chu)
