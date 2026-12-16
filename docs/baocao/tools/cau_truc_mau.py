"""Bước cuối: sắp báo cáo theo cấu trúc mẫu của giảng viên (YEUCAUNOIDUNGDOAN).

MỞ ĐẦU · Ch1 Phân tích yêu cầu · Ch2 Dữ liệu · Ch3 Phân tích thiết kế · Ch4 Xây dựng · Ch5 Kiểm thử và triển khai ·
KẾT LUẬN · Tài liệu tham khảo · PHỤ LỤC.  Chuyển khối theo đề mục, thêm phần mẫu yêu cầu (BPMN, sơ đồ ngữ cảnh,
user story, ví dụ chuẩn hoá, so sánh phương án), rồi đánh số lại đề mục, bảng, hình và mọi tham chiếu.
Gọi trong sua_bao_cao_v2.main() sau bo_sung_tuan8.them, trước khi chia trang ngang.
"""
import copy
import re

from docx.oxml.ns import qn

from gon_bao_cao import _dat_o
import luoc_do_chu
import tu_dien_du_lieu

LEVEL = {"Heading11": 1, "Heading21": 2, "Heading31": 3}
SO = re.compile(r"^\d+(?:\.\d+)*\.\s*")
TAM = iter(range(1, 100))        # số tạm cho bảng/hình mới: chương 9x, đánh lại ở cuối


def _text(p):
    return "".join(t.text or "" for t in p.iter(qn("w:t")))


def _style(p):
    st = p.find(qn("w:pPr") + "/" + qn("w:pStyle"))
    return st.get(qn("w:val")) if st is not None else ""


def _set_style(p, style):
    p.find(qn("w:pPr") + "/" + qn("w:pStyle")).set(qn("w:val"), style)


def _la_muc_luc(p):
    return any(p.find(".//" + t) is not None for t in (qn("w:hyperlink"), qn("w:fldChar"), qn("w:instrText")))


class Bao:
    def __init__(self, body, set_text, new_p, new_table, new_figure, img):
        self.body, self.set_text, self.new_p, self.new_table, self.new_figure, self.img = \
            body, set_text, new_p, new_table, new_figure, img

    # ------------------------------------------------------------------ tìm và chuyển khối
    def h(self, prefix, style=None):
        for p in self.body.iterchildren(qn("w:p")):
            if _style(p) in LEVEL and (style is None or _style(p) == style) and _text(p).startswith(prefix):
                return p
        raise KeyError(prefix)

    def p(self, prefix):
        for p in self.body.iterchildren(qn("w:p")):
            if _text(p).startswith(prefix) and not _la_muc_luc(p):
                return p
        raise KeyError(prefix)

    def khoi(self, head, kem_dau=True):
        """Đề mục và mọi phần tử tới đề mục cùng cấp hoặc cao hơn kế tiếp."""
        lv, out, el = LEVEL[_style(head)], [head] if kem_dau else [], head.getnext()
        while el is not None and el.tag != qn("w:sectPr"):
            if el.tag == qn("w:p") and LEVEL.get(_style(el), 9) <= lv:
                break
            out.append(el)
            el = el.getnext()
        return out

    @staticmethod
    def dat_sau(moc, els):
        for el in els:
            moc.addnext(el)
            moc = el
        return moc

    @staticmethod
    def dat_truoc(moc, els):
        for el in els:
            moc.addprevious(el)

    def tieu_de(self, mau, chu):
        """Đề mục mới cùng kiểu với `mau` (giữ ngắt trang, định dạng)."""
        el = copy.deepcopy(mau)
        self.set_text(el, chu)
        return el

    def doan(self, s, style="Noidung"):
        return self.new_p(style, s)

    def bang(self, tieu, header, rows, widths):
        so = f"9{next(TAM)}.1"
        tbl = self.new_table(header, [[c.split("\n")[0] for c in r] for r in rows], widths)
        for tr, r in zip(tbl.findall(qn("w:tr"))[1:], rows):     # ô nhiều dòng: mỗi dòng một đoạn
            for tc, c in zip(tr.findall(qn("w:tc")), r):
                if "\n" in c:
                    _dat_o(tc, c.split("\n"), self.set_text)
        return so, [self.new_p("ChuthichBang", f"Bảng {so}. {tieu}"), tbl]

    def hinh(self, png, tieu):
        so = f"9{next(TAM)}.1"
        return so, [self.new_figure(self.img / (png + ".png")), self.new_p("ChuthichHinh", f"Hình {so}. {tieu}")]

    def thay(self, prefix, s):
        self.set_text(self.p(prefix), s)

    def thay_chu(self, cu, moi):
        for p in self.body.iter(qn("w:p")):
            t = _text(p)
            if cu in t and not _la_muc_luc(p):
                self.set_text(p, t.replace(cu, moi))


