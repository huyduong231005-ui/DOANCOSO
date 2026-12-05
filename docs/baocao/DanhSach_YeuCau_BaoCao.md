# Danh sách yêu cầu sửa báo cáo DACN (tài liệu theo dõi nội bộ, không đưa vào báo cáo)

Mỗi lần sửa báo cáo: đọc lại toàn bộ danh sách này, rà **từng chương** theo từng dòng, ghi kết quả vào cột Trạng thái.
Một yêu cầu nêu cho một chỗ (ví dụ "bỏ cột biểu diễn ở Bảng 2.3") phải áp cho **mọi chỗ cùng loại** nếu lý do của
người dùng áp được (ở đây: "quá trừu tượng, ưu tiên dễ hiểu").

## A. Nguyên tắc chung (áp mọi chương)

| # | Yêu cầu | Nguồn |
|---|---|---|
| A1 | Báo cáo là nhóm báo cáo với thầy (người với người): không đưa quy ước, thoả thuận giữa người dùng và Claude, quy trình làm việc nội bộ, câu "theo nhận xét của giảng viên…" vào báo cáo | Người dùng 25/11 |
| A2 | Ưu tiên dễ hiểu: bỏ biểu diễn hình thức (∀, ∃, ⇒…), bỏ chi tiết kỹ thuật trừu tượng khi lời thường nói được | Người dùng 25/11 |
| A3 | Không còn quy ước đặt tên trong báo cáo (bảng quy ước, câu "tên… là…", "bỏ tiền tố CK_", "bỏ hậu tố Id"…) | Người dùng 25/11 |
| A4 | Văn phong: ngắn gọn, giống người viết, một ngôi "nhóm"; câu nào bỏ đi mà không mất nghĩa thì bỏ | Người dùng 24/11 |
| A5 | Tên trong bảng, sơ đồ đọc hiểu ngay; tên CSDL ngắn, không hậu tố máy móc | Người dùng 25/11 |
| A6 | Không ghi "Luxe Haven" trong báo cáo | Người dùng |
| A7 | Chuyên ngành HTTT: bớt phần CSDL không cần thiết | Người dùng 25/11 |
| A8 | Trích dẫn dễ hiểu: không dồn số [x], [y] liền nhau; số đi kèm tên tài liệu | Người dùng 25/11 |
| A9 | Đồng bộ mọi chỗ liên quan khi xoá/sửa một phần (tham chiếu mục, bảng, hình; kế hoạch; cấu trúc đồ án; Chương 1, 3, 4) | Người dùng 25/11 |

## B. Góp ý tuần 6 của thầy (vẫn giữ)

| # | Yêu cầu |
|---|---|
| B1 | Sơ đồ đặt trang ngang, không xoay ảnh; không ghi "vẽ bằng StarUML" ở chú thích |
| B2 | Người dùng và cư dân là một; căn hộ – người là quan hệ cư trú, không phải hợp thành |
| B3 | Activity: mỗi ô một hành động cụ thể; trước nút quyết định là hành động kiểm tra; nút quyết định là câu hỏi |
| B4 | Sequence: mọi mũi tên (trừ mũi tên đầu) đi ra từ thanh kích hoạt |
| B5 | Use case đặt tên theo mục tiêu tác nhân; không có UC kiểu "hỏi lại AI", "ghi nhận yêu cầu"; không kèm bảng quan hệ UC |
| B6 | Không đưa mã trigger, mã AI; không minh hoạ dữ liệu |
| B7 | Một thông tin chỉ lưu ở một bảng; không trùng tên thuộc tính máy móc |

## C. Cơ sở dữ liệu

| # | Yêu cầu |
|---|---|
| C1 | Lọc toàn bộ CSDL: bỏ bảng/cột thừa, lặp; tên cột ngắn, dễ đọc |
| C2 | LoaiDichVu, ChiSoDichVu, PhiDinhKy không trùng thông tin; phân rõ vai trò từng bảng thu phí |
| C3 | ChiTietHoaDon là bảng chi tiết chuẩn (khoá ghép hoá đơn + loại dịch vụ) |
| C4 | Phí quản lý một giá chung trong bảng giá (bỏ đơn giá theo toà) |
| C5 | Không gộp cư trú vào người dùng (đã trả lời lý do) |
| C6 | Gộp bảng Tầng vào Căn hộ: căn ghi ToaNhaId + SoTang (tầng không có thông tin riêng); CSDL còn 20 bảng |

## D. Chương 2

| # | Yêu cầu |
|---|---|
| D1 | Bỏ Bảng 2.2 "Ba quy ước đặt tên" |
| D2 | Một ERD tổng, một RD tổng; cột rút gọn; RD không ghi kiểu dữ liệu; RD vẽ rộng |
| D3 | Bỏ cột Biểu diễn ở bảng ràng buộc (Bảng 2.3 và cả Bảng 2.4) |
| D4 | Bỏ mục 2.6 "Kiểu dữ liệu và bảng mã" (giữ Bảng trigger và hàm) |
| D5 | Bảng 2.1: tên các dòng thống nhất một kiểu |

## E. Use case, sơ đồ lớp, Chương 1, 3

| # | Yêu cầu |
|---|---|
| E1 | Use case chỉ trình bày một lần (mục 1.8); chỉ use case trọng tâm UC03, UC16 có hình chi tiết và đặc tả |
| E2 | Hình UC03, UC16 phân rã tới chức năng lá; đặc tả bỏ phần hình đã thể hiện |
| E3 | Một sơ đồ lớp tổng |
| E4 | Đoạn kỹ thuật mục 1.1.3 viết lại dễ hiểu |

