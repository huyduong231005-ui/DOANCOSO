"""Dựng Hướng dẫn sử dụng (Word) từ ảnh do chup_huong_dan.py chụp.

    python huong_dan_su_dung.py <tệp .docx>        rồi chạy cap_nhat_word.ps1 -Docx <tệp> để có mục lục và PDF

Chữ trong ngoặc kép “…” là nhãn trên màn hình. Trước khi dựng, từng nhãn được dò trong giao diện (*.cshtml, nhãn tiếng Việt,
chữ chụp từ trang thật); nhãn nào không có thật thì dừng, để tài liệu không chỉ tới nút không tồn tại.

Từ 26/12/2026 bản Word trong bộ nộp được sửa trực tiếp (nhiều câu không có ở đây): đừng dựng đè, chỉ dùng lại các hàm ghép ảnh
và do_nhan để kiểm nhãn.
"""
import html
import json
import re
import sys
import tempfile
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt
from PIL import Image

import docx_helpers as h

GOC = Path(__file__).resolve().parents[3]
ANH = GOC / "docs/demo/_tam/huong_dan"
TAM = Path(tempfile.mkdtemp())


def dien_thoai(*ten: str, cao: int = 800) -> Path:
    """Ghép các ảnh điện thoại nằm cạnh nhau, có viền mảnh để thấy mép màn hình."""
    ims = [Image.open(ANH / f"{t}.png").convert("RGB") for t in ten]
    ims = [i.crop((0, 0, i.width, min(i.height, cao * 2))) for i in ims]
    khe, vien = 70, 3
    w, hh = ims[0].width + 2 * vien, ims[0].height + 2 * vien
    ra = Image.new("RGB", (len(ims) * w + (len(ims) - 1) * khe, hh), "white")
    for k, i in enumerate(ims):
        o = Image.new("RGB", (w, hh), "#9aa3ad")
        o.paste(i, (vien, vien))
        ra.paste(o, (k * (w + khe), 0))
    f = TAM / ("_".join(ten) + ".png")
    ra.save(f)
    return f


def may_tinh(ten: str, cao: int = 760) -> Path:
    i = Image.open(ANH / f"{ten}.png").convert("RGB")
    i = i.crop((0, 0, i.width, int(cao * 1.5)))
    o = Image.new("RGB", (i.width + 4, i.height + 4), "#9aa3ad")
    o.paste(i, (2, 2))
    f = TAM / f"{ten}.png"
    o.save(f)
    return f


def bia(doc) -> None:
    def dong(chu: str, co: int, truoc: int = 0, dam: bool = False) -> None:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(truoc), Pt(6)
        r = p.add_run(chu)
        r.font.name, r.font.size, r.bold = h.FONT, Pt(co), dam

    dong("ĐỒ ÁN CHUYÊN NGÀNH", 16, 110, True)
    dong("HƯỚNG DẪN SỬ DỤNG", 26, 60, True)
    dong("Hệ thống quản lý vận hành chung cư tích hợp AI phân loại và điều phối sự cố", 14, 12)
    dong("Phần mềm Luxe Haven", 14, 6)
    dong("Giảng viên hướng dẫn: ThS. Phan Đức Trí", 13, 110)
    dong("Sinh viên thực hiện: Dương Gia Huy – 2380600791, Lý Như Anh – 2380600056", 13)
    dong("Lớp: 23DTHE1", 13)
    dong("TP. Hồ Chí Minh, 2026", 13, 110)


