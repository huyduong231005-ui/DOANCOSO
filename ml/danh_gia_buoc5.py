"""Bước 5: đo lại luật thuần, mô hình thuần và kết hợp trên cùng bộ, cùng nhãn; soát trùng giữa train và bộ thử.
Đọc kết quả mô hình đã lưu; thêm --ollama để gọi mô hình chạy lại 60 câu và đo nóng/lạnh. Ra ml/results_buoc5/.   python danh_gia_buoc5.py [mô hình]
"""
import csv
import hashlib
import json
import re
import subprocess
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import do_luat
import so_sanh_suco6 as ss

ML, RA = Path(__file__).resolve().parent, Path(__file__).resolve().parent / "results_buoc5"
GIONG = 0.6  # Jaccard theo tập từ không dấu; chỉ bắt câu gần giống chữ, không bắt được diễn đạt lại.


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def tu(s):
    s = unicodedata.normalize("NFD", s.lower().replace("đ", "d"))
    return frozenset(re.findall(r"[a-z0-9]+", "".join(c for c in s if unicodedata.category(c) != "Mn")))


def gan_giong(text, cuc):
    t = tu(text)
    return any(len(t & z) / len(t | z) >= GIONG for z in cuc if t | z)


def trung(a, b):
    """(số câu của a trùng nguyên văn đã chuẩn hóa, số câu gần giống >= GIONG) so với b."""
    nguyen = {" ".join(x["text"].lower().split()) for x in b}
    cuc = [tu(x["text"]) for x in b]
    y = sum(" ".join(x["text"].lower().split()) in nguyen for x in a)
    return y, sum(gan_giong(x["text"], cuc) for x in a)


def nhi_phan(cap):
    """cap: [(nhãn, dự đoán)] -> TP FP FN TN precision recall F1."""
    c = Counter((bool(n), bool(d)) for n, d in cap)
    tp, fp, fn, tn = c[True, True], c[False, True], c[True, False], c[False, False]
    p = tp / (tp + fp) if tp + fp else 0
    r = tp / (tp + fn) if tp + fn else 0
    return {"n": len(cap), "TP": tp, "FP": fp, "FN": fn, "TN": tn, "precision": round(p, 3), "recall": round(r, 3),
            "F1": round(2 * p * r / (p + r), 3) if p + r else 0}


def nhieu_lop(cap):
    """cap: [(nhãn, dự đoán)] -> accuracy, macro-F1 (trên các lớp có trong nhãn), số mẫu theo lớp, ma trận nhầm."""
    lop = sorted({n for n, _ in cap})
    f1 = []
    for k in lop:
        m = nhi_phan([(n == k, d == k) for n, d in cap])
        f1.append(m["F1"])
    mt = defaultdict(Counter)
    for n, d in cap:
        mt[n][str(d)] += 1
    return {"n": len(cap), "accuracy": round(sum(n == d for n, d in cap) / len(cap), 3),
            "macroF1": round(sum(f1) / len(f1), 3), "so_mau": dict(Counter(n for n, _ in cap)), "ma_tran": mt}


def luat_csharp():
    cs = (ML.parent / "t/Infrastructure/Maintenance/HazardRules.cs").read_text(encoding="utf-8")
    khoi = re.findall(r"\(Hazard\.(\w+), new\[\] \{(.*?)\}\)", cs, re.S)
    return {k: re.findall(r'"([^"]+)"', v) for k, v in khoi}


def luat_o_head():
    """CUM của bản luật đã commit, để thấy việc sửa luật làm số đổi bao nhiêu."""
    src = subprocess.run(["git", "-C", str(ML.parent), "show", "HEAD:ml/do_luat.py"], capture_output=True, encoding="utf-8", check=True).stdout
    return dict(re.findall(r'"(\w+)": "([^"]+)"', src.split("CUM = {")[1].split("}")[0]))


def nguoi_gan(bo, mau):
    """Trang 'Tự gắn 50 câu': nhãn nguy hiểm lần 1, gắn khi chưa xem nhãn AI. Ai gắn: xem hồ sơ bước 5."""
    import openpyxl
    wb = openpyxl.load_workbook(ML.parent / "docs/kiem-thu/RaNhan_PhanAnh_Hue_v2.xlsx", read_only=True, data_only=True)
    khoa = lambda s: re.sub(r"\W", "", str(s))[:60]
    that = {khoa(x["text"]): x for x in bo["thật 500"]}
    kq = {x["id"]: x for x in mau if x["bo"] == "thật 500"}
    cap = [(str(r[5]).strip().lower() == "có", kq[that[khoa(r[2])]["id"]])
           for r in list(wb["Tự gắn 50 câu"].iter_rows(values_only=True))[1:] if r[3] and khoa(r[2]) in that]
    return {k: nhi_phan([(n, d[k] if k != "ket_hop" else d["luat"] or d["mo_hinh"]) for n, d in cap]) for k in ("luat", "mo_hinh", "ket_hop")}


