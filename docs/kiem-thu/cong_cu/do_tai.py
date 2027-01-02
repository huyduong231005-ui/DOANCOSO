"""Đo tải: nhiều cư dân và quản lý cùng dùng ứng dụng, có ghi dữ liệu, rồi soát lại số liệu trong CSDL.

    python do_tai.py --web <bản dựng> --ra <tệp kết quả .json> [--muc 50,100,200] [--giay 20]

Cần TEST_PG như chay_ca_trinh_duyet.py và: pip install httpx psutil psycopg2-binary. Tự tạo CSDL tạm rồi xoá, không gửi thư.
Mỗi cư dân là một tài khoản ở một căn khác nhau: báo một sự cố, gửi một xác nhận chuyển khoản rồi xem các trang. Mọi người bắt đầu
trong 2 giây đầu nên các lượt báo sự cố dồn lại cùng lúc. Trượt nếu có lượt lỗi, số liệu sai hoặc ứng dụng mở quá nhiều kết nối CSDL.
Năm phiên quản lý xem danh sách và cùng duyệt các khoản chờ, nên nhiều người duyệt trúng một khoản. AI trỏ tới địa chỉ không phản hồi.
"""
import argparse
import asyncio
import json
import os
import platform
import random
import re
import sys
import threading
import time
from collections import defaultdict
from pathlib import Path

import httpx
import psutil
import psycopg2

import chay_ca_trinh_duyet as tb
from dong_goi import ma_bam

XEM_CU_DAN = ["/Tenant", "/Tenant/Invoices", "/Tenant/Maintenance", "/Tenant/Utilities"]
XEM_QUAN_LY = ["/Admin", "/Admin/Maintenance", "/Admin/Invoices", "/Admin/Apartments", "/Admin/Reports/Finance", "/Admin/Reports/Maintenance?from=2026-10-01"]
SO_QUAN_LY = 5
KET_NOI_TOI_DA = 50      # một nửa mức mặc định của PostgreSQL, chừa chỗ cho chương trình khác
THE = re.compile(r'name="__RequestVerificationToken"[^>]*value="([^"]+)"')

CAP_TAI_KHOAN = """
CREATE TEMP TABLE chon AS SELECT r."NguoiDungId" AS id, r."CanHoId" AS can, row_number() OVER (ORDER BY r."CanHoId") AS so
  FROM "CuTru" r JOIN "CanHo" c ON c."CanHoId" = r."CanHoId" WHERE r."LaDaiDien" AND r."NgayChuyenDi" IS NULL AND NOT r."DaXoa"
  AND r."NguoiDungId" NOT IN (SELECT "NguoiDungId" FROM "NguoiDung_VaiTro") ORDER BY r."CanHoId" LIMIT %s;
UPDATE "NguoiDung" u SET "Email" = 'tai' || c.so || '@example.test', "NormalizedEmail" = upper('tai' || c.so || '@example.test'),
  "TenDangNhap" = 'tai' || c.so || '@example.test', "NormalizedUserName" = upper('tai' || c.so || '@example.test'), "EmailConfirmed" = true,
  "SecurityStamp" = md5(c.id), "MatKhauBam" = (SELECT "MatKhauBam" FROM "NguoiDung" WHERE "Email" = 'renter@luxehaven.vn')
  FROM chon c WHERE u."NguoiDungId" = c.id;
INSERT INTO "NguoiDung_VaiTro" ("NguoiDungId","VaiTroId") SELECT c.id, v."VaiTroId" FROM chon c, "VaiTro" v WHERE v."TenVaiTro" = 'Tenant';
UPDATE "CuTru" r SET "NgayXacNhan" = now() FROM chon c WHERE r."NguoiDungId" = c.id AND r."NgayXacNhan" IS NULL;
SELECT count(*) FROM chon;
"""
# Mỗi phép soát trả về số dòng sai; tất cả phải bằng 0.
SOAT = {
    "hoá đơn có số đã thu khác tổng các khoản thành công trừ phần hoàn": """SELECT count(*) FROM "HoaDon" h WHERE h."DaThu" <> coalesce((SELECT sum(t."SoTien" - t."SoTienHoanTra")
        FROM "ThanhToan" t WHERE t."HoaDonId" = h."HoaDonId" AND t."TrangThaiThanhToan" IN (1, 3, 4)), 0)""",
    "hoá đơn thu vượt tổng tiền": 'SELECT count(*) FROM "HoaDon" WHERE "DaThu" > "TongTien"',
    "số yêu cầu trùng": 'SELECT count(*) - count(DISTINCT "SoYeuCau") FROM "YeuCauSuCo"',
    "số thanh toán trùng": 'SELECT count(*) - count(DISTINCT "SoThanhToan") FROM "ThanhToan"',
    "yêu cầu không có dòng lịch sử": 'SELECT count(*) FROM "YeuCauSuCo" y WHERE NOT EXISTS (SELECT 1 FROM "LichSuYeuCau" l WHERE l."YeuCauSuCoId" = y."YeuCauSuCoId")',
    "căn đang có người ở mà không có đúng một người đại diện": """SELECT count(*) FROM (SELECT 1 FROM "CuTru" WHERE "NgayChuyenDi" IS NULL AND NOT "DaXoa"
        GROUP BY "CanHoId" HAVING count(*) FILTER (WHERE "LaDaiDien") <> 1) x""",
}