# ====================================================================== nội dung thêm
INSIGHT = [
    "Thông tin ghi nhận thiếu và không có mã nên không truy vết được một sự cố (P1): cần biểu mẫu có cấu trúc, số yêu "
    "cầu duy nhất và ảnh gắn với yêu cầu.",
    "Mức ưu tiên phụ thuộc kinh nghiệm một người (P2): cần quy tắc ưu tiên cố định; AI chỉ gợi ý và chỉ được nâng mức "
    "khi có dấu hiệu nguy hiểm.",
    "Giao việc không biết thợ nào đang bận (P3): cần giao theo chuyên môn và số việc đang mở của từng thợ.",
    "Cư dân không biết tiến độ, không có bước nghiệm thu (P5): cần trạng thái, thư báo và bước cư dân xác nhận, đánh giá.",
    "Không đo được thời gian xử lý và công nợ tức thời (P6–P8): cần lưu lịch sử trạng thái, hoá đơn và thanh toán để "
    "báo cáo KPI, công nợ tính thẳng từ dữ liệu.",
]
USER_STORY = [
    ("US01", "Là cư dân, tôi muốn báo sự cố kèm ảnh trên cổng cư dân để không phải gọi hotline.", "Must",
     "Chỉ người đang cư trú gửi được; nhận số yêu cầu và hạn xử lý", "UC03"),
    ("US02", "Là cư dân, tôi muốn theo dõi tiến độ và xác nhận kết quả để biết sự cố đã được sửa.", "Must",
     "Thấy trạng thái, lịch sử; nhận thư khi xong; xác nhận hoặc báo chưa khắc phục", "UC04, UC06, UC07"),
    ("US03", "Là kỹ thuật viên, tôi muốn xem việc được giao và báo kết quả kèm ảnh để BQL nghiệm thu.", "Must",
     "Chỉ thấy việc của mình; báo hoàn tất phải có kết quả", "UC15, UC16"),
    ("US04", "Là quản lý BQL, tôi muốn sự cố được giao đúng thợ để không phải gọi điện phân việc.", "Should",
     "Giao thợ đúng chuyên môn, ít việc nhất; nguy hiểm hoặc mô tả mơ hồ thì báo quản lý", "UC03, UC11"),
    ("US05", "Là quản lý BQL, tôi muốn biết yêu cầu quá hạn để xử lý kịp.", "Should",
     "Hạn tính theo mức ưu tiên; tạm dừng thì hạn dời đúng thời gian dừng", "UC11, UC12"),
    ("US06", "Là cư dân, tôi muốn xem hoá đơn và gửi xác nhận chuyển khoản để không phải đến quầy.", "Must",
     "Có mã VietQR; số gửi không vượt số còn nợ; khoản gửi ở trạng thái Chờ xác nhận", "UC19"),
    ("US07", "Là quản lý BQL, tôi muốn đối soát và duyệt thanh toán để công nợ cập nhật ngay.", "Must",
     "Chỉ duyệt khoản Chờ xác nhận; duyệt xong hoá đơn đổi số đã trả; từ chối phải có lý do", "UC20"),
    ("US08", "Là quản trị viên, tôi muốn phân quyền theo vai trò và xem nhật ký để kiểm soát truy cập.", "Should",
     "Không có quyền thì bị chặn ở máy chủ; mỗi thay đổi dữ liệu có một dòng nhật ký", "UC13, UC14"),
]
SO_SANH = [
    ("Phân loại sự cố", "Mô hình cục bộ Qwen3-4B tinh chỉnh, chạy bằng Ollama (chọn)",
     "Gọi API mô hình đám mây", "Mô tả cư dân không ra khỏi máy BQL, không tốn phí theo lượt; đổi lại phải tự tinh chỉnh "
     "và đo độ chính xác (mục 4.8)"),
    ("Phân loại sự cố", "Luật từ khoá đứng một mình", "—", "Mô tả viết tắt, không dấu làm luật bỏ sót; luật chỉ giữ vai "
     "trò chặn dấu hiệu nguy hiểm"),
    ("Ứng dụng web", "ASP.NET Core MVC .NET 10 [8], trang dựng ở máy chủ (chọn)", "SPA React + Web API",
     "Một dự án, phân quyền và kiểm tra dữ liệu ở máy chủ; nhóm hai người không phải duy trì hai ứng dụng"),
    ("Cơ sở dữ liệu", "PostgreSQL 18 [11] (chọn)", "SQL Server", "Miễn phí, có ràng buộc CHECK, EXCLUDE, trigger đủ cho "
     "RBTV ở mục 2.5; Entity Framework Core hỗ trợ cả hai"),
]
VI_DU_CHUAN_HOA = [
    ("Trước khi tách", "Phiếu thu giấy (soHoaDon, maCanHo, ky, hanThanhToan, maLoaiDichVu, tenLoaiDichVu, donViTinh, soLuong, "
                       "donGia)", "Khoá (soHoaDon, maLoaiDichVu). maCanHo, ky, hanThanhToan chỉ phụ thuộc soHoaDon; "
                                  "tenLoaiDichVu, donViTinh chỉ phụ thuộc maLoaiDichVu: phụ thuộc một phần khoá, chưa đạt 2NF"),
    ("Sau khi tách", "HoaDon(soHoaDon, maCanHo, ky, hanThanhToan)", "Mỗi hoá đơn một dòng"),
    ("", "LoaiDichVu(maLoaiDichVu, tenLoaiDichVu, donViTinh, donGia)", "Đổi tên, đơn vị chỉ sửa một dòng"),
    ("", "ChiTietHoaDon(soHoaDon, maLoaiDichVu, soLuong, donGia)", "donGia ở đây là giá tại lúc lập hoá đơn, không phụ "
                                                                    "thuộc bắc cầu: đổi giá sau không làm đổi hoá đơn cũ"),
]
TRIEN_KHAI = [
    # 16/12: bỏ câu lần chạy đầu và biến môi trường, đã có ở Phụ lục 2
    "Ứng dụng chạy trên một máy chủ Windows hoặc Linux có .NET 10, PostgreSQL 18 và Ollama (Hình 3.1). Mã nguồn, README "
    "và hồ sơ kiểm thử nằm trong kho mã của nhóm; các bước chạy nhanh ở Phụ lục 2.",
]
MO_DAU_GON = [      # (chữ nhận ra đoạn, nội dung mới): Mở đầu gọn để vừa ba trang
    ("Đề tài mô phỏng Ban quản lý (BQL)", "Đề tài mô phỏng BQL của một khu căn hộ thương mại tại TP. Hồ Chí Minh: 5 "
     "toà, 538 căn ở hai khu; đội kỹ thuật gồm thợ điện, nước, máy lạnh, mộc và nhôm kính, các việc khác do bộ phận "
     "hoặc đơn vị ngoài đảm nhận. Quy mô này là giả định, được nạp sẵn làm dữ liệu thử."),
    ("Thiết kế CSDL đạt 3NF", "Thiết kế CSDL đạt 3NF cho căn hộ, cư dân, phân quyền, thu phí, điện nước và sự cố; "
     "ràng buộc toàn vẹn đặt ở CSDL khi có thể."),
    ("Cung cấp báo cáo tình trạng căn", "Cung cấp báo cáo tình trạng căn, tài chính, công nợ phân tuổi và KPI sự cố "
     "(đúng hạn SLA, MTTR, CSAT)."),
    ("Không làm trong kỳ", "Không làm trong kỳ: cổng thanh toán thật (VietQR chỉ để cư dân chuyển khoản, BQL tự đối "
     "soát), cảm biến IoT, ứng dụng di động gốc, chatbot."),
]
HUONG_DAN = [
    "Cài .NET SDK 10, PostgreSQL 18 và Ollama; nạp mô hình qwen3-suco7 vào Ollama.",
    "Đặt chuỗi kết nối PostgreSQL, địa chỉ Ollama và SMTP (nếu có) vào biến môi trường theo README.",
    "Trong thư mục t/ chạy lệnh dotnet run; lần đầu ứng dụng tạo CSDL và dữ liệu mẫu.",
    "Mở trình duyệt tới địa chỉ ứng dụng in ra, đăng nhập bằng tài khoản thử ở Bảng 4.1.",
    "Để trống địa chỉ Ollama thì hệ thống chạy không có AI, sự cố vẫn được lưu và điều phối theo lựa chọn của cư dân.",
]
# 15/12: cách chọn và gán nhãn bộ phản ánh thật (ml/thuc_te, ml/train/build_suco6.py); chương 5 hết chỗ nên ở phụ lục.
TEN_PL5 = "Phụ lục 5. Bộ phản ánh thật và phân tích kết quả AI"
MO_TA_PL5 = ("Bộ 500 phản ánh ở Bảng 5.3 được chọn ngẫu nhiên từ 1.559 phản ánh công khai trên cổng Phản ánh hiện trường "
             "thành phố Huế (đã che số điện thoại, email, tên người; bỏ bài trùng hoặc quá ngắn), các bài gần trùng nhau "
             "được xếp cùng một phía, và không câu nào có trong dữ liệu huấn luyện. Đây là phản ánh đô thị (đèn đường, "
             "rác, cấp nước…), không riêng chung cư. Nhãn được sinh bằng luật trên tiêu đề do biên tập viên của cổng đặt, "
             "nội dung người dân viết không dùng để gắn nhãn; sau đó AI rà lại nhãn và nhóm đã đọc và rà lại. Dữ liệu huấn luyện có thêm 587 "
             "phản ánh thật khác của cổng này, không trùng bộ thử.")