def phan_1(r) -> None:
    r.h1("Phần 1. Bắt đầu sử dụng", 1)
    r.h2("1.1. Phần mềm dùng cho ai")
    r.p("Luxe Haven là phần mềm chạy trên trình duyệt, giúp Ban quản lý chung cư và cư dân làm việc với nhau về căn hộ, phí dịch vụ và sự cố. "
        "Mọi người dùng chung một trang đăng nhập. Sau khi đăng nhập, phần mềm tự mở khu vực dành cho vai trò của tài khoản.")
    r.table("Vai trò và công việc chính", ["Vai trò", "Công việc chính", "Đọc phần"], [
        ["Cư dân", "Xem và thanh toán hoá đơn, báo sự cố, theo dõi và nghiệm thu việc sửa chữa", "2"],
        ["Kỹ thuật viên", "Nhận việc được giao, cập nhật tiến độ, ghi kết quả sửa chữa", "3"],
        ["Quản lý", "Quản lý căn hộ, cư dân, chỉ số, hoá đơn, công nợ, sự cố và xem báo cáo", "4"],
        ["Quản trị viên", "Làm được mọi việc của quản lý, thêm phần tài khoản và phân quyền", "4 và 5"],
    ], [3, 10.5, 2.5], align_cols={2})
    r.p("Phần mềm chưa có ứng dụng riêng trên điện thoại. Cư dân và kỹ thuật viên mở bằng trình duyệt của điện thoại, giao diện tự đổi theo màn hình nhỏ. "
        "Ban quản lý nên dùng máy tính vì các bảng số liệu có nhiều cột.")

    r.h2("1.2. Đăng nhập và đăng xuất")
    r.p("Mở địa chỉ do Ban quản lý cung cấp. Khi chạy thử trên máy cá nhân, địa chỉ là http://localhost:5073. Các bước đăng nhập như sau:")
    r.numbered(["Bấm “Đăng nhập”, nhập email và mật khẩu.",
                "Đánh dấu “Ghi nhớ đăng nhập trên máy này” nếu là máy của riêng bạn. Không đánh dấu trên máy dùng chung.",
                "Bấm “Đăng nhập”."])
    r.figure(may_tinh("dang-nhap"), "Trang đăng nhập dùng chung cho mọi vai trò", 14)
    r.p("Nếu nhập sai mật khẩu năm lần liên tiếp, tài khoản bị khoá trong năm phút. Để đăng xuất, bấm vào tên tài khoản ở cuối thanh bên trái rồi chọn “Đăng xuất”. "
        "Trên điện thoại, bấm biểu tượng ở góc trên bên trái để mở thanh bên.")

    r.h2("1.3. Kích hoạt tài khoản cư dân")
    r.p("Cư dân không tự đăng ký được. Khi ghi nhận bạn vào ở, Ban quản lý nhập email của bạn và hệ thống gửi một thư mời. Bạn kích hoạt tài khoản như sau:")
    r.numbered(["Mở thư mời và bấm vào liên kết trong thư. Liên kết có hiệu lực 14 ngày.",
                "Ở trang “Tạo tài khoản cư dân”, kiểm tra họ tên, số điện thoại. Email đã được điền sẵn và không sửa được.",
                "Đặt mật khẩu có ít nhất 6 ký tự, trong đó có chữ thường và chữ số, rồi nhập lại lần nữa.",
                "Bấm “Tạo tài khoản”. Phần mềm đăng nhập luôn và mở trang chính của cư dân."])
    r.p("Nếu email đã có tài khoản từ trước, bạn chỉ cần bấm liên kết trong thư để xác nhận căn hộ mới, sau đó đăng nhập như bình thường. "
        "Nếu liên kết hết hạn, hãy nhờ Ban quản lý gửi lại thư mời.")

    r.h2("1.4. Quên mật khẩu")
    r.numbered(["Ở trang đăng nhập, bấm “Quên mật khẩu?”.",
                "Nhập email đăng nhập rồi bấm “Gửi liên kết đặt lại”.",
                "Mở thư vừa nhận, kiểm tra cả mục thư rác, rồi bấm vào liên kết trong thư.",
                "Nhập mật khẩu mới hai lần và bấm “Cập nhật mật khẩu”."])
    r.p("Vì lý do bảo mật, trang luôn hiện cùng một thông báo, dù email có tồn tại trong hệ thống hay không.")

    r.h2("1.5. Các thao tác dùng chung")
    r.bullets(["Thanh bên trái chứa các mục chính. Số màu cam cạnh tên mục là số việc đang chờ bạn xử lý.",
               "Trên điện thoại, các mục chính nằm ở cuối màn hình.",
               "Các trang danh sách có hàng ô lọc ở phía trên bảng. Chọn điều kiện rồi bấm “Lọc”. Bấm “Xoá lọc” khi không tìm thấy kết quả.",
               "Thao tác quan trọng như huỷ hoá đơn hoặc ghi nhận chuyển đi luôn hỏi lại trước khi thực hiện.",
               "Sau mỗi thao tác, một thông báo ngắn hiện ở góc màn hình cho biết đã lưu hay bị từ chối và lý do."])
    r.p(f"Ban quản lý có thể tìm nhanh bằng cách nhấn Ctrl + K rồi gõ mã căn, số hoá đơn, mã sự cố hoặc tên người. {r.next_fig()} là kết quả khi gõ mã căn A-12.05.")
    r.figure(may_tinh("chung-tim-nhanh", 590), "Tìm nhanh bằng Ctrl + K", 14)


