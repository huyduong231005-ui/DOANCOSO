"""Chụp ảnh cho Hướng dẫn sử dụng trên một CSDL tạm, không đụng CSDL chính, không gửi thư.

    python chup_huong_dan.py        ảnh và chữ trên từng trang vào docs/demo/_tam/huong_dan

Dùng lại máy chủ thử, tài khoản mẫu và cổng AI của docs/demo/cong_cu/demo_bon_phan.py. Cần PostgreSQL và Ollama có qwen3-suco7.
Cư dân, kỹ thuật viên chụp ở khổ điện thoại; Ban quản lý, quản trị viên chụp ở khổ máy tính.
"""
import json
import os
import shutil
import sys
import tempfile
import threading
from datetime import date, timedelta
from pathlib import Path

GOC = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(GOC / "docs/demo/cong_cu"))
import demo_bon_phan as demo  # noqa: E402

tb = demo.tb
ANH = GOC / "docs/demo/_tam/huong_dan"
MAY_TINH = dict(viewport={"width": 1280, "height": 760}, device_scale_factor=1.5)
DIEN_THOAI = dict(viewport={"width": 390, "height": 800}, device_scale_factor=2, is_mobile=True, has_touch=True)
CHU: dict[str, str] = {}


class Phien(tb.Phien):
    def vai(self, ten):
        if ten not in self.trang:
            nho = ten in ("a1205", "b0803") or ten.startswith("tho")
            p = self.bw.new_context(locale="vi-VN", timezone_id="Asia/Ho_Chi_Minh", **(DIEN_THOAI if nho else MAY_TINH)).new_page()
            p.goto(self.m.goc + "/Home/Login")
            p.fill("input[name=Email]", tb.TK[ten])
            p.fill("input[name=Password]", tb.mat_khau(ten))
            with p.expect_navigation():
                p.click("button[type=submit]")
            assert "/Home/Login" not in p.url, f"không đăng nhập được {ten}"
            self.trang[ten] = p
        return self.trang[ten]

    def anh_trang(self, ten, p, den=None, le=84):
        """Chụp phần đang thấy; den: cuộn cho phần tử này lên đầu trang."""
        p.wait_for_timeout(400)
        p.evaluate("document.querySelectorAll('.toast, .toast-stack, .toast-container').forEach(x => x.remove())")
        if den:
            tb.hien(p, den).evaluate("(e, le) => window.scrollTo(0, e.getBoundingClientRect().top + scrollY - le)", le)
        else:
            p.evaluate("window.scrollTo(0, 0)")
        p.wait_for_timeout(300)
        p.screenshot(path=ANH / f"{ten}.png")
        CHU[ten] = p.inner_text("body")
        print("  ", ten, flush=True)


