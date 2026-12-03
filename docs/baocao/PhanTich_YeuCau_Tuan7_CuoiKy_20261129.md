# Phân tích yêu cầu từ tuần 7 đến cuối kỳ (29/11/2026)

Tài liệu theo dõi nội bộ, không đưa vào báo cáo. Cột "Nguyên văn" chép đúng ghi chú, kể cả lỗi gõ.

Nguồn đối chiếu: ghi chú của nhóm; "CÁC NỘI DUNG CẦN NGHIÊM TÚC BÁM SÁT.docx" (thầy); "[4] Huong dan viet DACN.doc"
(khoa); phiếu theo dõi tiến độ; `RaSoat_GopY_GV_Tuan6_20261124.md`; bản Word/PDF dựng 27/11; mã nguồn; `ml/results*`.

Trạng thái: **Đạt** / **Một phần** / **Chưa** / **Cần hỏi** (chưa đủ thông tin để làm đúng).

## 1. Từng ý trong ghi chú

### Tiêu đề

| # | Nguyên văn | Nghĩa là phải làm gì | Thực trạng | Trạng thái |
|---|---|---|---|---|
| 1 | NHỮNG LƯU Ý BÁO CÁO CÁC TUẦN | Mỗi tuần vẫn báo cáo tiến độ; phiếu tiến độ phải có chữ ký thầy từng tuần, nộp qua LMS | Phiếu đã lập đủ 10 tuần. Nội dung tuần 8–10 trên phiếu khác ghi chú (mục 3) | Một phần |

### Tuần 7 (23–29/11, hôm nay là ngày cuối và là mốc nghiệm thu MVP)

| # | Nguyên văn | Nghĩa là phải làm gì | Thực trạng | Trạng thái |
|---|---|---|---|---|
| 2 | ra soát lại tất cả phảm vi | Rà mọi chức năng đã hứa (FR, UC, trong và ngoài phạm vi): cái nào chạy được, cái nào chỉ có trên giấy | 16 FR: 11 Must, 5 Should, 0 Could, 1 dòng Won't. Bài định nghĩa Could nhưng không có FR nào mức này. Chưa có bảng rà FR với sản phẩm | Một phần |
| 3 | sửa theo những gì thầy nói | Sửa hết góp ý của thầy, gồm góp ý cũ và góp ý buổi tuần 7 | Ghi chú không chép thầy nói gì ở tuần 7. Với 20 góp ý tuần 6, rà lại trên bản 27/11: 13 đạt, 5 một phần, 2 chưa (mục 2) | Một phần + Cần hỏi |

### Tuần 8 (30/11–06/12)

| # | Nguyên văn | Nghĩa là phải làm gì | Thực trạng | Trạng thái |
|---|---|---|---|---|
| 4 | chốt lại phạm vi cụ thể | Một danh sách chức năng cuối, sau đó không thêm | Phạm vi nêu ở 1.2.3 và Bảng 1.11, chưa phải bản chốt | Chưa |
| 5 | mà sản phẩm có thể đưa ra được | Chỉ giữ cái demo được từ đầu tới cuối | Còn chỗ hở trong luồng chính (mục 4) | Một phần |
| 6 | trong khả năng | Vừa sức 2 người, còn khoảng 3 tuần tới 20/12; cái không kịp đưa sang Won't hoặc hướng phát triển | Chưa đánh giá | Chưa |

### Tuần 9 (07–13/12)

