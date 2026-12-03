"""Bộ train suco7 = suco6 + câu mẫu về nguy cơ điện trong căn hộ (ổ cắm, thiết bị có mùi khét, tia lửa, nước gần điện),
vì suco6 bỏ sót loại này. Có cả câu điện không nguy hiểm để mô hình không báo động giả.

    python build_suco7.py   -> train_suco7.jsonl, val_suco7.jsonl
"""
import json
from pathlib import Path

from build_suco6 import GIONG, doc, ghi, tu

HERE = Path(__file__).resolve().parent
ML = HERE.parent
E, A = "electrical", "appliance"
# (câu cư dân, loại, mức, nguy hiểm, tóm tắt)
CAU = [
    ("Công tắc đèn phòng khách bấm vào thấy tê tê tay, chắc do tay em ướt thôi nhưng cứ báo cho chắc.", E, "urgent", True, "Bấm công tắc đèn phòng khách bị tê tay."),
    ("Phích cắm máy sấy tóc cắm vào ổ thấy nóng hổi, mùi hơi khét, chắc dùng lâu quá.", E, "urgent", True, "Phích cắm máy sấy tóc nóng và có mùi khét."),
    ("Nhà em có mùi khét thoang thoảng ở góc tường cạnh tủ lạnh, không thấy khói, chưa biết từ đâu.", E, "urgent", True, "Mùi khét ở góc tường cạnh tủ lạnh, chưa rõ nguồn."),
    ("Ấm siêu tốc đang đun thì kêu tạch một cái, đế ấm bốc mùi nhựa cháy, em rút điện rồi.", A, "urgent", True, "Đế ấm siêu tốc kêu tạch và bốc mùi nhựa cháy."),
    ("Máy giặt đang vắt thì có tia lửa ở phía sau, giờ em không dám bật lại.", A, "urgent", True, "Máy giặt có tia lửa phía sau khi đang vắt."),
    ("Bình nóng lạnh trong nhà tắm sờ vỏ thấy rần rần, con em tắm xong kêu bị giật nhẹ.", A, "urgent", True, "Bình nóng lạnh rò điện, trẻ bị giật nhẹ khi tắm."),
    ("Dây nguồn quạt cây bị chuột gặm hở lõi đồng, nhà có trẻ nhỏ hay bò quanh đó.", E, "high", True, "Dây nguồn quạt bị chuột gặm hở lõi, gần chỗ trẻ chơi."),
    ("Ổ điện âm tường trong phòng ngủ bị cháy xém một lỗ, đen một mảng.", E, "urgent", True, "Ổ điện phòng ngủ bị cháy xém đen."),
    ("Tủ lạnh chạy kêu lụp bụp, phía sau lưng tủ bốc mùi khen khét.", A, "urgent", True, "Tủ lạnh kêu lụp bụp, phía sau có mùi khét."),
    ("Bếp từ vừa bật thì nghe bụp, mặt bếp tắt ngóm, có mùi khét bay ra.", A, "urgent", True, "Bếp từ nổ bụp rồi tắt, có mùi khét."),
    ("Cục nóng máy lạnh ngoài lô gia có khói trắng bốc lên, em đã tắt máy.", A, "urgent", True, "Cục nóng máy lạnh bốc khói trắng."),
    ("Mưa hắt vào làm ướt hết công tắc với ổ điện gần cửa sổ phòng khách.", E, "high", True, "Công tắc và ổ điện gần cửa sổ bị mưa làm ướt."),
    ("Rò nước từ máy lạnh chảy dọc tường xuống đúng ổ cắm bên dưới.", E, "high", True, "Nước máy lạnh chảy xuống ổ cắm bên dưới."),
    ("Sàn nhà vệ sinh ngập nước mà ổ cắm máy giặt đặt sát sàn, nước gần tới ổ rồi.", E, "urgent", True, "Nhà vệ sinh ngập, nước sắp tới ổ cắm máy giặt."),
    ("Đèn ngủ trong phòng con em nóng đến mức chảy cả chụp nhựa.", E, "urgent", True, "Đèn ngủ quá nóng làm chảy chụp nhựa."),
    ("Cầu dao tổng trong nhà cứ chạm vào là nóng và có tiếng rè rè.", E, "urgent", True, "Cầu dao tổng nóng và kêu rè rè."),
    ("Nồi cơm điện đang nấu tự nhiên xì khói đen ở dưới đáy.", A, "urgent", True, "Nồi cơm điện xì khói đen dưới đáy."),
    ("Quạt trần phòng khách quay thì có mùi khét và tiếng lạch cạch, thỉnh thoảng thấy chớp sáng trong hộp quạt.", E, "urgent", True, "Quạt trần có mùi khét và chớp sáng trong hộp quạt."),
    ("Ổ cắm kéo dài cắm nhiều đồ quá, giờ vỏ nó phồng lên và ngả màu vàng.", E, "urgent", True, "Ổ cắm kéo dài quá tải, vỏ phồng và ngả vàng."),
    ("Tivi đang xem thì tắt phụt, sau lưng tivi có mùi khét nhẹ, chắc hỏng nguồn thôi.", A, "urgent", True, "Tivi tắt đột ngột, phía sau có mùi khét."),
    ("Máy sấy quần áo chạy được nửa tiếng thì tỏa mùi khét, cửa máy rất nóng.", A, "urgent", True, "Máy sấy quần áo tỏa mùi khét, cửa máy rất nóng."),
    ("Sạc xe đạp điện để ở hành lang tầng 9 đang cắm thì pin phồng và bốc mùi.", E, "urgent", True, "Pin xe đạp điện đang sạc ở hành lang tầng 9 bị phồng, bốc mùi."),
    ("Chỗ nối dây điện sau tủ bếp quấn băng keo đã bong, lòi dây đồng ra ngoài.", E, "high", True, "Mối nối dây điện sau tủ bếp bong băng keo, hở dây đồng."),
    ("Đèn hành lang tầng 3 bị nước dột từ trên chảy vào, đèn chớp tắt liên tục và kêu xèo xèo.", E, "urgent", True, "Nước dột vào đèn hành lang tầng 3, đèn chớp và kêu xèo xèo."),
    ("Ổ cắm cạnh bồn rửa bát bị nước bắn vào thường xuyên, hôm nay cắm vào thì nghe lách tách.", E, "urgent", True, "Ổ cắm cạnh bồn rửa bát bị nước bắn, kêu lách tách."),
    ("Máy hút mùi bật lên là ra mùi khét, có lúc thấy khói mỏng.", A, "urgent", True, "Máy hút mùi có mùi khét và khói mỏng khi bật."),
    ("Lò nướng đang dùng thì cầu dao nhảy, mở cửa lò ra thấy thanh nhiệt bị đứt cháy đen.", A, "urgent", True, "Lò nướng làm nhảy cầu dao, thanh nhiệt đứt cháy đen."),
    ("Em đụng vào vỏ máy giặt thì bị giật, chân em lúc đó đang đứng trên sàn ướt.", A, "urgent", True, "Vỏ máy giặt rò điện, chạm vào bị giật."),
    ("Mặt nạ ổ cắm phòng khách bị vỡ một góc, nhìn thấy cả lá đồng bên trong.", E, "high", True, "Mặt ổ cắm phòng khách vỡ, hở lá đồng bên trong."),
    ("Bật điều hòa một lúc thì nghe tiếng nổ nhỏ ở dàn lạnh, có mùi khét, em tắt rồi.", A, "urgent", True, "Dàn lạnh điều hòa nổ nhỏ và có mùi khét."),
    ("Ổ cắm trong phòng ngủ cắm sạc điện thoại qua đêm, sáng ra thấy chỗ lỗ cắm bị ố đen.", E, "urgent", True, "Lỗ cắm ổ điện phòng ngủ bị ố đen sau khi sạc qua đêm."),
    ("Dây điện chạy trên trần thạch cao bị chuột cắn, thỉnh thoảng đèn tắt và có mùi khét.", E, "urgent", True, "Dây điện trên trần bị chuột cắn, đèn tắt và có mùi khét."),
    ("Phòng tắm có ổ cắm sát vòi sen, nước tắm bắn vào suốt, không có nắp che.", E, "high", True, "Ổ cắm phòng tắm sát vòi sen, bị nước bắn, không có nắp."),
    ("Đồng hồ điện căn hộ ở hành lang có tiếng tách tách và chớp sáng bên trong.", E, "urgent", True, "Đồng hồ điện căn hộ kêu tách tách và chớp sáng."),
    ("Máy lọc nước bị rò nước lênh láng ra sàn ngay chỗ cắm điện của nó.", E, "high", True, "Máy lọc nước rò nước ra sàn ngay chỗ cắm điện."),
    ("Bình nước nóng kêu sôi ùng ục dù đã tắt, van an toàn xì hơi nóng.", A, "urgent", True, "Bình nước nóng sôi ùng ục khi đã tắt, van xì hơi."),
    ("Hôm qua cắm bàn là thì ổ điện tóe lửa một cái, nay vẫn dùng bình thường, báo để ban quản lý biết thôi.", E, "urgent", True, "Ổ điện tóe lửa khi cắm bàn là."),
    ("Không gấp đâu ạ, chỉ là dây điện máy giặt bị nứt vỏ, thấy lõi bên trong, nhà em vẫn dùng.", E, "high", True, "Dây điện máy giặt nứt vỏ, hở lõi."),
    ("Cầu dao nhà em mấy hôm nay hay nhảy, lúc nãy gạt lên thì thấy lóe sáng trong hộp.", E, "urgent", True, "Cầu dao hay nhảy, lóe sáng trong hộp khi gạt lên."),
    ("Bóng đèn phòng bếp vỡ còn trơ đui, em định tự thay nhưng chạm vào đui thì bị giật.", E, "urgent", True, "Đui đèn phòng bếp hở điện, chạm vào bị giật."),
    # Điện hỏng nhưng không nguy hiểm.
    ("Bóng đèn tuýp phòng ngủ bị cháy, không sáng nữa, nhờ thay giúp.", E, "medium", False, "Bóng đèn tuýp phòng ngủ không sáng, cần thay."),
    ("Công tắc đèn nhà vệ sinh bị kẹt, phải ấn mạnh mới bật được.", E, "low", False, "Công tắc đèn nhà vệ sinh bị kẹt."),
    ("Mặt ổ cắm cạnh giường bị trầy và lệch, vẫn dùng được.", E, "low", False, "Mặt ổ cắm cạnh giường trầy, lệch."),
    ("Tủ lạnh chạy êm nhưng ngăn mát không lạnh, đồ ăn bị chua.", A, "medium", False, "Ngăn mát tủ lạnh không lạnh."),
    ("Máy giặt kêu to khi vắt, rung mạnh, không có mùi gì lạ.", A, "medium", False, "Máy giặt kêu to và rung mạnh khi vắt."),
    ("Đèn hành lang tầng 7 tắt một bóng, cuối hành lang hơi tối.", E, "medium", False, "Một bóng đèn hành lang tầng 7 không sáng."),
    ("Bình nóng lạnh bật lâu mà nước chỉ hơi ấm.", A, "medium", False, "Bình nóng lạnh làm nước không đủ nóng."),
    ("Điều hòa phòng ngủ chạy nhưng không mát, quạt vẫn thổi.", A, "medium", False, "Điều hòa phòng ngủ chạy nhưng không mát."),
    ("Quạt hút nhà tắm quay yếu và kêu ồn.", E, "low", False, "Quạt hút nhà tắm quay yếu, kêu ồn."),
    ("Bếp từ báo lỗi E1 rồi tự tắt, không có mùi hay khói gì.", A, "medium", False, "Bếp từ báo lỗi E1 và tự tắt."),
]