class Nguoi:
    def __init__(self, goc: str) -> None:
        self.k = httpx.AsyncClient(base_url=goc, follow_redirects=True, timeout=60)
        self.the = ""

    async def vao(self, email: str) -> None:
        r = await self.k.get("/Home/Login")
        r = await self.k.post("/Home/Login", data={"Email": email, "Password": tb.MAT_KHAU, "__RequestVerificationToken": THE.search(r.text).group(1)})
        assert "/login" not in str(r.url).lower(), f"{email} không đăng nhập được"


class Do:
    """Ghi thời gian và mã trả về theo loại thao tác."""

    def __init__(self) -> None:
        self.giay, self.loi = defaultdict(list), defaultdict(list)

    async def goi(self, loai: str, viec) -> httpx.Response | None:
        t = time.perf_counter()
        try:
            r = await viec
        except httpx.HTTPError as e:
            self.loi[loai].append(type(e).__name__)
            return None
        self.giay[loai].append((time.perf_counter() - t) * 1000)
        if r.status_code >= 400:
            self.loi[loai].append(r.status_code)
        return r

    def tom_tat(self) -> dict:
        def moc(ds: list[float], p: float) -> int:
            return round(sorted(ds)[min(len(ds) - 1, int(p * len(ds)))])
        return {k: {"so_lan": len(v), "trung_vi_ms": moc(v, 0.5), "p95_ms": moc(v, 0.95), "cham_nhat_ms": round(max(v)), "loi": self.loi.get(k, [])}
                for k, v in sorted(self.giay.items())}


