"""Lập bộ train thêm câu thật cho suco6. Không đụng train.jsonl, val.jsonl của suco5.

    python build_suco6.py
    -> train_suco6.jsonl, val_suco6.jsonl          (câu cũ + câu thật)
    -> ../thuc_te/bo_giu_lai.jsonl                 (câu thật giữ riêng để thử, không có trong train)
"""
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ML = HERE.parent
sys.path[:0] = [str(ML / "thuc_te"), str(ML / "thuc_nghiem")]
from cham_thuc_te import che_them  # noqa: E402

SEED, GIU_LAI, DAI_TOI_DA, GIONG = 6, 500, 500, 0.45
# Trần số câu mỗi nhóm để chuyện ngoài phố không lấn át chung cư.
TRAN = {"đèn": 110, "rác": 110, "ồn": 70, "nước": 130, "nắp": 60, "dây": 70, "cây": 40, "chó": 25}
DEN = re.compile(r"đèn|điện đường|chiếu sáng|bóng điện")
# Câu cũ gắn ngược quy ước "đèn khu vực chung hỏng là Điện": sửa trong bộ suco6, bộ suco5 giữ nguyên.
DEN_CU = re.compile(r"đèn (đường|sân)|den (duong|san)")


def doc(p):
    return [json.loads(x) for x in p.read_text(encoding="utf8").splitlines() if x.strip()]


def ghi(p, ds):
    p.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in ds), encoding="utf8", newline="\n")


def tu(t):
    return set(re.sub(r"\[[^]]*\]|[^\w\s]", " ", t.lower()).split())


def nhom_trung(ds):
    """Gom các bài phản ánh lại cùng một việc (giống chữ từ GIONG trở lên) để chúng nằm cùng một phía."""
    cha = list(range(len(ds)))

    def goc(i):
        while cha[i] != i:
            cha[i] = cha[cha[i]]
            i = cha[i]
        return i
    td = [tu(re.sub(r"\(?lần \d+\)?", "", x["tieu_de"].lower())) for x in ds]
    nd = [tu(x["text"]) for x in ds]
    for i in range(len(ds)):
        for j in range(i):
            def gion(a, b):
                return len(a & b) / max(1, len(a | b))
            if gion(nd[i], nd[j]) >= GIONG or gion(td[i], td[j]) >= 0.7:
                cha[goc(i)] = goc(j)
    ra = {}
    for i in range(len(ds)):
        ra.setdefault(goc(i), []).append(i)
    return list(ra.values())


def mot_loai(x):
    """Chọn một loại trong các loại được chấp nhận, theo quy ước của bộ train cũ."""
    c, t = x["category"], x["text"].lower()
    if {"plumbing", "structural"} <= set(c):                      # nắp cống, hố ga
        return "structural"
    if set(c) >= {"cleaning", "plumbing"}:                        # nước thải có mùi: chảy, tràn, tắc là nước, còn lại là vệ sinh
        return "plumbing" if re.search("chảy|tràn|tắc|ngập|đọng|thoát|xả nước|rò", t) else "cleaning"
    if c[0] == "cleaning" and re.search("chó.{0,12}(thả|cắn|rượt|phóng)|thả rông|nuôi (chó|mèo)", t) and "other" in c:
        return "other"
    return c[0]


def noi_nhan(loai, t):
    co_dinh = {"cleaning": "cleaning_team", "pest": "pest_control", "network": "network_provider"}
    if loai in co_dinh:
        return co_dinh[loai]
    if loai != "other":
        return "technician"
    if re.search(r"ồn|karaoke|nhạc|hát|chó|mèo|trộm|đậu xe|đỗ xe|loa", t):
        return "security"
    return "building_engineering" if re.search(r"\bcây\b|thang máy|cháy chữa|pccc|phòng cháy", t) else "management"


