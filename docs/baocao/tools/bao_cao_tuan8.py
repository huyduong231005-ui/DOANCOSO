"""Báo cáo tiến độ tuần 8 (nộp một file riêng): 5 nội dung GVHD yêu cầu.

Trình bày như báo cáo chính (và bản tuần 8 của nhóm khác cùng GVHD): bìa có khung, mục lục, danh mục bảng và hình,
sơ đồ kết quả có câu dẫn “– Tên: sơ đồ mô tả …” ngay trước hình, chú thích dưới hình, sơ đồ lớn đặt trang ngang.
Khung (bìa, kiểu chữ, mẫu bảng) lấy từ báo cáo chính đã dựng; số liệu lấy từ báo cáo chính bản 09/12/2026.
Chạy: python bao_cao_tuan8.py → Downloads/BaoCao_Tuan8_DACN.docx; rồi Word cập nhật mục lục và xuất PDF.
"""
import copy
import os
import sys
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt
from PIL import Image

import bo_cuc

SRC = Path(r"C:\Users\ACER\Downloads\BaoCao_DACN.docx")
# TUAN8_OUT: ghi ra tệp khác khi bản cũ đang mở trong Word
OUT = Path(os.environ.get("TUAN8_OUT", r"C:\Users\ACER\Downloads\BaoCao_Tuan8_DACN.docx"))
IMG = Path(__file__).resolve().parent.parent / "images_v2"

VAN_DE = [
    "Ban quản lý (BQL) của một khu chung cư vài trăm căn nhận yêu cầu của cư dân qua sổ, điện thoại và tin nhắn, nên "
    "khó biết yêu cầu nào quá hạn, thợ nào quá tải. Sự cố nguy hiểm như chập điện, rò gas dễ bị xếp chung với việc "
    "nhỏ. Thợ báo miệng khi làm xong nên không có bước nghiệm thu và không đo được thời gian xử lý.",
    "Phí được tính trên Excel và đối chiếu chuyển khoản bằng tay, nên BQL không biết công nợ tức thời. Số liệu căn hộ, "
    "cư dân, thu phí và sự cố nằm rời nhau, cuối tháng phải tổng hợp báo cáo bằng tay.",
]
HUONG = ("Đề tài xây dựng hệ thống thông tin quản lý vận hành chung cư cho BQL, gồm khu – toà – căn hộ và cư dân, thu "
         "phí và công nợ, sự cố từ lúc cư dân báo đến lúc nghiệm thu, và báo cáo cho quản lý. AI chỉ hỗ trợ phân loại "
         "sự cố và chỉ được nâng mức ưu tiên, nên luồng nghiệp vụ vẫn chạy đủ khi không có AI. Quy mô đơn vị (5 toà, "
         "538 căn) là giả định và được nạp sẵn làm dữ liệu thử.")

TUAN = [
    ("1", "12–18/10", "Chốt đề tài, bối cảnh BQL; trả lời 6 câu hỏi nghiệp vụ; tác nhân, mục tiêu, phạm vi (MoSCoW), "
                      "phân công."),
    ("2", "19–25/10", "Khảo sát BQL; quy trình AS-IS/TO-BE, quy tắc nghiệp vụ, KPI; yêu cầu chức năng và phi chức "
                      "năng kèm tiêu chí nghiệm thu; use case sơ bộ."),
    ("3", "26/10–01/11", "Thực thể, ERD, lược đồ quan hệ đạt BCNF; ràng buộc toàn vẹn (khoá, CHECK, trigger, hàm); "
                         "từ điển dữ liệu."),
    ("4", "02–08/11", "Sơ đồ UML (use case, hoạt động, trạng thái, lớp, tuần tự), kiến trúc MVC – PostgreSQL – AI; "
                      "CSDL có đủ ràng buộc, trigger, dữ liệu thử."),
    ("5", "09–15/11", "Luồng đầu của mọi phân hệ: đăng nhập và phân quyền 4 nhóm; khu, toà, căn, cư dân; hoá đơn "
                      "tháng và duyệt thanh toán; gửi sự cố, giao việc, lịch sử trạng thái."),
    ("6", "16–22/11", "Chức năng chính và ngoại lệ: chỉ số điện nước, hoàn tiền, công nợ, phí trễ; sự cố tới nghiệm "
                      "thu, đánh giá, hạn SLA, thư báo quá hạn; kiểm thử toàn hệ thống, sửa 9 lỗi mức cao."),
    ("7", "23–29/11", "Báo cáo theo khoảng thời gian (tài chính, công nợ phân tuổi, tình trạng căn, KPI sự cố) đối "
                      "chiếu với truy vấn CSDL; thử AI trên 120 ca có nhãn và 200 ca khó; demo đủ phân hệ (mốc "
                      "MVP 29/11)."),
]

