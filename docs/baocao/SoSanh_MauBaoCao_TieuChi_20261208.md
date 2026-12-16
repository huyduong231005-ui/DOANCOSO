# So sánh báo cáo với mẫu và tiêu chí của thầy (08/12/2026)

Nguồn: 6 tệp trong thư mục Drive thầy gửi — `YEUCAUNOIDUNGDOAN(ThamKhao).pdf` (cấu trúc mẫu), `YeuCau_DACN_HTTT(TaiLieuGoc).pdf`, `KeHoach3TuanCuoi.pdf`, `YEUCAUBAOCAO(dukien).pdf` (trình bày 10 phút), `RubricDoAn.pdf`, `BangDiemDuKien.pdf`.
Báo cáo so sánh: `Downloads/BaoCao_DACN.docx` bản dựng 05/12 (trước khi sửa tuần 8).

Ký hiệu: **Đạt** · **Thiếu** (chưa có) · **Sai** (có nhưng sai chỗ / sai quy cách) · **Hỏi** (cần hỏi thầy).

## 1. Cấu trúc theo mẫu `YEUCAUNOIDUNGDOAN`

| Mục mẫu | Yêu cầu | Báo cáo 05/12 | Đánh giá | Cách sửa |
|---|---|---|---|---|
| Mở đầu | Lý do (1–2), lợi ích, đối tượng, phạm vi làm/không làm | Nằm trong 1.1.1 và 1.2.1–1.2.4 của Ch1 | Sai chỗ | Tách thành phần MỞ ĐẦU không đánh số |
| 1a. Thu thập yêu cầu | Bằng chứng khảo sát (form, số mẫu), top-5 insight, phân loại FR/NFR | Có khảo sát AS-IS 1.3, FR/NFR 1.7; không có form, số mẫu, insight | Thiếu một phần | Thêm mục insight rút từ khảo sát đã có; form và số mẫu **không bịa** → Hỏi |
| 1b. User stories | "Là… tôi muốn… để…", MoSCoW, tiêu chí chấp nhận, ánh xạ UC | FR có MoSCoW, chưa có user story | Thiếu | Thêm bảng user story có tiêu chí chấp nhận và cột UC |
| 1c. Context diagram | Sơ đồ ngữ cảnh | Không có | Thiếu | Vẽ DFD mức 0 bằng StarUML |
| 1d. BPMN | 1–2 quy trình cốt lõi, pool/lane, gateway, ngoại lệ, start/end | Hình 1.1, 1.4 vẽ bằng activity UML | Sai quy cách | Vẽ lại bằng BPMN 2.0 (sự cố AS-IS, TO-BE; thu phí – thanh toán) |
| 1e. Flowchart | ≥ 2 chức năng | Dùng activity (Ch3) | Hỏi | Giữ activity; hỏi thầy activity có thay flowchart được không |
| 2a. ERD → lược đồ, 3NF | PK/FK, bản số, chứng minh 3NF qua tách bảng, DDL mẫu | Có ERD, lược đồ, chuẩn hoá 2.4 | Thiếu ví dụ trước/sau; DDL | Thêm ví dụ tách bảng trước/sau; DDL mâu thuẫn quy ước "không đưa mã" → Hỏi |
| 2b. DFD mức 0, mức 1 | | Không có | Thiếu | Mức 0 = context diagram (1c); mức 1 vẽ thêm |
| 2c. RBTV | Lý do, cách cài, ví dụ | Bảng 2.3–2.6 | Đạt | — |
| 3a. Use case | Phân biệt chức năng hệ thống và nghiệp vụ ngoài; đặc tả pre/post, luồng chính/thay thế | Nằm ở 1.8 (Ch1); UC16 có use case lá là bước ("Bắt đầu xử lý"…) | Sai chỗ + sai tên | Chuyển sang Ch3; sửa UC16; thêm UC19 thanh toán |
| 3b. Class diagram | Lý do chọn kiểu quan hệ | Hình 3.4 | Đạt (thầy: không sửa) | — |
| 3c. Sequence ≥ 2 | alt/opt, ánh xạ API/Service ở Ch4 | 3 sơ đồ, lifeline theo vai trò, rối | Sai quy cách | Vẽ lại theo tầng giao diện / xử lý / dữ liệu, đúng tên controller, service, DbContext |
| 3d. Activity ≥ 2 có swimlane | | Hình 3.2, 3.3 | Đạt | — |
| 3e. Kiến trúc, stack có phiên bản, so sánh ≥ 2 phương án | | Hình 3.1, Bảng 3.1 | Thiếu so sánh phương án | Thêm bảng so sánh phương án |
| Ch4 Lập trình | UI/UX, backend, frontend, tích hợp ≥ 70 %, ≥ 2 báo cáo | 4.1–4.6 | Đạt; ảnh giao diện cũ | Chụp lại Hình 4.1–4.7 theo giao diện 08/12 |
| Ch5 Kiểm thử và triển khai | Bảng test case, tỉ lệ pass, bug tiêu biểu, UAT; triển khai, readme | Kiểm thử ở 4.7–4.9; chưa có chương 5 | Sai chỗ | Tách thành Chương 5, thêm phần triển khai |
| Kết luận | So với mục tiêu, có số liệu; hướng phát triển | 4.10 "Kết quả" | Sai chỗ | Tách thành KẾT LUẬN |
| Tài liệu tham khảo | IEEE/APA | [1]–[13] | Đạt | — |
| Phụ lục | (a) nhật ký, phân công, % đóng góp; (b) hướng dẫn chạy; (c) data dictionary; (d) tài liệu khảo sát | Phân công ở 1.9; không có phụ lục | Thiếu | Thêm PHỤ LỤC; (d) chưa có tài liệu → Hỏi |

