"""Bước 8 (22/12/2026, sửa tiếp 23/12/2026): sửa tại chỗ BẢN SAO báo cáo Word cho khớp chương trình, CSDL và hồ sơ kiểm thử hiện tại.

Đọc bản gốc ở D:/Downloads (không ghi đè), ghi bản sao vào D:/Downloads/BaoCao_DACN_sua_tuan8. Câu gốc không khớp thì dừng.
    python sua_buoc8.py            báo cáo chính
    python sua_buoc8_pl.py         phụ lục
Sau đó: cap_nhat_word.ps1 -Docx <bản sao>.
"""
import re
from copy import deepcopy
from pathlib import Path

from docx.oxml import OxmlElement
from docx.oxml.ns import qn

import luoc_do_chu
import so_do_v2 as sd
from sua_word import TaiLieu, chu, dat_o, ma_khong_ngat, thay_doan

GOC = Path(r"D:\Downloads")
RA = Path("D:/Downloads/BaoCao_DACN_sua_tuan8")
ANH = Path(__file__).resolve().parents[1] / "images_v2"
NGANG, DOC = (700, 430), (453, 640)      # khung hình trang ngang, trang dọc (pt)


def danh_so_hinh(t: TaiLieu) -> None:
    """Bỏ Hình 3.3 cũ nên Hình 3.4–3.10 lùi một số; làm trước mọi sửa đổi khác."""
    for p in t.body.iter(qn("w:p")):
        for w in p.iter(qn("w:t")):
            if w.text and re.search(r"Hình 3\.\d", w.text):
                w.text = re.sub(r"Hình 3\.(\d+)", lambda m: f"Hình 3.{int(m[1]) - (int(m[1]) > 3)}", w.text)


def hinh(t: TaiLieu) -> None:
    for i, ten, khung in [
        (281, "Hinh B1 BPMN xu ly su co AS-IS", NGANG), (316, "Hinh B2 BPMN xu ly su co TO-BE", NGANG),
        (318, "Hinh 1.5 So do trang thai yeu cau su co", NGANG), (327, "Hinh B3 BPMN thu phi thanh toan", NGANG),
        (331, "Hinh 1.9 So do ngu canh", NGANG), (376, "Hinh 2.1 ERD toan he thong", NGANG),
        (387, "Hinh 2.2 Luoc do quan he toan he thong", NGANG), (446, "Hinh 1.6 So do use case tong quat", NGANG),
        (454, "Hinh 3.2 Use case phan he su co", NGANG), (465, "Hinh 3.8 So do lop tong", NGANG),
        (482, "Hinh 3.11 Tuan tu bao su co AI phan loai", NGANG), (484, "Hinh 3.13 Tuan tu ky thuat vien hoan tat", NGANG),
        (486, "Hinh 3.14 Tuan tu quan ly duyet thanh toan", NGANG), (490, "Hinh 3.7 Hoat dong tiep nhan phan loai", DOC),
        (492, "Hinh 3.15 Hoat dong dieu phoi", DOC), (496, "Hinh 3.1 Kien truc trien khai", DOC),
    ]:
        w, h = t.hinh(i, ANH / f"{ten}.png", *khung)
        print(f"  hình khối {i}: {w:.0f} × {h:.0f} pt  {ten}")


def dau(t: TaiLieu) -> None:
    t.P(90, "cư dân và số liệu trong báo cáo là dữ liệu mô phỏng", "cư dân, sự cố và số liệu thu phí trong báo cáo là dữ liệu mô phỏng")
    t.P(90, "Riêng bộ phản ánh thật dùng để đánh giá AI lấy từ cổng công khai", "Riêng các phản ánh thật dùng để đánh giá AI lấy từ cổng công khai")
    t.P(90, "Số liệu đánh giá AI là kết quả đo trên các bộ thử ở mục 5.2, chưa phải kết quả vận hành tại chung cư.",
        "Kết quả kiểm thử và đánh giá AI ở Chương 4, Chương 5 đo trên dữ liệu thử, chưa phải kết quả vận hành tại chung cư.")
    t.P(91, "và gắn nhãn dữ liệu thử; mọi quyết định",
        "và gắn nhãn dữ liệu thử (nguồn nhãn của từng bộ thử ghi ở mục 5.2 và Phụ lục 5); mọi quyết định")
    t.P(92, "ngày 19 tháng 11 năm 2026", "ngày 22 tháng 12 năm 2026")


