"""Lược đồ quan hệ dạng chữ ở cuối mục 2.3 (09/12/2026, học cách trình bày của nhóm khác cùng GVHD).

Cột lấy đúng như Hình 2.2 (so_do_v2.rd_cols: khoá và các cột chính, đọc từ CSDL thật), nên chữ và hình luôn khớp.
Khoá chính gạch chân, khoá ngoại in nghiêng; cột vừa là khoá chính vừa là khoá ngoại thì gạch chân và in nghiêng.
"""
from gon_bao_cao import _la_muc_luc, _text
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

# Thứ tự như Bảng 2.1 (thực thể trước, mối kết hợp n – n ngay sau thực thể liên quan).
THU_TU = ["Khu", "ToaNha", "CanHo", "NguoiDung", "CuTru", "VaiTro", "Quyen", "NguoiDung_VaiTro", "VaiTro_Quyen",
          "MucUuTien", "YeuCauBaoTri", "AnhYeuCau", "LichSuYeuCau", "NhatKyHeThong", "LoaiDichVu", "ChiSoDichVu",
          "DangKyDichVu", "HoaDon", "ChiTietHoaDon", "ThanhToan", "CauHinhDieuPhoiTho", "NhomSuCoBaoTri",
          "NhatKyQuyetDinhBaoTri", "DuyetMauBaoTri", "LichKiemTraBaoTri"]
MOC = "Khi xoá một dòng cha, các dòng chỉ là bộ phận của nó"


def dong(table, cols):
    """Các run của một dòng: [(chữ, gạch chân, nghiêng)]."""
    runs = [("–\t" + table + " (", False, False)]
    for k, c in enumerate(cols):
        if k:
            runs.append((", ", False, False))
        runs.append((c["name"], c["pk"], c["fk"]))
    return runs + [(")", False, False)]


def canh_trai(p):
    """Dòng dài xuống hàng: căn trái để chữ không bị giãn như căn đều hai bên."""
    ppr = p.find(qn("w:pPr"))
    old = ppr.find(qn("w:jc"))
    if old is not None:
        ppr.remove(old)
    jc = OxmlElement("w:jc")
    jc.set(qn("w:val"), "left")
    sau = [ppr.find(qn(t)) for t in ("w:textAlignment", "w:outlineLvl", "w:rPr", "w:sectPr", "w:pPrChange")]
    sau = [x for x in sau if x is not None]
    (sau[0].addprevious(jc) if sau else ppr.append(jc))


def them(body, new_p, rd_cols):
    moc = next(p for p in body.iter(qn("w:p")) if _text(p).startswith(MOC) and not _la_muc_luc(p))
    dan = new_p("Noidung", "Lược đồ quan hệ ở dạng chữ, mỗi quan hệ một dòng và cùng các cột như Hình 2.2 (kiểu dữ "
                           "liệu và mô tả từng cột ở Phụ lục 3); khoá chính gạch chân, khoá ngoại in nghiêng:")
    moc.addnext(dan)
    truoc = dan
    for t in THU_TU:
        p = new_p("Gachdaudong", runs=dong(t, rd_cols(t)))
        canh_trai(p)
        truoc.addnext(p)
        truoc = p
    return len(THU_TU)


if __name__ == "__main__":
    import so_do_v2 as sd
    assert sorted(THU_TU) == sorted(sd.SCHEMA), set(sd.SCHEMA) ^ set(THU_TU)
    r = dong("VaiTro_Quyen", sd.rd_cols("VaiTro_Quyen"))
    assert r[1] == ("VaiTroId", True, True) and r[-1] == (")", False, False), r
    print("luoc_do_chu: đủ", len(THU_TU), "quan hệ")
