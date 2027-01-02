"""Quay video demo liền một mạch trên cửa sổ Chrome thật, có lồng tiếng và phụ đề (bản nộp).

    python quay_may_that.py            # quay, đọc lời, ghép -> docs/demo/Demo_SuCo.mp4, .srt, KichBan_Demo_SuCo.md
    python quay_may_that.py --nhanh    # quay thử không lời, lưu docs/demo/_tam/tho.mkv

Ứng dụng phải đang chạy ở http://localhost:5073 trên một CSDL tạm mới nạp dữ liệu mẫu, không cấu hình gửi thư; Ollama có qwen3-suco7.
Biến môi trường Demo__Password đúng giá trị ứng dụng đang dùng. Mỗi vai mở một cửa sổ Chrome riêng, đổi cửa sổ như Alt+Tab.
"""
import ctypes
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

import quay_demo as qd
from man_hinh import CAO_CUA_SO, MayQuay, Tay

GOC, TAM, RA, FF = qd.GOC, qd.TAM, qd.RA, qd.FF
VAI = {"cu_dan": "Cư dân", "quan_ly": "Ban quản lý", "tho": "Thợ điện"}
MAU = {"cu_dan": -14983648, "quan_ly": -15108398, "tho": -4161256}      # màu viền Chrome của từng vai (ARGB)


def nut(t: Tay, chu: str):
    return t.p.locator(f"main button:visible:has-text('{chu}')").first


def muc(t: Tay, duong: str):
    return t.p.locator(f"aside a[href$='{duong}']:visible").first


def dang_nhap(t: Tay, vai: str) -> None:
    """Đăng nhập trước khi quay cho hai vai sau."""
    t.p.goto(GOC + "/Home/Login")
    t.p.fill("input[name=Email]", qd.TK[vai][0])
    t.p.fill("input[name=Password]", qd.TK[vai][1])
    t.p.click("button[type=submit]")
    t.p.wait_for_load_state("networkidle")


# ------------------------------------------------------------------ các cảnh
def c_dang_nhap(t: Tay, S: dict) -> None:
    t.cho(0.6)
    t.go_dia_chi("localhost:5073")
    t.p.wait_for_url(GOC + "/", timeout=6000)
    t.cho(2.6)
    t.bam(t.p.locator("header a:has-text('Đăng nhập'), nav a:has-text('Đăng nhập')").first, 0.5)
    t.go(t.p.locator("input[name=Email]"), qd.TK["cu_dan"][0], 0.055)
    t.go(t.p.locator("input[name=Password]"), qd.TK["cu_dan"][1], 0.07)
    t.p.keyboard.press("Enter")
    t.p.wait_for_url(re.compile("/tenant", re.I))
    t.cho(0.9)


def c_bao(t: Tay, S: dict) -> None:
    t.bam(t.p.locator("aside a[href*='/Maintenance/Create']").first, 0.6)
    t.go(t.p.locator("input[name=Title]"), "Ổ cắm bếp không có điện", 0.05)
    t.go(t.p.locator("textarea[name=Description]"), "Ổ cắm trong bếp không có điện, cắm ấm siêu tốc và nồi cơm đều không chạy, các ổ khác vẫn bình thường.", 0.034)
    S["noi"]()
    t.tro(t.p.locator("select[name=Category]"), 0.9)
    t.chon(t.p.locator("select[name=Priority]"), "Thấp", 0.4)
    t.bam(nut(t, "Gửi yêu cầu"), 0.2)
    t.p.wait_for_url("**/Details/*")
    S["yc"] = int(re.search(r"/Details/(\d+)", t.p.url).group(1))


def c_ket_qua(t: Tay, S: dict) -> None:
    t.p.wait_for_selector("text=Đã tiếp nhận", timeout=60000)
    t.cho(0.8)
    for nhan in ("Loại", "Phụ trách", "Dự kiến xong trước"):
        t.tro(t.p.get_by_text(nhan, exact=True).first, 1.0)


