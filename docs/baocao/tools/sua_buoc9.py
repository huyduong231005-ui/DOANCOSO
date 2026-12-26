"""Bước 9 (26/12/2026): sửa tại chỗ báo cáo, phụ lục, hướng dẫn cho khớp bản mã sau khi rà bộ nộp.

    python sua_buoc9.py <thư mục nguồn> <thư mục đích> [ảnh danh sách tài khoản] [ảnh phân công sự cố]

Thư mục nguồn có ba tệp Word của bước 8 (BaoCao_DACN_sua_tuan8); câu gốc không khớp thì dừng. Sau đó chạy cap_nhat_word.ps1.
"""
import re
import sys
from copy import deepcopy
from pathlib import Path

from docx.oxml.ns import qn

from sua_buoc8 import dong_luoc_do
from sua_word import TaiLieu, chu, dat_o, ma_khong_ngat, thay_doan


def bang_luat_va_ai(t: TaiLieu) -> None:
    """Bảng 5.4 mới (số lấy từ Bảng PL.31), đặt sau phần nhận xét Bảng 5.3; bảng đối chiếu yêu cầu thành Bảng 5.5."""
    dan = t.them_doan(577, 575, "Bảng 5.4 cho thấy vì sao cần cả luật và AI. Luật chỉ khớp các cụm từ cố định, nên khi chạy riêng chỉ bắt được 26,9% ca nguy hiểm "
                      "trong 500 phản ánh thật và 15,7% trong 208 phản ánh mới. AI hiểu được nhiều cách diễn đạt hơn, bắt được 92,5% và 67,1%. Đổi lại, AI báo động giả "
                      "ở 1,6–3,7% số câu không nguy hiểm, còn luật gần như không báo nhầm (Phụ lục 5).")
    ten = t.them_doan(573, dan, "Bảng 5.4. Tỉ lệ phát hiện sự cố nguy hiểm của luật từ khoá và AI")
    bang = deepcopy(t.b[574])
    for tr in t.dong(bang):
        tr.remove(tr.findall(qn("w:tc"))[-1])
    t.rong_cot(bang, [2670, 1700, 1500, 1500, 1700])
    for tc, chu_moi in zip(t.dong(bang)[0].findall(qn("w:tc")), ["Bộ thử", "Số ca nguy hiểm", "Luật riêng", "AI riêng", "AI kèm luật"], strict=True):
        dat_o(tc, chu_moi)
    t.dat_bang(bang, [["120 câu thường gặp", "22", "68,2%", "100,0%", "100,0%"], ["200 câu khó", "42", "50,0%", "92,9%", "97,6%"],
                      ["1.000 câu tự xây dựng", "168", "52,4%", "90,5%", "93,5%"], ["500 phản ánh thật", "93", "26,9%", "92,5%", "93,5%"],
                      ["208 phản ánh mới", "70", "15,7%", "67,1%", "68,6%"]])
    ten.addnext(bang)
    # Đoạn 576 giờ đứng ngay sau bảng: lấy định dạng đoạn sau bảng của 575 để có khoảng cách.
    t.b[576].replace(t.b[576].find(qn("w:pPr")), deepcopy(t.b[575].find(qn("w:pPr"))))
    t.P(576, "Vì vậy, AI chỉ giữ vai trò gợi ý. Luật từ khoá bắt thêm 8 ca AI bỏ sót trên bốn bộ đầu và 1 ca trên bộ mới, nhưng giá trị chính của luật là vẫn chạy khi AI lỗi.",
        "Luật bắt thêm 8 ca AI bỏ sót trên bốn bộ đầu và 1 ca trên bộ mới, nhưng giá trị chính của luật là vẫn chạy khi AI lỗi. Vì vẫn còn bỏ sót, AI chỉ giữ vai trò gợi ý.")
    t.P(579, "Bảng 5.4", "Bảng 5.5")
    t.P(580, "Bảng 5.4", "Bảng 5.5")


