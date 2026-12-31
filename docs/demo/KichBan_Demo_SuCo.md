# Kịch bản video demo hệ thống quản lý vận hành chung cư

Một luồng xuyên suốt: cư dân báo → AI phân loại, giao thợ → thợ xử lý → quản lý thu phí → cư dân nghiệm thu, chuyển khoản → quản lý duyệt → KPI; thêm tình huống mô tả mơ hồ và tình huống mùi gas. Tên tài khoản thử ghi ở README, mục Tài khoản thử.

| # | Vai | Thao tác trên màn hình | Lời thoại | Thời lượng |
|---|---|---|---|---|
| 1 | Cư dân · căn A-12.05 | Bấm Báo sự cố, nhập tiêu đề và mô tả ổ cắm mất điện, để loại Khác, chọn mức Thấp, gửi. | Video đi trọn một sự cố trên hệ thống quản lý vận hành chung cư. Cư dân báo sự cố bằng lời của mình, không cần biết sự cố thuộc loại nào. Ở đây cư dân báo ổ cắm bếp mất điện, để loại là Khác, chọn mức ưu tiên Thấp, rồi gửi yêu cầu. | 17 giây |
| 2 | Cư dân · căn A-12.05 | Trang chi tiết: loại Điện, thợ điện phụ trách, hạn xử lý. | Khoảng hai giây sau khi gửi, mô hình AI chạy trên máy chủ nội bộ đã xếp sự cố vào loại Điện và đề xuất mức ưu tiên. Hệ thống tự giao cho thợ điện phù hợp theo toà nhà và khối lượng việc đang mở, kèm hạn xử lý. Cư dân thấy ngay loại sự cố, người phụ trách và hạn dự kiến. | 18 giây |
| 3 | Quản lý Ban quản lý | Quản lý mở Sự cố & bảo trì, mở yêu cầu vừa báo, xem phân loại AI và lịch sử. | Phía Ban quản lý, yêu cầu mới hiện trong danh sách sự cố. Trang chi tiết lưu lại kết quả phân loại của AI và toàn bộ lịch sử chuyển trạng thái. Nếu AI sai, quản lý luôn có thể phân loại lại hoặc giao cho thợ khác. | 15 giây |
| 4 | Thợ điện | Thợ mở việc, bấm Bắt đầu xử lý, ghi kết quả, bấm Báo hoàn tất. | Thợ điện mở danh sách việc được giao và bấm bắt đầu xử lý. Sửa xong, thợ ghi nguyên nhân, cách xử lý rồi báo hoàn tất. | 14 giây |
| 5 | Quản lý Ban quản lý | Quản lý mở Thu phí sửa chữa, nhập 350.000, lập hoá đơn. | Hư hỏng nằm trong căn hộ, nên Ban quản lý lập hoá đơn phí sửa chữa ba trăm năm mươi nghìn đồng cho căn. Hoá đơn được gắn với đúng yêu cầu sự cố này. | 11 giây |
| 6 | Cư dân · căn A-12.05 | Cư dân đánh giá 5 sao, xác nhận đã xong; mở hoá đơn, nhập mã giao dịch, gửi xác nhận. | Cư dân xem kết quả, đánh giá năm sao và xác nhận sự cố đã xong. Nếu chưa ổn, cư dân bấm Báo lại, ghi lỗi còn lại để mở lại yêu cầu cho thợ làm tiếp. Sau đó cư dân mở hoá đơn, chuyển khoản theo mã QR và gửi mã giao dịch để Ban quản lý đối chiếu. | 21 giây |
| 7 | Quản lý Ban quản lý | Quản lý mở Chờ duyệt, bấm Duyệt; hoá đơn chuyển Đã thanh toán. | Quản lý đối chiếu sao kê ngân hàng rồi duyệt. Hoá đơn chuyển sang Đã thanh toán và công nợ của căn được cập nhật. | 10 giây |
| 8 | Quản lý Ban quản lý | Quản lý mở Báo cáo › Sự cố, chọn từ 01/10/2026, xem các thẻ KPI. | Báo cáo KPI sự cố tính từ lịch sử xử lý: tỉ lệ hoàn tất đúng hạn, thời gian xử lý trung bình, tỉ lệ phản hồi trong hạn và mức hài lòng của cư dân. Các số này đã được nhóm đối chiếu trực tiếp với truy vấn trên cơ sở dữ liệu. | 15 giây |
| 9 | Cư dân · căn A-12.05 | Cư dân gửi mô tả mơ hồ, thấy câu hỏi lại, bổ sung thông tin; yêu cầu được giao thợ nước. | Một tình huống khác: cư dân chỉ viết nhà em bị hư rồi. Mô tả quá mơ hồ nên hệ thống không đoán bừa mà hỏi lại. Cư dân bổ sung là vòi nước bồn rửa bị rỉ, hệ thống phân loại lại và giao cho thợ nước. | 21 giây |
| 10 | Cư dân · căn A-12.05 | Cư dân báo mùi gas; yêu cầu thành Khẩn cấp, hiện hướng dẫn an toàn. | Khi mô tả có dấu hiệu nguy hiểm như mùi gas, hệ thống không chờ AI. Luật an toàn nâng ngay yêu cầu lên Khẩn cấp, chuyển thẳng cho Ban quản lý điều người và hiện cho cư dân những việc nên làm trong lúc chờ. | 14 giây |
| 11 | Quản lý Ban quản lý | Danh sách sự cố của quản lý. | Đó là trọn luồng sự cố, từ lúc cư dân báo đến lúc Ban quản lý thu phí và đo KPI. AI chỉ hỗ trợ phân loại; quy tắc nghiệp vụ, ràng buộc dữ liệu và quyết định cuối cùng vẫn thuộc về Ban quản lý. Cảm ơn thầy đã theo dõi. | 16 giây |

Tổng: 2.9 phút.
