"""Phụ lục 3: chi tiết thiết kế dữ liệu (09/12/2026, học cách trình bày của nhóm khác cùng GVHD).

Ba phần, đều sinh từ nguồn thật để không lệch với Chương 2:
- từ điển dữ liệu: cột, kiểu, NULL, khoá, khoá duy nhất đọc từ CSDL (luoc_do.json); chỉ phần mô tả viết tay;
- bản số các mối kết hợp: đọc từ đặc tả ERD (so_do_v2.erd_tong), viết thành câu;
- phụ thuộc hàm của từng quan hệ: vế trái là khoá chính và các khoá tự nhiên khai báo duy nhất.
"""
import re

import so_do_v2 as sd

SCHEMA = sd.SCHEMA
DOI_TEN = {"NormalizedUserName": "TenDangNhap", "NormalizedEmail": "Email", "NormalizedName": "TenVaiTro"}
XOA = {"CASCADE": "xoá theo", "RESTRICT": "chặn xoá", "SET NULL": "về rỗng"}

# Thứ tự như lược đồ dạng chữ ở mục 2.3; mỗi bảng: (nội dung bảng, {cột: mô tả}).
MO_TA = {
    "Khu": ("khu căn hộ", {
        "KhuId": "Mã khu", "TenKhu": "Tên khu", "DiaChi": "Địa chỉ chung của các toà trong khu"}),
    "ToaNha": ("toà nhà", {
        "ToaNhaId": "Mã toà", "MaToaNha": "Mã toà người dùng thấy (A, B…); tên toà là “Toà” + mã",
        "KhuId": "Khu chứa toà",
        "TrangThaiToaNha": "0 đang vận hành, 1 đang bảo trì, 2 đã đóng",
        "NgayLapPhi": "Ngày trong tháng lập hoá đơn phí tháng, từ 1 đến 28",
        "TiLePhiTre": "Phí trễ hạn, phần trăm số còn nợ, từ 0 đến 100",
        "SoNgayAnHan": "Số ngày sau hạn thanh toán chưa tính phí trễ, không âm"}),
    "CanHo": ("căn hộ", {
        "CanHoId": "Mã căn", "MaCanHo": "Mã căn người dùng thấy (A-12.05); mã của căn đã xoá vẫn được giữ, chỉ dùng lại khi khôi phục "
                                            "chính căn đó",
        "DienTich": "Diện tích (m²), lớn hơn 0; dùng tính phí quản lý",
        "SoPhongNgu": "Số phòng ngủ, không âm",
        "TinhTrangCanHo": "Điều Ban quản lý quyết định: 0 đã bàn giao, 1 chưa bàn giao, 3 đang sửa chữa; không có mã 2 "
                          "vì “đang ở” suy ra từ CuTru",
        "ToaNhaId": "Toà chứa căn", "SoTang": "Tầng của căn, từ 1 trở lên"}),
    "NguoiDung": ("người dùng: cư dân, quản lý, kỹ thuật viên, quản trị viên", {
        "NguoiDungId": "Mã người dùng (chuỗi GUID do ASP.NET Identity sinh)", "HoTen": "Họ và tên",
        "SoDienThoai": "Số điện thoại liên hệ", "TenDangNhap": "Tên đăng nhập",
        "Email": "Email nhận thư mời, thư giao việc, thư báo kết quả",
        "MatKhauBam": "Mật khẩu đã băm; rỗng khi tài khoản chưa kích hoạt",
        "SoGiayTo": "Số giấy tờ tuỳ thân (CCCD) của cư dân"}),
    "CuTru": ("mỗi lần một người ở một căn", {
        "CuTruId": "Mã lần cư trú", "CanHoId": "Căn được ở; hai khoá duy nhất chỉ xét dòng chưa chuyển đi, chưa xoá: mỗi căn một "
                 "người đại diện, một người không ở một căn hai lần cùng lúc", "NguoiDungId": "Người ở",
        "VaiTroTrongHo": "0 chủ hộ, 1 người thuê, 2 thành viên",
        "LaDaiDien": "Người đại diện của căn; mỗi căn đang có người ở có đúng một người, trigger kiểm tra lúc kết "
                     "thúc giao dịch",
        "NgayVaoO": "Ngày bắt đầu ở", "NgayChuyenDi": "Ngày chuyển đi; rỗng khi đang ở, không trước ngày vào ở",
        "NgayXacNhan": "Lúc người dùng xác nhận qua thư mời; rỗng khi chưa xác nhận"}),
    "HopDong": ("hợp đồng của một lần cư trú", {
        "HopDongId": "Mã hợp đồng", "SoHopDong": "Số hợp đồng ghi trên giấy, không trùng giữa các hợp đồng chưa xoá",
        "CuTruId": "Lần cư trú mà hợp đồng áp dụng; từ đây biết người ký và căn",
        "NguoiChoThueId": "Chủ căn cho thuê; rỗng khi ký với Ban quản lý",
        "NgayBatDau": "Ngày bắt đầu có hiệu lực",
        "NgayKetThuc": "Ngày cuối còn hiệu lực, không trước ngày bắt đầu; rỗng là không thời hạn, bắt buộc có khi thuê "
                       "qua chủ căn",
        "TienThue": "Tiền thuê một tháng (đồng), lớn hơn 0; rỗng khi không ghi",
        "NgayChamDut": "Ngày chấm dứt trước hạn, không sau ngày kết thúc; rỗng khi chưa chấm dứt",
        "LyDoChamDut": "Lý do chấm dứt trước hạn",
        "TepQuet": "Tên tệp bản quét hợp đồng (PDF hoặc ảnh)", "GhiChu": "Ghi chú"}),
    "VaiTro": ("vai trò (nhóm người dùng)", {
        "VaiTroId": "Mã vai trò", "TenVaiTro": "Tên vai trò: quản trị viên, quản lý, từng loại thợ, cư dân"}),
    "Quyen": ("quyền thao tác theo phân hệ", {
        "QuyenId": "Mã quyền", "MaQuyen": "Mã quyền dùng trong chương trình",
        "PhanHe": "Phân hệ chứa quyền", "TenQuyen": "Tên quyền hiển thị trên trang phân quyền"}),
    "NguoiDung_VaiTro": ("ai giữ vai trò nào", {
        "NguoiDungId": "Người dùng", "VaiTroId": "Vai trò được giao"}),
    "VaiTro_Quyen": ("vai trò được cấp quyền nào", {
        "VaiTroId": "Vai trò", "QuyenId": "Quyền được cấp"}),
    "MucUuTien": ("mức ưu tiên và thời hạn xử lý", {
        "MucUuTienId": "0 thấp, 1 trung bình, 2 cao, 3 khẩn cấp",
        "PhutPhanHoi": "Thời hạn tiếp nhận (phút), lớn hơn 0",
        "PhutHoanTat": "Thời hạn hoàn tất (phút), không nhỏ hơn thời hạn tiếp nhận",
        "TenMucUuTien": "Tên mức hiển thị"}),
    "YeuCauSuCo": ("yêu cầu sửa chữa khi có sự cố", {
        "YeuCauSuCoId": "Mã yêu cầu", "SoYeuCau": "Số yêu cầu người dùng thấy (YC-202611-0001)",
        "CanHoId": "Căn xảy ra sự cố; rỗng khi sự cố ở khu vực chung",
        "NguoiBaoId": "Người báo (hoặc quản lý tạo thay)", "TieuDe": "Tiêu đề ngắn",
        "MoTa": "Mô tả sự cố của người báo",
        "LoaiSuCo": "0 nước, 1 điện, 2 thiết bị, 3 kết cấu, 4 vệ sinh, 5 côn trùng, 6 mạng, 99 khác. Loại 0–3 "
                    "giao cho thợ nước, điện, máy lạnh, mộc hoặc nhôm kính (theo mô tả); bảng ghép này đặt trong mã "
                    "ứng dụng, còn ai giữ vai trò thợ nào nằm ở NguoiDung_VaiTro",
        "MucUuTienId": "Mức ưu tiên sau khi phân loại",
        "TrangThaiYeuCau": "0 mới gửi, 1 đã tiếp nhận, 2 đang xử lý, 3 đã xử lý, 4 đã đóng, 5 từ chối, "
                           "6 tạm dừng, 7 đã huỷ",
        "NguoiPhuTrachId": "Kỹ thuật viên hoặc quản lý phụ trách; rỗng khi chưa giao",
        "KetQuaXuLy": "Kết quả xử lý hoặc lý do từ chối; bắt buộc khi đã xử lý, đã đóng",
        "ChiPhiSuaChua": "Chi phí sửa chữa (đồng), không âm",
        "TinhPhiCuDan": "Có lập hoá đơn phí sửa chữa cho căn hay không",
        "NgayBao": "Thời điểm báo",
        "DiemDanhGia": "Điểm hài lòng của người báo, từ 1 đến 5",
        "HanXuLy": "Hạn hoàn tất, không trước ngày báo",
        "NhanXet": "Nhận xét của người báo khi đánh giá",
        "ToaNhaId": "Toà có sự cố khu vực chung; rỗng khi sự cố ở căn",
        "ViTri": "Vị trí khu vực chung (sảnh tầng 1, thang máy số 2…)",
        "YeuCauGocId": "Yêu cầu gốc của nhóm cùng một sự cố, khác chính nó; rỗng khi yêu cầu đứng riêng hoặc là gốc",
        "ChoPhanLoaiAi": "Đang chờ AI phân loại ở nền"}),
    "AnhYeuCau": ("ảnh của yêu cầu", {
        "AnhYeuCauId": "Mã ảnh", "YeuCauSuCoId": "Yêu cầu chứa ảnh", "DuongDan": "Đường dẫn tệp ảnh đã tải lên",
        "GiaiDoan": "0 ảnh lúc báo, 1 ảnh nghiệm thu", "NgayTai": "Thời điểm tải ảnh"}),
    "LichSuYeuCau": ("mỗi sự kiện của yêu cầu", {
        "LichSuYeuCauId": "Mã dòng lịch sử", "YeuCauSuCoId": "Yêu cầu",
        "LoaiSuKien": "0 đổi trạng thái, 1 giao việc, 2 sửa phân loại, 3 bổ sung thông tin, 4 gộp nhóm, 5 tách nhóm, 6 nhắc quá hạn",
        "TrangThaiMoi": "Trạng thái sau thao tác (mã như TrangThaiYeuCau)",
        "NguoiThucHienId": "Người thao tác; rỗng khi hệ thống tự làm", "ThoiDiem": "Thời điểm thao tác",
        "GhiChu": "Lý do, nội dung giao việc, phân loại trước và sau"}),
    "NhatKyHeThong": ("vết thay đổi dữ liệu", {
        "NhatKyHeThongId": "Mã dòng nhật ký", "TenBang": "Bảng bị thay đổi", "KhoaDong": "Khoá của dòng bị thay đổi",
        "LoaiThaoTac": "0 thêm, 1 sửa, 2 xoá, 3 xoá mềm, 4 khôi phục, 5 đăng nhập, 6 đăng xuất",
        "NguoiThaoTacId": "Người thao tác; rỗng khi hệ thống tự làm", "ThoiDiem": "Thời điểm thao tác",
        "GiaTriCu": "Giá trị trước khi đổi (JSON)", "GiaTriMoi": "Giá trị sau khi đổi (JSON)",
        "DiaChiIp": "Địa chỉ IP của người thao tác"}),
    "LoaiDichVu": ("bảng giá các khoản thu", {
        "LoaiDichVuId": "Mã loại dịch vụ", "MaLoaiDichVu": "Mã dùng trong chương trình (DIEN, NUOC…)",
        "TenLoaiDichVu": "Tên khoản thu", "DonViTinh": "Đơn vị tính (m², kWh, m³, xe, lần)",
        "DonGia": "Đơn giá hiện hành (đồng), không âm",
        "CachTinh": "0 theo diện tích, 1 theo chỉ số, 2 theo đăng ký, 3 theo lần"}),
    "ChiSoDichVu": ("chỉ số đồng hồ điện, nước hằng tháng", {
        "ChiSoDichVuId": "Mã dòng chỉ số", "CanHoId": "Căn", "LoaiDichVuId": "Dịch vụ tính theo chỉ số",
        "Ky": "Kỳ dạng năm và tháng (202611); tháng từ 1 đến 12",
        "ChiSoCu": "Chỉ số đầu kỳ, không âm", "ChiSoMoi": "Chỉ số cuối kỳ, không nhỏ hơn chỉ số cũ",
        "NgayDoc": "Ngày ghi chỉ số"}),
    "DangKyDichVu": ("dịch vụ cố định căn đăng ký dùng", {
        "CanHoId": "Căn đăng ký", "LoaiDichVuId": "Dịch vụ tính theo đăng ký (gửi xe…)",
        "SoLuong": "Số lượng đăng ký, lớn hơn 0"}),
    "HoaDon": ("giấy báo phí của căn", {
        "HoaDonId": "Mã hoá đơn", "SoHoaDon": "Số hoá đơn người dùng thấy", "CanHoId": "Căn phải trả",
        "LoaiHoaDon": "0 phí tháng, 3 phát sinh (sửa chữa…); mã 1 (tiền cọc) và 2 (phí trễ hạn) không còn dùng",
        "Ky": "Kỳ dùng dịch vụ, dạng năm và tháng; tháng từ 1 đến 12; không suy ra từ ngày lập",
        "NgayLap": "Ngày phát hành, có thể khác tháng với kỳ khi lập bù",
        "HanThanhToan": "Hạn thanh toán, không trước ngày lập",
        "TienPhi": "Tổng thành tiền các dòng (đồng), không âm", "PhiTreHan": "Phí trễ hạn đã cộng, không âm",
        "DaThu": "Số đã thu thành công trừ phần hoàn, không vượt tổng tiền",
        "TrangThaiHoaDon": "0 bản nháp, 1 đã phát hành, 2 trả một phần, 3 đã thanh toán, 4 quá hạn, 5 đã huỷ, "
                           "6 đã hoàn tiền (không còn dùng: hoàn tiền đưa hoá đơn về còn nợ)",
        "GhiChu": "Ghi chú, lý do huỷ", "TongTien": "Tiền phí + phí trễ hạn",
        "ConNo": "Tổng tiền − đã thu",
        "YeuCauSuCoId": "Yêu cầu sự cố sinh ra hoá đơn phí sửa chữa; rỗng với các hoá đơn khác"}),
    "ChiTietHoaDon": ("mỗi dịch vụ trên hoá đơn một dòng", {
        "HoaDonId": "Hoá đơn", "LoaiDichVuId": "Dịch vụ",
        "SoLuong": "Số lượng lúc lập (diện tích, lượng tiêu thụ, số đăng ký hoặc 1), lớn hơn 0",
        "DonGia": "Đơn giá chép từ bảng giá lúc lập, không âm", "ThanhTien": "Số lượng × đơn giá, làm tròn đến đồng (nửa đồng làm tròn lên)"}),
    "ThanhToan": ("mỗi lần nộp tiền hoặc hoàn tiền", {
        "ThanhToanId": "Mã thanh toán", "SoThanhToan": "Số thanh toán người dùng thấy", "HoaDonId": "Hoá đơn được trả",
        "SoTien": "Số tiền (đồng), lớn hơn 0",
        "PhuongThuc": "0 tiền mặt, 1 chuyển khoản, 2 thẻ, 3 ví điện tử, 4 mã QR",
        "TrangThaiThanhToan": "0 chờ xác nhận, 1 thành công, 2 thất bại, 3 đã hoàn, 4 hoàn một phần, 5 đã huỷ",
        "MaGiaoDich": "Mã giao dịch ngân hàng người dùng khai", "NgayThanhToan": "Lúc thanh toán được ghi nhận",
        "NgayHoanTien": "Lần hoàn gần nhất", "SoTienHoanTra": "Tổng đã hoàn qua các lần, không âm và không vượt số tiền",
        "GhiChu": "Lý do từ chối, hoàn tiền"}),
    "HoSoTho": ("điều kiện nhận việc của từng kỹ thuật viên", {
        "NguoiDungId": "Kỹ thuật viên; mỗi người nhiều nhất một hồ sơ", "SanSang": "Đang nhận việc hay không",
        "ToaNhaId": "Toà được ưu tiên giao; rỗng khi nhận việc ở mọi toà như nhau",
        "PhutVaoCa": "Giờ vào ca, tính bằng phút từ 0 giờ, từ 0 đến 1439",
        "PhutHetCa": "Giờ hết ca, tính bằng phút từ 0 giờ, từ 0 đến 1440",
        "SoViecToiDa": "Số việc đang mở nhiều nhất được giao tự động, từ 1 đến 100"}),
    "NhatKyPhanLoai": ("mỗi lần phân loại và kết quả quản lý duyệt", {
        "NhatKyPhanLoaiId": "Mã dòng", "YeuCauSuCoId": "Yêu cầu", "ThoiDiem": "Lúc phân loại",
        "LoaiSuCoTruoc": "Loại trước khi phân loại", "MucUuTienTruoc": "Mức trước khi phân loại",
        "LoaiSuCoAi": "Loại AI đề xuất; rỗng khi không gọi được AI", "MucUuTienAi": "Mức AI đề xuất",
        "LoaiSuCoSau": "Loại áp dụng cho yêu cầu", "MucUuTienSau": "Mức áp dụng, sau khi xét luật an toàn",
        "TenMoHinh": "Tên mô hình AI", "KetQuaMoHinh": "Kết quả mô hình trả về (JSON), giữ nguyên để đối chiếu",
        "ThoiGianPhanLoaiMs": "Thời gian AI trả lời (mili giây)", "NoiDung": "Diễn giải: vì sao áp dụng, chọn thợ nào",
        "DaDuyet": "Mẫu dùng được hay không; rỗng khi chưa duyệt", "NguoiDuyet": "Quản lý duyệt", "NgayDuyet": "Lúc duyệt",
        "NoiDungMau": "Mô tả đã bỏ thông tin cá nhân", "TomTatMau": "Tóm tắt của mẫu",
        "LoaiSuCoDuyet": "Loại đúng theo người duyệt", "MucUuTienDuyet": "Mức đúng theo người duyệt",
        "CoNguyHiem": "Có nguy hiểm hay không theo người duyệt", "NhomXuLy": "Nhóm xử lý phù hợp",
        "CauHoiLai": "Câu nên hỏi lại khi mô tả thiếu"}),
    "LichKiemTra": ("lịch kiểm tra khu vực hay hỏng", {
        "LichKiemTraId": "Mã lịch", "ToaNhaId": "Toà cần kiểm tra",
        "SoTang": "Tầng cần kiểm tra; rỗng khi là khu vực chung của toà",
        "LoaiSuCo": "Loại sự cố lặp lại (mã như YeuCauSuCo)", "NgayKiemTra": "Ngày hẹn kiểm tra",
        "NguoiHoanThanh": "Người ghi nhận đã kiểm tra", "NgayHoanThanh": "Lúc hoàn thành; rỗng khi lịch còn mở",
        "KetQua": "Kết quả kiểm tra; bắt buộc khi hoàn thành"}),
}
KIEM_TOAN = [
    ("NgayTao", "timestamp", "NOT NULL", "Thời điểm tạo dòng"),
    ("NguoiTao", "varchar(36)", "NULL", "Người tạo dòng"),
    ("NgayCapNhat", "timestamp", "NULL", "Lần sửa gần nhất"),
    ("NguoiCapNhat", "varchar(36)", "NULL", "Người sửa gần nhất"),
    ("DaXoa", "boolean", "NOT NULL", "Đã xoá mềm (dòng bị ẩn, không xoá khỏi CSDL)"),
    ("NgayXoa", "timestamp", "NULL", "Thời điểm xoá mềm"),
    ("NguoiXoa", "varchar(36)", "NULL", "Người xoá mềm"),
]
DANH_TU = {"KHU": "khu", "TOA_NHA": "toà nhà", "CAN_HO": "căn hộ", "NGUOI_DUNG": "người dùng", "VAI_TRO": "vai trò",
           "QUYEN": "quyền", "NHAT_KY_HE_THONG": "dòng nhật ký", "YEU_CAU_SU_CO": "yêu cầu sự cố",
           "ANH_YEU_CAU": "ảnh", "MUC_UU_TIEN": "mức ưu tiên", "LICH_SU_YEU_CAU": "dòng lịch sử",
           "HOA_DON": "hoá đơn", "CHI_SO_DICH_VU": "dòng chỉ số", "LOAI_DICH_VU": "loại dịch vụ",
           "THANH_TOAN": "lần thanh toán", "HO_SO_THO": "hồ sơ thợ", "CU_TRU": "lần cư trú", "HOP_DONG": "hợp đồng",
           "NHAT_KY_PHAN_LOAI": "lần phân loại", "LICH_KIEM_TRA": "lịch kiểm tra"}
