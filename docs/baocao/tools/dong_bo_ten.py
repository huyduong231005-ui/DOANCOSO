"""Thống nhất tên tác nhân (09/12/2026, góp ý GVHD): cư dân dùng hệ thống là tác nhân "Người dùng".

Tác nhân "Người dùng" là một NguoiDung có vai trò Cư dân và dòng CuTru đang hiệu lực; lớp, sơ đồ use case,
hoạt động, tuần tự, trạng thái (ND), ngữ cảnh, BPMN và mọi bảng đều gọi như vậy. Giữ chữ "cư dân" ở bối cảnh,
khảo sát, AS-IS (trước khi có hệ thống) và ở tên vai trò, tên quyền thật của ứng dụng (Bảng 2.1, 4.1, 4.2).
UC10 đổi thành "Quản lý cư trú" theo lớp CuTru, nên phân hệ "khu, toà, căn hộ và cư dân" cũng gọi là "cư trú".
Chạy sau cau_truc_mau.sap_xep (số bảng là số cuối), cùng chỗ với ra_van.
"""
from docx.oxml.ns import qn

from gon_bao_cao import _la_muc_luc, _text
from ra_van import _thay

ND = "người dùng"

# (câu nguồn, câu mới): thay mọi chỗ gặp trong đoạn và ô bảng
SUA = [
    # Mở đầu
    ("Thiết kế CSDL đạt 3NF cho căn hộ, cư dân, phân quyền", f"Thiết kế CSDL đạt 3NF cho căn hộ, {ND} và cư trú, phân quyền"),
    ("cho bốn nhóm người dùng: cư dân, kỹ thuật viên", f"cho bốn tác nhân: {ND} (cư dân), kỹ thuật viên"),
    # Bảng 1.3
    ("Được thay bằng cổng cư dân; có thể tạo yêu cầu thay cư dân", f"Được thay bằng cổng {ND}; có thể tạo yêu cầu thay {ND}"),
    ("Gửi thư mời cư dân, thư giao việc, thư cần phân công, thư cảnh báo, câu hỏi và kết quả cho cư dân",
     f"Gửi thư mời {ND}, thư giao việc, thư cần phân công, thư cảnh báo, câu hỏi và kết quả cho {ND}"),
    # BPMN TO-BE: làn Người dùng nằm trong pool Tác nhân
    ("pool Người dùng chia ba làn", "pool Tác nhân chia ba làn"),
    # Bảng 1.6, cột TO-BE
    ("Cư dân tự tạo yêu cầu có cấu trúc", "Người dùng tự tạo yêu cầu có cấu trúc"),
    ("Cư dân xem trạng thái và lịch sử trên cổng cư dân", f"Người dùng xem trạng thái và lịch sử trên cổng {ND}"),
    ("Cư dân xác nhận, đánh giá 1–5 hoặc báo chưa khắc phục", "Người dùng xác nhận, đánh giá 1–5 hoặc báo chưa khắc phục"),
    ("Cư dân xem hoá đơn, chuyển khoản theo mã VietQR rồi gửi xác nhận",
     "Người dùng xem hoá đơn, chuyển khoản theo mã VietQR rồi gửi xác nhận"),
    # sơ đồ trạng thái, Bảng 1.7
    ("(CD: cư dân, QL:", f"(ND: {ND}, QL:"),
    ("Cư dân, Quản lý", "Người dùng, Quản lý"),
    ("Cư dân có thể đánh giá 1–5; quá 3 ngày", "Người dùng có thể đánh giá 1–5; quá 3 ngày"),
    # thu phí, ngữ cảnh
    ("nên cư dân phải gửi xác nhận và quản lý đối soát", f"nên {ND} phải gửi xác nhận và quản lý đối soát"),
    ("hoá đơn còn nợ thì cư dân trả tiếp", f"hoá đơn còn nợ thì {ND} trả tiếp"),
    ("không kết nối ngân hàng: cư dân chuyển khoản", f"không kết nối ngân hàng: {ND} chuyển khoản"),
    # Bảng 1.8
    ("Chỉ cư dân đang ở, đã xác nhận qua thư mời, mới báo được",
     f"Chỉ {ND} đang cư trú, đã xác nhận qua thư mời, mới báo được"),
    ("AI chỉ điền loại khi cư dân chọn “Khác”, chỉ nâng mức ưu tiên; sự cố nguy hiểm được nâng lên Khẩn cấp.",
     f"AI chỉ điền loại khi {ND} chọn “Khác”, chỉ nâng mức ưu tiên; sự cố nguy hiểm lên Khẩn cấp."),
    ("vẫn lưu theo lựa chọn của cư dân; mô tả có từ khoá", f"vẫn lưu theo lựa chọn của {ND}; mô tả có từ khoá"),
    ("cư dân và quản lý nhận câu hỏi, cư dân trả lời thì", f"{ND} và quản lý nhận câu hỏi, {ND} trả lời thì"),
    ("quản lý từ chối thì cư dân nhận thư", f"quản lý từ chối thì {ND} nhận thư"),
    ("chỉ hiện trên cổng cư dân", f"chỉ hiện trên cổng {ND}"),
    ("Xác nhận chuyển khoản của cư dân ở trạng thái Chờ xác nhận,", f"Xác nhận chuyển khoản của {ND} ở trạng thái chờ,"),
    # Bảng 1.11
    ("Cư dân không mở được trang quản trị", "Người dùng không mở được trang quản trị"),
    ("Quản lý cư dân theo căn, gửi thư mời", "Quản lý cư trú theo căn, gửi thư mời"),
    ("Quản lý, Cư dân", "Quản lý, Người dùng"),
    ("Cư dân gửi yêu cầu sự cố (căn", "Người dùng gửi yêu cầu sự cố (căn"),
    ("Ca “mùi gas” cư dân chọn", f"Ca “mùi gas” {ND} chọn"),
    ("Cư dân theo dõi, bổ sung, huỷ", "Theo dõi, bổ sung, huỷ"),
    ("Cư dân xem hoá đơn, chuyển khoản theo mã VietQR, gửi xác nhận; quản lý ghi nhận tiền mặt, chuyển khoản, "
     "duyệt hoặc từ chối",
     "Người dùng xem hoá đơn, chuyển khoản qua VietQR, gửi xác nhận; quản lý ghi nhận tiền mặt, chuyển khoản, "
     "duyệt, từ chối"),
    ("xác nhận của cư dân được duyệt mới cộng", "xác nhận được duyệt mới cộng"),
    # Bảng 1.13
    ("Là cư dân, tôi muốn báo sự cố kèm ảnh trên cổng cư dân để không phải", f"Là {ND}, tôi muốn báo sự cố kèm ảnh mà không phải"),
    ("Là cư dân, tôi muốn theo dõi tiến độ", f"Là {ND}, tôi muốn theo dõi tiến độ"),
    ("Là cư dân, tôi muốn xem hoá đơn và gửi xác nhận chuyển khoản để không phải đến quầy",
     f"Là {ND}, tôi muốn xem hoá đơn, gửi xác nhận chuyển khoản mà không đến quầy"),
    # Chương 2
    ("Cư dân gửi, quản lý duyệt hoặc thu trực tiếp", "Người dùng gửi, quản lý duyệt hoặc thu trực tiếp"),
    ("Cư dân là người dùng có dòng CuTru đang hiệu lực;",
     "Tác nhân Người dùng ở các sơ đồ là cư dân: một NguoiDung có dòng CuTru đang hiệu lực;"),
    # Chương 3: use case, đặc tả, hoạt động, kiến trúc
    ("Cư dân, quản lý BQL và kỹ thuật viên đều nối tới UC01", "Người dùng, quản lý BQL và kỹ thuật viên đều nối tới UC01"),
    ("phân loại khi cư dân báo sự cố (UC03); Dịch vụ email gửi thư khi mời cư dân (UC10)",
     f"phân loại khi {ND} báo sự cố (UC03); Dịch vụ email gửi thư khi mời {ND} (UC10)"),
    ("Phân loại, điều phối là bước bên trong UC03 nên nằm ở đặc tả.",
     "Phân loại, điều phối là bước bên trong UC03 nên nằm ở đặc tả; xem việc được giao (UC15) là bước "
     "được UC16 include nên chỉ vẽ ở Hình 3.3."),
    ("mô tả mơ hồ thì cư dân trả lời câu hỏi làm rõ", f"mô tả mơ hồ thì {ND} trả lời câu hỏi làm rõ"),
    ("Hình 3.2: cư dân luôn nhập mô tả", f"Hình 3.2: {ND} luôn nhập mô tả"),
    ("Cư dân đã đăng nhập và đang cư trú tại căn", "Người dùng đã đăng nhập và đang cư trú tại căn"),
    ("1. Cư dân nhập tiêu đề, mô tả", "1. Người dùng nhập tiêu đề, mô tả"),
    ("gộp với lựa chọn của cư dân (BR-SC-09).", f"gộp với lựa chọn của {ND} (BR-SC-09)."),
    ("3. Cư dân thấy ngay chi tiết yêu cầu", "3. Người dùng thấy ngay chi tiết yêu cầu"),
    ("giữ lựa chọn của cư dân, cảnh báo quản trị viên", f"giữ lựa chọn của {ND}, cảnh báo quản trị viên"),
    ("cư dân và quản lý nhận câu hỏi lại.", f"{ND} và quản lý nhận câu hỏi lại."),
    ("Cư dân trả lời (UC22)", "Người dùng trả lời (UC22)"),
    ("Cư dân chưa cư trú ở căn nào", "Người dùng chưa cư trú ở căn nào"),
    ("gửi thư cho người báo; cư dân thấy nút xác nhận", f"gửi thư cho người báo; {ND} thấy nút xác nhận"),
    ("từ lúc cư dân gửi đến lúc lưu yêu cầu", f"từ lúc {ND} gửi đến lúc lưu yêu cầu"),
    ("kết quả hỏng thì giữ lựa chọn của cư dân", f"kết quả hỏng thì giữ lựa chọn của {ND}"),
    ("mô tả mơ hồ thì hỏi lại cư dân", f"mô tả mơ hồ thì hỏi lại {ND}"),
    ("Giao diện cho cư dân, quản lý BQL", f"Giao diện cho {ND}, quản lý BQL"),
    ("chia ba vùng: cư dân, nhân viên kỹ thuật", f"chia ba vùng: {ND} (cư dân), nhân viên kỹ thuật"),
    ("gộp với lựa chọn của cư dân (BR-SC-09, BR-SC-10)", f"gộp với lựa chọn của {ND} (BR-SC-09, BR-SC-10)"),
    ("Phân quyền theo vùng: cư dân, kỹ thuật viên", f"Phân quyền theo vùng: {ND}, kỹ thuật viên"),
    # Chương 4, 5: phân hệ cư trú (UC10), tác nhân trong các bước thử
    ("khu, toà, căn hộ và cư dân; thu phí;", "khu, toà, căn hộ và cư trú; thu phí;"),
    ("Quản lý khu, toà, căn hộ và cư dân", "Quản lý khu, toà, căn hộ và cư trú"),
    ("phân hệ khu, toà, căn hộ và cư dân", "phân hệ khu, toà, căn hộ và cư trú"),
    ("Khu, toà, căn hộ và cư dân", "Khu, toà, căn hộ và cư trú"),
    ("khu kỹ thuật viên hay cổng cư dân", f"khu kỹ thuật viên hay cổng {ND}"),
    ("khu quản trị, cổng cư dân và trang kỹ thuật viên", f"khu quản trị, cổng {ND} và trang kỹ thuật viên"),
    ("Cư dân xem hoá đơn, tải PDF", "Người dùng xem hoá đơn, tải PDF"),
    ("Cư dân gửi xác nhận chuyển khoản", "Người dùng gửi xác nhận chuyển khoản"),
    ("YC-202611-0001: cư dân căn A-12.05 báo", f"YC-202611-0001: {ND} ở căn A-12.05 báo"),
    ("hoàn tất; cư dân xác nhận và đánh giá 4/5", f"hoàn tất; {ND} xác nhận và đánh giá 4/5"),
    ("Cư dân theo dõi tiến độ và kết quả yêu cầu", "Người dùng theo dõi tiến độ và kết quả yêu cầu"),
    ("từ lúc cư dân gửi đến lúc được giao thợ", f"từ lúc {ND} gửi đến lúc được giao thợ"),
    ("Mùi gas cư dân chọn mức Thấp", f"Mùi gas {ND} chọn mức Thấp"),
    ("và cư dân thấy hướng dẫn khoá van gas", f"và {ND} thấy hướng dẫn khoá van gas"),
    ("được hỏi lại; cư dân trả lời", f"được hỏi lại; {ND} trả lời"),
    ("Cư dân gửi yêu cầu, để loại Khác", "Người dùng gửi yêu cầu, để loại Khác"),
    ("Lưu ngay theo lựa chọn của cư dân", f"Lưu ngay theo lựa chọn của {ND}"),
    ("AI không chạy, cư dân chọn sẵn loại", f"AI không chạy, {ND} chọn sẵn loại"),
    ("Cư dân ghi lỗi còn tồn tại", "Người dùng ghi lỗi còn tồn tại"),
    ("thợ sửa lần hai, cư dân đóng", f"thợ sửa lần hai, {ND} đóng"),
    ("Mới gửi → Từ chối, cư dân thấy lý do", f"Mới gửi → Từ chối, {ND} thấy lý do"),
    ("Cư dân gửi lệnh đóng sự cố của căn khác", "Người dùng gửi lệnh đóng sự cố của căn khác"),
    ("không hạ mức cư dân chọn", f"không hạ mức {ND} chọn"),
    # Phụ lục
    ("điều phối theo lựa chọn của cư dân.", f"điều phối theo lựa chọn của {ND}."),
]

