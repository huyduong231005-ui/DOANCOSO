"""Quay video demo luồng sự cố có lồng tiếng và phụ đề.

    python quay_demo.py            # quay + đọc lời + ghép -> docs/demo/Demo_SuCo.mp4, .srt, kịch bản .md
    python quay_demo.py --ngan     # chỉ phần luồng sự cố (bản nộp quay bằng quay_may_that.py)
    python quay_demo.py --kich-ban # chỉ xuất kịch bản

Ứng dụng phải đang chạy ở http://localhost:5073 (nên chạy cấu hình không gửi thư) và Ollama có qwen3-suco7.
Giọng đọc: edge-tts (vi-VN-HoaiMyNeural); ghép bằng ffmpeg của imageio-ffmpeg.
"""
import asyncio
import hashlib
import json
import re
import shutil
import subprocess
import os
import sys
import time
import wave
from pathlib import Path

import edge_tts
import imageio_ffmpeg
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
RA = HERE.parent
TAM = RA / "_tam"
MAT_KHAU = os.environ["Demo__Password"]  # đúng giá trị trong t/.env của ứng dụng đang chạy
GOC = "http://localhost:5073"
GIONG, TOC_DO = "vi-VN-HoaiMyNeural", "+4%"
FF = imageio_ffmpeg.get_ffmpeg_exe()
KHUNG = {"width": 1280, "height": 720}
TK = {"cu_dan": ("renter@luxehaven.vn", MAT_KHAU, "Cư dân · căn A-12.05"),
      "quan_ly": ("quanly@luxehaven.vn", MAT_KHAU, "Quản lý Ban quản lý"),
      "tho": ("tho.dien@luxehaven.vn", MAT_KHAU, "Thợ điện"),
      "admin": ("admin@luxehaven.vn", MAT_KHAU, "Quản trị viên")}

CON_TRO = """
(() => {
  const ROLE = %s;
  const ve = () => {
    if (document.getElementById('__cur')) return;
    const c = document.createElement('div'); c.id = '__cur';
    c.style.cssText = 'position:fixed;z-index:2147483647;width:20px;height:20px;border-radius:50%%;background:rgba(220,38,38,.55);' +
      'border:2px solid #fff;box-shadow:0 0 0 1px rgba(0,0,0,.35);pointer-events:none;transform:translate(-50%%,-50%%);transition:transform .1s';
    const xy = JSON.parse(sessionStorage.getItem('__xy') || '[640,360]');
    c.style.left = xy[0] + 'px'; c.style.top = xy[1] + 'px';
    document.body.appendChild(c);
    document.addEventListener('mousemove', e => { c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px';
      sessionStorage.setItem('__xy', JSON.stringify([e.clientX, e.clientY])); }, true);
    document.addEventListener('mousedown', () => c.style.transform = 'translate(-50%%,-50%%) scale(1.9)', true);
    document.addEventListener('mouseup', () => c.style.transform = 'translate(-50%%,-50%%) scale(1)', true);
    if (ROLE) { const r = document.createElement('div'); r.textContent = ROLE;
      r.style.cssText = 'position:fixed;left:14px;bottom:14px;z-index:2147483646;background:#c8963e;color:#fff;font:600 15px Segoe UI,sans-serif;' +
        'padding:7px 14px;border-radius:999px;box-shadow:0 2px 8px rgba(0,0,0,.25);pointer-events:none';
      document.body.appendChild(r); }
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ve); else ve();
})();
"""


# ---------------------------------------------------------------- thao tác giống người
def cho(p, giay):
    p.wait_for_timeout(int(giay * 1000))


def toi(p, loc, dung=0.35):
    loc.scroll_into_view_if_needed()
    b = loc.bounding_box()
    p.mouse.move(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2, steps=18)
    cho(p, dung)


def bam(p, loc, sau=0.6):
    toi(p, loc)
    loc.click()
    p.wait_for_load_state("networkidle")
    cho(p, sau)


def go(p, loc, chu, nhanh=38):
    toi(p, loc, 0.2)
    loc.click()
    loc.press_sequentially(chu, delay=nhanh)
    cho(p, 0.3)


def cuon(p, dy, buoc=6):
    for _ in range(buoc):
        p.mouse.wheel(0, dy / buoc)
        cho(p, 0.06)
    cho(p, 0.4)


def mo_trang(p, duong):
    p.goto(GOC + duong, wait_until="networkidle")
    cho(p, 0.4)


