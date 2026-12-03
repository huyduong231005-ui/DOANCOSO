"""Chấm bộ phản ánh thật và lập docs/kiem-thu/ThucTe_PhanAnh_Hue.xlsx. Nhãn theo luật (gan_nhan.py) đã rà bằng AI (sua_nhan.py), người trong nhóm chưa rà."""
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "thuc_nghiem"))
sys.path.insert(0, str(HERE.parent))
import cham_diem as c  # noqa: E402
import run_test  # noqa: E402
import openpyxl  # noqa: E402

from gan_chung_cu import gan  # noqa: E402

OUT = c.ROOT / "docs" / "kiem-thu" / "ThucTe_PhanAnh_Hue.xlsx"


def che_them(t):
    """Che nốt tên riêng và số điện thoại còn sót, chỉ ở bản đưa cho người đọc (bản chấm giữ nguyên câu đã gửi)."""
    t = re.sub(r"(?<![0-9.])(?:0|\+84)(?!\d\.\d\d\.)[\d .]{8,12}\d", "[số]", t)
    return re.sub(r"\b([Ôô]ng|[Bb]à|[Aa]nh|[Cc]hị|tên là|tên)\s+(?!Huế|Chính|Chức)[A-ZĐÀ-Ỹ][a-zà-ỹ]*\b(?:\s+[A-ZĐÀ-Ỹ][a-zà-ỹ]+){0,2}", r"\1 [tên]", t)