# (tiêu đề mục con hoặc None, câu dẫn, tệp ảnh, chú thích, trang ngang)
HINH = [
    ("2.2. Quy trình nghiệp vụ",
     "Quy trình tiếp nhận và xử lý sự cố đề xuất (TO-BE): sơ đồ BPMN mô tả quy trình khi đã có hệ thống. Pool Tác "
     "nhân chia ba làn (người dùng, quản lý BQL, kỹ thuật viên), pool Hệ thống chạy tự động, còn nét đứt là thông điệp "
     "giữa hai pool. Chỉ bước phân loại dùng AI; ba nhánh ra từ cổng “Kết quả kiểm tra?” ứng với ba cách điều phối.",
     "Hinh B2 BPMN xu ly su co TO-BE", "Sơ đồ BPMN quy trình tiếp nhận và xử lý sự cố đề xuất (TO-BE)", True),
    ("2.3. Cơ sở dữ liệu",
     "ERD toàn hệ thống: sơ đồ mô tả các thực thể của bốn phân hệ (căn hộ – cư trú, thu phí, sự cố, tài khoản) và mối "
     "kết hợp giữa chúng. Hình chữ nhật là thực thể, thuộc tính khoá được gạch chân, dấu / đứng trước là thuộc tính "
     "suy diễn; hình thoi là mối kết hợp, còn cặp (min, max) cho biết mỗi thể hiện tham gia ít nhất và nhiều nhất bao "
     "nhiêu lần. Từ ERD, nhóm lập lược đồ 20 quan hệ đạt BCNF và cài vào PostgreSQL kèm ràng buộc, trigger.",
     "Hinh 2.1 ERD toan he thong", "ERD toàn hệ thống", True),
    ("2.4. Thiết kế hệ thống",
     "Use case tổng quát: sơ đồ mô tả mục tiêu của từng tác nhân chính. Người dùng (cư dân, tức NguoiDung có "
     "CuTru), quản lý BQL và kỹ thuật viên đều nối tới Đăng nhập, còn quản trị viên có mọi quyền của quản lý. Tác nhân "
     "phụ và Xem việc được giao được vẽ ở sơ đồ use case chi tiết.",
     "Hinh 1.6 So do use case tong quat", "Sơ đồ use case tổng quát của hệ thống", True),
    (None,
     "Báo sự cố, AI phân loại: sơ đồ tuần tự theo mô hình MVC. Khi người dùng gửi biểu mẫu, Controller nhờ Model tìm "
     "căn người dùng đang ở; nếu không có căn hoặc dữ liệu sai, trang được trả lại kèm lỗi. Khi dữ liệu hợp lệ, Model "
     "gọi mô hình AI (nếu AI đang bật; lỗi hoặc quá thời gian chờ thì bỏ kết quả AI), gộp với lựa chọn của người dùng và luật nguy hiểm, tính hạn xử lý, ghi "
     "lịch sử và lưu yêu cầu. Yêu cầu được lưu xong mới điều phối, nên lỗi điều phối không làm mất yêu cầu.",
     "Hinh 3.11 Tuan tu bao su co AI phan loai", "Sơ đồ tuần tự người dùng báo sự cố, AI phân loại", True),
    (None,
     "Kiến trúc triển khai: sơ đồ mô tả máy người dùng, máy chủ ứng dụng, máy chủ cơ sở dữ liệu và máy chủ AI. Ứng "
     "dụng web chia ba tầng trong một tiến trình. Mô hình AI chạy trên máy có GPU riêng và được gọi qua HTTP, nên ứng "
     "dụng vẫn chạy khi máy AI tắt. Bảng 2.2 nêu công nghệ và phiên bản của từng thành phần.",
     "Hinh 3.1 Kien truc trien khai", "Sơ đồ kiến trúc triển khai của hệ thống", False),
]
CONG_NGHE = [
    ("Nền tảng ứng dụng", ".NET / ASP.NET Core MVC", ".NET 10"),
    ("Ngôn ngữ", "C#", "–"),
    ("Truy cập dữ liệu", "Entity Framework Core, Npgsql", "10.0.5; 10.0.1"),
    ("Đăng nhập, phân quyền", "ASP.NET Core Identity", "10.0.5"),
    ("Cơ sở dữ liệu", "PostgreSQL", "18"),
    ("Giao diện", "Razor Views, HTML, CSS, JavaScript; Bootstrap; jQuery", "Bootstrap 5.3.3; jQuery 3.7.1"),
    ("Xuất báo cáo PDF", "QuestPDF", "2024.12.3"),
    ("Mô hình AI", "Ollama, mô hình qwen3-suco7 (Qwen3-4B tinh chỉnh QLoRA, nén 4-bit)", "Ollama 0.40"),
]
ANH_SP = [
    ("Người dùng theo dõi yêu cầu: trang cho thấy tiến độ và kết quả của yêu cầu YC-202611-0001. Người dùng ở căn "
     "A-12.05 báo ống nước rò, mô hình xếp loại Cấp / thoát nước và hệ thống tự giao cho thợ nước. Sau khi kỹ thuật "
     "viên hoàn tất, người dùng xác nhận và đánh giá 4/5.", "Hinh 4.4 Cu dan theo doi yeu cau", "Người dùng theo dõi tiến độ và kết quả yêu cầu YC-202611-0001"),
    ("Bảng điều khiển của quản lý: trang tổng hợp số yêu cầu đang mở, đã quá hạn và tình hình thu phí. Nhóm đã tính "
     "lại các con số bằng truy vấn riêng trên cơ sở dữ liệu và đều khớp.",
     "Hinh 4.6 Trang chinh cua quan ly", "Bảng điều khiển của quản lý ngày 08/12/2026"),
]