# Hình vẽ lại ngày 26/12 sau khi dò với mã nguồn và chuẩn UML: (khối ảnh, tệp trong images_v2, rộng, cao tối đa theo pt).
HINH_MOI = [(315, "Hinh B2 BPMN xu ly su co TO-BE", 700, 430), (451, "Hinh 1.6 So do use case tong quat", 700, 420),
            (458, "Hinh 3.2 Use case phan he su co", 700, 430), (484, "Hinh 3.11 Tuan tu bao su co AI phan loai", 700, 430),
            (488, "Hinh 3.14 Tuan tu quan ly duyet thanh toan", 700, 430), (492, "Hinh 3.7 Hoat dong tiep nhan phan loai", 453, 471),
            (494, "Hinh 3.15 Hoat dong dieu phoi", 453, 300), (498, "Hinh 3.1 Kien truc trien khai", 453, 340)]
ANH_V2 = Path(__file__).resolve().parents[1] / "images_v2"


def so_do(t: TaiLieu) -> None:
    """Thay 8 hình và sửa lời văn đi kèm cho khớp."""
    for i, ten, rong, cao in HINH_MOI:
        w, h = t.hinh(i, ANH_V2 / f"{ten}.png", rong, cao)
        print(f"  {ten}: {w:.0f} × {h:.0f} pt")
    t.P(306, "Yêu cầu chưa đủ rõ được hỏi lại người dùng, còn", "Yêu cầu chưa đủ rõ được hỏi lại người dùng và báo cho quản lý, còn")
    t.C(349, 7, 1, "Quản lý tiếp nhận,", "Quản lý tạo yêu cầu thay người dùng, tiếp nhận,")
    t.C(349, 7, 2, "UC11", "UC11, UC27")
    t.P(377, "nhật ký chỉ ghi tên bảng và mã dòng bị đổi, không nối tới bảng đó, để giữ được", "nhật ký chỉ ghi tên bảng và mã dòng bị đổi để giữ được")
    t.P(382, "cho phép rỗng nếu là (0,1).", "cho phép rỗng nếu là (0,1). Mối kết hợp 1 – 1 làm tương tự, thêm điều kiện khoá ngoại không trùng.")
    t.P(385, "theo ký pháp chân gà, cùng bố cục với ERD.", "theo ký pháp chân gà.")
    t.P(449, "thêm quản lý tài khoản, quyền (UC13).", "thêm quản lý tài khoản, quyền (UC13); nhân viên mới đặt mật khẩu qua thư là bước cuối của use case này. "
        "UC27 dành cho người báo qua điện thoại: quản lý nhập yêu cầu rồi tự phân công, không qua AI.")
    t.P(479, "Khung opt chỉ chạy khi điều kiện đúng,", "Khung break là nhánh lỗi, xảy ra thì bỏ phần còn lại của sơ đồ. Khung opt chỉ chạy khi điều kiện đúng,")
    t.P(479, "là lời gọi không chờ trả lời.", "là lời gọi không chờ trả lời. Sơ đồ vẽ ở mức thiết kế; trong mã nguồn, vài thao tác ngắn như ghi thanh toán nằm ngay ở Controller.")
    t.P(479, "và là lớp duy nhất đọc, ghi «CSDL» PostgreSQL. Mô hình AI và dịch vụ email cũng chỉ do Model gọi.", "và đọc, ghi «CSDL» PostgreSQL, gọi Mô hình AI, dịch vụ email.")
    t.P(471, "cài đặt bằng hai bảng trung gian nên không vẽ thành lớp", "cài đặt bằng hai bảng trung gian")
    t.P(481, "Model chỉ tìm trong các việc được giao cho người đang đăng nhập; nếu không thấy, hệ thống trả về trang không tìm thấy (BR",
        "Model chỉ tìm trong các việc được giao cho người đang đăng nhập; không thấy thì trả về trang không tìm thấy (BR")
    t.P(476, "mỗi khoản thu (phí quản lý, điện, nước, gửi xe, sửa chữa) là một loại dịch vụ có đơn giá và cách tính.", "mỗi khoản thu là một loại dịch vụ có đơn giá và cách tính.")
    t.P(480, "Phần còn lại Model chạy nền: yêu cầu khẩn cấp hoặc nguy hiểm được điều phối ngay, yêu cầu khác thì gọi mô hình AI trước; AI lỗi",
        "Phần còn lại Model chạy nền: yêu cầu khẩn cấp hoặc nguy hiểm được điều phối ngay, yêu cầu khác gọi AI trước; AI lỗi")
    t.D(482, "Hình 3.6 gồm hai phần", "Ở Hình 3.6, người dùng gửi xác nhận trước; Model kiểm tra hoá đơn thuộc căn đó, tổng xác nhận đang chờ không vượt số còn nợ, rồi "
        "lưu thanh toán ở trạng thái Chờ xác nhận. Quản lý đối chiếu sao kê rồi duyệt; Model kiểm tra lại, cộng số đã trả và cập nhật hoá đơn trong một lần lưu. "
        "Hoá đơn vừa bị người khác đổi thì không lưu. Khoản bị từ chối chuyển sang Thất bại kèm lý do.")
    t.P(481, "được lưu trong một giao dịch, rồi hệ thống gửi thư kết quả cho người báo.", "được lưu trong một giao dịch rồi gửi thư cho người báo.")
    t.P(491, "hệ thống hỏi lại người dùng; còn", "hệ thống hỏi lại người dùng và báo quản lý; còn")
    t.P(491, "Hình 3.8 là phần điều phối trong Model.", "Nút tròn có dấu chéo chỉ kết thúc luồng của nó, các luồng song song khác vẫn chạy. Hình 3.8 là phần điều phối trong Model.")
    t.P(497, "gồm máy người dùng, máy chủ ứng dụng, máy chủ cơ sở dữ liệu và máy chủ AI.", "gồm máy người dùng, máy chủ ứng dụng, máy chủ cơ sở dữ liệu, máy chủ AI và máy chủ email.")


