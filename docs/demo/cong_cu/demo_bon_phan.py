"""Demo bốn phần (docs/demo/KichBan_Demo_BonPhan.md) trên một CSDL tạm kiemthu_<giờ>, không đụng CSDL chính, không gửi thư.

    python demo_bon_phan.py         tự đi hết bốn phần bằng Chromium, chụp ảnh vào docs/demo/_tam/bon_phan, rồi xoá CSDL tạm
    python demo_bon_phan.py --mo    mở ứng dụng để người trình bày tự thao tác; gõ lệnh để đổi tình trạng AI

Cần PostgreSQL (TEST_PG, hoặc máy chủ khai trong t/.env), bản dựng trong gói kiểm thử mới nhất ở out, Ollama có qwen3-suco7.
Ứng dụng gọi AI qua một cổng trung gian của script này nên có thể cho AI tắt hoặc bận mà không phải dừng Ollama.
"""
import argparse
import os
import re
import shutil
import sys
import tempfile
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import psycopg2

GOC = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(GOC / "docs/kiem-thu/cong_cu"), str(GOC / "docs/baocao/tools")]
import chay_ca_trinh_duyet as tb  # noqa: E402

WEB = max((GOC / "out").glob("HoSoKiemThu_*/ban-dung"))      # gói mới nhất theo ngày trong tên
SQL = GOC / "docs/demo/ThuRangBuoc.sql"
ANH = GOC / "docs/demo/_tam/bon_phan"
AI = {"che_do": "that"}      # that | ban | tat
CONG_AI, CONG_WEB = 5097, 5098
tb.TK |= {"b0803": tb.TK["a1205"], "tho_nuoc": "tho.nuoc@luxehaven.vn", "quan_tri": "admin@luxehaven.vn"}
_mk = tb.mat_khau


def mat_khau(ten: str) -> str:
    if ten == "quan_tri":
        return re.search(r'CreateAsync\(admin, "([^"]+)"\)', tb.SEED.read_text(encoding="utf-8")).group(1)
    return _mk("tho_dien" if ten.startswith("tho") else ten)


tb.mat_khau = mat_khau


class CongAi(BaseHTTPRequestHandler):
    """Chuyển lời gọi tới Ollama thật; bận thì giữ lời gọi lại, tắt thì trả lỗi 503."""

    def _chuyen(self) -> None:
        if self.headers.get("Transfer-Encoding") == "chunked":      # HttpClient của .NET gửi JSON theo từng khúc
            than = b""
            while n := int(self.rfile.readline().split(b";")[0], 16):
                than += self.rfile.read(n)
                self.rfile.readline()
            self.rfile.readline()
        else:
            than = self.rfile.read(int(self.headers.get("Content-Length") or 0)) or None
        while AI["che_do"] == "ban":
            time.sleep(0.3)
        try:
            if AI["che_do"] == "tat":
                raise OSError("AI đang tắt")
            q = urllib.request.Request("http://127.0.0.1:11434" + self.path, than, {"Content-Type": "application/json"}, method=self.command)
            with urllib.request.urlopen(q, timeout=120) as r:
                ma, tra = r.status, r.read()
        except OSError:
            ma, tra = 503, b"{}"
        try:
            self.send_response(ma)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(tra)))
            self.end_headers()
            self.wfile.write(tra)
        except OSError:
            pass      # ứng dụng đã hết thời gian chờ và đóng kết nối

    do_GET = do_POST = _chuyen

    def log_message(self, *a) -> None:
        pass


def thu_sql(may: tb.May) -> bool:
    """Chạy từng khối của ThuRangBuoc.sql, in lệnh bị từ chối vì ràng buộc nào."""
    dung = True
    for so, viec, mong, lenh in re.findall(r"-- \[(\d)\] (.+?) => (.+?)\n(.+?)(?=\n-- \[|\Z)", SQL.read_text(encoding="utf-8"), re.S):
        try:
            may.sql(lenh)
            kq, chan = "được chấp nhận", "được chấp nhận"
        except psycopg2.Error as e:
            chan = e.diag.constraint_name
            kq = f"bị từ chối ({e.pgcode}, {chan})"
        dat = chan == mong
        dung &= dat
        print(f"  {'Đạt ' if dat else 'SAI '} [{so}] {viec}: {kq}", flush=True)
    n = may.sql('SELECT count(*) FROM (SELECT "CanHoId" FROM "CuTru" WHERE "NgayChuyenDi" IS NULL AND NOT "DaXoa" GROUP BY 1 '
                'HAVING count(*) FILTER (WHERE "LaDaiDien") <> 1) x')[0][0]
    print(f"  Số căn đang có người ở mà không có đúng một người đại diện: {n}")
    return dung and n == 0