def chay_lai(mh, bo, n=60):
    """Gọi Ollama thật: mẫu ngẫu nhiên cố định so với kết quả đã lưu; một lượt lạnh, còn lại nóng."""
    import random
    import time

    import run_test
    r = run_test.Runner("http://127.0.0.1:11434", 2048, 180)
    r.fmt = "json"  # đúng appsettings: Ollama:JsonMode=true, num_ctx 2048
    mau = random.Random(2212).sample([(t, c) for t, cac in bo.items() for c in cac], n)
    cu = {t: {x["id"]: x["output"] for x in ss.doc(ML / "results_suco6" / t.replace(" ", "_").replace("ậ", "a") / f"detail_{mh}.jsonl")} for t in bo}
    r.unload(mh)
    time.sleep(3)
    giay, khop = [], Counter()
    for t, c in mau:
        dau = time.perf_counter()
        tra = r.chat(mh, c["text"])
        giay.append(time.perf_counter() - dau)
        moi = json.loads(tra["message"]["content"])
        for k in ("is_dangerous", "category", "priority"):
            khop[k] += moi.get(k) == cu[t][c["id"]].get(k)
    nong = sorted(giay[1:])
    return {"n": n, "khop_voi_ket_qua_luu": dict(khop), "lanh_giay": round(giay[0], 2), "nong_p50": round(nong[len(nong) // 2], 2),
            "nong_p95": round(nong[int(len(nong) * .95)], 2), "phan_tram_tren_GPU": r.gpu_percent(mh)}


def main(mh):
    sys.stdout.reconfigure(encoding="utf-8")
    RA.mkdir(exist_ok=True)
    assert luat_csharp() == {k: v.split() for k, v in do_luat.CUM.items()}, "Cụm từ C# và Python lệch nhau"
    cu = luat_o_head()
    bat_cu = lambda s: any(do_luat.co_noi(do_luat.slug(s), c.split("-")) for v in cu.values() for c in v.split())

    bo = {t: ss.doc(ML / f) for t, f in ss.BO.items()}
    train = [x for p in ("train", "val") for x in ss.doc(ML / f"train/{p}_suco7.jsonl")]
    kq = {"mo_hinh": mh, "tep": {}, "trung": {}, "bo": {}}
    tep = list(ss.BO.values()) + ["train/train_suco7.jsonl", "train/val_suco7.jsonl"]
    mau, loi_sot = [], []

    for t, cac in bo.items():
        f = ML / "results_suco6" / t.replace(" ", "_").replace("ậ", "a") / f"detail_{mh}.jsonl"
        tep.append(f.relative_to(ML).as_posix())
        ra = {x["id"]: x for x in ss.doc(f)}
        assert all(ra[c["id"]]["text"] == c["text"] for c in cac if c["id"] in ra), f"{t}: kết quả lưu không khớp câu"
        nguy, loai, muc, hong = defaultdict(list), [], [], 0
        for c in cac:
            r = ra.get(c["id"]) or {}
            o = r.get("output") or {}
            hong += not o
            luat, mo = bool(do_luat.bat(c["text"])), bool(o.get("is_dangerous"))
            if c["dangerous"] is not None:
                for ten, d in (("luat_HEAD", bat_cu(c["text"])), ("luat", luat), ("mo_hinh", mo), ("ket_hop", luat or mo)):
                    nguy[ten].append((c["dangerous"], d))
                if c["dangerous"] and not (luat or mo):
                    # phản ánh thật chỉ ghi mã: nội dung thô không đưa lên git (.gitignore, ml/thuc_te/*.jsonl)
                    loi_sot.append({"bo": t, "id": c["id"], "text": "" if t == "thật 500" else c["text"]})
            doan = o.get("category")
            loai.append((doan if doan in c["category"] else c["category"][0], doan))
            muc.append((c["priority"], o.get("priority")))
            mau.append({"bo": t, "id": c["id"], "nhan_nguy_hiem": c["dangerous"], "luat": luat, "mo_hinh": mo,
                        "nhan_loai": "|".join(c["category"]), "mo_hinh_loai": doan, "nhan_muc": c["priority"],
                        "mo_hinh_muc": o.get("priority"), "giay": r.get("seconds")})
        giay = sorted(r["seconds"] for r in ra.values() if r.get("seconds"))
        kq["bo"][t] = {"so_cau": len(cac), "khong_co_dau_ra": hong, "cham_nguy_hiem": len(nguy["luat"]),
                       "nguy_hiem": {k: nhi_phan(v) for k, v in nguy.items()}, "loai": nhieu_lop(loai), "muc": nhieu_lop(muc),
                       "suy_luan_giay": {"n": len(giay), "p50": giay[len(giay) // 2], "p95": giay[int(len(giay) * .95)]} if giay else None}

    kq["nguoi_tu_gan"] = nguoi_gan(bo, mau)
    theo_goc = defaultdict(list)  # bộ 1000 = 250 tình huống × 4 cách viết: 4 câu cùng tình huống không độc lập
    goc = {c["id"]: c["goc"] for c in bo["1000"]}
    for x in mau:
        if x["bo"] == "1000" and x["nhan_nguy_hiem"]:
            theo_goc[goc[x["id"]]].append(x)
    kq["tinh_huong_1000"] = {"tinh_huong": len(set(goc.values())), "nguy_hiem": len(theo_goc), "bat_du_moi_cach_viet": {
        k: sum(all(f(x) for x in v) for v in theo_goc.values()) for k, f in
        (("luat", lambda x: x["luat"]), ("mo_hinh", lambda x: x["mo_hinh"]), ("ket_hop", lambda x: x["luat"] or x["mo_hinh"]))}}
    kq["bo_cau_gan_trung_train"] = {}
    cuc = [tu(x["text"]) for x in train]
    for t, cac in bo.items():
        gan = {c["id"] for c in cac if gan_giong(c["text"], cuc)}
        if gan:
            kq["bo_cau_gan_trung_train"][t] = {"bo_di": len(gan), "ket_hop": nhi_phan(
                [(x["nhan_nguy_hiem"], x["luat"] or x["mo_hinh"]) for x in mau if x["bo"] == t and x["id"] not in gan and x["nhan_nguy_hiem"] is not None])}
    if "--ollama" in sys.argv:
        kq["chay_lai"] = chay_lai(mh, bo)
    for t, cac in bo.items():
        y, g = trung(cac, train)
        kq["trung"][f"{t} ~ train+val"] = {"nguyen_van": y, "gan_giong": g, "tren": len(cac)}
    ten = list(bo)
    for i, a in enumerate(ten):
        for b in ten[i + 1:]:
            y, g = trung(bo[a], bo[b])
            kq["trung"][f"{a} ~ {b}"] = {"nguyen_van": y, "gan_giong": g, "tren": len(bo[a])}
    kq["tep"] = {p: {"sha256": sha(ML / p), "dong": len(ss.doc(ML / p))} for p in tep}

    (RA / "tong_hop.json").write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding="utf-8")
    for tep_ra, dong in (("tung_mau.csv", mau), ("bo_sot_nguy_hiem.csv", loi_sot)):
        with open(RA / tep_ra, "w", newline="", encoding="utf-8-sig") as g:
            w = csv.DictWriter(g, list(dong[0]) if dong else ["bo"])
            w.writeheader()
            w.writerows(dong)

    for t, v in kq["bo"].items():
        print(f"\n{t}: {v['so_cau']} câu, chấm nguy hiểm {v['cham_nguy_hiem']}, không có đầu ra {v['khong_co_dau_ra']}, giây {v['suy_luan_giay']}")
        for k, m in v["nguy_hiem"].items():
            print(f"  {k:9} TP{m['TP']:4} FP{m['FP']:4} FN{m['FN']:4} TN{m['TN']:4}  P {m['precision']} R {m['recall']} F1 {m['F1']}")
        print(f"  loại acc {v['loai']['accuracy']} macroF1 {v['loai']['macroF1']} | mức acc {v['muc']['accuracy']} macroF1 {v['muc']['macroF1']}")
    print()
    for k, v in kq["trung"].items():
        print(k, v)
    print("bỏ sót (kết hợp):", len(loi_sot))
    for k in ("nguoi_tu_gan", "tinh_huong_1000", "bo_cau_gan_trung_train", "chay_lai"):
        print(k, kq.get(k))


if __name__ == "__main__":
    main(next((a for a in sys.argv[1:] if not a.startswith("--")), "qwen3-suco7"))
