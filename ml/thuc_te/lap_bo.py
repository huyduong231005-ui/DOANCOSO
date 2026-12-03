"""Lập bộ phản ánh thật từ phan_anh.jsonl: làm sạch, che lại thông tin, bỏ bài trùng hoặc quá ngắn, gắn nhãn đề xuất.
Ra bo_thuc_te.jsonl (cùng khuôn với các bộ ca khác để run_test.py và chay_qua_ung_dung.py đọc được)."""
import json
import re
import sys
from collections import Counter
from pathlib import Path

import sua_nhan
from gan_nhan import nhan
from lay_phan_anh import che

HERE = Path(__file__).resolve().parent
DA_RA = sua_nhan.bang()


def sach(s):
    s = che(s)
    s = re.sub(r"(?i)^(kính gửi|kính chào|xin chào|thưa)[^.,:]{0,60}[.,:]\s*", "", s)
    s = re.sub(r"\s*\[số\]\s*(?:\d\s*)+$|\s+(?:\d\s+)+\d\s*$", "", s)          # số thứ tự ảnh ở cuối bài
    return s.strip()[:1500]                                                    # ô mô tả của ứng dụng nhận tối đa 2000


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ra, da = [], set()
    for x in (json.loads(l) for l in (HERE / "phan_anh.jsonl").read_text(encoding="utf8").splitlines()):
        y = nhan(x["tieu_de"], x["ma"])
        t = sach(x["noi_dung"] or "")
        khoa = re.sub(r"\W", "", t.lower())[:120]
        if not y or len(t) < 25 or khoa in da:
            continue
        da.add(khoa)
        loai, muc, nguy = y
        ra.append({"id": len(ra) + 1, "ma": x["ma"], "text": t, "category": loai, "priority": muc, "dangerous": nguy, "vague": False,
                   "tieu_de": che(x["tieu_de"]), "chuyen_muc": x["chuyen_muc"], "co_quan": x["co_quan"], "ngay": x["ngay"], "duong_dan": x["duong_dan"],
                   "noi_nhan": [], "chung_cu": bool(re.search("chung cư|căn hộ|toà nhà|tòa nhà|cư dân", (x["tieu_de"] + " " + t).lower())),
                   "da_sua_nhan": x["ma"] in DA_RA, "cu_dan_chon_loai": "other", "cu_dan_chon_muc": "medium"})
    (HERE / "bo_thuc_te.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in ra), encoding="utf8")
    print(len(ra), Counter("/".join(r["category"]) for r in ra), Counter(r["priority"] for r in ra), Counter(r["dangerous"] for r in ra))
    print("dài trung bình", sum(len(r["text"]) for r in ra) // max(1, len(ra)), "ký tự; còn sót số điện thoại/email:",
          sum(bool(re.search(r"(?:0|\+84)\d{8,10}|@\w+\.", r["text"])) for r in ra))
    for r in ra[::max(1, len(ra) // 8)]:
        print("-", r["priority"], r["category"], "|", r["text"][:170])


if __name__ == "__main__":
    main()