def phan_2(r) -> None:
    r.h1("Phần 2. Hướng dẫn cho cư dân", 2)
    r.h2("2.1. Trang chính và hoá đơn")
    r.p("Trang chính cho biết số tiền cần thanh toán, phí quản lý hằng tháng, số sự cố đang xử lý và những người đang ở cùng căn. "
        "Mục “Hoá đơn” liệt kê mọi hoá đơn của căn, kèm hạn và số tiền còn lại. Bấm vào số hoá đơn để xem từng khoản phí, hoặc bấm “Tải PDF” để lưu lại.")
    r.figure(dien_thoai("cd-trang-chinh", "cd-hoa-don-ds"), "Trang chính (trái) và danh sách hoá đơn (phải)", 13)

    r.h2("2.2. Thanh toán hoá đơn")
    r.p("Cư dân chuyển khoản cho Ban quản lý rồi gửi thông tin để được xác nhận. Phần mềm không tự trừ tiền trong tài khoản ngân hàng của bạn.")
    r.numbered(["Mở hoá đơn cần trả, kéo tới phần “Quét VietQR”.",
                "Mở ứng dụng ngân hàng và quét mã. Số tiền và nội dung chuyển khoản đã được điền sẵn. Nếu đang xem trên chính điện thoại đó, bấm “Lưu ảnh QR” rồi chọn ảnh trong ứng dụng ngân hàng.",
                "Sau khi chuyển khoản, quay lại phần “Gửi thông tin thanh toán”. Kiểm tra số tiền, nhập mã giao dịch nếu có.",
                "Bấm “Gửi xác nhận”. Khoản thanh toán chuyển sang “Chờ xác nhận”."])
    r.figure(dien_thoai("cd-hoa-don-qr", "cd-hoa-don-gui"), "Mã VietQR của hoá đơn (trái) và phần gửi thông tin thanh toán (phải)", 13)
    r.p("Khi Ban quản lý duyệt, hoá đơn chuyển sang “Đã thanh toán”, hoặc “Trả một phần” nếu bạn trả chưa đủ. Nếu bị từ chối, lý do hiện ngay dưới khoản thanh toán đó. "
        "Bạn có thể trả nhiều lần, nhưng tổng các khoản đang chờ không được vượt quá số còn nợ.")
    r.p("Hệ thống gửi thư nhắc đại diện của căn trước hạn ba ngày. Nếu hoá đơn quá hạn, thư nhắc được gửi vào ngày đầu tiên và sau đó mỗi tuần một lần. "
        "Hết số ngày ân hạn của toà nhà mà chưa trả, hoá đơn bị cộng phí trễ một lần.")

    r.h2("2.3. Báo sự cố")
    r.numbered(["Bấm “Báo sự cố” ở trang chính.",
                "Chọn nơi xảy ra là trong căn hoặc khu vực chung của toà. Với khu vực chung, ghi rõ vị trí, ví dụ hành lang tầng 12.",
                "Nhập tiêu đề và mô tả. Nên ghi rõ hỏng cái gì, ở phòng nào và từ lúc nào.",
                "Chọn loại sự cố và mức ưu tiên. Nếu không chắc loại nào, cứ để “Khác”, hệ thống sẽ tự phân loại từ phần mô tả.",
                "Thêm ảnh hiện trạng nếu có. Mỗi ảnh không quá 10 MB. Nút chọn tệp hiện theo ngôn ngữ của trình duyệt.",
                "Bấm “Gửi yêu cầu”."])
    r.p("Yêu cầu được lưu ngay khi gửi. AI đọc phần mô tả, xác định loại sự cố rồi giao cho kỹ thuật viên phù hợp. Bạn có thể rời trang trong lúc chờ. "
        "Nếu AI tạm ngừng, yêu cầu vẫn được xử lý theo loại bạn đã chọn.")
    r.figure(dien_thoai("cd-bao-2", "cd-da-giao"), "Nhập yêu cầu (trái) và yêu cầu đã được giao thợ (phải)", 13)
    r.p("Nếu mô tả có dấu hiệu nguy hiểm như mùi gas, cháy, rò điện hoặc kẹt thang máy, hệ thống tự nâng lên mức “Khẩn cấp” và hiện việc nên làm ngay. "
        "Khi có nguy hiểm cho người, hãy gọi 114 hoặc 115 trước, không chờ phản hồi trên phần mềm.")
    r.p("Nếu mô tả quá chung chung, hệ thống hỏi lại một câu. Trả lời trong ô “Thông tin bổ sung” rồi bấm “Gửi bổ sung” để yêu cầu được phân loại lại.")
    r.figure(dien_thoai("cd-khan-cap", "cd-hoi-lai", cao=700), "Hướng dẫn an toàn khi có mùi gas (trái) và câu hỏi bổ sung (phải)", 13)

    r.h2("2.4. Theo dõi, huỷ và nghiệm thu")
    r.p("Mục “Sự cố” liệt kê các yêu cầu của căn. Trang chi tiết cho biết người phụ trách, thời điểm dự kiến xong và từng bước tiến độ. "
        "Bạn chỉ huỷ được yêu cầu khi kỹ thuật viên chưa bắt đầu, bằng nút “Huỷ yêu cầu” ở cuối trang.")
    r.p("Khi kỹ thuật viên báo xong, bạn nhận được thư và trang chi tiết hiện câu hỏi “Sự cố đã được xử lý xong chưa?”. Lúc này có hai lựa chọn:")
    r.bullets(["Nếu đã ổn, chọn số sao, viết nhận xét nếu muốn, rồi bấm “Xác nhận đã xong”.",
               "Nếu vẫn còn lỗi, bấm “Chưa khắc phục được? Báo lại cho ban quản lý”, ghi rõ còn lỗi gì, rồi bấm “Mở lại yêu cầu”."])
    r.p("Sau ba ngày không có phản hồi, yêu cầu tự đóng.")
    r.figure(dien_thoai("cd-xac-nhan", "cd-da-giao-2", cao=735), "Phần nghiệm thu (trái) và tiến độ của yêu cầu (phải)", 11)

    r.h2("2.5. Điện nước và hồ sơ")
    r.p("Mục “Điện nước” cho xem chỉ số cũ, chỉ số mới và lượng tiêu thụ từng kỳ. Nếu thấy chỉ số sai, hãy báo Ban quản lý trước khi thanh toán. "
        "Ở mục “Hồ sơ”, bạn sửa được họ tên và số điện thoại rồi bấm “Lưu”. Muốn đổi email, hãy liên hệ Ban quản lý.")
    r.figure(dien_thoai("cd-dien-nuoc", "cd-ho-so", cao=510), "Chỉ số điện nước (trái) và hồ sơ cá nhân (phải)", 10.5)


