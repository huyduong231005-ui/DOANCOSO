"""Sinh TaoCSDL.sql: lược đồ hiện hành gọn trong một tệp, thay cho chuỗi 37 lần cập nhật.

Lấy câu lệnh của mọi lần cập nhật (dotnet ef, không nối CSDL nào), chạy vào một CSDL tạm rồi xuất lại bằng pg_dump, sau
đó dựng thử tệp vừa sinh khi phiên psql dùng bảng mã WIN1252 như cửa sổ PowerShell tiếng Anh. Tệp có cả bảng
__EFMigrationsHistory nên ứng dụng chạy tiếp được trên CSDL này.

Đặt TEST_PG như chay_kiem_thu.py; cần psql, pg_dump trong PATH hoặc biến PG_BIN. Dùng: python tao_csdl.py <TaoCSDL.sql>
"""
import difflib
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

GOC = Path(__file__).resolve().parents[3]
DAU = """SET client_encoding = 'UTF8';
-- Lược đồ PostgreSQL của hệ thống quản lý vận hành chung cư, sinh bằng docs/kiem-thu/cong_cu/tao_csdl.py.
-- Tạo một CSDL trống rồi chạy tệp này: psql -d <ten_csdl> -v ON_ERROR_STOP=1 -f TaoCSDL.sql
-- Dữ liệu mẫu do ứng dụng tự thêm khi chạy lần đầu trên CSDL này.
"""


def main() -> int:
    ra = Path(sys.argv[1]).resolve()
    kn = {k.strip().lower(): v.strip() for k, v in (x.split("=", 1) for x in os.environ["TEST_PG"].split(";") if x.strip())}
    env = {**os.environ, "PGHOST": kn["host"], "PGPORT": kn.get("port", "5432"), "PGUSER": kn["username"],
           "PGPASSWORD": kn.get("password", ""), "PGCLIENTENCODING": "UTF8"}
    bin_ = Path(os.environ["PG_BIN"]) if os.environ.get("PG_BIN") else None

    def pg(lenh: str, *ts: str, **them: str) -> str:
        r = subprocess.run([str(bin_ / lenh) if bin_ else lenh, *ts], env={**env, **them}, capture_output=True)
        if r.returncode:
            sys.exit(f"{lenh} lỗi: {r.stderr.decode('utf-8', 'replace')[-1500:]}")
        return r.stdout.decode("utf-8").replace("\r", "")  # thân hàm trong tệp nguồn có thể xuống dòng kiểu Windows

    def tam(ten: str) -> str:
        pg("psql", "-qd", "postgres", "-c", f'DROP DATABASE IF EXISTS "{ten}"', "-c", f'CREATE DATABASE "{ten}"')
        return ten

    def xuat(csdl: str) -> str:
        s = pg("pg_dump", "--no-owner", "--no-privileges", "--column-inserts", csdl)
        # Lệnh chỉ có ở bản PostgreSQL mới: bỏ để máy cài bản cũ hơn vẫn chạy được.
        return re.sub(r"^(\\(un)?restrict .*|SET transaction_timeout = 0;)\r?\n", "", s, flags=re.M)

    nguon, thu = f"taocsdl_{os.getpid()}_a", f"taocsdl_{os.getpid()}_b"
    try:
        with tempfile.TemporaryDirectory() as d:
            tep = Path(d) / "capnhat.sql"
            subprocess.run(["dotnet", "ef", "migrations", "script", "--project", str(GOC / "t"), "--no-build", "-o", str(tep)],
                           check=True, stdout=subprocess.DEVNULL)
            pg("psql", "-qd", tam(nguon), "-v", "ON_ERROR_STOP=1", "-f", str(tep))
        ban = xuat(nguon)
        ra.write_text(DAU + ban + "\nRESET search_path;\n", encoding="utf-8", newline="\n")
        pg("psql", "-qd", tam(thu), "-v", "ON_ERROR_STOP=1", "-f", str(ra), PGCLIENTENCODING="WIN1252")
        # PostgreSQL bỏ bớt ngoặc thừa trong ràng buộc khi đọc lại nên so sau khi bỏ dấu ngoặc.
        bo_ngoac = str.maketrans("", "", "()")
        khac = list(difflib.unified_diff(*(x.translate(bo_ngoac).splitlines() for x in (ban, xuat(thu))), "gốc", "dựng lại", lineterm="", n=0))
        if khac:
            sys.exit("CSDL dựng từ tệp vừa sinh khác CSDL gốc:\n" + "\n".join(khac[:20]))
        dem = pg("psql", "-Atd", thu, "-c", "SELECT count(*) FROM information_schema.tables WHERE table_schema='public' AND table_type='BASE TABLE'")
    finally:
        for ten in (nguon, thu):
            pg("psql", "-qd", "postgres", "-c", f'DROP DATABASE IF EXISTS "{ten}"')
    print(f"Đã sinh {ra} ({ra.stat().st_size / 1024:.0f} KB, {dem.strip()} bảng), dựng thử khớp.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
