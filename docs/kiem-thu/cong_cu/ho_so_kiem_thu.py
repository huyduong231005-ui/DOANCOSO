"""Sinh HoSo_KiemThu.xlsx từ ba danh mục (ca_trinh_duyet.txt, ca_tu_dong.txt, loi_da_sua.txt) và kết quả vừa chạy.

Dùng: python ho_so_kiem_thu.py <thư mục minh chứng> <tệp .xlsx>
Thư mục minh chứng gồm ket_qua_postgresql.xml, ket_qua_bo_nho.xml (chay_kiem_thu.py) và
trinh-duyet/ket_qua_trinh_duyet.json (chay_ca_trinh_duyet.py). Có thêm tai.json (do_tai.py) thì ghi trang “Đo tải”.

Dừng nếu các kết quả khác phiên bản mã nguồn, có ca chạy mà thiếu trong danh mục hoặc ngược lại, hay một lỗi trỏ tới
ca không tồn tại. Ca chưa đạt vẫn được ghi đúng như kết quả.
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

O_DAY = Path(__file__).resolve().parent
LOAI = {"U": "Đơn vị", "D": "Dịch vụ và CSDL", "H": "HTTP, không qua trình duyệt", "S": "Ràng buộc, giao dịch PostgreSQL",
        "A": "Máy chủ AI giả lập", "O": "Mô hình AI thật"}
PHAN_HE = {"43": "Khu, toà, căn hộ và cư trú", "44": "Thu phí", "46": "Ngoại lệ của sự cố"}
Dong = list[str]


def doc(ten: str) -> list[tuple[Dong, Dong]]:
    """Đọc một danh mục, trả về (tiêu đề nhóm, các cột) của từng dòng."""
    nhom, kq = [""], []
    for d in (O_DAY / ten).read_text(encoding="utf-8").splitlines():
        if d.startswith("## "):
            nhom = [x.strip() for x in d[3:].split("|")]
        elif d and not d.startswith("# "):
            kq.append((nhom, [x.strip() for x in d.split("|")]))
    return kq


def doc_tu_dong(tep: Path) -> tuple[ET.Element, dict[str, list[ET.Element]]]:
    goc, ca = ET.parse(tep).getroot(), defaultdict(list)
    for c in goc:
        ca[".".join(c.get("ten").split("(")[0].split(".")[-2:])].append(c)
    return goc, ca


def ket_qua(ds: list[ET.Element]) -> str:
    dem = Counter({"Passed": "Đạt", "NotExecuted": "Bỏ qua"}.get(c.get("ket_qua"), "Không đạt") for c in ds)
    return "; ".join(k if len(ds) == 1 else f"{k} {v}/{len(ds)}" for k, v in dem.items())


def bang_tai(t: dict) -> list[Dong]:
    """Kết quả đo tải: mỗi mức người dùng, mỗi loại thao tác một dòng; sau đó là các phép soát dữ liệu."""
    bang = [["Người dùng cùng lúc", "Thao tác", "Số lượt", "Trung vị (ms)", "95% lượt xong trong (ms)", "Chậm nhất (ms)", "Lượt lỗi"]]
    for m in t["muc"]:
        bang += [[m["nguoi"], ten, x["so_lan"], x["trung_vi_ms"], x["p95_ms"], x["cham_nhat_ms"], len(x["loi"])] for ten, x in m["thao_tac"].items()]
        bang += [[m["nguoi"], "Duyệt trúng khoản người khác vừa duyệt (bị chặn)", m["duyet_bi_tu_choi_vi_nguoi_khac_vua_duyet"], "", "", "", ""]]
        bang += [[m["nguoi"], "Kết nối CSDL ứng dụng mở nhiều nhất cùng lúc", m["ket_noi_cao_nhat"], "", "", "", ""]]
    bang += [["Soát sau khi đo", ten, v, "", "", "", "Đúng" if v == 0 else "Sai"] for ten, v in t["soat_du_lieu"].items()]
    return bang + [["Máy đo", f"{t['may']}. {t['ghi_chu']}. Phiên bản {t['phien_ban']}, ngày {t['ngay']}.", "", "", "", "", ""]]


def trang(wb: openpyxl.Workbook, ten: str, bang: list[Dong], rong: list[int], loc: bool = True) -> None:
    ws = wb.create_sheet(ten)
    vien = Border(*[Side(style="thin", color="999999")] * 4)
    for i, dong in enumerate(bang, 1):
        ws.append(dong)
        for c in ws[i]:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.font = Font(name="Times New Roman", size=11, bold=i == 1)
            c.border = vien
    for c in ws[1]:
        c.fill = PatternFill("solid", fgColor="E7E6E6")
    for i, w in enumerate(rong, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
    if loc:
        ws.auto_filter.ref = ws.dimensions
    ws.page_setup.orientation, ws.page_setup.paperSize, ws.page_setup.fitToHeight = "landscape", 9, 0
    ws.sheet_properties.pageSetUpPr = openpyxl.worksheet.properties.PageSetupProperties(fitToPage=True)
    ws.print_title_rows = "1:1"


def main(minh_chung: Path, ra: Path) -> None:
    pg_goc, pg = doc_tu_dong(minh_chung / "ket_qua_postgresql.xml")
    bn_goc, bn = doc_tu_dong(minh_chung / "ket_qua_bo_nho.xml")
    web = json.loads((minh_chung / "trinh-duyet" / "ket_qua_trinh_duyet.json").read_text(encoding="utf-8"))
    mt, web_ca = web["moi_truong"], {c["ma"]: c for c in web["ca"]}
    ban = {pg_goc.get("phien_ban"), bn_goc.get("phien_ban"), mt["phien_ban"]}
    if len(ban) != 1:
        sys.exit(f"Kết quả của nhiều phiên bản mã nguồn: {ban}")
    ban = ban.pop()

    # Python ghi Windows 11 là "Windows-10-10.0.<bản dựng>".
    ban_win = re.match(r"Windows-10-10\.0\.(\d+)", mt["he_dieu_hanh"])
    he = f"Windows 11 (bản {ban_win[1]})" if ban_win and int(ban_win[1]) >= 22000 else mt["he_dieu_hanh"]

    danh_muc = {f"{n[0]}.{d[0]}": (n[1], d) for n, d in doc("ca_tu_dong.txt")}
    for thieu, chu in ((set(pg) ^ set(danh_muc), "danh mục và lượt PostgreSQL"), (set(bn) ^ set(danh_muc), "danh mục và lượt bộ nhớ")):
        if thieu:
            sys.exit(f"Lệch giữa {chu}: {sorted(thieu)}")
    goc33 = [d for _, d in doc("ca_trinh_duyet.txt")]
    if {d[0] for d in goc33} != set(web_ca):
        sys.exit("33 ca trình duyệt lệch với danh mục")

    # Trang ca tự động: mỗi hàm một dòng, ca có nhiều bộ dữ liệu ghi số bộ.
    ma, bang_td = {}, [["Mã", "Nhóm", "Loại kiểm thử", "Vai trò", "Điều kiện, dữ liệu và bước làm", "Kỳ vọng", "Số bộ dữ liệu",
                        "Trên PostgreSQL", "Trong bộ nhớ", "Tên trong mã nguồn"]]
    for i, (khoa, (nhom, d)) in enumerate(danh_muc.items(), 1):
        ma[d[0]] = (f"TD-{i:03d}", ket_qua(pg[khoa]))
        bang_td.append([f"TD-{i:03d}", nhom, LOAI[d[1]], d[2], d[3], d[4], len(pg[khoa]), ket_qua(pg[khoa]), ket_qua(bn[khoa]), khoa])

    bang_web = [["Mã", "Phân hệ", "Tình huống", "Vai trò", "Điều kiện, dữ liệu", "Bước làm", "Kỳ vọng", "Kết quả thực tế", "Kết luận",
                 "Ảnh", "Thời điểm", "Khác với kết quả ghi trong báo cáo"]]
    for m, tinh_huong, _, _, khac in goc33:
        c = web_ca[m]
        bang_web.append([m, PHAN_HE[m[3:5]], tinh_huong, c["vai_tro"], c["dieu_kien"], c["buoc"], c["ky_vong"], c["ket_qua"], c["ket_luan"],
                         "\n".join(c["anh"]), c["luc"], khac])

    def ca_chay_lai(ds: str) -> str:
        dong = []
        for t in filter(None, (x.strip() for x in ds.split(","))):
            m, k = (t, web_ca[t]["ket_luan"]) if t in web_ca else ma[t]
            dong.append(f"{m}: {k}")
        return "\n".join(dong) or "Không có"

    loi = doc("loi_da_sua.txt")
    bang_loi = [["Mã lỗi", "Đợt", "Ngày phát hiện", "Mức", "Phân hệ", "Hiện tượng", "Nguyên nhân", "Cách sửa", "Ngày sửa", "Ca chạy lại"]]
    bang_loi += [[d[0], n[0], n[1], d[1], d[2], d[3], d[4], d[5], n[2] if d[6] else "", ca_chay_lai(d[6])] for n, d in loi]
    cao = [d for _, d in loi if d[1] == "Cao"]
    bang_52 = [["Dòng ở Bảng 5.2", "Mã lỗi", "Phân hệ", "Hiện tượng", "Cách sửa", "Ca chạy lại"]]
    bang_52 += [[int(d[7]), d[0], d[2], d[3], d[5], ca_chay_lai(d[6])] for d in cao]

    muc = Counter(d[1] for n, d in loi if n[1] == "06/11/2026")
    dem_loai = Counter()
    for khoa, (_, d) in danh_muc.items():
        dem_loai[d[1]] += len(pg[khoa])
    dem_web = Counter(c["ket_luan"] for c in web_ca.values())
    tong = [["Nội dung", "Giá trị", "Ghi chú"],
            ["Phiên bản mã nguồn", ban, "Mã băm của hai dự án t và t.Tests, tính bằng dong_goi.py"],
            ["Ngày chạy", mt["ngay"], ""],
            ["Môi trường", f"{he}; .NET 10; PostgreSQL {mt['postgresql']}; {mt['trinh_duyet']}", f"Lược đồ CSDL: {mt['migration']}"],
            ["Dữ liệu", "Dữ liệu mẫu do ứng dụng tự tạo trên CSDL tạm, xoá sau khi chạy", "Không dùng dữ liệu của CSDL chính"],
            ["Ca trên trình duyệt", f"{len(web_ca)} ca: {dem_web['Đạt']} đạt", "Bảng 4.3 (10 ca), Bảng 4.4 (13 ca), Bảng 4.6 (10 ca)"],
            ["Ca tự động trên PostgreSQL", f"{len(pg_goc)} lượt của {len(danh_muc)} ca: {pg_goc.get('dat')} đạt, {pg_goc.get('bo_qua')} bỏ qua, "
             f"{pg_goc.get('truot')} không đạt", "Một ca có nhiều bộ dữ liệu được tính nhiều lượt"],
            ["Ca tự động trong bộ nhớ", f"{len(bn_goc)} lượt: {bn_goc.get('dat')} đạt, {bn_goc.get('bo_qua')} bỏ qua, {bn_goc.get('truot')} không đạt",
             "Bỏ qua các ca cần PostgreSQL hoặc cần mô hình AI thật. Ca bỏ qua có nhiều bộ dữ liệu chỉ tính một lượt. Đây là lần chạy lại cùng bộ ca, không cộng với dòng trên"]]
    tong += [[f"   {ten}", f"{dem_loai[k]} lượt", ""] for k, ten in LOAI.items()]
    tong += [["Số 157 trong bản báo cáo cũ", "157 lượt, đạt cả 157", "Phiên bản 85837c5 ngày 03/12/2026, chạy lại ngày 22/12 vẫn đạt 157/157; một lượt trong đó là ca gọi AI thật, khi ấy kết thúc sớm vì không có Ollama"],
             ["Số 189 trong bản báo cáo ngày 16/12", "189 lượt, đạt cả 189", "Lần chạy ngày 15/12/2026; phiên bản đưa lên kho ngày 16/12 có 192 lượt"],
             ["Lỗi ngày 06/11/2026", f"{muc['Cao']} mức cao, {muc['Trung bình']} mức trung bình, {muc['Thấp']} mức thấp, "
              f"{muc['Không phải lỗi']} phát hiện không phải lỗi", "Bảng 5.2 có 9 dòng, mỗi dòng một lỗi mức cao, mã C1 – C9"],
             ["Lỗi tìm thêm sau đó", f"{len(loi) - sum(muc.values())} lỗi", "Không phân mức, không tính vào Bảng 5.2"]]

    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    trang(wb, "Tổng hợp", tong, [36, 62, 70], loc=False)
    trang(wb, "Ca trên trình duyệt", bang_web, [10, 18, 22, 16, 30, 36, 36, 46, 9, 16, 12, 34])
    trang(wb, "Ca tự động", bang_td, [9, 24, 20, 16, 48, 48, 9, 13, 13, 50])
    trang(wb, "Lỗi và ca chạy lại", bang_loi, [9, 20, 13, 12, 14, 42, 38, 40, 13, 18])
    trang(wb, "Đối chiếu Bảng 5.2", bang_52, [12, 9, 14, 48, 48, 20], loc=False)
    tai = Path(tep_goc) / "tai.json"
    if tai.exists():
        t = json.loads(tai.read_text(encoding="utf-8"))
        if t["phien_ban"] != ban:
            sys.exit(f"tai.json đo trên phiên bản {t['phien_ban']}, khác {ban}")
        trang(wb, "Đo tải", bang_tai(t), [20, 52, 10, 14, 24, 16, 10], loc=False)
    wb.save(ra)
    for d in tong[5:]:
        print(" | ".join(d))
    print(f"{len(loi)} dòng lỗi, {len(cao)} mức cao ở {len({d[7] for d in cao})} dòng Bảng 5.2 → {ra}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
