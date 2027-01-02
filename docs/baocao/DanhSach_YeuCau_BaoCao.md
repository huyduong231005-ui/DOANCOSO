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
  `docs/kiem-thu/HoSo_KiemThu.xlsx` (từ 22/12 dựng bằng `docs/kiem-thu/cong_cu/ho_so_kiem_thu.py`).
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

## Góp ý tuần 8 và cấu trúc mẫu của thầy (08/12/2026)
Bảng so sánh mẫu/tiêu chí với bản 05/12: `SoSanh_MauBaoCao_TieuChi_20261208.md`. Bản 05/12 giữ ở `Downloads/BaoCao_DACN_ban05-12.docx/.pdf`.
- Cấu trúc theo `YEUCAUNOIDUNGDOAN`: MỞ ĐẦU (lý do, bối cảnh, mục tiêu, phạm vi, ý nghĩa, cấu trúc) · Ch1 Phân tích yêu cầu ·
  Ch2 Dữ liệu · Ch3 Phân tích thiết kế (use case → lớp → tuần tự → hoạt động → kiến trúc) · Ch4 Xây dựng · Ch5 Kiểm thử và
  triển khai · KẾT LUẬN · TLTK · PHỤ LỤC (phân công/kế hoạch, chạy nhanh, từ điển dữ liệu, tài liệu khảo sát).
  Làm ở bước cuối `tools/cau_truc_mau.py` (chuyển khối theo đề mục, đánh lại số mục/bảng/hình theo vị trí, sửa mọi tham chiếu).
- Quy trình vẽ bằng BPMN 2.0: `tools/bpmn/sinh_bpmn.py` sinh `docs/baocao/bpmn/*.bpmn` (mở được bằng Camunda Modeler/bpmn.io)
  và ảnh qua bpmn-js + Edge (`ve_bpmn.mjs`, cần `npm install` trong `tools/bpmn`). StarUML trên máy không có BPMN nên BPMN
  không có .mdj. Hình 1.1 AS-IS, 1.4 TO-BE, 1.6 thu phí – thanh toán.
- Sơ đồ ngữ cảnh (DFD mức 0) vẽ bằng StarUML DFD (`main.js` thêm DFDDiagram/ExternalEntity/Process/DataFlow).
- Use case: UC16 → "Xử lý sự cố được giao" (include UC15, Báo kết quả xử lý ← extend Đính kèm ảnh; extend Báo hoãn xử lý).
  Bắt đầu, tạm dừng, tiếp tục chỉ còn là bước trong luồng đặc tả. UC20 → "Đối soát thanh toán". Use case chi tiết chỉ giữ 2 (UC03, UC16); đã bỏ
  hình + đặc tả UC19 theo yêu cầu "cần 1, 2 cái thôi".
- Tuần tự vẽ theo ba lớp MVC: «View» trang, «Controller» điều khiển, «Model» dữ liệu + quy tắc nghiệp vụ, «dịch vụ ngoài»
  (mô hình AI, email; chỉ Model gọi). Tên lifeline và thông điệp bằng tiếng Việt, KHÔNG dùng tên lớp/phương thức trong mã.
  Tác nhân cư dân ghi "Người dùng". Thanh toán: gửi xác nhận + duyệt trong một hình, hai khung alt.
- `kiem_tra_so_do.py`: tác nhân (lifeline không có ":") được mở lời gọi mới mà không cần thanh kích hoạt.
- Thêm: kết luận khảo sát (5 nhận định), user story, ví dụ tách bảng 3NF, bảng so sánh phương án công nghệ, tổng hợp ca kiểm thử,
  mục Triển khai. Hình 4.1–4.7 chụp lại trên giao diện mới (4.5, 4.6 ghi ngày 08/12/2026).
- Rút còn 80 trang PDF (từ 89), không thu nhỏ hình, không bỏ sơ đồ:
  - Phụ lục 1–4 tách thành tệp riêng `Downloads/PhuLuc_BaoCao_DACN.docx/.pdf` (`cau_truc_mau.tach_phu_luc`; `cap_nhat_word.ps1`
    xuất PDF bằng phiên Word thứ hai). Bản chính giữ đề mục PHỤ LỤC, danh sách 4 phụ lục và liên kết tới PDF đó → nộp kèm
    hai tệp cùng thư mục. Hai mẫu đơn khảo sát (Hình 1.2, 1.3 cũ) chuyển sang Phụ lục 4 (Hình PL.1, PL.2).
  - Gom hình trang ngang liền nhau để bớt trang dọc gần trống: Hình 1.2 TO-BE + 1.3 trạng thái; 1.4 thu phí + 1.5 ngữ
    cảnh (đặt sau chữ mục 1.4); 3.3 UC16 + 3.4 lớp (đặt sau đoạn mở mục 3.2).
  - Viết tắt vừa một trang (nghĩa gọn một dòng; bỏ URL, UTC vì câu dùng chúng đã viết lại). Mở đầu gọn (cấu trúc đồ án một
    đoạn, bối cảnh/quy mô/mục tiêu/phạm vi ngắn lại). 5.1 gọn hai đoạn liệt kê lỗi; 5.4 Triển khai một đoạn; Bảng 5.4 nới cột.
- Chưa làm: DFD mức 1; sơ đồ hoạt động kỹ thuật sau đặc tả (không bắt buộc).
- Báo cáo tuần 8 (tệp riêng, 5 nội dung): trình bày theo bản tuần 8 của nhóm khác cùng GVHD (`tools/bao_cao_tuan8.py`
  → `Downloads/BaoCao_Tuan8_DACN.docx/.pdf`, 15 trang): bìa, kiểu chữ, mẫu bảng lấy từ báo cáo chính; mục lục, danh
  mục bảng và hình; mục 2 kèm 7 hình kết quả (BPMN TO-BE, ERD, UC tổng quát, tuần tự MVC, kiến trúc, 2 ảnh màn hình),
  mỗi hình có câu dẫn "– Tên: sơ đồ mô tả …" ngay trước, sơ đồ lớn trang ngang; thêm Bảng 2.2 công nghệ và phiên bản.
  Chú thích giữ kiểu nghiêng của mẫu trường (nhóm kia in đậm).
- BPMN TO-BE và thu phí vẽ lại theo cách nhóm kia (`tools/bpmn/sinh_bpmn.py`): hai pool "Người dùng" (chia làn theo vai)
  và "Hệ thống" (chạy tự động); giữa hai pool là luồng thông điệp nét đứt; màu kiểu Bizagi (bắt đầu xanh lá, kết thúc đỏ,
  cổng vàng, tác vụ xanh dương), chữ đen; nhãn cổng đặt trên hình. Có bước "Kiểm tra mô tả, mức nguy hiểm, thợ phù hợp"
  trước cổng "Kết quả kiểm tra?". AS-IS giữ một pool bốn làn.