RONG = [24, 19, 21, 36]     # Cột, Kiểu dữ liệu, Ràng buộc, Mô tả
BAN_SO = {"(0,n)": "0 hoặc nhiều", "(1,n)": "ít nhất một", "(1,1)": "đúng một", "(0,1)": "tối đa một"}


def _ten(c):
    return DOI_TEN.get(c, c)


def khoa_ung_vien(table):
    """Khoá ứng viên phải duy nhất trên mọi dòng, kể cả dòng đã xoá mềm, và không có cột rỗng. Chỉ mục có điều kiện
    (mã toà chưa xoá, mỗi căn một người đại diện…) chỉ là ràng buộc trên một phần bảng."""
    rong = {c["name"] for c in SCHEMA[table]["columns"] if c["null"]}
    out = []
    for u in SCHEMA[table]["unique"]:
        cols = [_ten(c) for c in u["cols"]]
        # tên chuẩn hoá của Identity cho phép NULL
        if not u["where"] and not rong & set(cols) and not set(u["cols"]) & set(DOI_TEN):
            out.append(cols)
    return out


def rang_buoc(table, c):
    r = []
    if c["pk"]:
        r.append("PK")
    if c["fk"]:
        r.append(f"FK → {c['fk']} ({XOA[c['on_delete']]})")
    for u in SCHEMA[table]["unique"]:
        cols = [_ten(x) for x in u["cols"]]
        if c["name"] != cols[0]:              # khoá ghép chỉ ghi ở cột đầu
            continue
        dk = re.sub(rf'\("{u["cols"][0]}" IS NOT NULL\)|AND|[() ]', "", u["where"])   # "cột khác rỗng" không tính
        r.append("UNIQUE" + (f" cùng {', '.join(cols[1:])}" if len(cols) > 1 else "")
                 + (" (có điều kiện)" if dk else ""))
    if c["generated"]:
        r.append("tự tính")
    elif not c["pk"]:
        r.append("NULL" if c["null"] else "NOT NULL")
    return ", ".join(r)


