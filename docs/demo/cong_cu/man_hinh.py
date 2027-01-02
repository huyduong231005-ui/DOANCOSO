"""Quay cửa sổ Chrome thật và thao tác theo nhịp người: chụp cửa sổ bằng PrintWindow, vẽ con trỏ Windows lên khung hình.

Không dùng chuột, bàn phím của máy nên vẫn làm việc khác được trong lúc quay. Chỉ chụp đúng cửa sổ do script mở.
"""
import ctypes as C
import json
import math
import multiprocessing as mp
import random
import subprocess
import time
from ctypes import wintypes as W
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import psutil

RONG, CAO, CAO_CUA_SO, KHUNG_GIAY = 1920, 1080, 1020, 30      # 60 điểm dưới cùng dành cho phụ đề
NEN_PHU_DE = (40, 30, 24, 255)      # BGRA
U, G = C.windll.user32, C.windll.gdi32
for ham, doi, tra in (
    (G.CreateCompatibleDC, [W.HDC], W.HDC), (G.SelectObject, [W.HDC, W.HGDIOBJ], W.HGDIOBJ), (G.DeleteObject, [W.HGDIOBJ], W.BOOL),
    (G.DeleteDC, [W.HDC], W.BOOL), (U.PrintWindow, [W.HWND, W.HDC, C.c_uint], W.BOOL),
    (G.CreateDIBSection, [W.HDC, C.c_void_p, C.c_uint, C.POINTER(C.c_void_p), W.HANDLE, W.DWORD], W.HBITMAP),
    (U.LoadImageW, [W.HINSTANCE, W.LPCWSTR, C.c_uint, C.c_int, C.c_int, C.c_uint], W.HANDLE),
    (U.DrawIconEx, [W.HDC, C.c_int, C.c_int, W.HICON, C.c_int, C.c_int, C.c_uint, W.HBRUSH, C.c_uint], W.BOOL),
    (U.GetIconInfo, [W.HICON, C.c_void_p], W.BOOL), (U.PostMessageW, [W.HWND, C.c_uint, W.WPARAM, W.LPARAM], W.BOOL),
    (U.SetWindowPos, [W.HWND, W.HWND, C.c_int, C.c_int, C.c_int, C.c_int, C.c_uint], W.BOOL),
):
    ham.argtypes, ham.restype = doi, tra


class _Dau(C.Structure):
    _fields_ = [("size", W.DWORD), ("w", W.LONG), ("h", W.LONG), ("planes", W.WORD), ("bits", W.WORD), ("nen", W.DWORD),
                ("co", W.DWORD), ("x", W.LONG), ("y", W.LONG), ("dung", W.DWORD), ("quan_trong", W.DWORD), ("mau", W.DWORD)]


class _Icon(C.Structure):
    _fields_ = [("la_icon", W.BOOL), ("x", W.DWORD), ("y", W.DWORD), ("mat_na", W.HBITMAP), ("mau", W.HBITMAP)]


class VungVe:
    """Ảnh BGRA trong bộ nhớ mà Windows vẽ vào được, đọc thẳng bằng numpy."""

    def __init__(self, w: int, h: int) -> None:
        self.w, self.h, tro = w, h, C.c_void_p()
        self.dc = G.CreateCompatibleDC(None)
        dau = _Dau(C.sizeof(_Dau), w, -h, 1, 32)
        self.bm = G.CreateDIBSection(self.dc, C.byref(dau), 0, C.byref(tro), None, 0)
        G.SelectObject(self.dc, self.bm)
        self.anh = np.ctypeslib.as_array((C.c_ubyte * (w * h * 4)).from_address(tro.value)).reshape(h, w, 4)

    def huy(self) -> None:
        G.DeleteDC(self.dc)
        G.DeleteObject(self.bm)