- Use case tổng quát (Hình 1.6) chỉ gồm tác nhân chính: bỏ tác nhân trừu tượng "Người dùng" và tác nhân phụ (Mô hình AI,
  Dịch vụ email — vẽ ở sơ đồ chi tiết, ghi trong đặc tả). Cư dân, quản lý BQL, kỹ thuật viên nối thẳng UC01; quản trị
  viên kế thừa quản lý. Không đường nào cắt nhau (`kiem_tra_so_do.py` 0 lỗi).
- 08/12/2026 rà văn toàn bài (`tools/ra_van.py`, chạy cuối cùng, dừng nếu câu nguồn không khớp): bỏ chữ chép từ học phần
  ("Theo hướng dẫn của học phần", "sản phẩm tuần 1", "hướng C"); bỏ đoạn "Tên đề tài…" lặp Mở đầu; bỏ câu lặp ý ở TO-BE
  và câu rào đón lặp (giả định SLA, số liệu đo trên kịch bản thử); NFR-01 trỏ "mục 4.7" không có → "Mục 4.2"; Kết luận
  thêm số đo AI và hạn chế. Bảng PL.2 KHÔNG sửa chữ vì chép nguyên phiếu theo dõi tiến độ đã đăng ký.
- 08/12/2026 bố cục (`tools/bo_cuc.py`): gạch đầu dòng lệch dòng ở trình xem của người dùng vì kiểu "Gach dau dong"
  kế thừa thụt dòng đầu của "Noi dung" lại tự đặt thụt treo. Kiểu được làm phẳng (dựa thẳng Normal), mỗi đoạn gạch
  đầu dòng ghi thẳng thụt treo; tài liệu tham khảo sang kiểu "Noi dung treo". Áp cả báo cáo tuần 8. Hai trang dọc chỉ
  có tên mục + một đoạn trước trang ngang (1.2.3, 1.4) nay lên chung trang ngang với hình (`KEO_LEN_TRANG_NGANG`);
  báo cáo còn 78 trang.
- 09/12/2026 học cách vẽ của nhóm cùng GVHD: ba sơ đồ tuần tự (Hình 3.5–3.7, tệp Hinh 3.11/3.13/3.14) thêm đường đời
  «CSDL» :PostgreSQL sau Model, nên đủ ba lớp View – Controller – Model và CSDL; mọi lần đọc, ghi đi qua Model → CSDL.
  Mục 2.3 thêm lược đồ quan hệ dạng chữ (`tools/luoc_do_chu.py`, lấy cột từ `so_do_v2.rd_cols` nên khớp Hình 2.2):
  khoá chính gạch chân, khoá ngoại in nghiêng, căn trái. Chưa thêm kiểu dữ liệu vào Hình 2.2 (khung bảng rộng ra làm
  vỡ các đường nối đặt tay). Báo cáo 79 trang.
- 09/12/2026 kiểu dữ liệu làm bảng riêng ở phụ lục, áp các điểm hay còn lại của báo cáo nhóm cùng GVHD:
  Phụ lục 3 đổi thành "Từ điển dữ liệu, bản số và phụ thuộc hàm" (`tools/tu_dien_du_lieu.py`): bảng cột kiểm toán
  chung, 20 bảng từ điển (Cột | Kiểu dữ liệu | Ràng buộc | Mô tả; kiểu, NULL, PK, FK kèm luật xoá, UNIQUE đọc từ
  luoc_do.json, mô tả viết tay gồm nghĩa từng mã trạng thái và miền CHECK), bảng bản số 21 mối kết hợp đọc thành câu
  (từ `so_do_v2.erd_tong`), bảng phụ thuộc hàm và dạng chuẩn 20 quan hệ (khoá chính → cột còn lại, khoá tự nhiên →
  khoá chính; cột tự tính không xét). Bảng 2.4, 2.5 thêm cột Loại (miền giá trị, liên thuộc tính, liên bộ, liên
  thuộc tính – liên quan hệ, liên bộ – liên quan hệ, thuộc tính tổng hợp, chu trình) qua `tools/bo_sung_bang.py`.
  Bảng 3.3 ghi phiên bản (.NET 10, EF Core 10.0.5, Npgsql 10.0.1, Identity 10.0.5, PostgreSQL 18, Bootstrap 5.3.3,
  jQuery 3.7.1, Ollama 0.40). Thân bài trỏ tới Phụ lục 3 ở 2.2, 2.3, 2.4. Báo cáo 80 trang, phụ lục 19 trang.
- 09/12/2026 báo cáo tuần 8 chỉ gồm 5 nội dung, viết theo báo cáo chính hiện tại, không kể việc đã làm thêm: bỏ mục
  "2.6. Việc làm thêm từ tuần 8"; câu dẫn ERD, tuần tự theo báo cáo chính (BCNF, lưu vào CSDL); Bảng 2.3 chép đủ 7
  chỉ số của Bảng 5.3 (bản cũ thiếu và lệch số 1.000 câu, 500 phản ánh); đoạn kiểm thử theo Bảng 5.1, 5.4; khó khăn
  về BPMN, phụ lục ghi hiện trạng. 16 trang.
- 09/12/2026 góp ý GVHD: bỏ UC15 khỏi use case tổng quát (Hình 3.1), UC15 chỉ còn ở sơ đồ chi tiết UC16 (UC16
  «include» UC15); câu dẫn Hình 3.1 ghi rõ. Thống nhất tên tác nhân theo lớp: cư dân dùng hệ thống là tác nhân
  "Người dùng" (NguoiDung có vai trò Cư dân và dòng CuTru đang hiệu lực) ở use case tổng quát, UC03, hoạt động
  (Hình 3.8), trạng thái (nhãn ND), ngữ cảnh, BPMN TO-BE và thu phí (pool "Tác nhân", làn "Người dùng"), Bảng 1.3,
  1.6 (cột TO-BE), 1.7, 1.8, 1.11, 1.13, 2.2, đặc tả UC03, UC16, Chương 3–5 (`tools/dong_bo_ten.py`, chạy sau
  ra_van, dừng nếu câu nguồn không khớp). UC10 đổi "Quản lý cư trú" theo lớp CuTru, nên phân hệ gọi "khu, toà, căn hộ
  và cư trú". Giữ "cư dân" ở Mở đầu, khảo sát, AS-IS và tên vai trò, tên quyền thật của ứng dụng (Bảng 2.1, 4.1, 4.2).
  Rút gọn vài ô để giữ 80 trang. Báo cáo tuần 8 đồng bộ theo, 16 trang.
