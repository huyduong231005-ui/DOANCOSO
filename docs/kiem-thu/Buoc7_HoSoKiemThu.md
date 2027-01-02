# Bước 7. Hồ sơ kiểm thử và đối chiếu Bảng 5.2

Lập ngày 22/12/2026, chạy lại ngày 23/12/2026 sau khi thêm 4 ca và sửa lỗi TP-07, trên mã nguồn đang làm việc (chưa commit). Hồ sơ chính là `HoSo_KiemThu.xlsx`; cách chạy lại ở `HuongDan_ChayLai.md`.

## 1. Số 33 và 157 lấy từ đâu

| Số | Là gì | Bằng chứng | Kết luận |
|---|---|---|---|
| 33 | Ca thử tay trên trình duyệt: Bảng 4.3 (10), Bảng 4.4 (13), Bảng 4.6 (10), làm rải rác từ 06/11 đến 29/11 | Chỉ có kết quả ghi trong báo cáo, không còn ảnh hay nhật ký riêng của từng ca | Đã chạy lại đủ 33 ca ngày 22/12 và 23/12, mỗi ca có ảnh |
| 157 | Lượt kiểm thử tự động của phiên bản `85837c5` (03/12) | Lấy lại đúng phiên bản đó và chạy: 157/157 đạt trên PostgreSQL và trong bộ nhớ | Số đúng tại thời điểm đó |
| 189 | Lượt kiểm thử tự động ngày 15/12, đang ghi ở Bảng 5.1 | Trang "Kiểm thử tự động" của hồ sơ cũ | Số đúng tại thời điểm đó. Phiên bản `05e4e72` đưa lên kho ngày 16/12 có 192 lượt, đều đạt |
| 152, 154, 206 | Các lần chạy có bộ lọc của bước 1–4 | TRX trong thư mục bàn giao | Không dùng làm tổng số |
| 296 | Lượt kiểm thử tự động ngày 22/12, từ 201 ca | Gói `out/HoSoKiemThu_20261222.zip` | Số đúng tại thời điểm đó |
| 300 | Lượt kiểm thử tự động hiện nay (23/12), từ 205 ca | `minh-chung/ket_qua_postgresql.xml` | Số dùng cho báo cáo |

33 và 300 là hai loại khác nhau. Lượt chạy trong bộ nhớ là chạy lại cùng bộ ca nên không cộng thêm.

## 2. Kết quả chạy lại

Chạy từ một bản sao sạch của mã nguồn (thư viện tải lại vào thư mục riêng, dựng lại từ đầu), mã băm `1ed077530639` (đã sửa hai lỗi HD-01, HD-02), PostgreSQL 18.4, ngày 23/12/2026.

| Lượt | Kết quả |
|---|---|
| Kiểm thử tự động trên PostgreSQL tạm, có Ollama thật | 300 lượt: 300 đạt, 0 bỏ qua, 0 trượt |
| Kiểm thử tự động trong bộ nhớ | 299 lượt: 252 đạt, 47 bỏ qua, 0 trượt |
| Ca trên trình duyệt (Chromium 148) | 33 ca, 33 đạt |

Lượt trong bộ nhớ bỏ qua các ca cần PostgreSQL và hai ca gọi mô hình AI thật. Một ca bỏ qua có hai bộ dữ liệu chỉ tính một lượt nên tổng ít hơn một.

Ở các lần chạy trước, một số ca kết thúc sớm mà vẫn báo đạt khi máy thiếu PostgreSQL hoặc Ollama. Trong con số 157 có 1 lượt như vậy (ca gọi Ollama thật); trong lượt 192 trên bộ nhớ có 4 lượt, trên PostgreSQL có 1 lượt. Nay các ca này báo bỏ qua kèm lý do khi thiếu môi trường.

## 3. Bảng 5.2: 9 lỗi, trước đây ghi thành 8 dòng

