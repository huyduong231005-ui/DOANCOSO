"""Dò mọi trang mà từng vai trò mở được (chỉ GET, theo liên kết trên trang), ghi lỗi HTTP, lỗi JavaScript, trang chậm.

    python do_trang.py      # app phải đang chạy ở http://localhost:5073
"""
import re
import os
import sys
import time
from collections import Counter, deque

from playwright.sync_api import sync_playwright

MAT_KHAU = os.environ["Demo__Password"]  # đúng giá trị trong t/.env của ứng dụng đang chạy
GOC = "http://localhost:5073"
# Tài khoản mẫu, chỉ dùng trên localhost.
VAI = {"quản trị": ("admin@luxehaven.vn", MAT_KHAU, "/Admin"),
       "quản lý": ("quanly@luxehaven.vn", MAT_KHAU, "/Admin"),
       "thợ điện": ("tho.dien@luxehaven.vn", MAT_KHAU, "/Staff/Jobs"),
       "cư dân": ("renter@luxehaven.vn", MAT_KHAU, "/Tenant")}
BO_QUA = re.compile(r"logout|dangxuat|delete|xoa|export|download|\.(pdf|xlsx|csv|png|jpg|zip)$|/uploads/|#", re.I)
MOI_MAU = 3          # mỗi kiểu đường dẫn (thay số bằng {id}) mở tối đa 3 lần
CHAM = 3.0           # giây


def dang_nhap(page, email, mk):
    page.goto(GOC + "/Home/Login")
    page.fill("input[name=Email]", email)
    page.fill("input[name=Password]", mk)
    page.click("button[type=submit]")
    page.wait_for_load_state("networkidle")
    assert "/Home/Login" not in page.url, f"không đăng nhập được {email}"


def do(page, bat_dau):
    hang, da, mau, loi = deque([bat_dau]), set(), Counter(), []
    js = []
    page.on("pageerror", lambda e: js.append(str(e)[:200]))
    page.on("console", lambda m: js.append(m.text[:200]) if m.type == "error" else None)
    while hang and len(da) < 250:
        u = hang.popleft()
        k = re.sub(r"\d+", "{id}", u.split("?")[0])
        if u in da or mau[k] >= MOI_MAU:
            continue
        da.add(u)
        mau[k] += 1
        js.clear()
        a = time.time()
        try:
            r = page.goto(GOC + u, wait_until="networkidle", timeout=30000)
        except Exception as e:  # noqa: BLE001
            loi.append((u, "lỗi mở trang", str(e)[:120]))
            continue
        giay = time.time() - a
        ma = r.status if r else 0
        if ma >= 400:
            loi.append((u, f"HTTP {ma}", page.title()[:80]))
        if js:
            loi.append((u, "JavaScript", "; ".join(dict.fromkeys(js))[:300]))
        if giay > CHAM:
            loi.append((u, f"chậm {giay:.1f}s", ""))
        if "/Home/Login" in page.url or "AccessDenied" in page.url:
            continue
        for h in page.eval_on_selector_all("a[href]", "e => e.map(x => x.getAttribute('href'))"):
            if h and h.startswith("/") and not h.startswith("//") and not BO_QUA.search(h) and h not in da:
                hang.append(h)
    return da, loi


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch()
        for ten, (email, mk, nha) in VAI.items():
            ctx = b.new_context(viewport={"width": 1366, "height": 800})
            page = ctx.new_page()
            dang_nhap(page, email, mk)
            da, loi = do(page, nha)
            print(f"\n== {ten}: {len(da)} trang, {len(loi)} vấn đề")
            for u, kieu, ct in loi:
                print(f"   {kieu:14} {u}  {ct}")
            ctx.close()
        b.close()


if __name__ == "__main__":
    main()
