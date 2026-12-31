DỮ LIỆU MÔ HÌNH PHÂN LOẠI SỰ CỐ (qwen3-suco7)
Mỗi file .jsonl là UTF-8, mỗi dòng một câu.

train.jsonl                1667 câu huấn luyện, gồm cả phản ánh thật đã che tên, số điện thoại
validation.jsonl           150 câu kiểm tra trong lúc huấn luyện
train_chat.jsonl           như train.jsonl, ở khuôn hội thoại (system, user, assistant) đưa vào mô hình
validation_chat.jsonl      như validation.jsonl, ở khuôn hội thoại
test_120.jsonl             120 câu thường gặp, do nhóm viết
test_200.jsonl             200 câu khó (không dấu, viết tắt, nói giảm), do nhóm viết
test_1000.jsonl            1000 câu tự xây dựng: 250 tình huống, mỗi tình huống bốn cách viết; không phải dữ liệu thật
test_phan_anh_that.jsonl   500 phản ánh thật từ cổng công khai tuongtac.hue.gov.vn, giữ riêng, không có trong train;
                           nhãn do AI gắn, nhóm đã rà lại toàn bộ
test_phan_anh_moi.jsonl    208 phản ánh cùng cổng, gửi từ 29/11 đến 20/12/2026, lấy sau khi mô hình và luật đã cố định, chỉ chấm
                           một lần; nhãn do AI gắn, sau đó nhóm đã rà lại toàn bộ
test_nghi_nguy_hiem.jsonl  208 phản ánh khác trên cùng cổng, dùng đo mức "nghi nguy hiểm"; ngưỡng xác suất 0,003 và nhãn được
                           chốt trước khi chạy mô hình, chỉ chấm một lần; nhãn do AI gắn, sau đó nhóm đã rà lại
DuLieu_va_KetQua_AI.xlsx   toàn bộ dữ liệu trên, câu trả lời của mô hình cho từng câu thử và cột luật từ khoá nguy hiểm
                           (ứng dụng coi là nguy hiểm khi mô hình hoặc luật báo). Lọc cột "Loại: đúng/sai" hoặc "Mức: đúng/sai" ở
                           mỗi trang thử ra đúng tỉ lệ trong Bảng 5.3; câu mơ hồ cũng được chấm.

Câu thử trùng câu huấn luyện: bộ 120 có hai câu ngắn (số 84 và 89) chỉ khác câu huấn luyện ở dấu tiếng Việt; bộ 200 có hai câu
không có chữ (số 86 và 87). Các bộ còn lại không có câu trùng.

Trang "Nghi nguy hiểm 208" và tệp test_nghi_nguy_hiem.jsonl: ai_dangerous mô hình báo nguy hiểm, rule_dangerous luật bắt, ai_probability xác suất
nguy hiểm mô hình đưa ra, suspected ứng dụng đánh dấu nghi nguy hiểm để quản lý xem lại (không đổi mức ưu tiên).

Các trường: category loại sự cố; handler nhóm tiếp nhận; priority mức ưu tiên (low, medium, high, urgent); is_dangerous / dangerous nguy hiểm
(null là không chấm); need_more_info cần hỏi lại; follow_up_question câu hỏi lại; summary tóm tắt; vague mô tả mơ hồ. Ở bộ thử, category là
danh sách các loại được chấp nhận.
