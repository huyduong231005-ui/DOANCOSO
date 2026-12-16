"""Viết lại câu văn cho tự nhiên (09/12/2026), học từ báo cáo Nhóm 6 cùng GVHD và báo cáo sinh viên công khai.

Quy tắc áp dụng (giữ nguyên số liệu, tham chiếu, ngôi "nhóm", không dài thêm vô ích):
1. Không mở câu bằng "Hình x.y:" hay bằng mã (P7, UC08…): dùng "Ở Hình…", "Theo Hình…", "Hai bất cập P7 và P8…".
2. Câu đầy đủ chủ – vị; câu dẫn trước danh sách viết thành câu ("… gồm bốn quyết định sau:").
3. Tách chuỗi dấu chấm phẩy và vế "X thì Y" cụt thành câu có từ nối: Nếu/Khi…, Vì vậy, Do đó, Bên cạnh đó, Tuy nhiên.
4. Ngoặc đơn chỉ để chú thích ngắn hoặc tham chiếu; ghi chú dài đưa vào câu.
5. Mở chương bằng câu nối với chương trước; kết luận tách rõ kết quả, hạn chế, hướng phát triển.
Chạy sau dong_bo_ten (câu nguồn là chữ đã thống nhất tên tác nhân), cùng cơ chế ra_van.ap.
"""

