"""Chạy toàn bộ kiểm thử tự động và ghi kết quả đã lược thông tin máy.

Đặt TEST_PG = "Host=…;Port=…;Database=postgres;Username=…;Password=…" (máy chủ PostgreSQL dùng để thử, tài khoản được
quyền tạo CSDL). Mỗi nhóm ca tự tạo CSDL tests-<mã> rồi xoá, không đụng CSDL có sẵn. Với --bo-nho thì không cần TEST_PG:
chạy trên CSDL trong bộ nhớ, các ca cần PostgreSQL được báo bỏ qua. Ca gọi mô hình AI thật chỉ chạy khi đặt
LUXE_TEST_OLLAMA (vd http://127.0.0.1:11434) và máy có mô hình qwen3-suco7.

Dùng: python chay_kiem_thu.py --ra <thư mục kết quả> [--bo-nho] [--loc <biểu thức lọc của dotnet test>]
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path

from dong_goi import ma_bam

GOC = Path(__file__).resolve().parents[3]
NS = "http://microsoft.com/schemas/VisualStudio/TeamTest/2010"
# Lớp chạy lâu chia ba nhóm chạy cùng lúc; nhóm cuối nhận mọi lớp còn lại nên lớp mới không bị sót.
NHOM = [["MaintenanceFlowTests", "MaintenanceFallbackTests", "Week6Tests", "FinanceIntegrityTests", "PaymentReportTests"],
        ["ResidencyIntegrityTests", "ApartmentCodePolicyTests", "ResidentInviteTests", "HighSeverityFixTests", "MediumLowFixTests"]]


def bo_loc() -> list[str]:
    ten = [[f"FullyQualifiedName{{}}.{lop}." for lop in nhom] for nhom in NHOM]
    return ["|".join(x.format("~") for x in nhom) for nhom in ten] + ["&".join(x.format("!~") for nhom in ten for x in nhom)]


def luoc(trx: Path) -> tuple[ET.Element, dict[str, int]]:
    """Giữ tên ca, kết quả, thời gian, lý do bỏ qua hoặc trượt; bỏ tên máy, tài khoản, đường dẫn và nhật ký chạy."""
    goc = ET.Element("KetQua")
    dem = {"Passed": 0, "NotExecuted": 0, "Failed": 0}
    for r in ET.parse(trx).getroot().iter(f"{{{NS}}}UnitTestResult"):
        kq = r.get("outcome")
        dem[kq if kq in dem else "Failed"] += 1
        ca = ET.SubElement(goc, "Ca", ten=r.get("testName"), ket_qua=kq, bat_dau=r.get("startTime", "")[:19], thoi_gian=r.get("duration", ""))
        loi = r.find(f"{{{NS}}}Output/{{{NS}}}ErrorInfo/{{{NS}}}Message")
        if loi is not None and loi.text:
            ca.text = re.sub(r"[A-Za-z]:\\\S+", "<đường dẫn>", loi.text)
    return goc, dem


def main() -> int:
    a = argparse.ArgumentParser()
    a.add_argument("--ra", required=True)
    a.add_argument("--bo-nho", action="store_true")
    a.add_argument("--loc")
    a = a.parse_args()
    # Nhật ký mức Information của ứng dụng làm chậm và phình tệp kết quả tới hàng trăm MB.
    env = {**os.environ, "Logging__LogLevel__Default": "Warning"}
    if a.bo_nho:
        env.pop("TEST_PG", None)
    elif not env.get("TEST_PG"):
        sys.exit("Chưa đặt TEST_PG (hoặc thêm --bo-nho để chạy trên bộ nhớ).")
    du_an = GOC / "t.Tests"
    if subprocess.run(["dotnet", "build", str(du_an), "-nologo", "-v", "q"]).returncode:
        return 1
    t0, ra = time.time(), Path(a.ra)
    ra.mkdir(parents=True, exist_ok=True)
    goc, tong = ET.Element("KiemThuTuDong", phien_ban=ma_bam(GOC), csdl="bộ nhớ" if a.bo_nho else "PostgreSQL tạm"), {}
    with tempfile.TemporaryDirectory() as tam:
        chay = [subprocess.Popen(["dotnet", "test", str(du_an), "--no-build", "-nologo", "-v", "q", "--filter", loc,
                                  "--logger", f"trx;LogFileName={i}.trx", "--results-directory", tam],
                                 env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                for i, loc in enumerate([a.loc] if a.loc else bo_loc())]
        for i, p in enumerate(chay):
            in_ra = p.communicate()[0].decode("utf-8", "replace")
            trx = Path(tam) / f"{i}.trx"
            if not trx.exists():
                print(in_ra[-2000:])
                return 1
            nhom, dem = luoc(trx)
            goc.extend(nhom)
            tong = {k: tong.get(k, 0) + v for k, v in dem.items()}
    goc[:] = sorted(goc, key=lambda c: c.get("ten"))
    for k, v in zip(("dat", "bo_qua", "truot"), (tong["Passed"], tong["NotExecuted"], tong["Failed"])):
        goc.set(k, str(v))
    ET.indent(goc)
    tep = ra / ("ket_qua_bo_nho.xml" if a.bo_nho else "ket_qua_postgresql.xml")
    ET.ElementTree(goc).write(tep, encoding="utf-8", xml_declaration=True)
    print(f"{len(goc)} ca: {tong['Passed']} đạt, {tong['NotExecuted']} bỏ qua, {tong['Failed']} trượt, {time.time() - t0:.0f} giây → {tep}")
    for c in goc:
        if c.get("ket_qua") not in ("Passed", "NotExecuted"):
            print("TRƯỢT", c.get("ten"), "|", (c.text or "")[:300])
    return 1 if tong["Failed"] else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