- 09/12/2026 báo cáo tuần 8: đưa chỗ người dùng tự sửa trong Word vào `tools/bao_cao_tuan8.py` (bỏ câu "Nhãn của 500
  phản ánh…", bỏ ý BPMN/StarUML và phụ lục tách tệp, bỏ mục "4.2. Nội dung xin ý kiến thầy") rồi dựng lại kèm đổi tên
  "Người dùng". 16 trang. `TUAN8_OUT` cho phép dựng ra tệp khác khi bản cũ đang mở trong Word.
- 09/12/2026 báo cáo chính bỏ hai câu như người dùng đã bỏ ở tuần 8 (`ra_van.SUA`): "nhóm chưa phát phiếu khảo sát
  có số mẫu" (mục 1.2) và "Phản ánh thật có nhãn do AI gắn…" (mục 5.2). 80 trang, 0 lỗi.
- 09/12/2026 văn tự nhiên, học từ báo cáo Nhóm 6 (cùng GVHD) và báo cáo sinh viên công khai: `tools/van_tu_nhien.py`
  (104 câu, chạy sau `dong_bo_ten` qua `ra_van.ap(..., sua)`). Quy tắc: không mở câu bằng "Hình x.y:" hay mã; câu đầy
  đủ chủ – vị, câu dẫn trước danh sách là câu; tách chuỗi dấu chấm phẩy/vế "X thì Y" cụt bằng từ nối (Nếu, Khi, Vì vậy,
  Tuy nhiên); mở chương nối với chương trước; kết luận tách kết quả – hạn chế – hướng phát triển. Giữ số liệu, tham
  chiếu, ngôi "nhóm". Mở đầu và Chương 1 chỉ sửa câu không làm dài dòng (các trang đó đã đầy; bản đầu dài thêm 4 trang).
  80 trang, 0 lỗi, mọi đề mục giữ nguyên số trang.
- 09/12/2026 báo cáo tuần 8 viết lại câu văn theo cùng quy tắc văn tự nhiên (sửa thẳng trong `tools/bao_cao_tuan8.py`:
  bối cảnh, hướng giải quyết, câu dẫn hình, ảnh sản phẩm, đoạn kiểm thử, khó khăn, câu dẫn bảng). Bỏ hai câu đã bỏ ở
  báo cáo chính ("nhóm chưa phát phiếu khảo sát có số mẫu", "Phản ánh thật có nhãn do AI gắn…") vì bản tuần 8 khi đó
  vẫn còn hai câu này. Còn 15 trang (Bảng 2.3 lên cùng trang với Hình 2.7).
- 09/12/2026 Hình 3.5 (tuần tự báo sự cố, AI phân loại): giữ "Mô hình AI" là lifeline «dịch vụ ngoài» riêng (máy chủ
  Ollama gọi qua HTTP; phần xử lý AI của ứng dụng đã nằm trong «Model»). Thông điệp 10 đổi thành "gửi mô tả cần phân
  loại"; thêm alt trong opt: [trả kết quả hợp lệ trong thời gian chờ] / [lỗi hoặc quá thời gian chờ] → "bỏ kết quả AI,
  giữ lựa chọn người dùng". Ghi "thời gian chờ" chứ không ghi số vì Ollama:TimeoutSeconds mặc định 5, máy thử đặt 20.
  `so_do_v2.Seq`: khung lồng luôn nằm gọn trong khung cha. Câu mô tả ở mục 3.3 và báo cáo tuần 8 cập nhật theo.
  Báo cáo chính 80 trang, 0 lỗi; tuần 8 15 trang.
- 14/12/2026 theo rà soát mã web: (1) câu hoàn tiền ở mục 1.3.3 sửa thẳng trong Word (đoạn "Vòng đời hoá đơn…"): "…hoá
  đơn lùi về Trả một phần, Đã phát hành hoặc Quá hạn; hoá đơn lập sai thì hoàn hết rồi huỷ." (mã không còn đưa hoá đơn
  sang Đã hoàn tiền). Đồng bộ `tools/cau_viet_lai.py`. (2) định nghĩa "giao lại" của KPI-7 = dòng lịch sử "Giao cho …"
  do quản lý thực hiện: không có trong bản Word hiện tại, chỉ sửa `tools/build_report.py`. Sao lưu Word trước khi sửa ở
  scratchpad phiên 14/12. 80 trang, mọi đề mục giữ nguyên số trang.
- 14/12/2026 (tiếp) sửa mọi chỗ báo cáo lệch với mã sau rà soát, tìm bằng đọc toàn văn ba file Word: Bảng 1.10 KPI quá hạn
  (Tạm dừng chỉ tính khi đã quá hạn trước lúc dừng); Bảng 1.8 BR-SC-12 (thợ bị khoá tài khoản không được tự giao);
  Bảng 3.3 phiên bản Identity/EF 10.0.16, Npgsql 10.0.4; Bảng 5.1 kiểm thử tự động 14 nhóm 174/174; đoạn cuối mục 5.1
  thêm đợt rà soát mã 14/12 (10 lỗi, mỗi lỗi một kiểm thử); Kết luận 174; Phụ lục PL.21 "6 đã hoàn tiền (không còn
  dùng)". Hồ sơ kiểm thử: sheet Kiểm thử tự động 174 dòng ngày 14/12, thêm sheet "Lỗi rà soát mã 14-12". Đồng bộ
  gon_bao_cao, o_bang_cuoi, ra_van, cau_truc_mau, van_tu_nhien, cau_cuoi, thu_phi_data, tu_dien_du_lieu (mô phỏng
  pipeline cho đoạn 5.1 ra đúng chữ trong Word). Không sửa báo cáo tuần 8 (ảnh chụp tiến độ tuần 8) và Bảng 4.4 (kết
  quả thử trình duyệt 18/11). 80 trang, 112 đề mục/bảng/hình giữ nguyên trang; phụ lục 19 trang; kiem_loi_bao_cao 0 lỗi.
- 15/12/2026 sau khi làm lại toàn bộ giao diện web (bản cũ sao lưu ở D:\SaoLuu_GiaoDien_DOANCOSO_20261215) và rà lỗ
  hổng: sửa thẳng trong Word, giữ định dạng run. (1) Hình 4.1–4.7 chụp lại trên giao diện mới bằng `chup_man_hinh.py`
  (vùng `.app-main`, luôn giao diện sáng; dừng nếu trang không có mã căn/hoá đơn/yêu cầu mà chú thích nêu), thay ảnh tại
  chỗ, vừa khung cũ nên không ảnh nào cao hơn; chú thích Hình 4.5, 4.6 đổi ngày 15/12/2026. (2) Bảng 3.3 dòng Trình
  duyệt: "HTML, CSS và JavaScript do nhóm tự viết; jQuery 3.7.1, Chart.js 4.4.1" (đã bỏ Bootstrap). (3) Bảng 5.1, đoạn
  cuối mục 5.1 và Kết luận: 176 kiểm thử tự động; mục 5.1 thêm câu ngày 15/12 (tìm kiếm không phân biệt hoa thường, tiêu
  đề bảo mật chống nhúng trang). Để không tràn trang, bỏ vế "danh sách đầy đủ có trong hồ sơ kiểm thử" ở đoạn trước
  (mở đầu Chương 5 đã nói). 176/176 đạt cả trên bộ nhớ và PostgreSQL. Hồ sơ kiểm thử: sheet Kiểm thử tự động 176 dòng
  ngày 15/12, giữ sheet "Lỗi rà soát mã 14-12". Đồng bộ ra_van, cau_truc_mau, cau_cuoi, van_tu_nhien. 80 trang, mọi đề
  mục/bảng/hình giữ nguyên trang; phụ lục 19 trang; kiem_loi_bao_cao 0 lỗi.
