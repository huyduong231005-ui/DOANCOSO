# Kịch bản demo bốn phần khi bảo vệ

Cả buổi tối đa 15 phút. Demo khoảng 8 phút, phần còn lại để giới thiệu đề tài và thiết kế. Toàn bộ dữ liệu trên màn hình là dữ liệu mẫu, không phải số liệu của một chung cư thật; nên nói câu này trước khi bắt đầu.

## 1. Chuẩn bị

Demo chạy trên một CSDL tạm tên `kiemthu_<giờ>`, tạo lúc mở và xoá lúc thoát. Không đụng CSDL chính, không gửi thư. Cần PostgreSQL và Ollama đang chạy (có mô hình `qwen3-suco7`), cùng bản dựng `ban-dung` trong gói `out/HoSoKiemThu_*` mới nhất (hiện là `HoSoKiemThu_20270102`).

Thử trước cả bốn phần (khoảng một phút, tự thao tác và chụp ảnh vào `docs/demo/_tam/bon_phan`):

```powershell
python D:\DOANCOSO\docs\demo\cong_cu\demo_bon_phan.py
```

Mở ứng dụng để tự trình bày:

```powershell
python D:\DOANCOSO\docs\demo\cong_cu\demo_bon_phan.py --mo
```

Cửa sổ lệnh in địa chỉ ứng dụng rồi chờ. Gõ `tat` để AI ngừng trả lời, `ban` để AI bận, `that` để dùng lại AI thật, `sql` cho phần 4, `thoat` để kết thúc.

Mở sẵn bốn cửa sổ trình duyệt riêng (hồ sơ khác nhau hoặc ẩn danh khác trình duyệt), đăng nhập trước: `renter` (căn A-12.05), `tho.nuoc`, `quanly`, `admin`. Tên tài khoản ở Bảng 4.1 của báo cáo, mật khẩu là giá trị `Demo__Password` đã đặt trong `t/.env`. Gửi thử một yêu cầu trước giờ bảo vệ để mô hình AI được nạp; lần gọi đầu mất khoảng 12 giây, các lần sau khoảng 2 giây.

## 2. Phần 1: báo và xử lý sự cố đến nghiệm thu (3 phút)

| Vai | Thao tác | Kết quả phải thấy |
|---|---|---|
| Người dùng | Báo sự cố, tiêu đề “Ống nước dưới bồn rửa bị rò”, mô tả “Ống nước dưới bồn rửa chén bị rò, nước chảy ra sàn bếp.”, để loại Khác, mức Trung bình | Trang chi tiết hiện ngay; vài giây sau tự đổi thành loại Cấp / thoát nước, Đã tiếp nhận, giao thợ nước |
| Thợ nước | Bắt đầu xử lý; ghi kết quả “Đã thay gioăng”; báo hoàn tất | Đã xử lý |
| Người dùng | Báo chưa khắc phục: “Vẫn còn rỉ nước” | Trở lại Đang xử lý |
| Thợ nước | Ghi kết quả lần hai, báo hoàn tất | Đã xử lý |
| Người dùng | Chấm điểm, xác nhận đã xong | Đã đóng |

Ý cần nói: yêu cầu được lưu trước, AI phân loại sau nên người báo không phải chờ. AI chỉ đề xuất loại và mức; chọn thợ là quy tắc của ứng dụng (đúng chuyên môn, đang nhận việc, trong ca, chưa đủ việc, điểm điều phối cao nhất).

## 3. Phần 2: AI lỗi hoặc bận (2 phút)

| Lệnh | Thao tác của người dùng | Kết quả phải thấy |
|---|---|---|
| `tat` | Báo “Có mùi gas trong bếp”, loại Khác, mức Thấp | Khẩn cấp; hướng dẫn khoá van gas, gọi 114; không giao thợ mà báo quản lý điều người |
| `tat` | Báo “Đèn phòng khách không sáng”, loại Điện, mức Trung bình | Vẫn lưu và giao thợ điện theo loại đã chọn |
| `ban` | Báo “Vòi sen chảy yếu”, loại Nước; ngay sau đó báo “Ổ cắm toé lửa”, loại Điện, mức Thấp | Yêu cầu sau thành Khẩn cấp và giao thợ điện ngay; yêu cầu trước vẫn đang chờ AI |

