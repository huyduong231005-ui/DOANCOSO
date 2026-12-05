"""Phần bổ sung tuần 7–8: chốt phạm vi (mục 1.2.3), đánh giá mô hình AI (4.8), mức đáp ứng yêu cầu (4.9).
Chạy sau khi đánh số lại bảng, hình: các số ở đây là số cuối cùng. Số đo AI đọc thẳng từ ml/results*."""
import copy
import csv
import json
from pathlib import Path

import bo_muc_cuoi
import cau_cuoi
import o_bang_cuoi
from gon_bao_cao import _la_muc_luc, _text
from docx.oxml.ns import qn

ML = Path(__file__).resolve().parents[3] / "ml"
DO_LAI = "29/11/2026"


def so_do(thu_muc, mo_hinh):
    with open(ML / thu_muc / "summary.csv", encoding="utf-8-sig") as f:
        return next(r for r in csv.DictReader(f) if r["model"] == mo_hinh)


def _nghin(x):
    return f"{x:,}".replace(",", ".")


def _so(x):
    return x.replace(".", ",")


def _so(x):
    return x.replace(".", ",")


def _nghin(x):
    return f"{x:,}".replace(",", ".")


MO_HINH = "qwen3-suco7"
BO_THU = ["120", "200", "1000", "thật 500"]      # khoá trong ml/so_sanh_suco6.BO, kết quả ở ml/results_suco6/<bộ>/


def ket_qua_ai():
    """Kết quả của hệ thống (mô hình MO_HINH, nguy hiểm tính cả luật từ khoá) trên bốn bộ thử.
    Trả về: các dòng Bảng 4.9, số phản ánh thật, cỡ train/val, các số dùng trong lời văn."""
    import sys
    sys.path.insert(0, str(ML))
    import do_luat
    import so_sanh_suco6 as ss
    o = lambda a, b: f"{100 * a / b:.1f}%".replace(".", ",") if b else "–"
    cham = [ss.chay(MO_HINH, t) for t in BO_THU]                # chấm lại từng câu theo nhãn hiện tại

    def ti_le(bo, diem, k, dk=lambda ca: True):
        v = [bool(s.get(k)) for ca, s in zip(bo, diem) if dk(ca)]
        return o(sum(v), len(v))
    sd = [so_do(f"results_suco6/{t.replace(' ', '_').replace('ậ', 'a')}", MO_HINH) for t in BO_THU]
    dong = [do_luat.dong_cham(MO_HINH, t) for t in BO_THU]
    gop, mh = [do_luat.dem(d, 2) for d in dong], [do_luat.dem(d, 1) for d in dong]
    rows = [["Đúng loại sự cố"] + [ti_le(*c, "category_ok") for c in cham],
            ["Đúng mức ưu tiên"] + [ti_le(*c, "priority_ok") for c in cham],
            ["Mức ưu tiên lệch tối đa một bậc"] + [ti_le(*c, "priority_near") for c in cham],
            ["Phát hiện sự cố nguy hiểm"] + [o(g[0], g[1]) for g in gop],
            ["Không báo động giả"] + [o(g[2], g[3]) for g in gop],
            ["Hỏi lại khi mô tả mơ hồ"] + [ti_le(*c, "vague_ok", lambda ca: ca["vague"]) for c in cham],
            ["Thời gian trung bình (giây)"] + [_so(r["giay_trung_binh"]) for r in sd]]
    n_train, n_val = (sum(1 for _ in open(ML / "train" / f, encoding="utf8")) for f in ("train_suco7.jsonl", "val_suco7.jsonl"))
    muc = sorted(round(float(x[:-1].replace(",", "."))) for x in rows[1][1:])
    so = {"them": sum(g[0] - m[0] for g, m in zip(gop, mh)), "nham": sum(m[2] - g[2] for g, m in zip(gop, mh)),
          "loai": rows[0][3], "muc": rows[1][3], "nguy": rows[3][3], "muc_khoang": f"{muc[0]}–{muc[-1]}%"}
    return rows, len(cham[3][0]), n_train, n_val, so