# ---------------------------------------------------------------- các cảnh
def c_mo_dau(p, S):
    mo_trang(p, "/")
    cho(p, 2.5)
    cuon(p, 500)
    cho(p, 2)


# ---- phần 1: chức năng cơ bản
CAN_MAU = 93          # căn A-12.05 của cư dân thử


def c_bang_dieu_khien(p, S):
    mo_trang(p, "/Admin")
    for nhan in ("CĂN HỘ CÓ NGƯỜI Ở", "ĐÃ THU THÁNG NÀY", "CÔNG NỢ PHẢI THU", "SỰ CỐ ĐANG MỞ"):
        toi(p, p.get_by_text(nhan, exact=False).first, 1.3)
    cuon(p, 380)
    toi(p, p.get_by_text("Tiền thu theo tháng").first, 2)


def c_khu_toa(p, S):
    mo_trang(p, "/Admin/Projects")
    toi(p, p.get_by_text("Tỉ lệ có người ở").first, 1.5)
    cuon(p, 420)
    cho(p, 1.5)
    cuon(p, 400)
    cho(p, 1.5)


def c_can_ho(p, S):
    mo_trang(p, "/Admin/Apartments")
    toi(p, p.locator("select[name=buildingId]"), 0.3)
    p.select_option("select[name=buildingId]", label="Toà A")
    o = p.locator("input[name=debt]")
    toi(p, o, 0.3)
    o.check()
    bam(p, p.locator("main button:has-text('Lọc')").first, 1.5)
    mo_trang(p, f"/Admin/Apartments/Details/{CAN_MAU}")
    for nhan in ("Cư dân (", "Hoá đơn", "Chỉ số điện / nước", "Sự cố ("):
        t = p.locator(f"main h2:has-text('{nhan}'), main summary:has-text('{nhan}')").first
        if t.count():
            toi(p, t, 1.3)


def c_them_cu_dan(p, S):
    mo_trang(p, f"/Admin/Apartments/Details/{CAN_MAU}")
    bam(p, p.locator("summary:has-text('Thêm cư dân')").first, 0.5)
    go(p, p.locator("input[name=FullName]"), "Trần Thu Hà")
    p.select_option("select[name=Role]", label="Thành viên")
    go(p, p.locator("input[name=Phone]"), "0905 123 456", 50)
    go(p, p.locator("input[name=Email]"), "thuha.demo@example.com")
    bam(p, p.locator("button:has-text('Lưu cư dân')"), 1.5)
    toi(p, p.get_by_text("Trần Thu Hà").first, 2)


def c_dien_nuoc(p, S):
    mo_trang(p, "/Admin/Utilities")
    cho(p, 1)
    bam(p, p.locator("a:has-text('Nhập lẻ một căn')").first, 0.6)
    p.select_option("select[name=ApartmentId]", label="A-12.05 · Toà A")
    toi(p, p.locator("select[name=ApartmentId]"), 0.4)
    p.select_option("select[name=UtilityTypeId]", label=p.locator("select[name=UtilityTypeId] option:has-text('Nước')").first.inner_text().strip())
    o = p.locator("#reading-period")
    toi(p, o, 0.2)
    o.fill("2026-11")
    p.wait_for_load_state("networkidle")  # trang tự điền chỉ số cũ theo kỳ trước
    o = p.locator("input[name=PreviousReading]")
    o.fill("")
    go(p, o, "431", 90)
    o = p.locator("input[name=CurrentReading]")
    o.fill("")
    go(p, o, "446", 90)
    bam(p, p.locator("main form button[type=submit]").last, 0.8)
    toi(p, p.get_by_text("đã lập hoá đơn tháng cho kỳ này").first, 3)


def c_hoa_don(p, S):
    mo_trang(p, "/Admin/Invoices")
    for nhan in ("Đã thu", "Còn nợ"):
        toi(p, p.locator("main").get_by_text(nhan).first, 1.0)
    p.select_option("select[name=status]", label="Quá hạn")
    bam(p, p.locator("main button:has-text('Lọc')").first, 1.2)
    hang = p.locator("main tr[data-href*='/Invoices/Details/']").first
    toi(p, hang.locator("td").nth(2), 0.3)
    href = hang.get_attribute("data-href")
    hang.locator("td").nth(2).click()          # mở ngăn xem nhanh
    cho(p, 2.5)
    mo_trang(p, href)
    cho(p, 0.8)
    toi(p, p.get_by_text("Tổng cộng").first, 1.5)
    toi(p, p.get_by_text("Còn lại").first, 1.5)