Gõ `that` khi xong. Ca tự động tương ứng: TD-124, TD-136, TD-137.

Ý cần nói: dấu hiệu nguy hiểm do luật từ khoá bắt trước, không qua AI. Luật chỉ bắt các cụm từ đã khai báo; trên 208 phản ánh mới, cả luật và AI bắt được 48 trên 70 ca nguy hiểm (68,6%), và nhãn của bộ này do AI gắn, nhóm đã rà lại toàn bộ. Vì vậy hệ thống không thay được người trực.

## 4. Phần 3: duyệt đồng thời, công nợ, hoàn tiền (2 phút)

| Vai | Thao tác | Kết quả phải thấy |
|---|---|---|
| Quản lý | Lập hoá đơn phát sinh cho căn A-12.05: một dòng Sửa chữa, 100.000 đ | Đã phát hành, còn lại 100.000 đ |
| Người dùng | Gửi xác nhận chuyển khoản 60.000 đ, mã FT-DEMO-01 | Chờ xác nhận, số còn nợ chưa đổi |
| Quản lý và quản trị viên | Cùng mở hoá đơn; quản lý bấm Duyệt, rồi quản trị viên bấm Duyệt trên trang đang mở sẵn | Lần đầu thành công; lần sau báo “Chỉ duyệt được thanh toán đang chờ”; còn lại 40.000 đ |
| Quản lý | Hoàn 20.000 đ | Trả một phần, còn lại 60.000 đ |
| Quản lý | Hoàn tiếp 50.000 đ | Bị chặn, vì chỉ còn thực thu 40.000 đ |

Hai người bấm tay luôn lệch nhau một chút, nên thao tác trên chỉ cho thấy trang cũ bị chặn. Trường hợp hai lệnh đến đúng cùng lúc phải chứng minh bằng ca tự động TD-055, TD-056, TD-061 (cần khai báo `TEST_PG` như `docs/kiem-thu/HuongDan_ChayLai.md`):

```powershell
python D:\DOANCOSO\docs\kiem-thu\cong_cu\chay_kiem_thu.py --ra D:\DOANCOSO\docs\demo\_tam\cung-luc --loc "FullyQualifiedName~FinanceIntegrityTests.TwoManagers"
```

Nên chạy sẵn trước giờ bảo vệ rồi mở kết quả, không chạy trực tiếp.

## 5. Phần 4: ràng buộc PostgreSQL (1 phút)

Mở `docs/demo/ThuRangBuoc.sql` cho hội đồng xem câu lệnh, rồi gõ `sql` ở cửa sổ lệnh.

| Lệnh | PostgreSQL trả lời |
|---|---|
| Thêm căn trùng mã A-12.05 | Từ chối, khoá duy nhất `IX_CanHo_MaCanHo` |
| Xoá mềm một căn trống rồi cấp mã đó cho căn mới | Từ chối, cùng khoá trên |
| Bỏ người đại diện của căn đang có người ở | Từ chối lúc kết thúc giao dịch, `CK_CuTru_DungMotDaiDien` |
| Đặt mọi người trong căn làm người đại diện | Từ chối, `UX_CuTru_DaiDien` |
| Bàn giao đại diện: bỏ người cũ, đặt người mới, trong một giao dịch | Chấp nhận |

Ý cần nói: chỉ mục duy nhất chặn được người đại diện thứ hai nhưng không chặn được việc không còn ai. Vì vậy cần thêm trigger, và trigger phải đợi đến cuối giao dịch vì lúc bàn giao có một thời điểm căn tạm thời chưa có ai đại diện.

## 6. Nếu có sự cố lúc demo

- Ollama không chạy: vẫn làm được phần 2, 3, 4. Phần 1 chọn sẵn loại Nước thay cho Khác và nói rõ đang chạy không có AI.
- Ứng dụng không mở được: dùng ảnh ở `docs/demo/_tam/bon_phan` và video `Demo_SuCo.mp4` (quay ngày 02/01/2027, hơn 3 phút, chỉ có phần 1 và hai tình huống mô tả mơ hồ, mùi gas).

