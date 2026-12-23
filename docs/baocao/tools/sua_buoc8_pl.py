"""Bước 8: sửa tại chỗ BẢN SAO phụ lục (demo bốn phần, từ điển 25 bảng, nguồn nhãn AI, hồ sơ kiểm thử). Xem sua_buoc8.py."""
from copy import deepcopy

from docx.oxml import OxmlElement
from docx.oxml.ns import qn

import luoc_do_chu
import tu_dien_du_lieu as td
from sua_buoc8 import GOC, RA
from sua_word import TaiLieu, chu, ma_khong_ngat

DEMO = [
    ("D", "Demo gồm bốn phần, dùng các tài khoản thử ở Bảng 4.1 trên một CSDL tạm nạp dữ liệu mẫu. Phần thứ nhất đi trọn một sự cố, từ lúc báo đến lúc nghiệm thu:"),
    ("G", "Người dùng (renter) báo “ống nước dưới bồn rửa bị rò”, để loại Khác; trang chi tiết hiện ngay, vài giây sau tự cập nhật loại Cấp / thoát nước và thợ nước được giao."),
    ("G", "Kỹ thuật viên (tho.nuoc) bắt đầu xử lý, ghi kết quả rồi báo hoàn tất."),
    ("G", "Người dùng báo chưa khắc phục một lần để thấy yêu cầu trở lại Đang xử lý; sau khi thợ hoàn tất lần hai thì xác nhận đã xong và chấm điểm."),
    ("D", "Phần thứ hai cho thấy yêu cầu khẩn cấp không phụ thuộc AI:"),
    ("G", "Tắt AI rồi báo “có mùi gas trong bếp” với mức Thấp: yêu cầu được nâng lên Khẩn cấp, người dùng thấy hướng dẫn an toàn, quản lý được báo để điều người."),
    ("G", "Báo một sự cố thường, chọn sẵn loại Điện: yêu cầu vẫn được lưu và giao thợ điện."),
    ("G", "Giữ AI ở tình trạng bận, gửi một yêu cầu thường rồi báo tiếp “ổ cắm toé lửa”: yêu cầu báo sau được giao thợ điện ngay, trong khi yêu cầu thường còn chờ AI."),
    ("D", "Phần thứ ba là duyệt đồng thời, công nợ và hoàn tiền:"),
    ("G", "Quản lý lập hoá đơn phát sinh 100.000 đ; người dùng gửi xác nhận chuyển khoản 60.000 đ."),
    ("G", "Quản lý (quanly) và quản trị viên (admin) cùng mở khoản này ở hai trình duyệt rồi lần lượt bấm Duyệt: chỉ một lần được ghi nhận, hoá đơn còn nợ 40.000 đ."),
    ("G", "Hoàn 20.000 đ, số còn nợ thành 60.000 đ; hoàn quá số đã thu bị chặn. Chạy ca TD-055, TD-056 và TD-061 cho trường hợp hai lệnh đến cùng một lúc."),
    ("D", "Phần thứ tư gõ lệnh SQL trực tiếp vào PostgreSQL, không qua ứng dụng, để thấy CSDL tự chặn dữ liệu sai:"),
    ("G", "Thêm một căn trùng mã với căn đã có, kể cả căn đã xoá: bị khoá duy nhất từ chối."),
    ("G", "Bỏ người đại diện của căn đang có người ở, hoặc đặt người đại diện thứ hai: bị từ chối, dữ liệu cũ giữ nguyên."),
    ("G", "Bàn giao người đại diện cho người khác trong cùng một giao dịch: được chấp nhận."),
]

RONG_PTH = [2560, 2600, 2959, 950]