def main():
    moi = [{"text": t, "category": c, "handler": "technician", "priority": p, "is_dangerous": d, "need_more_info": False,
            "follow_up_question": "", "summary": s} for t, c, p, d, s in CAU]
    # Không câu mới nào gần trùng câu thử (ba bộ cũ, 500 câu thật giữ lại) hay câu đã có trong train.
    thu = [tu(x["text"]) for f in ("test_cases.jsonl", "probe_cases.jsonl", "thuc_nghiem/bo_1000.jsonl", "thuc_te/bo_giu_lai.jsonl")
           for x in doc(ML / f)]
    train6, val6 = doc(HERE / "train_suco6.jsonl"), doc(HERE / "val_suco6.jsonl")
    cu = [tu(x["text"]) for x in train6 + val6]
    gan = [x["text"][:70] for x in moi if any(len(tu(x["text"]) & z) / len(tu(x["text"]) | z) >= GIONG for z in thu + cu)]
    assert not gan, gan
    assert len({x["text"] for x in moi}) == len(moi) and all(len(x["summary"].split()) <= 20 for x in moi)
    val_moi = moi[::10]                                         # 6 câu cho tập val, còn lại vào train
    train = train6 + [x for x in moi if x not in val_moi]
    ghi(HERE / "train_suco7.jsonl", train)
    ghi(HERE / "val_suco7.jsonl", val6 + val_moi)
    print("câu mới", len(moi), "nguy hiểm", sum(x["is_dangerous"] for x in moi), "| train", len(train), "val", len(val6) + len(val_moi))


if __name__ == "__main__":
    main()