| # | Nguyên văn | Nghĩa là phải làm gì | Thực trạng | Trạng thái |
|---|---|---|---|---|
| 7 | đi vào kiểm thử | Kế hoạch kiểm thử và chạy đủ loại: chức năng, ngoại lệ, ràng buộc và giao dịch, phân quyền, báo cáo với CSDL, AI, người dùng thử | Có biên bản 06/11, Bảng 4.3–4.8, 127 kiểm thử tự động. Người dùng thử: chưa | Một phần |
| 8 | test key | Chưa rõ: nhiều khả năng là **test case** (kèm kết quả mong đợi), cũng có thể là các ca kiểm thử trọng yếu | Chưa có bộ test case có mã, bước, dữ liệu, mong đợi, thực tế, Đạt/Không, người thử, ngày | Chưa + Cần hỏi |
| 9 | kết quả tuần 9 phải đánh gí đc sản phẩm nhóm như thế nào | Có phần đánh giá: làm tốt gì, yếu gì, số đo được, giới hạn; tách số đã đo với lợi ích dự kiến | Chưa có mục đánh giá chung. Số AI có sẵn trong `ml/results*` nhưng bài mới trích vài số | Chưa |
| 10 | có đáp ứng đc yêu cầu ko | Kết luận từng FR, NFR, KPI: đáp ứng / một phần / không, kèm bằng chứng | Chưa có bảng FR → test case → kết quả. Bài tự ghi NFR-04 chưa đạt (6,2–6,5 giây), trong khi `ml/results_suco4` đo trung bình 3,9 giây trên 120 ca: hai số phải giải thích, không chọn số đẹp | Chưa |
| 11 | Và show ra cho thầy xem là mình đã có kiểm thử | Bằng chứng xem được: file test case đã chạy, ảnh chụp, kết quả chạy tự động, biên bản có ngày và người thử, danh sách lỗi và lần sửa | Có rời rạc, chưa gom thành hồ sơ | Một phần |

### Tuần 10 (14–20/12)

| # | Nguyên văn | Nghĩa là phải làm gì | Thực trạng | Trạng thái |
|---|---|---|---|---|
| 12 | hoàn thiện tất cả | Khoá phần mềm, báo cáo, slide, video, hướng dẫn cài đặt và sử dụng, dữ liệu demo | Thiếu Chương 5, slide, video, hướng dẫn (README hiện 3 dòng), script CSDL bàn giao | Chưa |
| 13 | xây dựng hồ sơ năng lực cá nhân | **Mỗi người** một hồ sơ: vai trò, việc tự làm, sản phẩm chứng minh. Nên theo bảng nhóm nghề trong tài liệu của thầy (BA, System Analyst, Database, BI, Developer, AI) | Chưa có. Commit trên git chỉ đứng tên hai tài khoản `huyduong` và `huyduong231005-ui`; cần bằng chứng đóng góp của cả hai người | Chưa |
| 14 | Viết luôn trước CV | Mỗi người một CV, viết sớm, không đợi tuần 10 | Chưa có | Chưa |
| 15 | để nộp lên IT gottailent | CV dùng để nộp cuộc thi (hiểu là IT Got Talent) | Đã tìm trên mạng, không thấy thể lệ hay hạn nộp | Cần hỏi |

### Báo cáo cuối kỳ

