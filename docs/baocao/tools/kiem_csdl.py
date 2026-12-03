"""Kiểm dữ liệu trong CSDL thật theo các quy tắc của báo cáo (chỉ SELECT, không sửa gì).
Mỗi dòng: tên phép kiểm và số dòng vi phạm (0 là đạt).

    python kiem_csdl.py
"""
import sys

from pgenv import psql

KIEM = {
    "Trạng thái yêu cầu = trạng thái của lần chuyển cuối (LichSuYeuCau)": '''
        select count(*) from "YeuCauBaoTri" y join lateral (select "TrangThaiMoi" from "LichSuYeuCau" l
          where l."YeuCauBaoTriId"=y."YeuCauBaoTriId" order by "ThoiDiem" desc, "LichSuYeuCauId" desc limit 1) c on true
        where not y."DaXoa" and c."TrangThaiMoi" <> y."TrangThaiYeuCau"''',
    "Yêu cầu không có dòng lịch sử nào": '''
        select count(*) from "YeuCauBaoTri" y where not y."DaXoa"
          and not exists (select 1 from "LichSuYeuCau" l where l."YeuCauBaoTriId"=y."YeuCauBaoTriId")''',
    "Yêu cầu vừa ở căn vừa ở khu vực chung, hoặc không ở đâu": '''
        select count(*) from "YeuCauBaoTri" where not "DaXoa" and (("CanHoId" is null) = ("ToaNhaId" is null))''',
    "Hoá đơn tháng: TienPhi khác tổng các dòng chi tiết": '''
        select count(*) from "HoaDon" h where not h."DaXoa" and exists (select 1 from "ChiTietHoaDon" c where c."HoaDonId"=h."HoaDonId")
          and h."TienPhi" <> (select sum("ThanhTien") from "ChiTietHoaDon" c where c."HoaDonId"=h."HoaDonId")''',
    "Hoá đơn: DaThu khác tiền thu thành công trừ tiền đã hoàn": '''
        select count(*) from "HoaDon" h where not h."DaXoa" and h."DaThu" <> coalesce((select sum(t."SoTien" - coalesce(t."SoTienHoanTra",0))
          from "ThanhToan" t where t."HoaDonId"=h."HoaDonId" and not t."DaXoa" and t."TrangThaiThanhToan" in (1,3,4)),0)''',
    "Hoá đơn: đã thu vượt tổng tiền": '''select count(*) from "HoaDon" where not "DaXoa" and "DaThu" > "TongTien"''',
    "Hoá đơn 'Đã thanh toán' mà còn nợ, hoặc hết nợ mà chưa 'Đã thanh toán'": '''
        select count(*) from "HoaDon" where not "DaXoa" and "TrangThaiHoaDon" not in (0,5,6)
          and (("TrangThaiHoaDon"=3) <> ("ConNo"=0))''',
    "Hoá đơn phí sửa chữa trỏ tới yêu cầu không tính phí cư dân": '''
        select count(*) from "HoaDon" h join "YeuCauBaoTri" y on y."YeuCauBaoTriId"=h."YeuCauBaoTriId"
          where not h."DaXoa" and not y."TinhPhiCuDan"''',
    "Chỉ số mới nhỏ hơn chỉ số cũ": '''select count(*) from "ChiSoDichVu" where not "DaXoa" and "ChiSoMoi" < "ChiSoCu"''',
    "Căn có hơn một người đại diện đang ở": '''
        select count(*) from (select "CanHoId" from "CuTru" where not "DaXoa" and "LaDaiDien" and "NgayChuyenDi" is null
          group by 1 having count(*) > 1) x''',
    "Người đang cư trú ở căn đã xoá": '''
        select count(*) from "CuTru" c join "CanHo" h on h."CanHoId"=c."CanHoId" where not c."DaXoa" and c."NgayChuyenDi" is null and h."DaXoa"''',
    "Cư trú đang hiệu lực của người dùng đã xoá": '''
        select count(*) from "CuTru" c join "NguoiDung" n on n."NguoiDungId"=c."NguoiDungId" where not c."DaXoa" and c."NgayChuyenDi" is null and n."DaXoa"''',
    "Tài khoản đã kích hoạt (có mật khẩu) mà không có vai trò (LB15)": '''
        select count(*) from "NguoiDung" n where not n."DaXoa" and n."MatKhauBam" is not null
          and not exists (select 1 from "NguoiDung_VaiTro" r where r."NguoiDungId"=n."NguoiDungId")''',
    "Yêu cầu giao cho người đã xoá": '''
        select count(*) from "YeuCauBaoTri" y join "NguoiDung" n on n."NguoiDungId"=y."NguoiPhuTrachId"
          where not y."DaXoa" and n."DaXoa" and y."TrangThaiYeuCau" in (1,2,6)''',
    "Điểm đánh giá ngoài 1–5 hoặc có mà yêu cầu chưa đóng": '''
        select count(*) from "YeuCauBaoTri" where not "DaXoa" and "DiemDanhGia" is not null
          and ("DiemDanhGia" not between 1 and 5 or "TrangThaiYeuCau" <> 4)''',
}
THONG_TIN = '''
select 'Yêu cầu theo trạng thái', string_agg(tt||': '||n, ', ' order by tt) from (select "TrangThaiYeuCau" tt, count(*) n from "YeuCauBaoTri" where not "DaXoa" group by 1) x;
select 'Yêu cầu thử AI (tiêu đề "Thử AI")', count(*) from "YeuCauBaoTri" where "TieuDe" like 'Thử AI%';
select 'Yêu cầu tạo hôm nay 03/12', count(*) from "YeuCauBaoTri" where "NgayBao"::date = date '2026-12-03';
select 'Dòng trong 4 bảng Identity phụ', (select count(*) from "NguoiDung_Claim")||'/'||(select count(*) from "NguoiDung_DangNhap")||'/'||(select count(*) from "NguoiDung_Token")||'/'||(select count(*) from "VaiTro_Claim");
select 'Số dòng: người dùng / căn / hoá đơn / thanh toán / nhật ký', (select count(*) from "NguoiDung")||' / '||(select count(*) from "CanHo")||' / '||(select count(*) from "HoaDon")||' / '||(select count(*) from "ThanhToan")||' / '||(select count(*) from "NhatKyHeThong");
'''


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sql = "\n".join(f"select {i}, ({q.strip()});" for i, q in enumerate(KIEM.values()))
    r = psql(sql, "-A", "-t", "-F", "|")
    assert r.returncode == 0, r.stderr
    ket = dict(x.split("|") for x in r.stdout.split())
    loi = 0
    for i, ten in enumerate(KIEM):
        n = int(ket[str(i)])
        loi += n > 0
        print(f"{'ĐẠT ' if n == 0 else 'LỖI '} {n:5}  {ten}")
    r = psql(THONG_TIN, "-A", "-t", "-F", " : ")
    print("\n" + r.stdout.strip())
    sys.exit(1 if loi else 0)


if __name__ == "__main__":
    main()
