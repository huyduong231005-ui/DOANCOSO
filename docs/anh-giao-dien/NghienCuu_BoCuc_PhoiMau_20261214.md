# Nghiên cứu bố cục, phối màu và chuyển động cho giao diện hệ thống chung cư

Ngày 14/12/2026. Tài liệu này tổng hợp hướng dẫn của các tổ chức và cá nhân về thiết kế giao diện, đối chiếu với giao diện hiện tại của web (`t/`), rồi chia lại các giai đoạn cải tổ.

## 1. Nguồn đã đọc

| Nguồn | Loại | Dùng cho |
|---|---|---|
| Nielsen Norman Group – *Data Tables: Four Major User Tasks* (Laubheimer, 2022) | Tổ chức nghiên cứu UX | Bảng dữ liệu |
| Nielsen Norman Group – *Dashboards: Making Charts and Graphs Easier to Understand* (Laubheimer, 2017) | Tổ chức nghiên cứu UX | Bảng điều khiển, biểu đồ |
| Radix Colors – *Understanding the scale* (WorkOS) | Hệ màu mã nguồn mở | Thang màu 12 bậc |
| Material Design 3 – *Color roles* (Google) | Design system | Vai trò màu, cặp màu chữ/nền |
| IBM Carbon – *Motion* (cập nhật 08/2026) | Design system | Thời lượng, đường cong chuyển động |
| Atlassian Design – *Spacing* | Design system | Thang khoảng cách 8px, nguyên tắc nhóm |
| IBM Carbon – *Spacing*, *2x Grid* | Design system | Lưới, khoảng cách bố cục |
| *Refactoring UI* (Adam Wathan, Steve Schoger) – qua các bản tóm tắt | Sách của cá nhân | Bảng màu, màu xám, phân cấp |
| Vietnamese Typography (vietnamesetypography.com) – *Design Challenges* | Tài liệu chữ Việt | Dấu tiếng Việt |
| Be Vietnam Pro (Lâm Bảo, Tony Le, ViệtAnh Nguyễn) | Font Việt | Chữ giao diện |
| Case study CyHome (portfolio của một UI/UX designer) | Chia sẻ cá nhân | Hệ sinh thái app chung cư Việt Nam |

## 2. Nguyên tắc rút ra

### 2.1 Bố cục

1. **Bảng điều khiển trả lời câu hỏi trong một cái nhìn, không để khám phá** (NN/g). Trang của ban quản lý là bảng điều khiển vận hành: đặt thứ cần hành động ngay (sự cố quá hạn SLA, hoá đơn quá hạn) lên trên cùng, phân tích sâu để sang trang báo cáo.
2. **Biểu đồ dùng độ dài và vị trí** (cột, đường, chấm). NN/g khuyên tránh biểu đồ tròn và vành khuyên vì mắt ước lượng góc và diện tích kém. Màu không dùng để biểu diễn độ lớn, và không chỉ dựa vào màu (khoảng 8% nam giới mù màu).
3. **Bảng dữ liệu phục vụ 4 việc** (NN/g): tìm bản ghi, so sánh, xem/sửa một dòng, thao tác trên bản ghi. Cụ thể:
   - cột đầu là định danh người đọc được (mã căn, mã yêu cầu kèm tiêu đề), không phải ID máy;
   - cột xếp theo mức quan trọng, cột liên quan đứng cạnh nhau;
   - bộ lọc dễ thấy, và **hiện rõ là đang lọc**;
   - bảng dài thì cố định dòng tiêu đề; viền nhạt, kẻ sọc hoặc tô dòng khi rê chuột để không lạc dòng;
   - sửa sâu một bản ghi thì dùng trang riêng hoặc panel bên, hạn chế modal che các dòng khác.