async def cu_dan(n: Nguoi, d: Do, het: float, so: int, dem: dict) -> None:
    viec = ["bao", "tra"] + XEM_CU_DAN * 50
    await asyncio.sleep(random.uniform(0, 2))
    for v in viec:
        if time.perf_counter() > het and v not in ("bao", "tra"):
            return
        if v == "bao":
            r = await d.goi("xem trang", n.k.get("/Tenant/Maintenance/Create"))
            r = await d.goi("báo sự cố", n.k.post("/Tenant/Maintenance/Create", data={
                "Title": f"Vòi nước rỉ số {so}", "Description": f"Vòi nước bồn rửa của căn thứ {so} rỉ nước, lần {dem['dot']}.", "Category": "Plumbing",
                "Priority": "Medium", "CommonArea": "false", "__RequestVerificationToken": THE.search(r.text).group(1)}))
            dem["bao"] += bool(r and re.search(r"/details/\d+", str(r.url), re.I))
        elif v == "tra":
            r = await d.goi("xem trang", n.k.get("/Tenant/Invoices"))
            for hd in re.findall(r'data-href="(/Tenant/Invoices/Details/\d+)"', r.text, re.I)[:6]:
                t = await d.goi("xem trang", n.k.get(hd))
                tien = re.search(r'id="pay-amount"[^>]*value="(\d+)"', t.text)
                if tien:
                    r = await d.goi("gửi xác nhận chuyển khoản", n.k.post("/Tenant/Invoices/SubmitPayment", data={
                        "InvoiceId": hd.rsplit("/", 1)[1], "Amount": str(max(1, int(tien.group(1)) // 2)), "Method": "1", "TransactionRef": f"TAI{dem['dot']}{so}",
                        "__RequestVerificationToken": THE.search(t.text).group(1)}))
                    dem["tra"] += bool(r and "Đã gửi thông tin thanh toán" in r.text)
                    break
        else:
            await d.goi("xem trang", n.k.get(v))
        await asyncio.sleep(random.uniform(0.3, 1.2))


async def quan_ly(n: Nguoi, d: Do, het: float, dem: dict) -> None:
    i = 0
    while time.perf_counter() < het + 4:
        i += 1
        await d.goi("xem trang", n.k.get(random.choice(XEM_QUAN_LY)))
        r = await d.goi("xem trang", n.k.get("/Admin/Invoices/PendingPayments"))
        cho = re.findall(r'action="[^"]*ApprovePayment"[^§]*?name="paymentId" value="(\d+)"', r.text)[:3] if r else []
        for tt in cho:      # cả năm phiên cùng lấy từ đầu danh sách nên thường duyệt trúng nhau
            r2 = await d.goi("duyệt thanh toán", n.k.post("/Admin/Invoices/ApprovePayment", data={"paymentId": tt, "__RequestVerificationToken": THE.search(r.text).group(1)}))
            dem["duyet"] += bool(r2 and "Đã duyệt thanh toán" in r2.text)
            dem["trung"] += bool(r2 and "Đã duyệt thanh toán" not in r2.text)
        await asyncio.sleep(random.uniform(0.2, 0.8))


async def mot_muc(may: tb.May, so: int, giay: int, dot: int) -> dict:
    ds = [Nguoi(may.goc) for _ in range(so)]
    for i in range(0, so, 20):      # đăng nhập theo nhóm, không tính vào phép đo
        await asyncio.gather(*(n.vao(f"tai{i + j + 1}@example.test" if i + j < so - SO_QUAN_LY else "quanly@luxehaven.vn") for j, n in enumerate(ds[i:i + 20])))
    dem, d = defaultdict(int, dot=dot), Do()
    bd = time.perf_counter()
    await asyncio.gather(*(cu_dan(n, d, bd + giay, i + 1, dem) for i, n in enumerate(ds[:-SO_QUAN_LY])), *(quan_ly(n, d, bd + giay, dem) for n in ds[-SO_QUAN_LY:]))
    lau = time.perf_counter() - bd
    for n in ds:
        await n.k.aclose()
    tong = sum(len(v) for v in d.giay.values())
    return {"nguoi": so, "giay": round(lau, 1), "yeu_cau_moi_giay": round(tong / lau, 1), "thao_tac": d.tom_tat(),
            "bao_thanh_cong": dem["bao"], "gui_thanh_cong": dem["tra"], "duyet_thanh_cong": dem["duyet"], "duyet_bi_tu_choi_vi_nguoi_khac_vua_duyet": dem["trung"]}


class DemKetNoi(threading.Thread):
    """Đếm kết nối CSDL của ứng dụng 10 lần mỗi giây, bằng một kết nối riêng mở sẵn."""

    def __init__(self, may: tb.May) -> None:
        super().__init__(daemon=True)
        self.db, self.cao_nhat, self.dung = may.db, 0, threading.Event()
        khoa = {"Host": "host", "Port": "port", "Username": "user", "Password": "password"}
        self.c = psycopg2.connect(dbname="postgres", **{khoa[k]: v for k, v in may.pg.items() if k in khoa})
        self.c.autocommit = True

    def run(self) -> None:
        with self.c.cursor() as k:
            while not self.dung.wait(0.1):
                k.execute("SELECT count(*) FROM pg_stat_activity WHERE datname = %s", (self.db,))
                self.cao_nhat = max(self.cao_nhat, k.fetchone()[0])

    def ket_qua(self) -> int:
        self.dung.set()
        self.join()
        self.c.close()
        return self.cao_nhat


def main() -> int:
    a = argparse.ArgumentParser()
    a.add_argument("--web", required=True)
    a.add_argument("--ra", required=True)
    a.add_argument("--muc", default="50,100,200")
    a.add_argument("--giay", type=int, default=20)
    a = a.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    muc = [int(x) for x in a.muc.split(",")]
    may, kq = tb.May(a.web, 5097), []
    try:
        may.bat()
        assert may.sql(CAP_TAI_KHOAN, max(muc))[0][0] >= max(muc) - SO_QUAN_LY
        truoc = may.sql('SELECT (SELECT count(*) FROM "YeuCauSuCo"), (SELECT count(*) FROM "ThanhToan")')[0]
        for dot, so in enumerate(muc, 1):
            dem = DemKetNoi(may)
            dem.start()
            kq.append(asyncio.run(mot_muc(may, so, a.giay, dot)))
            kq[-1]["ket_noi_cao_nhat"] = dem.ket_qua()
            print(json.dumps(kq[-1], ensure_ascii=False), flush=True)
        sau = may.sql('SELECT (SELECT count(*) FROM "YeuCauSuCo"), (SELECT count(*) FROM "ThanhToan")')[0]
        soat = {ten: may.sql(q)[0][0] for ten, q in SOAT.items()}
        soat["yêu cầu báo thành công mà không có trong CSDL"] = sum(k["bao_thanh_cong"] for k in kq) - (sau[0] - truoc[0])
        soat["xác nhận gửi thành công mà không có trong CSDL"] = sum(k["gui_thanh_cong"] for k in kq) - (sau[1] - truoc[1])
        bo_nho = round(psutil.Process(may.p.pid).memory_info().rss / 1e6)
    finally:
        may.tat()
        may.xoa()
    loi = sum(len(t["loi"]) for k in kq for t in k["thao_tac"].values())
    ra = {"ngay": f"{tb.HOM_NAY}", "phien_ban": ma_bam(Path(__file__).resolve().parents[3]), "may": f"{platform.processor()}, {os.cpu_count()} luồng, {round(psutil.virtual_memory().total / 1e9)} GB",
          "ghi_chu": "Ứng dụng, PostgreSQL và công cụ đo chạy trên cùng một máy; AI không phản hồi", "bo_nho_mb": bo_nho, "muc": kq, "soat_du_lieu": soat}
    Path(a.ra).write_text(json.dumps(ra, ensure_ascii=False, indent=1), encoding="utf8")
    print("lỗi:", loi, "| soát dữ liệu:", soat)
    return 1 if loi or any(soat.values()) or max(k["ket_noi_cao_nhat"] for k in kq) > KET_NOI_TOI_DA else 0


if __name__ == "__main__":
    sys.exit(main())