| # | Nguyên văn | Nghĩa là phải làm gì | Thực trạng | Trạng thái |
|---|---|---|---|---|
| 16 | 3/1 đến 14/1 bắt buộc phải báo cáo cuối kì | Báo cáo trong 03–14/01/2027, không được vắng | Lệch tài liệu của thầy: nộp LMS 21–27/12, hội đồng 28/12–10/01 (mục 3) | Cần hỏi |
| 17 | bắt buộc phải có nội dung trong tài liệu gốc | Đủ sản phẩm của 8 bước trong tài liệu của thầy; kèm hình thức theo hướng dẫn của khoa | Đối chiếu ở mục 5: bước 1, 2, 3 đủ; bước 5 phải sửa use case; bước 4, 6, 7, 8 còn thiếu | Một phần |
| 18 | thầy sẽ hỏi và chấm điểm dựa trên bảng điểm để (cuối kì) | Chuẩn bị theo từng tiêu chí điểm | Bảng 9 tiêu chí có trong tài liệu của thầy (mục 6). Cần xác nhận đúng là bảng chấm cuối kỳ | Một phần |
| 19 | khi thầy hỏi thì hỏi cả hai thành viên đều phải biết | Cả hai trả lời được **mọi** phần | Phân công (Bảng 1.15) dồn CSDL, ứng dụng, AI cho Huy; nghiệp vụ, UML, kiểm thử cho Như Anh. Chưa có kế hoạch dạy chéo | Chưa |
| 20 | chủ yếu hỏi phải biết trl và hiểu nghiệp vụ | Bộ câu hỏi – trả lời, trọng tâm nghiệp vụ: vì sao có quy tắc này, bảng này, trạng thái này | Chưa có bộ câu hỏi | Chưa |
| 21 | có thể triển khai đc dự án | Tự dựng lại hệ thống trên máy sạch (CSDL, web, mô hình AI, email); cả hai làm được | Chưa có hướng dẫn cài đặt, chưa thử trên máy khác | Chưa |
| 22 | trình bày toàn bộ nội dung | Bài nói phủ hết: vấn đề, nghiệp vụ, dữ liệu, thiết kế, sản phẩm, AI, kiểm thử, đánh giá | Chưa có slide | Chưa |
| 23 | đối đa 15p | Không quá 15 phút, hiểu là gồm cả demo | Kịch bản demo hiện có (10 sự cố) đã chiếm khoảng 15 phút, phải rút | Chưa |
| 24 | Nên lên kịch bản thuyết trình theo luồng hoạt động xử lý đầu tới đuôi | Kể một luồng xuyên suốt, không đi từng màn hình | Đề xuất ở mục 7 | Chưa |
| 25 | của sản phẩm hoàn thiện nhất | Chọn luồng chạy trọn vẹn nhất, trên bản đã khoá | Luồng sự cố là trọn nhất, còn một chỗ hở ở bước tính phí (mục 4) | Một phần |
| 26 | Nộp báo cáo đi thi IT Gottailent | Nộp cả **báo cáo** (không chỉ CV) cho cuộc thi | Chưa biết mẫu, hạn, dung lượng | Cần hỏi |

### Lưu ý

| # | Nguyên văn | Nghĩa là phải làm gì | Thực trạng | Trạng thái |
|---|---|---|---|---|
| 27 | nên để những đặc tả phạm vị luồng hđ của sản phẩm gói gọn trong 70 -80 trang | Phần chính 70–80 trang, dành cho phạm vi và luồng hoạt động | 66 trang đánh số (76 nếu tính trang đầu). Chương 1: 31, 2: 11, 3: 9, 4: 14, tài liệu: 1. Còn phải thêm khoảng 12–18 trang (mục 8) nên sẽ vượt nếu không chuyển phụ lục | Một phần |
| 28 | Ko đưa code mã nguồn | Không SQL, C#, trigger, prompt trong bài | Quét toàn văn: không có | Đạt |
| 29 | những đặc tả ngoài rìa ko liên quan phạm vi bài toán thì nên gói gọn vào phụ lục | Lọc phần phụ ra khỏi thân bài | Chưa có phụ lục; danh sách đề xuất ở mục 8 | Chưa |
| 30 | qua link file khác | Phụ lục là file riêng, trong bài chỉ để liên kết (mở được, đúng quyền xem) | Chưa có | Chưa |
| 31 | Nên rà soát lại toàn bộ nội dung | Rà toàn bài sau khi chốt phạm vi và chuyển phụ lục | Đã rà 11 lần nhưng còn sót lỗi ở mục 2; phải rà lại sau đợt sửa này | Một phần |
| 32 | Thi IT gottailent nếu đạt đc giải hoặc vào vòng trong thì thầy + điểm cuối kì | Điểm cộng, không phải điểm chính: làm sau khi phần bắt buộc xong, nhưng không trễ hạn thi | Phụ thuộc #15, #26 | Cần hỏi |

### Mức độ bắt buộc (theo đúng lời ghi chú)

