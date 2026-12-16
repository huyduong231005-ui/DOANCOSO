"""Rà văn lần cuối (08/12/2026): bỏ chữ chép thẳng yêu cầu học phần, ý lặp, câu rào đón lặp lại.

Chạy sau cau_truc_mau.sap_xep (số mục, bảng, hình đã là số cuối) và trước tach_phu_luc, nên câu
ở đây viết theo đúng số cuối. Câu nguồn không còn khớp thì trả về để sua_bao_cao_v2 dừng.
"""
from docx.oxml.ns import qn

from gon_bao_cao import _la_muc_luc, _text

XOA = None   # câu mới là XOA: bỏ cả đoạn

SUA = [
    # chép thẳng hướng dẫn học phần, nhắc "sản phẩm tuần"
    ("Theo hướng dẫn của học phần, đề tài được xác định bằng sáu câu hỏi nghiệp vụ trước khi chọn công nghệ. "
     "Bảng 1.1 là phiếu đề xuất đề tài (sản phẩm tuần 1).",
     "Trước khi chọn công nghệ, nhóm xác định đề tài bằng sáu câu hỏi nghiệp vụ (Bảng 1.1)."),
    # lặp tên đề tài, phạm vi và giới hạn AI đã nêu ở Mở đầu; "hướng C của học phần" là chữ của đề cương
    ("Tên đề tài: Hệ thống quản lý vận hành chung cư tích hợp AI phân loại và điều phối sự cố. Đề tài theo hướng C", XOA),
    # câu sau ("Mô hình AI chỉ phân loại…") nói lại đúng ý này
    (" Chỉ bước phân loại dùng AI, các bước còn lại theo quy tắc nghiệp vụ.", ""),
    # tên Bảng 1.9 đã ghi "(giả định)", nguồn số 5 ở Bảng 1.2 cũng ghi
    ("Thời hạn của từng mức ưu tiên dùng cho BR-SC-07 được cho ở Bảng 1.9. Đây là giả định của đề tài, chưa xác minh "
     "tại đơn vị thực tế; quản trị viên",
     "Bảng 1.9 cho thời hạn của từng mức ưu tiên dùng trong BR-SC-07; quản trị viên"),
    ("(giả định; dữ liệu thử chưa đủ để kết luận, mục 5.3)", "(giả định)"),
    (" Kết quả của thành phần AI trên bốn bộ thử ở Bảng 5.3.", ""),
    # BR-SC-10 đã liệt kê đủ các trường hợp lỗi
    ("; AI lỗi, quá thời gian chờ hoặc trả sai định dạng thì yêu cầu vẫn được lưu (BR-SC-10)",
     "; AI lỗi thì yêu cầu vẫn được lưu (BR-SC-10)"),
    # rào đón đã có ở Lời cam đoan, mục 4.1 và mục 5.3
    (" Số liệu thời gian đo trên kịch bản thử của nhóm, không phải tại một ban quản lý thật.", ""),
    # đoạn kể lại đúng các bước của Bảng 4.5
    ("Nhóm thử lại ngày 29/11/2026 với mô hình đang dùng trên bản sao CSDL (thư chỉ ghi nhật ký). YC-202611-0001 được "
     "xếp loại Cấp / thoát nước, mức Trung bình, giao thợ nước và đi hết các bước ở Bảng 4.5;",
     "Ngày 29/11/2026 nhóm chạy lại luồng này với mô hình qwen3-suco7 trên bản sao CSDL (thư chỉ ghi vào nhật ký): "
     "YC-202611-0001 cho cùng kết quả như Bảng 4.5;"),
    # chương 4 không có mục 4.7
    ("Mục 4.2, 4.7", "Mục 4.2"),
    # kết luận nêu số đo và hạn chế thay cho câu trỏ mục
    ("Mô hình AI đã được đánh giá (mục 5.2), từng yêu cầu đã được đối chiếu (mục 5.3). Hướng phát triển:",
     "Trên bốn bộ thử, mô hình AI đúng loại sự cố 89,1–93,5%, phát hiện 93,5–100% sự cố nguy hiểm, mỗi lần phân loại "
     "khoảng 2 giây. Hạn chế: mức ưu tiên AI chỉ đúng 68–80% nên AI chỉ được nâng mức; hệ thống chưa được cư dân và "
     "nhân viên BQL thật dùng thử (NFR-07); ngưỡng SLA và nghiệp vụ thu phí là giả định; KPI sự cố mới tính trên dữ "
     "liệu thử. Hướng phát triển:"),
    ("So với mục tiêu ở phần Mở đầu, mọi phân hệ chạy trọn nghiệp vụ trên CSDL của nhóm",
     "Đối chiếu với mục tiêu ở phần Mở đầu, mọi phân hệ chạy trọn nghiệp vụ trên CSDL thử"),
    # 09/12: sơ đồ tuần tự có thêm đường đời «CSDL» (Model đọc, ghi CSDL)
    ("Model giữ dữ liệu và quy tắc nghiệp vụ (kiểm tra, phân loại, tính hạn, lưu CSDL). Mô hình AI và dịch vụ email là "
     "dịch vụ ngoài, chỉ Model gọi tới.",
     "Model giữ quy tắc nghiệp vụ (kiểm tra, phân loại, tính hạn) và là lớp duy nhất đọc, ghi «CSDL» PostgreSQL. Mô "
     "hình AI và dịch vụ email là dịch vụ ngoài, cũng chỉ Model gọi tới."),
    # 09/12: phụ lục 3 có từ điển dữ liệu, bản số, phụ thuộc hàm; bảng ràng buộc có cột Loại; Bảng 3.3 có phiên bản
    ("Một số bản số cần lưu ý.", "Phụ lục 3 đọc bản số của từng mối kết hợp thành câu; dưới đây là những chỗ cần lưu ý."),
    ("nên cả 20 quan hệ đạt BCNF.", "nên cả 20 quan hệ đạt BCNF; phụ thuộc hàm của từng quan hệ ở Phụ lục 3."),
    ("trên bảng đó (Bảng 2.4); chỉ thao tác", "trên bảng đó (Bảng 2.4, cột Loại ghi miền giá trị hay liên thuộc "
     "tính); chỉ thao tác"),
    ("có thể làm vi phạm. Dấu +", "có thể làm vi phạm. Cột Loại ở Bảng 2.5 theo cách phân loại: liên bộ (nhiều dòng "
     "một bảng), liên thuộc tính – liên quan hệ, liên bộ – liên quan hệ, thuộc tính tổng hợp (tổng của nhiều dòng) và "
     "chu trình (các đường khoá ngoại khép kín phải trỏ về cùng một dòng). Ở Bảng 2.6, dấu +"),
    ("Bảng 3.3 nêu công nghệ và trách nhiệm của từng thành phần.",
     "Bảng 3.3 nêu công nghệ, phiên bản và trách nhiệm của từng thành phần."),
    ("ASP.NET Core MVC, chia ba vùng", "ASP.NET Core MVC (.NET 10), chia ba vùng"),
    ("đăng nhập bằng ASP.NET Identity", "đăng nhập bằng ASP.NET Core Identity 10.0.16"),
    ("Entity Framework Core, Npgsql", "Entity Framework Core 10.0.16, Npgsql 10.0.4"),
    ("HTML, CSS, JavaScript", "HTML, CSS và JavaScript do nhóm tự viết; jQuery 3.7.1, Chart.js 4.4.1"),
    ("Ollama, mô hình Qwen3-4B", "Ollama 0.40, mô hình Qwen3-4B"),
    # Phụ lục 1: chép yêu cầu nghiệm thu thành câu "phải"
    ("cả hai đều phải giải thích được nghiệp vụ, ERD/3NF và luồng AI.",
     "nhờ vậy cả hai cùng nắm nghiệp vụ, ERD/3NF và luồng AI."),
    # 09/12: người dùng bỏ hai câu này (như đã tự bỏ ở báo cáo tuần 8)
    ("(Bảng 1.2); nhóm chưa phát phiếu khảo sát có số mẫu.", "(Bảng 1.2)."),
    (" Phản ánh thật có nhãn do AI gắn, nhóm mới xem lại một phần, nên tỉ lệ ở cột này là mức trùng với nhãn.", ""),
    # 15/12: cách chọn và gán nhãn bộ phản ánh thật ở Phụ lục 5 (chương 5 hết chỗ; cau_truc_mau.PL5)
    ("phản ánh thật trên cổng Phản ánh hiện trường thành phố Huế.",
     "phản ánh thật trên cổng Phản ánh hiện trường thành phố Huế (Phụ lục 5)."),
]


def _thay(p, cu, moi):
    for t in p.iter(qn("w:t")):          # sửa trong một đoạn chữ để giữ tab, định dạng
        if t.text and cu in t.text:
            t.text = t.text.replace(cu, moi)
            return True
    return False


def ap(body, set_text, sua=None):
    """Áp SUA (hoặc danh sách sua) lên mọi đoạn (kể cả ô bảng) trừ mục lục; trả về các câu nguồn không gặp."""
    gap = set()
    for p in list(body.iter(qn("w:p"))):
        if _la_muc_luc(p):
            continue
        for cu, moi in (sua or SUA):
            t = _text(p)
            if cu not in t:
                continue
            gap.add(cu)
            if moi is XOA:
                p.getparent().remove(p)
                break
            if not _thay(p, cu, moi):
                set_text(p, t.replace(cu, moi))
    return [cu[:70] for cu, _ in (sua or SUA) if cu not in gap]


if __name__ == "__main__":
    assert len({cu for cu, _ in SUA}) == len(SUA), "câu nguồn trùng"
    assert not any(cu in (moi or "") for cu, moi in SUA if moi), "câu mới chứa lại câu nguồn"
    print("ra_van: SUA hợp lệ")