- 15/12/2026 (lần 2) sau khi sửa quét QR, nút quay vòng, báo sự cố chạy nền và thêm hiệu ứng: sửa thẳng trong Word, giữ
  định dạng run (`scratchpad/bc15/sua_15_12b.py`). Bảng 5.1 "Kiểm thử tự động (15 nhóm) 189/189"; câu ngày 15/12 ở mục
  5.1 thêm "tạo mã VietQR ngay trên máy chủ để mã hiện cả trong PDF", 189 kiểm thử; Kết luận 189. 189/189 đạt trên bộ
  nhớ và PostgreSQL. Hồ sơ kiểm thử: sheet Kiểm thử tự động 189 dòng, nhóm mới "Mã VietQR" (thêm vào
  `ho_so_kiem_thu.NHOM_TU_DONG`). Đồng bộ cau_truc_mau, cau_cuoi. Luồng báo sự cố chạy nền sửa ở lần 3 (dưới). 80
  trang, mọi đề mục/bảng/hình giữ nguyên trang; kiem_loi_bao_cao 0 lỗi. Không sửa báo cáo tuần 8.
- 15/12/2026 (lần 3) báo sự cố nay lưu ngay theo lựa chọn của người dùng, AI phân loại và điều phối chạy nền
  (`scratchpad/bc15/sua_15_12c.py`, sửa thẳng trong Word). Người dùng nhắc quy ước: sơ đồ hoạt động chỉ ba làn theo
  ba lớp MVC (View, Controller, Model), tác vụ nền là việc của Model, AI mặc định bật nên không có nhánh "AI đang
  bật?". (1) Hình 3.8 (so_do_v2 `activity_ai`) vẽ lại 3 làn Trang báo sự cố (View) / Điều khiển báo sự cố
  (Controller) / Yêu cầu sự cố (Model): Controller kiểm tra, Model tính hạn và lưu, Controller đưa vào hàng đợi, rẽ
  nhánh song song (người dùng xem ngay; Model gọi AI, giữ/gộp lựa chọn, chưa ai tiếp nhận mới cập nhật và điều phối,
  AI lỗi thì báo quản trị). (2) Hình 3.5 (`seq_bao_su_co`) bỏ lifeline Tác vụ nền và khung opt [AI đang bật];
  Controller gửi Model lời gọi không chờ "đưa vào hàng đợi phân loại" (mũi tên đầu hở), thanh của Model kéo tới hết
  phần chạy nền (`Seq.xong`). `kiem_tra_so_do` không đòi trả về và cho thanh bên nhận dài hơn bên gọi với lời gọi
  không chờ (đúng mô tả "lời gọi đồng bộ có trả về"). (3) Đặc tả UC03: 1 nhập – 2 lưu – 3 thấy ngay chi tiết – 4 AI
  phân loại – 5 điều phối; luồng thay thế đổi số bước tương ứng. Ngoại lệ "gửi trùng trong 2 phút" KHÔNG đưa vào vì
  Bảng 3.1 đã kín trang. (4) Đoạn mở 3.3 thêm "mũi tên đầu hở là lời gọi không chờ trả lời"; đoạn Hình 3.5, 3.8 viết
  lại; Bảng 3.3 "Năm tác vụ chạy nền … phân loại, điều phối sự cố mới"; bảng tác nhân dòng Tác vụ nền thêm "phân loại
  sự cố mới" (bỏ "theo ngày lập phí của toà" để hàng giữ 5 dòng cuối trang 14); NFR-04 "gửi yêu cầu dưới 1 giây, AI
  và email chạy nền", Bảng 5.4 "Đạt: AI khoảng 2 giây; gửi yêu cầu khoảng 20 ms". Đồng bộ gon_bao_cao, dong_bo_ten,
  build_report, van_tu_nhien; dựng lại BaoCao_DACN_v2.mdj. `cap_nhat_word.ps1` dọn cả tiến trình `wps` (máy này WPS
  nhận COM Word.Application, trước để sót WPS chạy ngầm giữ khoá file). 80 trang, mọi đề mục/bảng/hình giữ nguyên
  trang; kiem_tra_so_do 0 lỗi trên 19 sơ đồ; kiem_loi_bao_cao 0 lỗi. Không sửa báo cáo tuần 8.
- 15/12/2026 (lần 4) người dùng yêu cầu vẽ lại Hình 3.9 theo cùng quy ước (`scratchpad/bc15/sua_15_12d.py`). So_do_v2
  `activity_dieu_phoi`: 3 làn View/Controller/Model; làn Model giữ các nhánh điều phối (nguy hiểm → báo quản lý điều
  người; mô tả mơ hồ → hỏi lại; không có thợ → báo quản lý phân công; giao thợ, khẩn cấp thì báo cả quản lý), làn
  View/Controller là luồng song song có nút bắt đầu riêng: trang hỏi Controller mỗi 2 giây, Controller kiểm tra hàng
  đợi, xong thì tải lại trang chi tiết. Ảnh thay tại chỗ vừa trang dọc (453×295pt, cũ 453×493pt; `thay_anh` giữ hướng
  trang của khung cũ). Đoạn 3.4: "Hình 3.9 là phần điều phối trong Model; cùng lúc, trang chi tiết hỏi Controller mỗi
  2 giây và tự tải lại khi phân loại xong." Đồng bộ van_tu_nhien; dựng lại BaoCao_DACN_v2.mdj. 80 trang, mọi đề
  mục/bảng/hình giữ nguyên trang; kiem_tra_so_do 0 lỗi; kiem_loi_bao_cao 0 lỗi. Không sửa báo cáo tuần 8.