- **Bắt buộc:** báo cáo cuối kỳ (16), nội dung tài liệu gốc (17), cả hai cùng biết (19), kết quả tuần 9 phải đánh giá được
  và trả lời có đáp ứng yêu cầu không (9, 10), cho thầy xem bằng chứng kiểm thử (11), không đưa mã nguồn (28).
- **Giới hạn cứng:** 15 phút (23). **Khuyến nghị ("nên"):** 70–80 trang (27), phụ lục (29, 30), kịch bản theo luồng (24),
  rà toàn bộ (31).
- **Điểm cộng:** cuộc thi (32); việc nộp CV và báo cáo (15, 26) ghi như việc phải làm.

## 2. Rà lại 20 góp ý tuần 6 trên bản 27/11

| Nhóm | Góp ý số | Nhận xét |
|---|---|---|
| Đạt (13) | 3, 4, 5, 6, 8, 9, 10, 13, 14, 15, 17, 18, 20 | 5, 6, 14, 20 kiểm bằng công cụ và xem ảnh |
| **Chưa (2)** | **11, 12** Use case | Hình 1.7 còn các việc nội bộ của hệ thống: "Xác định loại", "Xác định mức ưu tiên", "Nhận diện sự cố nguy hiểm", "Tìm kỹ thuật viên phù hợp", "Thông báo giao việc", "Báo quản lý phân công", "Báo quản lý sự cố khẩn cấp". Ngày 27/11 **còn thêm** "Báo quản lý hỏi lại cư dân", đúng kiểu tên thầy đã chê. UC07, UC08 là việc hệ thống tự làm, không phải mục tiêu của tác nhân |
| Một phần: 1 | Sơ đồ để ngang | ERD, RD, sơ đồ lớp, TO-BE, Hình 3.2, 3.4–3.6 còn trên trang dọc. Cỡ chữ khi in: RD 3,2pt; lớp khoảng 3pt; ERD 3,9pt; Hình 3.2 4,3pt; Hình 3.4 4,9pt; Hình 1.6 5,1pt; Hình 1.4 5,2pt. Ngày 27/11 ERD và Hình 3.2 bị thu nhỏ thêm để giữ số trang |
| Một phần: 2 | Thuộc tính trùng tên | Còn 5 tên dùng ở nhiều bảng: GhiChu (3 bảng); ThoiDiem, DonGia, Ky, SoLuong (2 bảng mỗi tên) |
| Một phần: 7 | Ràng buộc chi tiết | Có bối cảnh, nội dung, tầm ảnh hưởng. Cột biểu diễn hình thức đã bỏ theo ý nhóm: cần hỏi thầy có bắt buộc không |
| Một phần: 16 | Tên yêu cầu bảo trì | Bảng là YeuCauBaoTri, trong lời văn gọi "yêu cầu sự cố": nên chọn một tên |
| Một phần: 19 | Chi tiết hoá đơn | Khoá ghép, số lượng, đơn giá, thành tiền: đúng chuẩn, nhưng nguồn gốc dòng (chỉ số nào) không lưu. Phải trả lời được vì sao |

Thêm: NguoiThaoTacId ghi trên ERD (thêm ngày 27/11) trông như khoá ngoại bị giấu; trên ERD nên ghi "người thao tác".

## 3. Chỗ mâu thuẫn giữa các nguồn