def chuong1(t: TaiLieu) -> None:
    t.P(245, "Thiết kế CSDL đạt 3NF cho", "Thiết kế CSDL theo 3NF cho")
    t.C(265, 6, 1, "tự giao thợ đúng chuyên môn, ít việc nhất;", "tự giao thợ đúng chuyên môn, đang nhận việc, phù hợp nhất về toà phụ trách và tải việc;")
    t.P(302, "nên cần giao theo chuyên môn và số việc đang mở của từng thợ.",
        "nên cần giao theo chuyên môn, ca làm và tải việc của từng thợ, có giới hạn số việc nhận cùng lúc.")
    t.them_doan(299, 304, "Khảo sát mới thực hiện ở một chung cư và không có biên bản, nên quy trình hiện tại là mô tả theo ghi nhận "
                "của nhóm, chưa được đơn vị xác nhận bằng văn bản. Phần thu phí là giả định.")
    t.D(307, "Hình 1.2 là sơ đồ BPMN", "Hình 1.2 là sơ đồ BPMN khi đã có hệ thống, gồm bốn làn: Người dùng, Hệ thống, Quản lý BQL và "
        "Kỹ thuật viên. Hệ thống lưu yêu cầu trước rồi mới phân loại. Yêu cầu khẩn cấp hoặc có dấu hiệu nguy hiểm đi thẳng sang bước "
        "tìm thợ, không chờ AI. Yêu cầu chưa đủ rõ được hỏi lại người dùng, còn khi không có thợ nhận được thì quản lý quyết định "
        "phân công hay từ chối.")
    t.C(312, 2, 2, "quy tắc chỉ cho nâng", "quy tắc chỉ cho nâng; yêu cầu khẩn cấp không chờ AI")
    t.C(312, 4, 2, "Thợ đúng chuyên môn có ít việc chưa xong nhất;", "Thợ đúng chuyên môn, đang nhận việc, có điểm điều phối cao nhất (BR-SC-12);")
    t.O(321, 1, 3, "Kèm giao việc", "Quản lý có thể tiếp nhận trước, phân công sau")
    t.O(321, 6, 3, "Bắt buộc ghi lý do", "Bắt buộc ghi lý do; mức Khẩn cấp không được tạm dừng")
    t.O(321, 7, 3, "Hạn SLA dời thêm", "Hạn dời thêm thời gian đã dừng; được nâng lên Khẩn cấp thì tự tiếp tục")
    t.rong_cot(321, [1300, 1500, 2271, 4000])

    b = 336   # Bảng 1.8 quy tắc nghiệp vụ
    t.O(b, 7, 1, "Hạn xử lý = lúc báo", "Hạn xử lý = lúc báo + thời hạn hoàn tất của mức ưu tiên + tổng thời gian các lần tạm dừng đã kết thúc; "
        "đổi mức ưu tiên thì tính lại theo mức mới, vẫn từ lúc báo. Yêu cầu Khẩn cấp không được tạm dừng.")
    t.C(b, 9, 1, "sự cố nguy hiểm lên Khẩn cấp.", "sự cố nguy hiểm lên Khẩn cấp. Chỉ quản lý được hạ mức, sau khi xác nhận đã kiểm tra và ghi lý do.")
    t.O(b, 9, 2, "Ứng dụng: bước gộp", "Ứng dụng: bước gộp kết quả AI, bước phân loại lại")
    t.O(b, 10, 1, "AI lỗi hoặc quá thời gian", "Mô tả có từ khoá nguy hiểm được nâng lên Khẩn cấp; yêu cầu Khẩn cấp được điều phối ngay, không chờ AI. "
        "Với yêu cầu khác, AI lỗi hoặc quá thời gian chờ thì giữ lựa chọn của người dùng; quản trị viên nhận tối đa một thư cảnh báo mỗi 30 phút.")
    t.O(b, 12, 1, "Tự giao cho thợ", "Tự giao cho thợ đúng chuyên môn, tài khoản không bị khoá, đang nhận việc, trong ca và chưa đủ số việc tối đa. "
        "Trong số đó chọn người có điểm điều phối cao nhất, tính theo toà phụ trách, tải việc và số việc gần quá hạn. "
        "Rò gas, người mắc kẹt luôn là Khẩn cấp, quản lý điều người, không giao thợ.")
    t.O(b, 16, 1, "Mã căn không trùng", "Mã căn không trùng, kể cả với căn đã xoá; muốn dùng lại mã thì khôi phục chính căn đó. Căn thuộc một toà, số tầng từ 1 trở lên.")
    t.O(b, 18, 1, "Ngày chuyển đi", "Ngày chuyển đi không trước ngày vào ở. Căn đang có người ở có đúng một người đại diện nhận thông báo; người đại diện "
        "chuyển đi thì vai trò này được bàn giao ngay trong cùng giao dịch, ưu tiên chủ hộ, rồi người thuê, rồi thành viên.")
    t.O(b, 18, 2, "CHECK (RB03)", "CHECK (RB03), UNIQUE có điều kiện, trigger TG4, TG5 và ứng dụng (LB13)")
    t.C(b, 19, 1, "để kích hoạt tài khoản hoặc nhận căn.", "để kích hoạt tài khoản hoặc nhận căn; được ghi là cư dân hay người đại diện thì chưa đủ để xem căn.")
    t.O(b, 20, 1, "Quản lý BQL có mọi quyền", "Quản lý BQL có mọi quyền nghiệp vụ, trừ sửa tài khoản và phân quyền (danh sách tài khoản chỉ được xem); quản trị viên có toàn quyền.")
    t.C(b, 21, 1, "Hạn thanh toán = ngày lập + 7 ngày.", "Kỳ là tháng dùng dịch vụ, không suy ra từ ngày lập. Hạn thanh toán = ngày lập + 7 ngày.")
    t.C(b, 23, 1, "không vượt số còn lại.", "không vượt số còn lại, kể cả khi hai người thao tác cùng lúc.")

    f = 350   # Bảng 1.11 yêu cầu chức năng
    t.O(f, 1, 2, "UC01", "UC13; đăng nhập là tiền điều kiện chung")
    t.O(f, 5, 1, "AI xác định", "Luật từ khoá phát hiện nguy hiểm; AI xác định loại, mức ưu tiên, nguy hiểm, câu hỏi lại, nhóm xử lý")
    t.O(f, 5, 5, "Ca “mùi gas”", "Ca “mùi gas” người dùng chọn mức Thấp được luật nâng lên Khẩn cấp; người dùng chọn “Khác” thì AI điền loại")
    t.O(f, 6, 1, "Tự điều phối", "Tự điều phối: giao thợ đúng chuyên môn, đang nhận việc, điểm điều phối cao nhất; email theo vai trò")
    t.O(f, 6, 5, "Sự cố điện", "Sự cố điện được giao cho thợ điện đang trong ca có điểm cao nhất; thợ đã đủ việc không được giao")
    t.O(f, 7, 1, "Quản lý tiếp nhận", "Quản lý tiếp nhận, phân công, giao lại, đổi ưu tiên, từ chối; gộp yêu cầu cùng một sự cố; đặt ca làm, số việc tối đa của thợ")
    t.O(f, 8, 2, "UC15", "UC16")
    t.O(f, 10, 2, "UC04", "UC04 – UC06, UC22")
    t.O(f, 12, 3, "Quản trị", "Quản lý, Quản trị")
    t.O(f, 13, 1, "Lập hoá đơn tháng", "Lập hoá đơn tháng tự động, hoá đơn phát sinh; ghi chỉ số điện nước, đăng ký dịch vụ của căn; quản lý bảng giá")
    t.O(f, 13, 2, "UC08", "UC08, UC17, UC18, UC24")
    t.O(f, 15, 2, "UC20", "UC18, UC23")
    moi = t.them_dong(f, 16, ["FR-18", "Kiểm định kết quả phân loại của AI, xuất mẫu đã duyệt", "UC26", "Quản lý", "Could",
                              "Mỗi lần phân loại được duyệt nhiều nhất một lần; tệp xuất không có tài khoản, số yêu cầu"])
    a = deepcopy(moi)
    for tc, s in zip(a.findall(qn("w:tc")), ["FR-17", "Cảnh báo khu vực có sự cố lặp lại, lập lịch kiểm tra", "UC25", "Quản lý", "Could",
                                             "Chỉ lập lịch cho khu vực đang có cảnh báo, trong 90 ngày; không trùng lịch còn mở"]):
        dat_o(tc, s)
    moi.addprevious(a)
    t.O(354, 2, 2, "Mọi ràng buộc", "Khoá, miền giá trị và điều kiện trên một dòng khai báo ở CSDL; quy tắc liên bảng quan trọng có thêm trigger. "
        "Quy tắc chỉ kiểm tra ở ứng dụng được ghi rõ (mục 2.5).")
    t.O(358, 2, 4, "UC04", "UC04, UC06")
    t.O(358, 3, 4, "UC15", "UC16")
    t.C(358, 4, 3, "Giao thợ đúng chuyên môn, ít việc nhất;", "Giao thợ đúng chuyên môn, đang nhận việc, điểm điều phối cao nhất;")