def phan_3(r) -> None:
    r.h1("Phần 3. Hướng dẫn cho kỹ thuật viên", 3)
    r.h2("3.1. Nhận việc")
    r.p("Khi được giao việc, bạn nhận một thư và yêu cầu hiện ở mục “Việc đang làm”. Mỗi thẻ ghi mức ưu tiên, nơi xảy ra và hạn hoàn tất. "
        "Bấm vào thẻ để xem mô tả, ảnh và số điện thoại liên hệ. Khi tới nơi, bấm “Bắt đầu xử lý” để cư dân và quản lý biết việc đã được bắt đầu.")
    r.figure(dien_thoai("tho-viec", "tho-nhan", cao=720), "Danh sách việc (trái) và chi tiết một việc (phải)", 13)
    r.h2("3.2. Tạm dừng và tiếp tục")
    r.p("Nếu phải chờ vật tư hoặc cư dân hẹn lại, nhập lý do rồi bấm “Tạm dừng”. Thời gian tạm dừng không tính vào hạn hoàn tất. Khi làm tiếp, bấm “Tiếp tục xử lý”. "
        "Yêu cầu khẩn cấp không tạm dừng được, bạn cần báo quản lý nếu gặp trở ngại.")
    r.h2("3.3. Ghi kết quả và báo hoàn tất")
    r.numbered(["Ở phần “Ghi kết quả và hoàn tất”, ghi nguyên nhân và cách xử lý. Đây là phần bắt buộc.",
                "Thêm ảnh nghiệm thu nếu có.",
                "Bấm “Báo hoàn tất”. Yêu cầu chuyển sang “Đã xử lý” và cư dân được mời nghiệm thu."])
    r.p("Việc đã báo xong nằm ở mục “Đã xong”. Nếu cư dân báo chưa khắc phục được, yêu cầu quay lại mục “Việc đang làm”.")
    r.figure(dien_thoai("tho-dang-lam", "tho-ket-qua"), "Yêu cầu đang xử lý (trái) và phần ghi kết quả (phải)", 13)


