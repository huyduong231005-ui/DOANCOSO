"""Phần bổ sung tuần 7–8: chốt phạm vi (mục 1.2.3), đánh giá mô hình AI (4.8), mức đáp ứng yêu cầu (4.9).
Chạy sau khi đánh số lại bảng, hình: các số ở đây là số cuối cùng. Số đo AI đọc thẳng từ ml/results*."""
import copy
import csv
from pathlib import Path

from gon_bao_cao import _la_muc_luc, _text
from docx.oxml.ns import qn

ML = Path(__file__).resolve().parents[3] / "ml"
DO_LAI = "29/11/2026"


def so_do(thu_muc, mo_hinh):
    with open(ML / thu_muc / "summary.csv", encoding="utf-8-sig") as f:
        return next(r for r in csv.DictReader(f) if r["model"] == mo_hinh)


def _so(x):
    return x.replace(".", ",")


def bang_ai():
    s4, s5 = so_do("results_do_lai_20261129", "qwen3-suco4"), so_do("results_do_lai_suco5_20261129", "qwen3-suco5")
    p4, p5 = (so_do("results_do_lai_probe_20261129", m) for m in ("qwen3-suco4", "qwen3-suco5"))
    goc = so_do("results_handler_base", "qwen3:4b")
    hang = [("Đúng loại sự cố", "dung_loai"), ("Đúng mức ưu tiên", "dung_uu_tien"),
            ("Mức ưu tiên lệch tối đa một bậc", "uu_tien_lech_toi_da_1_bac"), ("Bắt được sự cố nguy hiểm", "bat_nguy_hiem"),
            ("Báo động giả", "bao_dong_gia"), ("Hỏi lại đúng khi mô tả mơ hồ", "bat_mo_ta_mo_ho"), ("Hỏi lại thừa", "hoi_thua"),
            ("Đúng nhóm xử lý", "dung_nhom_xu_ly")]
    # Mô hình gốc đo ở lần trước, thời gian không so được với lần đo lại nên để trống.
    rows = [[ten] + [_so(r[k]) for r in (goc, s4, s5, p4, p5)] for ten, k in hang]
    rows.append(["Thời gian trung bình (giây)", "–"] + [_so(r["giay_trung_binh"]) for r in (s4, s5, p4, p5)])
    rows.append(["Thời gian chậm nhất (giây)", "–"] + [_so(r["giay_cham_nhat"]) for r in (s4, s5, p4, p5)])
    return rows, s4, s5, p4, p5


