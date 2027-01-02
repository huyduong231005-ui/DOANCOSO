"""Phân loại sự cố chỉ bằng quy tắc từ khoá, làm mốc so với mô hình AI.

    python luat_thuan.py lap     # rút từ khoá từ train.jsonl, chọn ngưỡng trên validation.jsonl, khoá vào quy_tac.json
    python luat_thuan.py do      # đo trên các bộ thử bằng quy tắc đã khoá, so từng cặp với đầu ra AI đã lưu

Quy tắc không được xem bộ thử: cụm từ lấy từ dữ liệu huấn luyện của mô hình, ngưỡng chọn trên bộ kiểm tra lúc huấn luyện.
Mức ưu tiên: luật nguy hiểm của ứng dụng cho mức Khẩn cấp, còn lại dùng quy tắc từ khoá rút cùng cách.
"""
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ML = HERE.parent
sys.path[:0] = [str(ML), str(ML / "bo_mu")]
import do_luat  # noqa: E402
from cham_mu import wilson  # noqa: E402

DL, KHOA = ML.parent / "docs/du-lieu-ai", HERE / "quy_tac.json"
MAC_DINH = {"category": "other", "priority": "medium"}
LUOI = {"ho_tro": (2, 3, 4, 6), "do_chac": (0.5, 0.6, 0.7, 0.8), "kieu": ("dai_nhat", "cong_diem")}


def doc(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text(encoding="utf8").splitlines() if x.strip()]


def cum(text: str) -> set[str]:
    """Mọi cụm 1–3 tiếng không dấu, như cách luật nguy hiểm của ứng dụng so chữ."""
    w = do_luat.slug(text)
    return {"-".join(w[i:i + n]) for n in (1, 2, 3) for i in range(len(w) - n + 1)}


def rut(tap: list[dict], nhan: str, ho_tro: int, do_chac: float) -> dict[str, tuple[str, float]]:
    """Cụm → (lớp, tỉ lệ câu chứa cụm thuộc lớp đó) với cụm đủ phổ biến và đủ chắc."""
    dem = defaultdict(Counter)
    for x in tap:
        for c in cum(x["text"]):
            dem[c][x[nhan]] += 1
    ra = {}
    for c, d in dem.items():
        lop, k = d.most_common(1)[0]
        if k >= ho_tro and k / d.total() >= do_chac:
            ra[c] = (lop, round(k / d.total(), 3))
    return ra


def doan(text: str, quy_tac: dict, nhan: str, kieu: str) -> str:
    khop = [(c, *quy_tac[c]) for c in cum(text) if c in quy_tac]
    if not khop:
        return MAC_DINH[nhan]
    if kieu == "dai_nhat":      # cụm dài nhất, chắc nhất quyết định
        return max(khop, key=lambda k: (k[0].count("-"), k[2], k[0]))[1]
    diem = Counter()
    for c, lop, p in khop:
        diem[lop] += p * (1 + c.count("-"))
    return max(diem, key=lambda k: (diem[k], k))


def lap() -> None:
    train, kiem = doc(DL / "train.jsonl"), doc(DL / "validation.jsonl")
    khoa = {}
    for nhan in MAC_DINH:
        kq = []
        for h, c, k in product(*LUOI.values()):
            q = rut(train, nhan, h, c)
            kq.append((sum(doan(x["text"], q, nhan, k) == x[nhan] for x in kiem), -len(q), h, c, k))
        dung, so, h, c, k = max(kq)
        khoa[nhan] = {"ho_tro": h, "do_chac": c, "kieu": k, "dung_validation": f"{dung}/{len(kiem)}", "quy_tac": rut(train, nhan, h, c)}
        print(nhan, {a: b for a, b in khoa[nhan].items() if a != "quy_tac"}, "số cụm:", -so)
    KHOA.write_text(json.dumps(khoa, ensure_ascii=False, sort_keys=True), encoding="utf8")
    print("khoá:", hashlib.sha256(KHOA.read_bytes()).hexdigest()[:12])


def mcnemar(b: int, c: int) -> float:
    """p hai phía chính xác cho số câu chỉ một bên đúng."""
    n, k = b + c, min(b, c)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0


def cac_bo() -> dict[str, tuple[list[dict], dict]]:
    """Tên bộ → (câu có nhãn, {id: đầu ra AI đã lưu})."""
    import so_sanh_suco6 as ss
    ra = {t: (doc(ML / f), {x["id"]: x["output"] or {} for x in doc(ML / "results_suco6" / t.replace(" ", "_").replace("ậ", "a") / "detail_qwen3-suco7.jsonl")})
          for t, f in ss.BO.items()}
    mu = doc(ML / "bo_mu/nhan_chot.jsonl")
    ra["phản ánh mới 208"] = mu, {x["id"]: x.get("output") or x.get("mo_hinh") or {} for x in doc(ML / "bo_mu/ket_qua_tung_cau.jsonl")}
    return ra


def do() -> None:
    khoa, ra = json.loads(KHOA.read_text(encoding="utf8")), {"khoa": hashlib.sha256(KHOA.read_bytes()).hexdigest()[:12]}
    for ten, (bo, ai) in cac_bo().items():
        ra[ten] = {"so_cau": len(bo)}
        for nhan in MAC_DINH:
            q = khoa[nhan]
            cap = []
            for x in bo:
                luat = "urgent" if nhan == "priority" and do_luat.bat(x["text"]) else doan(x["text"], q["quy_tac"], nhan, q["kieu"])
                dung = (lambda d: d in x[nhan]) if isinstance(x[nhan], list) else (lambda d: d == x[nhan])
                cap.append((dung(luat), dung(ai[x["id"]].get(nhan))))
            l, a, n = sum(c[0] for c in cap), sum(c[1] for c in cap), len(cap)
            if ten == "1000":      # bốn câu liền nhau là một tình huống, không độc lập: so theo tình huống
                nhom = [cap[i:i + 4] for i in range(0, n, 4)]
                hon = [sum(c[1] for c in g) - sum(c[0] for c in g) for g in nhom]
                chi_ai, chi_luat = sum(h > 0 for h in hon), sum(h < 0 for h in hon)
            else:
                chi_ai, chi_luat = sum(c[1] and not c[0] for c in cap), sum(c[0] and not c[1] for c in cap)
            ra[ten][nhan] = {"luat": [l, round(l / n, 3), wilson(l, n)], "ai": [a, round(a / n, 3), wilson(a, n)],
                             "chi_ai_dung": chi_ai, "chi_luat_dung": chi_luat, "p": mcnemar(chi_ai, chi_luat)}
            print(f"{ten:18} {nhan:9} luật {100 * l / n:5.1f}% ({l}/{n})  AI {100 * a / n:5.1f}% ({a}/{n})  chỉ AI đúng {chi_ai}, chỉ luật đúng {chi_luat}, p = {mcnemar(chi_ai, chi_luat):.2g}")
    (HERE / "ket_qua.json").write_text(json.dumps(ra, ensure_ascii=False, indent=1), encoding="utf8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    {"lap": lap, "do": do}[sys.argv[1]]()