def c_bao_cao(p, S):
    mo_trang(p, "/Admin/Reports/Occupancy")
    cho(p, 2)
    bam(p, p.locator("main a[href$='/Admin/Reports/Finance']").first, 2.2)
    bam(p, p.locator("main a[href$='/Admin/Reports/Arrears']").first, 2.2)


def c_quan_tri(p, S):
    mo_trang(p, "/Admin/Users")
    cho(p, 1.5)
    bam(p, p.locator("main a[href$='/Admin/Roles']").first, 1)
    cuon(p, 350)
    cho(p, 1.5)
    mo_trang(p, "/Admin/AuditLogs")
    cho(p, 2.5)


def c_cong_cu_dan(p, S):
    mo_trang(p, "/Home/Login")
    go(p, p.locator("input[name=Email]"), TK["cu_dan"][0])
    go(p, p.locator("input[name=Password]"), TK["cu_dan"][1], 60)
    bam(p, p.locator("button[type=submit]"), 1.2)
    for nhan in ("Cần thanh toán", "Phí quản lý / tháng"):
        toi(p, p.get_by_text(nhan, exact=False).first, 1.0)
    bam(p, p.locator("aside a[href$='/Tenant/Invoices']").first, 1.5)
    bam(p, p.locator("aside a[href$='/Tenant/Utilities']").first, 2)


# ---- phần 2: luồng sự cố


def c_bao(p, S):
    mo_trang(p, "/Tenant")
    bam(p, p.locator("a[href*='/Maintenance/Create']").first, 0.8)
    go(p, p.locator("input[name=Title]"), "Ổ cắm bếp không có điện")
    go(p, p.locator("textarea[name=Description]"), "Ổ cắm trong bếp không có điện, em cắm ấm siêu tốc và nồi cơm đều không chạy, các ổ khác vẫn bình thường.", 32)
    toi(p, p.locator("select[name=Category]"), 0.8)
    p.select_option("select[name=Priority]", "0")
    toi(p, p.locator("select[name=Priority]"), 1.0)
    bam(p, p.locator("button:has-text('Gửi yêu cầu')"), 0.5)
    S["yc"] = int(re.search(r"/Details/(\d+)", p.url).group(1))
    S["so_yc"] = re.search(r"YC-\d{6}-\d{4}", p.inner_text("main")).group(0)


def c_ket_qua(p, S):
    mo_trang(p, f"/Tenant/Maintenance/Details/{S['yc']}")
    for nhan in ("Loại", "Phụ trách", "Dự kiến xong trước"):
        toi(p, p.get_by_text(nhan, exact=True).first, 1.4)
    cho(p, 2)


def c_quan_ly_xem(p, S):
    mo_trang(p, "/Admin")
    bam(p, p.locator("a[href$='/Admin/Maintenance']:visible").first, 1.2)
    bam(p, p.locator(f"tr[data-href$='/Maintenance/Details/{S['yc']}']").first, 1.2)
    cuon(p, 380)
    toi(p, p.get_by_text("Phân loại", exact=False).first, 1.2)
    cuon(p, 420)
    cho(p, 2)


def c_tho(p, S):
    mo_trang(p, "/Staff/Jobs")
    cho(p, 1)
    bam(p, p.locator(f"main a[href$='/Jobs/Details/{S['yc']}']").first, 1.0)
    bam(p, p.locator("button:has-text('Bắt đầu xử lý')"), 1.0)
    go(p, p.locator("textarea[name=resolutionNote]"),
       "Ổ cắm lỏng cực đấu dây nên mất điện. Đã thay ổ cắm 16A mới, đấu lại dây và đo cách điện đạt.", 30)
    bam(p, p.locator("button:has-text('Báo hoàn tất')"), 1.5)


def c_thu_phi(p, S):
    mo_trang(p, f"/Admin/Maintenance/Details/{S['yc']}")
    bam(p, p.locator("summary:has-text('Thu phí sửa chữa')"), 0.6)
    go(p, p.locator("input[name=cost]"), "350000", 90)
    bam(p, p.locator("button:has-text('Lập hoá đơn cho căn')"), 1.0)
    S["hd"] = re.search(r"HD-\d{6}-\d{4}", p.inner_text("main")).group(0)
    toi(p, p.get_by_text(S["hd"]).first, 2)