# Ô chỉ ghi "Cư dân" (không thay theo chuỗi được): (số bảng, dòng, cột, chữ cũ, chữ mới)
O = [
    ("Bảng 1.3", 1, 0, "Cư dân", "Người dùng"),
    ("Bảng 1.3", 1, 2, "Cư dân", "Cư dân, đang cư trú"),
    ("Bảng 1.11", 4, 3, "Cư dân", "Người dùng"),
    ("Bảng 1.11", 10, 3, "Cư dân", "Người dùng"),
    ("Bảng 4.5", 1, 2, "Cư dân", "Người dùng"),
    ("Bảng 4.5", 5, 2, "Cư dân", "Người dùng"),
]


def _bang(body, so):
    cap = [p for p in body.iter(qn("w:p")) if not _la_muc_luc(p) and _text(p).startswith(so + ". ")]
    assert len(cap) == 1, (so, len(cap))
    tbl = cap[0].getnext()
    assert tbl.tag == qn("w:tbl"), so
    return tbl


def ap(body, set_text):
    """Sửa các ô ở O rồi thay chuỗi ở SUA; trả về những chỗ không gặp."""
    sot = []
    for so, r, c, cu, moi in O:
        tc = _bang(body, so).findall(qn("w:tr"))[r].findall(qn("w:tc"))[c]
        p = tc.find(qn("w:p"))
        if _text(p) != cu:
            sot.append(f"{so} ô {r},{c}: {_text(p)!r}")
            continue
        set_text(p, moi)
    gap = set()
    for p in list(body.iter(qn("w:p"))):
        if _la_muc_luc(p):
            continue
        for cu, moi in SUA:
            t = _text(p)
            if cu in t:
                gap.add(cu)
                if not _thay(p, cu, moi):
                    set_text(p, t.replace(cu, moi))
    return sot + [cu[:60] for cu, _ in SUA if cu not in gap]


if __name__ == "__main__":
    assert len({cu for cu, _ in SUA}) == len(SUA), "câu nguồn trùng"
    assert not any(cu in moi for cu, moi in SUA), "câu mới chứa lại câu nguồn"
    print("dong_bo_ten: SUA hợp lệ,", len(SUA), "câu,", len(O), "ô")