4. **Khoảng cách tạo nghĩa** (Atlassian): thứ liên quan đặt gần, thứ khác nhóm đặt xa; cùng loại thì cùng khoảng cách; dùng cỡ và khoảng trắng để xếp hạng, không cho mọi thứ nặng như nhau.
5. **Thang khoảng cách cố định trên nền 8px** (Atlassian; Carbon cùng logic nhân đôi): 2, 4, 6, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80. Nhỏ (0–8) cho trong thành phần, vừa (12–24) cho thẻ và nút, lớn (32–80) cho bố cục trang.
6. **Thống nhất giữa các ứng dụng** (case study CyHome): ban quản lý, kỹ thuật viên, cư dân dùng chung thành phần và ngôn ngữ; mỗi màn hình một mục đích rõ.

### 2.2 Màu

1. **Màu theo vai trò, không theo mã hex** (Material 3): nền (surface), chữ trên nền (on-surface), màu nhấn chính (primary) cho hành động quan trọng nhất, màu lỗi (error). Màu chỉ dùng đúng cặp đã định để giữ tương phản.
2. **Mỗi màu một thang 12 bậc, mỗi bậc một việc** (Radix):

   | Bậc | Việc |
   |---|---|
   | 1–2 | Nền trang, nền phụ (sidebar, dòng kẻ sọc, thẻ) |
   | 3 / 4 / 5 | Nền thành phần: thường / rê chuột / đang chọn |
   | 6 / 7 / 8 | Viền: không tương tác / có tương tác / rê chuột và vòng focus |
   | 9 / 10 | Nền đặc (nút chính) / rê chuột |
   | 11 / 12 | Chữ tương phản thấp / chữ tương phản cao |

   Radix bảo đảm bậc 11 và 12 đạt APCA Lc 60 và Lc 90 trên nền bậc 2.
3. **Bảng màu gọn** (Refactoring UI): 8–10 sắc xám, 1–2 màu chính (mỗi màu 5–10 sắc), cộng màu trạng thái (đỏ xoá/lỗi, vàng cảnh báo, xanh lá thành công). Định nghĩa sẵn mọi sắc, không sinh lúc chạy bằng làm sáng hay làm tối. Không đặt chữ xám lên nền màu. Xám có thể pha xanh (lạnh) hoặc vàng (ấm).
4. **Tương phản tối thiểu** (WCAG 2.2): chữ thường 4,5:1, chữ lớn và thành phần giao diện 3:1.

### 2.3 Chữ tiếng Việt

1. Be Vietnam Pro được thiết kế riêng cho dấu tiếng Việt, đúng lựa chọn hiện tại, nên giữ.
2. Dấu là để phân biệt nghĩa, nên dấu phải rõ như chữ gốc và không đụng chữ bên cạnh (Vietnamese Typography). Thân bài tiếng Việt nên có line-height khoảng 1,5–1,6, kiểm bằng chữ thật như "Nguyễn", "trường", "Đà Nẵng", "ẶỖ" viết hoa.
3. Cỡ chữ nhỏ nhất cho nội dung khoảng 12px. Dấu ở cỡ 8–10px rất khó đọc.

### 2.4 Chuyển động (Carbon)

1. Hai kiểu chuyển động:
   - **Productive** (gọn, nhanh) cho việc hằng ngày: nút, dropdown, mở rộng, bảng.
   - **Expressive** (rõ hơn) chỉ cho khoảnh khắc quan trọng: mở trang mới, bấm nút chính, thông báo hệ thống.
2. Thời lượng: 70ms (nút, công tắc), 110ms (mờ dần), 150ms (mở rộng nhỏ), 240ms (mở rộng, toast), 400ms (mở rộng lớn, thông báo quan trọng), 700ms (làm tối nền). Phản hồi khi bấm nên nằm trong 90–120ms.
3. Đường cong: không dùng tuyến tính.

   | Loại | Productive | Expressive |
   |---|---|---|
   | standard | `cubic-bezier(0.2, 0, 0.38, 0.9)` | `cubic-bezier(0.4, 0.14, 0.3, 1)` |
   | entrance | `cubic-bezier(0, 0, 0.38, 0.9)` | |
   | exit | `cubic-bezier(0.2, 0, 1, 0.9)` | |