def chuong2(t: TaiLieu) -> None:
    t.P(362, "15 thực thể", "20 thực thể")
    t.P(362, "20 bảng", "25 bảng")
    for r in reversed([
        ["CAU_HINH_DIEU_PHOI_THO", "Toà phụ trách, ca làm, số việc tối đa của thợ", "Chỉ thợ mới có; đổi không cần sửa chương trình"],
        ["NHOM_SU_CO_BAO_TRI", "Các yêu cầu cùng một sự cố", "Nhiều người báo một sự cố, mỗi yêu cầu vẫn có trạng thái riêng"],
        ["NHAT_KY_QUYET_DINH_BAO_TRI", "Mỗi lần phân loại, giao việc, kèm kết quả AI lúc đó", "Biết vì sao yêu cầu được xếp loại, giao cho ai"],
        ["DUYET_MAU_BAO_TRI", "Quản lý kiểm định một lần AI phân loại", "Giữ nhãn đúng của người duyệt tách khỏi kết quả AI"],
        ["LICH_KIEM_TRA_BAO_TRI", "Lịch kiểm tra khu vực hay hỏng", "Việc phòng ngừa, không gắn với yêu cầu nào"],
    ]):
        t.them_dong(364, 20, r)
    t.them_doan(366, 378, "Ba ghi chú trên Hình 2.1 là những điều kiện mà bản số không diễn tả được; chúng thành ràng buộc LB13, RB06 và LB06 ở mục 2.5.")

    # lược đồ dạng chữ: 20 dòng cũ phải khớp CSDL, trừ hai bảng có cột mới; thêm năm dòng
    dong = {n: "".join(r[0] for r in luoc_do_chu.dong(n, sd.rd_cols(n)))[2:] for n in luoc_do_chu.THU_TU}
    lech = [n for k, n in enumerate(luoc_do_chu.THU_TU[:20]) if chu(t.b[391 + k])[1:] != dong[n]]
    assert lech == ["CuTru", "YeuCauBaoTri"], lech
    thay_doan(t.b[395], ", VaiTroTrongHo, NgayVaoO", ", VaiTroTrongHo, LaDaiDien, NgayVaoO")
    cuoi = t.b[410]
    for n in luoc_do_chu.THU_TU[20:]:
        cuoi.addnext(dong_luoc_do(t, n))
        cuoi = cuoi.getnext()
    moi = dong_luoc_do(t, "YeuCauBaoTri")
    t.b[401].addnext(moi)
    t.body.remove(t.b[401])

    t.D(412, "Một lược đồ đạt 3NF", "Một lược đồ đạt 3NF khi mọi thuộc tính không khoá phụ thuộc đầy đủ và trực tiếp vào khoá [5]; BCNF chặt hơn: vế trái "
        "của mọi phụ thuộc hàm không tầm thường đều là siêu khoá. Nhóm xét lược đồ logic, tức các cột được ghi vào chứ không kể cột tự tính, với tập phụ "
        "thuộc hàm rút ra từ quy tắc nghiệp vụ và liệt kê ở Phụ lục 3. Khoá ứng viên phải đúng trên mọi dòng, kể cả dòng đã xoá mềm; khoá duy nhất có điều "
        "kiện, như mỗi căn một hoá đơn phí tháng mỗi kỳ, chỉ là ràng buộc. Kết quả là 24 trong 25 quan hệ đạt BCNF, vì vế trái luôn là khoá "
        "chính hoặc khoá tự nhiên đã khai báo duy nhất. Riêng NhatKyQuyetDinhBaoTri vừa giữ nguyên kết quả mô hình trả về (KetQuaMoHinh) để truy vết, vừa ghi loại sự cố và mức ưu tiên đọc từ kết quả đó "
        "ra hai cột để lọc, thống kê. Hai cột này phụ thuộc vào một cột không khoá nên quan hệ chỉ đạt 2NF; nhóm chấp nhận vì ứng dụng chỉ thêm, không sửa dòng nhật ký. Khi cài đặt, HoaDon và ChiTietHoaDon có thêm các cột tiền tự tính (TongTien, ConNo, ThanhTien) phụ thuộc "
        "vào cột không khoá nên hai bảng này không còn đạt BCNF. Đây là ngoại lệ có chủ đích: cơ sở dữ liệu tự tính lại các cột đó mỗi lần ghi nên chúng không thể lệch.")
    t.them_dong(425, 13, ["RB14", "CauHinhDieuPhoiTho", "Giờ vào ca, giờ hết ca nằm trong một ngày; số việc tối đa từ 1 đến 100.", "Miền giá trị"])
    t.P(427, "thì có thêm trigger.", "thì có thêm trigger. Ràng buộc nào ở Bảng 2.5 chỉ ghi “Ứng dụng” thì cơ sở dữ liệu không tự chặn khi sửa trực tiếp.")
    t.O(429, 5, 2, "Hạn xử lý", "Hạn xử lý = ngày báo + thời hạn hoàn tất của mức ưu tiên + tổng thời gian các lần tạm dừng đã kết thúc.")
    t.O(429, 6, 3, "Trigger TG3", "Trigger TG3; ứng dụng kiểm tra số dư khi lưu")
    t.O(429, 7, 3, "Ứng dụng", "Ứng dụng ghi trong cùng giao dịch; khung nhìn đối chiếu để phát hiện chênh lệch")
    t.C(429, 10, 2, "lượng tiêu thụ cùng căn cùng kỳ", "lượng tiêu thụ của căn trong kỳ dịch vụ (không theo ngày lập)")
    t.O(429, 12, 2, "Hoá đơn đã có", "Hoá đơn còn tiền đã thu phải hoàn hết trước khi huỷ; huỷ hoá đơn thì huỷ thanh toán đang chờ.")
    t.O(429, 13, 2, "Căn có người ở", "Căn đang có người ở có đúng một người đại diện; căn chưa bàn giao hoặc đã xoá không có người ở.")
    t.O(429, 13, 3, "Chỉ mục", "Chỉ mục duy nhất có điều kiện; trigger TG4, TG5; ứng dụng chọn người kế nhiệm")
    t.O(431, 25, 4, "+", "+ (CanHoId, LaDaiDien, NgayChuyenDi, DaXoa)")
    t.O(431, 26, 4, "+", "+ (TinhTrangCanHo, DaXoa)")
    t.P(433, "Ba trigger ở Bảng 2.7 chỉ kiểm tra rồi chấp nhận hoặc từ chối lệnh ghi, không tự ghi thêm dữ liệu;",
        "Năm trigger ở Bảng 2.7 chỉ kiểm tra rồi chấp nhận hoặc từ chối lệnh ghi, không tự thay đổi dữ liệu nghiệp vụ. TG4 và TG5 chờ đến cuối giao dịch mới "
        "kiểm tra, vì lúc bàn giao người đại diện có một thời điểm căn tạm thời chưa có ai đại diện;")
    tg3 = t.them_dong(435, 3, ["TG5", "Cuối giao dịch có đổi tình trạng hoặc xoá mềm một căn", "Căn còn người ở không được xoá, không được chuyển về Chưa bàn giao",
                               "Huỷ cả giao dịch, báo lỗi", "LB13"])
    a = deepcopy(tg3)
    for tc, s in zip(a.findall(qn("w:tc")), ["TG4", "Cuối giao dịch có thêm, sửa hoặc xoá dòng cư trú", "Căn còn người ở có đúng một người đại diện; nếu dòng cư trú đổi căn thì xét cả hai căn",
                                             "Huỷ cả giao dịch, báo lỗi", "LB13"]):
        dat_o(tc, s)
    tg3.addprevious(a)
    t.P(437, "20 bảng", "25 bảng")
    t.C(439, 2, 1, "ba trigger", "năm trigger")
    t.O(439, 5, 2, "3.1", "3.5")
    t.O(439, 6, 1, "Mọi quan hệ", "Các quan hệ của lược đồ logic đạt BCNF, trừ một bảng nhật ký; mỗi thông tin lưu một nơi, đơn giá chỉ ở bảng giá; chỉ chép số chốt lên chứng từ")