# Đổi tên và gộp bảng ngày 26/12 (migration GopBangSuCo): 25 bảng còn 23.
DOI_TEN = [("YeuCauBaoTri", "YeuCauSuCo"), ("CauHinhDieuPhoiTho", "HoSoTho"), ("LichKiemTraBaoTri", "LichKiemTra"),
           ("YEU_CAU_BAO_TRI", "YEU_CAU_SU_CO"), ("CAU_HINH_DIEU_PHOI_THO", "HO_SO_THO"), ("LICH_KIEM_TRA_BAO_TRI", "LICH_KIEM_TRA")]


def xoa(t: TaiLieu, *khoi) -> None:
    for x in khoi:
        e = t.b[x] if isinstance(x, int) else x
        e.getparent().remove(e)


def doi_ten_bang(t: TaiLieu) -> None:
    for p in t.body.iter(qn("w:p")):
        for cu, moi in DOI_TEN:
            while cu in chu(p):     # tên có thể bị cắt làm nhiều run
                thay_doan(p, cu, moi, nhieu=True)


def gop_bang(t: TaiLieu) -> None:
    """Chương 2, 3 theo lược đồ 23 bảng."""
    for i, ten in ((375, "Hinh 2.1 ERD toan he thong"), (387, "Hinh 2.2 Luoc do quan he toan he thong"), (467, "Hinh 3.8 So do lop tong")):
        w, h = t.hinh(i, ANH_V2 / f"{ten}.png", 700, 430)
        print(f"  {ten}: {w:.0f} × {h:.0f} pt")
    t.P(361, "20 thực thể", "18 thực thể")
    t.P(361, "25 bảng", "23 bảng")
    t.O(363, 13, 1, "Mỗi lần đổi", "Mỗi lần đổi trạng thái, giao việc, sửa phân loại, gộp nhóm")
    t.O(363, 23, 0, "NHAT_KY", "NHAT_KY_PHAN_LOAI")
    t.O(363, 23, 1, "Mỗi lần", "Mỗi lần phân loại: AI đề xuất gì, áp dụng gì, quản lý duyệt ra sao")
    t.O(363, 23, 2, "Biết vì sao", "Biết vì sao yêu cầu được xếp loại; nhãn người duyệt không đè lên kết quả AI")
    dong = t.dong(363)
    xoa(t, dong[22], dong[24])
    t.rong_cot(363, [2950, 3080, 3040])
    t.P(377, "Hoá đơn phí sửa chữa ghi", "Các yêu cầu cùng một sự cố được gộp thành nhóm bằng cách trỏ về một yêu cầu gốc, nên “có yêu cầu gốc” "
        "nối YEU_CAU_SU_CO với chính nó. Hoá đơn phí sửa chữa ghi")
    # Điều này đã ghi ở khung chú thích trên Hình 2.1 và đoạn 378.
    t.P(377, "Một yêu cầu xảy ra tại một căn hoặc ở khu vực chung của một toà, không đồng thời cả hai. ", "")
    for i, bang in ((401, "YeuCauSuCo"), (403, "LichSuYeuCau"), (413, "NhatKyPhanLoai")):
        t.b[i].addnext(dong_luoc_do(t, bang))
        xoa(t, i)
    xoa(t, 412, 414)
    t.P(417, "24 trong 25 quan hệ", "22 trong 23 quan hệ")
    t.P(417, "Riêng NhatKyQuyetDinhBaoTri vừa", "Riêng NhatKyPhanLoai vừa")
    t.P(417, "nhóm chấp nhận vì ứng dụng chỉ thêm, không sửa dòng nhật ký.", "nhóm chấp nhận vì ba cột đó được ghi cùng lúc và không bao giờ sửa lại.")
    t.P(420, "không lưu lại.", "không lưu lại. Nhóm sự cố không cần bảng riêng, vì các yêu cầu cùng nhóm trỏ về yêu cầu gốc.")
    t.them_dong(430, 14, ["RB15", "YeuCauSuCo", "Yêu cầu gốc (nếu có) phải là một yêu cầu khác.", "Liên thuộc tính"])
    cuoi = t.dong(430)[15]
    moi = deepcopy(cuoi)
    for tc, s in zip(moi.findall(qn("w:tc")), ["RB16", "NhatKyPhanLoai", "Kết quả duyệt, người duyệt và ngày duyệt cùng có hoặc cùng trống.", "Liên thuộc tính"], strict=True):
        dat_o(tc, s)
    cuoi.addnext(moi)
    t.P(442, "25 bảng", "23 bảng")
    t.P(472, "áp dụng đúng một MucUuTien.", "áp dụng đúng một MucUuTien. Các yêu cầu cùng một sự cố trỏ về một yêu cầu gốc (yeuCauGoc).")
    t.D(473, "Điều phối và kiểm định AI", "Điều phối và kiểm định AI: HoSoTho là phần riêng của NguoiDung khi người đó là thợ (hợp thành, 0..1). NhatKyPhanLoai ghi từng lần phân loại "
        "yêu cầu và kết quả quản lý duyệt lần đó. LichKiemTra gắn với ToaNha.")
    t.P(513, "25 bảng", "23 bảng")
    doi_ten_bang(t)