def c_nghiem_thu(p, S):
    mo_trang(p, f"/Tenant/Maintenance/Details/{S['yc']}")
    toi(p, p.get_by_text("Kết quả xử lý").first, 1.5)
    toi(p, p.locator("select[name=rating]"), 0.4)
    p.select_option("select[name=rating]", "5")
    go(p, p.locator("form:has(select[name=rating]) input[name=note]"), "Thợ đến nhanh, làm gọn gàng.", 40)
    toi(p, p.locator("summary:has-text('Chưa khắc phục')"), 1.2)
    bam(p, p.locator("button:has-text('Xác nhận đã xong')"), 1.2)
    mo_trang(p, "/Tenant/Invoices")
    bam(p, p.locator(f"tr[data-href]:has-text('{S['hd']}')").first, 1.0)
    S["hd_id"] = int(re.search(r"/Details/(\d+)", p.url).group(1))
    qr = p.get_by_text("Lưu ảnh QR").first
    if qr.count():
        toi(p, qr, 2.0)
    go(p, p.locator("input[name=TransactionRef]"), "FT26338512047", 60)
    bam(p, p.locator("button:has-text('Gửi cho ban quản lý')"), 1.5)


def c_duyet(p, S):
    mo_trang(p, "/Admin/Invoices/PendingPayments")
    cho(p, 1.2)
    hang = p.locator(f"tr:has-text('{S['hd']}')").first
    toi(p, hang, 1.2)
    bam(p, hang.locator("button:has-text('Duyệt')"), 1.0)
    xac_nhan = p.locator("dialog[open] button:has-text('Duyệt')")
    if xac_nhan.count():
        bam(p, xac_nhan.first, 1.2)
    mo_trang(p, f"/Admin/Invoices/Details/{S['hd_id']}")
    toi(p, p.get_by_text("Đã thanh toán").first, 2.5)


def c_kpi(p, S):
    mo_trang(p, "/Admin/Reports/Maintenance")
    o = p.locator("input[name=from]")
    toi(p, o, 0.4)
    o.fill("2026-10-01")
    bam(p, p.locator("button:has-text('Xem')"), 1.2)
    for nhan in ("HOÀN TẤT ĐÚNG HẠN", "MTTR", "PHẢN HỒI TRONG SLA", "TỰ GIAO ĐƯỢC GIỮ NGUYÊN"):
        t = p.get_by_text(nhan, exact=False).first
        if t.count():
            toi(p, t, 1.3)
    cuon(p, 450)
    cho(p, 2)


def c_mo_ho(p, S):
    mo_trang(p, "/Tenant/Maintenance/Create")
    go(p, p.locator("input[name=Title]"), "Nhờ xem giúp")
    go(p, p.locator("textarea[name=Description]"), "Nhà em bị hư rồi, nhờ BQL xem giúp.", 45)
    bam(p, p.locator("button:has-text('Gửi yêu cầu')"), 0.8)
    toi(p, p.get_by_text("Ban quản lý cần thêm thông tin").first, 2.2)
    go(p, p.locator("textarea[name=info], input[name=info]").first, "Vòi nước bồn rửa bát bị rỉ nước liên tục.", 38)
    bam(p, p.locator("form[action*='AddInfo'] button"), 1.2)
    toi(p, p.get_by_text("Phụ trách", exact=True).first, 2.5)


def c_ket(p, S):
    mo_trang(p, "/Admin/Maintenance")
    cho(p, 2)
    cuon(p, 300)
    cho(p, 3)


def c_nguy_hiem(p, S):
    mo_trang(p, "/Tenant/Maintenance/Create")
    go(p, p.locator("input[name=Title]"), "Bếp có mùi gas")
    go(p, p.locator("textarea[name=Description]"), "Bếp nhà em có mùi gas nồng nặc, em đã mở cửa sổ.", 42)
    bam(p, p.locator("button:has-text('Gửi yêu cầu')"), 1.5)
    toi(p, p.get_by_text("Việc nên làm ngay").first, 3)
    toi(p, p.get_by_text("Dự kiến xong trước", exact=True).first, 1.6)