def dong_luoc_do(t: TaiLieu, ten: str):
    """Một dòng lược đồ chữ: chép đoạn mẫu, khoá chính gạch chân, khoá ngoại in nghiêng."""
    p = deepcopy(t.b[410])
    rs = p.findall(qn("w:r"))
    for r in rs[1:]:
        p.remove(r)
    for k, (s, gach, ngh) in enumerate(luoc_do_chu.dong(ten, sd.rd_cols(ten))):
        r = OxmlElement("w:r")
        if gach or ngh:
            rpr = OxmlElement("w:rPr")
            if ngh:
                rpr.append(OxmlElement("w:i"))
            if gach:
                u = OxmlElement("w:u")
                u.set(qn("w:val"), "single")
                rpr.append(u)
            r.append(rpr)
        if k == 0:
            r.append(OxmlElement("w:tab"))
            s = s.split("\t")[1]
        w = OxmlElement("w:t")
        w.text = s
        w.set(qn("xml:space"), "preserve")
        r.append(w)
        p.append(r)
    return p


UC03 = [
    ["Tác nhân", "Người dùng; tác nhân phụ: Mô hình AI, Dịch vụ email"],
    ["Mục tiêu", "Sự cố được ghi nhận và chuyển đến đúng người xử lý"],
    ["Tiền điều kiện", "Người dùng đã đăng nhập và đang cư trú tại căn (BR-SC-01)."],
    ["Hậu điều kiện", "Có một yêu cầu ở trạng thái Mới gửi hoặc Đã tiếp nhận, có hạn xử lý và dòng lịch sử đầu tiên."],
    ["Luồng chính", "1. Người dùng mô tả sự cố, cho biết xảy ra trong căn hay ở khu vực chung; có thể chọn loại, mức ưu tiên và đính kèm ảnh.\n"
     "2. Hệ thống kiểm tra dấu hiệu nguy hiểm, cấp số yêu cầu, tính hạn xử lý và lưu.\n3. Người dùng thấy ngay yêu cầu vừa gửi.\n"
     "4. Hệ thống nhờ Mô hình AI phân loại ở nền rồi gộp với lựa chọn của người dùng (BR-SC-09).\n"
     "5. Hệ thống giao cho thợ đúng chuyên môn, đang nhận việc và có điểm điều phối cao nhất, rồi gửi thư giao việc (BR-SC-12)."],
    ["Điểm mở rộng", "Sau bước 4, nếu mô tả chưa đủ rõ: UC22 Bổ sung thông tin sự cố."],
    ["Luồng thay thế", "Ở bước 4, nếu yêu cầu đã là Khẩn cấp hoặc có dấu hiệu nguy hiểm: sang thẳng bước 5.\n"
     "Ở bước 4, nếu AI lỗi hoặc quá thời gian chờ: giữ lựa chọn của người dùng, báo quản trị viên (BR-SC-10).\n"
     "Ở bước 5, nếu mô tả mơ hồ: chưa giao thợ, người dùng và quản lý nhận câu hỏi làm rõ.\n"
     "Ở bước 5, nếu rò gas hoặc có người mắc kẹt: quản lý nhận thư để điều người.\n"
     "Ở bước 5, nếu không có thợ phù hợp: quản lý nhận thư “Cần phân công”.\nỞ bước 5, nếu mức Khẩn cấp: quản lý nhận thêm thư “Cần theo dõi”."],
    ["Ngoại lệ", "Chưa cư trú ở căn nào: không cho tạo.\nKhu vực chung không ghi vị trí: báo lỗi tại ô Vị trí.\n"
     "Gửi lại cùng nội dung trong 2 phút: mở yêu cầu đã có, không tạo thêm.\nGửi thư lỗi: ghi lại lỗi, yêu cầu đã lưu không bị ảnh hưởng."],
]
UC16 = [
    ["Tác nhân", "Kỹ thuật viên; tác nhân phụ: Dịch vụ email"],
    ["Mục tiêu", "Sự cố được sửa xong và có kết quả lưu lại để người dùng nghiệm thu"],
    ["Tiền điều kiện", "Kỹ thuật viên đã đăng nhập; yêu cầu được giao cho chính họ (BR-SC-04)."],
    ["Hậu điều kiện", "Yêu cầu ở trạng thái Đã xử lý, có kết quả và dòng lịch sử; người báo nhận thư."],
    ["Luồng chính", "1. Kỹ thuật viên xem các việc được giao và chọn một yêu cầu.\n2. Đến nơi, kỹ thuật viên bắt đầu xử lý; yêu cầu chuyển Đang xử lý.\n"
     "3. Sửa xong, kỹ thuật viên ghi nguyên nhân, cách xử lý, có thể kèm ảnh nghiệm thu.\n"
     "4. Hệ thống lưu kết quả, chuyển yêu cầu sang Đã xử lý và gửi thư cho người báo."],
    ["Luồng thay thế", "Giữa bước 2 và 3, nếu phải chờ vật tư hoặc hẹn lịch: kỹ thuật viên tạm dừng kèm lý do; khi tiếp tục, hạn dời đúng thời gian đã dừng "
     "(BR-SC-07). Yêu cầu Khẩn cấp không được tạm dừng.\nKhi đang tạm dừng mà quản lý nâng lên Khẩn cấp: yêu cầu tự trở lại Đang xử lý.\n"
     "Sau bước 4, nếu người dùng báo chưa khắc phục (UC06): yêu cầu trở lại Đang xử lý."],
    ["Ngoại lệ", "Mở việc của người khác: trả về không tìm thấy.\nHoàn tất mà chưa ghi kết quả: bị chặn (BR-SC-06).\n"
     "Gửi thư lỗi: ghi lại lỗi, kết quả đã lưu không bị ảnh hưởng."],
]


