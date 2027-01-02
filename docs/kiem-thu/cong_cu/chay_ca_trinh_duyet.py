"""Chạy lại 33 ca thử trên trình duyệt (Bảng 4.3, 4.4, 4.6) trên một CSDL PostgreSQL tạm, chụp ảnh từng ca.

    dotnet publish t/t.csproj -c Release -o <thư mục web>
    set TEST_PG=Host=...;Port=...;Username=...;Password=...;Database=postgres
    python chay_ca_trinh_duyet.py --web <thư mục web> --ra <thư mục kết quả>

Script tự tạo CSDL kiemthu_<giờ>, để ứng dụng nạp dữ liệu mẫu, chạy ca, khởi động lại máy chủ cho các ca tự lập
hoá đơn, rồi xoá CSDL đó. Không dùng CSDL sẵn có, không gửi thư, AI trỏ tới địa chỉ không phản hồi.
Cần: pip install playwright psycopg2-binary; playwright install chromium.
"""
import argparse
import json
import os
import platform
import re
import secrets
import shutil
import subprocess
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from pathlib import Path

import psycopg2
from playwright.sync_api import Error, sync_playwright

from dong_goi import ma_bam

SEED = Path(__file__).resolve().parents[3] / "t" / "Data" / "SeedData.cs"
TK = {"quan_ly": "quanly@luxehaven.vn", "a1205": "renter@luxehaven.vn", "b0803": "renter2@luxehaven.vn",
      "a1501": "renter3@luxehaven.vn", "tho_dien": "tho.dien@luxehaven.vn"}
HOM_NAY = date.today()
KY = f"{HOM_NAY:%Y%m}"
CA, KQ = {}, {}


# Tài khoản mẫu bị tắt nếu ứng dụng không nhận Demo__Password; công cụ tự sinh mật khẩu mới mỗi lần chạy.
MAT_KHAU = os.environ.get("Demo__Password") or "a1" + secrets.token_hex(8)


def mat_khau(ten):
    return MAT_KHAU


def ca(ma, vai, dieu_kien, buoc, ky_vong):
    def gan(f):
        CA[ma] = (f, dict(ma=ma, vai_tro=vai, dieu_kien=dieu_kien, buoc=buoc, ky_vong=ky_vong))
        return f
    return gan