def c_quan_ly_xem(t: Tay, S: dict) -> None:
    t.bam(muc(t, "/Admin/Maintenance"), 0.9)
    t.bam(t.p.locator(f"tr[data-href$='/Maintenance/Details/{S['yc']}'] td").first, 0.9)
    t.bam(t.p.locator("nav[data-tabs] a:has-text('Phân loại AI')").first, 2.0)
    t.bam(t.p.locator("nav[data-tabs] a:has-text('Lịch sử')").first, 1.8)


def c_tho(t: Tay, S: dict) -> None:
    t.bam(muc(t, "/Staff/Jobs"), 0.6)
    t.bam(t.p.locator(f"main a[href$='/Jobs/Details/{S['yc']}']").first, 0.8)
    t.bam(nut(t, "Bắt đầu xử lý"), 0.8)
    S["noi"]()
    t.go(t.p.locator("textarea[name=resolutionNote]"), "Ổ cắm lỏng cực đấu dây. Đã thay ổ cắm mới, đấu lại dây, thử có điện.", 0.036)
    t.bam(nut(t, "Báo hoàn tất"), 1.0)


def c_thu_phi(t: Tay, S: dict) -> None:
    t.p.reload()
    t.cho(0.6)
    t.bam(t.p.locator("nav[data-tabs] a").first, 0.5)      # từ thẻ Lịch sử về thẻ xử lý
    if not t.p.locator("input[name=cost]").is_visible():
        t.bam(t.p.locator("summary:has-text('Thu phí sửa chữa')").first, 0.5)
    t.go(t.p.locator("input[name=cost]"), "350000", 0.09)
    t.bam(nut(t, "Lập hoá đơn cho căn"), 0.8)
    S["hd"] = re.search(r"HD-\d{6}-\d{4}", t.p.inner_text("main")).group(0)
    t.tro(t.p.get_by_text(S["hd"]).first, 1.2)


def c_nghiem_thu(t: Tay, S: dict) -> None:
    t.p.reload()
    t.cho(0.7)
    t.tro(t.p.get_by_text("Kết quả xử lý").first, 0.7)
    sao = t.p.locator("select[name=rating]")
    t.chon(sao, next(x for x in (o.strip() for o in sao.locator("option").all_inner_texts()) if x.startswith("5")), 0.3)
    t.go(t.p.locator("form:has(select[name=rating]) [name=note]").first, "Thợ đến nhanh, làm gọn gàng.", 0.045)
    t.bam(nut(t, "Xác nhận đã xong"), 1.0)
    S["noi"]()
    t.bam(muc(t, "/Tenant/Invoices"), 0.7)
    t.bam(t.p.locator(f"tr[data-href]:has-text('{S['hd']}') td").first, 0.8)
    t.tro(t.p.get_by_text("Lưu ảnh QR").first, 1.2)
    t.go(t.p.locator("input[name=TransactionRef]"), "FT27002512047", 0.07)
    t.bam(nut(t, "Gửi cho ban quản lý"), 1.0)


def c_duyet(t: Tay, S: dict) -> None:
    t.bam(muc(t, "/Admin/Invoices"), 0.6)
    t.bam(t.p.locator("main a[href$='/PendingPayments']").first, 0.8)
    hang = t.p.locator(f"tr:has-text('{S['hd']}')").first
    t.bam(hang.locator("button:has-text('Duyệt')").first, 0.7)
    xac_nhan = t.p.locator("dialog[open] button:has-text('Duyệt')")
    if xac_nhan.count():
        t.bam(xac_nhan.first, 0.8)
    t.tro(t.p.get_by_text("Đã thanh toán").first, 1.4)


