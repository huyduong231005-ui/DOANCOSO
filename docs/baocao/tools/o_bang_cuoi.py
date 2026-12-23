"""Chữ trong các bảng lớn, viết gọn, giữ nguyên mã và nghĩa (01/12/2026).
{phần tên bảng: {ô đầu dòng: {số cột: chữ mới}}}. Dòng không có ở đây giữ nguyên."""

O_BANG = {
    "Phiếu đề xuất đề tài": {
        "2. Quy trình hiện tại?": {1: "Thu phí (giả định): tính phí trên Excel, phát giấy báo, đối chiếu chuyển khoản tay, gọi điện nhắc nợ. Sự cố: cư dân gọi hotline, nhắn Zalo hoặc đến quầy; "
                                      "lễ tân ghi sổ/Excel; kỹ thuật trưởng chọn thợ theo kinh nghiệm, gọi điện giao việc; thợ báo miệng khi xong; cuối tháng tổng hợp báo cáo tay."},
        "3. Bất cập ở bước nào?": {1: "Thu phí (giả định): tính tay dễ sai, đối soát chậm, không biết công nợ tức thời. Sự cố: ghi nhận thiếu thông tin, xếp ưu tiên cảm tính, không biết thợ nào quá "
                                      "tải, không nghiệm thu, cư dân không theo dõi được, không đo được thời gian xử lý (mục 1.3.5)."},
        "6. Hệ thống mới giúp gì?": {1: "Hoá đơn tháng tự lập, cư dân gửi xác nhận thanh toán trực tuyến, công nợ và phí trễ tự cập nhật; cư dân gửi sự cố có cấu trúc; AI gợi ý loại, mức ưu tiên và "
                                        "dấu hiệu nguy hiểm; tự giao thợ đúng chuyên môn, ít việc nhất; theo dõi trạng thái, hạn SLA, lịch sử; báo cáo KPI tức thời."},
    },
    "Danh mục quy tắc nghiệp vụ": {
        "BR-SC-01": {1: "Chỉ cư dân đang ở, đã xác nhận qua thư mời, mới báo được sự cố cho căn của mình hoặc khu vực chung của toà mình."},
        "BR-SC-02": {1: "Sự cố ở đúng một nơi: một căn, hoặc khu vực chung của một toà có ghi vị trí."},
        "BR-SC-03": {1: "Trạng thái chỉ chuyển theo Bảng 1.7, đúng tác nhân được phép."},
        "BR-SC-04": {1: "Kỹ thuật viên chỉ thấy và thao tác trên việc giao cho mình."},
        "BR-SC-05": {1: "Phải có người phụ trách mới bắt đầu xử lý; hệ thống chỉ tự giao yêu cầu mới gửi."},
        "BR-SC-06": {1: "Hoàn tất phải ghi kết quả; từ chối, tạm dừng, mở lại phải ghi lý do."},
        "BR-SC-07": {1: "Hạn xử lý = lúc báo + thời hạn hoàn tất của mức ưu tiên, chốt lúc báo, cộng thời gian tạm dừng; không trước lúc báo."},
        "BR-SC-08": {1: "Mức ưu tiên phải có trong bảng SLA; mức đang dùng không xoá được."},
        "BR-SC-09": {1: "AI chỉ điền loại khi cư dân chọn “Khác”, chỉ nâng mức ưu tiên; sự cố nguy hiểm được nâng lên Khẩn cấp."},
        "BR-SC-10": {1: "AI lỗi hoặc quá thời gian chờ thì yêu cầu vẫn lưu theo lựa chọn của cư dân; mô tả có từ khoá nguy hiểm được nâng lên Khẩn cấp; quản trị viên nhận tối đa một thư cảnh báo mỗi 30 phút."},
        "BR-SC-11": {1: "Mô tả mơ hồ (AI trả câu hỏi lại) thì không tự giao thợ; cư dân và quản lý nhận câu hỏi, cư dân trả lời thì phân loại và điều phối lại."},
        "BR-SC-12": {1: "Tự giao cho thợ đúng chuyên môn, tài khoản không bị khoá, có ít việc chưa xong nhất. Rò gas, người mắc kẹt luôn là Khẩn cấp, quản lý điều người, không giao thợ."},
        "BR-SC-13": {1: "Mọi chuyển trạng thái, giao việc và lần báo quản lý quá hạn đều ghi lịch sử: từ, sang, ai, khi nào, ghi chú."},
        "BR-SC-14": {1: "Điểm đánh giá 1–5; chi phí không âm; số yêu cầu không trùng. Mỗi yêu cầu có nhiều nhất một hoá đơn phí sửa chữa chưa huỷ, do quản lý lập khi hoàn tất hoặc sau đó; hoàn tất lần "
                        "nữa không thu hai lần."},
        "BR-SC-15": {1: "Thợ hoàn tất hoặc quản lý từ chối thì cư dân nhận thư. Yêu cầu Đã xử lý quá 3 ngày không được xác nhận thì hệ thống tự đóng."},
        "BR-CH-01": {1: "Mã căn không trùng; căn thuộc một toà, số tầng từ 1 trở lên."},
        "BR-CD-02": {1: "Mỗi người một tài khoản (NguoiDung). Cư trú chỉ hiện trên cổng cư dân sau khi người đó bấm thư mời của BQL (hạn 14 ngày) để kích hoạt tài khoản hoặc nhận căn."},
        "BR-PQ-01": {1: "Quản lý BQL có mọi quyền nghiệp vụ, trừ quản lý người dùng và phân quyền; quản trị viên có toàn quyền."},
        "BR-TP-01": {1: "Mỗi căn mỗi kỳ một hoá đơn phí tháng chưa huỷ; căn chưa bàn giao không lập. Mỗi loại dịch vụ một dòng: phí quản lý theo diện tích, điện nước theo chỉ số của kỳ, dịch vụ theo số "
                        "đăng ký; đơn giá lấy từ bảng giá và chốt trên dòng. Hạn thanh toán = ngày lập + 7 ngày."},
        "BR-TP-02": {1: "Chỉ số mới không nhỏ hơn chỉ số cũ; mỗi căn, loại dịch vụ, kỳ một dòng; chỉ số đã lên hoá đơn không được sửa, xoá, tính lại."},
        "BR-TP-03": {1: "Tiền thanh toán lớn hơn 0, không vượt số còn lại. Xác nhận chuyển khoản của cư dân ở trạng thái Chờ xác nhận, BQL duyệt mới cộng vào số đã trả."},
        "BR-TP-04": {1: "Hoá đơn còn nợ, quá hạn đủ số ngày ân hạn của toà bị cộng phí trễ một lần = tỉ lệ phí trễ của toà × số còn lại; "
                        "xác nhận thanh toán cư dân gửi trong thời gian ân hạn mà BQL chưa duyệt thì chưa bị cộng."},
        "BR-TP-05": {1: "Số hoàn không vượt số đã thu của thanh toán; hoá đơn đã có thanh toán thành công phải hoàn tiền trước khi huỷ; huỷ hoá đơn thì huỷ luôn thanh toán đang chờ."},
        "BR-TP-07": {1: "Cơ sở dữ liệu tự tính: tổng tiền = tiền phí + phí trễ hạn; còn nợ = tổng tiền − đã thu, không âm (mục 2.4)."},
    },
    "Yêu cầu chức năng, mức ưu tiên": {
        "FR-05": {1: "AI xác định loại, mức ưu tiên, nguy hiểm, câu hỏi lại, nhóm xử lý"},
        "FR-13": {1: "Lập hoá đơn tháng tự động, hoá đơn phát sinh; ghi chỉ số điện nước, đăng ký dịch vụ của căn",
                  5: "Số tiền đúng theo diện tích, chỉ số, đăng ký và bảng giá; không lập trùng kỳ; chỉ số mới nhỏ hơn chỉ số cũ bị chặn"},
        "FR-14": {1: "Cư dân xem hoá đơn, chuyển khoản theo mã VietQR, gửi xác nhận; quản lý ghi nhận tiền mặt, chuyển khoản, duyệt hoặc từ chối",
                  5: "Không thu vượt số còn lại; xác nhận của cư dân được duyệt mới cộng vào số đã trả"},
    },
    # Bảng 1.16 chép đúng nội dung phiếu theo dõi tiến độ đã nộp GVHD (docs/baocao/Phieu_theo_doi_tien_do_DACN.docx).
    "Kế hoạch thực hiện theo tuần": {
        "1": {2: "Khảo sát, chốt phạm vi: Chốt đề tài, lý do chọn, bối cảnh BQL chung cư; nộp phiếu đề tài. Trả lời 6 câu hỏi Bước 1; xác định tác nhân, nguồn dữ liệu, mục tiêu, phạm vi (MoSCoW), phân công."},
        "2": {2: "Chương 1: nghiệp vụ, yêu cầu: Khảo sát BQL, ghi nguồn xác minh. AS-IS/TO-BE, tác nhân, quy tắc nghiệp vụ (SLA ghi rõ là giả định), KPI. SRS sơ bộ (FR/NFR/BR, nghiệm thu), use case sơ bộ. Mốc 25/10: duyệt bài toán, yêu cầu."},
        "3": {2: "Phân tích dữ liệu: Thực thể từ nghiệp vụ (cư dân, căn hộ, yêu cầu sự cố, ảnh, lịch sử trạng thái, mức SLA), lý do cần từng bảng. ERD, bản số, bảng trung gian, PK/FK; lược đồ quan hệ, 3NF. Ràng buộc (PK, FK, UNIQUE, CHECK, trigger, thủ tục); từ điển dữ liệu; minh họa nghiệp vụ qua dữ liệu, truy vấn KPI."},
        "4": {2: "Hoàn thiện thiết kế CSDL, UML, kiến trúc: UML (StarUML): Use Case tổng quát, 2 chi tiết UC03, UC16 (include/extend) + đặc tả; Activity; State; Class; Sequence; kiến trúc MVC – PostgreSQL – AI. Kiểm tra tự động mô hình khớp mã nguồn, CSDL. Hoàn thiện CSDL: ràng buộc còn thiếu, trigger, hàm (migration), dữ liệu thử; đồng bộ ứng dụng với ERD. Mốc 08/11: duyệt mô hình dữ liệu, hệ thống."},
        "5": {2: "Demo luồng đầu tiên của các phân hệ: Đăng nhập, phân quyền 4 nhóm người dùng; tài khoản cư dân qua thư mời. Toà – căn – cư dân; hoá đơn tháng, cư dân xác nhận thanh toán, BQL duyệt. Gửi sự cố, giao việc, đổi trạng thái có lịch sử; ghi thật vào CSDL."},
        "6": {2: "Chức năng chính các phân hệ, ngoại lệ: Thu phí: chỉ số, phí định kỳ, hoá đơn tự lập, thanh toán – duyệt – hoàn tiền, công nợ, phí trễ. Sự cố: tiếp nhận → nghiệm thu → đánh giá; SLA, thư báo quá hạn; AI lỗi vẫn lưu. Chặn ngoại lệ ở máy chủ (lập trùng kỳ, thu vượt, sửa đồng thời…); kiểm thử toàn hệ thống. Bổ sung thu phí vào Chương 1–3."},
        "7": {2: "Báo cáo các phân hệ; thử nghiệm AI: Báo cáo theo khoảng thời gian: tài chính, công nợ phân tuổi, tình trạng căn, KPI sự cố; đối chiếu SQL. Thử AI: phân loại, chỉ nâng ưu tiên, phát hiện nguy hiểm, hỏi lại khi mơ hồ; 120 ca có nhãn, 200 ca dò. Mốc 29/11: nghiệm thu MVP, demo đủ các phân hệ."},
        "8": {2: "Tích hợp, kiểm thử, đánh giá AI: Kiểm thử mọi phân hệ: chức năng, ngoại lệ, ràng buộc, giao dịch, phân quyền; đối chiếu báo cáo với CSDL. Đánh giá AI: độ chính xác loại, mức ưu tiên, tỉ lệ việc tự giao được giữ, ca AI sai và cách xử lý; sửa lỗi."},
        "9": {2: "Đánh giá khả năng sử dụng, hoàn thiện hồ sơ: Người dùng thử theo vai trò (nếu có điều kiện); tách kết quả đã đo với lợi ích dự kiến. Hoàn thiện báo cáo, dữ liệu demo các phân hệ, video, hướng dẫn cài đặt, sử dụng."},
        "10": {2: "Nghiệm thu thử, khóa phiên bản: Nghiệm thu thử với GVHD, sửa lỗi cuối, khóa phiên bản phần mềm và báo cáo. Mỗi thành viên giải thích được ERD/3NF, nghiệp vụ các phân hệ, luồng AI. Mốc 20/12: nghiệm thu hoàn chỉnh.", 3: "Đang thực hiện"},
    },
    "Ràng buộc trên một bảng": {
        "RB06": {2: "Sự cố ở một căn hoặc khu vực chung của một toà, không cả hai; khu vực chung phải ghi vị trí."},
    },
    "Ràng buộc liên bộ, liên quan hệ": {
        "LB01": {2: "Người báo đang cư trú tại căn xảy ra sự cố, trừ khi quản lý tạo thay."},
        "LB03": {2: "Trạng thái chỉ chuyển theo Bảng 1.7; bắt đầu xử lý phải có người phụ trách."},
        "LB04": {2: "Có một dòng lịch sử ngay lúc tạo; mỗi lần đổi trạng thái, giao việc thêm đúng một dòng trong cùng giao dịch."},
        "LB08": {2: "Chỉ số của kỳ đã có hoá đơn phí tháng chưa huỷ không được sửa, xoá."},
        "LB10": {2: "Số lượng mỗi dòng của hoá đơn phí tháng đúng theo cách tính lúc lập: diện tích căn, lượng tiêu thụ cùng căn cùng kỳ, hoặc số lượng đăng ký."},
        "LB12": {2: "Hoá đơn đã có thanh toán thành công phải hoàn tiền trước khi huỷ; huỷ hoá đơn thì huỷ thanh toán đang chờ."},
        "LB13": {2: "Căn có người ở có đúng một người đại diện; căn chưa bàn giao không có người ở."},
    },
    "Trigger và hàm": {
        "TG1": {2: "Trạng thái cũ được phép chuyển sang trạng thái mới; sang Đang xử lý phải có người phụ trách"},
        "TG2": {2: "Căn đã có hoá đơn phí tháng chưa huỷ của kỳ đó thì không cho sửa, xoá"},
    },
    "Thiết kế đáp ứng các tính chất": {
        "Tính toàn vẹn": {1: "PK, FK, UNIQUE, CHECK trong một bảng; ba trigger cho ràng buộc liên bộ, liên quan hệ phải đúng cả khi sửa thẳng cơ sở dữ liệu"},
        "Tính độc lập": {1: "Ứng dụng truy cập qua lớp ánh xạ; đổi cấu trúc bảng chỉ sửa lớp ánh xạ"},
        "Tính không dư thừa": {1: "Mọi quan hệ đạt BCNF; mỗi thông tin lưu một nơi, đơn giá chỉ ở bảng giá; chỉ chép số chốt lên chứng từ"},
    },
}


def ap_dung(ps, set_text, qn, chu):
    for ten, dong in O_BANG.items():
        c = [p for p in ps if chu(p).startswith("Bảng ") and f". {ten}" in chu(p)]
        assert len(c) == 1, (ten, len(c))
        hang = {chu(t.find(qn("w:tc"))).strip(): t for t in c[0].getnext().iter(qn("w:tr"))}
        for ma, cot in dong.items():
            o = hang[ma].findall(qn("w:tc"))
            for k, moi in cot.items():
                doan = list(o[k].iter(qn("w:p")))
                assert len(doan) == 1, (ten, ma, k, len(doan))
                set_text(doan[0], moi)