- 15/12/2026 (lần 5) rà mọi sơ đồ hoạt động theo quy ước 3 lớp. Sơ đồ hoạt động UML của hệ thống chỉ có Hình 3.8,
  3.9, đều đã 3 làn View/Controller/Model. Hình 1.1, 1.2, 1.4 là BPMN quy trình nghiệp vụ (bpmn/sinh_bpmn.py): pool,
  làn là bên tham gia nghiệp vụ, hệ thống là hộp đen, nên giữ làn theo vai trò, không chia MVC; không hình nào có nhánh
  "AI đang bật?". Sửa Hình 1.2 (TO-BE) cho khớp luồng chạy nền: "Lưu yêu cầu, áp luật nguy hiểm, tính hạn" trước,
  "Phân loại bằng AI (chạy nền)" sau (trước đây AI rồi mới lưu); ảnh cùng kích thước nên thay tại chỗ giữ khung
  (`scratchpad/bc15/sua_15_12e.py`). Ảnh "Hinh B2" cũng là hình của báo cáo tuần 8 nhưng tệp báo cáo tuần 8 không dựng
  lại. 80 trang, mọi đề mục/bảng/hình giữ nguyên trang; kiem_loi_bao_cao 0 lỗi.
- 15/12/2026 (lần 6) rà ba sơ đồ tuần tự theo quy ước 3 lớp: Hình 3.5, 3.6, 3.7 đều có lifeline «View», «Controller»,
  «Model», «CSDL» và dịch vụ ngoài, không khung "AI đang bật". Đối chiếu mã: Hình 3.6 khớp JobsController.Resolve (tìm
  trong việc của mình, chuyển Đã xử lý qua lớp quy trình, gửi thư người báo sau khi lưu). Hình 3.7 sửa bước kiểm tra lúc
  gửi xác nhận theo Tenant/InvoicesController.SubmitPayment: "đọc hoá đơn của căn mình, các xác nhận đang chờ" → "kiểm
  tra tổng chờ duyệt + số tiền ≤ còn nợ" (trước ghi "số tiền ≤ còn nợ"); đoạn mô tả Hình 3.7 sửa tương ứng
  (`scratchpad/bc15/sua_15_12f.py`, ảnh vừa khung ngang 523×430pt). Bỏ hàm `seq_dieu_phoi` (Hình 3.12 bỏ dở, không
  vào báo cáo, lifeline sai quy ước). Đồng bộ van_tu_nhien; dựng lại BaoCao_DACN_v2.mdj. 80 trang, mọi đề mục/bảng/hình
  giữ nguyên trang; kiem_tra_so_do 0 lỗi; kiem_loi_bao_cao 0 lỗi.
- 15/12/2026 (lần 7) rà dấu hiệu văn kiểu AI bằng skill `dau-hieu-van-ai` (theo Wikipedia:Signs_of_AI_writing): quét
  tự động cả bảng và đọc tay phần văn xuôi; nhịp câu, dấu câu và 13 nguồn tham khảo đều ổn. Sửa 4 câu
  (`scratchpad/bc15/sua_15_12g.py`): 1.1.3 câu khái quát không nguồn "Các phần mềm quản lý toà nhà thương mại hiện nay
  đều có… phần lớn vẫn do nhân viên làm thủ công" → "Một số phần mềm quản lý toà nhà có cổng cư dân và phiếu yêu cầu,
  nhưng người phân loại, xếp ưu tiên và chọn thợ vẫn là nhân viên."; bỏ ba câu mở bằng "Ngoài ra," (2.5.3 "Một khung
  nhìn còn tính lại…", 4.5.2 "Bảng chuyển trạng thái cũng được kiểm tra…", 5.1 "Khi đối chiếu sơ đồ với mã nguồn…").
  Đồng bộ build_report, noi_dung_ch2, gon_bao_cao (CAU_56_CAP), van_tu_nhien. 80 trang, mọi đề mục/bảng/hình giữ
  nguyên trang; kiem_loi_bao_cao 0 lỗi; quét lại 0 dấu hiệu. Không sửa báo cáo tuần 8.
- 15/12/2026 (lần 8) làm nhóm A của `Downloads/SUA_BAO_CAO.md` (đã lọc: 1.1, 1.3, 1.4 file chẩn đoán sai so với mã;
  2.1, 2.2 đã có; bỏ 1.8 script CSDL theo ý người dùng). Bản chính (`scratchpad/bc15/sua_15_12h.py`, `…l.py`, `…m.py`):
  ERD Hình 2.1 và lược đồ Hình 2.2 thêm `/TongTien` (so_do_v2 ATTR HOA_DON; dựng lại cả bộ, kiem_tra_so_do 0 lỗi,
  BaoCao_DACN_v2.mdj), lược đồ dạng chữ HoaDon thêm `/TongTien`; 5.2 ghi "…thành phố Huế (Phụ lục 5)." (chương 5 không
  còn dòng trống: thêm một dòng là Bảng 5.3 tách trang, lên 81 trang); danh sách phụ lục đổi tên Phụ lục 2, thêm Phụ lục
  5. Phụ lục (`…i.py`, `…l.py`): PL.21 TinhTrangCanHo (không có mã 2 vì "đang ở" suy từ CuTru), LoaiHoaDon (mã 1 tiền
  cọc đã gộp vào phát sinh, migration BqlKhuToaCanCuDan), TrangThaiHoaDon (6 không còn dùng: hoàn tiền về còn nợ), CuTru
  CanHoId ghi điều kiện hai khoá duy nhất (UX_CuTru_DaiDien, UX_CuTru_DangO); PL.2 tuần 4 "2 chi tiết UC03, UC16"
  (PL.2 chép từ phiếu tiến độ đã nộp, phiếu vẫn ghi 4; người dùng chọn giữ "2 chi tiết"), tuần 10 Đang thực hiện; Phụ lục 2 thêm kịch bản demo 7
  bước theo chữ trên giao diện; Phụ lục 5 cách chọn, che, gán nhãn bộ 500 phản ánh Huế (theo ml/thuc_te và
  ml/train/build_suco6.py). Đồng bộ so_do_v2, tu_dien_du_lieu, o_bang_cuoi, cau_truc_mau (KICH_BAN, PL5), ra_van.
  80 trang, mọi đề mục/bảng/hình giữ nguyên trang; phụ lục 19 trang; kiem_loi_bao_cao 0 lỗi. Không sửa báo cáo tuần 8.