def c_kpi(t: Tay, S: dict) -> None:
    t.bam(t.p.locator("aside a[href*='/Admin/Reports']:visible").first, 0.6)
    t.bam(t.p.locator("main a[href*='/Reports/Maintenance']").first, 0.7)
    o = t.p.locator("input[name=from]")
    t.bam(o, 0.2, 0.12)
    t.chu("10012026", 0.12)      # máy để kiểu tháng/ngày/năm: 01/10/2026
    t.bam(nut(t, "Xem"), 0.3)
    S["noi"]()
    for nhan in ("Xong đúng hạn", "Tiếp nhận đúng hạn", "Cư dân chấm"):
        t.tro(t.p.get_by_text(nhan, exact=False).first, 0.9)


def c_mo_ho(t: Tay, S: dict) -> None:
    t.bam(t.p.locator("aside a[href*='/Maintenance/Create']").first, 0.5)
    t.go(t.p.locator("input[name=Title]"), "Nhờ xem giúp", 0.045)
    t.go(t.p.locator("textarea[name=Description]"), "Nhà em bị hư rồi, nhờ ban quản lý xem giúp.", 0.036)
    t.bam(nut(t, "Gửi yêu cầu"), 0.4)
    o = t.p.locator("textarea[name=info], input[name=info]").first
    o.wait_for(state="visible", timeout=60000)
    S["noi"]()
    t.tro(t.p.get_by_text("Ban quản lý cần thêm thông tin").first, 1.3)
    t.go(o, "Vòi nước bồn rửa bát bị rỉ nước liên tục.", 0.038)
    t.bam(t.p.locator("form[action*='AddInfo'] button").first, 0.4)
    t.p.wait_for_selector("text=Đã tiếp nhận", timeout=60000)
    S["noi"]()
    t.cho(0.6)
    t.tro(t.p.get_by_text("Phụ trách", exact=True).first, 1.4)


def c_nguy_hiem(t: Tay, S: dict) -> None:
    t.bam(t.p.locator("aside a[href*='/Maintenance/Create']").first, 0.5)
    t.go(t.p.locator("input[name=Title]"), "Bếp có mùi gas", 0.045)
    t.go(t.p.locator("textarea[name=Description]"), "Bếp nhà em có mùi gas nồng nặc, em đã mở cửa sổ.", 0.036)
    t.bam(nut(t, "Gửi yêu cầu"), 0.3)
    S["noi"]()
    t.tro(t.p.get_by_text("Việc nên làm ngay").first, 2.0)


def c_ket(t: Tay, S: dict) -> None:
    t.bam(muc(t, "/Admin/Maintenance"), 1.0)
    t.tro(t.p.locator("main tr:has-text('Bếp có mùi gas') td").nth(2), 2.5)