def bao_cao(t: TaiLieu) -> None:
    so_do(t)
    gop_bang(t)
    # Chương 1, 2: quy tắc
    t.C(335, 21, 1, "căn chưa bàn giao không lập.", "căn chưa bàn giao, hoặc có đồng hồ mà chưa ghi chỉ số của kỳ, thì chưa lập.")
    t.C(335, 24, 1, "chưa duyệt thì chưa bị cộng.", "chưa duyệt thì chưa bị cộng; nợ phát sinh lại do hoàn tiền sau hạn thì ân hạn tính từ ngày hoàn.")
    t.P(336, "Quản trị viên chỉnh được thời hạn này trong bảng MucUuTien mà không cần sửa mã nguồn.",
        "Ban quản lý chỉnh được thời hạn này ở trang điều phối kỹ thuật viên.")
    t.O(434, 9, 3, "Ứng dụng điền sẵn", "Ứng dụng đối chiếu với kỳ trước; thay đồng hồ thì phải đánh dấu")
    # Chương 4
    t.P(513, "Ngày 23/12/2026, các ca", "Ngày 26/12/2026, các ca")
    t.P(513, "với dữ liệu mẫu do ứng dụng tự nạp.", "với dữ liệu mẫu do ứng dụng tự nạp, trong đó có 96 sự cố mô phỏng của ba tháng gần nhất.")
    t.P(520, "không gắn theo email trùng. Người quên", "không gắn theo email trùng. Tài khoản nhân viên do quản trị viên tạo; người được tạo tự đặt mật khẩu "
        "qua liên kết trong thư. Người quên")
    t.P(529, "lần chạy sau trong tháng sẽ lập bù.", "lần chạy sau trong tháng sẽ lập bù. Căn có đồng hồ mà chưa ghi chỉ số của kỳ thì chưa được lập; "
        "trang hoá đơn nhắc quản lý ghi số, ghi xong thì hoá đơn được lập ở lần chạy sau.")
    # Chương 5
    t.P(562, "Bảng 5.1 là kết quả chạy ngày 23/12/2026", "Bảng 5.1 là kết quả chạy ngày 26/12/2026")
    t.P(562, "gồm 205 ca", "gồm 221 ca")
    t.P(562, "tổng là 300 lượt", "tổng là 317 lượt")
    t.O(564, 4, 0, "Kiểm thử tự động (20 nhóm)", "Kiểm thử tự động (21 nhóm)")
    t.O(564, 4, 1, "300 lượt", "317 lượt")
    t.O(564, 4, 2, "300", "317")
    t.P(570, "Như vậy có 36 lỗi được tìm thêm và sửa sau đợt 06/11. Các lỗi này không phân mức nên không nằm trong Bảng 5.2; chi tiết từng lỗi có trong hồ sơ kiểm thử.",
        "Ngày 26/12/2026, nhóm rà lại bản dựng trước khi nộp và sửa thêm 14 mục, như lập phí khi chưa ghi đồng hồ làm hoá đơn thiếu tiền nước, "
        "ảnh tải lên không mở được trên bản dựng, hay chưa có màn hình tạo tài khoản nhân viên. Như vậy có 50 mục được tìm thêm và sửa sau đợt 06/11. "
        "Các mục này không phân mức nên không nằm trong Bảng 5.2 mà ghi trong hồ sơ kiểm thử.")
    t.P(572, "Mô hình không được huấn luyện trên các bộ này, nhưng nhóm đã dựa vào chúng để chọn mô hình và chỉnh luật, nên",
        "Các bộ này tách khỏi dữ liệu huấn luyện, trừ hai câu ngắn của bộ 120 câu chỉ khác câu huấn luyện ở dấu tiếng Việt. "
        "Nhóm đã dựa vào chúng để chọn mô hình và chỉnh luật, nên")
    bang_luat_va_ai(t)
    # Nguồn nhãn: nhóm xác nhận ngày 26/12/2026 đã rà lại toàn bộ các bộ thử.
    t.P(575, "Nhãn của bộ này do AI gắn trước khi chạy mô hình, chưa có người kiểm tra, nên kết quả chỉ để tham khảo.",
        "Nhãn của bộ này do AI gắn trước khi chạy mô hình, sau đó nhóm đã rà lại toàn bộ, cũng như nhãn của bốn bộ trước.")
    t.P(587, "và bộ này do AI gắn nhãn, chưa có người kiểm tra.", "và bộ này do AI gắn nhãn rồi nhóm rà lại, chưa có người gắn nhãn độc lập.")
    t.P(590, "Nhờ người gắn nhãn lại bộ phản ánh mới", "Nhờ người ngoài nhóm gắn nhãn độc lập bộ phản ánh mới")
    t.P(582, "mới phản ánh dữ liệu thử (3 yêu cầu trong tháng 11) nên", "mới phản ánh dữ liệu thử và dữ liệu mô phỏng nên")

    t.them_doan(584, 584, "Trước khi dùng thật, cần khai báo tên miền được phép truy cập, tài khoản gửi thư và tài khoản ngân hàng nhận chuyển khoản, và đặt "
                      "lịch sao lưu CSDL. Các tài khoản mẫu bị tắt sẵn, chỉ dùng được khi người chạy tự đặt mật khẩu trong tệp cấu hình. Đến nay nhóm mới chạy hệ thống trên máy của mình, chưa đặt trên máy chủ thật.")