LOAI_CA = [
    ["Thao tác trên trình duyệt", "33", "33", "Các chức năng và tình huống sai ở Bảng 4.3, 4.4, 4.6; mỗi ca có ảnh chụp"],
    ["Đơn vị", "68", "125", "Quy tắc chuyển trạng thái, luật từ khoá nguy hiểm, điểm điều phối, KPI, mã VietQR"],
    ["Dịch vụ và CSDL", "20", "22", "Lập hoá đơn, phí trễ, cảnh báo quá hạn, thư báo"],
    ["Gửi yêu cầu HTTP tới ứng dụng", "81", "112", "Luồng sự cố, thu phí, cư trú, phân quyền"],
    ["Ràng buộc, giao dịch PostgreSQL", "29", "30", "Lệnh SQL vi phạm cố ý, hai quản lý hoặc quản lý và hệ thống thao tác cùng lúc"],
    ["Máy chủ AI giả lập", "5", "9", "AI trả lỗi, trả nội dung sai, mất kết nối, đang bận"],
    ["Mô hình AI thật", "2", "2", "Gọi qwen3-suco7 qua Ollama"],
]
BANG_CHUNG = [
    ["Mã căn không trùng, căn đã xoá vẫn giữ mã", "TD-014, TD-017, TT-43-05", "Hai lệnh cùng mã chỉ một lệnh thành công; khôi phục đúng căn cũ"],
    ["Căn có người ở có đúng một người đại diện", "TD-030, TD-035, TD-037", "Lệnh SQL trái quy tắc bị từ chối; bốn quản lý thao tác cùng lúc vẫn còn đúng một người"],
    ["Hai quản lý duyệt, hoàn tiền cùng lúc", "TD-055, TD-056, TD-061", "Mỗi khoản chỉ được duyệt hoặc hoàn một lần, không thu quá số nợ"],
    ["Lập hoá đơn, tính phí trễ đúng khi có thao tác cùng lúc", "TD-202, TD-203, TD-204, TD-205", "Mỗi kỳ một hoá đơn; phí trễ cộng một lần, tính trên số còn nợ sau khi duyệt; các hoá đơn khác vẫn được cộng phí"],
    ["Kỳ thu phí không phụ thuộc ngày lập", "TD-063, TD-066", "Lập hoá đơn tháng trước vẫn đúng kỳ và chỉ số của tháng trước"],
    ["Yêu cầu khẩn cấp không chờ AI", "TD-124, TD-136, TD-137", "AI tắt, bận hoặc lỗi thì yêu cầu vẫn được điều phối"],
    ["Mức Khẩn cấp không bị hạ hay tạm dừng tuỳ ý", "TD-126, TD-127, TD-129", "Hạ mức phải xác minh và có lý do; tạm dừng bị chặn"],
    ["Quản lý không sửa được tài khoản, phân quyền", "TD-077, TD-078", "Máy chủ từ chối"],
]


def ban_sao_bang(t: TaiLieu, mau: int, tieu: list[str], dong: list[list[str]], rong: list[int]):
    """Chép bảng mẫu, đổi số cột cho khớp tieu, điền chữ."""
    tbl = deepcopy(t.b[mau])
    for tr in tbl.findall(qn("w:tr")):
        tcs = tr.findall(qn("w:tc"))
        for tc in tcs[len(tieu):]:
            tr.remove(tc)
    for k, s in enumerate(tieu):
        t.O(tbl, 0, k, "", s)
    t.dat_bang(tbl, dong)
    t.rong_cot(tbl, rong)
    return tbl


def rong(t: TaiLieu, i: int) -> list[int]:
    return [int(g.get(qn("w:w"))) for g in t.b[i].find(qn("w:tblGrid"))]


def demo(t: TaiLieu) -> None:
    cuoi = t.b[15]
    for loai, s in DEMO:
        cuoi = t.them_doan(16 if loai == "D" else 17, cuoi, s)
    for i in range(16, 24):
        t.body.remove(t.b[i])


def ke_hoach(t: TaiLieu) -> None:
    t.O(8, 9, 3, "Đang thực hiện", "Đã hoàn thiện hồ sơ; chưa có người dùng thử")
    t.O(8, 10, 3, "Đang thực hiện", "Đã sửa lỗi cuối; chờ nghiệm thu với GVHD")