## F. Yêu cầu tuần 7 đến cuối kỳ (29/11/2026)

32 ý, trạng thái từng ý, mâu thuẫn giữa các nguồn và câu phải hỏi thầy: `PhanTich_YeuCau_Tuan7_CuoiKy_20261129.md`.
Lưu ý: rà ngày 29/11 thấy B1 (hình ngang, chữ đọc được) và B5 (tên use case) **chưa đạt** trên bản 27/11.

## Kết quả rà ngày 25/11/2026 (tối)

Đã đọc toàn văn từng chương theo danh sách; mọi mục A1–E4 đạt trên bản dựng mới. Chỗ sót đã sửa trong lượt này:
- D3: Bảng 2.4 còn cột Biểu diễn → bỏ; câu mở mục 2.5 không còn nhắc "biểu diễn hình thức".
- A2: Bảng 2.6 viết lại bằng lời (bỏ "BEFORE UPDATE OF", tên hàm, ký hiệu ≤).
- D4/A7: mục 2.3 còn câu kiểu dữ liệu (numeric, varchar…) và câu khoá số nguyên tự tăng → bỏ.
- D5: Bảng 2.1 dòng gộp "VAI_TRO, QUYEN" → tách hai dòng.
- A1: đoạn sơ đồ tuần tự còn luật "thanh kích hoạt"; câu "bội số lấy theo khoá ngoại" → bỏ.
- A9: câu "chạy thử … thuộc phần việc tiếp theo" (Chương 3) đã cũ → bỏ; danh mục viết tắt bỏ GUID, HTTT, LLM, RD (không còn dùng).

## Kết quả rà Chương 4 ngày 25/11/2026 (đêm)

Đọc toàn văn Chương 4, đối chiếu từng câu với mã nguồn, từng số với CSDL (truy vấn chỉ đọc), chụp lại và xem từng hình.
- Số liệu đúng: 5 toà, 538 căn, 748 cư dân, kỳ 8–11/2026; giá quản lý 15.000 đ/m², xe máy 120.000 đ; hạn = ngày lập + 7;
  khoá 5 lần/5 phút; phiên hết hiệu lực sau 1 phút; quét quá hạn 15 phút; Bảng 4.5 khớp lịch sử YC-202611-0001.
- Bảng 4.7 đổi sang ngày 25/11 (khớp ngày chụp Hình 4.5–4.7); nhóm tuổi nợ đổi: 1–30 ngày = 0, 31–60 = 316.048.734.
  Mọi số trên app (bảng điều khiển, tình trạng căn, tài chính, tuổi nợ, KPI) khớp SQL.
- Sai với mã nguồn → sửa: phân loại lại chỉ tính lại hạn khi đổi mức ưu tiên (Bảng 4.6).
- A2/A5: bỏ prompt, tham số sinh, token, xmin, KetQuaXuLy, "tem bảo mật"; Bảng 4.2 ghi tên quyền tiếng Việt thay mã
  projects.view…; UTC giải thích bằng lời; bỏ câu thừa về tên miền email thử; câu "đổi loại thành" lặp → gọn.
- Đồng bộ tên trạng thái: giao diện đổi theo báo cáo (Đang xử lý, Đã xử lý, Từ chối); Bảng 1.10 "Mới gửi, Đã tiếp nhận".
- Giao diện (thấy khi xem ảnh): "Quản lí"→"Quản lý", "tòa"→"toà", dòng phí quản lý lên đầu hoá đơn, dòng tổng thẳng cột,
  kỳ ghi thống nhất 8/2026, nhãn trạng thái không xuống dòng, trục biểu đồ "600tr" (bỏ ".0"), "còn dư/Số dư"→"còn nợ",
  câu báo lỗi "đã Đã huỷ"; Hình 4.1 chụp khung rộng hơn cho đủ cột; ô ngày Hình 4.7 hiện dd/mm/yyyy.

## Rà toàn báo cáo ngày 26/11/2026

Quét tự động mọi mục A–E và đọc toàn văn Chương 1–4; xem lại các trang sơ đồ trên PDF. Sửa thêm:
- A5: Chương 1 còn tên bảng máy trong câu (NguoiDung, CuTru) và trong cột công thức Bảng KPI (HanXuLy, NgayBao,
  PhutPhanHoi, DiemDanhGia, HanThanhToan) → viết bằng lời; cột "Dữ liệu dùng" vẫn ghi tên bảng.
- A9: bảng kế hoạch theo tuần: tuần 6 → Hoàn thành, tuần 7 → Đang thực hiện.
- A9: Chương 3 nói "Chương 4 trình bày đánh giá AI trên 120 ca" trong khi Chương 4 ghi việc này làm ở tuần 7–9 → bỏ.
Không còn: Luxe Haven, quy ước đặt tên, cột Biểu diễn, mã trigger/SQL, ký hiệu ∀∃⇒, trích dẫn dồn số, chữ "lí/tòa".

## Rà mọi chương lần 2 ngày 26/11/2026 (sau câu hỏi về 2a, E1)

Tiêu chí thêm: mọi ký hiệu, mã số người đọc phải hiểu ngay, không cần biết quy ước riêng. Xem cả 80 trang PDF bằng mắt.
- Đặc tả UC03, UC16: "2a, 4a…" → "Ở bước 2, nếu…"; "E1–E4" → bỏ mã, ghi thẳng tình huống lỗi.
- Bảng 1.8: thêm câu nói rõ mã RB, LB, TG, FN là ràng buộc, trigger, hàm ở mục 2.5.
- Bảng kế hoạch "câu hỏi Bước 1" → "câu hỏi nghiệp vụ (Bảng 1.1)"; Bảng 3.1 "q4_k_m", "ghi log", "nhắc hạn" → lời thường;
  mã 403, 404 giải thích lần đầu; tác vụ nền ở Bảng 1.3 thêm việc báo yêu cầu quá hạn (khớp mục 4.5.3).