def chup(may: tb.May) -> None:
    with tb.sync_playwright() as pw:
        s = Phien(may, ANH, pw.chromium.launch(channel="chromium", args=["--lang=vi-VN"]))
        p = s.bw.new_context(locale="vi-VN", **MAY_TINH).new_page()
        p.goto(may.goc + "/Home/Login")
        s.anh_trang("dang-nhap", p)

        can = may.sql('SELECT "CanHoId" FROM "CanHo" WHERE "MaCanHo"=%s', "A-12.05")[0][0]
        toa = may.sql('SELECT "ToaNhaId" FROM "CanHo" WHERE "CanHoId"=%s', can)[0][0]

        sau = (date.today().replace(day=1) + timedelta(days=32))
        ky = sau.year * 100 + sau.month      # kỳ tới chưa lập hoá đơn nên ô nhập còn mở

        # Hoá đơn: phát sinh một khoản, cư dân gửi thông tin chuyển khoản, quản lý duyệt.
        p = tb.phat_sinh(s, can, 150000, "Thay vòi nước bồn rửa")
        s.anh_trang("ql-phat-sinh", p)
        hd = tb.tao_phat_sinh(s, can, 150000, "Thay vòi nước bồn rửa")
        s.anh_trang("cd-trang-chinh", s.mo("a1205", "/Tenant/Dashboard"))
        s.anh_trang("cd-hoa-don-ds", s.mo("a1205", "/Tenant/Invoices"))
        p = s.mo("a1205", f"/Tenant/Invoices/Details/{hd}")
        s.anh_trang("cd-hoa-don-qr", p, ".qr-tile", 150)
        p.fill("[name=TransactionRef]", "FT26357000123")
        s.anh_trang("cd-hoa-don-gui", p, "#pay-amount", 230)
        tb.bam(p, "form[action*='SubmitPayment'] button")
        s.anh_trang("ql-cho-duyet", s.mo("quan_ly", "/Admin/Invoices/PendingPayments"))
        s.anh_trang("ql-hoa-don", s.mo("quan_ly", f"/Admin/Invoices/Details/{hd}"))

        # Sự cố thường: báo, AI phân loại, giao thợ, sửa, nghiệm thu.
        p = s.mo("a1205", "/Tenant/Maintenance/Create")
        p.fill("[name=Title]", "Ống nước dưới bồn rửa bị rò")
        p.fill("[name=Description]", "Ống nước dưới bồn rửa chén bị rò từ sáng nay, nước chảy ra sàn bếp.")
        s.anh_trang("cd-bao-1", p)
        s.anh_trang("cd-bao-2", p, "[name=Description]", 130)
        yc, _ = tb.bao(s, "Ống nước dưới bồn rửa bị rò", "Ống nước dưới bồn rửa chén bị rò từ sáng nay, nước chảy ra sàn bếp.", 0)
        s.anh_trang("cd-da-giao", s.mo("a1205", f"/Tenant/Maintenance/Details/{yc}"))
        s.anh_trang("cd-da-giao-2", s.vai("a1205"), "ol.timeline", 160)
        assert "nước" in tb.tho(s, yc), tb.tho(s, yc)
        s.anh_trang("tho-viec", s.mo("tho_nuoc", "/Staff/Jobs"))
        p = s.mo("tho_nuoc", f"/Staff/Jobs/Details/{yc}")
        s.anh_trang("tho-nhan", p)
        tb.bam(p, "button:has-text('Bắt đầu xử lý')")
        s.anh_trang("tho-dang-lam", p)
        p.fill("[name=resolutionNote]", "Gioăng nối bị mòn. Đã thay gioăng mới, chạy thử 10 phút không còn rò.")
        s.anh_trang("tho-ket-qua", p, "[name=resolutionNote]", 150)
        tb.bam(p, "form[action*='Resolve'] button[type=submit]")
        p = s.mo("a1205", f"/Tenant/Maintenance/Details/{yc}")
        s.anh_trang("cd-xac-nhan", p)
        s.anh_trang("ql-da-xong", s.mo("quan_ly", f"/Admin/Maintenance/Details/{yc}"))

        # Sự cố nguy hiểm: cư dân thấy hướng dẫn an toàn, quản lý phải điều người.
        gas, _ = tb.bao(s, "Có mùi gas trong bếp", "Trong bếp có mùi gas nồng, đã khoá bếp mà vẫn còn mùi.", 99, 0)
        s.anh_trang("cd-khan-cap", s.mo("a1205", f"/Tenant/Maintenance/Details/{gas}"))
        # Mô tả mơ hồ: hệ thống hỏi lại.
        mo_ho, _ = tb.bao(s, "Bị hỏng", "Trong nhà có đồ bị hỏng, nhờ người lên xem.", 99)
        s.anh_trang("cd-hoi-lai", s.mo("a1205", f"/Tenant/Maintenance/Details/{mo_ho}"))
        s.anh_trang("ql-su-co-ds", s.mo("quan_ly", "/Admin/Maintenance"))
        s.anh_trang("ql-su-co", s.mo("quan_ly", f"/Admin/Maintenance/Details/{gas}"))
        p = s.mo("quan_ly", f"/Admin/Maintenance/Details/{gas}")
        s.anh_trang("ql-phan-cong", p, "form[action*='Assign']", 200)

        for ten, vai, url in [
            ("cd-dien-nuoc", "a1205", "/Tenant/Utilities"), ("cd-ho-so", "a1205", "/Tenant/Profile"),
            ("tho-xong", "tho_nuoc", "/Staff/Jobs?done=true"),
            ("ql-tong-quan", "quan_ly", "/Admin/Dashboard"), ("ql-khu", "quan_ly", "/Admin/Projects"),
            ("ql-toa", "quan_ly", f"/Admin/Buildings/Details/{toa}"), ("ql-them-toa", "quan_ly", "/Admin/Buildings/Create"),
            ("ql-can-ds", "quan_ly", "/Admin/Apartments"), ("ql-can", "quan_ly", f"/Admin/Apartments/Details/{can}"),
            ("ql-cu-dan", "quan_ly", "/Admin/Residents"), ("ql-hoa-don-ds", "quan_ly", "/Admin/Invoices"),
            ("ql-con-no", "quan_ly", "/Admin/Payments"), ("ql-chi-so", "quan_ly", "/Admin/Utilities"),
            ("ql-ghi-chi-so", "quan_ly", f"/Admin/Utilities/Bulk?buildingId={toa}&billingMonth={ky}"), ("ql-loai-dv", "quan_ly", "/Admin/Utilities/Types"),
            ("ql-dieu-phoi", "quan_ly", "/Admin/Maintenance/DispatchSettings"),
            ("ql-tao-su-co", "quan_ly", "/Admin/Maintenance/Create"),
            ("ql-chu-dong", "quan_ly", "/Admin/Intelligence/Prevent"), ("ql-duyet-ai", "quan_ly", "/Admin/Intelligence/Samples"),
            ("ql-danh-gia-ai", "quan_ly", "/Admin/Intelligence"),
            ("ql-bc-can", "quan_ly", "/Admin/Reports/Occupancy"), ("ql-bc-tai-chinh", "quan_ly", "/Admin/Reports/Finance"),
            ("ql-bc-tuoi-no", "quan_ly", "/Admin/Reports/Arrears"), ("ql-bc-su-co", "quan_ly", "/Admin/Reports/Maintenance"),
            ("qt-tai-khoan", "quan_tri", "/Admin/Users"), ("qt-quyen", "quan_tri", "/Admin/Roles"),
            ("qt-nhat-ky", "quan_tri", "/Admin/AuditLogs"),
        ]:
            s.anh_trang(ten, s.mo(vai, url))
        s.anh_trang("ql-them-cu-dan", s.mo("quan_ly", f"/Admin/Apartments/Details/{can}"), "form[action*='AddResident']", 330)
        # Hợp đồng: danh sách, form của một người thuê chưa có hợp đồng, trang một hợp đồng thuê sắp hết hạn.
        s.anh_trang("ql-hop-dong-ds", s.mo("quan_ly", "/Admin/Contracts"))
        thue = may.sql("""SELECT r."CuTruId" FROM "CuTru" r WHERE r."VaiTroTrongHo"=1 AND r."NgayChuyenDi" IS NULL
            AND NOT EXISTS (SELECT 1 FROM "HopDong" h WHERE h."CuTruId"=r."CuTruId") ORDER BY 1 LIMIT 1""")
        if thue:
            s.anh_trang("ql-lap-hop-dong", s.mo("quan_ly", f"/Admin/Contracts/Create?residentId={thue[0][0]}"))
        hop = may.sql("""SELECT "HopDongId" FROM "HopDong" WHERE "NguoiChoThueId" IS NOT NULL AND "NgayChamDut" IS NULL
            AND "NgayKetThuc" >= CURRENT_DATE ORDER BY "NgayKetThuc" LIMIT 1""")[0][0]
        s.anh_trang("ql-hop-dong", s.mo("quan_ly", f"/Admin/Contracts/Details/{hop}"))
        p = s.mo("quan_ly", "/Admin/Dashboard")
        p.keyboard.press("Control+k")
        p.keyboard.type("A-12.05")
        p.wait_for_timeout(1200)
        s.anh_trang("chung-tim-nhanh", p)
        p = s.mo("quan_tri", "/Admin/Users?q=tho.nuoc")
        p.goto(may.goc + "/Admin/Users/Edit/" + may.sql('SELECT "NguoiDungId" FROM "NguoiDung" WHERE "Email"=%s', "tho.nuoc@luxehaven.vn")[0][0])
        s.anh_trang("qt-sua-tai-khoan", p)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    if "TEST_PG" not in os.environ:
        import pgenv
        c = pgenv.conn()
        os.environ["TEST_PG"] = ";".join(f"{k}={c[k]}" for k in ("Host", "Port", "Username", "Password") if k in c)
    ANH.mkdir(parents=True, exist_ok=True)
    threading.Thread(target=demo.ThreadingHTTPServer(("127.0.0.1", demo.CONG_AI), demo.CongAi).serve_forever, daemon=True).start()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tam:
        may = tb.May(shutil.copytree(demo.WEB, Path(tam) / "web"), demo.CONG_WEB)
        try:
            # Số tài khoản giả, để mã QR trong tài liệu không trỏ tới tài khoản nào có thật.
            may.bat(Ollama__BaseUrl=f"http://127.0.0.1:{demo.CONG_AI}", Ollama__TimeoutSeconds="60", Payment__Bank__AccountNumber="0000000000")
            chup(may)
        finally:
            demo.AI["che_do"] = "tat"
            may.tat()
            may.xoa()
            (ANH / "chu.json").write_text(json.dumps(CHU, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