def bang_tu_dien(table):
    noi_dung, mo_ta = MO_TA[table]
    thieu = {c["name"] for c in SCHEMA[table]["columns"]} ^ set(mo_ta)
    assert not thieu, (table, thieu)
    rows = [[c["name"], c["type"], rang_buoc(table, c), mo_ta[c["name"]]] for c in SCHEMA[table]["columns"]]
    return f"{table} – {noi_dung}", rows


def dong_ban_so():
    s = sd.erd_tong()
    ten = {n["key"]: n["name"] for n in s["nodes"] if n["kind"] == "nary"}
    ends = {}
    for e in s["edges"]:
        if e["kind"] == "assoc":
            ends.setdefault(e["to"], []).append((e["from"], e["mult1"]))
    rows = []
    for k, ((a, ca), (b, cb)) in ends.items():
        y = (f"Mỗi {DANH_TU[a]} ứng với {BAN_SO[ca]} {DANH_TU[b]}; "
             f"mỗi {DANH_TU[b]} ứng với {BAN_SO[cb]} {DANH_TU[a]}")
        if a == b:      # bảng tự trỏ về chính nó: nói rõ vai trò hai đầu
            y = (f"Mỗi {DANH_TU[a]} có {BAN_SO[cb]} yêu cầu gốc; mỗi yêu cầu gốc có {BAN_SO[ca]} yêu cầu cùng nhóm trỏ về")
        rows.append([ten[k], f"{DANH_TU[a].capitalize()} {ca}", f"{DANH_TU[b].capitalize()} {cb}", y])
    return rows