| # | Ghi chú / thầy nói | Nguồn khác | Cách xử lý tạm |
|---|---|---|---|
| M1 | 70–80 trang | Hướng dẫn của khoa: 40–50 trang, không quá 50, không kể phụ lục | Theo thầy, nhưng hỏi lại và hỏi có tính trang đầu không |
| M2 | Báo cáo 3/1–14/1 | Nộp LMS 21–27/12/2026; hội đồng 28/12–10/01/2027 | Chuẩn bị theo mốc sớm nhất: nộp trước 27/12, sẵn sàng từ 28/12 |
| M3 | Tuần 8 chốt phạm vi, tuần 9 kiểm thử | Phiếu: tuần 8 kiểm thử và đánh giá AI, tuần 9 người dùng thử và hoàn thiện hồ sơ | Tuần 8 chốt phạm vi **và** viết test case, chạy AI; tuần 9 chạy hết, kết luận, người dùng thử |
| M4 | Góp ý 10: bỏ minh hoạ dữ liệu | Tài liệu gốc, bước 4: "minh họa tối thiểu một nghiệp vụ hoàn chỉnh qua dữ liệu" | Giữ Bảng 4.5 (dữ liệu thật của một yêu cầu); bản đầy đủ để phụ lục |
| M5 | Thầy: sơ đồ để ngang | Khoa: nên hạn chế trình bày ngang; chữ trong hình bằng cỡ chữ trong bài | Theo thầy; tách hình quá lớn để chữ đọc được |
| M6 | Không đưa code | Tài liệu gốc: sản phẩm gồm script CSDL, mã nguồn; 20/12 thầy kiểm tra code | Không để trong bài; để ở phụ lục liên kết và kho mã |
| M7 | Phạm vi gói gọn | Tài liệu gốc: nên tập trung một quy trình trọng tâm; đề tài là cả hệ thống vận hành | Giữ đủ phân hệ, chia độ sâu: một luồng lõi, phần còn lại ở mức hỗ trợ |

## 4. Phạm vi đề xuất chốt ở tuần 8

| Mức | Chức năng | Điều kiện để giữ |
|---|---|---|
| **Lõi** (demo, đặc tả kỹ) | Báo sự cố → AI phân loại → giao thợ → xử lý → nghiệm thu, đánh giá → KPI | Chạy trọn, đủ test case, AI có số đo |
| **Hỗ trợ luồng lõi** | Đăng nhập, phân quyền; căn, cư dân, thư mời; hoá đơn (tháng, phát sinh), thanh toán, duyệt; báo cáo, nhật ký | Chạy được, test chức năng và phân quyền; mô tả gọn |
| **Không làm** | IoT, ứng dụng di động, cổng thanh toán thật, chatbot | Ghi ở hướng phát triển |

Chỗ hở phải quyết (sửa hoặc ghi thành giới hạn):
1. **Tính phí sửa chữa chỉ làm được khi quản lý bấm hoàn tất.** Luồng bình thường là thợ hoàn tất, và form của thợ không có chi phí. Muốn demo nối từ sự cố sang hoá đơn thì phải sửa.
2. Bảng điều khiển, báo cáo, chỉ số điện nước chưa có quyền riêng (bài đã ghi ở 4.2).
3. Yêu cầu Đã xử lý mà cư dân không xác nhận thì chờ mãi, trừ khi quản lý đóng.
4. Chọn mô hình: suco4 (đang dùng) hay suco5. Trên 120 ca: đúng loại 93% / 90%, đúng ưu tiên 72% / 80%, bắt nguy hiểm 21/22 / 22/22, báo động giả 1/81 / 3/81, trung bình 3,9 / 4,7 giây. Trên 200 ca dò: 92% / 94%, 63% / 66%, 32/42 / 40/42, 2/140 / 1/140. Suco5 bắt nguy hiểm tốt hơn rõ ở ca dò.

## 5. Đối chiếu "tài liệu gốc" (8 bước của thầy)