## 2. Tiêu chí chấm (Rubric / Bảng điểm dự kiến)

| Tiêu chí | Tỷ trọng | Báo cáo đang đáp ứng | Còn thiếu |
|---|---|---|---|
| CLO1 Phân tích, mô hình hoá | 10 % | ERD, UC, activity, lớp, tuần tự, trạng thái | BPMN, context/DFD, user story |
| CLO1 Đề xuất giải pháp | 10 % | TO-BE, kiến trúc, AI phân loại | So sánh phương án |
| CLO3 Báo cáo, bố cục, chính tả | 10 % | Chương mục, mục lục, chú thích | Bố cục chưa theo mẫu (đã sửa ở bản này) |
| CLO3 Thuyết trình | 10 % | — | Slide 10 phút theo `YEUCAUBAOCAO(dukien)` (ngoài phạm vi lần sửa này) |
| CLO2 Hoàn thiện chức năng | 15 % | 3 phân hệ, ≥ 70 % FR | — |
| CLO2 Đúng và chất lượng kỹ thuật | 15 % | Kiểm thử toàn hệ thống, đánh giá AI | Bảng test case đúng mẫu ID / Chức năng / Tình huống / Mong đợi / Thực tế / Pass-Fail |
| CLO2 Tiện dụng, ứng dụng | 10 % | Giao diện làm lại 08/12 | Ảnh mới trong báo cáo |
| CLO2 Công nghệ mới | 10 % | LLM cục bộ (Ollama), .NET 10, PostgreSQL 18 | — |
| CLO3 Làm việc với GVHD | 10 % | Sổ yêu cầu, kế hoạch | Nhật ký trong phụ lục |

## 3. Góp ý tuần 8

| Góp ý | Xử lý |
|---|---|
| Quy trình nghiệp vụ vẽ bằng BPMN | Vẽ BPMN 2.0 (file `.bpmn` mở được bằng Camunda Modeler / Bizagi) — StarUML trên máy không có BPMN |
| Bám cấu trúc báo cáo thầy gửi | Dựng lại: Mở đầu, Ch1–Ch5, Kết luận, TLTK, Phụ lục |
| Sửa UC16 | "Xử lý sự cố được giao"; bỏ các use case là bước |
| "Bắt đầu xử lý" không phải use case; rà mọi tên UC | Rà toàn bộ 22 UC (xem `DanhSach_YeuCau_BaoCao.md`) |
| Xem lại thanh toán hoá đơn và sơ đồ | Use case chi tiết chỉ giữ UC03, UC16; UC20 đổi thành "Đối soát thanh toán"; tuần tự thanh toán vẽ lại |
| Sơ đồ lớp giữ nguyên | Không đụng |
| Tuần tự: "cư dân" → "người dùng" | Đổi |
| Tuần tự chia theo tầng | Ba lớp MVC: View – Controller – Model, tên tiếng Việt, không dùng tên lớp trong mã |
| Activity kỹ thuật sau đặc tả (không bắt buộc) | Chưa làm |

## 4. Kết quả lần sửa 08/12 (bản `Downloads/BaoCao_DACN.docx/.pdf`, 80 trang; phụ lục ở `PhuLuc_BaoCao_DACN.docx/.pdf`)

Đã làm: cấu trúc theo mẫu; BPMN 3 quy trình (AS-IS, TO-BE sự cố, thu phí – thanh toán); sơ đồ ngữ cảnh; UC16 "Xử lý sự cố
được giao"; use case chi tiết chỉ UC03, UC16; UC20 "Đối soát thanh toán"; 3 sơ đồ tuần tự vẽ lại theo MVC; user story; kết luận khảo
sát; ví dụ tách bảng 3NF; so sánh phương án công nghệ; tổng hợp ca kiểm thử; mục Triển khai; Phụ lục 1–4; Hình 4.1–4.7 chụp
lại. Kiểm tra: `kiem_tra_so_do.py` 0 lỗi/19 sơ đồ, `kiem_loi_bao_cao.py` 0 lỗi.

Chưa làm: DFD mức 1; sơ đồ hoạt động kỹ thuật sau đặc tả (không bắt buộc); slide 10 phút.

## 5. Câu cần hỏi thầy

1. BPMN vẽ bằng bpmn.io (file `.bpmn`), không có `.mdj` vì StarUML trên máy không có BPMN — có chấp nhận không?
2. Mẫu yêu cầu flowchart ≥ 2 chức năng: dùng sơ đồ hoạt động (Hình 3.9, 3.10) thay flowchart được không?
3. Mẫu yêu cầu "một đoạn DDL mẫu", nhưng quy ước báo cáo không đưa mã nguồn vào thân bài — đưa DDL vào phụ lục hay bỏ?
4. Khảo sát chưa có phiếu và số mẫu (chỉ phỏng vấn trực tiếp không ghi âm) — có cần làm phiếu khảo sát bổ sung không?
5. Trong sơ đồ tuần tự, chỉ cư dân đổi thành "Người dùng", hay kỹ thuật viên và quản lý cũng ghi "Người dùng"?
6. UC01 Đăng nhập có giữ trên sơ đồ use case tổng quát không (đăng nhập là điều kiện, không phải mục tiêu)?
7. DFD mức 1 có bắt buộc không (tài liệu gốc ghi "DFD nếu cần")?
8. Báo cáo nay 80 trang PDF, phụ lục là tệp riêng có liên kết — cách nộp hai tệp như vậy có được không?