# Phụ thuộc hàm có vế trái không phải khoá: worker đọc loại và mức ưu tiên ra từ chính JSON này (MaintenanceTriageWorker).
NGOAI_LE = {"NhatKyPhanLoai": "KetQuaMoHinh → LoaiSuCoAi, MucUuTienAi"}


def dong_phu_thuoc(table):
    """[quan hệ, khoá ứng viên (khoá chính trước), phụ thuộc hàm, dạng chuẩn]."""
    cols = [c for c in SCHEMA[table]["columns"] if not c["generated"]]
    pk = [c["name"] for c in cols if c["pk"]]
    con = [c["name"] for c in cols if not c["pk"]]
    if not con:
        return [table, f"({', '.join(pk)})", "Chỉ gồm khoá chính, không có phụ thuộc hàm không tầm thường", "BCNF"]
    fd = [f"{', '.join(pk)} → {', '.join(con)}"]
    for k in khoa_ung_vien(table):
        if k != pk:
            fd.append(f"{', '.join(k)} → {', '.join(pk)}")
    khoa = [pk] + [k for k in khoa_ung_vien(table) if k != pk]
    ghep = [k[0] if len(k) == 1 else f"({', '.join(k)})" for k in khoa]
    if table in NGOAI_LE:
        fd.append(NGOAI_LE[table])
    return [table, "\n".join(ghep), "\n".join(fd), "2NF" if table in NGOAI_LE else "BCNF"]