def chuong3(t: TaiLieu) -> None:
    t.D(444, "Hình 3.1 là sơ đồ use case", "Mỗi use case ở Hình 3.1 là một mục tiêu mà tác nhân đạt được sau khi làm việc với hệ thống. Trừ kích hoạt tài khoản (UC02), mọi use "
        "case đều yêu cầu đăng nhập, nên đăng nhập được ghi ở tiền điều kiện chứ không vẽ thành use case. Các bước nhập liệu, đính ảnh và chuyển trạng thái nằm "
        "trong đặc tả và sơ đồ hoạt động. Quản trị viên kế thừa quản lý BQL nên làm được mọi việc của quản lý, thêm quản lý tài khoản, quyền (UC13). UC22 mở rộng UC03: khi "
        "mô tả chưa đủ rõ, người dùng trả lời câu hỏi làm rõ rồi yêu cầu được phân loại lại. Các use case UC08, UC17 – UC21, UC23 và UC24 thuộc phân hệ thu phí, "
        "trong đó hoá đơn tháng (UC18) còn được tác vụ nền tự lập. Mã UC01, UC07 và UC15 để trống vì ba use case này đã được gộp hoặc chuyển thành tiền điều kiện.")
    t.D(449, "Hai use case trọng tâm", "Hình 3.2 là sơ đồ của phân hệ sự cố, phân hệ trọng tâm của đề tài. Hai use case chính UC03 và UC16 được đặc tả ở Bảng 3.1 và Bảng 3.2. Ở UC03, "
        "Mô hình AI và Dịch vụ email là hai tác nhân phụ. Phân loại và điều phối là các bước bên trong UC03 nên không vẽ riêng; quản lý chỉnh lại kết quả điều phối ở UC11, người dùng nghiệm thu ở UC06.")
    t.body.remove(t.b[450])
    t.dat_bang(452, UC03)
    t.D(455, "Hình 3.2.", "Hình 3.2. Sơ đồ use case phân hệ sự cố")
    t.D(457, "Ở Hình 3.3", "Mục tiêu của kỹ thuật viên ở UC16 là xử lý xong việc được giao. Xem việc, bắt đầu, tạm dừng, tiếp tục và đính ảnh nghiệm thu là các bước trong luồng của đặc "
        "tả (Bảng 3.2), không phải use case riêng.")
    t.dat_bang(459, UC16)
    for i in (463, 464):
        t.body.remove(t.b[i])
    t.them_doan(470, 470, "Điều phối và kiểm định AI: CauHinhDieuPhoiTho là phần riêng của NguoiDung khi người đó là thợ (hợp thành, 0..1). NhomSuCoBaoTri gom các yêu cầu cùng một sự cố. "
                "NhatKyQuyetDinhBaoTri ghi từng lần phân loại, giao việc; DuyetMauBaoTri là kết quả quản lý kiểm định một lần phân loại. LichKiemTraBaoTri gắn với ToaNha.")
    t.P(469, " Một người dùng có thể có nhiều lần cư trú (CuTru).", "")
    t.P(471, "vì thao tác do tác vụ nền làm không gắn với người nào, và khi xoá một tài khoản thì nhật ký của người đó vẫn được giữ.",
        "vì tác vụ nền cũng ghi nhật ký, và nhật ký được giữ khi xoá tài khoản.")
    t.P(473, "(chỉ ghi số lượng; xoá căn thì đăng ký xoá theo nên là hợp thành)", "(hợp thành)")
    t.D(472, "TrangThaiYeuCau, LoaiSuCo", "TrangThaiYeuCau, LoaiSuCo, TrangThaiHoaDon, TrangThaiThanhToan, CachTinh là các kiểu liệt kê, đúng thứ tự giá trị lưu trong cơ sở dữ liệu; mức ưu tiên là lớp MucUuTien.")
    t.body.remove(t.b[475])
    t.P(478, "Phần còn lại Model chạy nền: gọi mô hình AI, AI lỗi", "Phần còn lại Model chạy nền: yêu cầu khẩn cấp hoặc nguy hiểm được điều phối ngay, yêu cầu khác thì gọi mô hình AI trước; AI lỗi")
    t.P(477, "Mô hình AI và dịch vụ email là dịch vụ ngoài, cũng chỉ Model gọi tới. Trên sơ đồ, khung", "Mô hình AI và dịch vụ email cũng chỉ do Model gọi. Khung")
    t.P(478, "nếu không có căn hoặc dữ liệu sai, trang được trả lại kèm lỗi. Khi dữ liệu hợp lệ,", "dữ liệu sai thì trang được trả lại kèm lỗi. Nếu hợp lệ,")
    t.P(480, " của người dùng và tổng các xác nhận đang chờ, kể cả số này,", " của người đó và tổng các xác nhận đang chờ")
    t.P(480, "trong một lần lưu.", "trong một lần lưu; hoá đơn vừa bị người khác đổi thì lần lưu này bị từ chối.")
    t.P(489, "tác vụ nền của Model mới nhờ AI phân loại rồi điều phối.", "tác vụ nền của Model điều phối ngay yêu cầu khẩn cấp hoặc nguy hiểm, còn yêu cầu khác thì nhờ AI phân loại trước.")
    t.P(489, "Hình 3.8 là phần điều phối trong Model; cùng lúc,", "Hình 3.8 là phần điều phối trong Model. Hệ thống bỏ qua thợ đang nghỉ, ngoài ca hoặc đã đủ việc rồi chọn người có điểm cao nhất; "
        "điểm tăng khi thợ phụ trách đúng toà, giảm theo tải việc và số việc gần quá hạn. Cùng lúc,")