def chu_de(x, loai):
    t = x["text"].lower()
    if loai == "electrical" and DEN.search(t):
        return "đèn"
    if loai == "structural":
        return "nắp"
    if loai == "network":
        return "dây"
    if loai == "plumbing":
        return "nước"
    if loai == "cleaning":
        return "rác"
    if loai == "other":
        return "ồn" if re.search("ồn|karaoke|nhạc|hát|loa", t) else "cây" if re.search(r"\bcây\b", t) else "chó" if "chó" in t else "khác"
    return "khác"


def tom_tat(tieu_de, loai, t):
    """Tiêu đề của cổng, bỏ lời kiến nghị, số lần, địa chỉ."""
    s = che_them(tieu_de)
    s = re.sub(r"\s*\(?lần \d+\)?|\s\d+\s*$", "", s)
    s = re.sub(r"(?i)^(tiếp tục |tái diễn )?(kiến nghị|phản ánh|đề nghị|xin|yêu cầu)\s+(về |việc |tình trạng |kiểm tra,? ?(và )?|xử lý |khắc phục )*", "", s)
    s = re.split(r"\s+(?:tại|ở|trước|đối diện|gần|trên đường|đường|kiệt|số nhà|ngã ba|ngã tư)\s+(?=\S)", s, maxsplit=1)[0]
    s = re.sub(r"\[[^]]*\]", "", s)
    s = re.sub(r"\s+", " ", s).strip(" .,-–")
    s = s[:1].upper() + s[1:]
    w = s.split()
    hong = (len(w) < 4 or len(w) > 18 or len(w[-1]) < 3 or s.endswith((" ra", " lên", " tuyến", " giữa", " đầu", " nằm", " không báo")) or re.match(YEU_CAU_, s)
            or any(x[:1].isupper() for x in w[1:]) or "(" in s)
    return mau_tom_tat(loai, t) if hong else s + "."


YEU_CAU_ = ("Kiểm tra|Dọn|Thu |Cắt|Bổ sung|Nạo|Di dời|Bó|Trồng|Làm|Lắp|S[ửữ]a|Mở|Nâng|Đấu|Khắc phục|Khơi|Bật|Xử lý|Hoàn|Phát quang|Việc|Thay đổi|Có biện|Dời|Vệ sinh|Sắp|"
            "Bất cập|Tình trạng|Chặt|Đặt|Chuyển|Hat |Năp |Đổ sập|Tiếp diễn|Tái diễn|Vẫn|Chưa")