def them(b, so_do_thu_tu):
    """Các phần tử của Phụ lục 3 (không kể tiêu đề), theo thứ tự đặt."""
    els = [b.doan("Phụ lục này liệt kê chi tiết thiết kế dữ liệu ở Chương 2. Kiểu dữ liệu, NULL, khoá và khoá duy "
                  "nhất đọc thẳng từ CSDL PostgreSQL đang chạy, nên trùng với Hình 2.2 và lược đồ dạng chữ ở mục 2.3. "
                  "Cột Ràng buộc ghi: PK khoá chính; FK khoá ngoại, kèm việc gì xảy ra khi xoá dòng cha (xoá theo, "
                  "chặn xoá, về rỗng); UNIQUE khoá duy nhất (khoá ghép ghi ở cột đầu: “UNIQUE cùng …”), “có điều kiện” là chỉ xét các dòng thoả điều kiện (bỏ "
                  "dòng đã xoá mềm, hoặc như mỗi căn một hoá đơn phí tháng mỗi kỳ); tự tính là cột CSDL tự tính từ "
                  "các cột cùng dòng. Miền giá trị (CHECK) ghi ở cột Mô tả.")]
    _, t = b.bang("Cột kiểm toán chung của các bảng nghiệp vụ", ["Cột", "Kiểu dữ liệu", "Ràng buộc", "Mô tả"],
                  [list(r) for r in KIEM_TOAN], RONG)
    els += [b.doan("Mười một bảng nghiệp vụ (Khu, ToaNha, CanHo, CuTru, NguoiDung, Quyen, YeuCauSuCo, LoaiDichVu, "
                   "ChiSoDichVu, HoaDon, ThanhToan) có thêm bảy cột kiểm toán ở bảng dưới, VaiTro_Quyen có bốn cột "
                   "tạo, sửa; các bảng chi tiết dưới đây không lặp lại các cột này. Bảng NguoiDung còn các cột kỹ "
                   "thuật của ASP.NET Identity (tên chuẩn hoá, mã bảo mật, khoá tài khoản) không mang thông tin "
                   "nghiệp vụ.")] + t
    for table in so_do_thu_tu:
        tieu, rows = bang_tu_dien(table)
        els += b.bang(tieu, ["Cột", "Kiểu dữ liệu", "Ràng buộc", "Mô tả"], rows, RONG)[1]
    els.append(b.doan("Bảng dưới đọc bản số (min, max) của từng mối kết hợp trên ERD (Hình 2.1) thành câu. Năm mối "
                      "kết hợp nhiều – nhiều (đóng vai, được cấp, cư trú, đăng ký, gồm dịch vụ) thành bảng riêng; "
                      "các mối kết hợp còn lại thành khoá ngoại ở phía có bản số tối đa là một."))
    els += b.bang("Bản số các mối kết hợp trên ERD", ["Mối kết hợp", "Thực thể (bản số)", "Thực thể (bản số)",
                                                       "Đọc là"], dong_ban_so(), [16, 20, 20, 44])[1]
    els.append(b.doan("Bảng dưới liệt kê phụ thuộc hàm của từng quan hệ: khoá chính xác định mọi cột còn lại, khoá tự "
                      "nhiên (mã toà, mã căn, số hoá đơn…) xác định khoá chính. Không có phụ thuộc hàm nào khác giữa "
                      "các cột không khoá, nên mọi quan hệ đạt BCNF (mục 2.4). Bảng không xét cột tự tính (mục 2.4). Khoá duy nhất có điều kiện (như YeuCauSuCoId, "
                      "hoặc CanHoId cùng Ky của HoaDon) chỉ đúng với các dòng thoả điều kiện: một yêu cầu có thể có "
                      "hoá đơn đã huỷ và hoá đơn lập lại. Vì vậy chúng là ràng buộc, không phải phụ thuộc hàm của cả "
                      "quan hệ, và không ghi trong bảng."))
    els += b.bang("Phụ thuộc hàm và dạng chuẩn của từng quan hệ", ["Quan hệ", "Khoá ứng viên", "Phụ thuộc hàm", "Dạng chuẩn"],
                  [dong_phu_thuoc(t) for t in so_do_thu_tu], [26, 26, 36, 12])[1]
    return els