def phan_4(r) -> None:
    r.h1("Phần 4. Hướng dẫn cho Ban quản lý", 4)
    r.h2("4.1. Bảng điều khiển")
    r.p("Trang đầu tiên cho biết tỉ lệ căn có người ở, tiền đã thu trong tháng, công nợ và số sự cố đang mở. Phía dưới là biểu đồ tiền thu, sự cố cần xử lý và công nợ theo toà. "
        "Bấm vào từng ô để mở trang chi tiết tương ứng.")
    r.figure(may_tinh("ql-tong-quan"), "Bảng điều khiển của Ban quản lý", 15.5)

    r.h2("4.2. Khu, toà nhà và căn hộ")
    r.p("Dữ liệu được khai báo theo thứ tự khu, toà nhà, căn hộ.")
    r.numbered(["Vào “Khu & toà nhà”, bấm “Thêm khu”, nhập tên và địa chỉ rồi bấm “Lưu”.",
                "Mở khu vừa tạo, bấm “Thêm toà”. Nhập mã toà, số tầng, ngày chốt kỳ, số ngày ân hạn và phần trăm phí trễ.",
                "Ở phần “Tạo sẵn căn hộ”, nhập số căn mỗi tầng và diện tích mặc định để phần mềm tạo căn cho mọi tầng.",
                "Bấm “Thêm toà”. Sau đó mở từng căn để sửa diện tích, số phòng ngủ nếu khác mặc định."])
    r.p("Trang của mỗi toà vẽ sơ đồ theo tầng, mỗi ô là một căn và màu ô thể hiện tình trạng. Chấm đỏ là căn nợ quá hạn. Bấm vào ô để xem nhanh cư dân, hoá đơn và sự cố của căn. "
        "Khu còn toà, toà còn căn, hoặc căn đã có cư dân hay hoá đơn thì không xoá được.")
    r.figure(may_tinh("ql-toa"), "Sơ đồ căn hộ của một toà", 15.5)

    r.h2("4.3. Cư dân")
    r.p("Cư dân được thêm từ trang chi tiết của căn hộ. Mục “Cư dân” ở thanh bên dùng để tra cứu người đang ở trong tất cả các toà.")
    r.numbered(["Mở căn hộ, bấm “Thêm cư dân” trong phần “Cư dân”.",
                "Nhập họ tên, vai trò, số điện thoại, email và ngày vào ở. Cần có email thì hệ thống mới gửi được thư mời tạo tài khoản.",
                "Đánh dấu “Đặt làm người đại diện căn” nếu người này nhận hoá đơn và thư nhắc. Người đầu tiên của căn tự động là đại diện.",
                "Bấm “Lưu cư dân”."])
    r.figure(may_tinh("ql-them-cu-dan"), "Thêm cư dân vào căn hộ", 15.5)
    r.p("Trong danh sách cư dân của căn, biểu tượng ngôi sao dùng để đặt người đại diện, biểu tượng mũi tên dùng để ghi nhận chuyển đi. "
        "Với người chưa nhận lời mời, biểu tượng lá thư dùng để gửi lại thư mời. "
        "Khi đại diện chuyển đi, một người còn ở trong căn được chọn thay. Dịch vụ dùng hằng tháng như gửi xe được khai báo ở phần “Phí cố định hằng tháng”, bằng nút “Đăng ký dịch vụ”.")

    r.h2("4.4. Ghi chỉ số điện nước")
    r.numbered(["Vào “Chỉ số điện / nước”, bấm “Ghi chỉ số theo toà”.",
                "Chọn toà, loại đồng hồ và kỳ, rồi bấm “Mở bảng”.",
                "Nhập chỉ số mới của từng căn. Lượng tiêu thụ được tính ngay. Ô để trống được bỏ qua, có thể nhập tiếp sau.",
                "Bấm “Lưu chỉ số”."])
    r.p("Chỉ số đã lên hoá đơn bị khoá, không sửa được. Vì vậy nên ghi xong chỉ số trước ngày chốt kỳ. Đơn giá các dịch vụ được sửa ở “Loại tiện ích”.")
    r.figure(may_tinh("ql-ghi-chi-so"), "Ghi chỉ số nước cho cả toà", 15.5)

    r.h2("4.5. Hoá đơn hằng tháng và hoá đơn phát sinh")
    r.p("Đến ngày chốt kỳ, hệ thống tự phát hành hoá đơn tháng cho các căn đã bàn giao. Hoá đơn gồm phí quản lý theo diện tích, tiền điện nước theo chỉ số và các dịch vụ căn đã đăng ký. "
        "Hạn thanh toán là bảy ngày sau ngày lập. Khi cần phát hành sớm hoặc bổ sung, mở trang của toà, chọn kỳ rồi bấm “Phát hành phí tháng”. "
        "Căn đã có hoá đơn của kỳ đó được bỏ qua nên không bị tính hai lần.")
    r.p("Khoản thu ngoài phí tháng được lập ở “Hoá đơn & công nợ”:")
    r.numbered(["Bấm “Tạo hoá đơn phát sinh”.",
                "Chọn căn hộ, kỳ, hạn thanh toán và nhập tiêu đề.",
                "Nhập các khoản. Bấm “Thêm dòng” nếu có nhiều khoản.",
                "Bấm “Tạo và phát hành”. Cư dân thấy hoá đơn ngay."])
    r.figure(may_tinh("ql-phat-sinh"), "Tạo hoá đơn phát sinh", 14.5)

    r.h2("4.6. Thu tiền và công nợ")
    r.p("Khi cư dân gửi thông tin chuyển khoản, khoản đó nằm ở thẻ “Chờ duyệt”. Đối chiếu mã giao dịch và số tiền với sao kê ngân hàng, rồi bấm “Duyệt”. "
        "Nếu không khớp, bấm “Từ chối” và ghi lý do để cư dân biết.")
    r.figure(may_tinh("ql-cho-duyet", 380), "Các khoản thanh toán đang chờ duyệt", 15.5)
    r.p("Các thao tác khác nằm trong trang chi tiết hoá đơn:")
    r.bullets(["Thu tiền mặt hoặc chuyển khoản trực tiếp: nhập số tiền, chọn phương thức rồi bấm “Ghi nhận thanh toán”. Không nhập được số lớn hơn số còn nợ.",
               "Sửa khoản phí: bấm “Sửa các dòng”. Tổng mới không được nhỏ hơn số đã thu.",
               "Hoàn tiền: nhập số tiền ở khoản đã duyệt rồi bấm “Hoàn tiền”. Công nợ của hoá đơn tăng lại đúng số đã hoàn.",
               "Huỷ hoá đơn: bấm “Huỷ hoá đơn”. Hoá đơn đã thu tiền phải hoàn tiền trước. Hoá đơn đã huỷ không khôi phục được."])
    r.figure(may_tinh("ql-hoa-don"), "Chi tiết hoá đơn và phần ghi nhận thanh toán", 15.5)
    r.p("Thẻ “Còn nợ” liệt kê mọi hoá đơn chưa trả đủ. Hệ thống tự chuyển hoá đơn sang “Quá hạn” khi qua hạn và tự cộng phí trễ theo quy định của toà.")

    r.h2("4.7. Xử lý sự cố")
    r.p("Trang “Sự cố & bảo trì” xếp các yêu cầu cùng hạn xử lý. Hàng nút phía trên giúp mở nhanh các yêu cầu quá hạn, mới gửi hoặc khẩn cấp.")
    r.figure(may_tinh("ql-su-co-ds"), "Danh sách sự cố", 15.5)
    r.p("Phần lớn yêu cầu được AI phân loại và giao thợ tự động. Quản lý cần xử lý khi yêu cầu còn ở trạng thái “Mới gửi”. "
        "Riêng mùi gas và kẹt thang máy luôn được chuyển cho quản lý, vì phải gọi thêm đơn vị khác. Hệ thống gửi thư ngay khi có sự cố khẩn cấp hoặc không tìm được thợ phù hợp.")
    r.numbered(["Mở yêu cầu, đọc mô tả và gọi cho người báo nếu cần.",
                "Ở phần “Phân công”, chọn người rồi bấm “Giao việc”. Muốn đổi người thì chọn lại và bấm “Giao lại”.",
                "Nếu loại hoặc mức ưu tiên chưa đúng, sửa ở phần “Phân loại lại” rồi bấm “Lưu phân loại”. Hạn xử lý được tính lại theo mức mới. Muốn hạ mức ưu tiên, bạn phải ghi lý do và đánh dấu “Đã kiểm tra thực tế, đồng ý hạ mức ưu tiên”.",
                "Nếu yêu cầu không thuộc trách nhiệm của Ban quản lý, ghi lý do rồi bấm “Từ chối”. Cư dân nhận được thư kèm lý do."])
    r.figure(may_tinh("ql-phan-cong"), "Phân công và phân loại lại một yêu cầu", 15.5)
    r.p("Khi thợ báo xong, quản lý có thể bấm “Đóng yêu cầu” hoặc “Mở lại”. Nếu lỗi thuộc phần riêng của căn, nhập chi phí ở phần “Thu phí sửa chữa” rồi bấm “Lập hoá đơn cho căn”. "
        "Với sự cố cư dân báo qua điện thoại, bấm “Tạo yêu cầu” ở trang danh sách để nhập thay.")
    r.table("Thời hạn theo mức ưu tiên", ["Mức ưu tiên", "Tiếp nhận trong", "Hoàn tất trong"], [
        ["Khẩn cấp", "15 phút", "2 giờ"], ["Cao", "30 phút", "8 giờ"], ["Trung bình", "2 giờ", "24 giờ"], ["Thấp", "12 giờ", "3 ngày"],
    ], [5, 5, 5], align_cols={1, 2})

    r.h2("4.8. Điều phối và bảo trì chủ động")
    r.p("Trang “Điều phối kỹ thuật viên” quyết định ai được giao việc tự động. Với mỗi người, bạn đặt ca làm, toà ưu tiên và số việc tối đa. "
        "Khi thợ nghỉ, chọn “Tạm ngừng nhận việc tự động” rồi bấm “Lưu cấu hình”.")
    r.p("Thẻ “Bảo trì chủ động” so sánh số sự cố của bảy ngày gần đây với bảy ngày trước đó và chỉ ra tầng nào có sự cố lặp lại. "
        "Chọn ngày rồi bấm “Lên lịch” để đặt lịch kiểm tra. Sau khi kiểm tra, ghi kết quả và bấm “Hoàn tất”.")
    r.figure(may_tinh("ql-chu-dong", 640), "Trang bảo trì chủ động", 12)
    r.p("Thẻ “Duyệt phản hồi” dành cho việc cải thiện AI. Quản lý xem lại kết quả phân loại, sửa nếu sai và che thông tin cá nhân trước khi duyệt làm mẫu huấn luyện. "
        "Thẻ “Đánh giá AI” chỉ để xem độ chính xác đã đo.")

    r.h2("4.9. Báo cáo")
    r.p("Mục “Báo cáo” có bốn thẻ:")
    r.bullets(["“Tình trạng căn” cho biết số căn đang ở, cho thuê, trống và chưa bàn giao của từng toà.",
               "“Tài chính” so sánh số đã phát hành với số đã thu và liệt kê các căn nợ nhiều nhất.",
               "“Tuổi nợ” chia công nợ theo số ngày trễ để biết khoản nào cần nhắc trước.",
               "“Sự cố” cho biết tỉ lệ hoàn tất đúng hạn, theo khoảng ngày và toà nhà được chọn."])
    r.figure(may_tinh("ql-bc-can", 500), "Báo cáo tình trạng căn hộ theo toà", 12)


