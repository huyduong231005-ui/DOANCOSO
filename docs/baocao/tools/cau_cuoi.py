"""Lượt viết gọn cuối (01/12/2026): mỗi đoạn vào thẳng nội dung. Chạy sau bo_sung_tuan8, số bảng, hình, tài liệu ở đây là số cuối cùng.
Khoá là phần đầu của đoạn cũ (phải khớp đúng một đoạn), giá trị là đoạn mới."""

VIET_LAI = {
    # ------------------------------------------------------------ Chương 1
    "Chương này mô tả đơn vị và vấn đề":
        "Chương này mô tả đơn vị và vấn đề cần giải quyết, quy trình xử lý sự cố hiện tại và đề xuất, quy tắc nghiệp vụ, chỉ số đánh giá, yêu cầu và use case.",
    "Về kỹ thuật, mô tả sự cố do cư dân":
        "Mô tả sự cố của cư dân thường ngắn, viết tắt, không dấu và gộp nhiều ý nên khó phân loại bằng từ khoá. Đề tài dùng mô hình mở Qwen3-4B [12], tinh chỉnh bằng QLoRA [5], dựa trên LoRA [7], "
        "trên bộ mô tả sự cố do nhóm xây dựng. Mô hình trả về loại sự cố, mức ưu tiên, dấu hiệu nguy hiểm, câu hỏi lại và nhóm xử lý theo khuôn JSON; mô hình chạy trên máy của Ban quản lý "
        "bằng Ollama [10] nên mô tả của cư dân không gửi ra ngoài. Phần dữ liệu dựa trên mô hình quan hệ của Codd [4] và lý thuyết chuẩn hoá của Elmasri và Navathe [6]; đặc tả yêu cầu theo "
        "Wiegers và Beatty [13]; sơ đồ vẽ theo UML [9].",
    "Với vài trăm căn hộ, mỗi ngày BQL":
        "Với vài trăm căn hộ, yêu cầu đến BQL mỗi ngày qua sổ, điện thoại và tin nhắn. BQL khó biết yêu cầu nào quá hạn, thợ nào quá tải, cư dân có hài lòng không. Sự cố nguy hiểm như chập "
        "điện, rò gas nếu xếp chung với việc nhỏ có thể gây thiệt hại về người và tài sản. Vì vậy cần một hệ thống ghi nhận tập trung, xếp ưu tiên và giao việc theo quy tắc, đo được kết quả xử lý.",
    "Về khoa học, đề tài minh hoạ":
        "Về khoa học, đề tài đưa mô hình ngôn ngữ vào quy trình nghiệp vụ theo nguyên tắc AI đề xuất, quy tắc quyết định: đầu ra phải đúng khuôn JSON, được kiểm tra nhãn và chỉ được nâng mức "
        "ưu tiên. Về thực tiễn, BQL có một nguồn dữ liệu chung về căn hộ, cư dân, thu phí và sự cố để đo chất lượng phục vụ. Lợi ích về thời gian xử lý chỉ khẳng định khi có số đo vận hành thật.",
    "Để xác định các trường thông tin cần thu":
        "Nhóm đối chiếu hai biểu mẫu đang dùng trong thực tế (nguồn số 3 ở Bảng 1.2) để xác định thông tin cần thu khi cư dân báo sự cố. Hình 1.2 là mẫu “Đơn xin sửa chữa căn hộ” của Ban quản "
        "lý khu chung cư Pruksa, dùng để báo lỗi kỹ thuật trong căn. Hình 1.3 là mẫu “Đơn xin sửa chữa nhà” phổ biến, dùng để xin phép sửa chữa, cải tạo. Tên đơn vị trên mẫu không phải đơn vị "
        "mô phỏng của đề tài.",
    "Mẫu của Ban quản lý Pruksa chỉ thu":
        "Mẫu của Pruksa chỉ có họ tên, số điện thoại, chủ sở hữu, lô, thời gian nhận bàn giao và các dòng trống để ghi lỗi. Mẫu không có loại sự cố, mức ưu tiên, ảnh, người xử lý hay xác nhận "
        "kết quả, tương ứng các bất cập P1, P2 và P4 ở mục 1.3.5.",
    "Mẫu đơn xin sửa chữa nhà thiên về":
        "Mẫu đơn xin sửa chữa nhà phục vụ việc cấp phép: khai nhân thân, địa chỉ, hạng mục, diện tích, thời gian, kinh phí và cam kết, không dùng để báo và theo dõi sự cố.",
    "Điểm thiết kế quan trọng là tách vai trò":
        "Mô hình AI chỉ phân loại. Việc chọn thợ, gửi email và tính hạn SLA do mã nguồn thực hiện theo dữ liệu trong CSDL, nên đổi nhân sự hoặc thời hạn SLA chỉ cần sửa dữ liệu, không phải "
        "huấn luyện lại mô hình. Mô tả mơ hồ hoặc loại việc không có thợ chuyên trách (thang máy, an ninh, côn trùng…) thì hệ thống không tự giao; quản lý nhận thư kèm nhóm xử lý gợi ý và quyết định.",
    "Mọi chuyển trạng thái khác (ví dụ":
        "Các chuyển trạng thái khác đều bị từ chối, ví dụ từ Đã đóng về Đang xử lý, hoặc KTV thao tác trên việc không giao cho mình. Bảng này được cài đặt trong một lớp xử lý quy trình; mọi màn "
        "hình và bộ điều phối tự động đều đi qua lớp đó.",
    "Nhóm gồm hai sinh viên. Bảng 1.15":
        "Nhóm gồm hai sinh viên, phân công ở Bảng 1.15. Sản phẩm của mỗi người được người còn lại rà soát; cả hai đều phải giải thích được nghiệp vụ, ERD/3NF và luồng AI.",
    "Công cụ và môi trường: ASP.NET":
        "Công cụ: ASP.NET Core MVC trên .NET 10 [8], Entity Framework Core với PostgreSQL [11], ASP.NET Core Identity, Ollama chạy Qwen3-4B tinh chỉnh (huấn luyện bằng Unsloth trên Kaggle), "
        "Visual Studio Code, Git/GitHub, Microsoft Word.",
    "–Chương 1 – Tổng quan": "–\tChương 1: bối cảnh, vấn đề, AS-IS/TO-BE, quy tắc nghiệp vụ, KPI, yêu cầu và use case.",
    "–Chương 2 – Phân tích": "–\tChương 2: thực thể, ERD, lược đồ quan hệ, chuẩn hoá và ràng buộc toàn vẹn.",
    "–Chương 3 – Thiết kế": "–\tChương 3: kiến trúc, sơ đồ hoạt động, sơ đồ lớp và sơ đồ tuần tự.",
    "–Chương 4 – Xây dựng": "–\tChương 4: kết quả xây dựng, kiểm thử và đánh giá AI.",
    "–Chương 5 – Kết luận": "–\tChương 5: kết luận và kiến nghị (chưa có trong báo cáo này).",
    # ------------------------------------------------------------ Chương 2
    "NguoiDung và CuTru trả lời hai câu hỏi":
        "NguoiDung lưu thông tin của từng người (họ tên, email, điện thoại, tài khoản), mỗi người một dòng, kể cả thợ và quản lý không ở căn nào. CuTru lưu mỗi lần ở: người nào, căn nào, từ ngày "
        "nào đến ngày nào, là chủ hộ, người thuê hay thành viên. Một người có thể ở nhiều căn hoặc chuyển đi rồi quay lại, một căn có nhiều người, nên NguoiDung 1 – n CuTru và CanHo 1 – n CuTru. "
        "Hai bảng chỉ chung khoá NguoiDungId.",
    "Nếu gộp CuTru vào NguoiDung thì":
        "Gộp hai bảng thì người có hai căn phải ghi họ tên, email hai lần, tài khoản của thợ có cột rỗng, chuyển căn thì mất lần ở cũ. Bỏ CuTru thì không biết ai được báo sự cố cho căn nào "
        "(BR-SC-01). VaiTro không thay được CuTru: vai trò cho biết tài khoản được làm gì, cư trú cho biết làm trên căn nào. CSDL thử có 748 dòng cư trú nhưng mới 4 tài khoản cư dân kích hoạt và "
        "có vai trò; 7 tài khoản nhân viên có vai trò mà không cư trú.",
    "Ba bảng LoaiDichVu, DangKyDichVu":
        "LoaiDichVu, DangKyDichVu và ChiSoDichVu không trùng lặp vì khoá khác nhau: dịch vụ; căn và dịch vụ; căn, dịch vụ và kỳ. Không có LoaiDichVu thì tên, đơn giá lặp lại ở mọi căn; không có "
        "DangKyDichVu thì không biết căn gửi mấy xe; không có ChiSoDichVu thì không biết lượng điện, nước từng tháng. Mỗi dịch vụ của căn chỉ nằm ở một trong hai bảng sau (LB16); CSDL thử không "
        "có cặp căn – dịch vụ nào chung.",
    # ------------------------------------------------------------ Chương 3
    "Chương này trình bày bộ mô hình thiết kế":
        "Chương này trình bày kiến trúc, sơ đồ hoạt động, sơ đồ lớp và sơ đồ tuần tự của hệ thống; use case đã có ở mục 1.8. Mục 3.5 đối chiếu các mô hình với nhau.",
    "Hình 3.1 là sơ đồ triển khai.":
        "Hình 3.1 là sơ đồ triển khai gồm máy người dùng, máy chủ ứng dụng, máy chủ cơ sở dữ liệu và máy chủ AI. Ứng dụng web chia ba tầng trong một tiến trình; mô hình AI chạy trên máy có GPU "
        "riêng, gọi qua HTTP, nên ứng dụng vẫn chạy khi máy AI tắt. Bảng 3.1 nêu công nghệ và trách nhiệm của từng thành phần.",
    "–AI là thành phần có thể vắng mặt":
        "–	AI có thể vắng mặt: để trống địa chỉ máy chủ là tắt AI; AI lỗi, quá thời gian chờ hoặc trả sai định dạng thì yêu cầu vẫn được lưu (BR-SC-10).",
    "–Mọi thay đổi trạng thái đi qua một lớp":
        "–	Mọi thay đổi trạng thái đi qua một lớp xử lý duy nhất.",
    "–Email được gửi sau khi đã đọc xong":
        "–	Email gửi sau khi lưu; gửi lỗi không làm hỏng yêu cầu đã lưu.",
    "–Phân quyền theo vùng: vùng cư dân":
        "–	Phân quyền theo vùng: cư dân, kỹ thuật viên, quản lý – quản trị (BR-SC-04).",
    "Hình 3.2 chi tiết hoá phần tự động hoá":
        "Hình 3.2 chi tiết hoá phần tự động của quy trình TO-BE (Hình 1.4) từ lúc cư dân gửi đến lúc lưu yêu cầu. AI tắt hoặc trả kết quả hỏng thì giữ lựa chọn của cư dân; "
        "nếu AI đang bật mà lỗi, quản trị viên nhận thư báo sau khi yêu cầu đã lưu. Hình 3.3 là phần điều phối sau khi lưu: rò gas hoặc người mắc kẹt thì không giao thợ mà báo quản lý điều người ngay; "
        "mô tả mơ hồ thì hỏi lại cư dân; sự cố Khẩn cấp đã giao thợ thì thư gửi cả thợ và quản lý.",
    "Các mô hình được đối chiếu chéo":
        "Hai use case trọng tâm (Bảng 1.13, 1.14) khớp từng bước với sơ đồ tuần tự (Hình 3.5, 3.6) và sơ đồ hoạt động. Mỗi lớp nghiệp vụ ứng với một bảng, mỗi liên kết ứng với một khoá ngoại hoặc "
        "bảng trung gian, mỗi quy tắc nghiệp vụ có ràng buộc hoặc bước kiểm tra (Bảng 1.8). ERD, lược đồ quan hệ và sơ đồ lớp được đối chiếu tự động với cơ sở dữ liệu.",
    # ------------------------------------------------------------ Chương 4
    "Chương này trình bày phần xây dựng và kiểm thử":
        "Chương này trình bày kết quả xây dựng và kiểm thử từng phân hệ: tài khoản và phân quyền; khu, toà, căn hộ và cư dân; thu phí; sự cố và bảo trì; báo cáo. Mỗi phân hệ được thử trên trình "
        "duyệt với dữ liệu đúng và sai, rồi đối chiếu trong CSDL. Mục 4.8 đánh giá mô hình AI, mục 4.9 đối chiếu từng yêu cầu với kết quả thử; đánh giá với người dùng thuộc tuần 9. Số liệu thời "
        "gian đo trên kịch bản thử của nhóm, không phải tại một ban quản lý thật.",
    "Phân quyền được kiểm tra ở máy chủ theo hai lớp":
        "Phân quyền được kiểm tra ở máy chủ theo hai lớp. Vai trò quyết định người dùng vào khu quản trị, khu kỹ thuật viên hay cổng cư dân. Trong khu quản trị, mỗi phân hệ tra bảng VaiTro_Quyen: "
        "trang xem cần quyền xem, thao tác ghi cần quyền thao tác. Cấp hoặc thu quyền là thêm, xoá một dòng VaiTro_Quyen ở trang Vai trò và quyền. Bảng 4.2 liệt kê quyền của từng phân hệ và các "
        "quyền Quản lý BQL được cấp.",
    "Để kiểm tra phân quyền, nhóm viết script":
        "Nhóm dùng script mở 75 trang của khu quản trị, cổng cư dân và trang kỹ thuật viên bằng năm phiên (khách, quản trị, quản lý, cư dân, kỹ thuật viên) cùng 8 trang công khai. Không trang nào "
        "lỗi máy chủ (mã 500) hay phản hồi quá 1,5 giây. Khách bị chuyển về trang đăng nhập; cư dân, kỹ thuật viên vào khu quản trị và quản lý mở trang sửa tài khoản, phân quyền đều nhận mã 403. "
        "Mở hoá đơn, yêu cầu của căn khác hay việc của người khác nhận mã 404, để không lộ dữ liệu đó có tồn tại.",
    "Hạn xử lý của mỗi yêu cầu bằng":
        "Hạn xử lý bằng thời điểm báo cộng thời hạn hoàn tất của mức ưu tiên, dời thêm đúng thời gian tạm dừng. Bảng điều khiển hiển thị số yêu cầu đang mở và đã quá hạn; danh sách sự cố có bộ lọc "
        "quá hạn. Cứ 15 phút, tiến trình nền gửi một thư tổng hợp các yêu cầu mới quá hạn cho quản lý BQL (không có quản lý thì gửi quản trị viên) và ghi một dòng LichSuYeuCau, nên mỗi yêu cầu chỉ "
        "nhắc một lần. Ngày 18/11/2026, lượt quét đầu gửi một thư liệt kê 4 yêu cầu tháng 10, lượt sau không gửi lại. Cùng lượt quét, yêu cầu Đã xử lý quá 3 ngày không phản hồi được hệ thống đóng "
        "(BR-SC-15); ngày 29/11, một yêu cầu tháng 10 trên bản sao CSDL được đóng kèm dòng lịch sử do hệ thống ghi.",
    "Kiểm thử ngày 18/11/2026: lặp 10 lần":
        "Nhóm thử 10 lần, mỗi lần cho thợ bấm Bắt đầu xử lý và cư dân bấm Huỷ cùng lúc trên một yêu cầu đã giao. Cả 10 lần chỉ một thao tác thành công (5 lần thợ, 5 lần cư dân), không có lỗi máy "
        "chủ. Ở 7 lần hai lệnh chồng nhau, khoá lạc quan báo người sau “Yêu cầu vừa được người khác cập nhật”; 3 lần còn lại lệnh sau bị quy tắc chuyển trạng thái chặn. Lịch sử mỗi yêu cầu chỉ có "
        "một dòng của thao tác thành công.",
    "Ngày 06/11/2026 nhóm kiểm thử toàn bộ":
        "Nhóm kiểm thử toàn hệ thống ngày 06/11/2026 theo các phân hệ ở mục 4.2–4.6, kể cả gửi thẳng yêu cầu lên máy chủ bỏ qua kiểm tra phía trình duyệt. Kết quả có 9 lỗi mức cao (Bảng 4.8), 8 lỗi "
        "mức trung bình và 7 lỗi mức thấp, trong đó 1 lỗi sau đó được xác định không phải lỗi (địa chỉ của toà, mục 2.4). Phần lớn lỗi ở phân quyền, tài khoản và thu phí.",
    "Tuần 5: đăng nhập, phân quyền bốn nhóm":
        "Đến tuần 7, mọi phân hệ chạy trọn nghiệp vụ trên CSDL của nhóm, kể cả sự cố khi không có AI: đăng nhập và phân quyền theo VaiTro_Quyen; khu, toà, căn hộ và cư dân; thu phí; sự cố từ lúc "
        "báo đến nghiệm thu; báo cáo theo khoảng thời gian. Ràng buộc và ngoại lệ được chặn ở máy chủ, số trên báo cáo khớp SQL, 157 kiểm thử tự động đều đạt. Mô hình AI đã được đánh giá (mục "
        "4.8), từng yêu cầu đã được đối chiếu (mục 4.9). Việc tiếp theo:",
    "4.10. Kết quả tuần 5–7": "4.10. Kết quả đạt được và việc tiếp theo",
}


def ap_dung(tim, set_text):
    for dau, moi in VIET_LAI.items():
        set_text(tim(dau), moi)