Ở bản báo cáo ngày 16/12, dòng "Phân quyền" gộp hai lỗi C1 và C2 nên bảng chỉ có 8 dòng cho 9 lỗi mức cao. Bản bàn giao đã tách thành 9 dòng, có cột mã C1–C9, mỗi dòng một lỗi. Bảng dưới đối chiếu với số dòng của bản cũ.

| Dòng ở bản cũ | Mã lỗi | Nội dung |
|---|---|---|
| 1 | C1 | Quản lý tự thêm được vai trò quản trị |
| 1 | C2 | Bảng VaiTro_Quyen chưa được dùng để kiểm tra quyền |
| 2 | C3 | Nhật ký lưu mật khẩu đã băm |
| 3 | C4 | Người lạ được gắn vào căn qua email trùng |
| 4 | C5 | API dò email, API lấy mã đặt lại mật khẩu, không khoá khi sai nhiều lần |
| 5 | C6 | Dòng hoá đơn bị bỏ vẫn cộng vào tổng |
| 6 | C7 | Giảm hoá đơn dưới số đã thu |
| 7 | C8 | Không lập bù khi máy chủ tắt đúng ngày lập phí |
| 8 | C9 | Hạn thanh toán cố định theo ngày lập phí |

Đợt 06/11 có 24 phát hiện: 9 mức cao, 8 mức trung bình, 7 mức thấp. Trong 7 phát hiện mức thấp, L6 (khu vực của toà) được xác định không phải lỗi, nên còn 23 lỗi thật. Trang "Lỗi và ca chạy lại" của hồ sơ ghi nguyên nhân, cách sửa và ca chạy lại cho từng lỗi.

Ngoài đợt này còn 4 lỗi ngày 27–29/11, 10 lỗi ngày 14/12, 16 lỗi ngày 22/12 khi rà ràng buộc và thao tác đồng thời, 3 lỗi ngày 22/12 khi lập lại hồ sơ, 1 lỗi ngày 23/12 khi thử đồng thời lập hoá đơn và phí trễ, 2 lỗi ngày 23/12 khi viết hướng dẫn sử dụng; tổng cộng 36 lỗi. Các đợt này không phân mức nên không cộng vào Bảng 5.2.

## 4. Thay đổi trong mã nguồn ở bước này

- Người dùng thấy lý do khi thanh toán bị từ chối (`t/Areas/Tenant/Views/Invoices/Details.cshtml`).
- Sáu ô nhập số có thông báo riêng khi nằm ngoài khoảng cho phép; thông báo tạo toà không còn lặp chữ.
- Thêm 9 ca: `PaymentReportTests` (2) và `MediumLowFixTests` (7), cho các lỗi trước đây chưa có ca chạy lại.
- Ca cần PostgreSQL hoặc Ollama báo bỏ qua khi thiếu, không còn báo đạt.

Ngày 23/12:

- Sửa lỗi TP-07 ở `t/Infrastructure/Billing/InvoiceGenerator.cs`: khi có người vừa sửa một hoá đơn trong lô, tác vụ tính phí trễ và tác vụ chuyển Quá hạn đọc lại dữ liệu, tính lại rồi lưu, tối đa ba lần. Trước đó cả lô bị bỏ, 6 giờ sau mới chạy lại.
- Thêm 4 ca trong `FinanceIntegrityTests` (TD-202 đến TD-205). Trên mã cũ, ba ca về phí trễ và Quá hạn trượt; ca hai quản lý cùng lập hoá đơn tháng đạt ngay vì CSDL đã chặn trùng.

Không có migration mới, CSDL chính không bị đụng tới.

Tối 23/12/2026, sau khi gộp giao diện mới, chạy lại toàn bộ và lập lại gói. Lần đầu ca TT-44-04 không đạt vì máy chạy ba bộ cùng lúc, công cụ đếm hoá đơn trước khi tiến trình nền lập xong; ảnh chụp ngay sau đó đủ bốn hoá đơn. Công cụ nay chờ số liệu đứng yên ba lần đọc liền; chạy lại đủ 33 ca, đạt 33.