def phan_5(r) -> None:
    r.h1("Phần 5. Hướng dẫn cho quản trị viên", 5)
    r.h2("5.1. Tài khoản")
    r.p("Mục “Tài khoản & phân quyền” liệt kê mọi tài khoản. Tìm theo tên, email hoặc số điện thoại, rồi bấm vào một dòng để sửa.")
    r.figure(may_tinh("qt-tai-khoan"), "Danh sách tài khoản", 15.5)
    r.bullets(["Để đổi vai trò, đánh dấu vai trò cần có rồi bấm “Lưu thay đổi”. Kỹ thuật viên cần đúng vai trò nghề, ví dụ “Thợ điện”, thì mới được giao việc tự động.",
               "Để khoá tài khoản, bấm biểu tượng ổ khoá ở cuối dòng. Người bị khoá không đăng nhập được và không được giao việc mới.",
               "Bạn không tự khoá tài khoản hoặc tự bỏ vai trò quản trị của mình được."])
    r.p("Phiên bản này chưa có màn hình tạo mới tài khoản nhân viên. Quản trị viên chỉ gán được vai trò cho tài khoản đã có trong danh sách.")
    r.h2("5.2. Vai trò và quyền")
    r.p("Thẻ “Vai trò & quyền” là bảng đánh dấu, mỗi dòng là một quyền và mỗi cột là một vai trò. Đánh dấu hoặc bỏ dấu rồi bấm “Lưu”. "
        "Người dùng không có quyền thì không thấy mục tương ứng trên thanh bên và không mở được trang đó.")
    r.figure(may_tinh("qt-quyen"), "Bảng phân quyền theo vai trò", 15.5)
    r.h2("5.3. Nhật ký hệ thống")
    r.p("Mục “Nhật ký hệ thống” ghi lại ai đã thêm, sửa, xoá dữ liệu và vào lúc nào. Lọc theo đối tượng, hành động, tài khoản hoặc khoảng ngày. "
        "Bấm vào một dòng để so sánh giá trị cũ với giá trị mới. Quản lý cũng xem được trang này.")


