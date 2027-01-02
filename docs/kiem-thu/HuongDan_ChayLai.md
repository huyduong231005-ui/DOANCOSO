# Hướng dẫn chạy lại kiểm thử

Gói này gồm mã nguồn, bản dựng, kết quả chạy và ảnh minh chứng của hệ thống quản lý vận hành chung cư. Các lệnh dưới đây chạy trong PowerShell, đứng ở thư mục vừa giải nén.

| Thư mục, tệp | Nội dung |
|---|---|
| `HoSo_KiemThu.xlsx` | Danh sách từng ca, kết quả, danh mục lỗi và bảng đối chiếu với Bảng 5.2 |
| `ma-nguon` | Mã nguồn ứng dụng (`t`), kiểm thử tự động (`t.Tests`), công cụ chạy lại |
| `ban-dung` | Bản dựng cho Windows 64 bit, dựng từ đúng `ma-nguon` |
| `minh-chung` | Kết quả hai lượt kiểm thử tự động, kết quả và ảnh của 33 ca trên trình duyệt |
| `DanhSachTep.txt` | Mã băm mã nguồn và mã SHA-256 của từng tệp |

## 1. Chuẩn bị

- .NET SDK 10 và PostgreSQL 18. Tài khoản PostgreSQL cần quyền tạo CSDL.
- Python 3.12 trở lên. Riêng 33 ca trên trình duyệt cần thêm hai lệnh:

```powershell
pip install playwright psycopg2-binary
```

```powershell
playwright install chromium
```

Khai báo máy chủ PostgreSQL dùng để thử, thay các phần trong dấu ngoặc nhọn:

```powershell
$env:TEST_PG = "Host=localhost;Port=5432;Database=postgres;Username=<tài khoản>;Password=<mật khẩu>"
```

Các công cụ tự tạo CSDL có tên bắt đầu bằng `tests-` hoặc `kiemthu_`, nạp dữ liệu mẫu rồi xoá khi xong. CSDL có sẵn trên máy chủ không bị đụng tới. Dữ liệu mẫu nằm ở `ma-nguon/t/Data/SeedData.cs` và `SeedIncidentHistory.cs`; toàn bộ là dữ liệu mô phỏng.

## 2. Kiểm thử tự động

Trên PostgreSQL, khoảng 4 đến 6 phút:

```powershell
python ma-nguon/docs/kiem-thu/cong_cu/chay_kiem_thu.py --ra ket-qua-moi
```

Trong bộ nhớ, không cần PostgreSQL, khoảng 4 phút:

```powershell
python ma-nguon/docs/kiem-thu/cong_cu/chay_kiem_thu.py --ra ket-qua-moi --bo-nho
```

Hai ca gọi mô hình AI thật được báo bỏ qua, trừ khi máy có Ollama với mô hình `qwen3-suco7` và đã đặt `$env:LUXE_TEST_OLLAMA = "http://127.0.0.1:11434"`. Lượt trong bộ nhớ còn bỏ qua các ca cần PostgreSQL.

Chạy riêng một ca, ví dụ ca hai quản lý cùng duyệt một khoản thanh toán:

```powershell
python ma-nguon/docs/kiem-thu/cong_cu/chay_kiem_thu.py --ra ket-qua-moi --loc "FullyQualifiedName~TwoManagers_SamePending_ExactlyOnce"
```

## 3. 33 ca trên trình duyệt

Khoảng 2 phút. Công cụ tự mở ứng dụng, thao tác bằng Chromium và chụp ảnh từng ca. AI được trỏ tới một địa chỉ không phản hồi để thử trường hợp AI lỗi; không có thư nào được gửi đi.

```powershell
python ma-nguon/docs/kiem-thu/cong_cu/chay_ca_trinh_duyet.py --web ban-dung --ra ket-qua-moi/trinh-duyet
```

## Đo tải nhiều người dùng

Khoảng 4 phút. Công cụ cho 50, 100 rồi 200 tài khoản cư dân cùng xem trang, báo sự cố và gửi xác nhận chuyển khoản, trong khi năm phiên quản lý cùng duyệt. Đo xong, nó soát lại số liệu trong CSDL tạm rồi xoá CSDL đó. Nên đóng bớt ứng dụng khác khi đo. Kết quả của nhóm nằm ở `minh-chung/tai.json` và trang “Đo tải” trong `HoSo_KiemThu.xlsx`.

```powershell
pip install httpx psutil psycopg2-binary
```

```powershell
python ma-nguon/docs/kiem-thu/cong_cu/do_tai.py --web ban-dung --ra ket-qua-moi/tai.json
```

## 4. Mở ứng dụng để xem trực tiếp

Tạo một CSDL trống (ví dụ `chungcu_xem`), khai báo chuỗi kết nối rồi chạy. Lần đầu ứng dụng tự tạo bảng và dữ liệu mẫu. Nếu muốn tạo bảng trước bằng tệp `TaoCSDL.sql` thì chạy `psql -d chungcu_xem -v ON_ERROR_STOP=1 -f TaoCSDL.sql`; tệp này được sinh bằng `ma-nguon/docs/kiem-thu/cong_cu/tao_csdl.py`.

```powershell
$env:ConnectionStrings__DefaultConnection = "Host=localhost;Port=5432;Database=chungcu_xem;Username=<tài khoản>;Password=<mật khẩu>"
```

```powershell
Set-Location ban-dung; ./t.exe --urls http://localhost:5099
```

Tài khoản mẫu bị tắt nếu chưa đặt mật khẩu: trước khi chạy, đặt `$env:Demo__Password` bằng một mật khẩu tự chọn (từ 6 ký tự, có chữ thường và chữ số), rồi đăng nhập bằng `admin@luxehaven.vn`, `quanly@luxehaven.vn`, `renter@luxehaven.vn`… với mật khẩu đó. Các công cụ kiểm thử tự sinh mật khẩu riêng nên không cần bước này. Ứng dụng chỉ nhận địa chỉ `localhost`; muốn mở từ máy khác thì đặt thêm `$env:AllowedHosts` bằng tên hoặc địa chỉ IP của máy chủ.

## 5. Dựng lại hồ sơ và bản dựng

```powershell
python ma-nguon/docs/kiem-thu/cong_cu/ho_so_kiem_thu.py ket-qua-moi HoSo_moi.xlsx
```

```powershell
dotnet publish ma-nguon/t/t.csproj -c Release -r win-x64 --self-contained false -p:DebugType=none "-p:PathMap=$PWD\ma-nguon=ma-nguon" -o ban-dung-moi
```