CHUC_NANG = [
    ("Tài khoản, phân quyền", "Đăng nhập, phân quyền theo vai trò ở máy chủ; tài khoản cư dân qua thư mời; nhật ký "
                              "thay đổi dữ liệu", "Hoàn thành"),
    ("Khu, toà, căn hộ, cư trú", "Thêm, sửa khu – toà – căn, sinh căn tự động; cư trú theo căn; chặn mã trùng",
     "Hoàn thành (10/10 ca)"),
    ("Thu phí", "Hoá đơn tháng tự lập, hoá đơn phát sinh, chỉ số điện nước; VietQR, người dùng gửi xác nhận, quản lý "
                "duyệt hoặc từ chối; hoàn tiền, huỷ, phí trễ, công nợ", "Hoàn thành (13/13 ca)"),
    ("Sự cố", "Báo sự cố, AI phân loại, tự giao thợ đúng chuyên môn; quản lý giao lại, từ chối; thợ xử lý, người "
              "dùng nghiệm thu, đánh giá; hạn SLA, thư báo quá hạn", "Hoàn thành (10/10 ca ngoại lệ)"),
    ("Báo cáo", "Tình trạng căn, tài chính, công nợ phân tuổi, KPI sự cố; bảng điều khiển của quản lý",
     "Hoàn thành, số liệu khớp truy vấn CSDL"),
    ("AI phân loại", "Loại sự cố, mức ưu tiên, dấu hiệu nguy hiểm, hỏi lại khi mô tả mơ hồ",
     "Hoàn thành; mức ưu tiên đúng 68–80% nên AI chỉ được nâng mức"),
    ("Khả năng sử dụng", "Thử với cư dân, nhân viên BQL theo vai trò (NFR-07)", "Chưa làm"),
    ("Hồ sơ bàn giao", "Hướng dẫn cài đặt chi tiết (README hiện còn ngắn), slide trình bày, CV từng thành viên",
     "Chưa hoàn thành"),
    ("Ngoài phạm vi", "Cổng thanh toán thật, đối soát sao kê tự động, ứng dụng di động gốc, cảm biến IoT, chatbot",
     "Không làm trong kỳ"),
]
AI = [     # Bảng 5.3 báo cáo chính
    ("Đúng loại sự cố", "91,7%", "93,5%", "89,1%", "93,2%"),
    ("Đúng mức ưu tiên", "80,0%", "68,0%", "70,1%", "77,0%"),
    ("Mức ưu tiên lệch tối đa một bậc", "99,2%", "98,5%", "98,8%", "99,4%"),
    ("Phát hiện sự cố nguy hiểm", "100,0%", "97,6%", "93,5%", "93,5%"),
    ("Không báo động giả", "96,3%", "96,4%", "96,3%", "98,4%"),
    ("Hỏi lại khi mô tả mơ hồ", "90,9%", "100,0%", "87,5%", "–"),
    ("Thời gian trung bình (giây)", "1,6", "1,5", "1,6", "2,1"),
]

