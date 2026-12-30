"""Chụp lại ảnh màn hình Chương 4 từ ứng dụng đang chạy ở localhost (dữ liệu thật của CSDL).

Dùng: python chup_man_hinh.py [4.1 4.3 ...]   (bỏ trống = chụp cả 8 hình)
Tài khoản là tài khoản thử của dữ liệu mẫu (SeedData). Trước khi chụp, script ẩn đuôi email và tên mã của ứng
dụng trên trang để báo cáo không lộ tên này (Bảng 4.1 cũng chỉ ghi phần tên trước @).
"""
import os
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

MAT_KHAU = os.environ["Demo__Password"]  # đúng giá trị trong t/.env của ứng dụng đang chạy
BASE = os.environ.get("CHUP_BASE", "http://localhost:5073")  # bản sao CSDL thì chạy web ở cổng khác
OUT = Path(__file__).resolve().parent.parent / "images_v2"
QUAN_LY = ("quanly@luxehaven.vn", MAT_KHAU)
CU_DAN = ("renter@luxehaven.vn", MAT_KHAU)

# (số hình, tên file, tài khoản, đường dẫn, cách chụp: "trang" | "khung" | selector, chữ phải có trên trang
#  để chắc đúng bản ghi mà chú thích hình nêu, [chiều rộng khung])
HINH = [
    ("4.1", "Trang chi tiet can ho", QUAN_LY, "/Admin/Apartments/Details/93", "trang", "A-12.05", 1440),
    ("4.2", "Danh sach hop dong", QUAN_LY, "/Admin/Contracts", "trang", "Chủ căn", 1440),
    ("4.3", "Hoa don qua han co phi tre", QUAN_LY, "/Admin/Invoices/Details/211", "trang", "B-16.02"),
    ("4.4", "Cu dan theo doi yeu cau", CU_DAN, "/Tenant/Maintenance/Details/100", "trang", "YC-202612-0128"),
    ("4.5", "Lich su xu ly ngoai le", QUAN_LY, "/Admin/Maintenance/Details/7#lich-su", "#lich-su .card", "YC-202611-0002", 1000),
    ("4.6", "Trang chinh cua quan ly", QUAN_LY, "/Admin/Dashboard", "khung", "Việc đang chờ"),
    ("4.7", "Cong no phan tuoi", QUAN_LY, "/Admin/Reports/Arrears", "khung", "Tuổi nợ"),
    ("4.8", "Bao cao KPI su co", QUAN_LY, "/Admin/Reports/Maintenance?from=2026-10-01&to=2026-12-30", "trang",
     "Theo toà"),
]

AN_TEN = """() => {
  const thay = s => s.replace(/@luxehaven\\.vn/gi, '').replace(/Luxe Haven\\s*/g, '');
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n; (n = w.nextNode());) n.nodeValue = thay(n.nodeValue);
  document.querySelectorAll('input[value]').forEach(i => i.value = thay(i.value));
  // trình duyệt chụp không theo locale vi-VN cho ô ngày: hiện dd/mm/yyyy như máy tiếng Việt
  document.querySelectorAll('input[type=date]').forEach(i => {
    const [y, m, d] = i.value.split('-'); if (!d) return;
    i.type = 'text'; i.style.backgroundImage = 'none'; i.style.paddingLeft = '0.75rem'; i.value = `${d}/${m}/${y}`;
  });
}"""


# Trang dài hơn khung trên giấy: chỉ giữ phần trên, cao = tỉ lệ × rộng (4.2 dừng ở dòng thứ mười, 4.8 sau bảng "Theo toà").
CAT_DUOI = {"4.1": 0.545, "4.2": 0.6525, "4.3": 0.67, "4.4": 0.7, "4.6": 0.575, "4.7": 0.735, "4.8": 0.68}


def cat_duoi(f, ti_le: float) -> None:
    anh = Image.open(f)
    anh.crop((0, 0, anh.width, min(anh.height, round(anh.width * ti_le)))).save(f)


def dang_nhap(page, tk):
    page.goto(BASE + "/Home/Login")
    page.fill("#Email", tk[0])
    page.fill("#login-password", tk[1])
    page.click("form button[type=submit]")
    page.wait_for_load_state("networkidle")


def main(chon):
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chromium", args=["--lang=vi-VN"])   # ô ngày hiện dd/mm/yyyy
        ctx = {}
        for so, ten, tk, url, cach, phai_co, *rong in HINH:
            rong = rong[0] if rong else 1440   # bảng hai cột của báo cáo KPI cần khung rộng hơn
            if chon and so not in chon:
                continue
            if (tk, rong) not in ctx:
                c = browser.new_context(viewport={"width": rong, "height": 900}, device_scale_factor=2,
                                        locale="vi-VN", timezone_id="Asia/Ho_Chi_Minh")
                # Ảnh in trên giấy trắng: thanh bên mở, mật độ bảng mặc định.
                c.add_init_script("localStorage.setItem('sidebar','expanded');"
                                  "localStorage.removeItem('density');")
                pg = c.new_page()
                dang_nhap(pg, tk)
                ctx[(tk, rong)] = pg
            page = ctx[(tk, rong)]
            page.goto(BASE + url)
            page.wait_for_load_state("networkidle")
            if page.url.rstrip("/").endswith(("Login", "AccessDenied")) or "403" in page.title():
                raise SystemExit(f"{so}: không vào được {url} ({page.url})")
            if phai_co not in page.inner_text("main"):
                raise SystemExit(f"{so}: trang {url} không có '{phai_co}' như chú thích hình")
            page.evaluate(AN_TEN)
            page.mouse.move(0, 0)                 # chuột đè lên bảng sẽ tô nền một dòng
            page.wait_for_timeout(600)            # biểu đồ vẽ xong
            f = OUT / f"Hinh {so} {ten}.png"
            # Chỉ chụp vùng nội dung (thanh trên + trang), bỏ thanh bên trái và ngăn kéo ẩn.
            main = page.locator(".app-main").first
            if cach == "trang":
                main.screenshot(path=str(f))
            elif cach == "khung":
                b = main.bounding_box()
                page.screenshot(path=str(f), clip={"x": b["x"], "y": 0, "width": b["width"], "height": 900})
            else:
                page.locator(cach).first.screenshot(path=str(f))
            if so in CAT_DUOI:
                cat_duoi(f, CAT_DUOI[so])
            print("ok", so, f.name)
        browser.close()


if __name__ == "__main__":
    main(sys.argv[1:])