def tu_dien(t: TaiLieu) -> None:
    t.P(25, "đọc thẳng từ CSDL PostgreSQL đang chạy", "đọc từ CSDL PostgreSQL dựng bằng đủ các bản cập nhật lược đồ trong mã nguồn")
    t.P(26, "VaiTro_Quyen có bốn cột tạo, sửa;", "VaiTro_Quyen có bốn cột tạo, sửa, LichKiemTraBaoTri có hai cột tạo;")
    t.P(26, "Bảng NguoiDung còn", "Bảng NhomSuCoBaoTri còn cột PhienBan để phát hiện hai người cùng sửa một nhóm. Bảng NguoiDung còn")
    # 20 bảng cũ: thay cả thân bảng bằng nội dung sinh từ lược đồ hiện tại, in ra những dòng khác bản cũ
    for ten in luoc_do_chu.THU_TU[:20]:
        tieu, dong = td.bang_tu_dien(ten)
        i = next(j for j in range(28, 68) if chu(t.b[j]).split(". ", 1)[-1] == tieu and t.b[j].tag == qn("w:p")) + 1
        cu = [[chu(tc) for tc in tr.findall(qn("w:tc"))] for tr in t.dong(i)[1:]]
        if cu != dong:
            for r in dong:
                if r not in cu:
                    print("  từ điển", ten, "|", r[0], "|", r[2])
            t.dat_bang(i, dong)
    cuoi = t.b[68]
    for n, ten in enumerate(luoc_do_chu.THU_TU[20:], 24):
        tieu, dong = td.bang_tu_dien(ten)
        cuoi = t.them_doan(67, cuoi, f"Bảng PL.{n}. {tieu}")
        tbl = ban_sao_bang(t, 68, ["Cột", "Kiểu dữ liệu", "Ràng buộc", "Mô tả"], dong, rong(t, 68))
        cuoi.addnext(tbl)
        cuoi = tbl
    t.P(26, "bảy cột kiểm toán ở bảng dưới", "bảy cột kiểm toán ở Bảng PL.3")
    t.P(26, "các bảng chi tiết dưới đây không lặp lại các cột này", "từ Bảng PL.4 đến Bảng PL.28, mỗi bảng mô tả một quan hệ và không lặp lại các cột này")
    t.P(69, "Bảng dưới đọc", "Bảng PL.29 đọc")
    t.P(70, "PL.24", "PL.29")
    t.dat_bang(71, td.dong_ban_so())
    t.D(72, "Bảng dưới liệt kê", "Bảng PL.30 liệt kê khoá ứng viên và các phụ thuộc hàm nhóm xác định từ quy tắc nghiệp vụ. Khoá ứng viên là tập cột nhỏ nhất xác định được cả dòng, nên phải "
        "duy nhất trên mọi dòng, kể cả dòng đã xoá mềm, và không được để trống. Trong cột này, khoá ghi trước là khoá chính, khoá ghi sau là khoá khác cũng xác định được cả dòng, như mã căn hay số "
        "hoá đơn. Bảng không xét cột tự tính của HoaDon và ChiTietHoaDon (mục 2.4).")
    c = t.them_doan(72, 72, "Một số ràng buộc duy nhất không phải khoá ứng viên. Tên đăng nhập, email của người dùng và tên vai trò không được trùng, nhưng các cột này cho phép để trống. Khoá duy nhất có "
                    "điều kiện chỉ đúng với một phần số dòng: mã toà chỉ duy nhất giữa các toà chưa xoá, còn một yêu cầu có thể có hoá đơn đã huỷ và hoá đơn lập lại. Tương tự, hạn thanh toán bằng ngày lập "
                    "cộng 7 ngày chỉ đúng với hoá đơn tháng, vì hạn của hoá đơn phát sinh do quản lý chọn; do đó NgayLap không xác định HanThanhToan trên cả quan hệ.")
    t.them_doan(72, c, "Ở 24 quan hệ, vế trái của mọi phụ thuộc hàm đều là khoá ứng viên nên quan hệ đạt BCNF. Riêng NhatKyQuyetDinhBaoTri có thêm KetQuaMoHinh → LoaiSuCoAi, MucUuTienAi. Vì "
                "KetQuaMoHinh không phải khoá, quan hệ này chỉ đạt 2NF. Đây là ngoại lệ có chủ đích, lý do nêu ở mục 2.4.")
    t.P(73, "PL.25", "PL.30")
    pth = [td.dong_phu_thuoc(n) for n in luoc_do_chu.THU_TU]
    assert [r[0] for r in pth if r[3] != "BCNF"] == ["NhatKyQuyetDinhBaoTri"] and len(pth) == 25
    t.dat_bang(74, [[r[0], r[2], r[3]] for r in pth])
    t.them_cot(74, 1, ["Khoá ứng viên"] + [r[1] for r in pth], RONG_PTH)


