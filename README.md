# Hệ thống quản lý vận hành chung cư tích hợp AI phân loại và điều phối sự cố

Đồ án chuyên ngành. Ứng dụng web cho ban quản lý, kỹ thuật viên và người dùng (cư dân): khu, toà, căn hộ, cư trú và hợp đồng; thu phí và công nợ; tiếp nhận, phân loại, giao việc và nghiệm thu sự cố; báo cáo.

Công nghệ: ASP.NET Core MVC trên .NET 10, Entity Framework Core, PostgreSQL 18, Ollama chạy mô hình `qwen3-suco7`.

| Thư mục | Nội dung |
|---|---|
| `t` | Ứng dụng web |
| `t.Tests` | Kiểm thử tự động |
| `ml` | Dữ liệu, công cụ huấn luyện và đánh giá mô hình AI |
| `docs` | Hồ sơ kiểm thử, dữ liệu AI, kịch bản demo |

## Cài đặt và chạy

Các lệnh dưới đây chạy trong PowerShell, đứng ở thư mục gốc của kho mã.

### 1. Chuẩn bị

Cài .NET SDK 10 và PostgreSQL 18. Tài khoản PostgreSQL cần quyền tạo CSDL. Muốn dùng AI thì cài thêm Ollama.

### 2. Khai báo kết nối

```powershell
Copy-Item t/.env.example t/.env
```

Mở `t/.env` và điền dòng `ConnectionStrings__DefaultConnection`:

```text
ConnectionStrings__DefaultConnection=Host=localhost;Port=5432;Database=chungcu;Username=<tài khoản>;Password=<mật khẩu>
```

Điền thêm một mật khẩu tự chọn vào dòng `Demo__Password` để đăng nhập được bằng tài khoản mẫu; để trống thì các tài khoản này bị tắt.

Nên đặt tên một CSDL chưa có: lần chạy đầu ứng dụng tự tạo CSDL, tạo bảng và nạp dữ liệu mẫu. Tệp `.env` không được đưa lên kho mã. Giá trị trong `.env` được ưu tiên hơn biến môi trường cùng tên.

Ứng dụng chỉ gửi thư thật khi đã điền `Smtp__User` và `Smtp__Password`.

### 3. Nạp mô hình AI (không bắt buộc)

Tệp `qwen3-suco7.Q4_K_M.gguf` nặng khoảng 2,5 GB nên không nằm trong kho mã. Chép tệp này vào `ml/train` rồi chạy:

```powershell
Set-Location ml/train; ollama create qwen3-suco7 -f Modelfile.suco7; Set-Location ../..
```

Địa chỉ Ollama đặt ở mục `Ollama:BaseUrl` của `t/appsettings.json`, mặc định là `http://127.0.0.1:11434`. Để trống mục này thì ứng dụng chạy không có AI. Khi AI tắt hoặc lỗi, yêu cầu sự cố vẫn được lưu và giao việc theo loại người báo chọn; luật từ khoá nguy hiểm vẫn hoạt động.

### 4. Chạy

```powershell
Set-Location t; dotnet run
```

Mở `http://localhost:5073`. Ứng dụng chỉ nhận địa chỉ `localhost`; muốn mở từ máy khác thì điền `AllowedHosts` trong `t/.env` bằng tên miền hoặc địa chỉ IP của máy chủ.

## Tài khoản thử

Ứng dụng tự tạo tài khoản mẫu cho từng vai trò: `admin`, `quanly`, `tho.dien`, `tho.nuoc`, `tho.maylanh`, `tho.moc`, `tho.nhomkinh`, `renter`, `renter2`, `renter3`, `renter4`. Email đầy đủ là tên đó cộng `@luxehaven.vn`.

Các tài khoản này **mặc định bị tắt**, mã nguồn không chứa mật khẩu. Muốn đăng nhập thử thì điền `Demo__Password` trong `t/.env` (tự chọn, từ 6 ký tự, có chữ thường và chữ số) rồi chạy lại ứng dụng; cả 11 tài khoản dùng chung mật khẩu này. Không đặt giá trị này khi chạy thật.

## Kiểm thử

Kiểm thử trong bộ nhớ, không cần PostgreSQL, khoảng 4 phút (cần Python 3.12 trở lên):

```powershell
python docs/kiem-thu/cong_cu/chay_kiem_thu.py --ra out/ket-qua-moi --bo-nho
```

Cách chạy đủ các ca trên PostgreSQL và trên trình duyệt ghi ở [docs/kiem-thu/HuongDan_ChayLai.md](docs/kiem-thu/HuongDan_ChayLai.md). Tệp đó viết cho gói hồ sơ kiểm thử; khi chạy từ kho mã thì bỏ phần `ma-nguon/` trong đường dẫn.
