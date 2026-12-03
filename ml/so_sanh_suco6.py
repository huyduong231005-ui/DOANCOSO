"""Chấm suco5 và suco6 trên cùng bốn bộ, in bảng so sánh. Không bộ nào có trong train_suco6.jsonl.

    python so_sanh_suco6.py                 # cả hai mô hình, bỏ qua phần đã chạy
    python so_sanh_suco6.py qwen3-suco5     # chỉ một mô hình
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import run_test

ML = Path(__file__).resolve().parent
HOST = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
BO = {"120": "test_cases.jsonl", "200": "probe_cases.jsonl", "1000": "thuc_nghiem/bo_1000.jsonl", "thật 500": "thuc_te/bo_giu_lai.jsonl"}
CHI_SO = [("category_ok", "Đúng loại"), ("priority_ok", "Đúng mức"), ("danger_ok", "Nguy hiểm")]


def doc(p):
    return [json.loads(x) for x in p.read_text(encoding="utf8").splitlines() if x.strip()]


def chay(mo_hinh, ten):
    ra = ML / "results_suco6" / ten.replace(" ", "_").replace("ậ", "a")
    ra.mkdir(parents=True, exist_ok=True)
    f = ra / f"detail_{mo_hinh.replace(':', '_')}.jsonl"
    bo = doc(ML / BO[ten])
    if not (f.exists() and len(doc(f)) == len(bo)):
        subprocess.run([sys.executable, "run_test.py", "--models", mo_hinh, "--cases", BO[ten], "--json-mode", "--host", HOST, "--out", str(ra)],
                       cwd=ML, check=True)
    kq = {x["id"]: x["output"] for x in doc(f)}
    # chấm lại theo nhãn hiện tại
    return bo, [run_test.score_case(ca, kq[ca["id"]]) for ca in bo]


def ti_le(bo, diem, k, dk=lambda ca: True):
    v = [s[k] for ca, s in zip(bo, diem) if dk(ca) and s.get(k) is not None]
    return f"{100 * sum(v) / len(v):5.1f}% ({sum(v)}/{len(v)})" if v else "–"


def main(mo_hinh):
    sys.stdout.reconfigure(encoding="utf-8")
    kq = {(m, t): chay(m, t) for m in mo_hinh for t in BO}
    for t in BO:
        print(f"\n== Bộ {t}")
        for k, ten in CHI_SO:
            for ten2, dk in ([(ten, lambda ca: True)] if k != "danger_ok" else [("Phát hiện nguy hiểm", lambda ca: ca["dangerous"] is True),
                                                                               ("Không báo động giả", lambda ca: ca["dangerous"] is False)]):
                print(f"{ten2:22}" + "  ".join(f"{m}: {ti_le(*kq[m, t], k, dk):20}" for m in mo_hinh))


if __name__ == "__main__":
    main(sys.argv[1:] or ["qwen3-suco5", "qwen3-suco6"])