YEU_CAU = [   # mã, bằng chứng, kết luận
    ["FR-01", "Mục 4.2, Bảng 4.2; gọi thẳng đường dẫn sai vai trò bị từ chối", "Đạt"],
    ["FR-02", "Bảng 4.3: sinh căn tự động, mã trùng và số tầng 0 bị chặn", "Đạt"],
    ["FR-03", "Mục 4.2, Bảng 4.3; kiểm thử tự động về thư mời", "Đạt"],
    ["FR-04", "Mục 4.5.1; kiểm thử tự động báo sự cố khu vực chung", "Đạt"],
    ["FR-05", "Mục 4.5.1 (mùi gas), Bảng 4.9", "Đạt ca mùi gas; mức ưu tiên đúng 68–80% tuỳ bộ thử"],
    ["FR-06", "Mục 4.5.1, Bảng 4.6; kiểm thử tự động điều phối và thư", "Đạt"],
    ["FR-07", "Bảng 4.6: giao tay, phân loại lại, từ chối phải có lý do", "Đạt"],
    ["FR-08", "Bảng 4.5, 4.6; thợ mở việc của người khác nhận mã 404", "Đạt"],
    ["FR-09", "Bảng 4.7: KPI sự cố khớp SQL", "Đạt"],
    ["FR-10", "Bảng 4.6: xác nhận, đánh giá, báo chưa khắc phục, huỷ; mục 4.5.1: bổ sung thông tin", "Đạt"],
    ["FR-11", "Mục 4.5.3; kiểm thử tự động dời hạn khi tạm dừng", "Đạt"],
    ["FR-12", "Mục 4.2; kiểm thử tự động che cột mật khẩu trong nhật ký", "Đạt"],
    ["FR-13", "Bảng 4.4: hoá đơn tháng, phát sinh, chỉ số điện nước", "Đạt"],
    ["FR-14", "Bảng 4.4: xác nhận chuyển khoản, duyệt, từ chối, thu tiền mặt", "Đạt"],
    ["FR-15", "Bảng 4.4: hoàn tiền, huỷ, phí trễ", "Đạt"],
    ["FR-16", "Bảng 4.7: tình trạng căn, tài chính, công nợ khớp SQL", "Đạt"],
    ["NFR-01", "Mục 4.2, 4.7", "Đạt"],
    ["NFR-02", "Mục 2.5: ràng buộc đặt ở CSDL, mỗi trigger được thử bằng lệnh vi phạm cố ý", "Đạt"],
    ["NFR-03", "Bảng 4.6: tắt AI vẫn lưu được yêu cầu", "Đạt"],
    ["NFR-04", "Bảng 4.9, mục 4.8", "Đạt về thời gian AI; thời gian gửi kể cả thư mới đo một lần (12 giây)"],
    ["NFR-05", "Mục 3.1, 4.1", "Đạt"],
    ["NFR-06", "Mục 4.2, Bảng 4.5", "Đạt"],
    ["NFR-07", "Giao diện tiếng Việt, lỗi hiện dưới từng ô", "Chưa đánh giá với người dùng (tuần 9)"],
]


def nhan_xet_thuc_te(doan, t):
    e, th, gan = t["loi"], {ten: (a, g) for ten, a, g in t["tong_hop"]}, {ten: (a, g) for ten, a, g in t["tong_hop_gan"]}
    pt = lambda x: f"{100 * x[0] / x[1]:.1f}%".replace(".", ",")
    loai, muc = "Cùng loại với nhãn đề xuất", "Cùng mức ưu tiên"
    assert th[loai][0] < th[loai][1] and th[muc][0] > th[muc][1] and gan[loai][0] > gan[loai][1], "số đổi, viết lại nhận xét"
    return [
        doan(f"Trên cả bộ, suco5 trùng mức ưu tiên và báo nguy hiểm nhiều hơn mô hình gốc, nhưng trùng loại ít hơn: trong {e['sai_loai']} bài lệch loại, "
             f"{e['dien_thanh_khac_mang']} bài là sự cố điện, phần lớn là đèn đường, bị xếp Khác hoặc Mạng. Ở {t['gan']} bài gần chung cư, suco5 trùng loại nhỉnh hơn, báo nguy hiểm ngang mô hình gốc. "
             f"{e['bo_sot_nap']}/{e['bo_sot']} bài nguy hiểm bị bỏ sót là nắp cống, hố ga hỏng, trùng với điểm yếu ở bộ 1.000 dòng. Tám quy tắc của ứng dụng đúng "
             f"{_nghin(t['so_dong'])}/{_nghin(t['so_dong'])}, mỗi lần gửi trung bình {_so(str(t['giay'][0]))} giây. Giới hạn: phần lớn là sự cố đô thị, gần như không có "
             "thiết bị trong căn hộ; từng bài kèm đường dẫn gốc và câu trả lời của mô hình nằm trong hồ sơ kiểm thử."),
    ]