- Trình bày: 11 dòng gạch đầu dòng mất tab (chữ dính vào dấu gạch, lệch lề) → sửa trong pipeline (sua_gach_dau_dong);
  Hình 4.5, 4.6 giới hạn cao 10 cm để chung một trang (trước mỗi hình bỏ trống nửa trang). Báo cáo còn 79 trang.

## Gộp Tầng vào Căn hộ ngày 26/11/2026 (C6)

- CSDL: migration Tuan9GopTangVaoCanHo (sao lưu db_backup/LuxeHavenBql_truoc_gop_tang_20261126.dump); thử trên bản sao
  rồi áp bản thật. Toà, tầng của cả 538 căn khớp trước/sau; tổng tiền, công nợ hoá đơn không đổi; thêm CHECK SoTang ≥ 1.
- Ứng dụng: bỏ lớp Floor; form căn nhập số tầng; sơ đồ toà nhóm căn theo số tầng; tạo toà sinh căn từng tầng.
- Sơ đồ: ERD bỏ TANG (toà – "có căn" – căn, CAN_HO thêm SoTang), RD bỏ bảng Tang (CanHo.ToaNhaId), sơ đồ lớp bỏ
  lớp Tang; đường mới đi vòng, không cắt hình nào. Validator 0 lỗi.
- Báo cáo: 15 thực thể, 20 bảng; Bảng 2.1 bỏ dòng TANG; mục 2.4 giải thích vì sao tầng là cột; RB01 thêm số tầng;
  BR-CH-01 viết lại; câu bản số, sơ đồ lớp, mục 4.3, Bảng 4.3 sửa theo.

## 26/11/2026 (sau khi người dùng tự sửa trong Word)

- Người dùng sửa tay file .docx và lưu: bỏ "(P1)…(P8)" ở cột Hình thức của Bảng 1.6. Đã đưa vào gon_bao_cao.SUA_SAU.
- Đoạn dưới lược đồ quan hệ (mục 2.3) thay bằng bản gọn: bỏ câu liên kết thường/hợp thành (trùng mục 3.3) và tên 7 cột.
- Mục 4.6 chỉ nói kết quả đối chiếu; ba lỗi tìm khi đối chiếu (18/11) chuyển sang đoạn lỗi mức trung bình, thấp ở 4.7.
- Cách làm: sửa thẳng vào file người dùng đã lưu (chỉ thay chữ đúng đoạn), rồi đưa chỗ sửa vào công cụ dựng; dựng
  thử ra thư mục tạm và so phần thân bài với file người dùng: giống hệt.

## Rà sơ đồ, gọn sơ đồ tuần tự, bỏ tổng kết tuần cũ ngày 26/11/2026

- Sơ đồ trạng thái: hai mũi tên chéo nhau không có nhãn (Mới gửi → Đã huỷ, Đã tiếp nhận → Từ chối) → đặt Đã huỷ bên
  trái, Từ chối bên phải, mũi tên nào cũng có nhãn, không còn đường cắt nhau; nhãn mũi tên dọc đẩy ra khỏi đường kẻ.
- Sơ đồ triển khai: tên lớp tiếng Anh (MaintenanceWorkflow, IEmailSender…) → tên tiếng Việt; dịch vụ nền đủ 4 việc;
  bỏ q4_k_m, "/api/chat".
- Sơ đồ hoạt động: nhãn điều kiện đẩy ra khỏi đường (công cụ vẽ có thêm labelDistance); nhãn nhánh trái còn chạm nhẹ.
- Sơ đồ tuần tự: chỉ giữ 3 (báo sự cố có AI, KTV hoàn tất, duyệt chuyển khoản); bỏ sơ đồ điều phối (đã có ở sơ đồ
  hoạt động Hình 3.2).
- Bỏ mục 3.6 "Kết quả tuần 4 và việc tiếp theo"; câu kiểm tra 56 cặp trạng thái chuyển sang mục 4.5.2. Chỉ giữ tổng
  kết tuần mới (mục 4.8). Báo cáo còn 78 trang.

## Sửa nhãn sơ đồ hoạt động và logic UC03 ngày 26/11/2026

- UC03: UC08 Điều phối luôn "Tìm kỹ thuật viên phù hợp" («include»); "Giao việc cho kỹ thuật viên" là «extend» (chỉ khi
  có thợ, mô tả rõ) và luôn kèm «include» "Thông báo giao việc". Câu mô tả Hình 1.7 sửa theo.
- Sơ đồ hoạt động: nhãn điều kiện gắn ở đầu nhánh, sát hình thoi (nhánh ngang: trên đường; nhánh xuống: bên phải);
  câu hỏi của nút quyết định tự chọn chỗ trống trong làn, không đè hộp, đường hay vạch chia làn. Hình 3.2 nới làn
  hệ thống và dời "Giữ lựa chọn cư dân" xuống một hàng.

## Rà toàn báo cáo lần 3 ngày 26/11/2026

