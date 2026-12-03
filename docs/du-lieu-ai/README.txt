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
                           nhãn do AI gắn, nhóm mới xem lại một phần
DuLieu_va_KetQua_AI.xlsx   toàn bộ dữ liệu trên, câu trả lời của mô hình cho từng câu thử và cột luật từ khoá nguy hiểm
                           (ứng dụng coi là nguy hiểm khi mô hình hoặc luật báo)

Các trường: category loại sự cố; handler nhóm tiếp nhận; priority mức ưu tiên (low, medium, high, urgent); is_dangerous / dangerous nguy hiểm
(null là không chấm); need_more_info cần hỏi lại; follow_up_question câu hỏi lại; summary tóm tắt; vague mô tả mơ hồ. Ở bộ thử, category là
danh sách các loại được chấp nhận.