Khuya 23/12/2026, khi viết hướng dẫn sử dụng thấy hai lỗi giao diện (HD-01, HD-02): biểu mẫu phân loại lại thiếu ô xác nhận đã kiểm tra, và nút gửi lại thư mời không hiện. Sửa ở hai trang `Maintenance/Details.cshtml`, `Apartments/Details.cshtml` của ban quản lý. Hai ca có sẵn được mở rộng để đọc biểu mẫu thật trên trang nên số ca không đổi; cả hai trượt trên mã cũ. Đã chạy lại toàn bộ và lập lại gói.

## 5. Gói gửi giảng viên

Gói hiện hành nằm ở `out/HoSoKiemThu_20261223.zip`; gói ngày 22/12 và các gói cũ của ngày 23/12 (`out/cu`) giữ lại để tra cứu, không gửi (thư mục `out` không đưa lên kho mã), gồm mã nguồn, bản dựng Windows, hồ sơ Excel, kết quả, ảnh và hướng dẫn. `cong_cu/dong_goi.py` quét gói trước khi nén: tệp `.env`, mật khẩu trong chuỗi kết nối, hộp thư thật, tên máy, đường dẫn trên máy; đồng thời kiểm tra kết quả đúng là của mã nguồn trong gói.

Gói bỏ ảnh người dùng tải lên, thư ghi lúc chạy và `t/scripts/e2e_test.ps1`. Tệp cuối là script của phiên bản cũ dùng SQL Server, trong đó ghi thẳng mật khẩu tài khoản `sa` và tên máy. Tệp này đã được xoá khỏi kho GitHub (commit `9a557a8`) và tài khoản `sa` trên máy đã khoá. Lịch sử kho vẫn còn mật khẩu của một CSDL Neon trong `t/appsettings.json` cũ, nhóm cho biết đã xoá CSDL đó ngày 23/12.

Kết quả gửi đi là tệp XML đã lược từ TRX, chỉ giữ tên ca, kết quả, thời gian và lý do bỏ qua hoặc trượt.

## 6. Phần cần sửa trong Word (bước 8)

Đã đưa hết vào bản sao ở `D:/Downloads/BaoCao_DACN_sua_tuan8`; số hiện hành trong Word là 300 lượt từ 205 ca.

1. Bảng 5.1 và mục 5.1: thay 189 bằng 296 lượt từ 201 ca, nêu rõ hai lượt gọi AI thật chạy riêng với Ollama.
2. Bảng 5.2: tách dòng "Phân quyền" thành hai dòng và thêm cột mã lỗi C1–C9, để số dòng khớp số lỗi.
3. Câu "8 lỗi mức trung bình và 7 lỗi mức thấp… có 1 lỗi không phải lỗi": ghi rõ đó là một phát hiện mức thấp, còn 23 lỗi.
4. Bảng 4.3: ca xoá căn rồi tạo lại nay là khôi phục đúng căn cũ; chuyển đi lần hai trả thông báo thay cho mã 404; ca đổi tình trạng căn còn người ở thử với Chưa bàn giao.
5. Bảng 4.4: số 493 hoá đơn lập bù và 237 hoá đơn mang phí trễ là số liệu ngày 18/11, cần ghi rõ ngày.

## 7. Giới hạn

- 33 ca gốc do nhóm thử tay, không còn bằng chứng riêng. Bằng chứng hiện có là của lần chạy lại ngày 23/12 bằng công cụ tự động trên Chromium.
- Ca phí trễ lùi hạn hoá đơn bằng lệnh SQL vì không thể chờ 15 ngày thật.
- T7 (biểu mẫu không báo lỗi từng ô) chạy lại trên biểu mẫu thêm toà và nhập chỉ số, chưa chạy hết các biểu mẫu còn lại.
- Đo tải nhiều người dùng chỉ làm trên một máy với dữ liệu mẫu (ngày 02/01/2027, `cong_cu/do_tai.py`); chưa thử trên máy chủ thật.
