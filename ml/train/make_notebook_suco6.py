"""Notebook Kaggle cho suco6, suco7: như notebook suco5, đổi file dữ liệu, tên mô hình; lấy dữ liệu từ Input nếu có, không thì từ GitHub.

    python make_notebook_suco6.py          # suco6
    python make_notebook_suco6.py suco7
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V = sys.argv[1] if len(sys.argv) > 1 else "suco6"      # python make_notebook_suco6.py suco7
DOI = [
    ('''TRAIN_PATH, VAL_PATH = "/kaggle/working/train.jsonl", "/kaggle/working/val.jsonl"
for path in (TRAIN_PATH, VAL_PATH):
    urllib.request.urlretrieve(f"{DATA_URL}/{os.path.basename(path)}", path)''',
     f'''def du_lieu(ten):
    co = glob.glob(f"/kaggle/input/**/{{ten}}", recursive=True)      # da tai len Kaggle thi dung ban do
    if co:
        return co[0]
    urllib.request.urlretrieve(f"{{DATA_URL}}/{{ten}}", f"/kaggle/working/{{ten}}")
    return f"/kaggle/working/{{ten}}"


TRAIN_PATH, VAL_PATH = du_lieu("train_{V}.jsonl"), du_lieu("val_{V}.jsonl")'''),
    ('OUT_DIR = "/kaggle/working/qwen3-suco"', f'OUT_DIR = "/kaggle/working/qwen3-{V}"'),
    ("Không cần gắn Input: dữ liệu được tải từ GitHub.", f"Gắn Input là dataset chứa `train_{V}.jsonl`, `val_{V}.jsonl` (Add Input → Upload); không gắn thì tải từ GitHub."),
    ("sửa `ml/train/raw/*.txt` trong repo, chạy `python build_dataset.py`", f"chạy `python build_{V}.py`"),
    ("ollama create qwen3-suco -f", f"ollama create qwen3-{V} -f"),
    ("ollama show qwen3-suco\n", f"ollama show qwen3-{V}\n"),
    ("python run_test.py --models qwen3:4b\npython run_test.py --models qwen3-suco --json-mode --out results_suco", f"python so_sanh_suco6.py qwen3-suco5 qwen3-{V}"),
]


def main():
    nb = json.loads((HERE / "train_kaggle.ipynb").read_text(encoding="utf8"))
    for c in nb["cells"]:
        c["source"] = "".join(c["source"])
        for a, b in DOI:
            c["source"] = c["source"].replace(a, b)
    chu = "\n".join(c["source"] for c in nb["cells"])
    thieu = [b[:50] for _, b in DOI if b not in chu]
    assert not thieu, thieu
    for c in nb["cells"]:
        if c["cell_type"] == "code" and not c["source"].startswith("%%"):
            compile(c["source"], "o", "exec")
    (HERE / f"train_kaggle_{V}.ipynb").write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf8")
    print(f"train_kaggle_{V}.ipynb", len(nb["cells"]), "ô")


if __name__ == "__main__":
    main()