# (mã, vai, lời thoại, thao tác, mô tả thao tác cho kịch bản)
CANH = [
    ("01_mo_dau", None, "Đây là hệ thống quản lý vận hành chung cư của nhóm. Video có hai phần: phần một đi nhanh qua các chức năng cơ bản "
     "của Ban quản lý và cư dân; phần hai đi trọn luồng nghiệp vụ chính là xử lý sự cố, có AI hỗ trợ phân loại.",
     c_mo_dau, "Mở trang chủ của hệ thống."),
    ("02_bang_dieu_khien", "quan_ly", "Phần một, các chức năng cơ bản. Quản lý đăng nhập và thấy ngay bảng điều khiển: tỉ lệ căn có người ở, "
     "tiền đã thu trong tháng, công nợ phải thu và số sự cố đang mở, kèm biểu đồ tiền thu mười hai tháng gần nhất.",
     c_bang_dieu_khien, "Bảng điều khiển: bốn thẻ chỉ số và biểu đồ tiền thu."),
    ("03_khu_toa", "quan_ly", "Dữ liệu được tổ chức theo ba cấp khu, toà và căn hộ. Mỗi khu cho biết số toà, số căn, số cư dân "
     "và tỉ lệ có người ở.",
     c_khu_toa, "Khu & toà nhà: các khu, toà và tỉ lệ có người ở."),
    ("04_can_ho", "quan_ly", "Danh sách căn hộ lọc được theo khu, toà, tình trạng và căn đang nợ quá hạn. Trang chi tiết một căn gom đủ "
     "cư dân đang ở, hoá đơn, chỉ số điện nước và các sự cố của căn đó.",
     c_can_ho, "Lọc căn Toà A đang nợ quá hạn; mở căn A-12.05 xem cư dân, hoá đơn, chỉ số, sự cố."),
    ("05_them_cu_dan", "quan_ly", "Ban quản lý thêm cư dân ngay trên trang căn hộ. Có email thì hệ thống gửi thư mời để cư dân tự đặt "
     "mật khẩu; không ai tự đăng ký để gắn mình vào một căn được.",
     c_them_cu_dan, "Mở Thêm cư dân, nhập họ tên, vai trò, điện thoại, email, lưu."),
    ("06_dien_nuoc", "quan_ly", "Mỗi tháng Ban quản lý ghi chỉ số điện nước theo toà hoặc từng căn. Ở đây căn đã lập hoá đơn cho kỳ tháng mười một, "
     "nên hệ thống không cho ghi thêm chỉ số vào kỳ đó để tránh tính tiền sai. Chỉ số mới cũng không được nhỏ hơn chỉ số cũ, "
     "và chỉ số đã lên hoá đơn thì bị khoá.",
     c_dien_nuoc, "Nhập lẻ một căn: A-12.05, nước, kỳ 202611, 431 lên 446; hệ thống chặn vì kỳ này đã lập hoá đơn."),
    ("07_hoa_don", "quan_ly", "Hoá đơn tháng gồm phí quản lý theo diện tích, phí dịch vụ đăng ký và tiền điện nước theo chỉ số. "
     "Quá hạn thì hệ thống cộng phí trễ hạn vào chính hoá đơn đó và nhắc cư dân. Tổng tiền, số đã thu và số còn nợ đều do cơ sở dữ liệu tự tính.",
     c_hoa_don, "Hoá đơn & công nợ: tổng thu, lọc Quá hạn, mở một hoá đơn tháng."),
    ("08_bao_cao", "quan_ly", "Phần báo cáo cho quản lý xem tình trạng căn theo toà, tình hình thu tiền theo tháng và tuổi nợ "
     "của từng căn, để biết căn nào cần nhắc trước.",
     c_bao_cao, "Báo cáo: Tình trạng căn, Tài chính, Tuổi nợ."),
    ("09_quan_tri", "admin", "Quản trị viên quản lý tài khoản và phân quyền theo vai trò, mỗi vai trò chỉ dùng được đúng các phân hệ "
     "của mình. Mọi thay đổi dữ liệu đều được ghi vào nhật ký hệ thống.",
     c_quan_tri, "Tài khoản, ma trận Vai trò & quyền, Nhật ký hệ thống."),
    ("10_cong_cu_dan", "cu_dan", "Ở cổng cư dân, cư dân đăng nhập để xem căn hộ của mình, các hoá đơn cần đóng và chỉ số điện nước "
     "từng tháng.",
     c_cong_cu_dan, "Cư dân đăng nhập, xem trang chính, hoá đơn, điện nước."),
    ("11_bao_su_co", "cu_dan", "Phần hai, luồng nghiệp vụ chính. Cư dân báo sự cố bằng lời của mình, không cần biết sự cố thuộc loại nào. "
     "Ở đây cư dân báo ổ cắm bếp mất điện, để loại là Khác, chọn mức ưu tiên Thấp, rồi gửi yêu cầu.",
     c_bao, "Bấm Báo sự cố, nhập tiêu đề và mô tả ổ cắm mất điện, để loại Khác, chọn mức Thấp, gửi."),
    ("12_ai_phan_loai", "cu_dan", "Khoảng hai giây sau khi gửi, mô hình AI chạy trên máy chủ nội bộ đã xếp sự cố vào loại Điện và đề xuất mức ưu tiên. "
     "Hệ thống tự giao cho thợ điện phù hợp theo toà nhà và khối lượng việc đang mở, kèm hạn xử lý. "
     "Cư dân thấy ngay loại sự cố, người phụ trách và hạn dự kiến.",
     c_ket_qua, "Trang chi tiết: loại Điện, thợ điện phụ trách, hạn xử lý."),
    ("13_quan_ly_xem", "quan_ly", "Phía Ban quản lý, yêu cầu mới hiện trong danh sách sự cố. Trang chi tiết lưu lại kết quả "
     "phân loại của AI và toàn bộ lịch sử chuyển trạng thái. Nếu AI sai, quản lý luôn có thể phân loại lại hoặc giao cho thợ khác.",
     c_quan_ly_xem, "Quản lý mở Sự cố & bảo trì, mở yêu cầu vừa báo, xem phân loại AI và lịch sử."),
    ("14_tho_xu_ly", "tho", "Thợ điện mở danh sách việc được giao và bấm bắt đầu xử lý. Sửa xong, thợ ghi nguyên nhân, "
     "cách xử lý rồi báo hoàn tất.",
     c_tho, "Thợ mở việc, bấm Bắt đầu xử lý, ghi kết quả, bấm Báo hoàn tất."),
    ("15_thu_phi", "quan_ly", "Hư hỏng nằm trong căn hộ, nên Ban quản lý lập hoá đơn phí sửa chữa ba trăm năm mươi nghìn đồng "
     "cho căn. Hoá đơn được gắn với đúng yêu cầu sự cố này.",
     c_thu_phi, "Quản lý mở Thu phí sửa chữa, nhập 350.000, lập hoá đơn."),
    ("16_nghiem_thu", "cu_dan", "Cư dân xem kết quả, đánh giá năm sao và xác nhận sự cố đã xong. Nếu chưa ổn, cư dân bấm "
     "Báo lại, ghi lỗi còn lại để mở lại yêu cầu cho thợ làm tiếp. Sau đó cư dân mở hoá đơn, chuyển khoản theo mã QR "
     "và gửi mã giao dịch để Ban quản lý đối chiếu.",
     c_nghiem_thu, "Cư dân đánh giá 5 sao, xác nhận đã xong; mở hoá đơn, nhập mã giao dịch, gửi xác nhận."),
    ("17_duyet", "quan_ly", "Quản lý đối chiếu sao kê ngân hàng rồi duyệt. Hoá đơn chuyển sang Đã thanh toán "
     "và công nợ của căn được cập nhật.",
     c_duyet, "Quản lý mở Chờ duyệt, bấm Duyệt; hoá đơn chuyển Đã thanh toán."),
    ("18_kpi", "quan_ly", "Báo cáo KPI sự cố tính từ lịch sử xử lý: tỉ lệ hoàn tất đúng hạn, thời gian xử lý trung bình, "
     "tỉ lệ phản hồi trong hạn và mức hài lòng của cư dân. Các số này đã được nhóm đối chiếu trực tiếp với truy vấn trên cơ sở dữ liệu.",
     c_kpi, "Quản lý mở Báo cáo › Sự cố, chọn từ 01/10/2026, xem các thẻ KPI."),
    ("19_mo_ho", "cu_dan", "Một tình huống khác: cư dân chỉ viết nhà em bị hư rồi. Mô tả quá mơ hồ nên hệ thống không đoán bừa "
     "mà hỏi lại. Cư dân bổ sung là vòi nước bồn rửa bị rỉ, hệ thống phân loại lại và giao cho thợ nước.",
     c_mo_ho, "Cư dân gửi mô tả mơ hồ, thấy câu hỏi lại, bổ sung thông tin; yêu cầu được giao thợ nước."),
    ("20_nguy_hiem", "cu_dan", "Khi mô tả có dấu hiệu nguy hiểm như mùi gas, hệ thống không chờ AI. Luật an toàn nâng ngay yêu cầu "
     "lên Khẩn cấp, chuyển thẳng cho Ban quản lý điều người và hiện cho cư dân những việc nên làm trong lúc chờ.",
     c_nguy_hiem, "Cư dân báo mùi gas; yêu cầu thành Khẩn cấp, hiện hướng dẫn an toàn."),
    ("21_ket", "quan_ly", "Đó là trọn luồng sự cố, từ lúc cư dân báo đến lúc Ban quản lý thu phí và đo KPI. "
     "AI chỉ hỗ trợ phân loại; quy tắc nghiệp vụ, ràng buộc dữ liệu và quyết định cuối cùng vẫn thuộc về Ban quản lý. "
     "Cảm ơn thầy đã theo dõi.",
     c_ket, "Danh sách sự cố của quản lý."),
]