def cot(may: tb.May, yc: int) -> tuple:
    return may.sql('SELECT "LoaiSuCo","MucUuTienId","TrangThaiYeuCau","ChoPhanLoaiAi" FROM "YeuCauBaoTri" WHERE "YeuCauBaoTriId"=%s', yc)[0]


def gui_nhanh(s: tb.Phien, tieu_de: str, mo_ta: str, loai: int, muc: int) -> int:
    """Gửi yêu cầu mà không đợi AI, trả về mã yêu cầu."""
    p = s.mo("a1205", "/Tenant/Maintenance/Create")
    p.fill("[name=Title]", tieu_de)
    p.fill("[name=Description]", mo_ta)
    p.select_option("[name=Category]", str(loai))
    p.select_option("[name=Priority]", str(muc))
    tb.bam(p, "form button:has-text('Gửi yêu cầu')")
    return tb.so_id(p)


def di_het(may: tb.May) -> bool:
    kq = []

    def ghi(ten: str, dat: bool, ct: str) -> None:
        kq.append(dat)
        print(f"  {'Đạt ' if dat else 'SAI '} {ten}: {ct}", flush=True)

    with tb.sync_playwright() as pw:
        s = tb.Phien(may, ANH, pw.chromium.launch())
        print("Phần 1. Báo và xử lý sự cố đến nghiệm thu")
        yc, luc = tb.bao(s, "Ống nước dưới bồn rửa bị rò", "Ống nước dưới bồn rửa chén bị rò, nước chảy ra sàn bếp.", 99)
        s.chup(s.mo("a1205", f"/Tenant/Maintenance/Details/{yc}"), "p1", "da-giao")
        ghi("AI phân loại, giao thợ", cot(may, yc)[0] == 0 and "nước" in tb.tho(s, yc), f"{luc} → {tb.tt(s, yc)}, loại {cot(may, yc)[0]}, {tb.tho(s, yc)}")
        for lan, ket in enumerate(("Đã thay gioăng.", "Đã siết lại khớp nối, chạy thử không rò.")):
            p = s.mo("tho_nuoc", f"/Staff/Jobs/Details/{yc}")
            if not lan:
                tb.bam(p, "button:has-text('Bắt đầu xử lý')")
            p.fill("[name=resolutionNote]", ket)
            tb.bam(p, "form[action*='Resolve'] button[type=submit]")
            p = s.mo("a1205", f"/Tenant/Maintenance/Details/{yc}")
            if not lan:
                p.fill("label:has-text('Còn lỗi gì') input", "Vẫn còn rỉ nước.")
                tb.bam(p, "button:has-text('Mở lại yêu cầu')")
                ghi("Báo chưa khắc phục", tb.tt(s, yc) == "Đang xử lý", tb.tt(s, yc))
        p.select_option("[name=rating]", "5")
        tb.bam(p, "button:has-text('Xác nhận đã xong')")
        s.chup(p, "p1", "nghiem-thu")
        ghi("Nghiệm thu", tb.tt(s, yc) == "Đã đóng", tb.tt(s, yc))

        print("Phần 2. AI tắt hoặc bận")
        AI["che_do"] = "tat"
        yc, _ = tb.bao(s, "Có mùi gas trong bếp", "Trong bếp có mùi gas nồng.", 99, 0)
        p = s.mo("a1205", f"/Tenant/Maintenance/Details/{yc}")
        s.chup(p, "p2", "mui-gas")
        ghi("AI tắt, mùi gas mức Thấp", cot(may, yc)[1] == 3 and tb.tho(s, yc) == "chưa giao" and "114" in tb.chu(p),
            f"mức {cot(may, yc)[1]} (3 là Khẩn cấp), {tb.tho(s, yc)}, có hướng dẫn gọi 114: {'114' in tb.chu(p)}")
        yc, _ = tb.bao(s, "Đèn phòng khách không sáng", "Đèn trần phòng khách bật không sáng, đã thay bóng.", 1)
        ghi("AI tắt, sự cố điện thường", "điện" in tb.tho(s, yc), f"{tb.tt(s, yc)}, {tb.tho(s, yc)}")
        AI["che_do"] = "ban"
        thuong = gui_nhanh(s, "Vòi sen chảy yếu", "Vòi sen phòng tắm chảy yếu hơn bình thường.", 0, 1)
        time.sleep(2)
        t0 = time.time()
        gap = gui_nhanh(s, "Ổ cắm toé lửa", "Ổ cắm phòng khách toé lửa khi cắm quạt.", 1, 0)
        while cot(may, gap)[2] == 0 and time.time() - t0 < 30:
            time.sleep(0.2)
        giay = time.time() - t0
        ghi("AI bận, có yêu cầu nguy hiểm", cot(may, gap)[1] == 3 and "điện" in tb.tho(s, gap) and cot(may, thuong)[3],
            f"giao {tb.tho(s, gap)} sau {giay:.1f} giây; yêu cầu thường vẫn đang chờ AI: {cot(may, thuong)[3]}")
        s.chup(s.mo("quan_ly", f"/Admin/Maintenance/Details/{gap}"), "p2", "ai-ban")
        AI["che_do"] = "that"

        print("Phần 3. Duyệt đồng thời, công nợ, hoàn tiền")
        can = may.sql('SELECT "CanHoId" FROM "CanHo" WHERE "MaCanHo"=%s', "A-12.05")[0][0]
        hd = tb.tao_phat_sinh(s, can, 100000, "Phí sửa vòi nước")
        tb.gui_ck(s, hd, 60000, "FT-DEMO-01")
        tt = may.sql('SELECT "ThanhToanId" FROM "ThanhToan" WHERE "HoaDonId"=%s', hd)[0][0]
        nut = f"form[action*='ApprovePayment']:has(input[value='{tt}']) button"
        a, b = s.mo("quan_ly", f"/Admin/Invoices/Details/{hd}"), s.mo("quan_tri", f"/Admin/Invoices/Details/{hd}")
        dau, sau = tb.bam(a, nut), tb.bam(b, nut)
        s.chup(b, "p3", "duyet-lan-hai")
        ghi("Hai người cùng duyệt", tb.tien(b, "Còn lại") == 40000 and "Chỉ duyệt được" in sau, f"{dau} / {sau} / còn {tb.vnd(tb.tien(b, 'Còn lại'))}")
        p = s.mo("quan_ly", f"/Admin/Invoices/Details/{hd}")
        p.fill("form[action*='Refund'] [name=amount]", "20000")
        c = tb.bam(p, "form[action*='Refund'] button")
        _, qua = tb.gui(p, may.goc, "/Admin/Payments/Refund", id=tt, amount=50000)
        p = s.mo("quan_ly", f"/Admin/Invoices/Details/{hd}")
        s.chup(p, "p3", "hoan-tien")
        ghi("Hoàn tiền", tb.tien(p, "Còn lại") == 60000 and "không hợp lệ" in qua, f"{c} / hoàn quá: {qua} / còn {tb.vnd(tb.tien(p, 'Còn lại'))}")

    print("Phần 4. Ràng buộc PostgreSQL")
    kq.append(thu_sql(may))
    print("Kết quả:", "đạt cả bốn phần" if all(kq) else "CÓ BƯỚC SAI")
    return all(kq)


