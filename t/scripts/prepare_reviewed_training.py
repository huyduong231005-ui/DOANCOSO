"""Create a separate candidate JSONL. Never replace the deployed model or its inputs."""
from evaluate_maintenance import CATEGORIES, LEVELS, rows, norm
from pathlib import Path
import argparse
import json

FIELDS = set("text category priority handler is_dangerous need_more_info follow_up_question summary".split())
HANDLERS = "technician cleaning_team pest_control network_provider security building_engineering accounting management".split()


def prepare(ml, reviewed, output):
    base = rows(ml/"train/train_suco7.jsonl")
    protected = {norm(x["text"]) for rel in ["train/val_suco7.jsonl", "thuc_nghiem/bo_1000.jsonl",
                 "thuc_te/bo_giu_lai.jsonl", "test_cases.jsonl", "probe_cases.jsonl"] for x in rows(ml/rel)}
    seen = {norm(x["text"]) for x in base}
    extra = []
    for i, row in enumerate(rows(reviewed), 1):
        if (set(row) != FIELDS or row["category"] not in CATEGORIES or row["priority"] not in LEVELS
            or row["handler"] not in HANDLERS or type(row["is_dangerous"]) != bool
            or type(row["need_more_info"]) != bool
            or not all(isinstance(row[k], str) for k in ("text", "summary", "follow_up_question"))
            or row["need_more_info"] != bool(row["follow_up_question"].strip())
            or not 1 <= len(row["summary"].split()) <= 20 or not row["text"].strip()):
            raise ValueError(f"Invalid reviewed example at line {i}")
        text = norm(row["text"])
        if text in protected or text in seen:
            raise ValueError(f"Duplicate or validation/test overlap at line {i}. No file written.")
        seen.add(text)
        extra.append(row)
    if not extra:
        raise ValueError("No reviewed samples")
    with output.open("x", encoding="utf-8") as f:
        for row in base + extra:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"Candidate only: {len(base)} original + {len(extra)} reviewed. Check for semantic overlap before training.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("ml", "reviewed", "output"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    prepare(args.ml, args.reviewed, args.output)