PHAN_1 = ("Phần 1: dạo qua chức năng cơ bản (bảng điều khiển, khu – toà – căn, cư dân, điện nước, hoá đơn, báo cáo, phân quyền, "
          "cổng cư dân). Phần 2: một ")
if "--ngan" in sys.argv:
    # Bản ngắn chỉ có luồng sự cố: bỏ các cảnh phần một và câu dẫn "Phần hai".
    CANH = [(ma, vai, loi.replace("Phần hai, luồng nghiệp vụ chính. ", "Video đi trọn một sự cố trên hệ thống quản lý vận hành chung cư. "),
             lam, mo_ta) for ma, vai, loi, lam, mo_ta in CANH if ma >= "11"]
    PHAN_1 = "Một "


# ---------------------------------------------------------------- âm thanh, ghép
def doc_loi(ma, loi):
    TAM.mkdir(exist_ok=True)
    k = hashlib.md5((GIONG + TOC_DO + loi).encode()).hexdigest()[:10]
    mp3, wav = TAM / f"{ma}_{k}.mp3", TAM / f"{ma}_{k}.wav"
    if not wav.exists():
        for lan in range(15):          # dịch vụ đọc hay trả rỗng: thử lại
            try:
                asyncio.run(edge_tts.Communicate(loi, GIONG, rate=TOC_DO).save(str(mp3)))
                break
            except edge_tts.exceptions.NoAudioReceived:
                if lan == 14:
                    raise
                time.sleep(3)
        subprocess.run([FF, "-y", "-loglevel", "error", "-i", str(mp3), "-ar", "48000", "-ac", "2", str(wav)], check=True)
    with wave.open(str(wav)) as w:
        return wav, w.getnframes() / w.getframerate()