if __name__ == "__main__":
    import luoc_do_chu
    for t in luoc_do_chu.THU_TU:
        bang_tu_dien(t)
    assert khoa_ung_vien("HoaDon") == [["SoHoaDon"]], khoa_ung_vien("HoaDon")
    assert khoa_ung_vien("CuTru") == [], khoa_ung_vien("CuTru")
    assert khoa_ung_vien("ChiSoDichVu") == khoa_ung_vien("ToaNha") == khoa_ung_vien("NguoiDung") == []
    assert khoa_ung_vien("CanHo") == [["MaCanHo"]] and khoa_ung_vien("LichKiemTra") == []
    assert rang_buoc("HoaDon", next(c for c in SCHEMA["HoaDon"]["columns"] if c["name"] == "Ky")) == \
        "NOT NULL"
    assert rang_buoc("HoaDon", next(c for c in SCHEMA["HoaDon"]["columns"] if c["name"] == "CanHoId")) ==         "FK → CanHo (chặn xoá), UNIQUE cùng Ky (có điều kiện), NOT NULL"
    assert rang_buoc("HoaDon", next(c for c in SCHEMA["HoaDon"]["columns"] if c["name"] == "YeuCauSuCoId")) == \
        "FK → YeuCauSuCo (chặn xoá), UNIQUE (có điều kiện), NULL"
    assert "(có điều kiện)" not in rang_buoc("NguoiDung", {"name": "NormalizedEmail", "pk": False, "fk": None,
                                                         "generated": False, "null": True})
    print(len(dong_ban_so()), "mối kết hợp")
    for t in ("NguoiDung", "VaiTro_Quyen", "ChiSoDichVu"):
        print(dong_phu_thuoc(t))
    print("tu_dien_du_lieu: ổn")