def phan_6(r) -> None:
    r.h1("Phần 6. Tra cứu nhanh", 6)
    r.h2("6.1. Ý nghĩa các trạng thái")
    r.table("Trạng thái của yêu cầu sự cố", ["Trạng thái", "Ý nghĩa", "Việc tiếp theo"], [
        ["Mới gửi", "Đã lưu, chưa có người phụ trách", "Quản lý giao việc nếu hệ thống chưa giao"],
        ["Đã tiếp nhận", "Đã có người phụ trách", "Kỹ thuật viên bắt đầu xử lý"],
        ["Đang xử lý", "Kỹ thuật viên đang làm", "Ghi kết quả khi xong"],
        ["Tạm dừng", "Đang chờ vật tư hoặc chờ hẹn", "Tiếp tục khi đủ điều kiện"],
        ["Đã xử lý", "Kỹ thuật viên đã báo xong", "Cư dân nghiệm thu trong ba ngày"],
        ["Đã đóng", "Đã nghiệm thu hoặc hết ba ngày chờ", "Cần sửa tiếp thì báo yêu cầu mới"],
        ["Từ chối", "Quản lý không nhận, có ghi lý do", "Đọc lý do, báo lại nếu cần"],
        ["Đã huỷ", "Cư dân hoặc quản lý đã huỷ", "Không còn thao tác"],
    ], [3, 6.2, 6.8])
    r.table("Trạng thái của hoá đơn", ["Trạng thái", "Ý nghĩa"], [
        ["Đã phát hành", "Cư dân đã xem được, chưa trả"],
        ["Trả một phần", "Đã thu một phần, còn nợ"],
        ["Đã thanh toán", "Đã thu đủ"],
        ["Quá hạn", "Qua hạn mà chưa trả đủ"],
        ["Đã huỷ", "Không còn hiệu lực, không tính vào công nợ"],
    ], [4, 12])
    r.h2("6.2. Lỗi thường gặp")
    r.table("Lỗi thường gặp và cách xử lý", ["Tình huống", "Cách xử lý"], [
        ["Không đăng nhập được dù đúng email", "Chờ năm phút nếu đã nhập sai nhiều lần. Nếu vẫn không được, dùng “Quên mật khẩu?” hoặc liên hệ Ban quản lý."],
        ["Không nhận được thư", "Kiểm tra mục thư rác. Với thư mời, quản lý bấm biểu tượng lá thư cạnh tên cư dân ở trang căn hộ để gửi lại. Nếu email đã nhập sai, ghi nhận chuyển đi rồi thêm lại với email đúng."],
        ["Trang báo “Tài khoản chưa được gắn với căn hộ nào”", "Báo Ban quản lý thêm bạn vào căn bằng đúng email đang đăng nhập, rồi bấm liên kết trong thư mời."],
        ["Gửi xác nhận thanh toán bị từ chối", "Tổng các khoản đang chờ đã vượt số còn nợ. Chờ Ban quản lý duyệt khoản trước."],
        ["Báo “Bạn không có quyền truy cập trang này”", "Tài khoản chưa được cấp quyền. Liên hệ quản trị viên."],
        ["Báo dữ liệu vừa được người khác cập nhật", "Tải lại trang để xem dữ liệu mới, rồi thao tác lại. Lần thao tác trước chưa được lưu."],
        ["Không sửa được chỉ số điện nước", "Chỉ số đã lên hoá đơn. Sửa khoản tiền ở trang hoá đơn thay cho sửa chỉ số."],
        ["Yêu cầu sự cố chưa được giao cho ai", "Không có thợ đúng nghề đang trong ca, hoặc mô tả chưa rõ. Quản lý giao trực tiếp ở phần “Phân công”."],
        ["Không có mã QR trên hoá đơn", "Ban quản lý chưa khai báo tài khoản ngân hàng trong cấu hình của phần mềm."],
    ], [5.5, 10.5])
    r.p("Cách cài đặt và khởi động phần mềm nằm trong tệp README của mã nguồn. Tài khoản dùng thử được liệt kê ở Bảng 4.1 của báo cáo.")