# (vai, lời thoại, thao tác, mô tả cho kịch bản). Dấu | chia lời thành đoạn; đoạn sau đọc khi thao tác gọi S["noi"]().
CANH = [
    ("cu_dan", "Đây là hệ thống quản lý vận hành chung cư của nhóm 6. Video đi trọn một sự cố, từ lúc cư dân báo đến lúc thu phí. Đầu tiên, cư dân đăng nhập.",
     c_dang_nhap, "Mở Chrome, gõ localhost:5073, bấm Đăng nhập, nhập email và mật khẩu."),
    ("cu_dan", "Cư dân báo sự cố bằng lời của mình. Ở đây, ổ cắm trong bếp mất điện.|Không rõ thuộc loại nào thì cứ để là Khác. Cư dân chọn mức Thấp rồi gửi.",
     c_bao, "Bấm Báo sự cố mới, nhập tiêu đề và mô tả, để loại Khác, chọn mức Thấp, gửi."),
    ("cu_dan", "Yêu cầu được lưu ngay. Khoảng hai giây sau, AI chạy trên máy nội bộ xếp vào loại Điện, nâng mức lên Trung bình. Hệ thống chọn thợ điện phù hợp rồi giao việc, "
     "cư dân thấy luôn người phụ trách và hạn xử lý.", c_ket_qua, "Trang chi tiết tự cập nhật: loại Điện, thợ điện phụ trách, hạn xử lý."),
    ("quan_ly", "Bên Ban quản lý, yêu cầu mới nằm trong danh sách sự cố. Trang chi tiết giữ kết quả phân loại và lịch sử xử lý. "
     "Nếu AI sai, quản lý sửa loại hoặc giao cho thợ khác.", c_quan_ly_xem, "Quản lý mở Sự cố & bảo trì, mở yêu cầu vừa báo, xem phân loại và lịch sử."),
    ("tho", "Thợ điện mở việc được giao, bấm bắt đầu xử lý.|Sửa xong, thợ ghi nguyên nhân, cách xử lý rồi báo hoàn tất.",
     c_tho, "Thợ mở việc, bấm Bắt đầu xử lý, ghi kết quả, bấm Báo hoàn tất."),
    ("quan_ly", "Hư hỏng nằm trong căn hộ nên quản lý lập hoá đơn phí sửa chữa ba trăm năm mươi nghìn đồng, gắn với đúng yêu cầu này.",
     c_thu_phi, "Quản lý mở Thu phí sửa chữa, nhập 350.000, lập hoá đơn cho căn."),
    ("cu_dan", "Cư dân xem kết quả, chấm năm sao và xác nhận đã xong. Nếu chưa ổn thì báo lại để thợ làm tiếp.|Cư dân mở hoá đơn, "
     "chuyển khoản theo mã QR và gửi mã giao dịch.", c_nghiem_thu, "Cư dân chấm 5 sao, xác nhận đã xong; mở hoá đơn, nhập mã giao dịch, gửi cho Ban quản lý."),
    ("quan_ly", "Quản lý đối chiếu sao kê rồi duyệt, hoá đơn chuyển sang Đã thanh toán. Khoản nào không khớp thì từ chối và phải ghi lý do.",
     c_duyet, "Quản lý mở Hoá đơn & công nợ, thẻ Chờ duyệt, bấm Duyệt; hoá đơn chuyển sang Đã thanh toán."),
    ("quan_ly", "Báo cáo sự cố được tính từ lịch sử xử lý, chọn được theo ngày và theo toà.|Quản lý xem tỉ lệ xong đúng hạn, tiếp nhận đúng hạn và điểm cư dân chấm.",
     c_kpi, "Quản lý mở Báo cáo, thẻ Sự cố, chọn từ 01/10/2026, xem các chỉ số."),
    ("cu_dan", "Tình huống thứ hai, cư dân chỉ viết nhà em bị hư rồi.|Mô tả quá mơ hồ nên hệ thống hỏi lại. Cư dân bổ sung là vòi nước bị rỉ.|"
     "Hệ thống phân loại lại và giao cho thợ nước.", c_mo_ho,
     "Cư dân gửi mô tả mơ hồ, thấy câu hỏi lại, bổ sung thông tin; yêu cầu được giao thợ nước."),
    ("cu_dan", "Tình huống thứ ba, mô tả có mùi gas.|Luật an toàn nâng ngay lên Khẩn cấp, không chờ AI, báo Ban quản lý điều người và hiện việc cư dân nên làm.",
     c_nguy_hiem, "Cư dân báo mùi gas; yêu cầu thành Khẩn cấp, hiện hướng dẫn an toàn."),
    ("quan_ly", "Ban quản lý thấy ngay yêu cầu khẩn cấp này. AI chỉ hỗ trợ phân loại, quyết định cuối cùng vẫn thuộc về Ban quản lý. Cảm ơn thầy đã theo dõi.",
     c_ket, "Danh sách sự cố của quản lý, yêu cầu mùi gas ở mức Khẩn cấp."),
]


