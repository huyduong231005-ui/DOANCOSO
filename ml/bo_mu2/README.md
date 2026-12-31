# Bộ mù thứ hai và thử hạ ngưỡng báo nguy hiểm (31/12/2026)

- **Vì sao bộ 208 chỉ đạt 68,6%:** 48/70. Trong dữ liệu huấn luyện suco7 chỉ 26/711 câu mức Trung bình có nhãn nguy hiểm, nên câu nào mô hình xếp Trung bình thì nó không báo. Bộ 208 có 24 câu nguy hiểm mức Trung bình; bốn bộ cũ không có câu nào.
- **Cách thử:** vẫn mô hình suco7, thêm một điều kiện: xác suất chữ `true` ở `is_dangerous` từ 0,003 trở lên (Ollama trả qua `logprobs`).
- **Thứ tự:** chọn ngưỡng trên các bộ 500, 200, 120, 208 → đóng băng (`mu2/dong_bang.json`) → lấy câu → gắn nhãn, khoá (`mu2/khoa_nhan.json`) → chấm một lần (`mu2/ket_qua.json`).
- **Câu:** 31 phản ánh mới (sau bộ 208) và 200 phản ánh cũ lấy ngẫu nhiên, trước đây chỉ có tiêu đề. Còn 228 sau lọc trùng, 208 là sự cố, 206 có nhãn nguy hiểm rõ.

| Bộ | Hiện tại | Ngưỡng 0,003 |
|---|---|---|
| Bộ mù mới, tất cả | bắt 64/84 (76,2%), nhầm 4/122 | bắt 70/84 (83,3%), nhầm 8/122 |
| Bộ mù mới, mức Cao và Khẩn cấp | bắt 47/54 (87,0%) | bắt 50/54 (92,6%) |
| Bộ 208 cũ (nay là bộ phát triển) | bắt 48/70 (68,6%), nhầm 4/132 | bắt 58/70 (82,9%), nhầm 11/132 |
| 1.000 câu tình huống căn hộ | bắt 156/168 (92,9%), nhầm 30/808 (3,7%) | bắt 163/168 (97,0%), nhầm 87/808 (10,8%) |

Ứng dụng dùng kết quả này làm mức "nghi nguy hiểm" (`MaintenanceTriageService.SuspicionThreshold`): báo quản lý xem lại, không đổi mức ưu tiên.

Giới hạn: nhãn do AI (Claude Opus 5.6) gắn, sau khi chấm thành viên nhóm đã rà lại và không sửa nhãn nào; chưa có người ngoài nhóm gắn độc lập; người gắn đã biết các câu sót của bộ 208. Câu là phản ánh đô thị, không phải tin nhắn cư dân. Trong `dong_bang.json`, tên tệp đã rút gọn sau khi chấm, mã băm giữ nguyên.