KHO_KHAN = [
    "Nhóm không có dữ liệu thật của một BQL, nên quy mô, quy trình thu phí và thời hạn SLA đều là giả định. Khảo sát "
    "chỉ gồm quan sát và phỏng vấn trực tiếp; đơn vị không cho ghi âm nên không có biên bản.",
    "KPI sự cố mới tính trên dữ liệu thử (3 yêu cầu trong tháng 11) nên chưa đủ để kết luận về mục tiêu giảm thời "
    "gian xử lý. Lợi ích này chỉ khẳng định được khi có số đo vận hành thật.",
    "AI chỉ xếp đúng mức ưu tiên 68–80% tuỳ bộ thử. Nhóm xử lý bằng quy tắc: AI chỉ được nâng mức, luật từ khoá bắt "
    "thêm ca nguy hiểm và quản lý luôn phân loại lại được. Ngoài ra, máy chạy mô hình có GPU yếu (GTX 1650) nên lần "
    "gọi đầu, khi mô hình chưa nạp, mất khoảng 12 giây.",
    "Nhóm chưa có cư dân và nhân viên BQL thật để thử khả năng sử dụng. Nếu không có điều kiện, nhóm sẽ nhờ người "
    "ngoài nhóm đóng các vai trò để thử.",
    # 09/12 người dùng tự bỏ trong Word: ý BPMN/StarUML và phụ lục tách tệp, mục "4.2. Nội dung xin ý kiến thầy"
]

KE_HOACH = [
    ("Tuần 9 (07–13/12)", "Người dùng thử theo vai trò, ghi phiếu đánh giá; đo lặp thời gian gửi yêu cầu kể cả "
                          "email; chạy lại toàn bộ ca thử, cập nhật hồ sơ kiểm thử; hoàn thiện báo cáo; "
                          "viết README cài đặt, dữ liệu demo khôi phục được; CV bản đầu của hai thành viên.",
     "Phiếu đánh giá, hồ sơ kiểm thử, báo cáo, README, CV"),
    ("Tuần 10 (14–20/12)", "Nghiệm thu thử với GVHD, sửa lỗi cuối; slide 15 phút, cập nhật video demo; khoá phiên "
                           "bản phần mềm và báo cáo ngày 20/12; mỗi thành viên ôn ERD, 3NF, nghiệp vụ các phân hệ, "
                           "luồng AI.",
     "Bản phần mềm và báo cáo khoá 20/12, slide, video"),
    ("Sau 20/12", "Nộp hồ sơ lên LMS và chuẩn bị báo cáo cuối kỳ trước hội đồng theo lịch của khoa.",
     "Hồ sơ nộp LMS"),
]