4. Mỗi chuyển động phải trả lời được "giải quyết vấn đề gì". Tôn trọng `prefers-reduced-motion`.

## 3. Đối chiếu với giao diện hiện tại (kiểm kê `t/wwwroot/css`, 14/12/2026)

| Hạng mục | Hiện trạng | So với nguyên tắc |
|---|---|---|
| Màu | 91 mã hex + 83 giá trị rgba/hsl khác nhau. Màu chính `#001e40` (navy) | Thiếu thang màu theo vai trò; nhiều sắc gần giống nhau |
| Biến CSS | 3 bộ riêng: `admin.css` 41 biến, `admin-bql.css` 11, `luxe-haven.css` 12 | Ba khu không chung một nguồn màu và khoảng cách |
| Cỡ chữ | 85 giá trị, có cả 8px, 9px, 10px, 12.5px, 13.5px | Cần thang 6–8 cỡ, nhỏ nhất 12px |
| Line-height | Chủ yếu 1–1,25; chỉ vài chỗ 1,5–1,7 | Thân bài tiếng Việt nên 1,5–1,6 |
| Khoảng cách | 169 giá trị padding/margin/gap | Cần thang 8px cố định |
| Bo góc, bóng | 28 kiểu bo góc, 48 kiểu bóng | Nên 3–4 bo góc, 3 mức bóng |
| Chuyển động | 52 khai báo, nhiều đường cong nảy (`0.34, 1.56, …`), 0,8s ở một chỗ | Nên productive 70–240ms; nảy chỉ cho khoảnh khắc đặc biệt |
| Style viết thẳng | 227 thuộc tính `style="…"` trong `.cshtml` | Khó thống nhất, nên chuyển thành lớp CSS |
| Truy cập | 3 chỗ `:focus-visible`, 2 chỗ `prefers-reduced-motion` | Cần áp toàn bộ |
| Bảng điều khiển | Có biểu đồ vành khuyên "Cơ cấu khoản thu" | NN/g khuyên đổi sang thanh ngang có nhãn % |
| Tailwind | `tailwind-local.js` 409KB biên dịch trong trình duyệt (chỉ khu công khai) | Nên biên dịch sẵn bằng Standalone CLI |

Điểm đang tốt và cần giữ: tông navy thống nhất, font Be Vietnam Pro, thẻ số liệu đầu trang, cột đầu bảng là mã và tiêu đề đọc được, nhãn trạng thái có chữ (không chỉ có màu), dòng tiến độ yêu cầu dạng mốc thời gian.

## 4. Các giai đoạn (chia lại theo nghiên cứu)

Mốc nghiệm thu hoàn chỉnh là 20/12/2026. Ảnh giao diện trong báo cáo (`Hình 4.*`) chụp từ giao diện hiện tại, nên giai đoạn nào làm trước 20/12 phải chụp lại ảnh hoặc giữ thay đổi đủ nhỏ để ảnh cũ vẫn đúng.

### Giai đoạn 0. Chuẩn bị (khoảng nửa ngày)
- Commit hiện trạng (đang có 126 thay đổi chưa commit).
- Chụp ảnh "trước" các trang chính của 3 vai trò bằng Playwright, để so sánh sau mỗi giai đoạn.
- Chốt **bộ token** trong một file `wwwroot/css/tokens.css`:
  - màu: navy chính, xám lạnh và 4 màu trạng thái, mỗi màu 12 bậc theo cách Radix, tạo bằng OKLCH; đặt tên theo vai trò (`--mau-nen`, `--mau-chu-phu`, `--mau-chinh-9`…);
  - chữ: thang 12, 13, 14, 16, 18, 20, 24, 30px; line-height 1,5 cho thân bài, 1,25 cho tiêu đề;
  - khoảng cách theo thang 8px, 3 bo góc, 3 mức bóng;
  - chuyển động theo bảng Carbon ở mục 2.4.