- 16/12/2026 (lần 9) làm nhóm B của `Downloads/SUA_BAO_CAO.md`, chỉ ở phụ lục (`scratchpad/bc15/sua_15_12n.py`), không
  theo cách file đề xuất vì đối chiếu mã thấy khác: 1.1 PL.24 giữ (0,n) vì yêu cầu có thể có hoá đơn đã huỷ và hoá đơn
  lập lại (UX_HoaDon_SuaChua_MoiYeuCau chỉ xét hoá đơn chưa huỷ); lỗi thật là PL.21 HoaDon.YeuCauBaoTriId ghi
  "UNIQUE" thiếu "(có điều kiện)" — sửa ô và sửa luật ở tu_dien_du_lieu.rang_buoc (điều kiện "cột khác rỗng" không
  tính, còn điều kiện khác thì ghi). 1.3 không thêm YeuCauBaoTriId → HoaDonId, (CanHoId, Ky) → HoaDonId vì chỉ đúng
  trên một phần dòng; đoạn trước Bảng PL.25 thêm câu giải thích đó là ràng buộc, không phải phụ thuộc hàm. 1.4 không
  thêm bảng LOAI_SU_CO; PL.21 LoaiSuCo ghi loại 0–3 giao cho thợ nào, bảng ghép đặt trong mã
  (MaintenanceDispatcher.RoleFor), ai giữ vai trò thợ nằm ở NguoiDung_VaiTro. Bản chính không đổi (80 trang); phụ lục
  19 → 20 trang do hai ảnh mẫu ở Phụ lục 4 dồn sang trang sau; kiem_loi_bao_cao 0 lỗi.