DOC = BODY = None
MAU = {}            # kiểu đoạn -> đoạn mẫu lấy từ báo cáo chính
TEN_KIEU = {}       # mã kiểu -> tên kiểu bỏ dấu cách
PORTRAIT = (453, 600)       # vùng tối đa cho hình (pt) trên trang dọc
LANDSCAPE = (700, 340)      # trang ngang: 700 x 468 trừ đề mục, câu dẫn và chú thích nằm cùng trang
CAO_ANH_MAN_HINH = 300      # hai ảnh màn hình liền nhau


def _text(el):
    return "".join(t.text or "" for t in el.iter(qn("w:t")))


def _style(el):
    """Tên kiểu đoạn bỏ dấu cách ("Noi dung" -> "Noidung"); mã kiểu trong tệp mẫu là số nên tra theo tên."""
    ps = el.find(qn("w:pPr") + "/" + qn("w:pStyle"))
    return TEN_KIEU.get(ps.get(qn("w:val")), "") if ps is not None else ""


def set_text(el, s):
    """Thay chữ của đoạn, giữ định dạng run đầu; '\\t' thành phần tử tab."""
    rs = el.findall(qn("w:r"))
    rpr = rs[0].find(qn("w:rPr")) if rs else None
    for child in list(el):
        if child.tag != qn("w:pPr"):
            el.remove(child)
    r = OxmlElement("w:r")
    if rpr is not None:
        r.append(copy.deepcopy(rpr))
    for k, part in enumerate(s.split("\t")):
        if k:
            r.append(OxmlElement("w:tab"))
        te = OxmlElement("w:t")
        te.text = part
        te.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        r.append(te)
    el.append(r)
    return el


def them(el):
    BODY.find(qn("w:sectPr")).addprevious(el)
    return el


def p(kieu, s=""):
    el = copy.deepcopy(MAU[kieu])
    sect = el.find(qn("w:pPr") + "/" + qn("w:sectPr"))
    if sect is not None:
        sect.getparent().remove(sect)
    return them(set_text(el, s))


def gach(s):
    return p("Gachdaudong", "–\t" + s)


def bang(tieu, header, rows, widths, lien=False):
    """Bảng trắng đen theo mẫu bảng của báo cáo chính; widths là tỉ lệ cột, tổng quy về 9071 twip."""
    tc = p("ChuthichBang", tieu)
    for el in (tc.getprevious(), tc):      # câu dẫn và chú thích không tách khỏi bảng
        if el is not None and el.tag == qn("w:p"):
            docx.text.paragraph.Paragraph(el, DOC._body).paragraph_format.keep_with_next = True
    mau = MAU["bang"]
    tbl = copy.deepcopy(mau)
    for tr in tbl.findall(qn("w:tr")):
        tbl.remove(tr)
    grid = tbl.find(qn("w:tblGrid"))
    for g in list(grid):
        grid.remove(g)
    tw = [int(9071 * w / sum(widths)) for w in widths]
    for w in tw:
        g = OxmlElement("w:gridCol")
        g.set(qn("w:w"), str(w))
        grid.append(g)
    tr_head, tr_body = mau.findall(qn("w:tr"))[:2]
    for k, row in enumerate([header] + [list(r) for r in rows]):
        tr = copy.deepcopy(tr_head if k == 0 else tr_body)
        tcs = tr.findall(qn("w:tc"))
        for tc in tcs:
            tr.remove(tc)
        for j, val in enumerate(row):
            tc = copy.deepcopy(tcs[0])
            tc.find(qn("w:tcPr") + "/" + qn("w:tcW")).set(qn("w:w"), str(tw[j]))
            ps = tc.findall(qn("w:p"))
            for x in ps[1:]:
                tc.remove(x)
            jc = ps[0].find(qn("w:pPr") + "/" + qn("w:jc"))
            if k > 0 and jc is not None:
                jc.set(qn("w:val"), "center" if len(str(val)) <= 6 else "left")
            set_text(ps[0], str(val))
            if k == 0:
                for r in ps[0].findall(qn("w:r")):
                    rp = r.find(qn("w:rPr"))
                    if rp is None:
                        rp = OxmlElement("w:rPr")
                        r.insert(0, rp)
                    rp.append(OxmlElement("w:b"))
            tr.append(tc)
        tbl.append(tr)
    if lien:                               # bảng không tách sang trang sau
        for tr in tbl.findall(qn("w:tr"))[:-1]:
            for q in tr.iter(qn("w:p")):
                docx.text.paragraph.Paragraph(q, DOC._body).paragraph_format.keep_with_next = True
    them(tbl)
    them(OxmlElement("w:p"))     # khoảng cách sau bảng


