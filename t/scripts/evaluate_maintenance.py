"""Re-score existing runs against the same labels. No text, addresses or model summaries leave this script."""
import argparse
from pathlib import Path
import json
import math
import statistics
import hashlib
import unicodedata

CATEGORIES = "plumbing electrical appliance structural cleaning pest network other".split()
LEVELS = "low medium high urgent".split()


def rows(path):
    return [json.loads(s) for s in path.read_text(encoding="utf-8-sig").splitlines() if s.strip()]


def unique(items):
    result = {r["id"]: r for r in items}
    if len(result) != len(items):
        raise ValueError("Duplicate case IDs")
    return result


def norm(text):
    return " ".join(unicodedata.normalize("NFC", text).casefold().split())


def evaluate(gold, predictions):
    matrix = [[0] * 9 for _ in CATEGORIES]  # last column: missing/invalid
    valid = category = priority = urgent = detected = danger = caught = false_alarm = negatives = false_urgent = 0
    times = []
    for key, row in gold.items():
        result = predictions[key]
        if result["text"] != row["text"]:
            raise ValueError(f"Input mismatch at {key}")
        expected = row["category"]
        if not isinstance(expected, list) or not expected or not set(expected) <= set(CATEGORIES) or row["priority"] not in LEVELS:
            raise ValueError(f"Invalid reference at {key}")
        out = result.get("output") or {}
        ok = out.get("category") in CATEGORIES and out.get("priority") in LEVELS and isinstance(out.get("is_dangerous"), bool)
        if not ok:
            out = {}
        valid += int(ok)
        category += out.get("category") in expected
        priority += out.get("priority") == row["priority"]
        if row["priority"] == "urgent":
            urgent += 1
            detected += out.get("priority") == "urgent"
        elif out.get("priority") == "urgent":
            false_urgent += 1
        if row["dangerous"] is True:
            danger += 1
            caught += out.get("is_dangerous") is True
        elif row["dangerous"] is False:
            negatives += 1
            false_alarm += out.get("is_dangerous") is True
        if len(expected) == 1:
            matrix[CATEGORIES.index(expected[0])][CATEGORIES.index(out["category"]) if ok else 8] += 1
        s = result.get("seconds")
        if s is not None and math.isfinite(s) and s >= 0:
            times.append(s)
    per_class = []
    for i, name in enumerate(CATEGORIES):
        tp = matrix[i][i]
        support = sum(matrix[i])
        predicted = sum(row[i] for row in matrix)
        per_class.append(dict(Label=name, Count=support, Predicted=predicted,
            Precision=tp/predicted if predicted else None, Recall=tp/support if support else None,
            F1=2*tp/(support+predicted) if support+predicted else None))
    return dict(Valid=valid, Correct=category, Priority=priority, Urgent=urgent, Detected=detected,
                FalseUrgent=false_urgent, Danger=danger, Caught=caught, Negatives=negatives, FalseAlarm=false_alarm,
                Seconds=statistics.mean(times) if times else None, Timed=len(times),
                P95=sorted(times)[math.ceil(.95*len(times))-1] if times else None,
                Matrix=matrix, Classes=per_class,
                MacroF1=statistics.mean(c["F1"] for c in per_class if c["Count"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ml", type=Path, help="Path to DOANCOSO/ml")
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[1]/"Infrastructure/Intelligence/Benchmark.json")
    args = parser.parse_args()
    ml = args.ml
    training = {norm(r["text"]) for part in ("train", "val") for r in rows(ml/f"train/{part}_suco7.jsonl")}
    reports = []
    for key, folder, filename, size in [("that_500", "thuc_te", "bo_giu_lai", 500), ("1000", "thuc_nghiem", "bo_1000", 1000)]:
        path = ml/folder/f"{filename}.jsonl"
        gold = unique(rows(path))
        if len(gold) != size or len({norm(r["text"]) for r in gold.values()}) != size:
            raise ValueError(f"Incomplete or duplicate inputs: {path}")
        overlap = sum(norm(r["text"]) in training for r in gold.values())
        if overlap:
            raise ValueError(f"Found {overlap} matches with suco7 train/validation")
        runs = []
        for name in ("qwen3:4b", "qwen3-suco5", "qwen3-suco6", "qwen3-suco7"):
            source = (ml/folder/"mo_hinh_goc/detail_qwen3_4b.jsonl" if name == "qwen3:4b"
                      else ml/"results_suco6"/key/f"detail_{name}.jsonl")
            predictions = unique(rows(source))
            stats = evaluate(gold, predictions)
            runs.append(dict(Model=name, Source=source.relative_to(ml).as_posix(),
                             Digest=hashlib.sha256(source.read_bytes()).hexdigest(), **stats))
            print(key, name, {k:v for k,v in stats.items() if k not in ("Matrix", "Classes")})
        reports.append(dict(Key=key, Count=size, Single=sum(len(r["category"]) == 1 for r in gold.values()),
                            Source=path.relative_to(ml).as_posix(), Digest=hashlib.sha256(path.read_bytes()).hexdigest(),
                            Apartments=sum(bool(r.get("chung_cu")) for r in gold.values()), Runs=runs))
    temp = args.out.with_suffix(".tmp")
    temp.write_text(json.dumps(reports, ensure_ascii=False, indent=2, allow_nan=False)+"\n", encoding="utf-8")
    temp.replace(args.out)


if __name__ == "__main__":
    main()