# ---------------------------------------------------------------- dò nhãn
def _chuan(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(s)).strip().lower()


def giao_dien() -> str:
    """Chữ của giao diện: trang Razor đã bỏ thẻ, nhãn tiếng Việt trong mã, chữ chụp được từ trang thật."""
    khoi = []
    for f in (GOC / "t").rglob("*.cshtml"):
        if not {"bin", "obj"} & set(f.parts):
            s = f.read_text(encoding="utf-8-sig")
            khoi += [s, re.sub(r"<[^>]+>", " ", s)]
    khoi.append((GOC / "t/Infrastructure/Localization/VietnameseLabels.cs").read_text(encoding="utf-8-sig"))
    khoi += json.loads((ANH / "chu.json").read_text(encoding="utf-8")).values()
    return _chuan("\n".join(khoi))


def do_nhan(doc) -> list[str]:
    chu = "\n".join([p.text for p in doc.paragraphs] + [c.text for t in doc.tables for d in t.rows for c in d.cells])
    nhan = sorted(set(re.findall("“([^”]+)”", chu)))
    kho = giao_dien()
    print(f"nhãn trong tài liệu: {len(nhan)}")
    return [n for n in nhan if _chuan(n) not in kho]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    doc = Document()
    h.setup_styles(doc)
    for st in doc.styles.element.iter(qn("w:rFonts")):      # phông của chủ đề Word lấn át Times New Roman ở tiêu đề, mục lục
        for k in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
            st.attrib.pop(qn(f"w:{k}"), None)
    h.page_setup(doc.sections[0])
    bia(doc)
    h.new_section(doc)
    r = h.Report(doc)
    t = r.plain_title("MỤC LỤC")
    t.paragraph_format.page_break_before = False
    r.field(r'TOC \o "1-2" \h \z \u')
    for phan in (phan_1, phan_2, phan_3, phan_4, phan_5, phan_6):
        phan(r)
    h.footer_page_field(doc.sections[1])
    for p in doc.paragraphs:      # ảnh và đoạn trống sau bảng không cần giãn dòng
        if not p.text.strip() and p.style.name == "Noi dung":
            p.paragraph_format.line_spacing = 1.0
    sai = do_nhan(doc)
    if sai:
        print("Nhãn không có trên giao diện:", *sai, sep="\n  ")
        return 1
    doc.core_properties.title, doc.core_properties.author = "Hướng dẫn sử dụng Luxe Haven", "Dương Gia Huy, Lý Như Anh"
    doc.save(sys.argv[1])
    print("đã dựng", sys.argv[1])
    return 0


if __name__ == "__main__":
    sys.exit(main())