def hinh(ten_tep, chu_thich, ngang, cao_toi_da=None):
    png = IMG / (ten_tep + ".png")
    w, h = Image.open(png).size
    vung = LANDSCAPE if ngang else PORTRAIT
    s = min(vung[0] / w, vung[1] / h, (cao_toi_da or 10 ** 6) / h)
    el = OxmlElement("w:p")
    para = docx.text.paragraph.Paragraph(el, DOC._body)
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.keep_with_next = True
    para.add_run().add_picture(str(png), width=Pt(w * s), height=Pt(h * s))
    them(el)
    return p("ChuthichHinh", chu_thich)


def truong(ma):
    """Đoạn chứa một trường Word (mục lục, danh mục); Word điền nội dung khi cập nhật."""
    el = OxmlElement("w:p")
    for loai, chu in (("begin", None), (None, ma), ("separate", None), (None, None), ("end", None)):
        r = OxmlElement("w:r")
        if loai:
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), loai)
            r.append(fc)
        elif chu:
            it = OxmlElement("w:instrText")
            it.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            it.text = f" {chu} "
            r.append(it)
        else:
            t = OxmlElement("w:t")
            t.text = "Nhấn F9 để cập nhật."
            r.append(t)
        el.append(r)
    return them(el)


def sect(ngang):
    s = copy.deepcopy(BODY.find(qn("w:sectPr")))
    pg = s.find(qn("w:pgSz"))
    w, h = int(pg.get(qn("w:w"))), int(pg.get(qn("w:h")))
    pg.set(qn("w:w"), str(max(w, h) if ngang else min(w, h)))
    pg.set(qn("w:h"), str(min(w, h) if ngang else max(w, h)))
    if ngang:
        pg.set(qn("w:orient"), "landscape")
    elif pg.get(qn("w:orient")):
        del pg.attrib[qn("w:orient")]
    for x in s.findall(qn("w:pgNumType")):
        s.remove(x)
    return s


def ket_muc(el, ngang):
    """Kết thúc mục (section) tại đoạn el: các trang tới el theo hướng ngang/dọc."""
    el.get_or_add_pPr().append(sect(ngang))