def gop_bang_pl(t: TaiLieu) -> None:
    """Phụ lục 3 lấy lại từ CSDL (tu_dien_du_lieu); bỏ Bảng PL.25, PL.27 cũ và đánh lại số các bảng sau."""
    import luoc_do_chu
    import tu_dien_du_lieu as td

    t.P(34, "đến Bảng PL.28", "đến Bảng PL.26")
    t.P(34, "Bảng NhomSuCoBaoTri còn cột PhienBan để phát hiện hai người cùng sửa một nhóm. ", "")
    t.P(61, "mỗi lần đổi trạng thái hoặc giao việc", "mỗi sự kiện của yêu cầu")
    t.P(81, "NhatKyQuyetDinhBaoTri – mỗi lần phân loại, giao việc hoặc gộp sự cố", "NhatKyPhanLoai – mỗi lần phân loại và kết quả quản lý duyệt")
    for i, bang in ((58, "YeuCauSuCo"), (60, "AnhYeuCau"), (62, "LichSuYeuCau"), (72, "HoaDon"), (78, "HoSoTho"), (82, "NhatKyPhanLoai"), (86, "LichKiemTra")):
        t.dat_bang(i, td.bang_tu_dien(bang)[1])
    t.rong_cot(82, [int(g.get(qn("w:w"))) for g in t.b[62].find(qn("w:tblGrid"))])
    t.dat_bang(89, td.dong_ban_so())
    t.P(92, "Ở 24 quan hệ", "Ở 22 quan hệ")
    t.P(92, "Riêng NhatKyQuyetDinhBaoTri có", "Riêng NhatKyPhanLoai có")
    t.dat_bang(94, [td.dong_phu_thuoc(x) for x in luoc_do_chu.THU_TU])
    xoa(t, 79, 80, 83, 84)
    doi_ten_bang(t)
    for p in t.body.iter(qn("w:p")):
        for n in sorted({int(x) for x in re.findall(r"PL\.(\d+)", chu(p)) if int(x) > 27 or int(x) == 26}):
            if "đến Bảng PL.26" not in chu(p):
                thay_doan(p, f"PL.{n}", f"PL.{n - (1 if n == 26 else 2)}")