# ------------------------------------------------------------------ phụ đề, ghép
def cat_cau(loi: str, dai: int = 92) -> list[str]:
    """Cắt lời thành các dòng phụ đề một hàng, ưu tiên ngắt ở dấu câu."""
    ra = []
    for cau in re.split(r"(?<=[.:;?])\s+", loi):
        while len(cau) > dai:
            k = cau.rfind(", ", 30, dai) + 1 or cau.rfind(" ", 0, dai)      # không có dấu phẩy thì ngắt ở khoảng trắng
            ra.append(cau[:k].strip())
            cau = cau[k:].strip()
        ra.append(cau)
    return [c for c in ra if c]


def moc(giay: float, ass: bool = False) -> str:
    h, d = divmod(giay, 3600)
    m, s = divmod(d, 60)
    return f"{int(h)}:{int(m):02}:{s:05.2f}" if ass else f"{int(h):02}:{int(m):02}:{s:06.3f}".replace(".", ",")


def phu_de(doan: list[tuple[float, float, str, str]], het: float) -> tuple[str, str]:
    """doan: (bắt đầu, độ dài giọng đọc, vai, lời). Trả về (srt, ass)."""
    srt = []
    dau = (f"[Script Info]\nPlayResX: 1920\nPlayResY: 1080\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,Bold,Alignment,MarginL,MarginR,MarginV\n"
           f"Style: loi,Segoe UI,31,&H00FFFFFF,0,2,250,60,9\nStyle: vai,Segoe UI,27,&H0078C8F0,-1,1,26,0,12\n\n[Events]\nFormat: Layer,Start,End,Style,Text\n")
    ass = []
    for i, (bd, _, vai, _) in enumerate(doan):
        kt = doan[i + 1][0] if i + 1 < len(doan) else het
        ass.append(f"Dialogue: 0,{moc(0 if i == 0 else bd - 0.3, True)},{moc(kt - 0.3 if i + 1 < len(doan) else het, True)},vai,{VAI[vai]}")
    for bd, da, _, loi in doan:
        cau = cat_cau(loi)
        tong, a = sum(map(len, cau)), bd
        for c in cau:
            b = a + da * len(c) / tong
            srt.append(f"{len(srt) + 1}\n{moc(a)} --> {moc(b)}\n{c}\n")
            ass.append(f"Dialogue: 1,{moc(a, True)},{moc(b, True)},loi,{c}")
            a = b
    return "\n".join(srt), dau + "\n".join(ass) + "\n"


def ghep(tho: Path, doan: list, tieng: list[Path], het: float) -> None:
    srt, ass = phu_de(doan, het)
    (RA / "Demo_SuCo.srt").write_text(srt, encoding="utf8")
    (TAM / "pd.ass").write_text(ass, encoding="utf8")
    vao, loc = [], []
    for i, (w, d) in enumerate(zip(tieng, doan)):
        vao += ["-i", str(w)]
        loc.append(f"[{i + 1}:a]adelay={int(d[0] * 1000)}:all=1[a{i}]")
    tron = "".join(f"[a{i}]" for i in range(len(doan)))
    subprocess.run([FF, "-y", "-loglevel", "error", "-i", str(tho), *vao, "-filter_complex",
                    f"[0:v]subtitles=pd.ass[v];{';'.join(loc)};{tron}amix=inputs={len(doan)}:normalize=0,apad[a]",
                    "-map", "[v]", "-map", "[a]", "-t", f"{het:.2f}", "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-movflags", "+faststart", str(RA / "Demo_SuCo.mp4")], check=True, cwd=TAM)


