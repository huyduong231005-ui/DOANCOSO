# Mốc so sánh: phân loại chỉ bằng quy tắc từ khoá

Trả lời câu hỏi: AI có phân loại tốt hơn cách thuần quy tắc không?

- **Quy tắc:** cụm 1–3 tiếng không dấu rút từ `docs/du-lieu-ai/train.jsonl` (1.667 câu, đúng bộ đã huấn luyện mô hình). Ngưỡng chọn trên `validation.jsonl` (150 câu). Kết quả là 1.225 cụm cho loại, 1.295 cụm cho mức, khoá ở `quy_tac.json` (`e3d681899da2`) trước khi đo.
- **Đo:** trên năm bộ thử đã dùng cho mô hình, cùng nhãn, cùng cách chấm. Đầu ra AI lấy từ lần chạy đã lưu, không gọi lại mô hình.
- **So từng cặp:** kiểm định McNemar chính xác. Bộ 1.000 câu so theo 250 tình huống vì bốn cách viết của một tình huống không độc lập.

Chạy lại: `python luat_thuan.py do`. Kết quả đủ ở `ket_qua.json`.

Giới hạn: quy tắc rút tự động, không phải bộ từ khoá do người có nghề soạn; nhãn các bộ thử có phần do AI gắn rồi nhóm rà lại.