def chuan_bi():
    """Mở báo cáo chính, giữ bìa và khung đầu, lấy đoạn mẫu, xoá phần còn lại."""
    global DOC, BODY
    DOC = docx.Document(str(SRC))
    BODY = DOC.element.body
    TEN_KIEU.update({st.style_id: st.name.replace(" ", "") for st in DOC.styles if st.type == 1})
    els = list(BODY)
    mau = {"Noidung": "Chương này", "Heading21": "1.1. ", "Heading31": "1.1.1. ", "Gachdaudong": "–",
           "ChuthichBang": "Bảng 1.1. ", "ChuthichHinh": "Hình 1.1. ", "Heading11": "DANH MỤC CÁC BẢNG",
           "Tieudekhongmucluc": "MỤC LỤC"}
    for kieu, dau in mau.items():
        el = next(e for e in els if e.tag == qn("w:p") and _style(e) == kieu and _text(e).startswith(dau))
        MAU[kieu] = copy.deepcopy(el)
        if kieu == "ChuthichBang":
            MAU["bang"] = copy.deepcopy(el.getnext())
    bia_het = next(i for i, e in enumerate(els) if e.find(".//" + qn("w:sectPr")) is not None)
    dau_mo_dau = next(i for i, e in enumerate(els) if _style(e) == "Heading11" and _text(e) == "MỞ ĐẦU")
    het_dau = els[dau_mo_dau - 1]          # đoạn kết mục phần đầu (số trang La Mã, chân trang)
    assert het_dau.find(".//" + qn("w:sectPr")) is not None, "không thấy ngắt mục trước MỞ ĐẦU"
    giu = set(els[:bia_het + 1]) | {het_dau, els[-1]}
    for e in els:
        if e not in giu:
            BODY.remove(e)
    for t in BODY.iter(qn("w:t")):       # bìa: thêm tên báo cáo dưới “ĐỒ ÁN CHUYÊN NGÀNH”
        if t.text == "ĐỒ ÁN CHUYÊN NGÀNH":
            t.text = "BÁO CÁO TIẾN ĐỘ TUẦN 8"
            truoc = t.getparent().getparent()
            dong = copy.deepcopy(truoc)
            set_text(dong, "ĐỒ ÁN CHUYÊN NGÀNH")
            truoc.addprevious(dong)
            break
    het_dau.getparent().remove(het_dau)
    return het_dau