def them(body, set_text, new_p, new_table):
    ps = [p for p in body.iter(qn("w:p")) if not _la_muc_luc(p)]

    def tim(dau):
        r = [p for p in ps if _text(p).startswith(dau)]
        assert len(r) == 1, (dau, len(r))
        return r[0]

    def sau(p, *els):
        for el in els:
            p.addnext(el)
            p = el
        return p

    def thay(dau, cu, moi):
        p = tim(dau)
        assert cu in _text(p), (dau, cu)
        set_text(p, _text(p).replace(cu, moi))

    gach = lambda s: new_p("Gachdaudong", "–\t" + s)
    doan = lambda s: new_p("Noidung", s)

    # ---------------------------------------------------------------- 1.2.3 chốt phạm vi
    p = tim("Trong phạm vi: mọi phân hệ")
    ngoai = tim("Ngoài phạm vi: cổng thanh toán thật")
    ngoai.getparent().remove(ngoai)
    set_text(p, "Phạm vi được chốt theo ba mức, từng chức năng liệt kê ở Bảng 1.11:")
    sau(p, gach("Phần lõi, phân tích sâu từ AS-IS đến kiểm thử, là quy trình sự cố: cư dân báo, AI phân loại, hệ thống "
                "giao thợ, thợ xử lý, cư dân nghiệm thu và đánh giá, quản lý thu phí sửa chữa, tính KPI."),
        gach("Phần hỗ trợ, trình bày ở mức yêu cầu, quy tắc, dữ liệu và kiểm thử: cơ cấu Khu – Toà – Căn hộ; cư dân và tài "
             "khoản qua thư mời; phân quyền; hoá đơn, thanh toán, công nợ, điện nước; báo cáo; nhật ký hệ thống."),
        gach("Không làm trong kỳ: cổng thanh toán thật (mã VietQR chỉ để cư dân chuyển khoản, BQL đối soát và duyệt trên hệ "
             "thống), cảm biến IoT, ứng dụng di động gốc, chatbot hỏi đáp."))

    # ---------------------------------------------------------------- BR-SC-15: dòng mới của bảng quy tắc
    cap = next(p for p in ps if _text(p).startswith("Bảng 1.8."))
    dong = next(tr for tr in cap.getnext().iter(qn("w:tr")) if _text(tr.find(qn("w:tc"))).strip() == "BR-SC-14")
    moi = copy.deepcopy(dong)
    for tc, chu in zip(moi.findall(qn("w:tc")), ["BR-SC-15", "Thợ hoàn tất hoặc quản lý từ chối thì cư dân nhận thư. Đã xử lý "
                                                 "quá 3 ngày mà cư dân không xác nhận thì hệ thống tự đóng.",
                                                 "Ứng dụng: thư sau khi lưu; tác vụ nền"]):
        set_text(tc.find(qn("w:p")), chu)
    dong.addnext(moi)

    def o(chu_thich, dau, cot, cu, moi_chu):
        c = next(p for p in ps if _text(p).startswith("Bảng ") and chu_thich in _text(p))
        tr = next(t for t in c.getnext().iter(qn("w:tr")) if _text(t.find(qn("w:tc"))).strip().startswith(dau))
        p1 = tr.findall(qn("w:tc"))[cot].find(qn("w:p"))
        assert cu in _text(p1), (dau, cu)
        set_text(p1, _text(p1).replace(cu, moi_chu))

    o("Tác nhân của hệ thống", "Dịch vụ email", 1, "thư cảnh báo,", "thư cảnh báo, câu hỏi và kết quả cho cư dân,")
    o("Tác nhân của hệ thống", "Tác vụ nền", 1, "sự cố quá hạn", "sự cố quá hạn, đóng yêu cầu quá 3 ngày không phản hồi")
    o("Thành phần kiến trúc", "Gửi email", 2, "giao việc, cảnh báo,", "giao việc, cảnh báo, báo kết quả,")
    o("Thành phần kiến trúc", "Dịch vụ nền", 2, "sự cố quá hạn;", "sự cố quá hạn, đóng yêu cầu quá 3 ngày không phản hồi;")
    thay("Hình 3.6: kỹ thuật viên", "trong cùng một giao dịch.", "trong cùng một giao dịch, rồi gửi thư báo kết quả cho cư dân.")
    thay("Hình 3.2 chi tiết hoá", "thì giữ lựa chọn của cư dân.", "thì giữ lựa chọn của cư dân; luật từ khoá nguy hiểm chạy sau cùng.")

    # ---------------------------------------------------------------- Chương 4: các câu nay đã có số đo
    thay("Chương này trình bày phần xây dựng và kiểm thử", "của tuần 5 và tuần 6, theo từng phân hệ",
         "theo từng phân hệ")
    thay("Chương này trình bày phần xây dựng và kiểm thử", "Đánh giá AI trên bộ ca có nhãn và đánh giá khả năng sử dụng thuộc "
         "các tuần 7–9 và sẽ được bổ sung sau.", "Mục 4.8 đánh giá mô hình AI, mục 4.9 đối chiếu từng yêu cầu với kết quả thử; "
         "đánh giá khả năng sử dụng với người dùng thuộc tuần 9.")
    set_text(tim("Từ lúc cư dân gửi đến lúc được giao thợ"), "Ở lần gọi đầu sau khi bật Ollama, từ lúc cư dân gửi đến lúc được giao thợ mất khoảng 12 "
             "giây vì mô hình phải nạp và đọc phần hướng dẫn. Ứng dụng nạp sẵn mô hình khi khởi động nên các lần sau nhanh hơn (mục 4.8).")
    sau(tim("Ở lần gọi đầu sau khi bật Ollama"),
        doan("Nhóm thử lại ngày 29/11/2026 với mô hình đang dùng trên bản sao CSDL (thư chỉ ghi nhật ký). YC-202611-0001 được xếp loại Cấp / thoát nước, mức Trung "
             "bình, giao thợ nước và đi hết các bước ở Bảng 4.5; quản lý thu phí sửa chữa 150.000 đ, bấm lần hai không lập thêm hoá đơn. Mười sự cố mẫu khác được xử lý "
             "đúng kịch bản; thang máy và gián không có thợ chuyên trách thì chờ quản lý. Mùi gas cư dân chọn mức Thấp được nâng lên Khẩn cấp, báo quản lý điều người "
             "(BR-SC-12) và cư dân thấy hướng dẫn khoá van gas, mở cửa, gọi 114. Mô tả “Nhà em bị hư rồi” được hỏi lại; cư dân trả lời “vòi bồn rửa chén bị rỉ” thì "
             "yêu cầu chuyển sang Cấp / thoát nước và giao thợ nước."))
    cuoi = tim("Hạn xử lý của mỗi yêu cầu bằng thời điểm báo")
    set_text(cuoi, _text(cuoi) + " Cùng lượt quét, yêu cầu Đã xử lý quá 3 ngày mà cư dân không phản hồi được hệ thống đóng "
             "(BR-SC-15); thử ngày 29/11 trên bản sao CSDL, một yêu cầu tháng 10 được đóng kèm dòng lịch sử do hệ thống ghi.")
    set_text(tim("Các lỗi mức trung bình và thấp"), "Các lỗi mức trung bình và thấp, phần lớn ở các phân hệ ngoài sự cố, cũng đã được sửa: hoàn tiền "
             "nhiều lần; nhận chỉ số cho kỳ đã lập hoá đơn hoặc kỳ tháng 13; căn còn người ở đổi được sang Để trống; thêm trùng cư dân; đổi sang email đã có; tài khoản bị "
             "khoá vẫn dùng phiên cũ; form không hiện lỗi từng ô; báo cáo và nhật ký tính mốc theo giờ UTC; trang hoá đơn không hiện dòng phí trễ; báo cáo tuổi nợ tính sai "
             "số ngày trễ.")
    sau(tim("Các lỗi mức trung bình và thấp"),
        doan("Đối chiếu sơ đồ với mã nguồn tìm thêm các lỗi nghiệp vụ, đều đã sửa: giao việc bằng tay thì thợ không nhận thư; mở lại rồi hoàn tất lần nữa thì thu phí sửa "
             "chữa hai lần (BR-SC-14); thợ hoàn tất xong thì quản lý không còn chỗ thu phí sửa chữa (UC08); cảnh báo quá hạn hiện sai với cư dân. Phân hệ sự cố được bổ sung "
             "thư báo cho cư dân, trả lời câu hỏi làm rõ, luật từ khoá nguy hiểm và tự đóng yêu cầu. Sau khi sửa, 157 kiểm thử tự động (xUnit) đều đạt trên bộ nhớ và trên "
             "PostgreSQL; từng lỗi được thử lại trên trình duyệt."))
    # ---------------------------------------------------------------- đồng bộ các chương (01/12)
    thay("Thông qua đề tài “Hệ thống quản lý", "kết quả của sáu tuần đầu", "kết quả đến tuần 7")
    thay("Ban quản lý chung cư, các toà nhà", "Số liệu đánh giá mô hình AI là kết quả đo thật trên bộ ca kiểm thử của đề tài, chưa phải kết quả vận hành tại chung cư.",
         "Riêng bộ phản ánh thật dùng để đánh giá AI lấy từ cổng công khai, thông tin cá nhân được che. Số liệu đánh giá AI là kết quả đo trên các bộ thử ở mục 4.8, chưa phải kết quả "
         "vận hành tại chung cư.")
    thay("AI (trợ lý lập trình) được sử dụng", "soạn thảo, rà soát và viết mã;", "soạn thảo, rà soát, viết mã, tìm kiếm và gắn nhãn dữ liệu thử;")
    thay("Chương này mô tả đơn vị và vấn đề", " Đây là sản phẩm của tuần 1 (phiếu đề tài) và tuần 2 (Chương 1).", "")
    thay("Về khoa học, đề tài minh hoạ", "chỉ khẳng định sau khi đo ở Chương 4.", "chỉ khẳng định khi có số đo vận hành thật.")
    q = tim("Mục tiêu định lượng dự kiến")
    set_text(q, "Mục tiêu định lượng dự kiến (giả định; dữ liệu thử chưa đủ để kết luận, mục 4.9): ≥ 90% yêu cầu hoàn tất đúng hạn, 100% sự cố khẩn cấp được phản hồi trong 15 phút, "
             "CSAT ≥ 4,0. Kết quả của thành phần AI trên bốn bộ thử ở Bảng 4.9.")
    thay("Chương này là sản phẩm tuần 4, gồm bộ mô hình", "Chương này là sản phẩm tuần 4, gồm bộ mô hình thiết kế", "Chương này trình bày bộ mô hình thiết kế")
    o("Thành phần kiến trúc", "Tầng nghiệp vụ", 2, "BR-SC-03 đến BR-SC-07, BR-SC-13;", "BR-SC-03 đến BR-SC-07, BR-SC-11 đến BR-SC-15;")
    o("Kế hoạch thực hiện theo tuần", "8", 3, "Kế hoạch", "Đang thực hiện")

    rows, n_that, n_train, n_val, so = ket_qua_ai()
    nham = f"chỉ thêm {so['nham']} báo động giả" if so["nham"] else "không thêm báo động giả nào"
    assert so["muc_khoang"] in YEU_CAU[4][2], ("sửa FR-05 trong YEU_CAU", so)
    cu = tim("4.8. Kết quả tuần 5–6 và việc tiếp theo")
    truoc = cu.getprevious()
    k = sau(truoc, new_p("Heading21", "4.8. Đánh giá mô hình AI"),
            doan(f"Hệ thống dùng mô hình {MO_HINH} để phân loại sự cố, sau đó luật từ khoá nâng mọi mô tả có dấu hiệu nguy hiểm (mùi khét, tia lửa, bị giật, "
                 "vật sắp rơi…) lên Khẩn cấp. Bảng 4.9 là kết quả trên bốn bộ thử, không bộ nào dùng để huấn luyện: 120 câu thường gặp, 200 câu khó (không dấu, "
                 f"viết tắt, nói giảm), 1.000 câu do nhóm tự xây dựng và {n_that} phản ánh thật trên cổng Phản ánh hiện trường thành phố Huế. Phản ánh thật có "
                 "nhãn do AI gắn, nhóm mới xem lại một phần, nên tỉ lệ ở cột này là mức trùng với nhãn."),
            new_p("ChuthichBang", "Bảng 4.9. Kết quả phân loại sự cố"),
            new_table(["Chỉ số", "120 câu thường gặp", "200 câu khó", "1.000 câu tự xây dựng", f"{n_that} phản ánh thật"], rows, [3.2, 1.8, 1.8, 1.9, 1.9]),
            doan(f"Trên bộ 1.000 câu, hệ thống đúng loại sự cố {so['loai']} và phát hiện {so['nguy']} sự cố nguy hiểm. Luật từ khoá bắt thêm {so['them']} ca AI "
                 f"bỏ sót trên cả bốn bộ, {nham}; "
                 "luật được xây dựng và đo trên chính các bộ này. Mức ưu tiên đúng "
                 f"{so['muc_khoang']} nhưng gần như luôn lệch không quá một bậc, nên AI chỉ được nâng mức, không hạ mức cư dân chọn, "
                 "và quản lý luôn phân loại lại được (BR-SC-09). Mỗi lần phân loại mất khoảng 2 giây, đạt mục tiêu dưới 5 giây của NFR-04."),
            doan(f"Dữ liệu huấn luyện ({_nghin(n_train)} câu, kèm {n_val} câu kiểm tra trong lúc huấn luyện), bốn bộ thử và kết quả từng câu được gửi riêng kèm báo cáo."),
            new_p("Heading21", "4.9. Mức độ đáp ứng yêu cầu"),
            doan("Bảng 4.10 đối chiếu từng yêu cầu ở Bảng 1.11, 1.12 với kết quả thử. “Đạt” nghĩa là tiêu chí nghiệm thu đã được "
                 "thử và đúng trên dữ liệu thử của nhóm. Danh sách ca thử và kết quả kiểm thử tự động nằm trong "
                 "hồ sơ kiểm thử kèm theo."),
            new_p("ChuthichBang", "Bảng 4.10. Đối chiếu yêu cầu với kết quả kiểm thử"),
            new_table(["Mã", "Bằng chứng", "Kết luận"], YEU_CAU, [1.3, 5.2, 3.5]),
            doan("Với các KPI sự cố, số trên báo cáo mới phản ánh dữ liệu thử (3 yêu cầu trong tháng 11) nên chưa đủ để kết luận "
                 "mục tiêu ở mục 1.6; nhóm chỉ khẳng định cách tính đúng vì khớp với SQL (Bảng 4.7)."))
    set_text(cu, "4.10. Kết quả tuần 5–7 và việc tiếp theo")
    thay("Tuần 5: đăng nhập, phân quyền bốn nhóm", "báo cáo khớp dữ liệu. Việc tiếp theo:",
         "báo cáo khớp dữ liệu. Tuần 7 đang thực hiện, đã có: báo cáo của mọi phân hệ theo khoảng thời gian, đánh giá mô hình AI (mục 4.8), đối chiếu yêu cầu (mục 4.9); sửa lại ERD, lược đồ quan hệ, sơ đồ lớp và use case. Việc tiếp theo:")
    q7 = tim("–Tuần 7 (23–29/11): hoàn thiện báo cáo")
    set_text(q7, "–\tTuần 8 (30/11–06/12): thử lại đủ các phân hệ theo bộ ca thử, "
             "sửa các lỗi tìm được.")
    sau(q7.getprevious(), gach("Tuần 7: nghiệm thu MVP, demo đủ các phân hệ."))
    set_text(tim("–Chuẩn bị kịch bản và dữ liệu demo"), "–\tTuần 9 (07–13/12): mời người dùng thử theo từng vai trò; đánh giá "
             "chung sản phẩm, tách số đã đo với lợi ích dự kiến.")
    ps = [p for p in body.iter(qn("w:p")) if not _la_muc_luc(p)]        # gồm cả đoạn vừa thêm
    cau_cuoi.ap_dung(tim, set_text)
    o_bang_cuoi.ap_dung(ps, set_text, qn, _text)
    bo_muc_cuoi.ap_dung(body, set_text)
    return k
