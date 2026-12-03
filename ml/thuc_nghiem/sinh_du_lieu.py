"""Sinh bộ thực nghiệm 1.000 dòng từ 250 tình huống gốc × 4 cách viết. Chạy lại luôn ra cùng một bộ (hạt giống cố định).

Cách viết: chuẩn | không dấu | viết tắt | dài dòng. Kèm lựa chọn của cư dân (loại, mức) để kiểm quy tắc "chỉ nâng, không hạ".
Kiểm luôn: đủ dòng, nhãn hợp lệ, không trùng, không giống câu đã dùng để huấn luyện hay đánh giá trước đó.
"""
import json
import random
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ML = HERE.parent
LOAI = {"plumbing", "electrical", "appliance", "structural", "cleaning", "pest", "network", "other"}
MUC = ["low", "medium", "high", "urgent"]
NOI = {"dien", "nuoc", "maylanh", "moc", "nhomkinh", "ql"}
TAT = [(r"\bkhông\b", "ko"), (r"\bđược\b", "dc"), (r"\bnước\b", "nc"), (r"\bphòng\b", "p."), (r"\bnhà em\b", "nhà e"),
       (r"\bem\b", "e"), (r"\brồi\b", "r"), (r"\bvới\b", "vs"), (r"\bquá\b", "wá"), (r"\bgì\b", "j"), (r"\bngười\b", "ng"),
       (r"\bban quản lý\b", "bql"), (r"\bnhờ\b", "nhờ ad"), (r"\btrong\b", "trg"), (r"\bnhiều\b", "nhìu")]
MO_DAU = ["Chào ban quản lý, em là cư dân ở đây được hơn một năm.", "Dạ chào anh chị, em nhắn để nhờ hỗ trợ.",
          "Em chào ban quản lý ạ, cuối tuần chúc anh chị vui vẻ.", "Kính gửi ban quản lý, gia đình em xin phản ánh như sau."]
KET = ["Em ở nhà buổi chiều, anh chị qua lúc nào cứ gọi trước giúp em.", "Cảm ơn anh chị đã hỗ trợ cư dân.",
       "Nếu cần thêm thông tin thì nhắn lại cho em.", "Rất mong ban quản lý phản hồi, em cảm ơn."]


def bo_dau(s):
    s = s.lower().replace("đ", "d")
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def viet_tat(s):
    s = s[0].lower() + s[1:]
    for a, b in TAT:
        s = re.sub(a, b, s, flags=re.I)
    return "ad ơi " + s.rstrip(".") + " ạ"


def doc():
    for line in (HERE / "tinh_huong.txt").read_text(encoding="utf8").splitlines():
        if line.strip() and not line.startswith("#"):
            loai, muc, nguy, mo, noi, text = (x.strip() for x in line.split("|"))
            loai, noi = loai.split(","), noi.split(",")
            assert set(loai) <= LOAI and muc in MUC and nguy in "TFN" and mo in "V-" and set(noi) <= NOI, line
            yield loai, muc, nguy, mo, noi, text


def tu(s):
    return set(re.findall(r"\w+", bo_dau(s)))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    rnd = random.Random(20261129)
    goc = list(doc())
    assert len(goc) == 250, len(goc)
    rows = []
    for k, (loai, muc, nguy, mo, noi, text) in enumerate(goc, 1):
        dai = f"{MO_DAU[k % 4]} {text} {KET[(k // 4) % 4]}"
        for cach, t in (("chuan", text), ("khong_dau", bo_dau(text).rstrip(".")), ("viet_tat", viet_tat(text)), ("dai_dong", dai)):
            # 10% cư dân tự chọn loại (đúng loại, vì loại người dùng chọn phải được giữ); mức tự chọn để kiểm "chỉ nâng".
            tu_chon = loai[0] if mo == "-" and loai[0] != "other" and rnd.random() < 0.10 else "other"
            muc_chon = rnd.choices(["low", "medium", "high"], [2, 6, 2])[0]
            rows.append({"id": len(rows) + 1, "goc": k, "cach_viet": cach, "text": t, "category": loai, "priority": muc,
                         "dangerous": {"T": True, "F": False, "N": None}[nguy], "vague": mo == "V", "noi_nhan": noi,
                         "cu_dan_chon_loai": tu_chon, "cu_dan_chon_muc": muc_chon})
    assert len(rows) == 1000 and len({r["text"] for r in rows}) == 1000
    cu = [(f, json.loads(x)["text"]) for f in ("train/train.jsonl", "train/val.jsonl", "test_cases.jsonl", "probe_cases.jsonl")
          for x in (ML / f).read_text(encoding="utf8").splitlines() if x.strip()]
    kho = [(f, t, tu(t)) for f, t in cu]
    giong = []
    for k, g in enumerate(goc, 1):
        a = tu(g[5])
        diem, f, t = max((len(a & b) / len(a | b), f, t) for f, t, b in kho if b)
        giong.append((diem, k, g[5], f, t))
    giong.sort(reverse=True)
    print("giống nhất với dữ liệu cũ (Jaccard theo từ):")
    for d, k, g, f, t in giong[:6]:
        print(f"  {d:.2f} #{k} {g} <- {f}: {t}")
    print("số tình huống giống >= 0,6:", sum(d >= 0.6 for d, *_ in giong))
    assert giong[0][0] < 0.6, "còn tình huống quá giống dữ liệu dạy hoặc dữ liệu đánh giá cũ"
    print("loại:", Counter(g[0][0] for g in goc), "mức:", Counter(g[1] for g in goc), "nguy hiểm:", Counter(g[2] for g in goc))
    (HERE / "bo_1000.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf8")
    for r in rows[:4] + rows[-4:]:
        print(" ", r["cach_viet"], "|", r["text"])


if __name__ == "__main__":
    main()