def phu_luc(t: TaiLieu) -> None:
    t.O(8, 9, 3, "Đã có hướng dẫn", "Hoàn thành hồ sơ, hướng dẫn cài đặt và sử dụng; chưa có người dùng thử")
    t.O(8, 10, 3, "Đã sửa lỗi cuối", "Đã sửa lỗi cuối, khoá phiên bản ngày 26/12; chờ nghiệm thu với giảng viên hướng dẫn")
    t.P(109, "sau đó AI rà lại toàn bộ nhãn, còn nhóm đọc lướt 100 câu và tự gắn nhãn 47 câu.", "sau đó AI rà lại, rồi nhóm rà lại toàn bộ và tự gắn nhãn 47 câu.")
    t.P(109, "được soạn cùng lúc với câu, không có người thứ hai gắn độc lập.", "được soạn cùng lúc với câu, nhóm đã rà lại toàn bộ, không có người thứ hai gắn độc lập.")
    t.P(110, "Nhãn do AI gắn và khoá lại trước khi chạy mô hình, chưa có người kiểm tra;", "Nhãn do AI gắn và khoá lại trước khi chạy mô hình, sau khi chấm thì nhóm rà lại toàn bộ;")
    t.D(111, "Bảng PL.31 so sánh", "Bảng PL.31 ghi số ca cụ thể của phần so sánh ở Bảng 5.4 trong báo cáo, thêm tỉ lệ không báo động giả. AI và luật là cách hệ thống đang chạy.")
    t.P(14, "Email đầy đủ và mật khẩu mẫu của từng tài khoản nằm trong tệp t/Data/SeedData.cs.",
        "Các tài khoản này bị tắt sẵn; muốn dùng thì đặt mật khẩu chung ở dòng Demo__Password của tệp t/.env trước khi chạy.")
    t.P(124, "ngày 23/12/2026", "ngày 26/12/2026")
    t.P(125, "ngày 23/12/2026", "ngày 26/12/2026")
    for hang, cot, cu, moi in [(2, 1, "68", "70"), (2, 2, "125", "127"), (3, 1, "20", "23"), (3, 2, "22", "25"), (4, 1, "81", "92"), (4, 2, "112", "124")]:
        t.O(126, hang, cot, cu, moi)
    t.them_dong(129, 5, ["Hoá đơn tháng cần đủ chỉ số; phí trễ sau khi hoàn tiền", "TD-210, TD-211",
                         "Thiếu chỉ số thì chưa lập, ghi xong lập đúng lượng tiêu thụ; ân hạn tính từ ngày hoàn tiền"])
    t.P(130, "khoảng 6 phút", "khoảng 4 đến 6 phút")
    gop_bang_pl(t)
    ma_khong_ngat(t)