Quét lại mọi mục A–E: không còn vi phạm. Kiểm mọi tham chiếu Hình/Bảng/mục: không có số trỏ sai.
- 17 bảng, hình không được câu văn nào nhắc tới (Bảng 1.3, 1.6, 1.11–1.16, Hình 2.1, Bảng 3.1, 4.1–4.4, 4.6, Hình 4.4,
  Bảng 4.8) → thêm câu dẫn (gon_bao_cao.dan_bang_hinh, chạy sau khi đánh số lại).
- Bảng 3.1 "Hai tác vụ chạy định kỳ" lệch với sơ đồ triển khai (bốn dịch vụ nền) → sửa; Bảng 1.3 thêm nhắc hạn
  thanh toán; tầng nghiệp vụ thêm lập hoá đơn.
- Mục 1.10: Chương 5 ghi rõ chưa có trong báo cáo này.
- Trình bày: Hình 4.7 giới hạn cao để chung trang với Hình 4.6. Báo cáo còn 77 trang.

## Rà toàn báo cáo lần 4 ngày 26/11/2026

Đối chiếu chéo mã (BR, FR, NFR, RB, LB, TG, FN, UC): mọi mã dùng đều có định nghĩa; số trạng thái (8), cặp được phép (11/56)
khớp Bảng 1.7 và Hình 1.5. Đọc lại toàn văn. Sửa:
- Mục 1.4.1 nói Hình 1.4 có nhãn [AI], [Tự động] nhưng hình không có → viết lại theo đúng hình.
- Hình 1.5 dùng CD, QL, HT chưa giải thích → thêm chú thích ký hiệu.
- Đoạn mở Bảng 1.8 nhắc "mục 2.5" hai lần → gộp; Bảng 1.10 "TB" → "trung bình".
- Mục 2.5.3 nói hàm FN1 "kiểm tra rồi chấp nhận hoặc từ chối" (sai: FN1 chỉ tính hạn) → sửa.

## Kiểm PDF ngày 27/11/2026

- Phông: chỉ Times New Roman thường, nghiêng, đậm, đều nhúng; không có ký tự lỗi, ô vuông, phông ký hiệu.
- Lớp chữ: PyMuPDF đọc dính chữ sau một số chữ có dấu, nhưng pdftotext và pdfminer (cách trình xem PDF đọc) ra đủ dấu
  cách → không phải lỗi file.
- Bố cục: trang chỉ có 2 dòng cuối Chương 3 → Hình 3.6 giới hạn cao (CAO_TOI_DA áp cả hình Chương 3). Còn 76 trang.
  Các trang trống nửa dưới còn lại đều đứng trước trang ngang hoặc trước chương mới.

## Rà lần 5 ngày 27/11/2026 (đọc kĩ nội dung từng bảng)

Đọc toàn bộ 32 bảng; đối chiếu Bảng 2.3 với CHECK trong CSDL (khớp); thử thật trên ứng dụng dòng "số tầng 0" của
Bảng 4.3 (máy chủ chặn, không lưu). Sửa:
- Bảng 1.11 FR-02: tiêu chí "hai căn cùng mã trong một toà" cũ (mã căn nay duy nhất toàn hệ thống) → "trùng mã; số tầng ≥ 1".
- Bảng 1.16 tuần 4: "activity, class, sequence" → sơ đồ hoạt động, lớp, tuần tự.
- Bảng 2.7: "ba trigger cho ràng buộc cần dữ liệu nhiều dòng" (TG1 chỉ xét một dòng) → viết lại; cột Mục: tính nhất quán
  thêm 4.5.4 (khoá lạc quan), tính độc lập trỏ 3.1 (lớp ánh xạ) thay vì 2.3.

## Rà lần 6 ngày 27/11/2026 (đối chiếu chữ trong sơ đồ với bài viết)

- Mục 3.5 khẳng định "mỗi use case có đặc tả" (chỉ UC03, UC16 có) và "mỗi thông điệp tuần tự gọi thao tác của lớp
  nhận" (đối tượng trong sơ đồ tuần tự là bộ phận xử lý, không phải lớp của sơ đồ lớp) → viết lại cho đúng phạm vi.
- Mục 3.4 thêm câu giải thích đối tượng có dấu “:” là bộ phận xử lý của ứng dụng (Hình 3.1).
- Bảng 1.11 FR-03: tác nhân thêm Cư dân (UC02 kích hoạt tài khoản do cư dân làm). Thêm hàm sua_o_theo_dong.
- Câu thêm ở 3.4 đẩy Hình 3.4 sang trang riêng → rút câu, giới hạn cao Hình 3.4 (CAO_TOI_DA["Hinh 3.11"]). Vẫn 76 trang.

## Rà lần 7 ngày 27/11/2026 (danh mục viết tắt, tài liệu tham khảo)

- Mọi chữ viết tắt trong danh mục đều có dùng trong bài; mọi tài liệu đều được trích ít nhất một lần.
- Tài liệu tham khảo chưa theo ABC và xen tiếng Việt với tiếng Anh → xếp tiếng Việt trước (Bộ Xây dựng, Quốc hội),
  tiếng nước ngoài sau, mỗi nhóm theo ABC; đánh số lại 18 trích dẫn (gon_bao_cao.xep_tai_lieu), kiểm từng trích dẫn
  vẫn trỏ đúng tài liệu.

## Rà lần 8 ngày 27/11/2026 (ERD: quan hệ nào thật sự dùng; công cụ kiểm lỗi vòng lặp)