def chuong4(t: TaiLieu) -> None:
    t.P(511, "CSDL thử dùng đúng lược đồ ở Chương 2, gồm 5 toà", "CSDL thử gồm 5 toà")
    t.P(511, "được xoá sau khi kiểm tra xong.", "được xoá sau khi kiểm tra xong. Ngày 23/12/2026, các ca ở Bảng 4.3, 4.4 và 4.6 được chạy lại trên một CSDL tạm tạo từ mã nguồn hiện tại, "
        "đúng lược đồ 25 bảng ở Chương 2, với dữ liệu mẫu do ứng dụng tự nạp.")
    t.P(521, "được tổng hợp ở Bảng 4.3.", "được tổng hợp ở Bảng 4.3, trong đó hai dòng cuối là ca tự động chạy trên PostgreSQL.")
    b = 523
    t.O(b, 5, 0, "Xoá căn trống", "Xoá căn rồi dùng lại mã")
    t.O(b, 5, 1, "Xoá căn chưa", "Xoá căn, tạo căn mới cùng mã, sau đó bấm khôi phục")
    t.O(b, 5, 2, "Xoá mềm", "Tạo mới bị chặn vì mã thuộc căn đã xoá; khôi phục trả lại đúng căn cũ và lịch sử của nó")
    t.C(b, 9, 2, "chuyển đi lần hai trả 404", "chuyển đi lần hai chỉ nhận thông báo, lịch sử không đổi")
    t.C(b, 10, 1, "sang Để trống", "sang Chưa bàn giao")
    t.them_dong(b, 10, ["Sửa thẳng trong CSDL", "Dùng lệnh SQL bỏ hết người đại diện, hoặc thêm người đại diện thứ hai", "PostgreSQL từ chối cả hai lệnh, dữ liệu cũ giữ nguyên"])
    t.them_dong(b, 10, ["Hai quản lý thao tác cùng lúc", "Người cuối chuyển đi đúng lúc có người mới vào; hai quản lý chọn hai người đại diện khác nhau", "Căn còn người luôn có đúng một người đại diện"])
    t.P(527, "sẽ lập bù.", "sẽ lập bù. Kỳ là tháng dùng dịch vụ, tách khỏi ngày lập: hoá đơn của tháng trước lấy chỉ số của đúng tháng đó, còn đơn giá và hạn tính theo lúc lập.")
    t.P(527, "được tổng hợp ở Bảng 4.4.", "được tổng hợp ở Bảng 4.4. Sáu dòng cuối là ca tự động chạy trên PostgreSQL, trong đó hai quản lý là hai phiên đăng nhập gửi yêu cầu cùng lúc, và kết quả là số đọc lại từ CSDL.")
    for r in reversed([
        ["Hai quản lý duyệt cùng một khoản", "Hoá đơn 100.000 đ, một khoản 60.000 đ đang chờ", "Chỉ ghi nhận một lần: đã thu 60.000 đ, còn nợ 40.000 đ, một dòng nhật ký"],
        ["Hai quản lý duyệt hai khoản vượt nợ", "Hoá đơn 100.000 đ, hai khoản 60.000 đ đang chờ", "Một khoản được duyệt; duyệt lại khoản kia bị chặn vì vượt số còn lại"],
        ["Hai quản lý cùng hoàn tiền", "Khoản đã thu 80.000 đ, mỗi người hoàn 50.000 đ", "Chỉ hoàn một lần, số đã thu còn 30.000 đ"],
        ["Hai quản lý cùng lập hoá đơn tháng", "Một căn chưa có hoá đơn kỳ này", "Chỉ một hoá đơn được lập"],
        ["Duyệt thanh toán khi hệ thống đang tính phí trễ", "Hai hoá đơn 100.000 đ quá hạn; duyệt 60.000 đ của hoá đơn thứ nhất", "Hoá đơn thứ nhất tính phí trên 40.000 đ còn nợ; hoá đơn thứ hai vẫn được tính phí"],
        ["Lập hoá đơn cho tháng trước", "Căn có chỉ số hai tháng liền; tháng này lập hoá đơn của tháng trước", "Kỳ và lượng tiêu thụ là của tháng trước; hạn = ngày lập + 7"],
    ]):
        t.them_dong(529, 13, r)
    t.P(534, "tự giao cho thợ nước có ít việc chưa xong nhất.", "tự giao cho thợ nước.")
    # Ngày 29/11 ứng dụng còn dùng suco5, suco7 dùng từ 03/12 (DanhSach_YeuCau_BaoCao.md); câu gốc bị đổi tên mô hình hàng loạt.
    t.P(540, "với mô hình qwen3-suco7 trên bản sao CSDL, thư chỉ ghi vào nhật ký.", "trên bản sao CSDL với mô hình khi đó là qwen3-suco5, thư chỉ ghi vào nhật ký.")
    t.P(540, "và giao thợ nước.", "và giao thợ nước. Ngày 23/12/2026, nhóm thử lại từ lúc báo đến lúc nghiệm thu với mô hình đang dùng là qwen3-suco7, trên một CSDL tạm; "
        "sự cố ống nước rò được xếp đúng loại, giao thợ nước và đóng sau khi người dùng xác nhận.")
    t.P(542, "cũng bị chặn.", "cũng bị chặn. Bốn dòng cuối của Bảng 4.6 là ca tự động về yêu cầu Khẩn cấp.")
    for r in reversed([
        ["Tạm dừng yêu cầu Khẩn cấp", "Thợ, rồi quản lý tạm dừng việc đang xử lý", "Bị chặn với cả hai vai trò"],
        ["Nâng lên Khẩn cấp khi đang dừng", "Dừng 30 phút, tiếp tục, dừng 15 phút rồi quản lý nâng mức", "Tự trở lại Đang xử lý; hạn = lúc báo + 2 giờ + 45 phút đã dừng"],
        ["Hạ mức Khẩn cấp", "Thiếu xác nhận hoặc thiếu lý do; sau đó đủ cả hai", "Thiếu thì mức và hạn giữ nguyên; đủ thì đổi sang mức Cao, hạn 8 giờ, ghi người sửa"],
        ["AI đang bận", "AI chưa trả lời yêu cầu trước thì có người báo mùi gas", "Yêu cầu mùi gas được điều phối ngay, không gọi AI"],
    ]):
        t.them_dong(544, 10, r)
    t.P(548, "dời thêm đúng thời gian tạm dừng.", "dời thêm đúng thời gian tạm dừng; riêng yêu cầu Khẩn cấp không được tạm dừng.")