def xuat_kich_ban(moc_canh: list[float], het: float) -> None:
    dong = ["# Kịch bản video demo hệ thống quản lý vận hành chung cư", "",
            "Quay liền một mạch trên trình duyệt Chrome, dữ liệu mẫu. Mỗi vai một cửa sổ. Tên tài khoản thử ghi ở README, mục Tài khoản thử.", "",
            "| # | Bắt đầu | Vai | Thao tác trên màn hình | Lời thoại |", "|---|---|---|---|---|"]
    for i, (bd, (vai, loi, _, mo_ta)) in enumerate(zip(moc_canh, CANH), 1):
        loi = loi.replace("|", " ")
        dong.append(f"| {i} | {int(bd // 60)}:{int(bd % 60):02} | {VAI[vai]} | {mo_ta} | {loi} |")
    (RA / "KichBan_Demo_SuCo.md").write_text("\n".join([*dong, "", f"Tổng: {int(het // 60)} phút {int(het % 60)} giây."]) + "\n", encoding="utf8")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
    nhanh = "--nhanh" in sys.argv
    tu = int(sys.argv[sys.argv.index("--tu") + 1]) if "--tu" in sys.argv else 1      # thử từ cảnh này (chỉ khi --nhanh)
    TAM.mkdir(exist_ok=True)
    giong = {} if nhanh else {(i, k): qd.doc_loi(f"mt{i:02}{k}", x) for i, c in enumerate(CANH) for k, x in enumerate(c[1].split("|"))}
    print("giọng đọc:", f"{sum(d for _, d in giong.values()):.0f} giây", flush=True)
    tieng, moc_canh = [], []
    tho = TAM / "tho.mkv"
    may, S, doan = MayQuay(tho), {}, []
    shutil.rmtree(TAM / "ho_so", ignore_errors=True)
    with sync_playwright() as pw:
        # Cư dân mở sau cùng: cửa sổ đang hoạt động mới nhận được chữ gõ vào thanh địa chỉ.
        tay = {v: Tay(pw, may, TAM / "ho_so" / v, VAI[v], MAU[v]) for v in ("quan_ly", "tho", "cu_dan")}
        for v in ("quan_ly", "tho") if tu == 1 else VAI:
            dang_nhap(tay[v], v)
        if tu > 1:
            S["yc"] = int(sys.argv[sys.argv.index("--yc") + 1])
            tay["cu_dan"].p.goto(f"{GOC}/Tenant/Maintenance/Details/{S['yc']}")
            tay["quan_ly"].p.goto(f"{GOC}/Admin/Maintenance/Details/{S['yc']}#lich-su")
        tay["cu_dan"].len_hinh()
        may.bat()
        while may.giay() < 0.5:
            time.sleep(0.05)
        try:
            for i, (vai, loi, lam, _) in enumerate(CANH):
                if i + 1 < tu:
                    continue
                t = tay[vai]
                t.len_hinh()
                cac_doan = loi.split("|")
                moc_canh.append(may.giay())

                def noi() -> None:
                    """Đọc đoạn lời kế tiếp của cảnh, sau khi đoạn trước đã hết."""
                    k = S["doan"]
                    if k and doan:
                        t.cho(doan[-1][0] + doan[-1][1] + 0.25 - may.giay())
                    wav, da = giong.get((i, k), (None, 0))
                    doan.append((may.giay() + (0.1 if k else 0.35), da, vai, cac_doan[k]))
                    tieng.append(wav)
                    S["doan"] = k + 1

                S |= {"noi": noi, "doan": 0}
                noi()
                lam(t, S)
                assert S["doan"] == len(cac_doan), f"cảnh {i + 1} còn lời chưa đọc"
                t.cho(doan[-1][0] + doan[-1][1] + 0.45 - may.giay())
                print(f"{i + 1:2} {vai:8} {moc_canh[-1]:6.1f} → {may.giay():6.1f}  {S.get('yc')} {S.get('hd', '')}", flush=True)
            tay["quan_ly"].cho(0.8)
        except Exception:
            t.p.screenshot(path=TAM / "loi.png")
            raise
        finally:
            may.tat()
            for t in tay.values():
                t.ctx.close()
    het = may.giay()
    if not nhanh:
        ghep(tho, doan, tieng, het)
        xuat_kich_ban(moc_canh, het)
    print("XONG", f"{het:.0f} giây", CAO_CUA_SO)


if __name__ == "__main__":
    main()