- 16/12/2026 (lần 10) làm nhóm E của `Downloads/SUA_BAO_CAO.md`, toàn bộ ở tệp phụ lục vì chương 5 hết chỗ
  (`scratchpad/bc15/sua_15_12o.py`; nội dung ở cau_truc_mau: PL5_LUAT, PL5_MA_TRAN, PL5_LOI, PL5_NGUY_HIEM, PL6). Số đo
  lại từ kết quả đã lưu của qwen3-suco7 (ml/do_luat.py, ml/results_suco6/*/detail_qwen3-suco7.jsonl), cột "AI và luật"
  trùng Bảng 5.3. Phụ lục 5 đổi tên "Bộ phản ánh thật và phân tích kết quả AI": Bảng PL.26 luật riêng / AI riêng / AI
  và luật cho phát hiện nguy hiểm (3.2; luật không phân loại sự cố nên không có cột luật cho loại), Bảng PL.27 ma trận
  nhầm lẫn bộ 1.000 câu, ba lỗi loại chính và ca nguy hiểm bị sót, báo động giả (3.3; "tỉ lệ việc tự giao được giữ" cần
  dữ liệu vận hành thật, không đo). Phụ lục 6 mới "Nguồn gốc thư viện, mô hình và dữ liệu", Bảng PL.28 (3.6): thư viện,
  mô hình, dữ liệu thật hay mô phỏng; 587 câu thật trong train_suco7 + val_suco7 (529 + 58, đếm bằng khớp chữ với
  thuc_te/bo_thuc_te.jsonl). Không ghi dòng "mã nguồn nhóm viết hay AI sinh" (người dùng chọn). Bản chính chỉ đổi danh sách
  phụ lục ở trang 80 (80 trang, các trang khác không đổi); phụ lục 20 → 22 trang; kiem_loi_bao_cao 0 lỗi.
- 16/12/2026 (lần 11) theo yêu cầu: "nhóm rà tay 100 câu" thành "nhóm đã đọc và rà lại" ở mọi chỗ đang dùng (đoạn mô tả
  Phụ lục 5, ô Bảng PL.28; bản chính không có chỗ nào). `scratchpad/bc15/sua_15_12p.py`, cau_truc_mau (MO_TA_PL5, PL6).
  Không sửa báo cáo tuần 8. Phụ lục 22 trang, bản chính 80 trang, kiem_loi_bao_cao 0 lỗi.
- 16/12/2026 (lần 12) gộp chỗ phụ lục lặp bản chính (người dùng duyệt 5 chỗ; `scratchpad/bc15/sua_15_12q.py`, `…r.py`,
  `…s.py`): (1) đoạn sau Bảng PL.26 bỏ "bắt thêm 8 ca… 1 báo động giả" và "luật xây dựng, đo trên chính các bộ" (đã ở
  5.2); (2) bỏ Phụ lục 6 và Bảng PL.28 (trùng đoạn Công cụ ở Phụ lục 1, bảng kiến trúc, 5.2), ý mới duy nhất "587 phản
  ánh thật khác trong dữ liệu huấn luyện" đưa vào đoạn mô tả Phụ lục 5; danh sách phụ lục ở bản chính bỏ dòng Phụ lục
  6; (3) 5.4 bỏ câu lần chạy đầu và biến môi trường (đã ở Phụ lục 2; bỏ cặp tương ứng trong van_tu_nhien); (4) Phụ lục
  4 bỏ câu không cho ghi âm (đã ở Bảng 1.2); (5) đoạn trước Bảng PL.25 rút câu cột tự tính thành "Bảng không xét cột
  tự tính (mục 2.4)". Thêm: rút ví dụ ở đoạn cuối và hai lỗi cuối Phụ lục 5 để phụ lục không còn trang lẻ. Giữ có chủ
  ý: cột "AI và luật" ở Bảng PL.26, kịch bản demo, tên bảng từ điển dữ liệu. Bản chính 80 trang (chỉ trang 77, 80
  đổi), phụ lục 22 → 21 trang, kiem_loi_bao_cao 0 lỗi.
- 16/12/2026 (lần 13) nhóm D, người dùng chỉ chọn 4.4, 4.5, 4.6 (`scratchpad/bc15/sua_15_12t.py`). 4.4: bìa thêm
  "– Lớp: 23DTHE1" cho từng người (bỏ quy ước cũ "bìa không ghi lớp"; build_report.fill_cover), thêm trang phụ bìa
  cùng nội dung ngay sau bìa (gon_bao_cao.them_phu_bia, gọi cuối sua_bao_cao_v2 trước khi tách phụ lục; trang không
  đánh số). 4.5: tài liệu tham khảo thành một danh sách theo thứ tự từ điển, bỏ dấu khi so (gon_bao_cao.khoa_abc;
  xep_tai_lieu(abc=True) chạy lượt cuối, đánh lại mọi [n] kể cả phần phụ lục; kiem_loi_bao_cao kiểm theo thứ tự này).
  Đổi số: AXELOS 3→1, Bộ Xây dựng 1→2, Codd 4→3, Dettmers 5→4, Elmasri 6→5, Hu 7→6, Microsoft 8→7, OMG 9→8, Ollama
  10→9, PostgreSQL 11→10, Quốc hội 2→11; Qwen 12, Wiegers 13 giữ. 4.6: "KẾT LUẬN" → "KẾT LUẬN VÀ KIẾN NGHỊ" (cau_truc_mau),
  câu cấu trúc đồ án "kết luận và kiến nghị". PDF 80 → 81 trang chỉ do trang phụ bìa; phần nội dung vẫn đánh số tới
  71, không trang nào dời; phụ lục 21 trang; kiem_loi_bao_cao 0 lỗi.
- 16/12/2026 (lần 14) BR-TP-04 thêm ngoại lệ theo mã đã sửa (InvoiceGenerator.ApplyLateFeesAsync, test L14): "xác nhận
  thanh toán cư dân gửi trong thời gian ân hạn mà BQL chưa duyệt thì chưa bị cộng". Sửa tại chỗ trong Word (sao lưu ở
  scratchpad `BaoCao_DACN_truoc_BR-TP-04_20261216.docx`), đồng bộ o_bang_cuoi và thu_phi_data. PDF 81 → 82 trang: từ
  Chương 3 trở đi dời một trang; người dùng chấp nhận 82 trang. Không ghi trần 8% vào BR-TP-04 vì RBTV Chương 2 và từ
  điển ở phụ lục vẫn ghi 0–100% (đúng CHECK trong CSDL; trần 8% chỉ đặt ở form). Phụ lục 21 trang.
- 22/12/2026 bước 6 bàn giao (use case, sơ đồ), chưa sửa Word. Người dùng chốt: gộp use case, giữ mã cũ (UC06 gồm UC07, UC15 là
  một bước của UC16, thêm UC23–UC26); đăng nhập bỏ khỏi hình, ghi ở tiền điều kiện; một hình phân hệ sự cố thay hai hình UC03,
  UC16; tuần 11 có trong cả use case và ERD (25 bảng). BPMN TO-BE đổi từ hai pool sang một pool nhiều làn. Chữ cần sửa trong
  Word liệt kê ở `Buoc6_TruyVet_UseCase.md` mục 7.
- 22/12/2026 (tiếp) người dùng yêu cầu đổi cột năm bảng tuần 11 sang tiếng Việt: migration `Tuan11TenCotTiengViet`, Hình 2.1,
  2.2, 3.8 dựng lại theo tên mới. Bảng tên cũ → mới, khoá ứng viên ở `Buoc6_TruyVet_UseCase.md` mục 8; đối chiếu nhận xét
  của thầy ở mục 9. Khi sửa Word (bước 8) dùng tên cột mới cho từ điển dữ liệu và phụ thuộc hàm.
- 22/12/2026 bước 7 bàn giao (hồ sơ kiểm thử, Bảng 5.2), chưa sửa Word. Nguồn số 33, 157, 189, bảng ánh xạ 9 lỗi mức cao với 8 dòng
  Bảng 5.2 và các câu cần sửa trong Word ở `docs/kiem-thu/Buoc7_HoSoKiemThu.md`. Hồ sơ cũ `HoSo_KiemThu.xlsx` thay bằng bản năm trang.
- 22/12/2026 bước 8 bàn giao: sửa trên bản sao `D:/Downloads/BaoCao_DACN_sua_tuan8` bằng `tools/sua_buoc8.py`, `sua_buoc8_pl.py` (hai file gốc ở Downloads giữ nguyên;
  chưa đưa vào `sua_bao_cao_v2.py`, đừng dựng lại từ công cụ cũ). Đánh số lại: Hình 3.2 là phân hệ sự cố, tuần tự 3.4–3.6, hoạt động 3.7–3.8, triển
  khai 3.9; phụ lục PL.24–28 là năm bảng tuần 11, PL.29 bản số, PL.30 phụ thuộc hàm, PL.31–32 AI, PL.33–34 kiểm thử (Phụ lục 6 mới). Mã trong thân bài
  dùng dấu nối không ngắt dòng, cột mã và cột tên nới đủ rộng. Người dùng sửa tay bản nào thì sửa tiếp trên bản đó.
- 29/12/2026 theo yêu cầu "Sửa cả A, B, C" (kết quả rà sâu ở `D:/Downloads/RaSau_BaoCao_PhuLuc_20261229.md`), sửa trên bộ
  nộp `Downloads/NopDoAn_DACN_Nhom6_20261227/1_BaoCao` (sao lưu `Downloads/SaoLuu_BoNop_20261229_truoc_ra_sau`; script
  scratchpad `sua_sau.py`). Đã sửa đủ 10 lỗi sai, 12 chỗ trùng lặp và các dấu hiệu văn AI. Chạy lại kịch bản 4.5.1 ngày
  29/12 trên CSDL tạm (yêu cầu YC-202612-0128, Bảng 4.5 và Hình 4.3 mới), chụp lại Hình 4.5–4.7 (4.7 kỳ 01/10–29/12, cắt
  sau bảng "Theo toà"). Bản chính 88 → 86 trang PDF, phần nội dung đánh số tới 74; phụ lục 30 trang. kiem_loi_bao_cao còn
  6 mục, đều là báo nhầm có từ trước (mã ở chú thích/bảng, tên DaXoa, BanNhap, DaHoanTien). Chưa sửa nhóm D (trình bày).
- 29/12/2026 theo yêu cầu "Sửa mục D" (cùng tệp rà sâu; sao lưu `Downloads/SaoLuu_BoNop_20261229_truoc_muc_D`; script
  scratchpad `sua_d.py`). Hình 2.1 vẽ HO_SO_THO đúng thực thể yếu (viền kép, thêm một câu ở mục 2.2); BPMN AS-IS thêm luồng
  tổng hợp báo cáo cuối tháng; TO-BE thêm lối "Quản lý xử lý trước" khi người dùng chưa trả lời; sơ đồ ngữ cảnh thêm luồng
  trả lời câu hỏi, báo chưa khắc phục, kích hoạt. FR05, FR06, US04 thành Must. Thêm tài liệu [8] neoHome, đánh số lại còn
  14 mục. Đổi NguoiDuyet, LichKiemTra.NguoiTao/NguoiHoanThanh thành varchar(36) (migration KieuCotNguoiThucHien), dựng lại
  TaoCSDL.sql, hồ sơ kiểm thử (319/319, 33/33, mã băm 0b68df44edff), zip mã nguồn, 6_SoDo, ảnh trong slide. Chưa sửa: chữ
  trong ERD, lược đồ, sơ đồ lớp còn nhỏ (cần A3 gấp hoặc tách hình); khoảng trống trước trang ngang (tr.10, 41, 53);
  số trang so với "không quá 50"; CV từng người.
- 29/12/2026 người dùng chọn "Làm trang A3": Hình 2.1, 2.2, 3.3 nằm trên trang A3 ngang (trang in 28, 30, 46), ảnh to
  hơn 1,56 lần. Sao lưu `Downloads/SaoLuu_BoNop_20261229_truoc_a3`; script scratchpad `sua_a3.py`. Vẫn 86 trang.
- 30/12/2026 theo yêu cầu "test từng cái chạy ổn rồi thì cập nhật lại báo cáo": bộ nộp mới `Downloads/NopDoAn_DACN_Nhom6_20261230`,
  sửa tại chỗ từ bản 20261227 (bản cũ giữ nguyên). Thêm hợp đồng cư dân: 20 thực thể, 24 bảng, BR-CD-03, FR-19, UC25, RB17, LB17, LB18,
  Bảng PL.9 và PL.33; vẽ lại Hình 1.5, 2.1, 2.2, 3.1, 3.3; chụp lại toàn bộ Hình 4.1–4.8 theo giao diện mới (Hình 4.2 mới, các hình sau lùi
  một số). Kiểm thử chạy lại trên mã băm d7fc0db4ee9b: 352/352 lượt (237 ca), trình duyệt 33/33. Dựng lại TaoCSDL.sql, hồ sơ kiểm thử, zip
  mã nguồn, 6_SoDo, slide. Hướng dẫn sử dụng sửa tại chỗ, không dựng đè bằng `huong_dan_su_dung.py`. Bản chính 88 trang PDF, phần nội dung
  đánh số tới 76; phụ lục 31; hướng dẫn 28. Dòng "Hợp đồng thuê căn" ở Bảng 1.4 là giả định, chưa khảo sát. Video demo chưa quay lại.
- 30/12/2026 theo yêu cầu "Cập nhật bộ nộp": bộ mới `Downloads/NopDoAn_DACN_Nhom6_20261230_v2`, sửa tại chỗ từ bản 20261230 (bản cũ giữ
  nguyên), theo giao diện commit 1ba188e. Hướng dẫn sử dụng thay 25 hình và 6 câu; Hình 4.1–4.8 của báo cáo không đổi vì các trang đó
  không đổi. Kiểm thử chạy lại trên mã băm 7c9c91fc0eb4: 362/362 lượt (242 ca, 28 nhóm), trình duyệt 33/33; sổ lỗi thêm GD-03, GD-04.
  Số trang giữ nguyên 88/31/28. TaoCSDL.sql, sơ đồ, mô hình không đổi. Video demo chưa quay lại.
- 31/12/2026 theo thông báo nộp cuối của thầy (7 thư mục, bảng tiếp thu góp ý): bộ nộp mới ở `Downloads/NHOM_06_QUAN_LY_VAN_HANH_CHUNG_CU`,
  bản `NopDoAn_DACN_Nhom6_20261231` giữ nguyên. Hình 3.2 bỏ thao tác nhập liệu (góp ý tuần 8), Hình 3.7 thêm hai bước nhập,
  Hình 3.2 và 3.8 thêm nhánh AI nghi nguy hiểm, Hình 3.1 nối Dịch vụ email với UC06, UC10, UC13. Bảng 3.1, mục 3.1.1, 3.1.2, 3.4 sửa theo.
  Báo cáo vẫn 88 trang, mọi đề mục, bảng, hình giữ nguyên trang. Slide 7, 10, 12–15 sửa. Video quay lại bản ngắn (`quay_demo.py --ngan`).
- 31/12/2026 theo yêu cầu "nộp bộ AI mới, đã rà nhãn": thêm một đoạn ở mục 5.2, một ý ở Kết luận, hai đoạn ở Phụ lục 5 về mức nghi nguy hiểm
  (64/84 → 70/84, nhầm 4 → 8/122); đề mục 5.3 lùi từ trang 73 sang 74, vẫn 88 trang; phụ lục 31 trang.
- 31/12/2026 rà bộ nộp lần cuối: hướng dẫn sử dụng sửa ba tên mục cho đúng thanh bên của cư dân; phụ lục thêm VaiTro vào câu về cột Identity,
  tuần 10 khoá phiên bản 31/12; lời cam đoan ngày 31/12. Số trang 88/31/28 giữ nguyên.
- 02/01/2027 theo yêu cầu "Sửa hết" (danh sách `Downloads/RaSoat_BoNop_DACN_20270102.md`): sửa tại chỗ bộ `NHOM_06_QUAN_LY_VAN_HANH_CHUNG_CU`, bản trước khi sửa
  ở `Downloads/SaoLuu_BoNop_20270102_truoc_sua`. Bỏ Hình 3.2 use case chi tiết nên lớp thành 3.2, tuần tự thành 3.3–3.6 (thanh toán tách gửi xác nhận và
  duyệt/từ chối), 3.7–3.9 giữ số; vẽ lại mọi sơ đồ; Hình 4.3 chụp trên dữ liệu mẫu. HoaDon 2NF nên 22/24 BCNF; thêm LB19–LB21. Từ chối thanh toán bắt buộc
  có lý do (TD-262). Kiểm thử mã băm 97013919ab7f: 389/389 lượt (262 ca), trình duyệt 33/33. Bìa và cam đoan đổi sang 2027. Ảnh trong PDF báo cáo thay bằng bản
  gốc sau khi xuất (WPS hạ còn 200 dpi). Số trang 88/31/28 giữ nguyên. Bảng tiếp thu 32 ý: 28 đã sửa, 2 một phần, 2 chưa.
- 02/01/2027 theo yêu cầu "rà lại toàn bộ một lần nữa, quay demo giống thao tác máy tính thật": Bảng 4.4 hai dòng lập bù, phí trễ lấy theo lần chạy hiện tại;
  mục 3.3 tả lại khung break; Bảng PL.2 tuần 4 bỏ use case chi tiết; kịch bản bảo vệ trả lời đúng 22/24 BCNF. Mã sửa thêm DC-02 (lăn chuột làm đổi số tiền),
  DC-03 (chữ tiếng Anh trong nhật ký AI), DC-04 (phím Tab ở trang đăng nhập); mục 5.1 thành 68 mục. Video quay liền một mạch trên Chrome thật bằng
  `docs/demo/cong_cu/quay_may_that.py`.
- 02/01/2027 (chiều) theo yêu cầu "Làm luôn" bốn việc tăng bằng chứng: kiểm thử tự chạy trên GitHub, so AI với cách chỉ dùng từ khoá, đo tải có thao tác ghi, bộ dùng thử
  cho người thật. Mục 5.1 thêm đoạn đo tải, mục 5.2 thêm đoạn so từ khoá, Phụ lục 5 thêm Bảng PL.31 nên ma trận nhầm lẫn thành PL.32, hai bảng kiểm thử thành PL.33,
  PL.34. Kiểm thử 264 ca, 391 lượt; mục 5.1 thành 71 mục (TA-01 cấp trùng số, TA-02 chữ nhạt, DC-05 tên vai trò tiếng Anh). Báo cáo 89 trang (đánh số tới 79), phụ lục 32.
  Bộ dùng thử ở `Downloads/BoDungThu_DACN`, chưa có người thử; có kết quả thì sửa NFR-07 ở Bảng 5.5, mục 5.3, Kết luận, slide 16–17, bảng tiếp thu ý 21.