def huong_dan(t: TaiLieu, anh: Path | None, phan_cong: Path | None = None) -> None:
    t.P(98, "ví dụ hành lang tầng 12.", "ví dụ hành lang tầng 12. Người ở nhiều căn cần chọn đúng căn gặp sự cố trước.")
    t.P(158, "biểu tượng mũi tên dùng để ghi nhận chuyển đi.", "biểu tượng mũi tên dùng để ghi nhận chuyển đi. Nếu căn còn nợ, phần mềm nhắc số tiền trước khi bạn xác nhận.")
    t.P(164, "Đơn giá các dịch vụ", "Chỉ số cũ được lấy từ kỳ trước. Khi thay đồng hồ, bấm “Nhập lẻ một căn” rồi đánh dấu “Đã thay đồng hồ, chỉ số cũ tính theo đồng hồ mới”. "
        "Đơn giá các dịch vụ")
    t.P(168, "Căn đã có hoá đơn của kỳ đó", "Căn có đồng hồ nhưng chưa ghi chỉ số của kỳ thì chưa được lập hoá đơn; trang “Hoá đơn & công nợ” cho biết còn bao nhiêu căn như vậy. "
        "Căn đã có hoá đơn của kỳ đó")
    t.P(183, "tăng lại đúng số đã hoàn.", "tăng lại đúng số đã hoàn. Nếu hoá đơn đã quá hạn, số ngày ân hạn được tính lại từ ngày hoàn.")
    t.P(204, "rồi bấm “Lưu cấu hình”.", "rồi bấm “Lưu cấu hình”. Các thời hạn ở Bảng 4.1 cũng được sửa tại trang này, ở phần “Thời hạn xử lý theo mức ưu tiên”. "
        "Yêu cầu đang mở vẫn giữ hạn cũ.")
    for i in (206, 215):  # thu Hình 4.10, 4.11 để không rớt sang trang riêng
        for e in [e for e in t.b[i].iter() if e.tag in (qn("wp:extent"), qn("a:ext")) and e.get("cx")]:
            e.set("cx", str(int(int(e.get("cx")) * 0.8)))
            e.set("cy", str(int(int(e.get("cy")) * 0.8)))
    t.P(244, "được liệt kê ở Bảng 4.1 của báo cáo.", "được liệt kê ở Bảng 4.1 của báo cáo, mật khẩu do người cài đặt tự đặt.")
    if phan_cong:       # Hình 4.9: lịch sử có thêm dòng ghi mức người báo chọn và mức áp dụng
        t.hinh(197, phan_cong, 439, 300)
    if anh:
        w, h = t.hinh(220, anh, 453, 300)
        print(f"  Hình 5.1: {w:.0f} × {h:.0f} pt")
    t.D(225, "Phiên bản này chưa có màn hình", "Để thêm nhân viên, bấm “Thêm nhân viên”, nhập họ tên, email, số điện thoại, chọn vai trò rồi bấm “Tạo tài khoản”. "
        "Người đó nhận một thư có liên kết để tự đặt mật khẩu, liên kết có hiệu lực một ngày. Tài khoản cư dân không tạo ở đây mà qua thư mời (mục 1.3).")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    nguon, dich = Path(sys.argv[1]), Path(sys.argv[2])
    anh, phan_cong = ((Path(sys.argv[i]) if len(sys.argv) > i else None) for i in (3, 4))
    dich.mkdir(parents=True, exist_ok=True)
    for ten, sua in (("BaoCao_DACN.docx", bao_cao), ("PhuLuc_BaoCao_DACN.docx", phu_luc), ("HuongDanSuDung_LuxeHaven.docx", lambda t: huong_dan(t, anh, phan_cong))):
        t = TaiLieu(nguon / ten)
        sua(t)
        # Tên người sửa cuối của phụ lục còn là tên trong tệp mẫu tải về.
        t.doc.core_properties.last_modified_by = "Dương Gia Huy"
        t.doc.save(dich / ten)
        print(f"đã ghi {dich / ten}")


if __name__ == "__main__":
    main()