# 16/12: số đo lại từ kết quả đã lưu của qwen3-suco7 (ml/do_luat.py, ml/results_suco6/*/detail_qwen3-suco7.jsonl);
# cột "AI và luật" trùng Bảng 5.3.
PL5_LUAT_DAN = ("Bảng PL.26 so sánh khả năng phát hiện sự cố nguy hiểm của luật từ khoá khi chạy riêng, của AI chạy riêng "
                "và của AI kèm luật, là cách hệ thống đang chạy.")
PL5_LUAT_TIEU = "Phát hiện sự cố nguy hiểm: luật từ khoá, AI và cả hai"
PL5_LUAT_COT = ["Bộ thử", "Chỉ số", "Luật riêng", "AI riêng", "AI và luật"]
PL5_LUAT = [
    ["120 câu", "Phát hiện", "68,2% (15/22)", "100,0% (22/22)", "100,0% (22/22)"],
    ["", "Không báo giả", "100,0% (81/81)", "96,3% (78/81)", "96,3% (78/81)"],
    ["200 câu", "Phát hiện", "47,6% (20/42)", "92,9% (39/42)", "97,6% (41/42)"],
    ["", "Không báo giả", "99,3% (139/140)", "97,1% (136/140)", "96,4% (135/140)"],
    ["1.000 câu", "Phát hiện", "52,4% (88/168)", "90,5% (152/168)", "93,5% (157/168)"],
    ["", "Không báo giả", "100,0% (808/808)", "96,3% (778/808)", "96,3% (778/808)"],
    ["500 phản ánh thật", "Phát hiện", "26,9% (25/93)", "92,5% (86/93)", "93,5% (87/93)"],
    ["", "Không báo giả", "99,7% (308/309)", "98,4% (304/309)", "98,4% (304/309)"],
]
PL5_LUAT_SAU = ("Luật chạy riêng gần như không báo nhầm (2 trên 1.338 câu không nguy hiểm) nhưng chỉ bắt 27–68% ca nguy "
                "hiểm, vì chỉ khớp các cụm từ cố định như “mùi gas”, “tóe lửa”. AI chạy riêng bắt 90,5–100%. Luật chỉ nhận "
                "dấu hiệu nguy hiểm, không phân loại sự cố, nên không có số của luật cho loại sự cố.")
PL5_MA_TRAN_DAN = ("Bảng PL.27 là ma trận nhầm lẫn loại sự cố của AI trên bộ 1.000 câu: mỗi hàng là nhãn, mỗi cột là loại "
                   "AI chọn, số trên đường chéo là câu đúng (891 câu, 89,1%). 104 câu có nhiều loại đều hợp lý; AI chọn "
                   "một trong các loại đó thì tính là đúng và ghi vào hàng của loại AI chọn.")
PL5_MA_TRAN_TIEU = "Ma trận nhầm lẫn loại sự cố trên bộ 1.000 câu"
_LOAI = ["Nước", "Điện", "Thiết bị", "Kết cấu", "Vệ sinh", "Côn trùng", "Mạng", "Khác"]
PL5_MA_TRAN_COT = ["Nhãn \\ AI chọn"] + _LOAI + ["Tổng"]
PL5_MA_TRAN = [[t] + [str(x) for x in r] + [str(sum(r))] for t, r in zip(_LOAI, [
    [150, 1, 3, 10, 1, 0, 1, 0], [0, 145, 7, 4, 0, 0, 5, 3], [1, 2, 127, 0, 1, 0, 0, 0], [5, 2, 2, 151, 1, 0, 1, 1],
    [4, 0, 0, 0, 58, 4, 0, 6], [0, 0, 0, 1, 3, 51, 0, 1], [0, 0, 0, 1, 0, 0, 55, 0], [0, 4, 3, 14, 8, 4, 5, 154]])]
PL5_LOI_DAN = "Ba lỗi loại sự cố gặp nhiều nhất trên bộ 1.000 câu:"
PL5_LOI = [
    "Việc không có thợ chuyên trách (nhãn Khác) bị xếp vào kết cấu: 14 câu, như “Cửa tự động sảnh block D không mở” hay "
    "nắp hố ga ở lối đi bộ bị mất. Trên 500 phản ánh thật, đây cũng là lỗi nhiều nhất (15 câu). Hệ thống chỉ dùng loại "
    "AI chọn khi cư dân để loại Khác, nên lỗi này có thể làm việc bị giao cho thợ mộc hoặc nhôm kính; quản lý phân loại "
    "lại được (BR-SC-09).",
    "Sự cố nước bị xếp vào kết cấu: 10 câu, thường là bộ phận gắn ở sàn, tường như nắp phễu thoát sàn.",
    "Sự cố điện bị xếp vào thiết bị: 7 câu, khi chỗ hỏng nằm ở một thiết bị, như vỏ máy nước nóng bị rò điện.",
]
PL5_NGUY_HIEM = ("Về nguy hiểm, trên bộ 1.000 câu AI và luật cùng bỏ sót 11 trên 168 ca, trong đó 8 ca là câu viết không "
                 "dấu, như “nuoc ngap san bep len toi o cam”; các ca còn lại là vật có thể rơi, vỡ mà luật chưa có cụm từ. "
                 "AI báo động giả 30 trên 808 câu; các ca viết chuẩn là hỏng hóc nặng nhưng không đe doạ người ngay, như "
                 "thang máy dừng lệch sàn.")