- Kiểm tương phản mọi cặp chữ/nền đạt WCAG 4,5:1.

### Giai đoạn 1. Đồng bộ nền tảng, chỉ sửa CSS (1–1,5 ngày; có thể làm trước 20/12)
- Thay giá trị rời rạc trong `admin.css`, `admin-bql.css`, `luxe-haven.css`, `auth-pages.css` bằng token. Không đổi HTML, không đổi luồng.
- Nâng chữ nhỏ nhất lên 12px, line-height thân bài 1,5; số tiền và số liệu dùng `font-variant-numeric: tabular-nums`, căn phải.
- Nhãn trạng thái (ưu tiên, trạng thái yêu cầu, hoá đơn) dùng chung một bộ màu nền bậc 3 + chữ bậc 11.
- Chuyển động productive cho nút, dropdown, bảng; chuyển trang bằng View Transitions; tắt hết khi `prefers-reduced-motion`.
- `:focus-visible` cho mọi phần tử tương tác.
- Nghiệm thu: chạy bộ test (174), chụp ảnh "sau" so với "trước", rà tương phản. Nếu ảnh khác đáng kể thì chụp lại `Hình 4.*` cho báo cáo.

### Giai đoạn 2. Bố cục theo tác vụ (sau 20/12)
- Bảng điều khiển: hàng đầu là "việc cần làm ngay" (sự cố quá hạn SLA, hoá đơn quá hạn); đổi vành khuyên sang thanh ngang; biểu đồ tiền thu có nhãn giá trị.
- Bảng dữ liệu theo 4 tác vụ của NN/g: thanh lọc cố định trên bảng, hiện "đang lọc: …" kèm nút xoá lọc, dòng tiêu đề cố định, tô dòng khi rê chuột, ẩn/hiện cột ở bảng rộng.
- Trang chi tiết: tiêu đề, trạng thái và nút hành động chính cùng một hàng; thông tin phụ ở cột phải (giữ kiểu trang yêu cầu hiện tại).
- Chuyển Tailwind sang Standalone CLI (gói `Tailwind.MSBuild`), bỏ `tailwind-local.js`.

### Giai đoạn 3. Thành phần dùng chung (sau 20/12)
- Gom 3 bộ CSS thành một hệ thành phần (theo phong cách Basecoat UI hoặc tự viết partial Razor): nút, ô nhập, bảng, thẻ, nhãn, toast, panel bên.
- Chuyển 227 `style="…"` thành lớp CSS.
- Alpine.js thay các đoạn jQuery bật/tắt; htmx cho lọc bảng không tải lại trang (tuỳ chọn).
- Giao diện tối (tuỳ chọn) dựa trên chính các token đã có.

### Giai đoạn 4. Rà soát và thử với người dùng
- Rà khả năng truy cập (bàn phím, trình đọc màn hình, tương phản), đo tốc độ tải trang.
- Cho mỗi vai trò (quản lý, kỹ thuật viên, cư dân) làm 2–3 việc chính, ghi lại chỗ vướng.

## 5. Liên kết

- https://www.nngroup.com/articles/data-tables/
- https://www.nngroup.com/articles/dashboards-preattentive/
- https://www.radix-ui.com/colors/docs/palette-composition/understanding-the-scale
- https://m3.material.io/styles/color/roles
- https://carbondesignsystem.com/elements/motion/overview/
- https://atlassian.design/foundations/spacing
- https://www.ibm.com/standards/carbon/guidelines/spacing/
- https://github.com/Swapnil-ingle/refactoring-ui-notes
- https://www.sglavoie.com/posts/2023/09/09/book-summary-refactoring-ui/
- https://www.vietnamesetypography.com/design-challenges/
- https://fontsource.org/fonts/be-vietnam-pro/about
- https://by-linh.vercel.app/cyhome-case-study.html