def main():
    het_dau = chuan_bi()

    p("Tieudekhongmucluc", "MỤC LỤC")
    truong('TOC \\o "1-3" \\h \\z \\u')
    p("Heading11", "DANH MỤC CÁC BẢNG")
    truong('TOC \\h \\z \\t "Chu thich Bang,1"')
    hinh_dm = p("Heading11", "DANH MỤC CÁC HÌNH")
    docx.text.paragraph.Paragraph(hinh_dm, DOC._body).paragraph_format.page_break_before = False
    truong('TOC \\h \\z \\t "Chu thich Hinh,1"')
    them(het_dau)

    p("Heading21", "1. Vấn đề thực tế mà đề tài giải quyết")
    p("Heading31", "1.1. Bối cảnh và bất cập")
    for s in VAN_DE:
        p("Noidung", s)
    p("Heading31", "1.2. Hướng giải quyết")
    p("Noidung", HUONG)

    p("Heading21", "2. Kết quả đã thực hiện trong 7 tuần đầu")
    p("Heading31", "2.1. Tiến độ theo tuần")
    p("Noidung", "Bảng 2.1 tóm tắt kết quả từng tuần theo phiếu theo dõi tiến độ, và mọi tuần đều đã hoàn thành. "
                 "Các mục 2.2 – 2.5 trình bày sản phẩm chính của những tuần này.")
    bang("Bảng 2.1. Kết quả tuần 1–7", ["Tuần", "Thời gian", "Kết quả"], TUAN, [1.3, 2.6, 12.1])

    so = 0
    ngang_dang_mo = False
    cuoi = None
    for tieu, dan, tep, chu, ngang in HINH:
        if ngang and not ngang_dang_mo:
            ket_muc(cuoi if cuoi is not None else them(OxmlElement("w:p")), False)
            ngang_dang_mo = True
        elif not ngang and ngang_dang_mo:
            ket_muc(cuoi, True)
            ngang_dang_mo = False
        dau_trang = p("Heading31", tieu) if tieu else gach(dan)
        if ngang and cuoi is not None and _style(cuoi) == "ChuthichHinh":
            docx.text.paragraph.Paragraph(dau_trang, DOC._body).paragraph_format.page_break_before = True
        if tieu:
            gach(dan)
        so += 1
        cuoi = hinh(tep, f"Hình 2.{so}. {chu}", ngang)
    if ngang_dang_mo:
        ket_muc(cuoi, True)
    bang("Bảng 2.2. Công nghệ và phiên bản", ["Thành phần", "Công nghệ", "Phiên bản"], CONG_NGHE, [3.6, 7.4, 5.0])

    p("Heading31", "2.5. Sản phẩm và kiểm thử")
    for dan, tep, chu in ANH_SP:
        gach(dan)
        so += 1
        hinh(tep, f"Hình 2.{so}. {chu}", False, CAO_ANH_MAN_HINH)
    p("Noidung", "Về kiểm thử, 33 ca thử trên trình duyệt (10 ca khu – toà – căn – cư trú, 13 ca thu phí, 10 ca ngoại lệ "
                 "sự cố) và 157 kiểm thử tự động đều đạt sau khi nhóm sửa 9 lỗi mức cao tìm được khi kiểm thử toàn hệ "
                 "thống. Cả 16 yêu cầu chức năng đạt tiêu chí nghiệm thu; riêng mức ưu tiên do AI đưa ra chỉ đúng "
                 "68–80% nên AI chỉ được nâng mức. Hệ thống dùng mô hình qwen3-suco7 để phân loại, sau đó luật từ khoá "
                 "nâng mọi mô tả có dấu hiệu nguy hiểm lên Khẩn cấp. Bảng 2.3 là kết quả trên bốn bộ thử, không bộ nào "
                 "dùng để huấn luyện.")
    bang("Bảng 2.3. Kết quả phân loại sự cố của mô hình qwen3-suco7",
         ["Chỉ số", "120 câu thường gặp", "200 câu khó", "1.000 câu tự xây dựng", "500 phản ánh thật"], AI,
         [5.2, 2.7, 2.7, 2.7, 2.7], lien=True)

    p("Heading21", "3. Các chức năng quan trọng đã hoàn thành và chưa hoàn thành")
    p("Noidung", "Bảng 3.1 liệt kê các chức năng theo phân hệ. Số ghi trong ngoặc ở cột Trạng thái là số ca thử "
                 "trên trình duyệt đã đạt.")
    bang("Bảng 3.1. Trạng thái các chức năng quan trọng", ["Phân hệ", "Chức năng", "Trạng thái"], CHUC_NANG,
         [3.4, 8.4, 4.2])

    p("Heading21", "4. Những vấn đề hoặc khó khăn đang gặp phải")
    p("Heading31", "4.1. Khó khăn")
    for s in KHO_KHAN:
        gach(s)

    p("Heading21", "5. Kế hoạch hoàn thiện sản phẩm")
    p("Noidung", "Bảng 5.1 nêu công việc và sản phẩm của từng giai đoạn từ nay đến khi nộp hồ sơ.")
    bang("Bảng 5.1. Kế hoạch tuần 9, tuần 10", ["Thời gian", "Công việc", "Sản phẩm"], KE_HOACH, [2.8, 8.8, 4.4])

    # số trang thân bài bắt đầu từ 1 ở mục đầu tiên sau phần đầu
    dau_than = next(e for e in BODY.iterchildren()
                    if e.find(".//" + qn("w:sectPr")) is not None and BODY.index(e) > BODY.index(het_dau))
    s = dau_than.find(".//" + qn("w:sectPr"))
    n = OxmlElement("w:pgNumType")
    n.set(qn("w:start"), "1")
    s.find(qn("w:cols")).addprevious(n)
    bo_cuc.sua_thut(DOC)
    assert not bo_cuc.con_chong(DOC), bo_cuc.con_chong(DOC)
    DOC.save(str(OUT))
    print(f"đã ghi {OUT}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