def thoi_luong(video):
    r = subprocess.run([FF, "-i", str(video)], capture_output=True, text=True)
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr).groups()
    return int(h) * 3600 + int(m) * 60 + float(s)


def ghep_canh(video, wav, da, ra, cat_dau=0.5, tre=0.4):
    dv = thoi_luong(video) - cat_dau
    d = max(dv, da + tre + 0.8)
    subprocess.run([FF, "-y", "-loglevel", "error", "-ss", str(cat_dau), "-i", str(video), "-i", str(wav), "-filter_complex",
                    f"[0:v]fps=30,scale=1280:720,tpad=stop_mode=clone:stop_duration={max(0, d - dv):.2f}[v];"
                    f"[1:a]adelay={int(tre * 1000)}|{int(tre * 1000)},apad[a]",
                    "-map", "[v]", "-map", "[a]", "-t", f"{d:.2f}", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2", str(ra)], check=True)
    return d


def phu_de(cau_theo_canh):
    def t(x):
        h, x = divmod(x, 3600)
        m, s = divmod(x, 60)
        return f"{int(h):02}:{int(m):02}:{s:06.3f}".replace(".", ",")
    dong, i = [], 1
    for bat_dau, da, loi in cau_theo_canh:
        cau = [c.strip() for c in re.split(r"(?<=[.:;?])\s+", loi) if c.strip()]
        tong = sum(len(c) for c in cau)
        a = bat_dau
        for c in cau:
            b = a + da * len(c) / tong
            dong.append(f"{i}\n{t(a)} --> {t(b)}\n{c}\n")
            i, a = i + 1, b
    return "\n".join(dong)


def xuat_kich_ban(thoi_gian=None):
    dong = ["# Kịch bản video demo hệ thống quản lý vận hành chung cư", "",
            PHAN_1 + "luồng xuyên suốt: cư dân báo → AI phân loại, giao thợ → thợ xử lý → quản lý thu phí → cư dân nghiệm thu, chuyển khoản "
            "→ quản lý duyệt → KPI; thêm tình huống mô tả mơ hồ và tình huống mùi gas. Tên tài khoản thử ghi ở README, mục Tài khoản thử.", "",
            "| # | Vai | Thao tác trên màn hình | Lời thoại | Thời lượng |", "|---|---|---|---|---|"]
    for i, (ma, vai, loi, _, mo_ta) in enumerate(CANH):
        tg = f"{thoi_gian[i]:.0f} giây" if thoi_gian else ""
        dong.append(f"| {i + 1} | {TK[vai][2] if vai else 'Khách'} | {mo_ta} | {loi} | {tg} |")
    if thoi_gian:
        dong += ["", f"Tổng: {sum(thoi_gian) / 60:.1f} phút."]
    (RA / "KichBan_Demo_SuCo.md").write_text("\n".join(dong) + "\n", encoding="utf8")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if "--kich-ban" in sys.argv:
        xuat_kich_ban()
        return
    vid = TAM / "video"
    shutil.rmtree(vid, ignore_errors=True)
    S, doan, cau, tg, mo = {}, [], [], [], 0.0
    am = {ma: doc_loi(ma, loi) for ma, _, loi, _, _ in CANH}      # đọc trước: không gọi asyncio trong Playwright
    print("lời thoại:", f"{sum(d for _, d in am.values()) / 60:.1f} phút", flush=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        ctx = {}
        for vai in (None, "cu_dan", "quan_ly", "tho", "admin"):
            c = b.new_context(viewport=KHUNG, record_video_dir=str(vid / (vai or "khach")), record_video_size=KHUNG, locale="vi-VN")
            c.add_init_script(CON_TRO % json.dumps(TK[vai][2] if vai else ""))
            c.on("page", lambda pg: pg.on("dialog", lambda d: d.accept()))
            if vai in ("quan_ly", "tho", "admin") or (vai and "--ngan" in sys.argv):          # đăng nhập trước, ngoài khung hình
                p = c.new_page()
                p.goto(GOC + "/Home/Login")
                p.fill("input[name=Email]", TK[vai][0])
                p.fill("input[name=Password]", TK[vai][1])
                p.click("button[type=submit]")
                p.wait_for_load_state("networkidle")
                p.close()
            ctx[vai] = c
        for ma, vai, loi, lam, _ in CANH:
            wav, da = am[ma]
            p = ctx[vai].new_page()
            a = time.time()
            lam(p, S)
            con = da + 1.2 - (time.time() - a)
            if con > 0:
                cho(p, con)
            v = p.video
            p.close()
            seg = TAM / f"{ma}.mp4"
            d = ghep_canh(v.path(), wav, da, seg)
            doan.append(seg)
            cau.append((mo + 0.4, da, loi))
            tg.append(d)
            mo += d
            print(f"{ma:16} {d:5.1f}s  {S}", flush=True)
        for c in ctx.values():
            c.close()
        b.close()
    ds = TAM / "ds.txt"
    ds.write_text("".join(f"file '{x.as_posix()}'\n" for x in doan), encoding="utf8")
    tho = TAM / "demo_tho.mp4"
    subprocess.run([FF, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(ds), "-c", "copy", str(tho)], check=True)
    srt = RA / "Demo_SuCo.srt"
    srt.write_text(phu_de(cau), encoding="utf8")
    shutil.copy(srt, TAM / "pd.srt")
    kieu = "FontName=Segoe UI,FontSize=15,PrimaryColour=&H00FFFFFF,OutlineColour=&H80000000,BorderStyle=3,Outline=1,Shadow=0,MarginV=22"
    subprocess.run([FF, "-y", "-loglevel", "error", "-i", "demo_tho.mp4", "-vf", f"subtitles=pd.srt:force_style='{kieu}'",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "copy", str(RA / "Demo_SuCo.mp4")],
                   check=True, cwd=TAM)
    xuat_kich_ban(tg)
    print("XONG", RA / "Demo_SuCo.mp4", f"{mo / 60:.1f} phút", S)


if __name__ == "__main__":
    main()