# 15/12: kịch bản demo (sản phẩm bước 8), các nút theo đúng chữ trên giao diện.
KICH_BAN_DAN = "Kịch bản demo đi trọn một sự cố rồi tới thu phí, dùng các tài khoản thử ở Bảng 4.1:"
KICH_BAN = [
    "Cư dân (renter) báo sự cố “ống nước dưới bồn rửa bị rò”, để loại Khác; trang chi tiết hiện ngay, vài giây sau tự "
    "tải lại với loại Cấp / thoát nước và thợ nước được giao.",
    "Kỹ thuật viên (tho.nuoc) mở việc được giao, bắt đầu xử lý, ghi kết quả, đính ảnh nghiệm thu rồi hoàn tất.",
    "Cư dân bấm Xác nhận đã xong và chấm điểm hài lòng.",
    "Quản lý (quanly) mở yêu cầu, nhập chi phí ở mục Thu phí sửa chữa và bấm Lập hoá đơn cho căn; bấm lần hai không "
    "lập thêm hoá đơn.",
    "Cư dân mở hoá đơn, chuyển khoản theo mã VietQR rồi bấm Gửi xác nhận; quản lý đối chiếu và bấm Duyệt, hoá đơn "
    "chuyển sang Đã thanh toán.",
    "Quản lý xem báo cáo KPI sự cố và công nợ phân tuổi.",
    "Ngoại lệ: báo “có mùi gas” với mức Thấp thì hệ thống nâng lên Khẩn cấp và báo quản lý điều người; mô tả mơ hồ thì "
    "hệ thống hỏi lại; tắt Ollama rồi báo sự cố thì yêu cầu vẫn được lưu.",
]


VIET_TAT = {
    "API": "Giao diện lập trình ứng dụng",
    "CMMS": "Phần mềm quản lý bảo trì",
    "CSRF": "Cross-Site Request Forgery – giả mạo yêu cầu",
    "FK / PK / U": "Khoá ngoại / khoá chính / ràng buộc duy nhất",
    "GGUF": "Định dạng tệp mô hình lượng tử hoá của Ollama",
    "GPU": "Graphics Processing Unit – bộ xử lý đồ hoạ",
    "ITIL": "Khung thực hành quản lý dịch vụ",
    "KTV": "Kỹ thuật viên",
    "MVC": "Model – View – Controller, kiến trúc ứng dụng web",
    "SLA": "Service Level Agreement – thời hạn cam kết",
    "SRS": "Đặc tả yêu cầu phần mềm",
    "UML": "Unified Modeling Language – ngôn ngữ mô hình hoá",
}
PHU_LUC_TEP = "PhuLuc_BaoCao_DACN"


def _chu_thich(body, s):
    return next(p for p in body.iterchildren(qn("w:p")) if _style(p) == "ChuthichHinh" and s in _text(p))


def _la_pl(el):
    return el.tag == qn("w:p") and _style(el) == "Heading11" and _text(el).strip() == "PHỤ LỤC"


def tach_phu_luc(doc, out, new_p):
    """Phụ lục thành tệp riêng (out cùng thư mục, PHU_LUC_TEP.docx); bản chính giữ đề mục PHỤ LỤC với danh sách phụ
    lục và liên kết tới tệp PDF. Gọi sau khi chia trang ngang, ngay trước khi lưu bản chính."""
    from docx.opc.constants import RELATIONSHIP_TYPE as RT
    import docx as _docx
    body = doc.element.body
    pl = next(el for el in body.iterchildren() if _la_pl(el))
    tep = out.with_name(PHU_LUC_TEP + ".docx")
    doc.save(str(tep))
    d2 = _docx.Document(str(tep))
    for el in list(d2.element.body.iterchildren()):
        if _la_pl(el):
            el.addnext(new_p("Noidung", "Tài liệu đi kèm báo cáo đồ án chuyên ngành “Hệ thống quản lý vận hành chung "
                                        "cư tích hợp AI phân loại và điều phối sự cố”."))
            break
        d2.element.body.remove(el)
    xml = d2.element.xml
    for rid, rel in list(d2.part.rels.items()):     # ảnh của phần đã bỏ: gỡ để tệp không nặng như bản chính
        if rel.reltype.endswith(("/image", "/hyperlink")) and f'"{rid}"' not in xml:
            del d2.part.rels[rid]
    d2.save(str(tep))
    muc = [_text(el) for el in pl.itersiblings(qn("w:p")) if _style(el) == "Heading21"]
    ppr = pl.find(qn("w:pPr"))
    for el in ppr.findall(qn("w:pageBreakBefore")):
        ppr.remove(el)
    ppr.append(ppr.makeelement(qn("w:pageBreakBefore"), {qn("w:val"): "0"}))     # chỉ còn vài dòng
    for br in pl.iter(qn("w:br")):
        if br.get(qn("w:type")) == "page":
            br.getparent().remove(br)
    for el in list(pl.itersiblings()):
        if el.tag != qn("w:sectPr"):
            body.remove(el)
    gt = new_p("Noidung", "Phụ lục là tệp riêng đi kèm báo cáo, ")
    rid = doc.part.relate_to(PHU_LUC_TEP + ".pdf", RT.HYPERLINK, is_external=True)
    hl = copy.deepcopy(gt.findall(qn("w:r"))[-1])
    hl.find(qn("w:t")).text = PHU_LUC_TEP + ".pdf"
    rpr = hl.find(qn("w:rPr"))
    if rpr is None:
        rpr = hl.makeelement(qn("w:rPr"), {})
        hl.insert(0, rpr)
    rpr.append(rpr.makeelement(qn("w:u"), {qn("w:val"): "single"}))
    lk = gt.makeelement(qn("w:hyperlink"), {qn("r:id"): rid})
    lk.append(hl)
    gt.append(lk)
    duoi = copy.deepcopy(gt.findall(qn("w:r"))[0])
    duoi.find(qn("w:t")).text = " (bấm vào tên tệp để mở), gồm:"
    gt.append(duoi)
    moc = pl
    for el in [gt] + [new_p("Gachdaudong", "–	" + m) for m in muc]:
        moc.addnext(el)
        moc = el
    return tep, len(muc)