def ai(t: TaiLieu) -> None:
    t.P(89, "sau đó AI rà lại nhãn và nhóm đã đọc và rà lại.", "sau đó AI rà lại toàn bộ nhãn, còn nhóm đọc lướt 100 câu và tự gắn nhãn 47 câu.")
    t.P(89, "587 phản ánh thật khác của cổng này, không trùng bộ thử.", "587 phản ánh thật khác của cổng này, không trùng bộ thử. Nhãn của ba bộ còn lại được soạn cùng lúc với câu, không có người thứ hai gắn độc lập.")
    t.them_doan(89, 89, "Bộ 208 phản ánh mới cũng lấy từ cổng này, gồm các bài gửi từ 29/11 đến 20/12/2026. Mô hình, luật và cách chấm được cố định trước khi lấy câu đầu tiên. Từ 314 bài ở sáu chuyên mục, nhóm "
                "bỏ 96 bài ngoài phạm vi (giao thông, đỗ xe, quảng cáo…) rồi loại thêm 10 bài không phải sự cố. Nhãn do AI gắn và khoá lại trước khi chạy mô hình, chưa có người kiểm tra; 6 câu không đủ thông tin để "
                "kết luận có nguy hiểm hay không nên không tính vào phép đo nguy hiểm. Vì một phần nhãn huấn luyện cũng do AI rà, kết quả có thể cao hơn so với khi người gắn nhãn.")
    t.P(90, "PL.26", "PL.31")
    t.P(91, "PL.26", "PL.31")
    t.O(92, 3, 2, "47,6%", "50,0% (21/42)")
    t.them_dong(92, 8, ["", "Không báo giả", "100,0% (132/132)", "97,0% (128/132)", "97,0% (128/132)"])
    t.them_dong(92, 8, ["208 phản ánh mới", "Phát hiện", "15,7% (11/70)", "67,1% (47/70)", "68,6% (48/70)"])
    t.P(93, "Luật chạy riêng gần như không báo nhầm (2 trên 1.338 câu không nguy hiểm) nhưng chỉ bắt 27–68% ca nguy hiểm,",
        "Trên bốn bộ đầu, luật chạy riêng gần như không báo nhầm (2 trên 1.338 câu không nguy hiểm) nhưng chỉ bắt 27–68% ca nguy hiểm,")
    t.P(93, "tóe lửa”. AI chạy riêng bắt 90,5–100%.", "toé lửa”. AI chạy riêng bắt 90,5–100%. Trên phản ánh mới, cả hai đều thấp hơn: luật bắt 15,7%, AI bắt 67,1%. Trong 22 ca bị bỏ sót khi dùng cả hai, 14 ca khó phân định "
        "như đốt rác, ổ gà, vật liệu chắn đường; 8 ca còn lại chủ yếu là hố đào dở, cây sắp gãy và cáp thòng xuống đường.")
    t.P(94, "PL.27", "PL.32")
    t.P(95, "PL.27", "PL.32")