def cua_so(pid: int) -> list[tuple[int, int, int, int, int]]:
    """Các cửa sổ đang hiện của một tiến trình, từ trên xuống dưới: (hwnd, x, y, rộng, cao)."""
    ra = []

    @C.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)
    def xet(h: int, _: int) -> bool:
        p = W.DWORD()
        U.GetWindowThreadProcessId(h, C.byref(p))
        if p.value == pid and U.IsWindowVisible(h):
            r = W.RECT()
            U.GetWindowRect(h, C.byref(r))
            if r.right - r.left > 20 and r.bottom - r.top > 10:
                ra.append((h, r.left, r.top, r.right - r.left, r.bottom - r.top))
        return True

    U.EnumWindows(xet, 0)
    return ra


def con_tro(co: int = 40) -> list[tuple[np.ndarray, np.ndarray, int, int]]:
    """Ba con trỏ của Windows: mũi tên, bàn tay, chữ I. Mỗi con: màu, độ đục, điểm nóng."""
    ra = []
    tep = r"C:\Windows\Cursors\aero_arrow.cur", r"C:\Windows\Cursors\aero_link.cur", r"C:\Windows\Cursors\beam_r.cur"
    for i, t in enumerate(tep):
        h = U.LoadImageW(None, t, 2, co, co, 0x10)
        tt = _Icon()
        U.GetIconInfo(h, C.byref(tt))
        v = VungVe(co, co)
        v.anh[:] = 255
        U.DrawIconEx(v.dc, 0, 0, h, co, co, 0, None, 3)
        trang = v.anh[:, :, :3].astype(np.int16).copy()
        v.anh[:] = 0
        U.DrawIconEx(v.dc, 0, 0, h, co, co, 0, None, 3)
        den = v.anh[:, :, :3].astype(np.int16).copy()
        v.huy()
        duc = np.clip(255 - (trang - den).max(axis=2), 0, 255).astype(np.float32) / 255
        if i == 2:      # chữ I là con trỏ đảo màu: lấy phần khác nền trắng, tô đen
            duc, den = (trang.min(axis=2) < 128).astype(np.float32), np.zeros_like(den)
        ra.append((den.astype(np.float32), duc[:, :, None], tt.x, tt.y))
    return ra