## 7. Phần hai thành viên cần trình bày được

Phân công lấy từ Bảng PL.1. Người phụ trách chính nói trước, nhưng hội đồng có thể hỏi bất kỳ ai nên cả hai cần trả lời được mọi câu ở mục 8.

| Thành viên | Phần việc chính | Nên trình bày |
|---|---|---|
| Lý Như Anh | Khảo sát, nguồn, AS-IS/TO-BE, quy tắc nghiệp vụ, KPI; SRS, use case; giao diện, kiểm thử chức năng và phân quyền; sơ đồ UML, báo cáo, video | Bài toán, use case, demo phần 1 và 2 |
| Dương Gia Huy | Phân tích dữ liệu, ERD, 3NF, ràng buộc; CSDL PostgreSQL; ứng dụng ASP.NET MVC; mô hình AI | Thiết kế dữ liệu, demo phần 3 và 4, kết quả AI |

Cột “Nên trình bày” là gợi ý chia lượt, nhóm tự chốt.

Hồ sơ kiểm thử không ghi ai tìm ra từng lỗi. Mỗi người tự điền lỗi mình thật sự tìm hoặc sửa vào bảng dưới, chọn từ trang “Lỗi và ca chạy lại” của `HoSo_KiemThu.xlsx`. Không nhận lỗi mình không làm, vì câu hỏi tiếp theo thường là “em phát hiện bằng cách nào”.

| Thành viên | Mã lỗi | Phát hiện thế nào | Nguyên nhân | Cách sửa | Ca chứng minh |
|---|---|---|---|---|---|
| Lý Như Anh | | | | | |
| Dương Gia Huy | | | | | |

Một số lỗi dễ minh hoạ bằng demo:

| Mã lỗi | Hiện tượng | Cách sửa | Ca chạy lại |
|---|---|---|---|
| C1 | Quản lý tự thêm được vai trò quản trị cho mình | Kiểm tra quyền của từng phân hệ, chặn tự đổi vai trò | TD-077, TD-078 |
| MC-01 | Mã của căn đã xoá cấp được cho căn khác | Mã duy nhất kể cả căn đã xoá; khôi phục đúng căn cũ | TD-014, TD-017, TT-43-05 |
| TP-02 | Gửi cùng lúc hai xác nhận 60.000 đ cho hoá đơn 100.000 đ, cả hai đều được lưu | Kiểm tra phiên bản hoá đơn khi lưu | TD-060 |
| TP-07 | Duyệt thanh toán đúng lúc hệ thống tính phí trễ thì cả lô hoá đơn quá hạn không được cộng phí | Đọc lại dữ liệu mới, tính lại rồi lưu, tối đa ba lần | TD-203, TD-204, TD-205 |
| CT-05 | Lệnh SQL bỏ hết người đại diện của căn vẫn được nhận | Trigger kiểm tra ở cuối giao dịch | TD-030, TD-035 |
| SC-01 | Khi AI tắt, một số mô tả nguy hiểm không được nâng lên Khẩn cấp | Bổ sung cụm từ, đọc cả tiêu đề | TD-124 |

## 8. Câu hỏi có thể gặp

**Vì sao chỉ mục duy nhất chưa đủ cho người đại diện?** Chỉ mục chặn hai người đại diện, không chặn việc bỏ hết. Nhóm thêm trigger kiểm tra cuối giao dịch. Khi có người chuyển đi, ứng dụng khoá căn, đọc lại những người còn ở rồi bàn giao trong cùng giao dịch.

**Vì sao mã căn đã xoá không được dùng lại?** Hoá đơn và lịch sử cũ vẫn trỏ tới căn đó. Nếu cấp mã cho căn mới thì hai lịch sử lẫn nhau. Muốn dùng lại mã thì khôi phục chính căn cũ.

**Vì sao mã căn là phụ thuộc hàm còn mã toà thì không?** Mã căn duy nhất trên mọi dòng, kể cả dòng đã xoá. Mã toà chỉ duy nhất giữa các toà chưa xoá nên không xác định được một dòng của cả quan hệ; đó là ràng buộc, không phải khoá ứng viên.