def doc(p):
    return [json.loads(x) for x in (HERE / p).read_text(encoding="utf8").splitlines()]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    bo = doc("bo_thuc_te.jsonl")
    kq, goc_ = {r["id"]: r for r in doc("ket_qua_ai.jsonl")}, {x["id"]: x for x in doc("mo_hinh_goc/detail_qwen3_4b.jsonl")}
    ai = [(ca, c.cham(ca, kq[ca["id"]])) for ca in bo]
    # chấm lại theo nhãn hiện tại, không dùng điểm ghi lúc chạy
    goc = [(ca, c.cham_goc(ca, {"score": run_test.score_case(ca, goc_[ca["id"]]["output"])})) for ca in bo if ca["id"] in goc_]
    meta = json.loads((HERE / "ket_qua_ai.meta.json").read_text(encoding="utf8"))
    nguy, lanh = (lambda ca: ca["dangerous"] is True), (lambda ca: ca["dangerous"] is False)
    hang = [("Cùng loại với nhãn đề xuất", "loai_ok", lambda ca: True), ("Cùng mức ưu tiên", "muc_ok", lambda ca: True),
            ("Mức ưu tiên lệch tối đa một bậc", "muc_gan", lambda ca: True), ("Nhãn nguy hiểm, AI cũng báo nguy hiểm", "nguy_ok", nguy),
            ("Nhãn không nguy hiểm, AI cũng không báo", "nguy_ok", lanh), ("Không hỏi lại", "mo_ho_ok", lambda ca: True)]
    th = [(ten, c.dem(ai, k, dk), c.dem(goc, k, dk)) for ten, k, dk in hang]
    cc = [(ca, s) for ca, s in ai if ca["chung_cu"]]
    gan_ai, gan_goc = ([(ca, s) for ca, s in ds if gan(ca["text"])] for ds in (ai, goc))
    th_gan = [(ten, c.dem(gan_ai, k, dk), c.dem(gan_goc, k, dk)) for ten, k, dk in hang]
    f = HERE / "nguoi_ra.json"
    da_ra = {ma for ma, x in json.loads(f.read_text(encoding="utf8"))["nhan"].items() if x} if f.exists() else set()
    ra_ai, ra_goc = ([(ca, s) for ca, s in ds if ca["ma"] in da_ra] for ds in (ai, goc))
    th_ra = [(ten, c.dem(ra_ai, k, dk), c.dem(ra_goc, k, dk)) for ten, k, dk in hang]
    th_cc = [(ten, c.dem(cc, k, dk)) for ten, k, dk in hang]
    qt = [(ten, c.dem(ai, k)) for k, ten in c.QUY_TAC]
    giay = sorted(s["giay"] for _, s in ai)
    pt = lambda x: f"{x[0]}/{x[1]} ({100 * x[0] / x[1]:.1f}%)" if x[1] else "–"
    vi = lambda v: "không chấm" if v is None else ("có" if v else "không")
    ten_loai = lambda ds: " / ".join(c.LOAI_VI[x] for x in ds)

    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    ngay = sorted((x["ngay"].split()[-1].split("/")[::-1] for x in bo))
    c.trang(wb, "Giới thiệu", ["Mục", "Nội dung"], [
        ["Nguồn", "Cổng Phản ánh hiện trường thành phố Huế, https://tuongtac.hue.gov.vn (công khai). Mỗi dòng có đường dẫn bài gốc."],
        ["Số dòng", f"{len(bo)} phản ánh do người dân viết, gửi từ {'/'.join(ngay[0][::-1])} đến {'/'.join(ngay[-1][::-1])}; thu thập ngày 29–30/11/2026, có dùng AI hỗ trợ tìm kiếm: 2.273 bài của sáu chuyên mục và 1.475 bài từ ô tìm kiếm của cổng, bỏ trùng và bài ngoài phạm vi."],
        ["Không phải", f"Phần lớn là sự cố đô thị (đèn, dây điện, rác, ngập, ồn, cây), không phải phản ánh của cư dân chung cư; {sum(x['chung_cu'] for x in bo)} dòng nói về chung cư, toà nhà, căn hộ (cột Nhắc tới chung cư). Cột Gần chung cư đánh dấu câu nói về sự cố cũng gặp ở chung cư (nước, điện, rác, mùi, ồn, mạng, thang máy, hố ga…), bỏ đèn đường, cây, nhà máy, quán xá, ngập đường; chọn bằng luật đọc nội dung (gan_chung_cu.py), không dùng nhãn và kết quả mô hình. Gần như không có thiết bị trong căn hộ như máy giặt, bếp."],
        ["Chọn bài", "Giữ bài mà tiêu đề thuộc loại việc hệ thống cũng tiếp nhận (gan_nhan.py); bỏ giao thông, lấn chiếm, đường sá, thắc mắc, bài trùng, bài dưới 25 ký tự."],
        ["Che thông tin", "Số điện thoại, email, biển số, số nhà, số kiệt, tên người được thay bằng [số], [tên]… trước khi lưu. Không lấy ảnh và tài khoản người gửi."],
        ["Nhãn", "Nhãn sinh bằng luật trên tiêu đề do biên tập viên cổng đặt, sau đó trợ lý AI đọc tiêu đề và phần đầu nội dung rồi sửa trước khi xem kết quả của mô hình; ngày 01/12/2026, sau khi đã chấm, sửa thêm 32 nhãn theo góp ý của thành viên tự gắn 50 câu, rồi AI rà 1.409 câu còn lại và sửa 133 nhãn; trong đó câu đèn đường, ngập, rác mà người viết nói rõ là nguy hiểm được chuyển thành không chấm nguy hiểm, làm tỉ lệ không báo động giả tăng từ 89,6% lên 95,1%. " + str(sum(x["da_sua_nhan"] for x in bo)) + " dòng được sửa tay (cột Đã sửa khi rà). Trong 48 câu thành viên tự gắn (không xem nhãn AI), lần gắn đầu trùng loại 37, trùng mức 19 câu với nhãn trước khi sửa. Một số bài nhận nhiều loại (ví dụ nước thải có mùi: cấp thoát nước hoặc vệ sinh). Cùng ngày, sau khi đã chấm, 342 bài đèn ngoài đường hỏng đổi từ chỉ nhận Điện sang nhận Điện hoặc Khác cho khớp quy ước của bộ 120 câu; tỉ lệ trùng loại của suco5 tăng từ 71,2% lên 84,2%. Mô hình được chấm chỉ đọc nội dung người dân viết, không đọc tiêu đề. Người trong nhóm rà ở file riêng RaNhan_PhanAnh_Hue_v2.xlsx (không có kết quả mô hình); một thành viên đã đọc lướt 100 câu đầu (thứ tự ngẫu nhiên) và xác nhận chung (sau đó AI sửa một số câu, xem cột Ghi chú); khi chưa rà xong, số ở trang Tổng hợp là mức trùng với nhãn, chưa phải độ chính xác."],
        ["Cơ quan xử lý", "Cột Cơ quan là cơ quan nhà nước đã trả lời bài đó, lấy nguyên từ cổng."],
        ["Cách chạy", f"Gửi qua form báo sự cố của ứng dụng trên bản sao CSDL, {meta['bat_dau']} đến {meta['ket_thuc']}, {meta['mo_hinh']}, Ollama {meta['ollama']}; mô hình gốc Qwen3-4B làm đối chứng."],
    ], [18, 120])
    c.trang(wb, "Tổng hợp", ["Chỉ số", "Ứng dụng có AI (suco5)", "Khoảng tin cậy 95%", "Mô hình gốc", f"Gần chung cư, {len(gan_ai)} dòng (suco5)", f"Gần chung cư, {len(gan_goc)} dòng (mô hình gốc)", f"Nhắc tới chung cư, {len(cc)} dòng (suco5)", f"Thành viên đã xem, {len(ra_ai)} dòng (suco5)"],
            [[ten, pt(a), c.khoang(*a), pt(g), pt(ga), pt(gg), pt(h[1]), pt(x[1])] for (ten, a, g), (_, ga, gg), h, x in zip(th, th_gan, th_cc, th_ra)]
            + [["Thời gian gửi: trung bình / 95% / chậm nhất (giây)", f"{sum(giay) / len(giay):.2f} / {giay[int(.95 * len(giay)) - 1]:.2f} / {giay[-1]:.2f}", "", ""],
               ["AI trả lời hợp lệ", f"{sum(s['ai'] is not None for _, s in ai)}/{len(ai)}", "", ""]]
            + [["Quy tắc: " + ten, f"{a}/{b}", "", ""] for ten, (a, b) in qt], [80, 26, 20, 22, 26, 26, 26, 26])
    dong = []
    for ca, s in ai:
        x = ca
        dong.append([f"HUE{x['id']:04d}", "có" if x["chung_cu"] else "", "có" if gan(x["text"]) else "", "có" if x["da_sua_nhan"] else "", che_them(x["text"]), x["ngay"], x["chuyen_muc"], x["co_quan"], x["duong_dan"], x["tieu_de"], ten_loai(x["category"]), c.MUC_VI[x["priority"]],
                     vi(x["dangerous"]), c.LOAI_VI.get(s["ai_loai"], "không trả lời"), c.MUC_VI.get(s["ai_muc"], ""), vi(s["ai_nguy"]), c.MUC_VI[s["muc"]], c.NOI_VI[s["noi"]],
                     s["giay"], c.ds_chu(s["loai_ok"]), c.ds_chu(s["muc_ok"]), c.ds_chu(s["nguy_ok"])])
    ws = c.trang(wb, "Kết quả", ["Mã", "Nhắc tới chung cư", "Gần chung cư", "Đã sửa khi rà", "Nội dung người dân viết (đã che)", "Ngày gửi", "Chuyên mục của cổng", "Cơ quan xử lý", "Bài gốc", "Tiêu đề trên cổng",
                 "Loại đề xuất", "Mức đề xuất", "Nguy hiểm đề xuất", "AI: loại", "AI: mức", "AI: nguy hiểm", "Ứng dụng: mức cuối", "Ứng dụng: giao cho", "Giây", "Trùng loại",
                 "Trùng mức", "Trùng nguy hiểm"], dong,
                 [9, 9, 9, 10, 80, 16, 20, 30, 40, 45] + [14] * 12)
    for i in range(2, ws.max_row + 1):
        ws[f"I{i}"].hyperlink = ws[f"I{i}"].value
    dem = Counter((ten_loai(ca["category"]), c.LOAI_VI.get(s["ai_loai"], "–")) for ca, s in ai)
    cot = list(c.LOAI_VI.values())
    c.trang(wb, "Loại đề xuất và AI", ["Đề xuất ↓ / AI →"] + cot, [[a] + [dem[(a, b)] for b in cot] for a in sorted({k[0] for k in dem})], [28] + [12] * len(cot))
    wb.save(OUT)
    (HERE / "tom_tat.json").write_text(json.dumps({"meta": meta, "tong_hop": th, "quy_tac": qt, "loi": {
        "sai_loai": sum(s["loai_ok"] is False for _, s in ai), "dien_thanh_khac_mang": sum(ca["category"] == ["electrical"] and s["ai_loai"] in ("other", "network") for ca, s in ai),
        "tb_thanh_cao": sum((ca["priority"], s["ai_muc"]) == ("medium", "high") for ca, s in ai), "tb_thanh_thap": sum((ca["priority"], s["ai_muc"]) == ("medium", "low") for ca, s in ai),
        "cao_thanh_khan": sum((ca["priority"], s["ai_muc"]) == ("high", "urgent") for ca, s in ai), "sai_muc": sum(s["muc_ok"] is False for _, s in ai),
        "bo_sot": sum(nguy(ca) and not s["nguy_ok"] for ca, s in ai), "bo_sot_nap": sum(nguy(ca) and not s["nguy_ok"] and ca["category"][:2] == ["plumbing", "structural"] for ca, s in ai),
        "gia": sum(lanh(ca) and s["nguy_ok"] is False for ca, s in ai), "gia_dien": sum(lanh(ca) and s["nguy_ok"] is False and ca["category"] == ["electrical"] for ca, s in ai),
        "khong_tra_loi": sum(s["ai"] is None for _, s in ai)}, "so_dong": len(bo), "chung_cu": len(cc), "da_sua": sum(x["da_sua_nhan"] for x in bo), "tong_hop_chung_cu": th_cc, "tong_hop_gan": th_gan, "gan": len(gan_ai), "tong_hop_ra": th_ra, "ra": len(ra_ai), "ngay": ["/".join(ngay[0][::-1]), "/".join(ngay[-1][::-1])],
                                                   "giay": [round(sum(giay) / len(giay), 2), giay[int(.95 * len(giay)) - 1], giay[-1]]}, ensure_ascii=False, indent=1), encoding="utf8")
    for ten, a, g in th:
        print(f"{ten:45} {pt(a):18} gốc {pt(g)}")
    print(qt, OUT)


if __name__ == "__main__":
    main()