def kiem_thu(t: TaiLieu) -> None:
    c = t.them_doan(88, 101, "Phụ lục 6. Hồ sơ kiểm thử và cách chạy lại")
    c = t.them_doan(101, c, "Hồ sơ kiểm thử là gói tệp đi kèm báo cáo, gồm mã nguồn, bản dựng cho Windows, tệp HoSo_KiemThu.xlsx, kết quả từng lượt chạy và ảnh của các ca trên trình duyệt. Mỗi ca trong tệp Excel ghi "
                    "vai trò, dữ liệu, kết quả mong đợi và kết quả thực tế; mỗi lỗi ghi nguyên nhân, cách sửa và ca chạy lại. Bảng PL.33 tóm tắt lần chạy ngày 23/12/2026 trên PostgreSQL 18, các ca đều đạt.")
    c = t.them_doan(95, c, "Bảng PL.33. Các loại kiểm thử trong lần chạy ngày 23/12/2026")
    bang = ban_sao_bang(t, 71, ["Loại kiểm thử", "Số ca", "Số lượt", "Nội dung chính"], LOAI_CA, [2500, 850, 950, 4770])
    c.addnext(bang)
    c = t.them_doan(101, bang, "Bảng PL.34 chỉ ra ca cần xem cho từng quy tắc quan trọng. Mã TD là ca tự động, mã TT là ca trên trình duyệt; tìm theo mã trong tệp Excel để thấy dữ liệu và kết quả đầy đủ.")
    c = t.them_doan(95, c, "Bảng PL.34. Ca kiểm thử của các quy tắc quan trọng")
    bang = ban_sao_bang(t, 71, ["Quy tắc", "Ca kiểm thử", "Kết quả ghi nhận"], BANG_CHUNG, [3000, 2200, 3870])
    c.addnext(bang)
    c = t.them_doan(101, bang, "Để chạy lại, máy cần .NET SDK 10, PostgreSQL 18 và Python 3.12 trở lên; tệp HuongDan_ChayLai.md trong gói ghi từng lệnh. Công cụ tự tạo CSDL tạm, nạp dữ liệu mẫu rồi xoá khi xong, không đụng tới CSDL có sẵn. "
                    "Kiểm thử tự động mất khoảng 6 phút, các ca trên trình duyệt khoảng 2 phút. Máy không có Ollama thì hai ca gọi mô hình thật được báo bỏ qua.")
    t.them_doan(101, c, "Hồ sơ còn ba giới hạn. Toàn bộ dữ liệu là dữ liệu mẫu; hạn hoá đơn ở ca phí trễ được lùi bằng lệnh SQL vì không thể chờ 15 ngày; hệ thống chưa được thử với nhiều người dùng cùng truy cập hay trên máy chủ thật.")


def trinh_bay(t: TaiLieu) -> None:
    """Cột tên đủ rộng để không ngắt giữa tên; đoạn văn ngay sau bảng có khoảng hở."""
    khoi = list(t.body)
    for truoc, k, sau in zip(khoi, khoi[1:], khoi[2:]):
        if k.tag != qn("w:tbl"):
            continue
        ten = chu(truoc)
        dau = chu(k.find(qn("w:tr")))
        if "Kiểu dữ liệu" in dau:
            t.rong_cot(k, [2920, 1560, 2720, 1869] if "PL.27" in ten else [2920, 1460, 1904, 2785] if "PL.26" in ten
                       else [2480, 1680, 2040, 2869])
        elif "PL.30" in ten:
            t.rong_cot(k, RONG_PTH)
        elif "PL.31" in ten:
            t.rong_cot(k, [1500, 1596, 2000, 1970, 2000])
        kieu = sau.find(qn("w:pPr") + "/" + qn("w:pStyle"))
        if kieu is not None and kieu.get(qn("w:val")) == "Noidung":
            sp = sau.find(qn("w:pPr") + "/" + qn("w:spacing"))
            if sp is None:
                sp = OxmlElement("w:spacing")
                sau.find(qn("w:pPr")).insert_element_before(sp, "w:ind", "w:contextualSpacing", "w:jc", "w:rPr", "w:sectPr")
            sp.set(qn("w:before"), "160")


def main() -> None:
    t = TaiLieu(GOC / "PhuLuc_BaoCao_DACN.docx")
    for f in (ke_hoach, demo, tu_dien, ai, kiem_thu, trinh_bay, ma_khong_ngat):
        f(t)
    t.doc.save(str(RA / "PhuLuc_BaoCao_DACN.docx"))
    print("đã ghi", RA / "PhuLuc_BaoCao_DACN.docx")


if __name__ == "__main__":
    main()