**Có bảng nào không đạt BCNF?** Trong lược đồ logic, 22 trên 24 bảng đạt. `HoaDon` chỉ đạt 2NF: hoá đơn phí sửa chữa luôn thuộc căn của yêu cầu sự cố nên có `YeuCauSuCoId → CanHoId`, mà `YeuCauSuCoId` không phải khoá vì một yêu cầu có thể có hoá đơn đã huỷ và hoá đơn lập lại. Nhóm giữ `CanHoId` vì hoá đơn nào cũng phải biết căn nợ, kể cả hoá đơn tháng; ràng buộc LB19 giữ cho hai nơi khớp nhau. `NhatKyPhanLoai` cũng chỉ đạt 2NF vì giữ cả kết quả gốc của mô hình lẫn loại, mức ưu tiên đọc ra từ kết quả đó. Nhóm chấp nhận vì cần bản gốc để truy vết, cần hai cột để lọc, và cả ba cột được ghi cùng lúc, không bao giờ sửa lại.

**Nhóm sự cố lưu ở đâu khi không có bảng riêng?** Mỗi yêu cầu trong nhóm trỏ về một yêu cầu gốc qua cột `YeuCauGocId`. Nhóm không có thông tin nào của riêng nó; ai gộp, lúc nào đã có trong `LichSuYeuCau`. Tách yêu cầu gốc thì thành viên kế tiếp thành gốc mới.

**HoaDon có cột tự tính, vậy còn đạt BCNF không?** Không. Lược đồ logic đã chỉ đạt 2NF vì `YeuCauSuCoId → CanHoId` (câu trên), chưa kể cột tự tính. Khi cài đặt, HoaDon và ChiTietHoaDon còn có thêm cột tổng tiền, còn nợ, thành tiền phụ thuộc vào cột không khoá. Đây là chủ ý, và CSDL tự tính các cột đó nên không thể lệch.

**Vì sao email không phải khoá ứng viên?** Email không được trùng nhưng cho phép để trống, nên không xác định được mọi dòng. Đó là ràng buộc duy nhất.

**Hệ thống đang tính phí trễ mà quản lý duyệt tiền thì sao?** Lần lưu của hệ thống bị từ chối vì hoá đơn đã đổi. Hệ thống đọc lại, tính phí trên số còn nợ mới rồi lưu lại cả lô.

**Hai quản lý cùng duyệt thì xảy ra gì?** Hoá đơn có phiên bản. Người lưu sau thấy phiên bản đã đổi nên bị từ chối và phải mở lại. Trigger ở CSDL còn chặn tổng thu vượt tổng hoá đơn, kể cả khi sửa thẳng bằng SQL.

**Kỳ thu phí khác ngày lập thế nào?** Kỳ là tháng dùng dịch vụ, quyết định lấy chỉ số điện nước nào. Ngày lập quyết định hạn thanh toán. Lập phí tháng 11 trong tháng 12 vẫn là kỳ tháng 11.

**Vì sao mức Khẩn cấp không được tạm dừng?** Tạm dừng làm hạn xử lý dời lại, trong khi sự cố nguy hiểm không chờ được. Muốn dừng thì quản lý phải xác minh, ghi lý do và hạ mức trước.

**AI đúng bao nhiêu?** Đúng loại sự cố 89,1–93,5% trên năm bộ thử. Phát hiện nguy hiểm 93,5–100% trên bốn bộ dùng khi phát triển, nhưng chỉ 68,6% trên 208 phản ánh mới. Bốn bộ đầu đã được dùng để chọn mô hình và chỉnh luật nên số của chúng lạc quan.

**Ai gắn nhãn bộ 208 phản ánh?** AI gắn trước khi chạy mô hình, sau khi chấm thì nhóm đã rà lại toàn bộ. Nhóm chưa có người gắn nhãn độc lập từ đầu nên đó là hướng tiếp theo.

**Hệ thống đã dùng thật chưa?** Chưa. Khảo sát mới ở một chung cư và không có biên bản, dữ liệu là dữ liệu mẫu, chưa thử tải và chưa có cư dân thật dùng thử. Vì vậy nhóm chưa kết luận về hiệu quả khi áp dụng.