def trinh_bay(may: tb.May) -> bool:
    print(f"Ứng dụng: {may.goc}   CSDL tạm: {may.db}\nTài khoản: xem Bảng 4.1 của báo cáo (mật khẩu mẫu trong t/Data/SeedData.cs).\n"
          "Lệnh: that | ban | tat (tình trạng AI), sql (phần 4), thoat")
    while (l := input(f"[AI: {AI['che_do']}] > ").strip().lower()) != "thoat":
        if l in ("that", "ban", "tat"):
            AI["che_do"] = l
        elif l == "sql":
            thu_sql(may)
    return True


def main() -> int:
    a = argparse.ArgumentParser()
    a.add_argument("--mo", action="store_true")
    a = a.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if "TEST_PG" not in os.environ:
        import pgenv
        c = pgenv.conn()
        os.environ["TEST_PG"] = ";".join(f"{k}={c[k]}" for k in ("Host", "Port", "Username", "Password") if k in c)
    ANH.mkdir(parents=True, exist_ok=True)
    threading.Thread(target=ThreadingHTTPServer(("127.0.0.1", CONG_AI), CongAi).serve_forever, daemon=True).start()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tam:
        web = shutil.copytree(WEB, Path(tam) / "web")      # ảnh tải lên, nhật ký nằm ở bản chép tạm
        may = tb.May(web, CONG_WEB)
        try:
            may.bat(Ollama__BaseUrl=f"http://127.0.0.1:{CONG_AI}", Ollama__TimeoutSeconds="60")
            return 0 if (trinh_bay if a.mo else di_het)(may) else 1
        finally:
            AI["che_do"] = "tat"
            may.tat()
            may.xoa()


if __name__ == "__main__":
    sys.exit(main())
