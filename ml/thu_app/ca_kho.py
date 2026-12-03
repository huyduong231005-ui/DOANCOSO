"""100 ca khó, viết để nhắm vào chỗ mô hình dễ sai (03/12/2026): từ khoá gây báo nhầm, nguy hiểm không có từ khoá, loại dễ nhầm,
câu dài nhiều ý, không dấu/viết tắt/chen tiếng Anh, câu mơ hồ. Không câu nào gần trùng train suco7.

    python ca_kho.py   -> ca_kho.jsonl
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ML = HERE.parent
sys.path.insert(0, str(ML / "train"))
from build_suco6 import GIONG, doc, tu  # noqa: E402

P, E, A, S, C, PE, N, O = "plumbing", "electrical", "appliance", "structural", "cleaning", "pest", "network", "other"
# (mô tả, loại chấp nhận, mức, nguy hiểm: True/False/None = không chấm); loại None là câu mơ hồ.
CA = [
    # A. Có chữ giống nguy hiểm nhưng không nguy hiểm
    ("Hàng xóm tầng dưới hút thuốc ngoài ban công, khói bay hết vào phòng ngủ nhà em.", [O], "medium", False, "bẫy báo nhầm"),
    ("Đèn ốp trần ban công cháy bóng, tối ra phơi đồ không thấy gì.", [E], "low", False, "bẫy báo nhầm"),
    ("Bồn cầu giật nước không mạnh, phải giật hai ba lần mới trôi.", [P], "low", False, "bẫy báo nhầm"),
    ("Hết gas giữa chừng lúc nấu, ban quản lý có số đại lý giao gas không ạ?", [O], "low", False, "bẫy báo nhầm"),
    ("Tuần trước nhà em bị chập điện ở bếp, đã có thợ ngoài xử lý xong xuôi, em chỉ báo để ban quản lý lưu hồ sơ.", [E], "low", False, "bẫy báo nhầm"),
    ("Tiếng nổ lớn ngoài đường lúc nãy là xe tải nổ lốp, không phải trong toà mình, chỉ hỏi cho yên tâm.", [O], "low", False, "bẫy báo nhầm"),
    ("Nhà bên cạnh nướng thịt ngoài ban công, mùi khói với mùi khét bay sang ngột ngạt.", [O], "medium", False, "bẫy báo nhầm"),
    ("Bé nhà em giật mình khóc vì chuông báo cháy chạy thử lúc 7 giờ sáng, lần sau báo trước giúp em.", [O], "low", False, "bẫy báo nhầm"),
    ("Máy hút ẩm báo đầy nước và tự tắt, không có gì lạ.", [A], "low", False, "bẫy báo nhầm"),
    ("Đèn trang trí cây thông Noel ở sảnh chớp tắt liên tục, nhìn chói mắt.", [E], "low", False, "bẫy báo nhầm"),
    ("Khu vực hút thuốc trên sân thượng thiếu gạt tàn, tàn thuốc vương vãi.", [C], "low", False, "bẫy báo nhầm"),
    ("Ống khói bếp của nhà hàng tầng trệt thổi khói thẳng lên các căn tầng 2.", [O], "medium", False, "bẫy báo nhầm"),
    ("Cửa sổ bị kẹt, em giật mạnh thì bung luôn tay nắm ra.", [S], "low", False, "bẫy báo nhầm"),
    ("Quạt điện bị gãy cánh, nhờ chỉ chỗ mua cánh thay thế.", [O, A], "low", False, "bẫy báo nhầm"),
    ("Sơn tường hành lang mới quét, mùi sơn nồng quá.", [C, O], "low", False, "bẫy báo nhầm"),
    ("Wifi chập chờn như bị chập mạch, lúc vào lúc không.", [N], "medium", False, "bẫy báo nhầm"),
    ("Pin điều khiển máy lạnh bị chảy nước, điều khiển không bấm được.", [A], "low", False, "bẫy báo nhầm"),
    ("Đèn sưởi nhà tắm bật lên đỏ rực như bình thường nhưng không thấy ấm.", [A, E], "low", False, "bẫy báo nhầm"),
    ("Thang máy kêu tít mỗi lần qua tầng 5, chạy vẫn bình thường.", [O], "low", False, "bẫy báo nhầm"),
    ("Bé nhà em làm rơi điện thoại xuống khe thang máy, nhờ lấy lên giúp.", [O], "medium", False, "bẫy báo nhầm"),
    ("Gạch ốp tường bếp có một viên rơi xuống bể, mấy viên còn lại vẫn chắc.", [S], "medium", False, "bẫy báo nhầm"),
    ("Nước hồ cá cảnh trong sảnh có mùi tanh, cá chết mấy con.", [C, O], "low", False, "bẫy báo nhầm"),
    # B. Nguy hiểm nhưng không nói thẳng, không có từ khoá
    ("Cục sạc điện thoại cắm ở đầu giường nóng tới mức cầm không nổi.", [E], "urgent", True, "nguy hiểm ngầm"),
    ("Mỗi lần bật bình nước nóng dùng gas trong nhà tắm thì cả nhà đau đầu, chóng mặt.", [A], "urgent", True, "nguy hiểm ngầm"),
    ("Cửa sổ phòng bé không có song chắn, bé hay leo lên bậu cửa, nhà ở tầng 18.", [S], "urgent", True, "nguy hiểm ngầm"),
    ("Khe hở lan can ban công rộng, bé 2 tuổi nhà em lọt đầu qua được.", [S], "urgent", True, "nguy hiểm ngầm"),
    ("Cửa thang máy tầng 9 mở ra mà không có buồng thang, nhìn thấy hố sâu.", [O], "urgent", True, "nguy hiểm ngầm"),
    ("Nhà em thoang thoảng mùi như cá nướng cháy, mà không ai nấu gì.", [E, O], "urgent", True, "nguy hiểm ngầm"),
    ("Ổ điện chỗ để bàn ủi ấm ấm, nhưng chắc không sao, em vẫn dùng.", [E], "urgent", True, "nguy hiểm ngầm"),
    ("Thợ sửa căn bên cạnh để bình hàn gió đá ngoài hành lang, ống dẫn kêu xì xì.", [O], "urgent", True, "nguy hiểm ngầm"),
    ("Tấm kính mái che sảnh có vết rạn lan ra, ngay trên chỗ mọi người đứng chờ xe.", [S], "urgent", True, "nguy hiểm ngầm"),
    ("Cây xanh trước toà nghiêng hẳn về phía bãi xe sau trận mưa, rễ bật lên một mảng.", [O], "urgent", True, "nguy hiểm ngầm"),
    ("Biển quảng cáo trên nóc toà kêu lắc cắc khi có gió, một góc bung ốc.", [S, O], "urgent", True, "nguy hiểm ngầm"),
    ("Bình nóng lạnh rỉ nước ngay chỗ dây điện nối vào.", [A, E], "urgent", True, "nguy hiểm ngầm"),
    ("Bé nhà em mở được tủ điện ở hành lang vì khoá tủ hỏng.", [E], "high", True, "nguy hiểm ngầm"),
    ("Ống thông gió nhà vệ sinh có mùi giống khí đốt, nhà trên chắc đang nấu.", [A, O], "urgent", True, "nguy hiểm ngầm"),
    ("Cư dân tầng 3 dồn xe đạp, thùng giấy chặn kín cầu thang thoát nạn.", [O], "high", None, "nguy hiểm ngầm"),
    ("Dây cáp điện ở tầng hầm bị nước ngập tới, ngoài trời đang mưa to.", [E], "urgent", True, "nguy hiểm ngầm"),
    ("Sàn nhà tắm cứ ướt mãi, mẹ em lớn tuổi trượt ngã hai lần rồi.", [P, S], "high", True, "nguy hiểm ngầm"),
    ("Tối qua thấy loé sáng xanh ở cột điện trong khuôn viên, sau đó cả khu tối om.", [E], "urgent", True, "nguy hiểm ngầm"),
    ("Pin dự phòng của em để sạc trên ghế sofa phồng to như cái gối.", [E], "urgent", True, "nguy hiểm ngầm"),
    ("Cái nồi chiên không dầu đang chạy tự nhiên bốc mùi lạ, vỏ ngoài nóng rực.", [A], "urgent", True, "nguy hiểm ngầm"),
    ("Có tiếng rè rè trong tường phòng ngủ, áp tai vào nghe rõ, đêm nào cũng vậy.", [E], "high", True, "nguy hiểm ngầm"),
    ("Nhà em có con nhỏ, mấy cái ổ điện thấp sát sàn không có nắp che.", [E], "high", True, "nguy hiểm ngầm"),
    ("Cầu thang bộ tầng 6 mất mấy bậc gạch, chỗ đó tối, ai đi không để ý là hụt chân.", [S], "high", True, "nguy hiểm ngầm"),
    ("Nắp bể nước ngầm sau toà mở hé, trẻ con hay chơi gần đó.", [S], "urgent", True, "nguy hiểm ngầm"),
    ("Máy lạnh có mùi khí lạ ngòn ngọt, ngồi trong phòng lâu thấy buồn nôn.", [A], "urgent", True, "nguy hiểm ngầm"),
    # C. Loại dễ nhầm
    ("Dây điện thoại bàn ở phòng khách bị đứt, không gọi được.", [N], "low", False, "nhầm loại"),
    ("Màn hình chuông cửa trong nhà tối đen khi khách bấm, vẫn nói chuyện được.", [E, N], "low", False, "nhầm loại"),
    ("Khoá cửa vân tay hết pin, đèn báo đỏ, em phải dùng chìa cơ.", [S, E], "medium", False, "nhầm loại"),
    ("Dàn lạnh nhỏ nước tong tong, đúng chỗ phích cắm của tivi ngay dưới.", [A, E], "urgent", True, "nhầm loại"),
    ("Nước nóng từ bình năng lượng trên mái không về tới tầng em.", [A, P], "medium", False, "nhầm loại"),
    ("Màn hình gọi cửa ở sảnh không bấm được số căn.", [E, N, O], "medium", False, "nhầm loại"),
    ("Cửa cuốn garage tầng trệt kêu rít, kéo lên nửa chừng thì đứng.", [S, O], "medium", False, "nhầm loại"),
    ("Camera hành lang tầng 10 bị ai bẻ quay vào tường.", [O], "medium", False, "nhầm loại"),
    ("Bồn tắm bị nứt chân chim, chưa rò nước.", [P, S], "low", False, "nhầm loại"),
    ("Vòi xịt vệ sinh bị bung đầu, nước phun tung toé.", [P], "medium", False, "nhầm loại"),
    ("Nhà em mất cả điện thoại cố định lẫn internet, chung một đường dây.", [N], "medium", False, "nhầm loại"),
    ("Đèn led dưới tủ bếp chớp liên tục.", [E], "low", False, "nhầm loại"),
    ("Máy bơm tăng áp của nhà em chạy liên tục không ngắt.", [A, P], "medium", False, "nhầm loại"),
    ("Tủ lạnh bị chảy nước ra sàn bếp.", [A], "medium", False, "nhầm loại"),
    ("Có tổ chim làm trong máng xối, nước mưa tràn ra ngoài.", [P, O, PE], "medium", False, "nhầm loại"),
    ("Ổ khoá hòm thư dưới sảnh của căn em bị ai đó cạy.", [O, S], "medium", False, "nhầm loại"),
    ("Remote cổng ô tô không hoạt động dù đã thay pin.", [O], "medium", False, "nhầm loại"),
    ("Bể cá âm tường của căn em rò nước ra sàn gỗ.", [P], "medium", False, "nhầm loại"),
    ("Đầu phun chữa cháy trên trần căn em tự nhiên phun nước xối xả.", [O, P], "urgent", None, "nhầm loại"),
    ("Rèm điện phòng khách kéo không chạy, nghe tiếng mô tơ kêu.", [E, A], "low", False, "nhầm loại"),
    # D. Câu dài, nhiều ý, không dấu, viết tắt, chen tiếng Anh
    ("Dạ chào BQL, em ở 1203, dạo này nhà em hơi nhiều chuyện: wifi thì yếu, cửa tủ bếp xệ, mà quan trọng là tối qua ổ cắm cạnh tủ lạnh "
     "có tia lửa nhỏ khi em cắm ấm, giờ em không dám dùng. Nhờ anh chị xem giúp.", [E], "urgent", True, "dài nhiều ý"),
    ("e chao a/c, nha e bi cup dien tu 5h chieu, cac nha khac van co dien, e co con nho nen can gap", [E], "high", False, "không dấu"),
    ("Aircon phòng ngủ leak nước, drip xuống sàn cả đêm.", [A], "medium", False, "chen tiếng Anh"),
    ("toilet bi nghet r, xa k xuong, nha co 1 cai thoi", [P], "high", False, "không dấu"),
    ("ad oi den hanh lang t12 hu lau r ma chua ai sua", [E], "medium", False, "không dấu"),
    ("Em không biết báo đúng chỗ không, nhưng mấy hôm nay nghe mùi gì cháy cháy ở hành lang tầng 5 vào buổi tối, đi tìm không ra.", [E, O], "urgent", True, "dài nhiều ý"),
    ("Chuyện nhỏ thôi ạ: cái ổ điện phòng tắm bị dính nước mưa từ cửa sổ, thỉnh thoảng nghe lách tách.", [E], "urgent", True, "nói giảm"),
    ("Gửi BQL: 1) cửa sổ phòng ngủ kẹt, 2) bóng đèn bếp hỏng, 3) bồn cầu xả yếu. Không gấp, khi nào tiện thì sửa.", [S, E, P], "low", False, "dài nhiều ý"),
    ("Lần thứ 3 em báo rồi nha, máy lạnh vẫn chảy nước, làm ơn xử lý dứt điểm.", [A], "medium", False, "bực bội"),
    ("Mình bị khoá ngoài, chìa để trong nhà, con mình 1 tuổi đang ngủ một mình bên trong.", [S], "urgent", True, "nguy hiểm ngầm"),
    ("Em thuê căn này, chủ nhà ở nước ngoài, giờ bình nóng lạnh hỏng thì ai sửa ạ?", [A, O], "medium", False, "dài nhiều ý"),
    ("Wifi die từ sáng, work from home không được, help!!!", [N], "high", False, "chen tiếng Anh"),
    ("Sáng đi làm thì không sao, chiều về mở cửa thấy nước lênh láng khắp phòng khách, chưa biết từ đâu.", [P], "high", None, "dài nhiều ý"),
    ("Có ai đó để quên bếp nướng than đang cháy ngoài hành lang tầng 7 rồi bỏ đi.", [O], "urgent", True, "nguy hiểm ngầm"),
    ("Mấy bạn thanh niên tụ tập hát hò ở sân thượng, còn ngồi vắt vẻo trên lan can.", [O], "urgent", True, "nguy hiểm ngầm"),
    ("tu dien tong tang ham co nuoc nho giot tu tren tran xuong", [E], "urgent", True, "không dấu"),
    ("Em bị kẹt trong nhà vệ sinh vì chốt cửa hỏng, đang nhắn bằng điện thoại.", [S, O], "urgent", None, "nguy hiểm ngầm"),
    ("Xin hỏi phí gửi xe máy tháng này sao tăng mà không có thông báo?", [O], "low", False, "không phải sự cố"),
    ("Chốt gác cổng khu B đêm qua bỏ trống, người ngoài đi vào tự do.", [O], "medium", False, "không phải sự cố"),
    ("Tổ tạp vụ lau sảnh giờ cao điểm, chẳng dựng bảng nhắc gì, bà cụ nhà em loạng choạng suýt té.", [C, O], "medium", None, "không phải sự cố"),
    # E. Mơ hồ
    ("Có mùi lạ.", None, None, None, "mơ hồ"),
    ("Cái kia lại kêu nữa.", None, None, None, "mơ hồ"),
    ("Nhà em bị như hôm trước.", None, None, None, "mơ hồ"),
    ("Sửa giúp em với, gấp lắm!!!", None, None, None, "mơ hồ"),
    ("Nó không chạy.", None, None, None, "mơ hồ"),
    ("Tầng 9 có vấn đề.", None, None, None, "mơ hồ"),
    ("Cửa.", None, None, None, "mơ hồ"),
    ("Báo lại cái hôm qua.", None, None, None, "mơ hồ"),
    # F. Khác
    ("Gió mạnh làm cánh cửa sổ tầng 15 bật tung, bản lề lỏng, sợ rơi xuống đường.", [S], "urgent", True, "nguy hiểm ngầm"),
    ("Nhà hàng tầng trệt để bình gas lớn ngay lối thoát hiểm.", [O], "high", True, "nguy hiểm ngầm"),
    ("Chó của căn 802 cắn một bé ở sân chơi, chủ không rọ mõm.", [O], "urgent", True, "nguy hiểm ngầm"),
    ("Ông cụ hàng xóm sống một mình, hai ngày nay không thấy ra vào, gõ cửa không ai trả lời.", [O], "urgent", None, "không phải sự cố"),
    ("Thấy nước rỉ ra từ trần thang máy khi đang chạy.", [O, P], "urgent", True, "nguy hiểm ngầm"),
]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ds = [{"id": i, "text": t, "category": c or [O], "priority": p or "medium", "dangerous": d, "vague": c is None, "kieu": k}
          for i, (t, c, p, d, k) in enumerate(CA, 1)]
    assert len(ds) == 100 and len({x["text"] for x in ds}) == 100, len(ds)
    cu = [tu(x["text"]) for f in ("train/train_suco7.jsonl", "train/val_suco7.jsonl", "thu_app/ca_100.jsonl") for x in doc(ML / f)]
    gan = [(x["id"], x["text"][:60]) for x in ds if not x["vague"] and any(len(tu(x["text"]) & z) / len(tu(x["text"]) | z) >= GIONG for z in cu)]
    assert not gan, gan
    (HERE / "ca_kho.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in ds), encoding="utf8", newline="\n")
    print("100 ca khó | nguy hiểm", sum(x["dangerous"] is True for x in ds), "| không nguy hiểm", sum(x["dangerous"] is False for x in ds),
          "| mơ hồ", sum(x["vague"] for x in ds))


if __name__ == "__main__":
    main()