- Đối chiếu từng khoá ngoại trong ERD với mã nguồn: ToaNha.QuanLyId ("quản lý toà") chỉ được chọn và hiển thị, thư
  báo sự cố gửi cho mọi tài khoản vai trò Quản lý, không quy tắc nào dùng; AnhYeuCau.NguoiTaiId chỉ được ghi, suy ra
  được (ảnh lúc báo = người báo, ảnh nghiệm thu = người ở dòng lịch sử "Đã xử lý") → bỏ cả hai (migration
  Tuan9BoCotKhongDung, sao lưu trước, thử bản _thu rồi mới chạy bản thật; tổng hoá đơn không đổi).
- Sơ đồ: bỏ mối kết hợp "quản lý toà", "tải ảnh" (ERD) và quanLy, nguoiTai (sơ đồ lớp); lược đồ quan hệ tự cập nhật.
- Chữ: Bảng 2.1 lý do TOA_NHA; hai câu mục 3.3 về quanLy và "người tải lên".
- Thêm tools/kiem_loi_bao_cao.py (chạy --lap tới khi 0 lỗi) và QuyTrinh_SuaLoi.md.

## Rà lần 9 ngày 27/11/2026 (lỗi nghiệp vụ, logic trong các sơ đồ)

Đối chiếu từng hình với mã nguồn (bảng chuyển trạng thái, bộ điều phối, controller, dịch vụ nền). Sửa:
- Code: quản lý giao việc bằng tay không gửi thư cho thợ (chỉ khi hệ thống tự giao mới gửi), trái với UC11 →
  thêm MaintenanceDispatcher.NotifyAssigneeAsync, gọi sau khi giao; thêm test (126/126 đạt).
- Hình 1.6: UC09 còn ghi "tầng" dù tầng đã gộp vào căn → "khu – toà – căn hộ"; thêm UC11 – Dịch vụ email và
  UC16 «include» UC15 cho khớp sơ đồ chi tiết. Chữ "Khu – Toà – Tầng – Căn" sửa theo (mục 1.x, FR-02, 4.x).
- Hình 1.7 (UC03): thiếu nhánh mô tả mơ hồ → thêm "Báo quản lý hỏi lại cư dân"; chữ mô tả sửa theo.
- Hình 1.8 (UC16): "Bắt đầu", "Hoàn tất" là «include» (nghĩa là lần nào cũng làm) → «extend».
- Hình 1.5: "CD/QL: xác nhận, đánh giá" nhưng quản lý chỉ đóng, không chấm điểm → "CD: xác nhận, đánh giá; QL: đóng".
- Hình 2.1, 3.3: nhật ký hệ thống thiếu người thao tác → thêm NguoiThaoTacId (không phải khoá ngoại).
- Hình 3.3: hai liên kết căn hộ / toà của yêu cầu loại trừ nhau (CHECK trong CSDL) → ghi chú {xor}.
- Hình 3.1: dịch vụ nền lập hoá đơn qua tầng nghiệp vụ và nạp sẵn mô hình AI → thêm hai «use»; sắp lại bố cục.
- Hình 3.2: thiếu nhánh khẩn cấp (đã giao thợ vẫn báo quản lý theo dõi) → thêm; giới hạn cao để không nhảy trang.
- Hình 3.6 (tuần tự duyệt): điều kiện "hoá đơn đã huỷ" thiếu nháp, đã hoàn tiền → ghi đủ.
- Sơ đồ chi tiết UC06, UC11, UC20 (không in trong báo cáo): đường cắt qua use case khác, nhãn chồng → sắp lại.
Ghi nhận, chưa sửa: hoá đơn phí sửa chữa sinh từ yêu cầu sự cố chỉ ghi số yêu cầu trong ghi chú, không có khoá
ngoại nối hai bảng.

## Hoá đơn phí sửa chữa nối với yêu cầu sự cố (27/11/2026)

- Trước: hoá đơn phí sửa chữa chỉ ghi số yêu cầu trong ghi chú; mở lại yêu cầu rồi hoàn tất lần nữa thì lập thêm hoá
  đơn thứ hai (thu tiền hai lần).
- Sửa: HoaDon thêm khoá ngoại YeuCauBaoTriId (NULL với hoá đơn khác) và UNIQUE có điều kiện
  UX_HoaDon_SuaChua_MoiYeuCau (mỗi yêu cầu một hoá đơn chưa huỷ); InvoiceGenerator kiểm tra trước khi lập.
  Migration Tuan9HoaDonNoiYeuCauSuCo: sao lưu, chạy bản _thu, rồi bản thật; tổng hoá đơn không đổi.
- Thử thật trên localhost: hoàn tất có tính phí → mở lại → hoàn tất lần nữa: lần hai báo "đã có hoá đơn sửa chữa",
  chỉ một hoá đơn nối với yêu cầu; dữ liệu thử đã xoá. Thêm test (127/127 đạt).
- Sơ đồ: ERD thêm mối kết hợp "phát sinh phí", sơ đồ lớp thêm phiSuaChua, lược đồ quan hệ thêm đường (cắt đường
  toà – căn một lần, không tránh được với bố cục hiện tại, ghi ngoại lệ trong kiem_tra_so_do). Chữ: mục 2.2, 3.3,
  BR-SC-14.
- Quy trình: sua_bao_cao_v2.py tự dừng nếu file Word khác mốc (bị sửa tay); cap_nhat_word.ps1 tự lưu mốc sau khi xuất.

## Rà lần 10 ngày 27/11/2026 (đọc lại toàn bài sau các đợt sửa)