def chuong5(t: TaiLieu) -> None:
    t.D(558, "Chương này trình bày", "Chương này trình bày kiểm thử toàn hệ thống, đánh giá mô hình AI, mức đáp ứng yêu cầu và cách triển khai. Bảng 5.1 là kết quả chạy ngày 23/12/2026 trên mã "
        "nguồn hiện tại. 33 ca trên trình duyệt được thử lần đầu trong các ngày 06/11 đến 29/11, nay chạy lại đủ và chụp ảnh từng ca. Kiểm thử tự động gồm 205 ca, có ca chạy "
        "với nhiều bộ dữ liệu nên tổng là 300 lượt trên PostgreSQL. Tình huống, dữ liệu, kết quả mong đợi, kết quả thực tế và ảnh của từng ca nằm trong hồ sơ kiểm thử đi kèm báo cáo; "
        "Phụ lục 6 tóm tắt hồ sơ và cách chạy lại.")
    t.O(560, 1, 3, "Bảng 4.3", "Bảng 4.3, mười dòng đầu")
    t.O(560, 2, 3, "Bảng 4.4", "Bảng 4.4, 13 dòng đầu")
    t.O(560, 3, 3, "Bảng 4.6", "Bảng 4.6, mười dòng đầu")
    t.O(560, 4, 0, "Kiểm thử tự động", "Kiểm thử tự động (20 nhóm)")
    t.O(560, 4, 1, "189", "300 lượt")
    t.O(560, 4, 2, "189", "300")
    t.O(560, 4, 3, "Hồ sơ", "Phụ lục 6, hồ sơ kiểm thử")
    t.P(562, "Đợt kiểm thử phát hiện 9 lỗi mức cao (Bảng 5.2), 8 lỗi mức trung bình và 7 lỗi mức thấp; trong số này có 1 lỗi sau đó được xác định không phải lỗi (địa chỉ của toà, mục 2.4).",
        "Đợt này có 24 phát hiện: 9 mức cao (Bảng 5.2), 8 mức trung bình và 7 mức thấp. Một phát hiện mức thấp về địa chỉ của toà sau đó được xác định không phải lỗi (mục 2.4), nên còn 23 lỗi.")
    b = 564
    t.O(b, 1, 1, "Quản lý BQL", "Bảng VaiTro_Quyen chưa được dùng để kiểm tra quyền")
    t.O(b, 1, 2, "Kiểm tra quyền", "Kiểm tra quyền theo VaiTro_Quyen ở từng phân hệ (mục 4.2)")
    c1 = deepcopy(t.dong(b)[1])
    for tc, s in zip(c1.findall(qn("w:tc")), ["Phân quyền", "Quản lý BQL vào được trang tài khoản, phân quyền và tự thêm vai trò quản trị cho mình",
                                              "Chặn quản lý sửa tài khoản, phân quyền; không cho tự khoá mình, tự bỏ vai trò quản trị"]):
        dat_o(tc, s)
    t.dong(b)[1].addprevious(c1)
    t.them_cot(b, 0, ["Mã"] + [f"C{k}" for k in range(1, 10)], [620, 1300, 3700, 3450])
    t.P(566, "Sau khi sửa, 189 kiểm thử tự động đều đạt trên bộ nhớ và trên PostgreSQL.",
        "Ngày 22/12/2026, nhóm rà ràng buộc và cho nhiều quản lý thao tác cùng lúc, tìm thêm 16 lỗi, như mã của căn đã xoá cấp được cho căn khác, hai xác nhận gửi cùng lúc cộng lại vượt số nợ, "
        "hay yêu cầu Khẩn cấp vẫn tạm dừng được; khi lập lại hồ sơ kiểm thử, nhóm tìm thêm 3 lỗi về thông báo trên giao diện. Ngày 23/12/2026, nhóm thử lập hoá đơn và tính phí trễ cùng lúc với duyệt thanh toán, tìm và sửa thêm 1 lỗi: "
        "một hoá đơn vừa được duyệt tiền làm cả lô hoá đơn quá hạn không được cộng phí trễ trong lượt đó. Như vậy có 34 lỗi được tìm thêm và sửa sau đợt 06/11. Các lỗi này không "
        "phân mức nên không nằm trong Bảng 5.2; nguyên nhân, cách sửa và ca chạy lại của từng lỗi có trong hồ sơ kiểm thử.")
    t.D(568, "Hệ thống dùng mô hình", "Hệ thống dùng mô hình qwen3-suco7 để phân loại sự cố. Luật từ khoá chạy trước, nâng mọi mô tả có dấu hiệu nguy hiểm (mùi khét, tia lửa, bị giật, vật sắp rơi…) lên Khẩn "
        "cấp và vẫn hoạt động khi AI tắt. Bảng 5.3 có hai loại kết quả. Bốn cột đầu là các bộ thử dùng khi phát triển: 120 câu thường gặp, 200 câu khó (không dấu, viết tắt, nói giảm), 1.000 câu do nhóm tự xây dựng "
        "và 500 phản ánh thật trên cổng Phản ánh hiện trường thành phố Huế (Phụ lục 5). Mô hình không được huấn luyện trên các bộ này, nhưng nhóm đã dựa vào chúng để chọn mô hình và chỉnh luật, nên kết quả có thể "
        "cao hơn khi gặp dữ liệu mới. Cột cuối là 208 phản ánh mới trên cùng cổng, gửi từ 29/11 đến 20/12/2026, được lấy sau khi mô hình và luật đã cố định và chỉ chấm một lần.")
    b = 570
    w = [2230, 1300, 1230, 1430, 1430, 1450]
    t.them_cot(b, 5, ["208 phản ánh mới", "89,9%", "78,8%", "99,5%", "68,6%", "97,0%", "–", "2,2"], w)
    t.D(571, "Trên bộ 1.000 câu", "Trên 208 phản ánh mới, hệ thống đúng loại sự cố 89,9% và đúng mức ưu tiên 78,8%, gần với các bộ trước. Phần phát hiện nguy hiểm giảm rõ: hệ thống bắt được 48 trên 70 ca, tức 68,6% (khoảng "
        "tin cậy 95% từ 57,0% đến 78,2%), và chỉ xếp đúng 2 trên 9 câu mức Khẩn cấp. Nhãn của bộ này do AI gắn trước khi chạy mô hình, chưa có người kiểm tra, nên kết quả chỉ để tham khảo. Hai phép đo khác cũng cho thấy "
        "con số trên các bộ phát triển là lạc quan. Với 47 câu trong bộ 500 phản ánh do thành viên nhóm tự gắn nhãn, hệ thống bắt được 12 trên 17 ca nguy hiểm. Bộ 1.000 câu thực ra là 250 tình huống, mỗi tình huống bốn "
        "cách viết; hệ thống bắt đủ cả bốn cách viết ở 33 trên 42 tình huống nguy hiểm.")
    t.them_doan(572, 571, "Vì vậy, AI chỉ giữ vai trò gợi ý. Luật từ khoá bắt thêm 8 ca AI bỏ sót trên bốn bộ đầu và 1 ca trên bộ mới, nhưng giá trị chính của luật là vẫn chạy khi AI lỗi. Mức ưu tiên đúng 68–80% và gần như "
                "luôn lệch không quá một bậc, nên AI chỉ được nâng mức, không hạ mức người dùng chọn, và quản lý luôn phân loại lại được (BR-SC-09). Mỗi lần phân loại mất khoảng 2 giây, đạt mục tiêu dưới 5 giây của NFR-04.")
    t.P(572, "bốn bộ thử", "các bộ thử")
    t.P(574, "đúng trên dữ liệu thử của nhóm.", "đúng trên dữ liệu thử của nhóm, chưa phải kết quả vận hành thật.")
    b = 576
    t.O(b, 5, 2, "Đạt ca", "Đạt ca mùi gas nhờ luật; AI đúng mức ưu tiên 68–80%, bỏ sót 22 trên 70 ca nguy hiểm ở bộ phản ánh mới")
    t.O(b, 6, 1, "Mục 4.5.1", "Mục 4.5.1, Bảng 4.6; kiểm thử tự động loại thợ nghỉ, ngoài ca, đủ việc")
    t.O(b, 14, 1, "Bảng 4.4", "Bảng 4.4: xác nhận chuyển khoản, duyệt, từ chối, thu tiền mặt, hai quản lý duyệt cùng lúc")
    t.O(b, 15, 1, "Bảng 4.4", "Bảng 4.4: hoàn tiền, hoàn cùng lúc, huỷ, phí trễ, tính phí trễ khi đang duyệt thanh toán")
    t.O(b, 18, 1, "Mục 2.5", "Mục 2.5; CHECK, khoá và năm trigger được thử bằng lệnh SQL vi phạm cố ý (Bảng 4.3)")
    t.O(b, 18, 2, "Đạt", "Đạt với ràng buộc đặt ở CSDL; các quy tắc còn lại do ứng dụng kiểm tra")
    t.O(b, 19, 1, "Bảng 4.6", "Bảng 4.6: tắt AI vẫn lưu được yêu cầu; AI bận thì yêu cầu Khẩn cấp vẫn được điều phối")
    t.them_dong(b, 16, ["FR-18", "Kiểm thử tự động: chỉ xuất mẫu đã duyệt, tệp không có tài khoản hay số yêu cầu", "Đạt"])
    t.them_dong(b, 16, ["FR-17", "Kiểm thử tự động: chỉ lập lịch cho khu vực đang cảnh báo, chặn lịch trùng", "Đạt"])
    t.P(581, "Ràng buộc và ngoại lệ được chặn ở máy chủ, số trên báo cáo khớp với truy vấn SQL và 189 kiểm thử tự động đều đạt.",
        "Ngoại lệ được chặn ở máy chủ; chuyển trạng thái, tổng thanh toán và người đại diện của căn còn được PostgreSQL kiểm tra, và số liệu vẫn đúng khi hai quản lý thao tác cùng lúc. Số trên báo cáo khớp với truy vấn SQL.")
    t.P(581, "Trên bốn bộ thử, mô hình AI đúng loại sự cố 89,1–93,5%, phát hiện 93,5–100% sự cố nguy hiểm và mỗi lần phân loại mất khoảng 2 giây.",
        "Mô hình AI đúng loại sự cố 89,1–93,5% và mỗi lần phân loại mất khoảng 2 giây.")
    t.P(581, "Mức ưu tiên do AI đưa ra chỉ đúng 68–80% nên AI chỉ được nâng mức;",
        "AI phát hiện 93,5–100% sự cố nguy hiểm trên các bộ thử dùng khi phát triển nhưng chỉ 68,6% trên phản ánh mới, và bộ này do AI gắn nhãn, chưa có người kiểm tra. Mức ưu tiên do AI đưa ra chỉ đúng 68–80% nên AI chỉ được nâng mức;")
    t.P(581, "KPI sự cố mới tính trên dữ liệu thử.", "khảo sát hiện trạng mới dựa trên một chung cư và không có biên bản; KPI sự cố mới tính trên dữ liệu thử. Vì vậy, đồ án chưa đủ căn cứ để kết luận về hiệu quả khi áp dụng thật.")
    t.them_doan(582, 582, "Nhờ người gắn nhãn lại bộ phản ánh mới, bổ sung mô tả sự cố trong chung cư để đo lại khả năng phát hiện nguy hiểm.")
    t.them_doan(605, 605, "Phụ lục 6. Hồ sơ kiểm thử và cách chạy lại")


