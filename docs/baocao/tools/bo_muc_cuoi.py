"""Bước cuối của bản dựng (05/12/2026, người dùng yêu cầu): bỏ mục 3.5 (rà soát tính nhất quán) và 4.5.4 (hai người
cùng thao tác), viết lại 4.6 cho tự nhiên và bỏ Bảng 4.7 (đối chiếu báo cáo với SQL); các bảng sau lùi một số.
Chạy sau mọi bước khác nên số bảng ở đây là số cuối cùng."""
import re

from docx.oxml.ns import qn

from gon_bao_cao import _la_muc_luc, _text

DE_MUC = re.compile(r"^(CHƯƠNG \d|\d+\.\d+(\.\d+)?\. |TÀI LIỆU THAM KHẢO)")
BO_MUC = ("3.5. Rà soát tính nhất quán của mô hình", "4.5.4. Hai người cùng thao tác trên một yêu cầu")
MUC_4_6 = (
    "Quản lý theo dõi vận hành qua bảng điều khiển (Hình 4.5) và bốn báo cáo, lọc được theo khoảng thời gian và theo toà: "
    "tình trạng căn, tài chính, công nợ phân tuổi (Hình 4.6) và KPI sự cố (Hình 4.7). Báo cáo tình trạng căn cho biết mỗi toà "
    "có bao nhiêu căn đang ở, cho thuê, còn trống, chưa bàn giao, đang sửa chữa và còn phải thu bao nhiêu. Báo cáo tài chính "
    "gồm số đã phát hành, đã thu, công nợ, thanh toán chờ duyệt và doanh thu sáu tháng gần nhất; báo cáo công nợ xếp các "
    "khoản nợ theo số ngày quá hạn để Ban quản lý biết căn nào cần nhắc trước. Báo cáo KPI sự cố tính tỉ lệ hoàn tất đúng "
    "hạn, thời gian xử lý trung bình, tỉ lệ phản hồi trong hạn và mức hài lòng từ lịch sử xử lý của từng yêu cầu. Nhóm đã "
    "tính lại từng con số bằng truy vấn riêng trên cơ sở dữ liệu và đều khớp với báo cáo.")
# Chỗ còn nhắc tới phần đã bỏ: (đoạn hoặc ô chứa, chữ cũ, chữ mới)
# Đoạn chỉ nhắc tới phần đã bỏ thì xoá hẳn (ô Ngoại lệ của UC16 là nhiều đoạn).
XOA_DOAN = ("Hai người cùng sửa một yêu cầu: người lưu sau được yêu cầu tải lại (mục 4.5.4).",)
SUA = [("2.4, 2.5, 4.5.4", "2.4, 2.5"),
       ("nhóm chỉ khẳng định cách tính đúng vì khớp với SQL (Bảng 4.7).", "nhóm chỉ khẳng định cách tính đúng vì khớp với truy vấn trên cơ sở dữ liệu (mục 4.6)."),
       ("Bảng 4.7: KPI sự cố khớp SQL", "Mục 4.6: KPI sự cố khớp truy vấn trên cơ sở dữ liệu"),
       ("Bảng 4.7: tình trạng căn, tài chính, công nợ khớp SQL", "Mục 4.6: tình trạng căn, tài chính, công nợ khớp truy vấn trên cơ sở dữ liệu")]
LUI_SO = {"4.8": "4.7", "4.9": "4.8", "4.10": "4.9"}


def _xoa(el):
    """Xoá một đoạn hoặc bảng; đoạn giữ ngắt phần (trang ngang) thì chỉ xoá chữ để không vỡ bố cục trang."""
    if el.tag == qn("w:p") and el.find(qn("w:pPr") + "/" + qn("w:sectPr")) is not None:
        for r in el.findall(qn("w:r")):
            el.remove(r)
        return
    el.getparent().remove(el)


def ap_dung(body, set_text):
    doan = [p for p in body.iter(qn("w:p")) if not _la_muc_luc(p)]

    def tim(dau):
        r = [p for p in doan if _text(p).startswith(dau)]
        assert len(r) == 1, (dau, len(r))
        return r[0]

    for dau in BO_MUC:
        p = tim(dau)
        el = p.getnext()
        while el is not None and not (el.tag == qn("w:p") and DE_MUC.match(_text(el))):
            nxt = el.getnext()
            _xoa(el)
            el = nxt
        _xoa(p)

    set_text(tim("Hệ thống có bảng điều khiển cho quản lý (Hình 4.5)"), MUC_4_6)
    cap = tim("Bảng 4.7. Đối chiếu các báo cáo với SQL")
    bang = cap.getnext()
    assert bang.tag == qn("w:tbl"), "sau chú thích Bảng 4.7 không phải bảng"
    _xoa(bang)
    _xoa(cap)

    for dau in XOA_DOAN:
        ps = [p for p in body.iter(qn("w:p")) if not _la_muc_luc(p) and _text(p).strip() == dau]
        assert len(ps) == 1, (dau, len(ps))
        _xoa(ps[0])
    con = [p for p in body.iter(qn("w:p")) if not _la_muc_luc(p)]
    for cu, moi in SUA:
        ps = [p for p in con if cu in _text(p)]
        assert len(ps) == 1, (cu, len(ps))
        set_text(ps[0], _text(ps[0]).replace(cu, moi))
    for p in con:
        t = _text(p)
        moi = re.sub(r"Bảng 4\.(8|9|10)\b", lambda m: "Bảng " + LUI_SO["4." + m.group(1)], t)
        if moi != t:
            set_text(p, moi)
    con = " ".join(_text(p) for p in body.iter(qn("w:p")) if not _la_muc_luc(p))
    assert "Bảng 4.10" not in con and "4.5.4" not in con and "Bảng 4.7. Đối chiếu các báo cáo" not in con
