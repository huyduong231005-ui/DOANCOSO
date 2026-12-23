"""Chấm bộ thử mù ĐÚNG MỘT LẦN: luật thuần, mô hình thuần, kết hợp, trên cùng câu và cùng nhãn đã chốt.

    python cham_mu.py             # từ chối nếu phiên bản lệch lúc đóng băng, nhãn chưa chốt hoặc đã chấm rồi
Mọi quy tắc chấm nằm ở đây và được đóng băng cùng mô hình, trước khi có câu mới.
- Nguy hiểm: chỉ tính câu nhãn có/không. Mô hình không trả lời được thì tính là không báo.
- Loại: đúng khi mô hình chọn một trong các loại được chấp nhận. Mức: đúng khi trùng.
- Khoảng tin cậy 95% theo Wilson.
"""
import json
import math
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import do_luat  # noqa: E402
import run_test  # noqa: E402

RA = HERE / "ket_qua_mu.json"
BAC = ["low", "medium", "high", "urgent"]


def wilson(k, n, z=1.96):
    if not n:
        return None
    p, m = k / n, 1 + z * z / n
    g, r = (p + z * z / 2 / n) / m, z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / m
    return [round(max(0, g - r), 3), round(min(1, g + r), 3)]


def ti_le(k, n):
    return {"dung": k, "tren": n, "ti_le": round(k / n, 3) if n else None, "ktc95": wilson(k, n)}


def nguy_hiem(cap):
    c = Counter(cap)
    tp, fp, fn, tn = c[True, True], c[False, True], c[True, False], c[False, False]
    p, r = tp / (tp + fp) if tp + fp else 0, tp / (tp + fn) if tp + fn else 0
    return {"TP": tp, "FP": fp, "FN": fn, "TN": tn, "precision": ti_le(tp, tp + fp), "recall": ti_le(tp, tp + fn),
            "F1": round(2 * p * r / (p + r), 3) if p + r else 0}


def macro_f1(cap):
    f = []
    for k in {n for n, _ in cap}:
        tp = sum(n == d == k for n, d in cap)
        f.append(2 * tp / (sum(n == k for n, _ in cap) + sum(d == k for _, d in cap)))
    return round(sum(f) / len(f), 3) if f else None


def tong_hop(nhan, ra):
    """nhan: các câu đã chốt; ra: {id: đầu ra mô hình hoặc None}."""
    nguy, loai, muc = {"luat": [], "mo_hinh": [], "ket_hop": []}, [], []
    for x in nhan:
        o = ra[x["id"]] or {}
        luat, mo = bool(do_luat.bat(x["text"])), o.get("is_dangerous") is True
        if x["dangerous"] is not None:
            for k, d in (("luat", luat), ("mo_hinh", mo), ("ket_hop", luat or mo)):
                nguy[k].append((x["dangerous"], d))
        d = o.get("category")
        loai.append((d if d in x["category"] else x["category"][0], d))
        muc.append((x["priority"], o.get("priority")))
    gan = sum(d in BAC and abs(BAC.index(n) - BAC.index(d)) <= 1 for n, d in muc)
    return {"so_cau": len(nhan), "khong_co_dau_ra": sum(ra[x["id"]] is None for x in nhan), "nguy_hiem": {k: nguy_hiem(v) for k, v in nguy.items()},
            "loai": {**ti_le(sum(n == d for n, d in loai), len(loai)), "macroF1": macro_f1(loai), "so_mau": dict(Counter(n for n, _ in loai))},
            "muc": {**ti_le(sum(n == d for n, d in muc), len(muc)), "macroF1": macro_f1(muc), "so_mau": dict(Counter(n for n, _ in muc)),
                    "lech_toi_da_mot_bac": ti_le(gan, len(muc))}}


def goi_mo_hinh(nhan):
    r = run_test.Runner("http://127.0.0.1:11434", 2048, 180)
    r.fmt = "json"                                             # đúng appsettings: Ollama:JsonMode = true
    ra, giay = {}, {}
    for k, x in enumerate(nhan, 1):
        dau = time.perf_counter()
        try:
            ra[x["id"]] = json.loads(r.chat("qwen3-suco7:latest", x["text"])["message"]["content"])
        except (json.JSONDecodeError, KeyError, OSError, RuntimeError) as e:
            ra[x["id"]] = None
            print("lỗi", x["id"], e, flush=True)
        giay[x["id"]] = round(time.perf_counter() - dau, 2)
        if k % 25 == 0:
            print(k, "/", len(nhan), flush=True)
    return ra, giay


def main():
    import bo_mu
    if RA.exists():
        sys.exit("Bộ mù đã chấm. Chấm lại sau khi sửa luật hoặc mô hình thì nó không còn là bộ mù.")
    lech = bo_mu.lech()
    if lech:
        sys.exit(f"Đã đổi sau khi đóng băng: {lech}")
    nhan = bo_mu.doc(HERE / "nhan_chot.jsonl")
    ra, giay = goi_mo_hinh(nhan)
    kq = {"luc": time.strftime("%Y-%m-%dT%H:%M:%S"), "sha_nhan": bo_mu.sha(HERE / "nhan_chot.jsonl"), **tong_hop(nhan, ra)}
    s = sorted(giay.values())
    kq["giay"] = {"p50": s[len(s) // 2], "p95": s[int(len(s) * .95)]}
    bo_mu.ghi(HERE / "ket_qua_tung_cau.jsonl", [{**x, "output": ra[x["id"]], "luat": do_luat.bat(x["text"]), "giay": giay[x["id"]]} for x in nhan])
    RA.write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding="utf8")
    print(RA.read_text(encoding="utf8"))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
