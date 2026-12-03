"""Ghi nhãn mới (gan_nhan + sua_nhan) vào bo_thuc_te.jsonl, GIỮ NGUYÊN id và nội dung để kết quả đã chạy vẫn khớp."""
import json
import re
import sys
from collections import Counter
from pathlib import Path

import sua_nhan
from gan_nhan import nhan

sys.stdout.reconfigure(encoding="utf-8")
# Đèn ngoài đường hỏng: nhận Điện hoặc Khác, như bộ 120 câu (nhóm quyết ngày 01/12/2026, sau khi đã chấm).
DEN = re.compile("đèn|điện đường|chiếu sáng|bóng điện")
TRONG_NHA = re.compile("hành lang|cầu thang|nhà vệ sinh|trong nhà|căn hộ")
F = Path(__file__).resolve().parent / "bo_thuc_te.jsonl"
cu = [json.loads(x) for x in F.read_text(encoding="utf8").splitlines()]
ra, doi, da = [], Counter(), sua_nhan.bang(False)
for x in cu:
    y = nhan(x["tieu_de"], x["ma"])
    if y is None:
        doi["bỏ"] += 1
        continue
    loai = y[0]
    if loai == ["electrical"] and y[2] is not True and DEN.search(x["text"].lower()) and not TRONG_NHA.search(x["text"].lower()):
        loai = ["electrical", "other"]
    moi = {"category": loai, "priority": y[1], "dangerous": y[2]}
    doi["đổi nhãn" if any(x[k] != v for k, v in moi.items()) else "giữ"] += 1
    ra.append({**x, **moi, "da_sua_nhan": x["ma"] in da})
F.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in ra), encoding="utf8")
print(len(cu), "->", len(ra), dict(doi), Counter(x["priority"] for x in ra), Counter(x["dangerous"] for x in ra), "dòng sửa tay", sum(x["da_sua_nhan"] for x in ra))
