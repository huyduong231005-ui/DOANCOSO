"""Chạy trọn luồng sự cố qua giao diện như người dùng thật, kiểm từng bước:
cư dân báo → AI phân loại, giao thợ → thợ xử lý → quản lý lập hoá đơn phí sửa chữa → cư dân nghiệm thu, đánh giá,
gửi xác nhận chuyển khoản → quản lý duyệt → KPI.

    python luong_loi.py
"""
import re
import os
import sys

from playwright.sync_api import expect, sync_playwright

MAT_KHAU = os.environ["Demo__Password"]  # đúng giá trị trong t/.env của ứng dụng đang chạy
GOC = "http://localhost:5073"
TK = {"cu_dan": ("renter@luxehaven.vn", MAT_KHAU), "tho": ("tho.dien@luxehaven.vn", MAT_KHAU),
      "quan_ly": ("quanly@luxehaven.vn", MAT_KHAU)}
MO_TA = "Ổ cắm trong bếp có tia lửa và mùi khét khi em cắm ấm siêu tốc, em đã rút điện ra rồi."


def buoc(ten):
    print(f"-- {ten}", flush=True)


def mo(b, vai, **kw):
    ctx = b.new_context(viewport={"width": 1366, "height": 768}, **kw)
    page = ctx.new_page()
    page.goto(GOC + "/Home/Login")
    page.fill("input[name=Email]", TK[vai][0])
    page.fill("input[name=Password]", TK[vai][1])
    page.click("button[type=submit]")
    page.wait_for_load_state("networkidle")
    return ctx, page


def chu(page):
    return re.sub(r"\s+", " ", page.inner_text("main"))


def chay(b, **kw):
    # 1. Cư dân báo sự cố
    ctx, p = mo(b, "cu_dan", **kw)
    buoc("cư dân báo sự cố")
    p.goto(GOC + "/Tenant/Maintenance/Create")
    p.fill("input[name=Title]", "Ổ cắm bếp có tia lửa")
    p.fill("textarea[name=Description]", MO_TA)
    p.select_option("select[name=Priority]", "0")
    p.click("button:has-text('Gửi yêu cầu')")
    p.wait_for_url(re.compile(r"/Details/\d+"))
    yc = int(re.search(r"/Details/(\d+)", p.url).group(1))
    t = chu(p)
    assert "Khẩn cấp" in t and "Điện" in t and "Thợ điện" in t, t[:400]
    so_yc = re.search(r"YC-\d{6}-\d{4}", t).group(0)
    print("   ", so_yc, "Điện, Khẩn cấp, giao thợ điện")
    ctx.close()

    # 2. Thợ nhận việc, bắt đầu, báo hoàn tất
    ctx, p = mo(b, "tho", **kw)
    buoc("thợ bắt đầu và báo hoàn tất")
    p.goto(GOC + "/Staff/Jobs")
    assert so_yc in chu(p), "việc không có trong danh sách của thợ"
    p.goto(GOC + f"/Staff/Jobs/Details/{yc}")
    p.click("button:has-text('Bắt đầu xử lý')")
    p.wait_for_load_state("networkidle")
    p.fill("textarea[name=resolutionNote]", "Ổ cắm bị cháy tiếp điểm do quá tải. Đã thay ổ cắm mới loại 16A, kiểm tra lại dây, đo cách điện đạt.")
    p.click("button:has-text('Báo hoàn tất')")
    p.wait_for_load_state("networkidle")
    assert "Đã xử lý" in chu(p) or "hoàn tất" in chu(p).lower(), chu(p)[:300]
    ctx.close()

    # 3. Quản lý lập hoá đơn phí sửa chữa
    ctx, p = mo(b, "quan_ly", **kw)
    buoc("quản lý lập hoá đơn phí sửa chữa")
    p.goto(GOC + f"/Admin/Maintenance/Details/{yc}")
    p.click("summary:has-text('Thu phí sửa chữa')")
    p.fill("input[name=cost]", "350000")
    p.click("button:has-text('Lập hoá đơn cho căn')")
    p.wait_for_load_state("networkidle")
    t = chu(p)
    hd = re.search(r"HD-\d{6}-\d{4}", t)
    assert hd, t[:500]
    print("   ", hd.group(0))
    ctx.close()

    # 4. Cư dân nghiệm thu, đánh giá, gửi xác nhận chuyển khoản
    ctx, p = mo(b, "cu_dan", **kw)
    buoc("cư dân xác nhận đã xong và đánh giá")
    p.goto(GOC + f"/Tenant/Maintenance/Details/{yc}")
    p.select_option("select[name=rating]", "5")
    p.fill("input[name=note]:near(:text('Đánh giá'))", "Thợ đến nhanh, làm gọn gàng.")
    p.click("button:has-text('Xác nhận đã xong')")
    p.wait_for_load_state("networkidle")
    assert "Đã đóng" in chu(p) or "5/5" in chu(p), chu(p)[:300]
    buoc("cư dân gửi xác nhận chuyển khoản")
    p.goto(GOC + "/Tenant/Invoices")
    p.click(f"a:has-text('{hd.group(0)}')")
    p.wait_for_load_state("networkidle")
    p.fill("input[name=TransactionRef]", "FT2612045678")
    p.click("button:has-text('Gửi xác nhận')")
    p.wait_for_load_state("networkidle")
    assert "chờ" in chu(p).lower(), chu(p)[:300]
    hd_id = int(re.search(r"/Details/(\d+)", p.url).group(1))
    ctx.close()

    # 5. Quản lý duyệt thanh toán, xem KPI
    ctx, p = mo(b, "quan_ly", **kw)
    buoc("quản lý duyệt thanh toán")
    p.goto(GOC + f"/Admin/Invoices/Details/{hd_id}")
    p.click("button[title='Duyệt']")
    p.wait_for_load_state("networkidle")
    assert "Đã thanh toán" in chu(p), chu(p)[:400]
    buoc("quản lý xem KPI sự cố")
    p.goto(GOC + "/Admin/Reports")
    ctx.close()
    return yc, so_yc, hd.group(0)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        print("XONG", chay(b))
        b.close()


if __name__ == "__main__":
    main()