class May:
    """Máy chủ web chạy trên một CSDL tạm."""

    def __init__(self, web, cong):
        self.web, self.goc = Path(web), f"http://localhost:{cong}"
        self.db = f"kiemthu_{datetime.now():%H%M%S}"
        self.pg = dict(kv.split("=", 1) for kv in os.environ["TEST_PG"].split(";") if "=" in kv)
        for f in (self.web / ".env", self.web / "t" / ".env"):
            assert not f.exists(), f"{f}: thư mục web không được có .env, nếu không ứng dụng sẽ nối vào CSDL thật"
        self.p = None

    def sql(self, q, *a, db=None):
        c = psycopg2.connect(host=self.pg["Host"], port=self.pg.get("Port", 5432), user=self.pg["Username"],
                             password=self.pg["Password"], dbname=db or self.db)
        c.autocommit = True
        try:
            with c.cursor() as k:
                k.execute(q, a or None)
                return k.fetchall() if k.description else []
        finally:
            c.close()

    def bat(self, **them):
        env = {k: v for k, v in os.environ.items() if not k.lower().startswith(("smtp", "connectionstrings", "ollama"))}
        env.update({"ConnectionStrings__DefaultConnection": ";".join(f"{k}={v}" for k, v in {**self.pg, "Database": self.db}.items()),
                    "ASPNETCORE_URLS": self.goc, "Demo__Password": MAT_KHAU, "ASPNETCORE_ENVIRONMENT": "Development", "Smtp__Password": "",
                    "Ollama__BaseUrl": "http://192.0.2.1:11434", "Ollama__TimeoutSeconds": "2",
                    "Logging__LogLevel__Default": "Warning", **them})
        self.p = subprocess.Popen(["dotnet", "t.dll"], cwd=self.web, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(120):
            assert self.p.poll() is None, "máy chủ web dừng sớm"
            try:
                urllib.request.urlopen(self.goc + "/Home/Login", timeout=5)
                break
            except OSError:
                time.sleep(1)
        # Đợi tiến trình lập phí trong ngày chạy xong: số hoá đơn đứng yên ba lần đọc liền (máy bận thì tiến trình bắt đầu trễ).
        truoc, yen = -1, 0
        for _ in range(60):
            nay = self.sql('SELECT count(*), coalesce(sum("PhiTreHan"),0) FROM "HoaDon"')[0]
            yen = yen + 1 if nay == truoc else 0
            if yen == 3:
                return
            truoc = nay
            time.sleep(3)

    def tat(self):
        if self.p:
            self.p.terminate()
            self.p.wait()

    def xoa(self):
        self.sql(f'DROP DATABASE IF EXISTS "{self.db}" WITH (FORCE)', db="postgres")


# Mở các phần gập trong trang; menu ba chấm và khung bộ lọc là bảng nổi, chỉ mở khi cần bấm vào bên trong (xem hien).
MO_GAP = "document.querySelectorAll('details:not(.more):not(.filter-more)').forEach(d => d.open = true)"


class Phien:
    """Một luồng ca thử: trình duyệt riêng, mỗi vai trò một phiên đăng nhập."""

    def __init__(self, may, anh, bw):
        self.m, self.anh, self.bw, self.trang, self.d = may, anh, bw, {}, {}

    def vai(self, ten):
        if ten not in self.trang:
            p = self.bw.new_context(viewport={"width": 1366, "height": 768}, locale="vi-VN").new_page()
            p.goto(self.m.goc + "/Home/Login")
            p.fill("input[name=Email]", TK[ten])
            p.press("input[name=Email]", "Tab")      # phải vào thẳng ô mật khẩu, không dừng ở liên kết quên mật khẩu
            p.keyboard.type(mat_khau(ten))
            with p.expect_navigation():
                p.click("button[type=submit]")
            assert "/Home/Login" not in p.url, f"không đăng nhập được {TK[ten]}"
            self.trang[ten] = p
        return self.trang[ten]

    def mo(self, ten, url):
        p = self.vai(ten)
        try:
            p.goto(self.m.goc + url)
        except Error:  # trang chờ AI tự tải lại đúng lúc này sẽ huỷ lượt mở đầu
            p.goto(self.m.goc + url)
        p.evaluate(MO_GAP)
        return p

    def chup(self, p, ma, ten=""):
        p.wait_for_timeout(350)
        f = f"{ma}{'-' + ten if ten else ''}.png"
        p.screenshot(path=self.anh / f)
        self.d.setdefault("anh", []).append(f)


def thong_bao(p):
    return " | ".join(p.eval_on_selector_all(".toast-msg", "e => e.map(x => x.textContent)"))


def hien(p, chon):
    """Đưa phần tử ra trước mắt như người dùng làm: mở thẻ, menu hoặc phần đang ẩn chứa nó."""
    n = p.locator(chon).first
    # Mở từ ngoài vào trong: bấm thẻ sau khi mở menu thì menu tự đóng (bấm ra ngoài).
    n.evaluate("""e => { const cha = []; for (let x = e.parentElement; x; x = x.parentElement) cha.unshift(x); for (const x of cha) {
        if (x.matches('[data-tab-panel]')) { if (x.hidden) document.querySelector(`[data-tabs] a[href="#${x.id}"]`).click(); }
        else if (x.tagName === 'DETAILS') x.open = true;
        else if (x.hidden) x.hidden = false;
    } }""")
    return n


def dien(p, chon, gia_tri):
    hien(p, chon).fill(gia_tri)


def lua(p, chon, *a, **k):
    hien(p, chon).select_option(*a, **k)


def bam(p, chon):
    """Bấm nút gửi form; form có hỏi lại thì bấm luôn nút đồng ý. Trả về thông báo của trang."""
    n = hien(p, chon)
    if n.evaluate("b => !!(b.form && b.form.dataset.confirm)"):
        n.click()
        with p.expect_navigation():
            p.click("[data-ux-ok]")
    else:
        with p.expect_navigation():
            n.click()
    p.evaluate(MO_GAP)
    return thong_bao(p)


def bi_chan(p, chon):
    """Bấm gửi khi dữ liệu sai: trình duyệt có chặn trước khi gửi không."""
    url, dem = p.url, []
    p.on("request", lambda r: dem.append(r) if r.method == "POST" else None)
    hien(p, chon).click()
    p.wait_for_timeout(400)
    return p.url == url and not dem


def gui_bo_qua(p, chon="form.form-page"):
    """Gửi form thẳng lên máy chủ, bỏ qua kiểm tra phía trình duyệt. Trả về các lỗi dưới ô."""
    with p.expect_navigation():
        p.locator(chon).first.evaluate("f => HTMLFormElement.prototype.submit.call(f)")
    return loi_o(p)


def loi_o(p):
    return [x for x in p.eval_on_selector_all(".err, .alert-danger li", "e => e.map(x => x.textContent.trim())") if x]


def gui(p, goc, url, **form):
    """Gửi yêu cầu POST thẳng bằng phiên đang đăng nhập (kèm mã chống giả mạo), không qua giao diện."""
    ma = p.locator("input[name=__RequestVerificationToken]").first.get_attribute("value")
    r = p.request.post(goc + url, form={"__RequestVerificationToken": ma, **{k: str(v) for k, v in form.items()}})
    t = re.findall(r'data-toast-message="([^"]*)"', r.text())
    import html
    return r.status, html.unescape(" | ".join(t))


def vnd(so):
    return f"{int(so):,} đ".replace(",", ".")


def chu(p):
    """Chữ trong trang, tính cả các thẻ đang đóng."""
    return re.sub(r"\s+", " ", p.evaluate("""() => { const an = [...document.querySelectorAll('[data-tab-panel][hidden]')];
        an.forEach(x => x.hidden = false); const t = document.querySelector('main').innerText; an.forEach(x => x.hidden = true); return t; }"""))


def so_id(p):
    return int(re.search(r"/(\d+)(?:\?|$)", p.url).group(1))


# ───────────── Bảng 4.3: khu, toà, căn hộ, cư dân ─────────────
def tao_toa(s, ma, khu, tang, can, an_han=15):
    p = s.mo("quan_ly", f"/Admin/Buildings/Create?projectId={khu}")
    for k, v in dict(Code=ma, FloorCount=tang, DefaultBillingDay=1, DefaultLateFeeAfterDays=an_han, DefaultLateFeePercent=2,
                     UnitsPerFloor=can, DefaultUnitArea=65).items():
        dien(p, f"[name={k}]", str(v))
    lua(p, "[name=ProjectId]", str(khu))
    tb = bam(p, "form.form-page button[type=submit].btn-primary")
    for i, m in s.m.sql('SELECT "CanHoId","MaCanHo" FROM "CanHo" WHERE "MaCanHo" LIKE %s', ma + "-%"):
        s.d[m] = i
    return p, tb


@ca("TT-43-01", "Quản lý", "Khu mới, chưa có toà", "Thêm toà mã QA, 2 tầng, mỗi tầng 2 căn, 65 m²", "Có 2 tầng, 4 căn QA-01.01 đến QA-02.02")
def _(s, ma):
    p = s.mo("quan_ly", "/Admin/Projects/Create")
    dien(p, "[name=Name]", "Khu kiểm thử")
    dien(p, "[name=Address]", "Thành phố Hồ Chí Minh")
    bam(p, "form.form-page button[type=submit].btn-primary")
    s.d["khu"] = s.m.sql('SELECT max("KhuId") FROM "Khu"')[0][0]
    p, tb = tao_toa(s, "QA", s.d["khu"], 2, 2)
    s.d["toa"] = so_id(p)
    can = sorted(k for k in s.d if k.startswith("QA-"))
    s.chup(p, ma)
    return can == ["QA-01.01", "QA-01.02", "QA-02.01", "QA-02.02"] and all(c.split("-")[1] in p.content() for c in can), f"{tb} Căn: {', '.join(can)}"


@ca("TT-43-02", "Quản lý", "Đang ở form thêm toà", "Nhập ngày lập phí 40, phí trễ −5, số tầng 0; gửi từ trình duyệt rồi gửi thẳng lên máy chủ", "Trình duyệt chặn; máy chủ cũng từ chối, lỗi hiện dưới từng ô, không tạo toà")
def _(s, ma):
    p = s.mo("quan_ly", f"/Admin/Buildings/Create?projectId={s.d['khu']}")
    for k, v in dict(Code="SAI", FloorCount=0, DefaultBillingDay=40, DefaultLateFeePercent=-5).items():
        dien(p, f"[name={k}]", str(v))
    chan = bi_chan(p, "form.form-page button[type=submit].btn-primary")
    gui_bo_qua(p)
    o = {k: p.locator(f"[data-valmsg-for={k}]").inner_text() for k in ("FloorCount", "DefaultBillingDay", "DefaultLateFeePercent")}
    p.locator("[name=DefaultLateFeePercent]").scroll_into_view_if_needed()
    s.chup(p, ma)
    co = s.m.sql('SELECT count(*) FROM "ToaNha" WHERE "MaToaNha"=%s', "SAI")[0][0]
    return chan and all(o.values()) and co == 0, f"Trình duyệt chặn: {'có' if chan else 'không'}. Lỗi từ máy chủ: " + "; ".join(f"{k}: {v}" for k, v in o.items())


@ca("TT-43-03", "Quản lý", "Toà QA đã có căn QA-01.01", "Thêm căn trùng mã; thêm căn tầng 0, diện tích −5 (gửi thẳng lên máy chủ)", "Bị chặn với thông báo tương ứng")
def _(s, ma):
    p = s.mo("quan_ly", f"/Admin/Apartments/Create?buildingId={s.d['toa']}")
    for k, v in dict(UnitCode="QA-01.01", FloorNumber=1, Area=65, Bedrooms=2).items():
        dien(p, f"[name={k}]", str(v))
    bam(p, "form.form-page button[type=submit].btn-primary")
    trung = p.locator("[data-valmsg-for=UnitCode]").inner_text()
    s.chup(p, ma, "trung-ma")
    dien(p, "[name=UnitCode]", "QA-09.09")
    dien(p, "[name=FloorNumber]", "0")
    dien(p, "[name=Area]", "-5")
    gui_bo_qua(p)
    o = {k: p.locator(f"[data-valmsg-for={k}]").inner_text() for k in ("FloorNumber", "Area")}
    s.chup(p, ma, "tang-dien-tich")
    return "đã tồn tại" in trung and all(o.values()), f"Mã trùng: {trung} Tầng: {o['FloorNumber']} Diện tích: {o['Area']}"


def xoa_thang(s, p, url):
    s.mo("quan_ly", "/Admin/Projects/Create")  # trang có mã chống giả mạo
    tb = gui(p, s.m.goc, url.replace("Details", "Delete"))[1]
    p.goto(s.m.goc + url)
    return tb


@ca("TT-43-04", "Quản lý", "Khu có toà QA; toà QA có căn; căn A-12.05 có cư dân và hoá đơn", "Lần lượt xoá khu, xoá toà, xoá căn A-12.05", "Cả ba lần bị chặn, dữ liệu còn nguyên")
def _(s, ma):
    kq = []
    for ten, url, nut in [("khu", f"/Admin/Projects/Details/{s.d['khu']}", "form[action*='/Delete'] button"),
                          ("toa", f"/Admin/Buildings/Edit/{s.d['toa']}", "button[form=delete-building]"),
                          ("can", "/Admin/Apartments/Details/%d" % s.m.sql('SELECT "CanHoId" FROM "CanHo" WHERE "MaCanHo"=%s', "A-12.05")[0][0], "form[action*='/Delete/'] button")]:
        p = s.mo("quan_ly", url)
        # Khu còn toà thì trang không hiện nút xoá: gửi thẳng lệnh xoá lên máy chủ.
        co_nut = p.locator(nut).count() > 0
        kq.append(bam(p, nut) if co_nut else "Không có nút xoá; gửi thẳng: " + xoa_thang(s, p, url))
        s.chup(p, ma, ten)
    return len(kq) == 3 and "Không thể xoá khu" in kq[0] and "chưa thể xoá" in kq[1] and "Không xoá được căn" in kq[2], " / ".join(kq)


@ca("TT-43-05", "Quản lý", "Căn QA-02.02 trống, chưa có hoá đơn", "Xoá căn; thêm lại cùng mã ở tầng khác; thêm lại đúng tầng cũ rồi bấm khôi phục",
    "Căn được xoá mềm; mã vẫn giữ nên không tạo căn mới được, chỉ khôi phục đúng căn cũ")
def _(s, ma):
    cu = s.d["QA-02.02"]
    p = s.mo("quan_ly", f"/Admin/Apartments/Details/{cu}")
    xoa = bam(p, "form[action*='/Delete/'] button")
    mem = s.m.sql('SELECT "DaXoa" FROM "CanHo" WHERE "CanHoId"=%s', cu)[0][0]
    loi = []
    for tang in (1, 2):
        p = s.mo("quan_ly", f"/Admin/Apartments/Create?buildingId={s.d['toa']}")
        for k, v in dict(UnitCode="QA-02.02", FloorNumber=tang, Area=65, Bedrooms=2).items():
            dien(p, f"[name={k}]", str(v))
        bam(p, "form.form-page button[type=submit].btn-primary")
        loi.append(p.locator("[data-valmsg-for=UnitCode]").inner_text())
    s.chup(p, ma, "cung-ma")
    kp = bam(p, "form[action*='Restore'] button")
    s.chup(p, ma, "khoi-phuc")
    dong = s.m.sql('SELECT "CanHoId","DaXoa" FROM "CanHo" WHERE "MaCanHo"=%s', "QA-02.02")
    return mem and all("căn đã xoá" in x for x in loi) and dong == [(cu, False)], f"{xoa} Tầng khác: {loi[0]} Đúng tầng: {loi[1]} {kp} Vẫn là một căn, giữ mã số cũ."


def them_nguoi(s, can, ten, sdt):
    p = s.mo("quan_ly", f"/Admin/Apartments/Details/{can}")
    dien(p, "form[action*='AddResident'] [name=FullName]", ten)
    dien(p, "form[action*='AddResident'] [name=Phone]", sdt)
    return p, bam(p, "form[action*='AddResident'] button[type=submit]")


def dai_dien(p):
    return p.eval_on_selector_all(".person:has(.tag.primary) .who b", "e => e.map(x => x.textContent)")


@ca("TT-43-06", "Quản lý", "Căn QA-01.01 đang trống", "Thêm cư dân Nguyễn Văn Kiểm", "Người đầu tiên tự làm đại diện; căn hiển thị Đang ở")
def _(s, ma):
    p, tb = them_nguoi(s, s.d["QA-01.01"], "Nguyễn Văn Kiểm", "0900000001")
    s.chup(p, ma)
    return dai_dien(p) == ["Nguyễn Văn Kiểm"] and "Đang ở" in chu(p), f"{tb} Đại diện: {', '.join(dai_dien(p))}. Căn hiển thị Đang ở: {'có' if 'Đang ở' in chu(p) else 'không'}"


@ca("TT-43-07", "Quản lý", "Nguyễn Văn Kiểm đang ở căn QA-01.01", "Thêm người cùng họ tên, cùng số điện thoại", "Bị chặn, danh sách vẫn một người")
def _(s, ma):
    p, tb = them_nguoi(s, s.d["QA-01.01"], "Nguyễn Văn Kiểm", "0900000001")
    s.chup(p, ma)
    return "đã có trong danh sách" in tb and p.locator(".person").count() == 1, tb


@ca("TT-43-08", "Quản lý", "Căn QA-01.01 thêm người thứ hai Trần Thị Thử", "Chọn Trần Thị Thử làm đại diện", "Căn chỉ có một đại diện là người vừa chọn")
def _(s, ma):
    them_nguoi(s, s.d["QA-01.01"], "Trần Thị Thử", "0900000002")
    p = s.vai("quan_ly")
    tb = bam(p, "form[action*='SetPrimary'] button")
    s.chup(p, ma)
    return dai_dien(p) == ["Trần Thị Thử"], f"{tb} Số đại diện: {len(dai_dien(p))}"


@ca("TT-43-10", "Quản lý", "Căn QA-01.01 còn 2 người ở", "Đổi tình trạng căn sang Chưa bàn giao", "Bị chặn, yêu cầu ghi nhận chuyển đi trước")
def _(s, ma):
    p = s.mo("quan_ly", f"/Admin/Apartments/Details/{s.d['QA-01.01']}")
    o = hien(p, "form.quick-status-form select")  # mở thẻ trước: đổi thẻ cũng đổi địa chỉ, dễ bị nhầm là đã chuyển trang
    with p.expect_navigation():
        o.select_option(label="Chưa bàn giao")
    tb = thong_bao(p)
    s.chup(p, ma)
    return "cư dân đang ở" in tb and s.m.sql('SELECT "TinhTrangCanHo" FROM "CanHo" WHERE "CanHoId"=%s', s.d["QA-01.01"])[0][0] != 1, tb


@ca("TT-43-09", "Quản lý", "Căn QA-01.01 có 2 người, đại diện là Trần Thị Thử", "Ghi nhận chuyển đi lần lượt đại diện, người còn lại; gửi lại lệnh chuyển đi cũ", "Đại diện tự chuyển cho người còn ở; hết người thì căn Để trống; lần gửi lại không làm thay đổi dữ liệu")
def _(s, ma):
    p = s.mo("quan_ly", f"/Admin/Apartments/Details/{s.d['QA-01.01']}")
    n = p.locator(".person:has(.tag.primary) form[action*='MoveOut'] input[name=residentId]").get_attribute("value")
    a = bam(p, ".person:has(.tag.primary) form[action*='MoveOut'] button")
    s.chup(p, ma, "dai-dien-di")
    moi = dai_dien(p)
    b = bam(p, "form[action*='MoveOut'] button")
    s.chup(p, ma, "het-nguoi")
    ma_http, lai = gui(p, s.m.goc, "/Admin/Apartments/MoveOut", residentId=n)
    return moi == ["Nguyễn Văn Kiểm"] and "Để trống" in chu(p) and "đã chuyển đi" in lai, f"{a} {b} Căn Để trống: {'có' if 'Để trống' in chu(p) else 'không'}. Gửi lại (HTTP {ma_http}): {lai}"


# ───────────── Bảng 4.4: thu phí ─────────────
def tien(p, muc):
    return int(re.sub(r"\D", "", p.locator(f"dl.totals dt:text-is('{muc}') + dd").inner_text()) or 0)


def phat_sinh(s, can, gia, ten, han=None):
    p = s.mo("quan_ly", f"/Admin/Invoices/CreateOneOff?apartmentId={can}")
    dien(p, "[name=Title]", ten)
    dien(p, "[name=DueDate]", str(han or HOM_NAY + timedelta(7)))
    d = p.locator("tr.line-row").first
    d.locator("select").select_option(str(s.m.sql('SELECT "LoaiDichVuId" FROM "LoaiDichVu" WHERE "MaLoaiDichVu"=%s', "SC")[0][0]))
    d.locator(".qty").fill("1")
    d.locator(".price").fill(str(gia))
    return p


def tao_phat_sinh(s, can, gia, ten):
    bam(phat_sinh(s, can, gia, ten), "form.form-page button[type=submit].btn-primary")
    return s.m.sql('SELECT max("HoaDonId") FROM "HoaDon" WHERE "CanHoId"=%s', can)[0][0]


@ca("TT-44-01", "Quản lý", "Căn TP-01.01 65 m², phí quản lý 15.000 đ/m², đăng ký 1 xe máy 120.000 đ", "Bấm Lập hoá đơn tháng", "Hai dòng 975.000 + 120.000 = 1.095.000 đ; hạn = ngày lập + 7")
def _(s, ma):
    tao_toa(s, "TP", 1, 1, 6)
    for c in [k for k in s.d if k.startswith("TP-") and k != "TP-01.02"]:
        s.m.sql('UPDATE "CanHo" SET "TinhTrangCanHo"=0 WHERE "CanHoId"=%s', s.d[c])
    can = s.d["TP-01.01"]
    p = s.mo("quan_ly", f"/Admin/Apartments/Details/{can}")
    lua(p, "form[action*='AddCharge'] select", str(s.m.sql('SELECT "LoaiDichVuId" FROM "LoaiDichVu" WHERE "MaLoaiDichVu"=%s', "XEMAY")[0][0]))
    bam(p, "form[action*='AddCharge'] button")
    tb = bam(p, "form[action*='GenerateInvoice'] button")
    hd, han = s.m.sql('SELECT "HoaDonId","HanThanhToan" FROM "HoaDon" WHERE "CanHoId"=%s', can)[0]
    s.d["hd"] = hd
    p = s.mo("quan_ly", f"/Admin/Invoices/Details/{hd}")
    s.chup(p, ma)
    t = chu(p)
    return all(x in t for x in ("975.000", "120.000", "1.095.000")) and han == HOM_NAY + timedelta(7), f"{tb} Hạn {han:%d/%m/%Y}"


@ca("TT-44-02", "Quản lý", "TP-01.01 đã có hoá đơn tháng này", "Bấm Lập hoá đơn tháng lần nữa", "Bị chặn, vẫn một hoá đơn")
def _(s, ma):
    p = s.mo("quan_ly", f"/Admin/Apartments/Details/{s.d['TP-01.01']}")
    tb = bam(p, "form[action*='GenerateInvoice'] button")
    s.chup(p, ma)
    return "đã có hoá đơn tháng" in tb and s.m.sql('SELECT count(*) FROM "HoaDon" WHERE "CanHoId"=%s', s.d["TP-01.01"])[0][0] == 1, tb


@ca("TT-44-03", "Quản lý", "Căn TP-01.02 chưa bàn giao", "Bấm Lập hoá đơn tháng", "Bị chặn vì chưa bàn giao")
def _(s, ma):
    p = s.mo("quan_ly", f"/Admin/Apartments/Details/{s.d['TP-01.02']}")
    tb = bam(p, "form[action*='GenerateInvoice'] button")
    s.chup(p, ma)
    return "chưa bàn giao" in tb, tb


@ca("TT-44-05", "Quản lý", "Căn TP-01.04", "Lập hoá đơn phát sinh, hạn thanh toán 01/01/2020", "Bị chặn: hạn không được trước hôm nay")
def _(s, ma):
    p = phat_sinh(s, s.d["TP-01.04"], 200000, "Phí thử", date(2020, 1, 1))
    loi = gui_bo_qua(p)
    s.chup(p, ma)
    return any("trước hôm nay" in x for x in loi) and not s.m.sql('SELECT 1 FROM "HoaDon" WHERE "CanHoId"=%s', s.d["TP-01.04"]), "; ".join(dict.fromkeys(loi))


@ca("TT-44-07", "Quản lý", "Hoá đơn TP-01.01 còn nợ 1.095.000 đ", "Ghi nhận thanh toán 0 đ, rồi 1.095.001 đ", "Cả hai lần bị chặn, chưa ghi khoản nào")
def _(s, ma):
    kq = []
    for so in (0, 1095001):
        p = s.mo("quan_ly", f"/Admin/Invoices/Details/{s.d['hd']}")
        dien(p, "#pay-amount", str(so))
        p.locator("form[action*='RecordPayment']").evaluate("f => f.noValidate = true")
        kq.append(bam(p, "form[action*='RecordPayment'] button"))
        s.chup(p, ma, str(so))
    return all(kq) and s.m.sql('SELECT count(*) FROM "ThanhToan" WHERE "HoaDonId"=%s', s.d["hd"])[0][0] == 0, " / ".join(kq)


@ca("TT-44-08", "Quản lý", "Hoá đơn TP-01.01 còn nợ 1.095.000 đ", "Ghi nhận 500.000 đ, lăn chuột trong ô số tiền trước khi lưu; sau đó huỷ hoá đơn", "Số tiền không tự đổi; hoá đơn chuyển Trả một phần, còn 595.000 đ; huỷ bị chặn")
def _(s, ma):
    p = s.mo("quan_ly", f"/Admin/Invoices/Details/{s.d['hd']}")
    dien(p, "#pay-amount", "500000")
    p.locator("#pay-amount").click()
    for d in (100, -100, -100):      # lăn chuột trong ô đang nhập không được làm đổi số tiền
        p.mouse.wheel(0, d)
        p.wait_for_timeout(150)
    giu = p.locator("#pay-amount").input_value() == "500000"
    a = bam(p, "form[action*='RecordPayment'] button")
    s.chup(p, ma, "thu")
    con, mot = tien(p, "Còn lại"), "Trả một phần" in chu(p)
    b = bam(p, "form[action*='/Cancel'] button") if p.locator("form[action*='/Cancel'] button").count() else gui(p, s.m.goc, f"/Admin/Invoices/Cancel/{s.d['hd']}")[1]
    s.chup(p, ma, "huy")
    return giu and con == 595000 and mot and "hoàn tiền trước khi huỷ" in b, f"Lăn chuột, số tiền giữ nguyên: {'có' if giu else 'không'}. {a} Trả một phần: {'có' if mot else 'không'}, còn lại {vnd(con)}. Huỷ: {b}"


@ca("TT-44-06", "Quản lý", "Hoá đơn 1.095.000 đ, đã thu 500.000 đ", "Bỏ dòng gửi xe 120.000 đ; sau đó giảm số lượng để tổng còn 150.000 đ", "Tổng còn 975.000 đ; lần giảm dưới số đã thu bị chặn")
def _(s, ma):
    p = s.mo("quan_ly", f"/Admin/Invoices/EditItems/{s.d['hd']}")
    p.locator("tr.line-row", has=p.locator("option[selected]", has_text="xe máy")).locator("button.rm").click()
    a = bam(p, "form.form-page button[type=submit].btn-primary")
    p = s.mo("quan_ly", f"/Admin/Invoices/Details/{s.d['hd']}")
    t1 = tien(p, "Tổng cộng")
    s.chup(p, ma, "bo-dong")
    p = s.mo("quan_ly", f"/Admin/Invoices/EditItems/{s.d['hd']}")
    p.locator("tr.line-row .qty").first.fill("10")
    b = bam(p, "form.form-page button[type=submit].btn-primary")
    s.chup(p, ma, "duoi-da-thu")
    t2 = tien(s.mo("quan_ly", f"/Admin/Invoices/Details/{s.d['hd']}"), "Tổng cộng")
    return t1 == t2 == 975000 and "nhỏ hơn số đã thu" in b, f"{a} Tổng {vnd(t1)}. Lần hai: {b}"


def gui_ck(s, hd, so, ma_gd):
    p = s.mo("a1205", f"/Tenant/Invoices/Details/{hd}")
    dien(p, "#pay-amount", str(so))
    dien(p, "[name=TransactionRef]", ma_gd)
    p.locator("form[action*='SubmitPayment']").evaluate("f => f.noValidate = true")
    return p, bam(p, "form[action*='SubmitPayment'] button")


@ca("TT-44-09", "Người dùng (căn A-12.05)", "Hoá đơn phát sinh 2.000.000 đ của căn A-12.05", "Gửi xác nhận 0 đ; 2.000.001 đ; 1.000.000 đ (hợp lệ) rồi thêm 1.000.001 đ; gửi cho hoá đơn căn TP-01.01", "Số sai và tổng chờ duyệt vượt nợ bị chặn; hoá đơn căn khác trả 404")
def _(s, ma):
    can = s.m.sql('SELECT "CanHoId" FROM "CanHo" WHERE "MaCanHo"=%s', "A-12.05")[0][0]
    hd = s.d["hd_cd"] = tao_phat_sinh(s, can, 2000000, "Phí sửa chữa kiểm thử")
    kq = []
    for so in (0, 2000001, 1000000, 1000001):
        p, tb = gui_ck(s, hd, so, "FT-KT-001")
        kq.append(tb)
        s.chup(p, ma, str(so))
    http, _ = gui(p, s.m.goc, "/Tenant/Invoices/SubmitPayment", InvoiceId=s.d["hd"], Amount=1000, Method=1)
    n = s.m.sql('SELECT count(*) FROM "ThanhToan" WHERE "HoaDonId"=%s', hd)[0][0]
    return n == 1 and "Đã gửi" in kq[2] and "vượt quá" in kq[1] and "vượt quá" in kq[3] and http == 404, " / ".join(kq) + f" / Hoá đơn căn khác: HTTP {http}"


@ca("TT-44-10", "Quản lý", "Hai xác nhận chờ duyệt: 1.000.000 đ và 500.000 đ (sai mã giao dịch)", "Duyệt khoản đầu, từ chối khoản hai kèm lý do, gửi lại lệnh duyệt khoản đầu", "Còn nợ 1.000.000 đ; người dùng thấy lý do từ chối; duyệt lại bị chặn")
def _(s, ma):
    hd = s.d["hd_cd"]
    gui_ck(s, hd, 500000, "SAI-MA")
    tt = dict(s.m.sql('SELECT "SoTien"::int,"ThanhToanId" FROM "ThanhToan" WHERE "HoaDonId"=%s', hd))
    s.d["tt"] = tt[1000000]
    p = s.mo("quan_ly", f"/Admin/Invoices/Details/{hd}")
    a = bam(p, f"form[action*='ApprovePayment']:has(input[value='{tt[1000000]}']) button")
    s.chup(p, ma, "duyet")
    p.click(f"[data-toggle-target=rejectForm_{tt[500000]}]")
    dien(p, f"#rejectForm_{tt[500000]} [name=reason]", "Không tìm thấy mã giao dịch")
    b = bam(p, f"#rejectForm_{tt[500000]} button")
    s.chup(p, ma, "tu-choi")
    con = tien(p, "Còn lại")
    _, lai = gui(p, s.m.goc, "/Admin/Invoices/ApprovePayment", paymentId=tt[1000000])
    q = s.mo("a1205", f"/Tenant/Invoices/Details/{hd}")
    thay = "Không tìm thấy mã giao dịch" in chu(q)
    s.chup(q, ma, "nguoi-dung-xem")
    return con == 1000000 and thay and "Chỉ duyệt được" in lai, f"{a} {b} Còn lại {vnd(con)}. Người dùng thấy lý do: {'có' if thay else 'không'}. Duyệt lại: {lai}"


@ca("TT-44-11", "Quản lý", "Thanh toán 1.000.000 đ đã duyệt", "Hoàn 400.000 đ; thử hoàn 700.000 đ; hoàn nốt 600.000 đ", "Hai lần hoàn hợp lệ được ghi, lần vượt bị chặn; hoá đơn về nợ 2.000.000 đ")
def _(s, ma):
    nut = "form[action*='Refund'] button"
    p = s.mo("quan_ly", f"/Admin/Invoices/Details/{s.d['hd_cd']}")
    dien(p, "form[action*='Refund'] [name=amount]", "400000")
    a = bam(p, nut)
    p = s.mo("quan_ly", f"/Admin/Invoices/Details/{s.d['hd_cd']}")
    s.chup(p, ma, "hoan-1")
    _, qua = gui(p, s.m.goc, "/Admin/Payments/Refund", id=s.d["tt"], amount=700000)
    p = s.mo("quan_ly", f"/Admin/Invoices/Details/{s.d['hd_cd']}")
    b = bam(p, nut)
    p = s.mo("quan_ly", f"/Admin/Invoices/Details/{s.d['hd_cd']}")
    s.chup(p, ma, "hoan-2")
    con = tien(p, "Còn lại")
    return "400" in a and "600" in b and "không hợp lệ" in qua and con == 2000000, f"{a} Hoàn quá: {qua} {b} Còn lại {vnd(con)}"


@ca("TT-44-13", "Quản lý", "TP-01.03 chưa có hoá đơn, TP-01.01 đã có hoá đơn tháng; chỉ số nước tháng này của A-12.05 đã tính tiền", "Ghi chỉ số mới nhỏ hơn cũ; ghi đúng rồi ghi trùng căn, loại, kỳ; ghi cho kỳ đã lập hoá đơn; mở sửa chỉ số đã tính tiền", "Cả bốn trường hợp sai bị chặn")
def _(s, ma):
    nuoc = s.m.sql('SELECT "LoaiDichVuId" FROM "LoaiDichVu" WHERE "MaLoaiDichVu"=%s', "NUOC")[0][0]

    def ghi(can, cu, moi, ten):
        p = s.mo("quan_ly", f"/Admin/Utilities/CreateReading?apartmentId={can}&utilityTypeId={nuoc}")
        lua(p, "[name=ApartmentId]", str(can))
        lua(p, "[name=UtilityTypeId]", str(nuoc))
        dien(p, "#reading-period", f"{str(KY)[:4]}-{str(KY)[4:]}")
        p.wait_for_load_state("networkidle")  # trang tự điền chỉ số cũ theo kỳ trước
        for k, v in dict(PreviousReading=cu, CurrentReading=moi).items():
            dien(p, f"[name={k}]", str(v))
        tb = bam(p, "form.form-page button[type=submit].btn-primary")
        s.chup(p, ma, ten)
        return tb or "; ".join(dict.fromkeys(loi_o(p)))
    kq = [ghi(s.d["TP-01.03"], 100, 90, "nho-hon"), ghi(s.d["TP-01.03"], 100, 110, "dung"), ghi(s.d["TP-01.03"], 110, 120, "trung"),
          ghi(s.d["TP-01.01"], 10, 20, "da-lap-hoa-don")]
    cs = s.m.sql('SELECT "ChiSoDichVuId" FROM "ChiSoDichVu" x JOIN "CanHo" c USING ("CanHoId") WHERE "MaCanHo"=%s AND "Ky"=%s', "A-12.05", int(KY))[0][0]
    p = s.mo("quan_ly", f"/Admin/Utilities/EditReading/{cs}")
    kq.append(thong_bao(p))
    s.chup(p, ma, "da-tinh-tien")
    return ">=" in kq[0] and "Đã lưu" in kq[1] and "Đã có chỉ số" in kq[2] and kq[3] and "Đã lưu" not in kq[3] and "không thể sửa" in kq[4], " / ".join(kq)


def chuan_bi_khoi_dong_lai(s):
    """Hai hoá đơn phát sinh 1.000.000 đ, hạn được lùi bằng SQL vì không thể chờ 15 ngày thật."""
    for ten, ngay in (("tre14", 14), ("tre15", 15)):
        s.d[ten] = tao_phat_sinh(s, s.d["TP-01.05"], 1000000, f"Phí kiểm thử quá hạn {ngay} ngày")
        s.m.sql('UPDATE "HoaDon" SET "NgayLap"=%s, "HanThanhToan"=%s WHERE "HoaDonId"=%s', HOM_NAY - timedelta(ngay + 7), HOM_NAY - timedelta(ngay), s.d[ten])


@ca("TT-44-04", "Hệ thống; quản lý xem lại", "Toà TP lập phí ngày 1, tạo sau ngày lập phí; TP-01.01 đã có hoá đơn, TP-01.02 chưa bàn giao, bốn căn còn lại chưa có hoá đơn tháng", "Khởi động lại máy chủ sau ngày lập phí", "Lập bù đúng bốn căn thiếu, hạn = hôm nay + 7; căn đã có hoá đơn không bị lập lại")
def _(s, ma):
    dong = s.m.sql('''SELECT "MaCanHo", count(h."HoaDonId"), max("HanThanhToan") FROM "CanHo" c LEFT JOIN "HoaDon" h
        ON h."CanHoId"=c."CanHoId" AND "LoaiHoaDon"=0 AND "Ky"=%s WHERE "MaCanHo" LIKE 'TP-%%' GROUP BY 1 ORDER BY 1''', int(KY))
    p = s.mo("quan_ly", f"/Admin/Invoices?q=TP-01&month={KY}")
    s.chup(p, ma)
    dung = [n for _, n, _ in dong] == [1, 0, 1, 1, 1, 1] and all(h == HOM_NAY + timedelta(7) for c, n, h in dong if n)
    return dung, f"Sau khi khởi động lại, số hoá đơn tháng của từng căn (hạn {HOM_NAY + timedelta(7):%d/%m/%Y}): " + ", ".join(f"{c}: {n}" for c, n, _ in dong)


@ca("TT-44-12", "Hệ thống; quản lý xem lại", "Toà TP ân hạn 15 ngày, phí trễ 2%; hai hoá đơn 1.000.000 đ quá hạn 14 và 15 ngày (hạn được lùi bằng SQL)", "Khởi động lại máy chủ để chạy bước tính phí trễ", "Quá 14 ngày chưa tính phí; quá 15 ngày cộng đúng 20.000 đ")
def _(s, ma):
    phi = []
    for ten in ("tre14", "tre15"):
        p = s.mo("quan_ly", f"/Admin/Invoices/Details/{s.d[ten]}")
        s.chup(p, ma, ten)
        phi.append((int(s.m.sql('SELECT "PhiTreHan" FROM "HoaDon" WHERE "HoaDonId"=%s', s.d[ten])[0][0]), tien(p, "Còn lại")))
    n, tong = s.m.sql('SELECT count(*), sum("PhiTreHan") FROM "HoaDon" WHERE "PhiTreHan">0')[0]
    return phi == [(0, 1000000), (20000, 1020000)], f"14 ngày: phí {vnd(phi[0][0])}, còn nợ {vnd(phi[0][1])}; 15 ngày: phí {vnd(phi[1][0])}, còn nợ {vnd(phi[1][1])}. Cả dữ liệu mẫu có {n} hoá đơn mang phí trễ, tổng {vnd(tong)}"


# ───────────── Bảng 4.6: ngoại lệ của sự cố ─────────────
def bao(s, tieu_de, mo_ta, loai, muc=1, anh=None):
    p = s.mo("b0803", "/Tenant/Maintenance/Create")
    if anh:
        p.set_input_files("input[data-upload=maintenance]", anh)
        p.wait_for_selector("[data-upload-preview] img[src*='/uploads/']")
    dien(p, "[name=Title]", tieu_de)
    dien(p, "[name=Description]", mo_ta)
    lua(p, "[name=Category]", str(loai))
    lua(p, "[name=Priority]", str(muc))
    bam(p, "form button:has-text('Gửi yêu cầu')")
    yc = so_id(p)
    luc_gui = tt(s, yc)
    for _ in range(60):
        if not s.m.sql('SELECT "ChoPhanLoaiAi" FROM "YeuCauSuCo" WHERE "YeuCauSuCoId"=%s', yc)[0][0]:
            break
        time.sleep(0.5)
    time.sleep(1)
    return yc, luc_gui


TEN_TT = ["Mới gửi", "Đã tiếp nhận", "Đang xử lý", "Đã xử lý", "Đã đóng", "Từ chối", "Tạm dừng", "Đã huỷ"]


def tt(s, yc):
    return TEN_TT[s.m.sql('SELECT "TrangThaiYeuCau" FROM "YeuCauSuCo" WHERE "YeuCauSuCoId"=%s', yc)[0][0]]


def tho(s, yc):
    r = s.m.sql('SELECT "HoTen" FROM "YeuCauSuCo" y LEFT JOIN "NguoiDung" n ON n."NguoiDungId"=y."NguoiPhuTrachId" WHERE "YeuCauSuCoId"=%s', yc)[0][0]
    return r or "chưa giao"


@ca("TT-46-01", "Người dùng (căn B-08.03)", "Máy chủ AI không phản hồi", "Gửi yêu cầu loại Khác, mức Trung bình", "Yêu cầu được lưu ngay, giữ loại người dùng chọn; chưa giao thợ, chờ quản lý")
def _(s, ma):
    yc, luc = bao(s, "Tủ bếp bị lệch bản lề", "Cánh tủ bếp trên bị lệch bản lề, đóng không khít.", 99)
    s.d["khac"] = yc
    p = s.mo("quan_ly", f"/Admin/Maintenance/Details/{yc}")
    s.chup(p, ma)
    loai = s.m.sql('SELECT "LoaiSuCo" FROM "YeuCauSuCo" WHERE "YeuCauSuCoId"=%s', yc)[0][0]
    return tt(s, yc) == "Mới gửi" and tho(s, yc) == "chưa giao" and loai == 99, f"Lúc gửi: {luc}. Sau khi AI không phản hồi: {tt(s, yc)}, {tho(s, yc)}, loại giữ nguyên Khác"


@ca("TT-46-02", "Người dùng (căn B-08.03)", "Máy chủ AI không phản hồi", "Gửi yêu cầu loại Điện, mức Trung bình, kèm một ảnh", "Hệ thống vẫn tự giao thợ điện; ảnh vừa gửi mở được")
def _(s, ma):
    yc, _ = bao(s, "Đèn phòng khách không sáng", "Đèn trần phòng khách bật không sáng, đã thay bóng mới vẫn vậy.", 1,
                anh=s.m.web / "wwwroot" / "img" / "hero-2.jpg")
    s.d["dien"] = yc
    p = s.mo("b0803", f"/Tenant/Maintenance/Details/{yc}")
    s.chup(p, ma)
    ma_anh = p.request.get(s.m.goc + s.m.sql('SELECT "DuongDan" FROM "AnhYeuCau" WHERE "YeuCauSuCoId"=%s', yc)[0][0]).status
    return tt(s, yc) == "Đã tiếp nhận" and "Thợ điện" in tho(s, yc) and ma_anh == 200, f"{tt(s, yc)}, giao {tho(s, yc)}; mở ảnh vừa gửi: HTTP {ma_anh}"


@ca("TT-46-03", "Quản lý", "Yêu cầu của TT-46-01 đang Mới gửi", "Giao thợ nhôm kính, ghi chú", "Mới gửi → Đã tiếp nhận; lịch sử ghi người giao và ghi chú")
def _(s, ma):
    p = s.mo("quan_ly", f"/Admin/Maintenance/Details/{s.d['khac']}")
    n = s.m.sql('SELECT "NguoiDungId" FROM "NguoiDung" WHERE "Email"=%s', "tho.nhomkinh@luxehaven.vn")[0][0]
    lua(p, "[name=AssignedToId]", n)
    dien(p, "form[action*='Assign'] [name=Note]", "Mang theo bản lề thay thế")
    tb = bam(p, "form[action*='Assign'] button")
    s.chup(p, ma)
    ls = "Mới gửi → Đã tiếp nhận" in chu(p) and "Mang theo bản lề thay thế" in chu(p) and "Trần Thị Mai" in chu(p)
    return ls and tt(s, s.d["khac"]) == "Đã tiếp nhận", f"{tb} Lịch sử có người giao và ghi chú: {'có' if ls else 'không'}"


@ca("TT-46-04", "Quản lý", "Yêu cầu loại Khác, mức Trung bình", "Đổi loại sang Kết cấu, giữ mức ưu tiên", "Lưu loại mới, hạn xử lý giữ nguyên")
def _(s, ma):
    q = 'SELECT "LoaiSuCo","HanXuLy" FROM "YeuCauSuCo" WHERE "YeuCauSuCoId"=%s'
    truoc = s.m.sql(q, s.d["khac"])[0]
    p = s.mo("quan_ly", f"/Admin/Maintenance/Details/{s.d['khac']}")
    lua(p, "form[action*='Reclassify'] [name=category]", "3")
    tb = bam(p, "form[action*='Reclassify'] button")
    s.chup(p, ma)
    sau = s.m.sql(q, s.d["khac"])[0]
    return truoc[0] == 99 and sau[0] == 3 and truoc[1] == sau[1], f"{tb} Hạn trước và sau: {'như nhau' if truoc[1] == sau[1] else 'khác nhau'}"


@ca("TT-46-05", "Thợ điện", "Yêu cầu của TT-46-02, mức Trung bình", "Bắt đầu; tạm dừng bỏ trống lý do (trên trình duyệt và gửi thẳng); tạm dừng có lý do; tiếp tục", "Thiếu lý do bị chặn; Đang xử lý → Tạm dừng → Đang xử lý")
def _(s, ma):
    yc = s.d["dien"]
    p = s.mo("tho_dien", f"/Staff/Jobs/Details/{yc}")
    bam(p, "button:has-text('Bắt đầu xử lý')")
    chan = bi_chan(p, "button:has-text('Tạm dừng')")
    _, loi = gui(p, s.m.goc, "/Staff/Jobs/ChangeStatus", id=yc, status=6, note="")
    p = s.mo("tho_dien", f"/Staff/Jobs/Details/{yc}")
    a = tt(s, yc)
    dien(p, "form:has(button:has-text('Tạm dừng')) input[name=note]", "Chờ vật tư: bộ nguồn đèn")
    bam(p, "button:has-text('Tạm dừng')")
    s.chup(p, ma, "tam-dung")
    b = tt(s, yc)
    bam(p, "button:has-text('Tiếp tục xử lý')")
    s.chup(p, ma, "tiep-tuc")
    return chan and "lý do" in loi and (a, b, tt(s, yc)) == ("Đang xử lý", "Tạm dừng", "Đang xử lý"), f"Trình duyệt chặn: {'có' if chan else 'không'}; máy chủ: {loi} {a} → {b} → {tt(s, yc)}"


@ca("TT-46-06", "Thợ điện", "Yêu cầu đang xử lý", "Gửi thẳng lệnh hoàn tất, bỏ trống kết quả", "Máy chủ từ chối, trạng thái giữ nguyên")
def _(s, ma):
    yc = s.d["dien"]
    p = s.mo("tho_dien", f"/Staff/Jobs/Details/{yc}")
    p.locator("form[action*='Resolve']").evaluate("f => f.noValidate = true")
    tb = bam(p, "form[action*='Resolve'] button[type=submit]")
    s.chup(p, ma)
    return "kết quả" in tb and tt(s, yc) == "Đang xử lý", f"{tb} Trạng thái: {tt(s, yc)}"


def hoan_tat(s, yc, kq):
    p = s.mo("tho_dien", f"/Staff/Jobs/Details/{yc}")
    dien(p, "[name=resolutionNote]", kq)
    bam(p, "form[action*='Resolve'] button[type=submit]")


@ca("TT-46-07", "Người dùng, thợ điện", "Thợ vừa báo hoàn tất", "Người dùng báo chưa khắc phục; thợ sửa lần hai; người dùng xác nhận, đánh giá 3/5", "Đã xử lý → Đang xử lý → Đã xử lý → Đã đóng, lưu 3/5")
def _(s, ma):
    yc = s.d["dien"]
    hoan_tat(s, yc, "Đã thay bộ nguồn đèn.")
    a = tt(s, yc)
    p = s.mo("b0803", f"/Tenant/Maintenance/Details/{yc}")
    dien(p, "label:has-text('Còn lỗi gì') input", "Đèn vẫn chập chờn.")
    bam(p, "button:has-text('Mở lại yêu cầu')")
    s.chup(p, ma, "mo-lai")
    b = tt(s, yc)
    hoan_tat(s, yc, "Siết lại đầu nối, đèn sáng ổn định.")
    c = tt(s, yc)
    p = s.mo("b0803", f"/Tenant/Maintenance/Details/{yc}")
    lua(p, "[name=rating]", "3")
    bam(p, "button:has-text('Xác nhận đã xong')")
    s.chup(p, ma, "dong")
    sao = s.m.sql('SELECT "DiemDanhGia" FROM "YeuCauSuCo" WHERE "YeuCauSuCoId"=%s', yc)[0][0]
    return [a, b, c, tt(s, yc), sao] == ["Đã xử lý", "Đang xử lý", "Đã xử lý", "Đã đóng", 3], f"{a} → {b} → {c} → {tt(s, yc)}, đánh giá {sao}/5"


@ca("TT-46-08", "Người dùng (căn B-08.03)", "Hai yêu cầu loại Điện: một chưa bắt đầu, một đang xử lý", "Huỷ yêu cầu đầu trên giao diện; gửi thẳng lệnh huỷ yêu cầu sau", "Yêu cầu đầu Đã huỷ; yêu cầu sau bị từ chối")
def _(s, ma):
    a, _ = bao(s, "Công tắc hành lang lỏng", "Công tắc đèn hành lang trong căn bị lỏng nắp.", 1)
    p = s.mo("b0803", f"/Tenant/Maintenance/Details/{a}")
    truoc = tt(s, a)
    bam(p, "button:has-text('Huỷ yêu cầu')")
    s.chup(p, ma, "huy")
    b, _ = bao(s, "Quạt hút không quay", "Quạt hút phòng tắm bật không quay.", 1)
    q = s.mo("tho_dien", f"/Staff/Jobs/Details/{b}")
    bam(q, "button:has-text('Bắt đầu xử lý')")
    p = s.mo("b0803", f"/Tenant/Maintenance/Details/{b}")
    _, loi = gui(p, s.m.goc, "/Tenant/Maintenance/ChangeStatus", id=b, status=7, note="Huỷ")
    s.chup(p, ma, "dang-xu-ly")
    s.d["dang"] = b
    return tt(s, a) == "Đã huỷ" and tt(s, b) == "Đang xử lý" and loi, f"{truoc} → {tt(s, a)}. Lần sau: {loi} Trạng thái: {tt(s, b)}"


@ca("TT-46-09", "Quản lý", "Yêu cầu loại Khác đang Mới gửi", "Từ chối bỏ trống lý do (trên trình duyệt và gửi thẳng); ghi lý do rồi xác nhận", "Thiếu lý do không gửi được; Mới gửi → Từ chối; người dùng thấy lý do")
def _(s, ma):
    yc, _ = bao(s, "Hỏi giờ mở cửa hồ bơi", "Cho tôi hỏi hồ bơi mở cửa tới mấy giờ.", 99, 0)
    p = s.mo("quan_ly", f"/Admin/Maintenance/Details/{yc}")
    nut = "form:has(input[name=status][value='5']) button"
    chan = bi_chan(p, nut)
    if p.locator("[data-ux-cancel]").count():
        chan = False
    _, loi = gui(p, s.m.goc, "/Admin/Maintenance/ChangeStatus", id=yc, status=5, note="")
    a = tt(s, yc)
    p = s.mo("quan_ly", f"/Admin/Maintenance/Details/{yc}")
    dien(p, "form:has(input[name=status][value='5']) input[name=note]", "Không phải sự cố, giờ hồ bơi có ở bảng tin")
    bam(p, nut)
    s.chup(p, ma, "tu-choi")
    q = s.mo("b0803", f"/Tenant/Maintenance/Details/{yc}")
    thay = "giờ hồ bơi có ở bảng tin" in chu(q)
    s.chup(q, ma, "nguoi-dung-xem")
    return chan and "lý do" in loi and (a, tt(s, yc)) == ("Mới gửi", "Từ chối") and thay, f"Trình duyệt chặn: {'có' if chan else 'không'}; máy chủ: {loi} {a} → {tt(s, yc)}. Người dùng thấy lý do: {'có' if thay else 'không'}"


@ca("TT-46-10", "Người dùng (căn A-15.01)", "Yêu cầu của căn B-08.03", "Mở trang chi tiết và gửi thẳng lệnh đóng yêu cầu", "Cả hai trả 404, trạng thái không đổi")
def _(s, ma):
    yc = s.d["dang"]
    p = s.vai("a1501")
    xem = p.goto(f"{s.m.goc}/Tenant/Maintenance/Details/{yc}").status
    s.chup(p, ma)
    s.mo("a1501", "/Tenant/Maintenance/Create")
    dong, _ = gui(p, s.m.goc, "/Tenant/Maintenance/ChangeStatus", id=yc, status=4)
    return (xem, dong) == (404, 404) and tt(s, yc) == "Đang xử lý", f"Xem: HTTP {xem}; đóng: HTTP {dong}; trạng thái vẫn {tt(s, yc)}"


# ───────────── Chạy ─────────────
def chay(may, anh, nhom, du_lieu=None, chuan_bi=None):
    with sync_playwright() as pw:
        bw = pw.chromium.launch()
        s = Phien(may, anh, bw)
        s.d.update(du_lieu or {})
        for ma in nhom:
            f, tt_ca = CA[ma]
            s.d.pop("anh", None)
            t0 = time.time()
            try:
                dat, kq = f(s, ma)
                ket = "Đạt" if dat else "Không đạt"
            except Exception as e:  # một ca hỏng không được làm mất kết quả các ca khác
                ket, kq = "Lỗi chạy", f"{type(e).__name__}: {str(e)[:400]}"
                for ten, p in s.trang.items():
                    p.screenshot(path=anh / f"loi-{ma}-{ten}.png")
            KQ[ma] = {**tt_ca, "ket_qua": re.sub(r"\s+", " ", kq).strip(), "ket_luan": ket, "anh": s.d.get("anh", []),
                      "luc": f"{datetime.now():%Y-%m-%d %H:%M:%S}", "giay": round(time.time() - t0, 1)}
            print(f"{ket:10} {ma}  {KQ[ma]['ket_qua'][:230]}", flush=True)
        if chuan_bi:
            chuan_bi(s)
        KQ.setdefault("_bw", bw.version)
        return s.d


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--web", required=True)
    a.add_argument("--ra", required=True)
    a.add_argument("--cong", default="5098")
    a = a.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    ra = Path(a.ra)
    anh = ra / "anh"
    shutil.rmtree(anh, ignore_errors=True)
    anh.mkdir(parents=True)
    may = May(a.web, a.cong)
    sau = ["TT-44-04", "TT-44-12"]
    nhom = [[m for m in CA if m.startswith(f"TT-{b}") and m not in sau] for b in (43, 44, 46)]
    t0 = time.time()
    try:
        may.bat()
        print(f"CSDL tạm {may.db}, máy chủ sẵn sàng sau {time.time() - t0:.0f} giây", flush=True)
        with ThreadPoolExecutor(3) as ex:
            viec = [ex.submit(chay, may, anh, n, None, chuan_bi_khoi_dong_lai if i == 1 else None) for i, n in enumerate(nhom)]
            d = [v.result() for v in viec]
        may.tat()
        may.bat()
        chay(may, anh, sau, d[1])
        moi_truong = {"phien_ban": ma_bam(SEED.parents[2]), "ngay": f"{HOM_NAY}", "he_dieu_hanh": platform.platform(),
                      "postgresql": may.sql("SHOW server_version")[0][0], "trinh_duyet": "Chromium " + KQ.pop("_bw"),
                      "migration": may.sql('SELECT max("MigrationId") FROM "__EFMigrationsHistory"')[0][0],
                      "ai": "Máy chủ AI không phản hồi (địa chỉ kiểm thử)", "thu": "Không gửi thư"}
    finally:
        may.tat()
        may.xoa()
    ds = [KQ[m] for m in sorted(KQ)]
    (ra / "ket_qua_trinh_duyet.json").write_text(json.dumps({"moi_truong": moi_truong, "ca": ds}, ensure_ascii=False, indent=1), encoding="utf-8")
    dat = sum(x["ket_luan"] == "Đạt" for x in ds)
    print(f"{dat}/{len(ds)} đạt, {time.time() - t0:.0f} giây")
    return 0 if dat == len(CA) else 1


if __name__ == "__main__":
    sys.exit(main())