| Bước | Sản phẩm phải có | Thực trạng | Thiếu |
|---|---|---|---|
| 1 | Phiếu đề xuất | Bảng 1.1 | – |
| 2 | AS-IS/TO-BE, tác nhân, quy tắc, nguồn xác minh, KPI | Đủ | – |
| 3 | SRS, FR/NFR, nghiệm thu, MoSCoW | Đủ | – (xem #2: mức Could trống) |
| 4 | ERD, RD, 3NF, ràng buộc, **script CSDL, dữ liệu thử**, minh hoạ qua dữ liệu | ERD, RD, chuẩn hoá, ràng buộc có | Script và dữ liệu thử thành file; danh sách phụ thuộc hàm (để phụ lục, vì 3NF là câu thầy hỏi chặt) |
| 5 | UML thống nhất | Đủ loại | Phần use case ở mục 2 |
| 6 | Hệ thống, mã nguồn, script, tài khoản demo, **hướng dẫn cài đặt và sử dụng** | Chạy được; tài khoản ở Bảng 4.1 | Hai bản hướng dẫn, script |
| 7 | Use case AI, kiến trúc, bộ ca, số liệu, hạn chế, phương án khi AI sai | Có bộ 120 và 200 ca đã chạy; phương án dự phòng có | Mục đánh giá AI: số liệu đầy đủ, ca sai, hạn chế; so với cách thường (từ khoá) để trả lời "vì sao cần AI" |
| 8 | Test case, biên bản, đánh giá, báo cáo hoàn chỉnh, kịch bản demo | Biên bản 06/11, kịch bản demo cũ | Test case, biên bản vòng cuối, đánh giá, Chương 5, kịch bản 15 phút |

Mốc trong tài liệu gốc: 29/11 nghiệm thu MVP (hôm nay); 20/12 nghiệm thu hoàn chỉnh, có **kiểm tra code** và năng lực
giải thích của **từng** sinh viên. Hướng dẫn của khoa còn yêu cầu: chương Kết luận và kiến nghị (chưa có); sao chép trên
20% thì 0 điểm.

## 6. Bảng điểm cuối kỳ và việc cần làm

| Tiêu chí | % | Đang có | Cần thêm |
|---|---|---|---|
| Phân tích, mô hình hoá vấn đề | 10 | Chương 1, ERD, UML | Sửa use case; hình đọc được |
| Đề xuất giải pháp | 10 | TO-BE, kiến trúc, vai trò AI | Lý do cần AI, có số so sánh |
| Bố cục, chất lượng báo cáo | 10 | 66 trang, tham chiếu đúng | 70–80 trang, phụ lục, Chương 5, hình ngang |
| Trình bày, thuyết trình | 10 | – | Slide, kịch bản 15 phút, tập nói |
| Mức độ hoàn thiện chức năng | 15 | 16 FR (theo báo cáo, chưa rà lại từng cái) | Chốt phạm vi, bịt chỗ hở mục 4 |
| Tính đúng và chất lượng kỹ thuật | 15 | 127 kiểm thử tự động, đối chiếu SQL | Test case theo FR, vòng thử cuối |
| Tính tiện dụng, khả năng ứng dụng | 10 | Giao diện theo vai trò | Người dùng thử, hướng dẫn, dựng trên máy sạch |
| Áp dụng công nghệ/kỹ thuật mới | 10 | Qwen3-4B tinh chỉnh, chạy nội bộ | Mục đánh giá AI |
| Làm việc với GVHD, tinh thần học tập | 10 | Phiếu tiến độ | Chữ ký từng tuần; chứng minh đã sửa theo góp ý |
| **Tổng** | **100** | | Bốn tiêu chí sản phẩm và công nghệ chiếm 50 |

## 7. Kịch bản 15 phút đề xuất (một luồng xuyên suốt)

| Phút | Nội dung | Người nói |
|---|---|---|
| 0:00–1:30 | Vấn đề của Ban quản lý, phạm vi đã chốt | Như Anh |
| 1:30–3:30 | AS-IS → TO-BE, quy tắc chính, SLA | Như Anh |
| 3:30–5:00 | Dữ liệu và kiến trúc theo đúng luồng sắp demo | Huy |
| 5:00–11:00 | Demo: cư dân báo → AI phân loại, nâng khẩn cấp → giao thợ → thợ xử lý → cư dân nghiệm thu → hoá đơn phí sửa chữa → duyệt thanh toán → KPI | Hai người, đổi vai theo tài khoản |
| 11:00–13:00 | Kiểm thử và đánh giá AI: đáp ứng FR nào, sai ở đâu | Như Anh |
| 13:00–14:30 | Kết quả, hạn chế, hướng phát triển | Huy |
| 14:30–15:00 | Kết | Huy |

Dự phòng: nạp sẵn mô hình trước giờ (lần gọi đầu mất 11,4 giây), video quay sẵn, dữ liệu demo khôi phục được.

## 8. Cân trang 70–80 (ước lượng)

| Việc | Trang |
|---|---|
| Hiện có (phần đánh số) | 66 |
| Thêm: Chương 5 (2), đánh giá AI (3), kiểm thử và kết luận đáp ứng (4–6), người dùng thử (1–2), hình lớn sang trang ngang (2–5) | +12 đến +18 |
| Chuyển phụ lục: biểu mẫu 1.3.6 (2–3), Bảng 2.5 (1–2), chi tiết Bảng 4.3, 4.4 (2), Bảng 4.8 và lịch sử lỗi (1–2) | −6 đến −9 |
| **Dự kiến** | **69–78** |

Phụ lục là file riêng có liên kết: PL1 test case và kết quả; PL2 biên bản kiểm thử, danh sách lỗi; PL3 bộ ca AI và kết quả;
PL4 phụ thuộc hàm, tầm ảnh hưởng ràng buộc; PL5 script CSDL và dữ liệu thử; PL6 hướng dẫn cài đặt, sử dụng; PL7 biểu mẫu
tham khảo. Trước khi chia sẻ liên kết: không kèm mật khẩu, chuỗi kết nối, dữ liệu cá nhân.

## 9. Việc theo thứ tự

| Khi nào | Việc | Ý liên quan |
|---|---|---|
| Ngay | Chép lại thầy nói gì ở tuần 7; gửi thầy các câu hỏi mục 10 | 3, 8, 15–18, 26, 27 |
| Ngay | Sửa use case; hình ngang, chữ đọc được; cập nhật Bảng 1.16 và mục 4.8 (tuần 7 xong) | 3, 31 |
| Tuần 8 | Bảng chốt phạm vi; quyết bốn chỗ hở; khung test case theo FR; mục đánh giá AI | 2, 4–6, 17 |
| Tuần 8 | CV bản đầu của hai người; hỏi hạn cuộc thi | 13–15 |
| Tuần 9 | Chạy hết test case, người dùng thử, bảng đáp ứng FR/NFR/KPI, hồ sơ kiểm thử cho thầy xem | 7–11 |
| Tuần 10 | Chương 5, phụ lục, hướng dẫn, dựng máy sạch, slide, video, hồ sơ năng lực; khoá bản 20/12 | 12, 13, 21, 22, 27–31 |
| 21–27/12 | Nộp LMS; nộp cuộc thi theo hạn | 16, 26, 32 |
| Từ 28/12 | Tập 15 phút bấm giờ; hỏi chéo hai người theo bộ câu hỏi | 18–25 |

## 10. Câu phải hỏi

Hỏi thầy:
1. 70–80 trang có tính trang đầu không, và có thay mức 50 trang của khoa không?
2. "Tài liệu gốc" là "Các nội dung cần nghiêm túc bám sát" hay tài liệu khác?
3. "Test key" là test case hay thứ khác, có mẫu không?
4. Lịch 3/1–14/1 so với 28/12–10/01, và hạn nộp LMS 21–27/12?
5. Bảng điểm cuối kỳ có phải bảng 9 tiêu chí không?
6. 15 phút đã gồm demo chưa, hỏi đáp tính riêng không?
7. IT Got Talent: đường dẫn, hạn, mẫu CV và báo cáo, thi cá nhân hay nhóm?
8. Hồ sơ năng lực cá nhân có mẫu không, nộp ở đâu?
9. Ràng buộc toàn vẹn có bắt buộc biểu diễn hình thức không? Có cần minh hoạ một nghiệp vụ qua dữ liệu không?

Hỏi trong nhóm: thầy đã nói gì cụ thể ở buổi tuần 7 (ý 3)?