YEU_CAU = [   # mã, bằng chứng, kết luận
    ["FR-01", "Mục 4.2, Bảng 4.2; gọi thẳng đường dẫn sai vai trò bị từ chối", "Đạt"],
    ["FR-02", "Bảng 4.3: sinh căn tự động, mã trùng và số tầng 0 bị chặn", "Đạt"],
    ["FR-03", "Mục 4.2, Bảng 4.3; kiểm thử tự động về thư mời", "Đạt"],
    ["FR-04", "Mục 4.5.1; kiểm thử tự động báo sự cố khu vực chung", "Đạt"],
    ["FR-05", "Bảng 4.9", "Đạt một phần: mức ưu tiên đúng 80% trên 120 ca, 66% trên 200 ca dò"],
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
    ["NFR-03", "Bảng 4.6: tắt AI vẫn lưu được yêu cầu; luật từ khoá thay AI (mục 4.8)", "Đạt"],
    ["NFR-04", "Bảng 4.9, mục 4.5.1", "Đạt về thời gian AI; thời gian gửi kể cả thư mới đo một lần (12 giây)"],
    ["NFR-05", "Mục 3.1, 4.1", "Đạt"],
    ["NFR-06", "Mục 4.2, Bảng 4.5", "Đạt"],
    ["NFR-07", "Giao diện tiếng Việt, lỗi hiện dưới từng ô", "Chưa đánh giá với người dùng (tuần 9)"],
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
    thay("Từ lúc cư dân gửi đến lúc được giao thợ", "Đây là số đo một lần trên máy của nhóm, chưa phải giá trị trung bình. "
         "Theo số đo này, mục tiêu NFR-04 (AI phân loại dưới 5 giây khi mô hình đã nạp) chưa đạt; thời gian trung bình sẽ "
         "được đo trên bộ 120 ca ở tuần 7 để kết luận.",
         "Đây là lần gọi đầu sau khi nạp, mô hình còn phải đọc toàn bộ phần hướng dẫn; thời gian trung bình trên bộ ca có "
         "nhãn ở mục 4.8.")
    sau(tim("Từ lúc cư dân gửi đến lúc được giao thợ"),
        doan("Lần chạy ngày 06/11 dùng mô hình suco4. Sau khi chuyển sang suco5, nhóm chạy lại ngày 29/11/2026 trên bản sao "
             "CSDL (thư chỉ ghi nhật ký). Mô tả của YC-202611-0001 vẫn được xếp loại Cấp / thoát nước, mức Trung bình, giao "
             "thợ nước và đi hết các bước ở Bảng 4.5; quản lý thu phí sửa chữa 150.000 đ, bấm lần hai không lập thêm hoá đơn. "
             "Mười sự cố mẫu khác được xử lý đúng kịch bản; thang máy và gián không có thợ chuyên trách thì chờ quản lý. "
             "Lần chạy đầu cho thấy mùi gas bị xếp loại Điện và giao thợ điện, nên nhóm thêm luật: rò gas, người mắc kẹt "
             "không giao thợ mà báo quản lý điều người (BR-SC-12). Chạy lại thì mùi gas cư dân chọn mức Thấp được nâng lên "
             "Khẩn cấp, chờ quản lý, và cư dân thấy hướng dẫn khoá van gas, mở cửa, gọi 114. Mô tả “Nhà em bị hư rồi” được "
             "hỏi lại; cư dân trả lời “vòi bồn rửa chén bị rỉ” thì yêu cầu chuyển sang Cấp / thoát nước và giao thợ nước. "
             "Mỗi lần gửi mất 1,6–2,9 giây, chưa tính gửi thư."))
    cuoi = tim("Hạn xử lý của mỗi yêu cầu bằng thời điểm báo")
    set_text(cuoi, _text(cuoi) + " Cùng lượt quét, yêu cầu Đã xử lý quá 3 ngày mà cư dân không phản hồi được hệ thống đóng "
             "(BR-SC-15); thử ngày 29/11 trên bản sao CSDL, một yêu cầu tháng 10 được đóng kèm dòng lịch sử do hệ thống ghi.")
    thay("Các lỗi mức trung bình và thấp", "Lần chạy này 128 kiểm thử tự động đều đạt, cả trên bộ nhớ và trên PostgreSQL.",
         "Cùng ngày, phân hệ sự cố được bổ sung bốn việc: thư báo cho cư dân, cư dân trả lời câu hỏi làm rõ, luật từ khoá nguy "
         "hiểm, tự đóng yêu cầu; và sửa một lỗi hiển thị: dòng cảnh báo quá hạn hiện với cư dân thành “Đã phân công kỹ thuật "
         "viên”. Sau đó 149 kiểm thử tự động đều đạt, cả trên bộ nhớ và trên PostgreSQL.")

    rows, s4, s5, p4, p5 = bang_ai()
    cu = tim("4.8. Kết quả tuần 5–6 và việc tiếp theo")
    truoc = cu.getprevious()
    k = sau(truoc, new_p("Heading21", "4.8. Đánh giá mô hình AI"),
            doan("Mô hình được chấm trên hai bộ ca do nhóm viết và gán nhãn, không dùng khi huấn luyện: bộ 120 ca gồm các "
                 "mô tả thường gặp và bộ 200 ca dò gồm những mô tả khó (không dấu, viết tắt, nguy hiểm được nói giảm, tình "
                 "huống ngoài các loại quen thuộc). Nhóm so ba mô hình: Qwen3-4B chưa tinh chỉnh, suco4 và suco5 (suco5 được "
                 "tinh chỉnh thêm một vòng). Bảng 4.9 là kết quả; suco4 và suco5 được đo lại ngày "
                 f"{DO_LAI}, phần chấm đúng sai trùng với lần đo đầu. Dòng có dấu / ghi số ca đúng trên số ca có nhãn đó."),
            new_p("ChuthichBang", "Bảng 4.9. Kết quả đánh giá mô hình phân loại sự cố"),
            new_table(["Chỉ số", "Chưa tinh chỉnh, 120 ca", "suco4, 120 ca", "suco5, 120 ca", "suco4, 200 ca dò",
                       "suco5, 200 ca dò"], rows, [3.4, 1.8, 1.5, 1.5, 1.6, 1.6]),
            doan("Tinh chỉnh làm tăng rõ phần phân loại, nhóm xử lý và khả năng hỏi lại khi mô tả mơ hồ. So với suco4, suco5 "
                 f"bắt sự cố nguy hiểm tốt hơn ({p5['bat_nguy_hiem']} so với {p4['bat_nguy_hiem']} ở bộ 200 ca) và đúng mức ưu "
                 f"tiên hơn, nhưng ở bộ 120 ca báo động giả nhiều hơn ({s5['bao_dong_gia']} so với {s4['bao_dong_gia']}) và "
                 f"đúng loại kém hơn ({s5['dung_loai']} so với {s4['dung_loai']}). Bỏ sót nguy hiểm gây hại hơn báo động giả, "
                 "nên ứng dụng chuyển từ suco4 sang suco5."),
            doan(f"Điểm yếu còn lại là mức ưu tiên: suco5 đúng {s5['dung_uu_tien']} trên 120 ca và {p5['dung_uu_tien']} trên 200 "
                 "ca dò, phần lớn sai thấp hơn một bậc. Hai sự cố nguy hiểm bị bỏ sót là miếng thạch cao trần bị võng trên "
                 "ghế và quạt trần lắc lư vì ốc lỏng; ca báo động giả thường là câu có từ gợi nguy hiểm, ví dụ sợ chuột "
                 "“cắn dây điện”. Vì vậy hệ thống chỉ dùng AI để nâng mức ưu tiên, không bao giờ hạ mức cư dân đã chọn, và quản "
                 "lý luôn phân loại lại được (BR-SC-09)."),
            doan("Khi AI tắt, luật từ khoá là lưới đỡ. Đo lần đầu trên hai bộ ca, luật bắt được 7/22 và 13/42 sự cố nguy hiểm, "
                 "báo động giả 0/81 và 1/140; trước đó không bắt được ca nào. Luật kém xa AI vì nhiều mô tả không chứa từ khoá "
                 "nên chỉ thay AI khi AI không trả lời. Sau lần đo này nhóm thêm ba cụm từ (khói bốc, có người bên trong, trong "
                 "thang có), không đo lại trên cùng bộ ca."),
            doan(f"Về thời gian, khi mô hình đã nạp, một lần phân loại mất trung bình {_so(s5['giay_trung_binh'])} giây, chậm "
                 f"nhất {_so(s5['giay_cham_nhat'])} giây (GTX 1650), đạt mục tiêu dưới 5 giây của NFR-04. Riêng lần gọi đầu sau "
                 "khi nạp mất 5,7–6,1 giây vì mô hình phải đọc phần hướng dẫn; nhóm đã cho bước nạp sẵn đọc trước phần này, "
                 "sau đó lần gọi đầu còn 1,5–1,8 giây (đo năm lần). Giới hạn của đánh giá: nhãn do nhóm tự gán, chưa có "
                 "người ngoài nhóm kiểm lại; các câu không lấy từ một ban quản lý thật."),
            new_p("Heading21", "4.9. Mức độ đáp ứng yêu cầu"),
            doan("Bảng 4.10 đối chiếu từng yêu cầu ở Bảng 1.11, 1.12 với kết quả thử. “Đạt” nghĩa là tiêu chí nghiệm thu đã được "
                 "thử và đúng trên dữ liệu thử của nhóm. Danh sách ca thử, kết quả kiểm thử tự động và kết quả chấm từng câu "
                 "của mô hình nằm trong hồ sơ kiểm thử kèm theo."),
            new_p("ChuthichBang", "Bảng 4.10. Đối chiếu yêu cầu với kết quả kiểm thử"),
            new_table(["Mã", "Bằng chứng", "Kết luận"], YEU_CAU, [1.3, 5.2, 3.5]),
            doan("Với các KPI sự cố, số trên báo cáo mới phản ánh dữ liệu thử (3 yêu cầu trong tháng 11) nên chưa đủ để kết luận "
                 "mục tiêu ở mục 1.6; nhóm chỉ khẳng định cách tính đúng vì khớp với SQL (Bảng 4.7)."))
    set_text(cu, "4.10. Kết quả tuần 5–7 và việc tiếp theo")
    thay("Tuần 5: đăng nhập, phân quyền bốn nhóm", "báo cáo khớp dữ liệu. Việc tiếp theo:",
         "báo cáo khớp dữ liệu. Tuần 7: báo cáo của mọi phân hệ theo khoảng thời gian, đánh giá AI trên 120 ca có nhãn và 200 "
         "ca dò (mục 4.8) và chuyển sang mô hình suco5, đối chiếu yêu cầu (mục 4.9); sửa lại ERD, lược đồ quan hệ, sơ đồ lớp và use case. Việc tiếp theo:")
    set_text(tim("–Tuần 7 (23–29/11): hoàn thiện báo cáo"), "–\tTuần 8 (30/11–06/12): thử lại đủ các phân hệ theo bộ ca thử, "
             "sửa các lỗi tìm được.")
    set_text(tim("–Chuẩn bị kịch bản và dữ liệu demo"), "–\tTuần 9 (07–13/12): mời người dùng thử theo từng vai trò; đánh giá "
             "chung sản phẩm, tách số đã đo với lợi ích dự kiến.")
    return k