SUA = [
    # Mở đầu
    ("Với vài trăm căn hộ, yêu cầu đến BQL mỗi ngày qua sổ, điện thoại và tin nhắn. BQL khó biết",
     "Một khu vài trăm căn hộ mỗi ngày gửi yêu cầu đến BQL qua sổ, điện thoại và tin nhắn, nên BQL khó biết"),
    ("Vì vậy cần một hệ thống ghi nhận tập trung,", "Vì vậy, nhóm xây dựng hệ thống ghi nhận tập trung,"),
    ("tại TP. Hồ Chí Minh: 5 toà, 538 căn ở hai khu; đội kỹ thuật gồm thợ điện",
     "tại TP. Hồ Chí Minh, gồm 5 toà với 538 căn ở hai khu. Đội kỹ thuật có thợ điện"),
    ("nhôm kính, các việc khác do bộ phận", "nhôm kính; các việc khác do bộ phận"),
    ("Quy mô này là giả định, được nạp sẵn làm dữ liệu thử.", "Quy mô này là giả định và được nạp sẵn làm dữ liệu thử."),
    ("Mục tiêu tổng quát: xây dựng hệ thống", "Mục tiêu tổng quát của đề tài là xây dựng hệ thống"),
    ("cung cấp báo cáo cho quản lý. Mục tiêu cụ thể:", "cung cấp báo cáo cho quản lý. Các mục tiêu cụ thể gồm:"),
    ("Phạm vi được chốt theo ba mức, từng chức năng liệt kê ở Bảng 1.11:",
     "Phạm vi chia thành ba mức, từng chức năng liệt kê ở Bảng 1.11:"),
    ("theo nguyên tắc AI đề xuất, quy tắc quyết định: đầu ra phải đúng khuôn JSON,",
     "theo nguyên tắc “AI đề xuất, quy tắc quyết định”: đầu ra phải đúng khuôn JSON,"),
    ("Lợi ích về thời gian xử lý chỉ khẳng định khi", "Lợi ích về thời gian xử lý chỉ khẳng định được khi"),
    # Chương 1
    ("nhóm xác định đề tài bằng sáu câu hỏi nghiệp vụ (Bảng 1.1).", "nhóm làm rõ đề tài bằng sáu câu hỏi nghiệp vụ ở Bảng 1.1."),
    ("theo khuôn JSON; mô hình chạy trên máy của Ban quản lý bằng Ollama [10] nên",
     "theo khuôn JSON. Mô hình chạy trên máy của Ban quản lý bằng Ollama [10], nên"),
    ("bằng BPMN: mỗi làn là một bên tham gia, cổng rẽ nhánh ghi điều kiện.",
     "bằng BPMN, trong đó mỗi làn là một bên tham gia, mỗi cổng rẽ nhánh ghi điều kiện."),
    ("P7, P8 là bất cập của nghiệp vụ thu phí, mô tả theo giả định (nguồn số 5 ở Bảng 1.2) vì nhóm chưa khảo sát thu phí "
     "tại đơn vị thực tế. Quy trình được khảo sát",
     "Hai bất cập P7, P8 thuộc nghiệp vụ thu phí, được mô tả theo giả định (nguồn số 5 ở Bảng 1.2) vì nhóm chưa khảo sát "
     "thu phí tại đơn vị thực tế. Quy trình được khảo sát"),
    ("Khảo sát là quan sát và phỏng vấn trực tiếp không ghi âm, đối chiếu hai biểu mẫu (Bảng 1.2). "
     "Năm nhận định rút ra và hướng giải quyết:",
     "Khảo sát gồm quan sát và phỏng vấn trực tiếp (không ghi âm), đối chiếu với hai biểu mẫu (Bảng 1.2). Từ đó, nhóm "
     "rút ra năm nhận định và hướng giải quyết:"),
    ("(P1): cần biểu mẫu", "(P1), vì vậy cần biểu mẫu"),
    ("(P2): cần quy tắc", "(P2), nên cần quy tắc"),
    ("(P3): cần giao", "(P3), nên cần giao"),
    ("(P5): cần trạng thái", "(P5), nên cần trạng thái"),
    ("(P6–P8): cần lưu lịch sử trạng thái, hoá đơn và thanh toán để báo cáo KPI, công nợ tính thẳng từ dữ liệu.",
     "(P6–P8), nên cần lưu lịch sử trạng thái, hoá đơn và thanh toán để KPI và công nợ được tính thẳng từ dữ liệu."),
    ("Hình 1.2 là sơ đồ BPMN sau khi có hệ thống: pool Tác nhân chia ba làn, pool Hệ thống chạy tự động; nét đứt",
     "Hình 1.2 là sơ đồ BPMN khi đã có hệ thống. Pool Tác nhân chia ba làn, pool Hệ thống chạy tự động, nét đứt"),
    ("do mã nguồn thực hiện theo dữ liệu trong CSDL,", "do ứng dụng thực hiện theo dữ liệu trong CSDL,"),
    ("Mô tả mơ hồ hoặc loại việc không có thợ chuyên trách (thang máy, an ninh, côn trùng…) thì hệ thống không tự giao; "
     "quản lý nhận thư kèm nhóm xử lý gợi ý và quyết định.",
     "Với mô tả mơ hồ hoặc loại việc không có thợ chuyên trách (thang máy, an ninh, côn trùng…), hệ thống không tự giao "
     "mà gửi thư cho quản lý kèm nhóm xử lý gợi ý để quyết định."),
    ("Bảng 1.6 đối chiếu từng bước của quy trình hiện tại và quy trình đề xuất.",
     "Bảng 1.6 đối chiếu từng bước của quy trình hiện tại với quy trình đề xuất."),
    ("HT: hệ thống); điều kiện của từng chuyển trạng thái", "HT: hệ thống), còn điều kiện của từng chuyển trạng thái"),
    ("Hoàn tiền làm số đã trả giảm: hoá đơn lùi về", "Khi hoàn tiền, số đã trả giảm nên hoá đơn lùi về"),
    ("Quá hạn mà còn nợ thì tác vụ nền chuyển sang", "Nếu quá hạn mà còn nợ, tác vụ nền chuyển sang"),
    ("Hình 1.4 là quy trình thu phí. Hoá đơn tháng do tác vụ nền lập; tiền chuyển ở ngân hàng, ngoài hệ thống, nên người "
     "dùng phải gửi xác nhận",
     "Hình 1.4 là quy trình thu phí. Hoá đơn tháng do tác vụ nền lập. Vì tiền chuyển ở ngân hàng, ngoài hệ thống, người "
     "dùng phải gửi xác nhận"),
    ("không kết nối ngân hàng: người dùng chuyển khoản", "không kết nối ngân hàng; người dùng chuyển khoản"),
    ("Cột cơ chế cho biết quy tắc được đảm bảo ở CSDL hay ở tầng ứng dụng; các mã RB,",
     "Cột cơ chế cho biết quy tắc được bảo đảm ở CSDL hay ở tầng ứng dụng. Các mã RB,"),
    ("dùng trong BR-SC-07; quản trị viên chỉnh được trong bảng MucUuTien",
     "dùng trong BR-SC-07. Quản trị viên chỉnh được thời hạn này trong bảng MucUuTien"),
    ("KPI được định nghĩa ngay từ giai đoạn phân tích để", "Nhóm định nghĩa KPI ngay từ giai đoạn phân tích để"),
    ("Mục tiêu định lượng dự kiến (giả định): ≥ 90% yêu cầu hoàn tất đúng hạn, 100% sự cố khẩn cấp được phản hồi trong "
     "15 phút, CSAT ≥ 4,0.",
     "Mục tiêu định lượng dự kiến (giả định) là ≥ 90% yêu cầu hoàn tất đúng hạn, 100% sự cố khẩn cấp được phản hồi "
     "trong 15 phút và CSAT ≥ 4,0."),
    ("Phạm vi được quản lý bằng phương pháp MoSCoW: Must-have là chức năng bắt buộc để quy trình chạy trọn; Should-have "
     "là chức năng quan trọng làm sau phần lõi; Could-have là mở rộng; Won't-have là chưa làm trong kỳ đồ án.",
     "Nhóm quản lý phạm vi bằng phương pháp MoSCoW: Must-have là chức năng bắt buộc để quy trình chạy trọn, Should-have "
     "là chức năng quan trọng làm sau phần lõi, Could-have là mở rộng, còn Won't-have là chưa làm trong kỳ đồ án."),
    # Chương 2
    ("Chương này trình bày phần dữ liệu của hệ thống: thực thể, ERD, lược đồ quan hệ, chuẩn hoá và ràng buộc toàn vẹn.",
     "Từ quy trình và yêu cầu ở Chương 1, chương này thiết kế phần dữ liệu của hệ thống, gồm thực thể, ERD, lược đồ "
     "quan hệ, chuẩn hoá và ràng buộc toàn vẹn."),
    ("Hai bảng chỉ chung khoá NguoiDungId.", "Hai bảng chỉ dùng chung khoá NguoiDungId."),
    ("Gộp hai bảng thì người có hai căn phải ghi họ tên, email hai lần, tài khoản của thợ có cột rỗng, chuyển căn thì mất "
     "lần ở cũ. Bỏ CuTru thì không biết ai",
     "Nếu gộp hai bảng, người có hai căn phải ghi họ tên, email hai lần, tài khoản của thợ có cột rỗng, và khi chuyển căn "
     "thì mất lần ở cũ. Nếu bỏ CuTru, hệ thống không biết ai"),
    ("VaiTro không thay được CuTru: vai trò cho biết tài khoản được làm gì, cư trú cho biết làm trên căn nào.",
     "VaiTro cũng không thay được CuTru, vì vai trò cho biết tài khoản được làm gì, còn cư trú cho biết làm trên căn nào."),
    ("mới 4 tài khoản cư dân kích hoạt và có vai trò; 7 tài khoản", "mới có 4 tài khoản cư dân đã kích hoạt và có vai trò, còn 7 tài khoản"),
    ("không trùng lặp vì khoá khác nhau: dịch vụ; căn và dịch vụ; căn, dịch vụ và kỳ.",
     "không trùng lặp vì khoá của chúng khác nhau: dịch vụ, cặp căn – dịch vụ và bộ căn – dịch vụ – kỳ."),
    ("(LB16); CSDL thử không có cặp căn – dịch vụ nào chung.",
     "(LB16), và trong CSDL thử không có cặp căn – dịch vụ nào nằm ở cả hai."),
    ("Hình chữ nhật là thực thể, thuộc tính khoá gạch chân, thuộc tính có dấu / đứng trước là thuộc tính suy diễn "
     "(tính từ thuộc tính khác).",
     "Trong ERD, hình chữ nhật là thực thể, thuộc tính khoá được gạch chân, còn thuộc tính có dấu / đứng trước là thuộc "
     "tính suy diễn, tức tính được từ thuộc tính khác."),
    ("Phụ lục 3 đọc bản số của từng mối kết hợp thành câu; dưới đây là những chỗ cần lưu ý.",
     "Phụ lục 3 diễn giải bản số của từng mối kết hợp thành câu; phần dưới đây chỉ nêu những chỗ cần lưu ý."),
    ("ERD được chuyển sang lược đồ quan hệ theo các quy tắc:", "ERD được chuyển sang lược đồ quan hệ theo bốn quy tắc sau:"),
    ("Mối kết hợp 1 – n: khoá chính phía một thành khoá ngoại ở phía nhiều; bắt buộc nếu",
     "Với mối kết hợp 1 – n, khoá chính phía một thành khoá ngoại ở phía nhiều; khoá ngoại bắt buộc nếu"),
    ("Lược đồ quan hệ ở dạng chữ, mỗi quan hệ một dòng và cùng các cột như Hình 2.2 (kiểu dữ liệu và mô tả từng cột ở "
     "Phụ lục 3); khoá chính gạch chân, khoá ngoại in nghiêng:",
     "Dưới đây là lược đồ quan hệ ở dạng chữ, mỗi quan hệ một dòng với các cột như Hình 2.2; kiểu dữ liệu và mô tả từng "
     "cột có ở Phụ lục 3. Khoá chính được gạch chân, khoá ngoại in nghiêng:"),
    ("Mỗi ràng buộc ghi bối cảnh (các bảng liên quan)", "Mỗi ràng buộc được mô tả theo bối cảnh (các bảng liên quan)"),
    ("nên đều khai báo bằng CHECK trên bảng đó (Bảng 2.4, cột Loại ghi miền giá trị hay liên thuộc tính); chỉ thao tác "
     "Thêm và Sửa trên chính bảng đó mới có thể vi phạm.",
     "nên đều được khai báo bằng CHECK trên bảng đó và liệt kê ở Bảng 2.4, với cột Loại ghi rõ miền giá trị hay liên "
     "thuộc tính. Chỉ thao tác Thêm và Sửa trên chính bảng đó mới có thể vi phạm các ràng buộc này."),
    ("Các ràng buộc ở Bảng 2.5 cần dữ liệu nhiều dòng,", "Khác với mục trên, các ràng buộc ở Bảng 2.5 cần dữ liệu của nhiều dòng,"),
    ("để phát hiện chênh lệch (ngày 25/11/2026: không hoá đơn nào lệch).",
     "để phát hiện chênh lệch; lần kiểm tra ngày 25/11/2026 không thấy hoá đơn nào lệch."),
    ("Thiết kế dữ liệu gồm 20 bảng, thể hiện trên một ERD và một lược đồ quan hệ.",
     "Kết quả của chương là thiết kế dữ liệu gồm 20 bảng, được thể hiện trên một ERD và một lược đồ quan hệ."),
    ("Bảng 2.8 đối chiếu thiết kế với năm tính chất của cơ sở dữ liệu.",
     "Bảng 2.8 đối chiếu thiết kế với năm tính chất của cơ sở dữ liệu; đây là nền cho sơ đồ lớp ở Chương 3."),
    # Chương 3
    ("Chương này trình bày use case, sơ đồ lớp, sơ đồ tuần tự theo mô hình MVC,",
     "Dựa trên yêu cầu ở Chương 1 và thiết kế dữ liệu ở Chương 2, chương này trình bày use case, sơ đồ lớp, sơ đồ tuần "
     "tự theo mô hình MVC,"),
    ("Tác nhân phụ vẽ ở sơ đồ chi tiết:", "Các tác nhân phụ được vẽ ở sơ đồ chi tiết:"),
    ("Phân loại, điều phối là bước bên trong UC03 nên nằm ở đặc tả; xem việc được giao (UC15)",
     "Phân loại và điều phối là các bước bên trong UC03 nên được mô tả ở đặc tả. Tương tự, xem việc được giao (UC15)"),
    ("UC22 mở rộng UC03: mô tả mơ hồ thì người dùng trả lời câu hỏi làm rõ, yêu cầu được phân loại và điều phối lại. "
     "UC08, UC17 – UC21 thuộc phân hệ thu phí; hoá đơn tháng (UC18) còn do tác vụ nền tự lập.",
     "UC22 mở rộng UC03: khi mô tả mơ hồ, người dùng trả lời câu hỏi làm rõ rồi yêu cầu được phân loại và điều phối lại. "
     "Các use case UC08, UC17 – UC21 thuộc phân hệ thu phí, trong đó hoá đơn tháng (UC18) còn được tác vụ nền tự lập."),
    ("Hình 3.2: người dùng luôn nhập mô tả, chọn nơi xảy ra sự cố (khu vực chung thì ghi thêm vị trí) và xem kết quả "
     "tiếp nhận; chọn loại, mức ưu tiên và đính kèm ảnh là tuỳ chọn. AI phân loại, email gửi thư ở luồng chính",
     "Theo Hình 3.2, khi báo sự cố, người dùng luôn nhập mô tả, chọn nơi xảy ra sự cố (nếu là khu vực chung thì ghi thêm "
     "vị trí) và xem kết quả tiếp nhận; việc chọn loại, mức ưu tiên và đính kèm ảnh là tuỳ chọn. Bước AI phân loại và "
     "gửi email nằm ở luồng chính"),
    ("Hình 3.3: mục tiêu của kỹ thuật viên", "Ở Hình 3.3, mục tiêu của kỹ thuật viên"),
    ("ảnh nghiệm thu; báo hoãn chỉ xảy ra", "ảnh nghiệm thu; riêng báo hoãn chỉ xảy ra"),
    ("Bắt đầu, tạm dừng, tiếp tục là bước chuyển trạng thái trong luồng của đặc tả, không phải use case riêng.",
     "Các thao tác bắt đầu, tạm dừng, tiếp tục là bước chuyển trạng thái trong luồng của đặc tả chứ không phải use case riêng."),
    ("Mỗi lớp là một đối tượng nghiệp vụ, hộp lớp chia ba ngăn: tên lớp,",
     "Mỗi lớp là một đối tượng nghiệp vụ; hộp lớp chia ba ngăn gồm tên lớp,"),
    ("ghi thành thao tác trả về giá trị, không phải thuộc tính.", "được ghi thành thao tác trả về giá trị chứ không phải thuộc tính."),
    ("Các nhóm lớp và quan hệ:", "Các nhóm lớp và quan hệ giữa chúng như sau:"),
    ("Bội số phía người dùng là 0..1: thao tác do tác vụ nền làm không có người, và xoá",
     "Bội số phía người dùng là 0..1 vì thao tác do tác vụ nền làm không gắn với người nào, và khi xoá"),
    ("Ba sơ đồ tuần tự vẽ theo ba lớp của mô hình MVC: View là trang người dùng thao tác; Controller nhận yêu cầu từ "
     "trang, gọi Model rồi chọn trang trả về; Model giữ",
     "Ba sơ đồ tuần tự được vẽ theo ba lớp của mô hình MVC. View là trang người dùng thao tác. Controller nhận yêu cầu "
     "từ trang, gọi Model rồi chọn trang trả về. Model giữ"),
    ("Khung opt chỉ chạy khi điều kiện đúng, khung alt là các nhánh loại trừ nhau; nét đứt là giá trị trả về.",
     "Trên sơ đồ, khung opt chỉ chạy khi điều kiện đúng, khung alt gồm các nhánh loại trừ nhau, còn nét đứt là giá trị "
     "trả về."),
    ("Hình 3.5: người dùng gửi biểu mẫu, Controller nhờ Model tìm căn người dùng đang ở; không có hoặc dữ liệu sai thì "
     "trả lại trang kèm lỗi. Hợp lệ thì Model phân loại: gọi mô hình AI khi AI bật, rồi gộp với",
     "Ở Hình 3.5, khi người dùng gửi biểu mẫu, Controller nhờ Model tìm căn mà người dùng đang ở; nếu không có căn hoặc "
     "dữ liệu sai, trang được trả lại kèm lỗi. Khi dữ liệu hợp lệ, Model gọi mô hình AI nếu AI đang bật; AI lỗi hoặc "
     "quá thời gian chờ thì kết quả AI bị bỏ qua. Sau đó Model gộp với"),
    ("Lưu xong mới điều phối (Hình 3.9)", "Yêu cầu được lưu xong rồi mới điều phối (Hình 3.9)"),
    ("Hình 3.6: Model chỉ tìm trong việc được giao cho người đang đăng nhập; không thấy thì trả về trang không tìm thấy "
     "(BR-SC-04). Model kiểm tra bảng chuyển trạng thái và kết quả xử lý; vi phạm thì báo lỗi, không lưu. Hợp lệ thì "
     "lưu kết quả, ảnh và lịch sử trong một giao dịch, rồi gửi thư",
     "Hình 3.6 mô tả lúc kỹ thuật viên hoàn tất xử lý. Model chỉ tìm trong các việc được giao cho người đang đăng nhập; "
     "nếu không thấy, hệ thống trả về trang không tìm thấy (BR-SC-04). Sau đó Model kiểm tra bảng chuyển trạng thái và "
     "kết quả xử lý; nếu vi phạm thì báo lỗi và không lưu. Nếu hợp lệ, kết quả, ảnh và lịch sử được lưu trong một giao "
     "dịch, rồi hệ thống gửi thư"),
    ("Hình 3.7 gồm hai phần của một khoản chuyển khoản. Người dùng gửi xác nhận: Model kiểm tra hoá đơn thuộc căn mình",
     "Hình 3.7 gồm hai phần của một lần chuyển khoản. Ở phần đầu, người dùng gửi xác nhận; Model kiểm tra hoá đơn thuộc "
     "căn của người dùng"),
    ("rồi lưu thanh toán Chờ xác nhận. Quản lý đối chiếu sao kê rồi duyệt: Model kiểm tra lại tại lúc duyệt,",
     "rồi lưu thanh toán ở trạng thái Chờ xác nhận. Ở phần sau, quản lý đối chiếu sao kê rồi duyệt; Model kiểm tra lại "
     "lúc duyệt,"),
    ("Từ chối thì thanh toán chuyển Thất bại kèm lý do.", "Nếu quản lý từ chối, thanh toán chuyển sang Thất bại kèm lý do."),
    ("AI tắt hoặc trả kết quả hỏng thì giữ lựa chọn của người dùng;",
     "Nếu AI tắt hoặc trả kết quả hỏng, hệ thống giữ lựa chọn của người dùng;"),
    ("Hình 3.9 là phần điều phối sau khi lưu: rò gas hoặc người mắc kẹt thì không giao thợ mà báo quản lý điều người "
     "ngay; mô tả mơ hồ thì hỏi lại người dùng; sự cố Khẩn cấp đã giao thợ thì thư gửi cả thợ và quản lý.",
     "Hình 3.9 là phần điều phối sau khi lưu. Với rò gas hoặc người mắc kẹt, hệ thống không giao thợ mà báo quản lý điều "
     "người ngay; với mô tả mơ hồ, hệ thống hỏi lại người dùng; còn sự cố Khẩn cấp đã giao thợ thì thư được gửi cho cả "
     "thợ và quản lý."),
    ("Bốn quyết định kiến trúc chính:", "Kiến trúc dựa trên bốn quyết định chính sau:"),
    ("để trống địa chỉ máy chủ là tắt AI; AI lỗi thì yêu cầu vẫn được lưu",
     "để trống địa chỉ máy chủ AI là tắt AI, còn khi AI lỗi thì yêu cầu vẫn được lưu"),
    ("Email gửi sau khi lưu; gửi lỗi không làm hỏng", "Email chỉ gửi sau khi lưu, nên gửi lỗi không làm hỏng"),
    ("Bảng 3.4 so sánh các phương án đã cân nhắc", "Bảng 3.4 so sánh các phương án nhóm đã cân nhắc"),
    # Chương 4
    ("Chương này trình bày kết quả xây dựng từng phân hệ: tài khoản và phân quyền;",
     "Chương này trình bày kết quả xây dựng từng phân hệ theo thiết kế ở Chương 3, gồm tài khoản và phân quyền;"),
    ("Ứng dụng viết bằng ASP.NET Core MVC", "Ứng dụng được viết bằng ASP.NET Core MVC"),
    ("PostgreSQL 18; thư thông báo gửi qua SMTP.", "PostgreSQL 18, còn thư thông báo gửi qua SMTP."),
    ("Quên mật khẩu thì nhận liên kết đặt lại qua email; đăng nhập sai 5 lần liên tiếp thì tài khoản tạm khoá 5 phút; "
     "tài khoản bị quản trị khoá",
     "Người quên mật khẩu nhận liên kết đặt lại qua email. Đăng nhập sai 5 lần liên tiếp thì tài khoản bị tạm khoá "
     "5 phút, còn tài khoản bị quản trị khoá"),
    ("(ai, lúc nào, cột nào đổi), mật khẩu và mã bảo mật", "(ai, lúc nào, cột nào đổi); riêng mật khẩu và mã bảo mật"),
    ("Nhóm dùng script mở 75 trang", "Để kiểm tra phân quyền, nhóm dùng script mở 75 trang"),
    ("gom trên một màn hình: cư dân và người đại diện, phí cố định hằng tháng, hoá đơn và số còn nợ, chỉ số điện nước, "
     "sự cố của căn. Kết quả thử của phân hệ ở Bảng 4.3.",
     "gom trên một màn hình các thông tin cư dân và người đại diện, phí cố định hằng tháng, hoá đơn và số còn nợ, chỉ số "
     "điện nước và sự cố của căn. Kết quả thử của phân hệ được tổng hợp ở Bảng 4.3."),
    ("lần chạy sau trong tháng lập bù; hạn thanh toán", "lần chạy sau trong tháng sẽ lập bù. Hạn thanh toán"),
    ("gửi xác nhận chuyển khoản; quản lý duyệt hoặc từ chối, ghi nhận tiền mặt, hoàn tiền khi cần. "
     "Kết quả thử của phân hệ ở Bảng 4.4.",
     "gửi xác nhận chuyển khoản; phía quản lý thì duyệt hoặc từ chối, ghi nhận tiền mặt và hoàn tiền khi cần. "
     "Kết quả thử của phân hệ được tổng hợp ở Bảng 4.4."),
    ("Luồng được chạy trên trình duyệt ngày 06/11/2026 với yêu cầu YC-202611-0001: người dùng ở căn A-12.05 báo ống "
     "nước dưới bồn rửa bị rò, để loại",
     "Nhóm chạy luồng này trên trình duyệt ngày 06/11/2026 với yêu cầu YC-202611-0001. Người dùng ở căn A-12.05 báo ống "
     "nước dưới bồn rửa bị rò và để loại"),
    ("Kỹ thuật viên bắt đầu, ghi kết quả rồi hoàn tất;", "Sau đó kỹ thuật viên bắt đầu, ghi kết quả rồi hoàn tất;"),
    ("Ngày 29/11/2026 nhóm chạy lại luồng này với mô hình qwen3-suco7 trên bản sao CSDL (thư chỉ ghi vào nhật ký): "
     "YC-202611-0001 cho cùng kết quả như Bảng 4.5; quản lý thu phí",
     "Ngày 29/11/2026, nhóm chạy lại luồng này với mô hình qwen3-suco7 trên bản sao CSDL, thư chỉ ghi vào nhật ký. "
     "Yêu cầu YC-202611-0001 cho cùng kết quả như Bảng 4.5; khi quản lý thu phí"),
    ("thang máy và gián không có thợ chuyên trách thì chờ quản lý.",
     "riêng thang máy và gián không có thợ chuyên trách nên chờ quản lý phân công."),
    ("56 cặp trạng thái (từ, sang): 11 cặp được phép, 45 cặp bị chặn; bắt đầu xử lý",
     "56 cặp trạng thái (từ, sang), trong đó 11 cặp được phép và 45 cặp bị chặn. Các thao tác bắt đầu xử lý"),
    ("Cùng lượt quét, yêu cầu Đã xử lý quá 3 ngày không phản hồi được hệ thống đóng (BR-SC-15); ngày 29/11, "
     "một yêu cầu tháng 10 trên bản sao CSDL được đóng",
     "Trong cùng lượt quét, yêu cầu ở trạng thái Đã xử lý quá 3 ngày mà người dùng không phản hồi sẽ được hệ thống đóng "
     "(BR-SC-15). Ngày 29/11, một yêu cầu tháng 10 trên bản sao CSDL đã được đóng"),
    # Chương 5
    ("từng ca (mã, tình huống, dữ liệu, kết quả thực tế, kết luận) lưu trong hồ sơ kiểm thử",
     "chi tiết từng ca gồm mã, tình huống, dữ liệu, kết quả thực tế và kết luận được lưu trong hồ sơ kiểm thử"),
    ("Kết quả có 9 lỗi mức cao (Bảng 5.2), 8 lỗi mức trung bình và 7 lỗi mức thấp, trong đó 1 lỗi",
     "Đợt kiểm thử phát hiện 9 lỗi mức cao (Bảng 5.2), 8 lỗi mức trung bình và 7 lỗi mức thấp; trong số này có 1 lỗi"),
    ("Phần lớn lỗi ở phân quyền,", "Phần lớn lỗi nằm ở phân quyền,"),
    # 15/12: bỏ vế trỏ hồ sơ (mở đầu Chương 5 đã nói) để đoạn 5.1 thêm câu ngày 15/12 mà không tràn trang
    ("cũng đã được sửa; danh sách đủ ở hồ sơ kiểm thử.", "cũng đã được sửa."),
    ("Đối chiếu sơ đồ với mã nguồn tìm thêm bốn lỗi nghiệp vụ, đều đã sửa, ví dụ mở lại rồi hoàn tất lần nữa thì thu "
     "phí sửa chữa hai lần",
     "Khi đối chiếu sơ đồ với mã nguồn, nhóm tìm thêm bốn lỗi nghiệp vụ, chẳng hạn mở lại rồi "
     "hoàn tất lần nữa thì bị thu phí sửa chữa hai lần"),
    ("chỉ thêm 1 báo động giả; luật được xây dựng và đo trên chính các bộ này.",
     "chỉ thêm 1 báo động giả. Tuy nhiên, luật này được xây dựng và đo trên chính các bộ thử đó."),
    ("Với các KPI sự cố, số trên báo cáo mới phản ánh dữ liệu thử (3 yêu cầu trong tháng 11) nên chưa đủ để kết luận "
     "mục tiêu ở mục 1.6; nhóm chỉ khẳng định cách tính đúng vì khớp với truy vấn",
     "Riêng các KPI sự cố, số trên báo cáo mới phản ánh dữ liệu thử (3 yêu cầu trong tháng 11) nên chưa đủ để kết luận "
     "về mục tiêu ở mục 1.6. Nhóm chỉ khẳng định được cách tính là đúng, vì kết quả khớp với truy vấn"),
    # Kết luận: kết quả, hạn chế, hướng phát triển
    ("mọi phân hệ chạy trọn nghiệp vụ trên CSDL thử, kể cả sự cố khi không có AI: đăng nhập và phân quyền theo "
     "VaiTro_Quyen; khu, toà, căn hộ và cư trú; thu phí; sự cố từ lúc báo đến nghiệm thu; báo cáo theo khoảng thời gian. "
     "Ràng buộc và ngoại lệ được chặn ở máy chủ, số trên báo cáo khớp SQL,",
     "đồ án đã xây dựng được hệ thống với các phân hệ đăng nhập và phân quyền theo VaiTro_Quyen; khu, toà, căn hộ và cư "
     "trú; thu phí; sự cố từ lúc báo đến nghiệm thu; báo cáo theo khoảng thời gian. Mọi phân hệ chạy trọn nghiệp vụ trên "
     "CSDL thử, kể cả luồng sự cố khi không có AI. Ràng buộc và ngoại lệ được chặn ở máy chủ, số trên báo cáo khớp với "
     "truy vấn SQL và"),
    ("sự cố nguy hiểm, mỗi lần phân loại khoảng 2 giây. Hạn chế: mức ưu tiên AI chỉ đúng 68–80%",
     "sự cố nguy hiểm và mỗi lần phân loại mất khoảng 2 giây. Tuy nhiên, đồ án còn một số hạn chế. Mức ưu tiên do AI "
     "đưa ra chỉ đúng 68–80%"),
    ("KPI sự cố mới tính trên dữ liệu thử. Hướng phát triển:",
     "KPI sự cố mới tính trên dữ liệu thử. Trong thời gian tới, nhóm dự kiến phát triển theo các hướng sau:"),
    # 15/12/2026 (lần 3): báo sự cố lưu ngay theo lựa chọn của người dùng; AI phân loại và điều phối chạy nền trong
    # Model (Hình 3.5, 3.8 vẽ lại theo ba lớp MVC, AI mặc định bật).
    ("Khi dữ liệu hợp lệ, Model gọi mô hình AI nếu AI đang bật; AI lỗi hoặc quá thời gian chờ thì kết quả AI bị bỏ qua. "
     "Sau đó Model gộp với lựa chọn của người dùng và luật nguy hiểm. Tiếp theo Model tính hạn xử lý, ghi lịch sử và lưu "
     "yêu cầu. Yêu cầu được lưu xong rồi mới điều phối (Hình 3.9), nên lỗi điều phối không làm mất yêu cầu.",
     "Khi dữ liệu hợp lệ, Model áp luật nguy hiểm, tính hạn và lưu ngay yêu cầu theo lựa chọn của người dùng; "
     "Controller đưa yêu cầu vào hàng đợi rồi trả trang chi tiết, không chờ AI. Phần còn lại Model chạy nền: gọi mô hình "
     "AI, AI lỗi hoặc quá thời gian chờ thì giữ lựa chọn của người dùng; yêu cầu chưa ai tiếp nhận mới được cập nhật và "
     "điều phối (Hình 3.9)."),
    ("(Hình 1.2) từ lúc người dùng gửi đến lúc lưu yêu cầu. Nếu AI tắt hoặc trả kết quả hỏng, hệ thống giữ lựa chọn của "
     "người dùng; nếu AI đang bật mà lỗi, quản trị viên nhận thư báo sau khi yêu cầu đã lưu.",
     "(Hình 1.2), chia theo ba lớp như sơ đồ tuần tự. Yêu cầu được lưu ngay theo lựa chọn của người dùng; tác vụ nền "
     "của Model mới nhờ AI phân loại rồi điều phối. AI trả kết quả hỏng hoặc quá thời gian chờ thì hệ thống giữ lựa chọn "
     "của người dùng và quản trị viên nhận thư báo."),
    ("còn nét đứt là giá trị trả về.", "nét đứt là giá trị trả về, còn mũi tên đầu hở là lời gọi không chờ trả lời."),
    ("Lập hoá đơn tháng theo ngày lập phí của toà, chuyển hoá đơn quá hạn, cộng phí trễ; nhắc hạn thanh toán; báo quản "
     "lý yêu cầu sự cố quá hạn, đóng yêu cầu quá 3 ngày không phản hồi",
     "Lập hoá đơn tháng, chuyển hoá đơn quá hạn, cộng phí trễ; nhắc hạn thanh toán; báo yêu cầu quá hạn, đóng yêu cầu "
     "chờ xác nhận quá 3 ngày; phân loại sự cố mới"),
    ("Tác vụ nền theo lịch", "Theo lịch, hàng đợi"),
    ("Đạt về thời gian AI; thời gian gửi kể cả thư mới đo một lần (12 giây)",
     "Đạt: AI khoảng 2 giây; gửi yêu cầu khoảng 20 ms vì AI và thư chạy nền"),
    ("Hình 3.9 là phần điều phối sau khi lưu.",
     "Hình 3.9 là phần điều phối trong Model; cùng lúc, trang chi tiết hỏi Controller mỗi 2 giây và tự tải lại khi "
     "phân loại xong."),
    ("Model kiểm tra hoá đơn thuộc căn của người dùng và số tiền không vượt số còn nợ,",
     "Model kiểm tra hoá đơn thuộc căn của người dùng và tổng các xác nhận đang chờ, kể cả số này, không vượt số "
     "còn nợ,"),
]


if __name__ == "__main__":
    assert len({cu for cu, _ in SUA}) == len(SUA), "câu nguồn trùng"
    assert not any(cu in moi for cu, moi in SUA), "câu mới chứa lại câu nguồn"
    them = sum(len(m) - len(c) for c, m in SUA)
    print(f"van_tu_nhien: {len(SUA)} câu, dài thêm {them} ký tự (~{them / 95:.0f} dòng)")