def sap_xep(body, set_text, new_p, new_table, new_figure, img):  # noqa: C901 — một kịch bản tuần tự, đọc từ trên xuống
    b = Bao(body, set_text, new_p, new_table, new_figure, img)
    ch1, ch2, ch3, ch4 = (b.h(f"CHƯƠNG {i}.", "Heading11") for i in (1, 2, 3, 4))
    tltk = b.h("TÀI LIỆU THAM KHẢO", "Heading11")

    # ---------------------------------------------------------------- MỞ ĐẦU
    mo = b.tieu_de(ch1, "MỞ ĐẦU")
    ch1.addprevious(mo)
    h21 = b.h("1.1. ", "Heading21")
    phan = [("1.2.1. ", "Lý do chọn đề tài"), ("1.1.1. ", "Bối cảnh"), ("1.2.2. ", "Mục tiêu"),
            ("1.2.3. ", "Đối tượng và phạm vi"), ("1.2.4. ", "Ý nghĩa khoa học và thực tiễn"), ("1.10. ", "Cấu trúc đồ án")]
    moc = mo
    for so, ten in phan:
        k = b.khoi(b.h(so))
        _set_style(k[0], "Heading21")
        set_text(k[0], ten)
        moc = b.dat_sau(moc, k)
    cau_truc = b.p("Ngoài phần mở đầu, đồ án gồm")
    for el in list(cau_truc.itersiblings(qn("w:p")))[:5]:     # năm gạch đầu dòng gộp vào một đoạn
        body.remove(el)
    set_text(cau_truc, "Ngoài phần mở đầu, kết luận và kiến nghị, phụ lục, đồ án gồm năm chương: phân tích yêu cầu; phân "
                       "tích và thiết kế dữ liệu; phân tích thiết kế hệ thống; xây dựng hệ thống; kiểm thử và triển khai.")
    b.thay("Một khu chung cư thương mại thường do", "Một khu chung cư thương mại thường do một Ban quản lý (BQL) hoặc "
           "đơn vị quản lý vận hành chịu trách nhiệm vận hành, bảo trì hệ thống kỹ thuật chung và hỗ trợ cư dân. Luật Nhà "
           "ở 2023 [2] và quy chế quản lý, sử dụng nhà chung cư ban hành kèm Thông tư 05/2024/TT-BXD [1] xác định trách "
           "nhiệm của đơn vị quản lý vận hành đối với phần sở hữu chung và việc bảo trì. Trong đó, xử lý sự cố kỹ thuật "
           "(điện, nước, thiết bị, thang máy…) phát sinh liên tục và ảnh hưởng trực tiếp đến an toàn, sự hài lòng của cư "
           "dân.")
    b.thay("Đối tượng nghiên cứu:", "Đối tượng nghiên cứu: nghiệp vụ vận hành chung cư của BQL, trọng tâm là quy trình "
           "xử lý sự cố kỹ thuật, và cách đưa mô hình ngôn ngữ vào quy trình nghiệp vụ.")
    for khoa, moi in MO_DAU_GON:
        el = next(p for p in body.iterchildren(qn("w:p")) if khoa in _text(p) and not _la_muc_luc(p))
        t = _text(el)
        set_text(el, ("–	" if t.startswith("–") else "") + moi)     # gạch đầu dòng: dấu tab là phần tử riêng

    # ---------------------------------------------------------------- CHƯƠNG 1. PHÂN TÍCH YÊU CẦU
    set_text(ch1, "CHƯƠNG 1. PHÂN TÍCH YÊU CẦU")
    b.thay("Chương này mô tả đơn vị và vấn đề", "Chương này trình bày bài toán, kết quả khảo sát, quy trình hiện tại "
           "và đề xuất bằng BPMN, sơ đồ ngữ cảnh, quy tắc nghiệp vụ, KPI, yêu cầu và user story.")
    set_text(h21, "1.1. Bài toán nghiệp vụ")
    b.h("1.2. Nhiệm vụ đồ án", "Heading21").getparent().remove(b.h("1.2. Nhiệm vụ đồ án", "Heading21"))
    # Khảo sát: BPMN AS-IS, kết luận khảo sát
    b.thay("Hình 1.1 mô tả quy trình AS-IS", "Hình 1.1 mô tả quy trình AS-IS bằng BPMN: mỗi làn là một bên tham gia, "
           "cổng rẽ nhánh ghi điều kiện. Bất cập của từng bước được phân tích ở mục 1.3.5 (Bảng 1.5).")
    b.thay_chu("Sơ đồ hoạt động quy trình tiếp nhận và xử lý sự cố hiện tại (AS-IS)",
               "Sơ đồ BPMN quy trình tiếp nhận và xử lý sự cố hiện tại (AS-IS)")
    h14 = b.h("1.4. ", "Heading21")
    mau3 = b.h("1.1.2. ")          # đề mục cấp 3 làm mẫu
    b.dat_truoc(h14, [b.tieu_de(mau3, "Kết luận khảo sát"),
                      b.doan("Khảo sát là quan sát và phỏng vấn trực tiếp không ghi âm, đối chiếu hai biểu mẫu (Bảng "
                             "1.2); nhóm chưa phát phiếu khảo sát có số mẫu. Năm nhận định rút ra và hướng giải quyết:")]
                + [b.doan("–\t" + s, "Gachdaudong") for s in INSIGHT])
    # TO-BE: BPMN sự cố, BPMN thu phí
    b.thay("Hình 1.4 là sơ đồ hoạt động của quy trình", "Hình 1.4 là sơ đồ BPMN sau khi có hệ thống: pool Người dùng "
           "chia ba làn, pool Hệ thống chạy tự động; nét đứt là thông điệp giữa hai pool. Chỉ bước phân loại dùng AI, "
           "các bước còn lại theo quy tắc nghiệp vụ. Ba nhánh ra từ cổng “Kết quả kiểm tra?” là ba cách điều phối.")
    b.thay_chu("Sơ đồ hoạt động quy trình tiếp nhận và xử lý sự cố đề xuất (TO-BE)",
               "Sơ đồ BPMN quy trình tiếp nhận và xử lý sự cố đề xuất (TO-BE)")
    tb, sm = _chu_thich(body, "(TO-BE)"), _chu_thich(body, "state machine")
    b.dat_truoc(sm.getprevious(), [tb.getprevious(), tb])
    h15 = b.h("1.5. ", "Heading21")
    so_tp, hinh_tp = b.hinh("Hinh B3 BPMN thu phi thanh toan", "Sơ đồ BPMN quy trình thu phí và thanh toán hoá đơn")
    so_nc, hinh_nc = b.hinh("Hinh 1.9 So do ngu canh", "Sơ đồ ngữ cảnh của hệ thống")
    b.dat_truoc(h15, [b.tieu_de(mau3, "Quy trình thu phí và thanh toán"),
                      b.doan(f"Hình {so_tp} là quy trình thu phí. Hoá đơn tháng do tác vụ nền lập; tiền chuyển ở ngân "
                             "hàng, ngoài hệ thống, nên cư dân phải gửi xác nhận và quản lý đối soát với sao kê trước "
                             "khi duyệt. Khoản không khớp bị từ chối kèm lý do; hoá đơn còn nợ thì cư dân trả tiếp.")]
                + hinh_tp     # mục 1.4 đặt sau hình thu phí để lên cùng trang ngang với Hình 1.5 (KEO_LEN_TRANG_NGANG)
                + [b.tieu_de(h21, "Sơ đồ ngữ cảnh"),
                   b.doan(f"Hình {so_nc} coi cả hệ thống là một tiến trình và chỉ ra dữ liệu trao đổi với từng tác "
                          "nhân ngoài. Ngân hàng không có trên sơ đồ vì hệ thống không kết nối ngân hàng: cư dân "
                          "chuyển khoản rồi tự gửi xác nhận.")] + hinh_nc)
    # User story cuối mục yêu cầu
    h18 = b.h("1.8. ", "Heading21")
    so_us, bang_us = b.bang("User story theo MoSCoW và tiêu chí chấp nhận",
                            ["Mã", "User story", "Ưu tiên", "Tiêu chí chấp nhận", "Use case"], USER_STORY,
                            [8, 36, 9, 33, 14])
    b.dat_truoc(h18, [b.tieu_de(mau3, "User story"),
                      b.doan(f"Bảng {so_us} viết các yêu cầu chính theo góc nhìn người dùng. Mức ưu tiên lấy theo "
                             "yêu cầu chức năng tương ứng ở Bảng 1.11; cột cuối ánh xạ sang use case ở Chương 3.")]
                + bang_us)

    # ---------------------------------------------------------------- CHƯƠNG 2: ví dụ chuẩn hoá
    h25 = b.h("2.5. ", "Heading21")
    so_ch, bang_ch = b.bang("Ví dụ tách bảng hoá đơn để đạt 3NF", ["Bước", "Lược đồ", "Nhận xét"], VI_DU_CHUAN_HOA,
                            [16, 44, 40])
    b.dat_truoc(h25, [b.doan(f"Bảng {so_ch} là một ví dụ cụ thể: nếu ghi hoá đơn như phiếu thu giấy, mỗi dòng phí lặp "
                             "lại thông tin hoá đơn và thông tin dịch vụ. Tách theo phụ thuộc hàm được ba bảng của "
                             "thiết kế.")] + bang_ch)

    # ---------------------------------------------------------------- CHƯƠNG 3. PHÂN TÍCH THIẾT KẾ HỆ THỐNG
    set_text(ch3, "CHƯƠNG 3. PHÂN TÍCH THIẾT KẾ HỆ THỐNG")
    gt3 = ch3.getnext()
    set_text(gt3, "Chương này trình bày use case, sơ đồ lớp, sơ đồ tuần tự theo mô hình MVC, sơ đồ hoạt động "
                  "và kiến trúc hệ thống.")
    k_uc, k_lop, k_ts, k_hd, k_kt = (b.khoi(b.h(s, "Heading21")) for s in ("1.8. ", "3.3. ", "3.4. ", "3.2. ", "3.1. "))
    moc = gt3
    for k in (k_uc, k_lop, k_ts, k_hd, k_kt):
        moc = b.dat_sau(moc, k)
    uc16, lop = _chu_thich(body, "UC16 –"), _chu_thich(body, "Sơ đồ lớp")
    b.dat_truoc(lop.getprevious(), [uc16.getprevious(), uc16])
    b.thay("Hai use case trọng tâm được vẽ chi tiết", "Hai use case trọng tâm của quy trình sự cố được vẽ chi tiết rồi "
           "đặc tả: UC03 và UC16 (Hình 1.7, 1.8; Bảng 1.13, 1.14). Bảng đặc tả ghi điều kiện, các bước và ngoại lệ mà "
           "hình không thể hiện.")
    # Tuần tự theo ba lớp MVC
    b.thay("Ba sơ đồ tuần tự mô tả ba chức năng chính", "Ba sơ đồ tuần tự vẽ theo ba lớp của mô hình MVC: View là "
           "trang người dùng thao tác; Controller nhận yêu cầu từ trang, gọi Model rồi chọn trang trả về; Model giữ dữ "
           "liệu và quy tắc nghiệp vụ (kiểm tra, phân loại, tính hạn, lưu CSDL). Mô hình AI và dịch vụ email là dịch vụ "
           "ngoài, chỉ Model gọi tới. Khung opt chỉ chạy khi điều kiện đúng, khung alt là các nhánh loại trừ nhau; nét "
           "đứt là giá trị trả về.")
    b.thay("Hình 3.5: cư dân gửi yêu cầu", "Hình 3.5: người dùng gửi biểu mẫu, Controller nhờ Model tìm căn người "
           "dùng đang ở; không có hoặc dữ liệu sai thì trả lại trang kèm lỗi. Hợp lệ thì Model phân loại: gọi mô hình "
           "AI khi AI bật, rồi gộp với lựa chọn của người dùng và luật nguy hiểm. Tiếp theo Model tính hạn xử lý, ghi "
           "lịch sử và lưu yêu cầu. Lưu xong mới điều phối (Hình 3.3), nên lỗi điều phối không làm mất yêu cầu.")
    b.thay("Hình 3.6: kỹ thuật viên chỉ tìm được", "Hình 3.6: Model chỉ tìm trong việc được giao cho người đang đăng "
           "nhập; không thấy thì trả về trang không tìm thấy (BR-SC-04). Model kiểm tra bảng chuyển trạng thái và kết "
           "quả xử lý; vi phạm thì báo lỗi, không lưu. Hợp lệ thì lưu kết quả, ảnh và lịch sử trong một giao dịch, "
           "rồi gửi thư kết quả cho người báo.")
    b.thay("Hình 3.7: cư dân đã gửi xác nhận", "Hình 3.7 gồm hai phần của một khoản chuyển khoản. Người dùng gửi xác "
           "nhận: Model kiểm tra hoá đơn thuộc căn mình và số tiền không vượt số còn nợ, rồi lưu thanh toán Chờ xác "
           "nhận. Quản lý đối chiếu sao kê rồi duyệt: Model kiểm tra lại tại lúc duyệt, cộng số đã trả và cập nhật "
           "trạng thái hoá đơn trong một lần lưu. Từ chối thì thanh toán chuyển Thất bại kèm lý do.")
    b.thay_chu("Sơ đồ tuần tự báo sự cố và AI phân loại", "Sơ đồ tuần tự người dùng báo sự cố, AI phân loại")
    b.thay_chu("Sơ đồ tuần tự quản lý duyệt xác nhận chuyển khoản", "Sơ đồ tuần tự thanh toán hoá đơn: gửi xác nhận và duyệt")
    # Kiến trúc: so sánh phương án
    so_ss, bang_ss = b.bang("So sánh phương án công nghệ", ["Vấn đề", "Phương án", "Phương án khác", "Lý do chọn"],
                            SO_SANH, [16, 28, 18, 38])
    b.dat_sau(k_kt[-1], [b.doan(f"Bảng {so_ss} so sánh các phương án đã cân nhắc cho ba thành phần chính.")] + bang_ss)

    # ---------------------------------------------------------------- CHƯƠNG 4, 5
    set_text(ch4, "CHƯƠNG 4. XÂY DỰNG HỆ THỐNG")
    b.thay("Chương này trình bày kết quả xây dựng và kiểm thử từng phân hệ", "Chương này trình bày kết quả xây dựng "
           "từng phân hệ: tài khoản và phân quyền; khu, toà, căn hộ và cư dân; thu phí; sự cố và bảo trì; báo cáo. Mỗi "
           "phân hệ được thử trên trình duyệt với dữ liệu đúng và sai, rồi đối chiếu trong CSDL. Số liệu thời gian đo "
           "trên kịch bản thử của nhóm, không phải tại một ban quản lý thật.")
    ch5 = b.tieu_de(ch4, "CHƯƠNG 5. KIỂM THỬ VÀ TRIỂN KHAI")
    k_kt5 = [b.khoi(b.h(s, "Heading21")) for s in ("4.7. ", "4.8. ", "4.9. ")]
    k_kl = b.khoi(b.h("4.10. ", "Heading21"))
    tong = [("Khu, toà, căn hộ và cư dân", "10", "10", "Bảng 4.3"), ("Thu phí", "13", "13", "Bảng 4.4"),
            ("Ngoại lệ của sự cố", "10", "10", "Bảng 4.6"), ("Kiểm thử tự động (15 nhóm)", "189", "189", "Hồ sơ kiểm thử")]
    so_tc, bang_tc = b.bang("Tổng hợp ca kiểm thử", ["Phạm vi", "Số ca", "Đạt", "Chi tiết"], tong, [40, 15, 15, 30])
    gt5 = b.doan(f"Chương này trình bày kiểm thử toàn hệ thống, đánh giá mô hình AI, mức đáp ứng yêu cầu và cách triển "
                 f"khai. Bảng {so_tc} tổng hợp các ca đã chạy; từng ca (mã, tình huống, dữ liệu, kết quả thực tế, kết "
                 "luận) lưu trong hồ sơ kiểm thử đi kèm báo cáo. Tất cả các ca đều đạt sau khi sửa "
                 "các lỗi ở Bảng 4.7.")
    moc = b.dat_sau(k_kt5[0][0].getprevious(), [ch5, gt5] + bang_tc)
    for k in k_kt5:
        moc = b.dat_sau(moc, k)
    moc = b.dat_sau(moc, [b.tieu_de(h21, "Triển khai")] + [b.doan(s) for s in TRIEN_KHAI])
    b.thay("Các lỗi mức trung bình và thấp", "Các lỗi mức trung bình và thấp, phần lớn ở các phân hệ ngoài sự cố (hoàn "
           "tiền nhiều lần, nhận chỉ số sai kỳ, thêm trùng cư dân…), cũng đã được sửa; danh sách đủ ở hồ sơ kiểm thử.")
    b.thay("Đối chiếu sơ đồ với mã nguồn", "Đối chiếu sơ đồ với mã nguồn tìm thêm bốn lỗi nghiệp vụ, đều đã sửa, ví dụ "
           "mở lại rồi hoàn tất lần nữa thì thu phí sửa chữa hai lần (BR-SC-14); cả bốn đã được sửa và thử lại trên "
           "trình duyệt. Lần rà soát mã ngày 14/12/2026 tìm thêm 10 lỗi, như hoàn hết tiền thì hoá đơn không thu lại, "
           "cũng không huỷ được, hay yêu cầu đang tạm dừng vẫn bị tính quá hạn; mỗi lỗi có một kiểm thử tự động. Ngày "
           "15/12/2026, nhóm thêm tìm kiếm không phân biệt hoa thường và tiêu đề bảo mật chống nhúng trang, tạo mã "
           "VietQR ngay trên máy chủ để mã hiện cả trong PDF. Sau khi sửa, 189 kiểm thử tự động đều đạt trên bộ nhớ và trên PostgreSQL.")
    # ---------------------------------------------------------------- KẾT LUẬN
    k_kl[0].getparent().remove(k_kl[0])
    kl = b.tieu_de(ch4, "KẾT LUẬN VÀ KIẾN NGHỊ")     # 16/12: tên theo hướng dẫn của khoa
    tltk.addprevious(kl)
    b.dat_sau(kl, k_kl[1:])
    b.thay("Đến tuần 7, mọi phân hệ chạy trọn nghiệp vụ", _text(b.p("Đến tuần 7, mọi phân hệ chạy trọn nghiệp vụ"))
           .replace("Đến tuần 7, mọi", "So với mục tiêu ở phần Mở đầu, mọi").replace("Việc tiếp theo:", "Hướng phát triển:"))
    huong = ["Thử với cư dân và nhân viên BQL thật, đo thời gian xử lý trước và sau khi dùng hệ thống.",
             "Đọc sao kê hoặc kết nối cổng thanh toán để đối soát chuyển khoản tự động.",
             "Ứng dụng di động cho kỹ thuật viên, nhận thông báo đẩy thay cho email."]
    for s, el in zip(huong, k_kl[2:]):
        set_text(el, "–\t" + s)
    # ---------------------------------------------------------------- PHỤ LỤC
    pl = b.tieu_de(ch4, "PHỤ LỤC")
    k_mau = b.khoi(next(p for p in body.iterchildren(qn("w:p"))
                        if _style(p) in LEVEL and "Một số biểu mẫu tham khảo" in _text(p)))
    body.remove(k_mau[0])
    b.thay_chu("gọi thẳng URL hoặc API", "gọi thẳng địa chỉ trang hoặc API")
    # viết tắt: nghĩa gọn một dòng, danh mục vừa một trang
    for tbl in body.iter(qn("w:tbl")):
        for tr in tbl.findall(qn("w:tr")):
            tcs = tr.findall(qn("w:tc"))
            if len(tcs) == 2 and _text(tcs[0]).strip() in ("URL", "UTC"):     # chữ dùng chúng đã viết lại
                tbl.remove(tr)
            elif len(tcs) == 2 and _text(tcs[0]).strip() in VIET_TAT:
                set_text(tcs[1].find(qn("w:p")), VIET_TAT[_text(tcs[0]).strip()])
    k19 = b.khoi(b.h("1.9. ", "Heading21"))
    set_text(k19[0], "Phụ lục 1. Phân công và kế hoạch thực hiện")
    cuoi = list(body.iterchildren())[-1]           # sectPr cuối tài liệu
    cuoi.addprevious(pl)
    moc = b.dat_sau(pl, k19)
    moc = b.dat_sau(moc, [b.tieu_de(h21, "Phụ lục 2. Hướng dẫn chạy nhanh và kịch bản demo")]
                    + [b.doan("–\t" + s, "Gachdaudong") for s in HUONG_DAN]
                    + [b.doan(KICH_BAN_DAN, "Noidung")] + [b.doan("–\t" + s, "Gachdaudong") for s in KICH_BAN]
                    + [b.tieu_de(h21, "Phụ lục 3. Từ điển dữ liệu, bản số và phụ thuộc hàm")]
                    + tu_dien_du_lieu.them(b, luoc_do_chu.THU_TU)
                    + [b.tieu_de(h21, "Phụ lục 4. Tài liệu khảo sát"),
                       b.doan("Tài liệu khảo sát gồm ghi chép phỏng vấn trực tiếp (Bảng 1.2 của báo cáo) và hai biểu "
                              "mẫu tham khảo dưới đây.")]
                    + k_mau[1:]
                    + [b.tieu_de(h21, TEN_PL5), b.doan(MO_TA_PL5), b.doan(PL5_LUAT_DAN)]
                    + b.bang(PL5_LUAT_TIEU, PL5_LUAT_COT, PL5_LUAT, [14, 23, 21, 21, 21])[1]
                    + [b.doan(PL5_LUAT_SAU), b.doan(PL5_MA_TRAN_DAN)]
                    + b.bang(PL5_MA_TRAN_TIEU, PL5_MA_TRAN_COT, PL5_MA_TRAN, [15] + [9] * 9)[1]
                    + [b.doan(PL5_LOI_DAN)] + [b.doan("–\t" + x, "Gachdaudong") for x in PL5_LOI]
                    + [b.doan(PL5_NGUY_HIEM)])
    # ---------------------------------------------------------------- tên use case mới
    for cu, moi in [("UC16 – Cập nhật tiến độ xử lý", "UC16 – Xử lý sự cố được giao"),
                    ("UC16 Cập nhật tiến độ xử lý", "UC16 Xử lý sự cố được giao"),
                    ("UC20 Xử lý thanh toán", "UC20 Đối soát thanh toán"),
                    # ảnh Chương 4 chụp lại trên giao diện mới ngày 15/12 (chup_man_hinh.py)
                    ("Bảng điều khiển của quản lý ngày 25/11/2026", "Bảng điều khiển của quản lý ngày 15/12/2026"),
                    ("Báo cáo công nợ phân tuổi ngày 25/11/2026", "Báo cáo công nợ phân tuổi ngày 15/12/2026"),
                    ("Báo cáo này trình bày kết quả đến tuần 7 và sẽ được hoàn thiện dần theo lộ trình của học phần.",
                     "Báo cáo này trình bày kết quả của đồ án.")]:
        b.thay_chu(cu, moi)
    for tbl in body.iter(qn("w:tbl")):        # viết tắt chỉ còn ở phần đã chuyển đi / đã bỏ
        for tr in tbl.findall(qn("w:tr")):
            tc = tr.find(qn("w:tc"))
            if tc is not None and _text(tc).strip() in ("GVHD", "MVP"):
                tbl.remove(tr)
    b.thay("Hình 1.8: kỹ thuật viên", "Hình 1.8: mục tiêu của kỹ thuật viên là xử lý xong việc được giao. Kỹ thuật "
           "viên luôn xem việc được giao và báo kết quả xử lý, có thể đính kèm ảnh nghiệm thu; báo hoãn chỉ xảy ra khi "
           "phải chờ vật tư hoặc hẹn lịch. Bắt đầu, tạm dừng, tiếp tục là bước chuyển trạng thái trong luồng của đặc "
           "tả, không phải use case riêng.")
    # đề mục bị đổi tên thành chữ (không còn số): tham chiếu cũ trỏ về phần mới
    ve = {"1.1.1": "phần Mở đầu", "1.2": "phần Mở đầu", "1.2.1": "phần Mở đầu", "1.2.2": "phần Mở đầu",
          "1.2.3": "phần Mở đầu", "1.2.4": "phần Mở đầu", "1.10": "phần Mở đầu", "1.9": "Phụ lục 1",
          "4.10": "phần Kết luận", "1.3.6": "Phụ lục 4"}
    return danh_so(body, set_text, ve)