def _chup(tt: dict, tep: str) -> None:
    """Tiến trình chụp: mỗi 1/30 giây ghép cửa sổ đang dùng, danh sách xổ xuống và con trỏ rồi đẩy vào ffmpeg."""
    C.windll.shcore.SetProcessDpiAwareness(2)
    C.windll.winmm.timeBeginPeriod(1)
    ff = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{RONG}x{CAO}",
                           "-r", str(KHUNG_GIAY), "-i", "-", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "12", "-pix_fmt", "yuv444p", tep],
                          stdin=subprocess.PIPE)
    hinh, khung = con_tro(), np.zeros((CAO, RONG, 4), np.uint8)
    khung[CAO_CUA_SO:] = NEN_PHU_DE
    vung: dict[tuple[int, int], VungVe] = {}
    bat_dau, n = time.perf_counter(), 0
    while not tt["dung"].value:
        for hwnd, x, y, w, h in reversed(cua_so(tt["pid"].value)):      # cửa sổ chính trước, danh sách xổ xuống đè lên sau
            v = vung.setdefault((w, h), None) or vung.update({(w, h): VungVe(w, h)}) or vung[(w, h)]
            if h < 45 or not U.PrintWindow(hwnd, v.dc, 2):      # bỏ ô địa chỉ nhỏ ở góc dưới: Windows trả về màu đen khi nó mờ dần
                continue
            x1, y1, x2, y2 = max(x, 0), max(y, 0), min(x + w, RONG), min(y + h, CAO_CUA_SO)
            if x2 <= x1 or y2 <= y1:
                continue
            phan = v.anh[y1 - y:y2 - y, x1 - x:x2 - x]
            if w * h < RONG * CAO // 2:      # danh sách xổ xuống mờ dần vào, mờ dần ra: màu đã nhân sẵn với độ đục
                hoi = 255 - phan[:, :, 3:].astype(np.uint16)
                khung[y1:y2, x1:x2, :3] = np.minimum(phan[:, :, :3] + khung[y1:y2, x1:x2, :3] * hoi // 255, 255).astype(np.uint8)
            else:
                khung[y1:y2, x1:x2] = phan
        mau, duc, nx, ny = hinh[tt["hinh"].value]
        x, y = int(tt["x"].value) - nx, int(tt["y"].value) - ny
        x1, y1, x2, y2 = max(x, 0), max(y, 0), min(x + duc.shape[1], RONG), min(y + duc.shape[0], CAO_CUA_SO)
        luu = None
        if x2 > x1 and y2 > y1:
            o = khung[y1:y2, x1:x2, :3]
            luu = o.copy()
            d = duc[y1 - y:y2 - y, x1 - x:x2 - x]
            o[:] = (o * (1 - d) + mau[y1 - y:y2 - y, x1 - x:x2 - x] * 1.0).clip(0, 255).astype(np.uint8)
        dl = memoryview(khung)
        den_luc = int((time.perf_counter() - bat_dau) * KHUNG_GIAY) + 1
        for _ in range(max(1, den_luc - n)):      # máy chậm thì lặp khung để hình luôn khớp giờ
            ff.stdin.write(dl)
            n += 1
        tt["khung"].value = n
        if luu is not None:
            khung[y1:y2, x1:x2, :3] = luu
        cho = bat_dau + n / KHUNG_GIAY - time.perf_counter()
        if cho > 0:
            time.sleep(cho)
    ff.stdin.close()
    ff.wait()


class MayQuay:
    """Điều khiển tiến trình chụp và giữ vị trí con trỏ chung cho mọi cửa sổ."""

    def __init__(self, tep: Path) -> None:
        self.tt = {"pid": mp.Value("i", 0), "x": mp.Value("d", 900), "y": mp.Value("d", 520), "hinh": mp.Value("i", 0),
                   "khung": mp.Value("i", 0), "dung": mp.Value("b", 0)}
        self.p = mp.Process(target=_chup, args=(self.tt, str(tep)), daemon=True)

    def bat(self) -> None:
        self.p.start()

    def giay(self) -> float:
        return self.tt["khung"].value / KHUNG_GIAY

    def tat(self) -> None:
        self.tt["dung"].value = 1
        self.p.join(60)


HINH_CON_TRO = """([x, y]) => { const e = document.elementFromPoint(x, y); if (!e) return 0;
  const c = getComputedStyle(e).cursor; if (c === 'pointer') return 1; if (c === 'text') return 2; if (c !== 'auto') return 0;
  if (e.matches('textarea, input:not([type=checkbox]):not([type=radio]):not([type=submit]):not([type=file])')) return 2;
  for (const n of e.childNodes) if (n.nodeType === 3 && n.data.trim()) { const r = document.createRange(); r.selectNodeContents(n);
    for (const q of r.getClientRects()) if (x >= q.left && x <= q.right && y >= q.top && y <= q.bottom) return 2; }
  return 0; }"""


class Tay:
    """Bàn tay của một vai trên một cửa sổ Chrome riêng: di chuột, cuộn, gõ phím."""

    def __init__(self, pw, may: MayQuay, ho_so: Path, ten: str, mau: int) -> None:
        self.may = may
        (ho_so / "Default").mkdir(parents=True, exist_ok=True)
        chu_de = {"color_scheme": 1, "color_scheme2": 1, "user_color": mau, "user_color2": mau, "color_variant2": 1}
        (ho_so / "Default" / "Preferences").write_text(json.dumps(
            {"profile": {"name": ten, "password_manager_enabled": False}, "credentials_enable_service": False,
             "browser": {"theme": chu_de, "has_seen_welcome_page": True, "enable_spellchecking": False}, "intl": {"selected_languages": "vi,en"},
             "translate": {"enabled": False}}), encoding="utf8")
        self.ctx = pw.chromium.launch_persistent_context(
            str(ho_so), channel="chrome", headless=False, no_viewport=True, chromium_sandbox=True,
            ignore_default_args=["--enable-automation"],
            args=["--start-maximized", "--lang=vi", "--no-first-run", "--disable-features=CalculateNativeWinOcclusion,Translate",
                  "--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding"])
        self.ctx.set_default_timeout(12000)
        self.p = self.ctx.pages[0]
        self.p.on("dialog", lambda d: d.accept())
        self.pid = next(q.pid for q in psutil.process_iter(["name", "cmdline"]) if q.info["name"] == "chrome.exe"
                        and any(ho_so.name in a for a in q.info["cmdline"] or []) and not any("--type=" in a for a in q.info["cmdline"]))
        self.ty_le = self.p.evaluate("devicePixelRatio")
        time.sleep(0.8)
        self.hwnd = max(cua_so(self.pid), key=lambda c: c[3] * c[4])[0]
        self.cao = self.p.evaluate("innerHeight")
        self.goc_y = CAO_CUA_SO - self.cao * self.ty_le      # phần trên là thẻ và thanh địa chỉ
        U.SetWindowPos(self.hwnd, 1, 0, 0, 0, 0, 0x13)      # xuống dưới cùng, không giành chỗ của người đang dùng máy

    def cho(self, giay: float) -> None:
        self.p.wait_for_timeout(max(0, giay) * 1000)

    def len_hinh(self) -> None:
        """Chuyển sang cửa sổ này, như Alt+Tab; con trỏ đứng nguyên chỗ cũ."""
        self.may.tt["pid"].value = self.pid

    # ---- chuột
    def di(self, x: float, y: float, nhanh: float = 1.0) -> None:
        """Đưa chuột tới (x, y) của trang theo đường hơi cong, nhanh ở giữa và chậm ở hai đầu."""
        t, goc = self.may.tt, self.goc_y
        x0, y0 = t["x"].value / self.ty_le, (t["y"].value - goc) / self.ty_le
        xa = math.hypot(x - x0, y - y0)
        if xa < 3:
            return
        lau = (0.22 + 0.13 * math.log2(1 + xa / 40)) / nhanh
        cong, lech = random.uniform(-0.07, 0.07) * xa, (-(y - y0) / xa, (x - x0) / xa)
        bat_dau = time.perf_counter()
        buoc = 0
        while True:
            s = min(1.0, (time.perf_counter() - bat_dau) / lau)
            m = s ** 3 * (10 - 15 * s + 6 * s * s)
            c = cong * math.sin(math.pi * m)
            px, py = x0 + (x - x0) * m + lech[0] * c, y0 + (y - y0) * m + lech[1] * c
            t["x"].value, t["y"].value = px * self.ty_le, goc + py * self.ty_le
            self.p.mouse.move(px, py)
            buoc += 1
            if buoc % 4 == 0 or s == 1:
                self._hinh(px, py)
            if s == 1:
                return
            self.p.wait_for_timeout(6)

    def _hinh(self, x: float, y: float) -> None:
        try:
            self.may.tt["hinh"].value = self.p.evaluate(HINH_CON_TRO, [x, y])
        except Exception:      # trang đang chuyển
            self.may.tt["hinh"].value = 0

    def thay(self, loc) -> dict:
        """Cuộn bánh xe tới khi thấy phần tử ở giữa màn hình, trả về khung của nó."""
        loc.wait_for(state="visible", timeout=15000)
        cao, truoc = self.cao, None
        for _ in range(40):
            b = loc.bounding_box()
            giua = b["y"] + b["height"] / 2
            if (0.14 * cao < giua < 0.80 * cao) or truoc == giua:
                break
            if self.may.tt["x"].value / self.ty_le < 270:      # chuột đang ở thanh bên thì đưa sang phần nội dung
                self.di(760 + random.uniform(-60, 60), 0.55 * cao)
            truoc = giua
            d = giua - 0.5 * cao
            self.p.mouse.wheel(0, math.copysign(min(100, abs(d)), d))
            self.cho(random.uniform(0.07, 0.11))
        else:
            return loc.bounding_box()
        self.cho(0.15)
        return loc.bounding_box()

    def tro(self, loc, dung: float = 0.6, vi_tri: float = 0.5) -> None:
        b = self.thay(loc)
        self.di(b["x"] + min(b["width"] * vi_tri, 260) + random.uniform(-4, 4), b["y"] + b["height"] * 0.55 + random.uniform(-2, 2))
        self.cho(dung)

    def nhan(self) -> None:
        self.p.mouse.down()
        self.cho(random.uniform(0.06, 0.09))
        self.p.mouse.up()

    def bam(self, loc, sau: float = 0.5, vi_tri: float = 0.5) -> None:
        self.tro(loc, random.uniform(0.12, 0.22), vi_tri)
        self.nhan()
        self.cho(0.12)
        try:
            self.p.wait_for_load_state("load", timeout=15000)
        except Exception:      # trang vừa chuyển hai lần liền
            pass
        self._hinh(self.may.tt["x"].value / self.ty_le, (self.may.tt["y"].value - self.goc_y) / self.ty_le)
        self.cho(sau)

    # ---- bàn phím
    def chu(self, chu: str, nhip: float = 0.05) -> None:
        for c in chu:
            self.p.keyboard.type(c)
            self.cho(nhip * random.uniform(0.55, 1.5) + (random.uniform(0.02, 0.10) if c in " ,." else 0))

    def go(self, loc, chu: str, nhip: float = 0.05, sau: float = 0.3) -> None:
        self.bam(loc, 0.12, 0.3)
        self.chu(chu, nhip)
        self.cho(sau)

    def chon(self, loc, nhan: str, sau: float = 0.4) -> None:
        """Mở danh sách xổ xuống rồi chọn một dòng; con trỏ đi theo dòng đang sáng."""
        muc = [x.strip() for x in loc.locator("option").all_inner_texts()]
        nay, toi = loc.evaluate("e => e.selectedIndex"), muc.index(nhan)
        self.bam(loc, 0.45, 0.6)
        ds = [c for c in cua_so(self.pid) if c[0] != self.hwnd and c[4] > 40]
        for i in range(nay, toi, 1 if toi > nay else -1):
            k = i + (1 if toi > nay else -1)
            if ds:
                _, x, y, w, h = ds[0]
                self._luot(x + w * 0.35, y + (k + 0.5) * h / len(muc))
            self.p.keyboard.press("ArrowDown" if toi > nay else "ArrowUp")
            self.cho(0.10)
        self.cho(0.25)
        self.p.keyboard.press("Enter")
        self.cho(sau)
        assert loc.evaluate("e => e.selectedIndex") == toi, f"không chọn được {nhan}"

    def _luot(self, x: float, y: float) -> None:
        """Di con trỏ trên danh sách xổ xuống (cửa sổ riêng của Windows, trang không nhận chuột ở đó)."""
        t = self.may.tt
        x0, y0, t["hinh"].value = t["x"].value, t["y"].value, 0
        for i in range(1, 9):
            m = i / 8
            m = m * m * (3 - 2 * m)
            t["x"].value, t["y"].value = x0 + (x - x0) * m, y0 + (y - y0) * m
            self.cho(0.016)

    def go_dia_chi(self, chu: str) -> None:
        """Gõ vào thanh địa chỉ bằng thông điệp bàn phím gửi riêng cho cửa sổ này."""
        t = self.may.tt
        self._luot(430, 79)
        t["hinh"].value = 2
        self.cho(0.5)      # Chrome vừa mở thì thanh địa chỉ đang được chọn sẵn, gõ là thay chữ cũ
        for c in chu:
            U.PostMessageW(self.hwnd, 0x0102, ord(c), 1)
            self.cho(random.uniform(0.05, 0.12))
        self.cho(0.3)
        U.PostMessageW(self.hwnd, 0x0100, 13, 1)
        U.PostMessageW(self.hwnd, 0x0101, 13, 1)
