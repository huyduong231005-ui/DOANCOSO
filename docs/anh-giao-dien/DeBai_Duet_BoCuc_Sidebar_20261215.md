Mình cần bạn nghiên cứu cách làm giao diện cho web quản lý vận hành chung cư của nhóm mình (đồ án chuyên ngành). Mình đặc biệt thích bố cục có thanh bên (sidebar). Chưa cần viết code, chỉ cần nghiên cứu và đề xuất. Trả lời bằng tiếng Việt, có nguồn cho từng ý.

HIỆN TRẠNG
- Công nghệ: ASP.NET Core 10 MVC, trang Razor dựng ở server (72 trang), CSS tự viết + jQuery. Không dùng React. Font Be Vietnam Pro, icon Material Symbols, màu chính navy #001e40.
- 3 khu, 3 vai trò, khu nào cũng đã có sidebar trái + thanh trên (breadcrumb, tên người dùng, nút đăng xuất). Màn hình hẹp thì sidebar ẩn, bấm nút menu để mở.
  - Ban quản lý: Bảng điều khiển | Khu căn hộ: Khu & toà nhà, Căn hộ, Cư dân | Thu phí: Hoá đơn & công nợ, Chỉ số điện/nước | Vận hành: Sự cố & bảo trì, Báo cáo | Quản trị: Tài khoản & phân quyền, Nhật ký hệ thống.
  - Kỹ thuật viên: Việc đang làm, Đã xong.
  - Cư dân: Trang chính, Phí & hoá đơn, Điện/Nước, Báo sự cố, Hồ sơ.
- Có sẵn panel trượt bên phải (drawer) để xem chi tiết.
- Điểm yếu đã đo: CSS rời rạc (khoảng 174 mã màu, 85 cỡ chữ, 169 giá trị khoảng cách, 3 bộ biến CSS riêng cho 3 khu), gần như không có chuyển động, bảng điều khiển có biểu đồ vành khuyên.
- Nhóm đã đọc: NN/g (bảng dữ liệu, dashboard), Material 3 color roles, Radix Colors 12 bậc, IBM Carbon (motion, spacing), Atlassian spacing, Refactoring UI. Không cần nhắc lại phần này, hãy đi sâu vào sidebar và bố cục.

VIỆC CẦN NGHIÊN CỨU
1. Sidebar cho web quản trị: nên rộng bao nhiêu, thu gọn thành dải icon (rail) khi nào, nhóm mục và tiêu đề nhóm, trạng thái đang chọn, huy hiệu đếm (ví dụ số sự cố quá hạn), ô tìm kiếm hoặc bảng lệnh (Ctrl+K), vị trí thông tin tài khoản, nhớ trạng thái thu gọn, hành vi trên điện thoại (ngăn kéo hay thanh tab dưới), khả năng truy cập (bàn phím, aria-current).
2. So sánh sidebar của 5–8 sản phẩm hoặc design system tiêu biểu (ví dụ Linear, Stripe Dashboard, Vercel, Notion, Atlassian side navigation, IBM Carbon UI shell, Material navigation drawer/rail, GOV.UK hoặc USWDS side navigation). Mỗi cái: điểm hay, điểm không hợp với hệ thống chung cư.
3. Cư dân và kỹ thuật viên chủ yếu dùng điện thoại, ban quản lý dùng máy tính. Mỗi vai trò nên dùng sidebar, thanh tab dưới hay kết hợp?
4. Đề xuất cấu trúc menu mới cho từng vai trò dựa trên danh sách mục ở trên (đổi nhóm, đổi tên, thêm huy hiệu nếu hợp lý), và bố cục khung trang: sidebar + thanh trên + vùng nội dung + panel trượt phải.
5. Mô tả 2–3 phương án bố cục khung trang (wireframe dạng chữ hoặc ASCII) kèm ưu nhược điểm, rồi chọn một phương án.
6. Gợi ý số đo cụ thể: chiều rộng sidebar mở và thu gọn, cỡ chữ và chiều cao mục menu, khoảng cách, thời lượng và đường cong khi mở/thu gọn.

KẾT QUẢ MONG MUỐN
Một bản nghiên cứu (tài liệu hoặc file) gồm: tóm tắt khuyến nghị đầu trang, bảng so sánh các sản phẩm, cấu trúc menu đề xuất cho 3 vai trò, 2–3 wireframe và phương án chọn, bảng số đo, danh sách nguồn có liên kết.