# (mẫu chữ, tóm tắt) theo thứ tự ưu tiên của từng loại; mục cuối là mặc định.
MAU = {
    "electrical": [("rò (rỉ )?điện|nhiễm điện|điện giật|giật điện|chạm mạch", "Thiết bị điện bị rò điện."), ("(trụ|cột).{0,30}(nghiêng|đổ|cong|sụt|gãy)", "Trụ điện nghiêng, có nguy cơ đổ."),
                   ("tủ điện|hộp|đồng hồ|aptomat|thùng", "Tủ điện, đồng hồ điện hư hỏng hoặc mất nắp."), ("mất điện|cúp điện|điện cúp|không có điện", "Mất điện nhiều lần."),
                   ("chập|cháy", "Dây điện có nguy cơ chập cháy."), ("dây", "Dây điện hư hỏng, sà thấp gây nguy hiểm."), ("", "Thiết bị điện hư hỏng.")],
    "plumbing": [("(vỡ|bể).{0,25}ống|ống.{0,25}(vỡ|bể)", "Vỡ ống nước."), ("rò|rỉ nước|phun trào", "Rò rỉ nước."), ("mất nước|không có nước|nước sạch|chưa có nước|cấp nước|hệ thống điện, nước", "Không có nước sinh hoạt."),
                 ("hầm cầu|bể rút|bể phốt", "Nước hầm cầu chảy ra ngoài, bốc mùi hôi."), ("tắc|nghẹt|nghẽn|bít|chắn|khơi thông|lấp", "Cống thoát nước bị tắc."),
                 ("xả nước|xả thải|nước thải|nước sinh hoạt ra|chảy ra", "Nước thải xả ra ngoài gây ô nhiễm."), ("ngập|ứ|đọng|không có (ống|cống|hệ thống)|thoát nước", "Ngập, đọng nước do thoát nước kém."),
                 ("", "Hệ thống cấp thoát nước hư hỏng.")],
    "structural": [("lan can", "Lan can hỏng hoặc thiếu, dễ té ngã."), ("tường", "Tường nghiêng, có nguy cơ sập."), ("thấm|dột", "Trần bị thấm dột."), ("đập|đào móng|phá", "Đập phá kết cấu trái phép."),
                   ("(mất|không có|chưa có|thiếu|chưa lắp|không đậy|không che).{0,25}(nắp|hố|cống)|nắp.{0,30}(mất|không có|chưa lắp|không đậy)", "Nắp cống, hố ga bị mất."),
                   ("nắp|hố ga|cống|đan", "Nắp cống, hố ga hư hỏng."), ("hố|sụt|lún|sập|sụp", "Mặt nền bị sụt lún, có hố sâu."), ("", "Kết cấu hư hỏng.")],
    "cleaning": [("đốt|khói", "Khói gây ô nhiễm không khí."), ("nhà vệ sinh", "Nhà vệ sinh công cộng bẩn hoặc không dùng được."), ("bụi|đất đá|cát|vật liệu|xây dựng|xà bần|giải hạ|dải hạ", "Vật liệu, rác xây dựng gây bụi bẩn."),
                 ("cành|cây", "Cành cây, rác chưa được thu dọn."), ("mùi|hôi|thối", "Mùi hôi, ô nhiễm ảnh hưởng người dân."), ("thùng rác", "Thùng rác đặt sai chỗ, gây mất vệ sinh."), ("", "Rác bừa bãi, chưa được thu gom.")],
    "network": [("đứt", "Dây mạng, dây viễn thông bị đứt."), ("sà|thấp|thòng|lòng thòng|lơ lửng|rơi", "Dây mạng, dây viễn thông sà thấp."), ("", "Dây mạng, dây viễn thông chằng chịt.")],
    "pest": [("ong", "Có tổ ong nguy hiểm."), ("", "Côn trùng gây hại.")],
    "other": [("thang máy", "Thang máy bị hỏng."), ("karaoke|hát|nhạc|loa", "Hát karaoke, mở nhạc gây ồn."), ("ồn", "Tiếng ồn ảnh hưởng người dân."), ("chó|mèo", "Chó mèo thả rông."),
              (r"(cây|tre|cành).{0,60}(dây|điện)|cột điện", "Cây vướng vào dây điện."), (r"cây.{0,40}(đổ|ngã|gãy|nghiêng|sập)|nguy cơ", "Cây đổ hoặc có nguy cơ gãy đổ."), (r"cây|cành", "Cây xanh cần chăm sóc, cắt tỉa."),
              ("xe", "Xe đậu sai chỗ."), ("pccc|chữa cháy|báo cháy", "Hệ thống phòng cháy chữa cháy có vấn đề."), ("", None)],
}


def mau_tom_tat(loai, t):
    return next(m for p, m in MAU.get(loai, [("", None)]) if re.search(p, t))