def trinh_bay(t: TaiLieu) -> None:
    """Cột mã đủ rộng để không ngắt giữa mã; ảnh ngay dưới bảng có khoảng hở."""
    t.rong_cot(354, [1120, 1304, 6647])
    t.rong_cot(358, [850, 3100, 1000, 2900, 1221])
    t.rong_cot(425, [850, 2450, 4150, 1621])
    t.rong_cot(429, [850, 2280, 2700, 1800, 1441])
    for i in (524, 530, 537):
        ppr = t.b[i].find(qn("w:pPr"))
        sp = ppr.find(qn("w:spacing"))
        if sp is None:
            sp = OxmlElement("w:spacing")
            ppr.insert_element_before(sp, "w:ind", "w:contextualSpacing", "w:mirrorIndents", "w:suppressOverlap", "w:jc", "w:textDirection",
                                      "w:textAlignment", "w:textboxTightWrap", "w:outlineLvl", "w:divId", "w:cnfStyle", "w:rPr", "w:sectPr", "w:pPrChange")
        sp.set(qn("w:before"), "160")


def main() -> None:
    RA.mkdir(exist_ok=True)
    t = TaiLieu(GOC / "BaoCao_DACN.docx")
    danh_so_hinh(t)
    for f in (hinh, dau, chuong1, chuong2, chuong3, chuong4, chuong5, trinh_bay, ma_khong_ngat):
        f(t)
    t.doc.save(str(RA / "BaoCao_DACN.docx"))
    print("đã ghi", RA / "BaoCao_DACN.docx")


if __name__ == "__main__":
    main()