# ====================================================================== đánh số lại
def danh_so(body, set_text, ve):
    """Đề mục theo vị trí trong chương; bảng, hình theo chương chứa nó (PHỤ LỤC: PL); sửa mọi tham chiếu."""
    muc, bang, hinh, dem_bh = dict(ve), {}, {}, {}
    ch, dem, ten_ch = 0, [0, 0], None
    for p in body.iterchildren(qn("w:p")):
        st, t = _style(p), _text(p)
        if st == "Heading11":
            m = re.match(r"CHƯƠNG \d+\. (.*)", t)
            if m:
                ch += 1
                set_text(p, f"CHƯƠNG {ch}. {m.group(1)}")
                ten_ch = str(ch)
            else:
                ten_ch = "PL" if t == "PHỤ LỤC" else None
            dem = [0, 0]
        elif st in ("Heading21", "Heading31") and ten_ch and ten_ch.isdigit():
            cu = re.match(r"^(\d+(?:\.\d+)*)\.\s", t)
            if st == "Heading21":
                dem = [dem[0] + 1, 0]
                moi = f"{ten_ch}.{dem[0]}"
            else:
                dem[1] += 1
                moi = f"{ten_ch}.{dem[0]}.{dem[1]}"
            set_text(p, f"{moi}. {SO.sub('', t)}")
            if cu:
                muc[cu.group(1)] = moi
        elif st in ("ChuthichBang", "ChuthichHinh") and ten_ch:
            m = re.match(r"(Bảng|Hình) (\d+\.\d+)\. ", t)
            if m:
                k = (m.group(1), ten_ch)
                dem_bh[k] = dem_bh.get(k, 0) + 1
                (bang if m.group(1) == "Bảng" else hinh)[m.group(2)] = f"{ten_ch}.{dem_bh[k]}"
    treo = set()

    def doi_bh(m):
        d = bang if m.group(1) == "Bảng" else hinh
        out = []
        for s in re.split(r"(, | và |–)", m.group(2)):
            if re.fullmatch(r"\d+\.\d+", s) and s not in d:
                treo.add(m.group(1) + " " + s)
            out.append(d.get(s, s) if re.fullmatch(r"\d+\.\d+", s) else s)
        return m.group(1) + " " + "".join(out)

    def doi_muc(m):
        s = m.group(2)
        if s not in muc:
            treo.add("mục " + s)
            return m.group(0)
        v = muc[s]
        if not v[0].isdigit():
            return v[0].upper() + v[1:] if m.group(1) == "Mục" else v
        return m.group(1) + " " + v

    pat_bh = re.compile(r"(Bảng|Hình) (\d+\.\d+(?:(?:, | và |–)\d+\.\d+)*)(?![\d.]\d)")
    pat_muc = re.compile(r"([Mm]ục) (\d+\.\d+(?:\.\d+)?)(?!\d)")
    for p in body.iter(qn("w:p")):
        st = _style(p)
        if _la_muc_luc(p) or st in LEVEL or "TOC" in st.upper():
            continue
        t = _text(p)
        n = pat_muc.sub(doi_muc, pat_bh.sub(doi_bh, t))
        if n != t:
            set_text(p, n)
    print(f"cấu trúc mẫu: {len(muc)} đề mục, {len(bang)} bảng, {len(hinh)} hình; tham chiếu treo: {sorted(treo) or 'không'}")
    return treo