def tom_tat_den(t):
    if re.search("chập chờn|nhấp nháy|chớp|lúc sáng lúc tắt|lúc đỏ|sáng không liên tục", t):
        return "Đèn chiếu sáng chập chờn."
    if re.search("lắp (đặt |thêm )?(bóng|đèn|hệ thống|điện)|chưa có (đèn|bóng|điện)|không có (đèn|hệ thống|bóng)|bắt (điện|bóng)", t):
        return "Đề nghị lắp thêm đèn chiếu sáng."
    if re.search("sớm|muộn|điều chỉnh|giờ bật|giờ tắt|tắt lúc|đến 2[12]h|ban ngày|lãng phí", t):
        return "Đề nghị chỉnh giờ bật, tắt đèn chiếu sáng."
    return "Đèn chiếu sáng không sáng."


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    rng = random.Random(SEED)
    ds = doc(ML / "thuc_te" / "bo_thuc_te.jsonl")
    nhom = nhom_trung(ds)
    # Câu thành viên đã tự gắn hoặc đã xem phải nằm ở phần giữ lại.
    from ra_nhan import thu_tu
    tu_gan, con = thu_tu()
    nguoi = {x["ma"] for x in tu_gan + con[:100]}
    rng.shuffle(nhom)
    nhom.sort(key=lambda g: not any(ds[i]["ma"] in nguoi for i in g))
    giu, kho = [], []
    for g in nhom:
        (giu if len(giu) < GIU_LAI or any(ds[i]["ma"] in nguoi for i in g) else kho).extend(g)

    them, bo, dem = [], Counter(), Counter()
    rng.shuffle(kho)
    from gan_chung_cu import gan
    kho.sort(key=lambda i: not gan(ds[i]["text"]))             # câu gần chung cư được lấy trước
    for i in kho:
        x = ds[i]
        loai = mot_loai(x)
        cd = chu_de(x, loai)
        tt = tom_tat_den(x["text"].lower()) if cd == "đèn" else tom_tat(x["tieu_de"], loai, x["text"].lower())
        ly_do = ("không chấm nguy hiểm" if x["dangerous"] is None else "quá dài" if len(x["text"]) > DAI_TOI_DA else "không tóm tắt được" if not tt
                 else f"đủ trần {cd}" if dem[cd] >= TRAN.get(cd, 10 ** 9) else None)
        if ly_do:
            bo[ly_do] += 1
            continue
        dem[cd] += 1
        t = che_them(x["text"]).replace("\n", " ")
        them.append({"text": re.sub(r"\s+", " ", t).strip(), "category": loai, "handler": noi_nhan(loai, t.lower()), "priority": x["priority"], "is_dangerous": x["dangerous"],
                     "need_more_info": False, "follow_up_question": "", "summary": tt})
    cu = [({**x, "category": "electrical", "handler": "technician"} if DEN_CU.search(x["text"].lower()) and "nghiêng" not in x["text"] and "nghieng" not in x["text"] else x)
          for x in doc(HERE / "train.jsonl")]
    val_cu = doc(HERE / "val.jsonl")
    rng.shuffle(them)
    n_val = round(len(them) * 0.1)
    train, val = cu + them[n_val:], val_cu + them[:n_val]
    rng.shuffle(train)
    ghi(HERE / "train_suco6.jsonl", train)
    ghi(HERE / "val_suco6.jsonl", val)
    giu_lai = sorted((ds[i] for i in giu), key=lambda x: x["id"])
    ghi(ML / "thuc_te" / "bo_giu_lai.jsonl", giu_lai)

    # Kiểm: không câu train nào trùng hay gần trùng câu giữ lại và ba bộ thử cũ.
    thu = [tu(x["text"]) for x in giu_lai] + [tu(x["text"]) for f in ("test_cases.jsonl", "probe_cases.jsonl", "thuc_nghiem/bo_1000.jsonl") for x in doc(ML / f)]
    gan_trung = [y["text"][:90] for y in them if any(len(tu(y["text"]) & z) / len(tu(y["text"]) | z) >= GIONG for z in thu)]
    assert not gan_trung, gan_trung[:5]
    assert all(len(x["summary"].split()) <= 20 and x["text"] for x in train + val)
    print("giữ lại", len(giu_lai), "| câu người đã xem nằm ở phần giữ:", len(nguoi & {x["ma"] for x in giu_lai}), "/", len(nguoi))
    print("câu thật thêm vào", len(them), dict(dem), "| bỏ", dict(bo))
    print("train", len(train), "val", len(val), "câu cũ đổi quy ước đèn", sum(a != b for a, b in zip(cu, doc(HERE / "train.jsonl"))))
    print(Counter(x["category"] for x in them), Counter((x["is_dangerous"], x["priority"]) for x in them), Counter(x["handler"] for x in them))
    for x in rng.sample(them, 45):
        print(x["category"][:5], x["handler"][:10], x["priority"], "!" if x["is_dangerous"] else "", "|", x["text"][:105], "=>", x["summary"])


if __name__ == "__main__":
    main()
