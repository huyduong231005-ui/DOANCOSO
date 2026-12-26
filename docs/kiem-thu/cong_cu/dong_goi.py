"""Gom gói minh chứng kiểm thử gửi giảng viên.

  python dong_goi.py nguon <thư mục gói>      chép mã nguồn sạch vào <gói>/ma-nguon, in mã băm phiên bản
  python dong_goi.py kiem <thư mục gói>       quét thông tin riêng, đối chiếu mã băm, ghi DanhSachTep.txt rồi nén .zip

Giữa hai lệnh: chạy kiểm thử từ <gói>/ma-nguon (HuongDan.md) và chép kết quả vào <gói>/minh-chung.
"""
import getpass
import hashlib
import re
import shutil
import subprocess
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[3]
LAY = ["t", "t.Tests", "t.slnx", "docs/kiem-thu/cong_cu"]
# Ảnh tải lên và thư ghi lúc chạy là dữ liệu máy; e2e_test.ps1 là script của bản cũ, có sẵn thông tin đăng nhập SQL Server.
BO = re.compile(r"^t/(wwwroot/(uploads|dev-emails)|dev-emails)/|/__pycache__/|^t/scripts/e2e_test\.ps1$")
THU_VIEN = "/wwwroot/lib/"  # thư viện của bên thứ ba, có email tác giả
DUOI_CHU = {".cs", ".cshtml", ".json", ".md", ".txt", ".py", ".xml", ".js", ".css", ".sql", ".ps1", ".sh", ".csproj", ".slnx", ".html", ".example"}
RIENG = {
    "đường dẫn máy": r"[A-Za-z]:\\+Users\\+\w+|[A-Za-z]:\\+DOANCOSO",
    "tên máy": r"\bLAPTOP-\w+|\bDESKTOP-\w{5,}",
    "hộp thư thật": r"[\w.+-]+@(gmail|outlook|yahoo|hotmail)\.com",
    "mật khẩu kết nối": r"(?i)(?:password|pwd)=(?!self\.|…|\.\.\.|[{<(\[*$%&])[^;\"'\s]+",
    "khoá riêng": r"-----BEGIN [A-Z ]*PRIVATE KEY|\bsk-[A-Za-z0-9]{20,}|\bgh[pousr]_[A-Za-z0-9]{20,}",
}


def ma_bam(nguon: Path) -> str:
    """Mã băm nội dung hai dự án t và t.Tests; đổi một ký tự trong mã nguồn thì mã băm đổi."""
    h = hashlib.sha256()
    for f in sorted((f for d in ("t", "t.Tests") for f in (nguon / d).rglob("*") if f.is_file()), key=lambda f: f.relative_to(nguon).as_posix()):
        ten = f.relative_to(nguon).as_posix()
        if re.search(r"/(bin|obj)/", ten) or BO.search(ten):
            continue
        h.update(ten.encode() + b"\0" + hashlib.sha256(f.read_bytes()).digest())
    return h.hexdigest()[:12]


def nguon(goi: Path) -> None:
    dich = goi / "ma-nguon"
    if dich.exists():
        sys.exit(f"{dich} đã có, chọn thư mục khác.")
    ds = subprocess.run(["git", "-c", "core.quotepath=off", "ls-files", "-co", "--exclude-standard", "--", *LAY],
                        cwd=GOC, capture_output=True, check=True).stdout.decode("utf-8").splitlines()
    ds = [d for d in dict.fromkeys(ds) if (GOC / d).is_file() and not BO.search(d)]
    lot = [d for d in ds if Path(d).name == ".env" or Path(d).suffix in {".dump", ".pfx", ".key", ".pem"}]
    if lot:
        sys.exit(f"Có tệp không được gửi: {lot}")
    for d in ds:
        (dich / d).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(GOC / d, dich / d)
    print(f"{len(ds)} tệp, mã băm {ma_bam(dich)}")


def kiem(goi: Path) -> None:
    loi = []
    for f in sorted(goi.rglob("*")):
        ten = f.relative_to(goi).as_posix()
        if f.name == ".env" or re.search(r"/(bin|obj|uploads|dev-emails|__pycache__)(/|$)", "/" + ten):
            loi.append(f"{ten}: không được có trong gói")
            continue
        if not f.is_file():
            continue
        # Tệp nhị phân (dll, ảnh) cũng có thể mang tên người dùng của máy dựng.
        tho, ten_may = f.read_bytes(), "Users\\" + getpass.getuser()
        if ten_may.encode() in tho or ten_may.encode("utf-16-le") in tho:
            loi.append(f"{ten}: chứa đường dẫn của người dùng trên máy này")
        if f.suffix.lower() in DUOI_CHU and THU_VIEN not in "/" + ten:
            chu = f.read_text(encoding="utf-8", errors="replace")
            loi += [f"{ten}: {loai}: {m.group(0)[:12]}…" for loai, mau in RIENG.items() for m in re.finditer(mau, chu)]
    bam = ma_bam(goi / "ma-nguon")
    for kq in (goi / "minh-chung").rglob("ket_qua*"):
        if bam not in kq.read_text(encoding="utf-8"):
            loi.append(f"{kq.name}: không phải kết quả của bản mã nguồn {bam}")
    if loi:
        sys.exit("\n".join(loi))
    tep = [f for f in sorted(goi.rglob("*")) if f.is_file() and f.name != "DanhSachTep.txt"]
    (goi / "DanhSachTep.txt").write_text(f"Mã băm mã nguồn (t, t.Tests): {bam}\n" + "\n".join(
        f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.relative_to(goi).as_posix()}" for f in tep), encoding="utf-8")
    zip_ = shutil.make_archive(str(goi), "zip", goi.parent, goi.name)
    print(f"{len(tep) + 1} tệp, mã băm {bam}, {Path(zip_).stat().st_size / 1e6:.1f} MB → {zip_}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    if len(sys.argv) != 3 or sys.argv[1] not in ("nguon", "kiem"):
        sys.exit(__doc__)
    {"nguon": nguon, "kiem": kiem}[sys.argv[1]](Path(sys.argv[2]).resolve())