- Lời cảm ơn: thiếu "để" ("mô hình hoá dữ liệu để xây dựng").
- Bảng 1.3, Bảng 3.1: Dịch vụ email còn gửi thư mời cư dân, nhắc hạn thanh toán (đặt lại mật khẩu) → bổ sung.
- Bảng 2.2: HoaDon còn do quản lý lập (hoá đơn phát sinh) và ghi yêu cầu sinh ra phí sửa chữa → bổ sung.
- Bảng 1.16 tuần 4: sơ đồ tuần tự ghi "điều phối" nhưng Chương 3 là báo sự cố, hoàn tất, duyệt chuyển khoản → sửa.
- Mục 3.5: một câu thêm ở bước thay chữ sớm làm câu sửa của rà lần 6 không còn khớp, câu sai cũ ("mỗi thông điệp
  tuần tự gọi thao tác có trong lớp nhận") quay lại → sửa đúng chỗ; thêm "khoá ngoại hoặc bảng trung gian".
- Mục 4.7: ghi hai lỗi nghiệp vụ tìm được ngày 27/11 và số kiểm thử 127.
- Bố cục: giới hạn cao ERD, Hình 3.2, Hình 3.6 để không nhảy trang; vẫn 76 trang.
- Công cụ: bước dựng dừng khi câu thay của DAN_THAY không còn khớp hoặc ô bảng cần sửa không tìm thấy; in danh sách
  câu SUA_SAU không gặp; tự lưu mốc ngay sau khi ghi file (tránh báo nhầm "sửa tay" khi chưa xuất PDF).

## Rà lần 11 ngày 27/11/2026 (chính tả, tham chiếu, bố cục từng trang, số liệu)

- Quét dấu câu, khoảng trắng, kiểu bỏ dấu (toà/tòa, hoá/hóa), chữ lặp: chỉ FR-05 "AI phân loại loại" → "AI xác định
  loại sự cố".
- Đối chiếu mọi "mục x.y", "Bảng x.y", "Hình x.y" với nội dung đích: đều đúng. Sửa câu "Mỗi yêu cầu sự cố đi qua tám
  trạng thái" (một yêu cầu không đi qua cả tám) → "Yêu cầu sự cố có tám trạng thái". Bảng 2.7, tính an toàn: thêm 4.2.
- Thứ tự các kiểu liệt kê trên sơ đồ lớp khớp giá trị trong mã nguồn.
- Xem 76 trang: các trang trống nửa dưới đều đứng trước hình lớn, trang ngang hoặc chương mới.
- Số liệu khớp CSDL: 2 khu, 5 toà, 77 tầng, 538 căn, 748 cư dân đang ở; SLA bốn mức; bảng giá; ngày lập phí, ân hạn,
  phí trễ của toà.

## Rà lần 12 ngày 29/11/2026 (ERD và phần liên quan theo góp ý tuần 7; làm tiếp tuần 8)

- ERD, lược đồ quan hệ, sơ đồ lớp vẽ lại trang ngang, chữ 5,8–6,5pt (trước 3–4pt), không đường nào cắt nhau.
- NHAT_KY_HE_THONG nối với NGUOI_DUNG: CSDL thêm khoá ngoại (xoá người thì để rỗng), bỏ thuộc tính mã người trên ERD.
- ERD, lớp ghi ràng buộc "mỗi yêu cầu ở đúng một trong hai nơi"; HOA_DON thêm loại và hạn thanh toán.
- RD: YeuCauBaoTriId của HoaDon không còn ghi U (một yêu cầu có thể có hoá đơn đã huỷ và hoá đơn mới).
- Use case (B5): bỏ UC "Phân loại", "Điều phối" vì là bước của hệ thống; AI và email là tác nhân phụ. UC06b thành UC07;
  UC08 là Thu phí sửa chữa. Hình UC03 chỉ còn việc của cư dân.
- Nghiệp vụ: thợ hoàn tất xong quản lý vẫn thu được phí sửa chữa (một lần mỗi yêu cầu).
- Sơ đồ hoạt động 3.7 tách hai hình (tiếp nhận – phân loại; điều phối). Sơ đồ tuần tự giãn khoảng cách, chữ không đè
  lên đường. Hình chỉ sang trang ngang khi chữ trên trang dọc dưới 7pt.
- Bước nạp sẵn mô hình đọc trước phần hướng dẫn: lần gọi đầu sau khi nạp nhanh hơn. Số 6,2–6,5 giây trước đây là lần
  gọi đầu, không phải trung bình.
- Bài thêm: chốt phạm vi ba mức (1.2.3), 4.8 Đánh giá mô hình AI, 4.9 Mức độ đáp ứng yêu cầu; hồ sơ kiểm thử Excel
  `docs/kiem-thu/HoSo_KiemThu.xlsx` (dựng bằng `tools/ho_so_kiem_thu.py`).
- Luật kiểm mới và lý do sót: xem cuối `QuyTrinh_SuaLoi.md`.


## Chuyển mô hình sang suco5 (29/11/2026, người dùng chọn)

- Cấu hình ứng dụng, Hình 3.1, Bảng 1.3, mục 1.6, 4.1, 4.8, 4.9 và tài liệu demo dùng suco5.
- Chạy lại kịch bản 4.5 và 10 sự cố mẫu trên bản sao CSDL: kết quả như trước, chỉ khác sự cố mùi gas được giao thợ điện
  (trước là thợ nước); ghi ở 4.5.1. Thu phí sửa chữa bấm hai lần chỉ lập một hoá đơn.
- Các số của lần chạy 06/11 giữ nguyên và ghi rõ là lần chạy với suco4.

## Cải thiện phân hệ sự cố (29/11/2026)

- Cư dân nhận thư khi cần trả lời, khi đã xử lý, khi bị từ chối (trước đây không nhận thư nào).
- Câu hỏi làm rõ ở lại trên trang chi tiết, cư dân trả lời thì phân loại và điều phối lại (UC22, BR-SC-11).
- Luật từ khoá nguy hiểm: thay AI khi AI tắt; rò gas, người mắc kẹt không giao thợ mà báo quản lý (BR-SC-10, 12); sự cố
  khẩn cấp hiện việc nên làm ngay.
- Đã xử lý quá 3 ngày không phản hồi thì hệ thống đóng (BR-SC-15). Không đổi CSDL.
- Sửa lỗi: dòng cảnh báo quá hạn hiện với cư dân thành "Đã phân công kỹ thuật viên"; mô tả quá 2000 ký tự bị lỗi máy chủ.

## Bộ thực nghiệm 1.000 dòng cho chức năng sự cố (29/11/2026)

- `ml/thuc_nghiem`: 250 tình huống × 4 cách viết, nhãn chốt trước khi chạy, không giống dữ liệu dạy quá 60%.
- Chạy qua ứng dụng thật (có AI, tắt AI) trên bản sao CSDL và mô hình gốc làm đối chứng; kết quả ở
  `docs/kiem-thu/ThucNghiem_SuCo_1000.xlsx` và Bảng 4.10. Bảng đối chiếu yêu cầu thành Bảng 4.11.
- Nhãn cần nhóm rà lại (trang "Rà nhãn 250 tình huống"); nếu sửa nhãn thì chạy lại `cham_diem.py`, ghi rõ đã sửa sau khi chạy.

## Phản ánh thật của người dân (30/11/2026)

- `ml/thuc_te`: 1.559 bài từ cổng Phản ánh hiện trường Huế (công khai), có dùng AI hỗ trợ tìm kiếm và gắn nhãn; nhãn chốt trước khi
  xem kết quả mô hình. Số trong báo cáo ghi "trùng với nhãn" cho đến khi người trong nhóm rà xong.
- Bảng 4.11 (cả bộ và 340 bài gần chung cư); bảng đối chiếu yêu cầu thành Bảng 4.12; FR-05 thêm số phản ánh thật.
- Điểm cần nói thẳng khi bảo vệ: trên cả bộ, suco5 trùng loại ít hơn mô hình gốc (70,8% so với 73,0%) vì đèn đường.
- Rà nhãn: `docs/kiem-thu/RaNhan_PhanAnh_Hue_v2.xlsx`; rà xong chạy `ra_nhan.py nhap`, `cap_nhat_nhan.py`, `cham_thuc_te.py`, rồi dựng lại báo cáo.
- Bộ 1.000 dòng do nhóm tạo phải gọi là bộ thử tự xây dựng, không gọi là dữ liệu thật.
- File `.jsonl` trong `ml/thuc_te` còn sót vài tên người; che trước khi đẩy lên GitHub.
- File Word hiện hành là `Downloads/BaoCao_DACN.docx` (đổi tên từ `_Tuan1-6_sua_v2`), công cụ đã trỏ theo tên này.
- 01/12/2026: nhóm xác nhận đã đọc lướt 100 câu đầu trang Rà nhãn, không thấy sai; AI điền hộ, ghi rõ ở cột Ghi chú. Báo cáo ghi đúng như vậy,
  không ghi đã rà cả 1.559 câu và không gọi là độ chính xác. Trang tự gắn mới có 8 câu, do MỘT người gắn (hai cột là hai lần), không được
  trình bày là hai người thống nhất.
- 01/12/2026: người dùng yêu cầu báo cáo chỉ ghi kết quả, không kể quy trình rà nhãn. Đã rút gọn 4.8; giữ một câu "nhãn do AI gắn, nhóm mới xem
  lại một phần", không ghi "chốt nhãn trước khi xem kết quả" vì 32 nhãn được sửa sau khi chấm. Quy trình nằm ở trang Giới thiệu của Excel.
- 01/12/2026: AI rà nốt 1.409 câu (người rà ghi "AI (Claude)", không tính là người rà), sửa thêm 133 nhãn; HUE1065, HUE1309 AI gắn, ghi ở Ghi chú.
  Mục 4.8 phần phản ánh thật rút còn một đoạn, một bảng, một đoạn nhận xét; báo cáo giữ 70–80 trang.

## Cư trú, dịch vụ, gọn phần AI (01/12/2026)

- 2.1: giải thích NguoiDung khác CuTru, vì sao cần cả hai; suy ngược ba bảng LoaiDichVu, DangKyDichVu, ChiSoDichVu không trùng lặp (kiểm bằng CSDL).
- Sửa sai: 744 tài khoản cư dân chưa kích hoạt không có vai trò, nên bản số đóng vai đổi (1,n) thành (0,n) ở Hình 2.1, 2.2 và sơ đồ lớp; LB15 đổi theo.
- 4.8: chỉ ghi kết quả của mô hình đang dùng trên bốn bộ thử (Bảng 4.9), không so sánh, không kể quy trình; bảng đối chiếu yêu cầu thành Bảng 4.10.
- Dữ liệu nộp riêng: `ml/xuat_du_lieu_nop.py` -> `docs/du-lieu-ai/`, `docs/DuLieu_AI.zip`. Đã che tên người trong bộ phản ánh thật.
- 01/12/2026 rà cả bốn chương: thống nhất số AI về Bảng 4.9 (bỏ số 120 ca ở 1.6), "câu" thay "ca dò", lời cam đoan ghi AI gắn nhãn, Bảng 3.1 đủ BR-SC-11..15,
  FR-05 dẫn đúng tiêu chí mùi gas, rút gọn 4.7, hồ sơ kiểm thử bỏ trang AI của mô hình cũ. Kiểm tự động: không bảng, hình, mục, BR, LB, RB nào nhắc mà không có.
- Tuần 7 vẫn "Đang thực hiện" (người dùng xác nhận 01/12), 4.10 và lời cảm ơn đã khớp. Còn chờ: ngày ký lời cam đoan.
- 01/12/2026: người dùng quyết đèn ngoài đường hỏng nhận Điện hoặc Khác (khớp bộ 120 câu); 342 nhãn đổi sau khi chấm, trùng loại suco5 71,2% → 84,2%, ghi rõ ở Excel.
- suco6 (chưa train): `ml/train/build_suco6.py`, `make_notebook_suco6.py`, `ml/so_sanh_suco6.py`; giữ 500 câu thật ở `ml/thuc_te/bo_giu_lai.jsonl`. Đổi mô hình chỉ khi tốt hơn
  trên câu thật và không kém ở bộ 1.000 câu.
- 01/12/2026: lượt viết gọn cuối ở `cau_cuoi.py` (áp sau bo_sung_tuan8): vào thẳng nội dung, không câu dẫn, 4.10 đổi thành kết quả đạt được. Đối chiếu tự động: không mất số
  liệu nào của thân bài, mọi bảng, hình được nhắc. Giữ lời cam đoan có dùng AI. PDF 80 trang.
- 01/12/2026: viết gọn ô các bảng lớn ở `o_bang_cuoi.py` (1.1, 1.8, 1.11, 1.16, 2.3, 2.4, 2.6, 2.7), giữ mã và cách kiểm; bỏ lời nói quá 'AI không bỏ sót sự cố nguy hiểm' ở Bảng 1.1.
- 02/12/2026: Bảng 1.16 chép đúng nội dung phiếu theo dõi tiến độ (người dùng yêu cầu), kể cả "phí định kỳ", "120 ca có nhãn, 200 ca dò".

## Chuyển mô hình sang suco7 + luật từ khoá (03/12/2026, người dùng chọn)

- suco6 (Kaggle) tốt hơn suco5 về loại, mức nhưng bỏ sót 3 ca chập cháy điện; suco7 = suco6 + 50 câu điện viết tay (`ml/train/build_suco7.py`).
  Nguy hiểm bắt được trên bốn bộ: suco5 289, suco6 289, suco7 299/325. Người dùng chọn không train suco8 (dễ học tủ bộ thử, chênh lệch nằm trong nhiễu).
- Luật từ khoá (`HazardRules`) nay chạy sau AI ở mọi trường hợp, không chỉ khi AI lỗi; thêm nhóm Injury (vật sắp rơi, mảnh kính, ong vò vẽ, rắn, mất nắp).
  Đo bằng `ml/do_luat.py` (chép đúng danh sách cụm từ của C#): bắt thêm 8 ca, thêm 1 báo nhầm. Luật được chọn sau khi xem các bộ thử: báo cáo ghi rõ.
- Bảng 4.9 = suco7 + luật; cột thật là 500 phản ánh giữ riêng (suco7 đã học 599 câu khác của bộ 1.559). FR-05: mức ưu tiên 68–80%.
- Cấu hình `Ollama:Model` = qwen3-suco7; Hình 3.1, mục 3.x dùng tên suco7; dữ liệu nộp xuất lại (train 1.667, val 150, thật 500, cột luật từ khoá).
- Ollama của ứng dụng (cổng 11434) phải dùng thư mục mô hình `D:\ollama-models` mới thấy suco7.
- 03/12/2026: thử 203 yêu cầu trên ứng dụng (3 ca tay, `ml/thu_app` 100 ca thường + 100 ca khó), đã huỷ rồi xoá mềm
  (`NguoiXoa`='don-du-lieu-thu-ai-03-12'); sao lưu trước ở `db_backup/LuxeHavenBql_truoc_an_yeu_cau_thu_20261203.dump`.
  Còn 8 yêu cầu thật. Kiểm dữ liệu: `docs/baocao/tools/kiem_csdl.py` (15 phép, chỉ SELECT).
- 05/12/2026: chỉ sơ đồ use case dùng đường thẳng chéo (use case tổng quát xếp hình quạt, UC03); sơ đồ hoạt động giữ đường gấp vuông góc.
  Hình 3.3 (điều phối sau khi lưu) thêm nhánh rò gas/mắc kẹt → báo quản lý điều người; mỗi nhánh có nút kết thúc riêng.
- 05/12/2026: bỏ mục 3.5 (rà soát tính nhất quán) và 4.5.4 (hai người cùng thao tác); 4.6 viết lại thành văn, bỏ bảng đối chiếu SQL,
  các bảng sau lùi số (4.8→4.7…). Làm ở bước cuối `tools/bo_muc_cuoi.py`.
- 05/12/2026 (rà logic toàn bộ sơ đồ so với mã): Hình 1.6 thêm UC22 «extend» UC03, thư cho UC10 (mời cư dân) và UC01 (quên mật khẩu);
  Hình 3.2: AI tắt/hỏng → giữ lựa chọn cư dân, thư báo AI lỗi gửi sau khi lưu; Hình 3.5 thêm luật từ khoá và kết quả AI chuyển cho điều phối;
  Hình 1.5 sửa nhãn chuyển trạng thái; ERD/lược đồ quan hệ thêm `PhutPhanHoi`. Kiểm bằng `tools/kiem_tra_so_do.py` (0 lỗi).
