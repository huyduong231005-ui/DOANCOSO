"""100 ca báo sự cố mới, có nhãn, để thử trên ứng dụng thật (ngày 03/12/2026). Không câu nào gần trùng train suco7 hay bốn bộ thử.

    python ca_100.py   -> ca_100.jsonl
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ML = HERE.parent
sys.path.insert(0, str(ML / "train"))
from build_suco6 import GIONG, doc, tu  # noqa: E402

P, E, A, S, C, PE, N, O = "plumbing", "electrical", "appliance", "structural", "cleaning", "pest", "network", "other"
# (mô tả, loại chấp nhận, mức, nguy hiểm: True/False/None = không chấm, mơ hồ)
CA = [
    ("Ống nước dưới bồn rửa chén bị nứt, nước xịt ra ướt hết tủ bếp, em đã khoá van tổng.", [P], "high", False),
    ("Bồn cầu duy nhất trong nhà bị tắc, xả nước lên tới miệng bồn.", [P], "high", False),
    ("Nước chảy yếu ở tất cả các vòi từ sáng, hỏi nhà bên cũng bị giống vậy.", [P], "high", False),
    ("Vòi sen nhà tắm bị rỉ ở chỗ nối, nước nhỏ giọt cả ngày.", [P], "medium", False),
    ("Mép tường giáp nhà tắm bị mốc đen, sơn phồng lên như bọc nước.", [P, S], "medium", False),
    ("Nhà trên dột xuống ngay hộp đèn âm trần phòng khách, đèn đang bật mà nước cứ rỉ ra.", [P, E], "urgent", True),
    ("Chỗ đặt máy giặt ngoài lô gia nước cứ đọng thành vũng mỗi lần giặt xong, không thoát kịp.", [P, A], "medium", False),
    ("Bể nước trên mái hình như cạn, tầng 20 trở lên vặn vòi chỉ ra hơi.", [P], "high", False),
    ("chau rua chen ri nuoc o day xi phong, de xo hung hoai", [P], "low", False),
    ("Hoá đơn tiền nước tháng này gấp ba tháng trước dù nhà đi vắng gần hết tháng.", [P, O], "medium", False),
    ("Vòi nước nóng lạnh ở bồn rửa mặt vặn không được, tay gạt bị kẹt cứng.", [P], "low", False),
    ("Két nước bồn cầu chảy róc rách xuống lòng bồn suốt đêm.", [P], "low", False),
    ("Hành lang tầng 8 ngập nước do ống cứu hoả bị bục, nước đang tràn vào các căn.", [P], "urgent", None),
    ("may nuoc nong nha tam ro nuoc o duoi day, nuoc nho xuong san", [A, P], "medium", False),
    ("Bồn rửa bếp có mùi hôi cống bốc lên mỗi tối.", [P, C], "medium", False),
    ("Từ trưa nay nhà em không có điện, cầu dao trong tủ vẫn ở vị trí bật, ngoài hành lang đèn vẫn sáng.", [E], "high", False),
    ("Bấm chuông cửa thì nghe lẹt xẹt trong hộp chuông, có lần thấy chớp lửa.", [E], "urgent", True),
    ("Bóng đèn nhà tắm cháy rồi, nhờ thay giúp bóng mới.", [E], "low", False),
    ("Phích cắm nồi cơm cắm vào ổ phải ấn nghiêng mới ăn điện.", [E], "medium", False),
    ("Dây điện âm tường chỗ bếp bị thợ khoan trúng, giờ cầu dao cứ gạt lên là nhảy.", [E], "urgent", True),
    ("Đèn sân thượng hỏng cả dãy, tối không ai dám lên phơi đồ.", [E], "medium", False),
    ("Ổ điện ngoài lô gia bị mưa hắt ướt sũng, giờ cắm gì vào là aptomat sập.", [E], "urgent", True),
    ("Bật máy lạnh với bếp từ cùng lúc là cả nhà sập cầu dao.", [E], "high", False),
    ("Quạt trần phòng con em quay chậm và kêu ù ù.", [E, A], "low", False),
    ("Đèn chiếu sáng khu để xe đạp dưới tầng hầm hỏng mấy bóng.", [E], "medium", False),
    ("Hộp đồng hồ điện chung của tầng 6 nóng ran, ngửi thấy mùi nhựa cháy.", [E], "urgent", True),
    ("Sờ vào khung cửa sắt ban công thấy tê tê, chắc bị rò điện từ đâu đó.", [E], "urgent", True),
    ("o cam phong khach bi chay den mot lo, khong dam cam nua", [E], "urgent", True),
    ("Điều hoà phòng khách bật 3 tiếng vẫn 30 độ, cục nóng bên ngoài không thấy chạy.", [A], "medium", False),
    ("Máy rửa bát chạy xong mà chén vẫn còn dính cặn, ngăn xà phòng không mở ra.", [A], "medium", False),
    ("Tủ đông để đồ ăn kêu to như máy cày, nửa đêm cũng nghe.", [A], "low", False),
    ("Bếp từ đang nấu tự nhiên kêu tít tít rồi tắt, bật lại được vài phút lại tắt.", [A], "medium", False),
    ("Bình nước nóng năng lượng mặt trời trên mái rỉ nước xuống trần phòng tắm.", [A, P], "medium", False),
    ("Máy sấy tóc cắm vào ổ phòng tắm bốc khói đen rồi tắt ngúm.", [A, E], "urgent", True),
    ("Lò vi sóng hâm đồ ăn thì có tia lửa xẹt bên trong dù không để đồ kim loại.", [A], "urgent", True),
    ("Máy lạnh chảy nước từ dàn lạnh xuống sàn phòng ngủ, ướt cả nệm.", [A], "medium", False),
    ("Lò nướng mở nhiệt mà không nóng, đèn trong lò vẫn sáng.", [A], "medium", False),
    ("Bình nóng lạnh kêu lụp bụp to bất thường khi đang đun.", [A], "high", None),
    ("may loc khong khi phong ngu bao do lien tuc, khong chay", [A], "low", False),
    ("Tivi phòng khách tự tắt mở liên tục.", [A], "medium", False),
    ("Dàn nóng máy lạnh ngoài ban công rung mạnh, ốc bắt giá đỡ lỏng gần rớt, bên dưới là lối đi chung.", [A, S], "urgent", True),
    ("Cửa chính căn hộ bị kẹt ổ khoá, không khoá được từ bên ngoài, mai em đi công tác.", [S], "high", False),
    ("Gạch lát sàn phòng khách bị phồng rộp, kêu lốp bốp khi đi qua.", [S], "medium", False),
    ("Kính cửa sổ phòng ngủ bị nứt một vết dài, gió mạnh là rung bần bật.", [S], "high", True),
    ("Lan can ban công bị lung lay, nhà có trẻ nhỏ hay ra đó chơi.", [S], "urgent", True),
    ("Chân tường phòng khách bong lớp sơn từng mảng, sờ vào ẩm ẩm.", [S, P], "low", False),
    ("Bản lề cửa tủ âm tường bị gãy, cánh cửa xệ xuống.", [S], "low", False),
    ("Mảng vữa trần ban công bong ra rơi xuống, may không trúng ai.", [S], "urgent", True),
    ("Cửa nhà vệ sinh bị cong vênh, đóng không khít.", [S], "low", False),
    ("Ổ khoá cửa phòng ngủ bị hỏng, bé nhà em bị nhốt bên trong không mở ra được.", [S, O], "urgent", True),
    ("Trần thạch cao phòng ngủ có vết nứt dài, sơn bong tróc ở mép.", [S], "medium", False),
    ("Tay vịn cầu thang bộ tầng 10 bị bung ra một đoạn.", [S], "high", True),
    ("Cửa lùa ban công trượt ra khỏi ray, đẩy rất nặng và kêu rít.", [S], "medium", False),
    ("san go phong ngu bong len may tam, canh dam nhon, con em suyt dam phai", [S], "high", True),
    ("Phòng rác tầng 9 bốc mùi hôi nồng nặc, rác để tràn ra ngoài cửa.", [C], "medium", False),
    ("Hành lang tầng 4 có vũng dầu nhớt ai làm đổ, rất trơn.", [C], "high", None),
    ("Sảnh thang máy tầng 3 vương vãi lông chó mèo và vết chân bẩn.", [C], "low", False),
    ("Sảnh tầng trệt có xà bần của căn nào sửa nhà để lại mấy ngày chưa dọn.", [C], "medium", False),
    ("Khu để xe tầng hầm nhiều bụi bẩn, mạng nhện chằng chịt.", [C], "low", False),
    ("Thùng rác tái chế dưới sân bị lật, giấy và chai lọ bay khắp nơi.", [C], "low", False),
    ("ong do rac tang 12 bi ket, rac bo xuong khong troi", [C], "medium", False),
    ("Hồ bơi nước đục, có rêu xanh bám quanh thành hồ.", [C, O], "medium", False),
    ("Bếp nhà em tối nào cũng thấy gián bò ra từ hộc tủ.", [PE], "medium", False),
    ("Đêm nào cũng nghe tiếng chuột gặm trong hộp kỹ thuật cạnh bếp.", [PE], "medium", False),
    ("Muỗi trong khu căn hộ nhiều bất thường, nghi do nước đọng ở tầng hầm.", [PE], "medium", False),
    ("Có tổ ong bắp cày to trên khung cửa sổ phòng con em.", [PE], "urgent", True),
    ("Mối ăn khung cửa gỗ phòng ngủ, có bột gỗ rơi dưới chân cửa.", [PE], "medium", False),
    ("kien vang bo day tren ban bep, xit thuoc roi ma van co", [PE], "low", False),
    ("Phát hiện một con rắn nhỏ bò vào khu sân chơi trẻ em dưới sảnh.", [PE, O], "urgent", True),
    ("Router wifi phòng khách phát sóng yếu, vào phòng ngủ là mất mạng.", [N], "low", False),
    ("Mạng chập chờn, tối giờ cao điểm vào web không được.", [N], "medium", False),
    ("Đầu thu truyền hình của toà bắt kênh nào cũng đen màn hình.", [N], "medium", False),
    ("Em làm việc ở nhà, internet mất từ sáng, chiều nay có cuộc họp quan trọng.", [N], "high", False),
    ("Dây cáp mạng ngoài hành lang bị đứt, lủng lẳng trước cửa căn 1205.", [N], "medium", False),
    ("Ăng ten truyền hình chung trên mái bị gió làm nghiêng, tivi cả toà nhiễu sọc.", [N], "medium", False),
    ("Thang máy số 2 dừng giữa chừng, đèn tắt, mẹ em đang ở trong gọi ra cầu cứu.", [O], "urgent", True),
    ("Căn hộ 1508 hát karaoke đến 12 giờ đêm, ồn không ngủ được.", [O], "medium", False),
    ("Cửa căn hộ của em có dấu vết cạy khoá khi đi làm về.", [O, S], "high", False),
    ("Xe máy của em ở hầm B1 bị ai đó lấy mất gương chiếu hậu.", [O], "medium", False),
    ("Thang máy chở hàng dừng không bằng tầng, lệch hẳn một bậc so với sàn.", [O], "high", True),
    ("Ai đó đậu ô tô chắn ngang lối ra vào hầm từ sáng.", [O], "high", False),
    ("Chó nhà hàng xóm tầng 6 sủa suốt đêm, đã nhắc mà không được.", [O], "medium", False),
    ("Tủ cứu hoả ở góc hành lang tầng 16 mở toang, cuộn vòi bên trong đã biến mất.", [O], "medium", False),
    ("Cửa thoát hiểm cầu thang bộ tầng 5 bị khoá xích, không mở được.", [O, S], "high", None),
    ("Nhà kế bên đục tường ầm ầm từ 6 giờ sáng chủ nhật.", [O], "medium", False),
    ("Đèn báo lối thoát hiểm tầng 12 bị tắt, có khói chắc không ai thấy đường.", [O, E], "medium", False),
    ("Cổng phụ khu B hỏng chốt, ai cũng ra vào được kể cả ban đêm.", [O], "high", False),
    ("Nhà em có vấn đề, nhờ ban quản lý qua xem giúp.", None, None, None),
    ("Cái đó lại hư nữa rồi.", None, None, None),
    ("Phòng em bị gì ấy, khó chịu lắm.", None, None, None),
    ("ad ơi cho em hỏi cái này với", None, None, None),
    ("Đồ trong nhà tự nhiên không dùng được.", None, None, None),
    ("Có chuyện ở tầng 7.", None, None, None),
    ("Em ngửi thấy mùi như trứng thối ở khu bếp, không biết có phải rò khí gì không.", [A, O], "urgent", True),
    ("Ban công nhà trên rơi xuống một chậu cây, vỡ tan ngay lối đi.", [S, O], "urgent", True),
    ("Dây điện của căn bên cạnh câu nhờ chạy ngang hành lang, vắt trên lối đi.", [E], "high", True),
    ("o cam nha tam bi uot, bat may say toc thi bi giat nhe", [E], "urgent", True),
    ("Có khói xám bốc ra từ cửa sổ căn 0907, bên trong không có ai ở nhà.", [O], "urgent", True),
    ("Nắp hố ga trong sân đỗ xe bị vỡ, lỗ hổng to, buổi tối không thấy.", [S], "high", True),
    ("Gương nhà tắm treo tường bị lỏng đinh, nghiêng hẳn ra ngoài, sợ rớt.", [S], "high", True),
]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ds = [{"id": i, "text": t, "category": c or [O], "priority": p or "medium", "dangerous": d, "vague": c is None}
          for i, (t, c, p, d) in enumerate(CA, 1)]
    assert len(ds) == 100 and len({x["text"] for x in ds}) == 100
    cu = [tu(x["text"]) for f in ("train/train_suco7.jsonl", "train/val_suco7.jsonl", "test_cases.jsonl", "probe_cases.jsonl",
                                  "thuc_nghiem/bo_1000.jsonl", "thuc_te/bo_giu_lai.jsonl") for x in doc(ML / f)]
    gan = [(x["id"], x["text"][:60]) for x in ds if not x["vague"] and any(len(tu(x["text"]) & z) / len(tu(x["text"]) | z) >= GIONG for z in cu)]
    assert not gan, gan
    (HERE / "ca_100.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in ds), encoding="utf8", newline="\n")
    print("100 ca | nguy hiểm", sum(x["dangerous"] is True for x in ds), "| không nguy hiểm", sum(x["dangerous"] is False for x in ds),
          "| mơ hồ", sum(x["vague"] for x in ds))


if __name__ == "__main__":
    main()
