"""Đo luật từ khoá nguy hiểm (bản chép của t/Infrastructure/Maintenance/HazardRules.cs) đặt sau mô hình:
nguy hiểm = mô hình nói nguy hiểm HOẶC luật bắt được. Giữ CUM giống hệt mảng Rules bên C#.

    python do_luat.py [mô hình]     # mặc định qwen3-suco7
"""
import json
import sys
import unicodedata

import so_sanh_suco6 as ss

CUM = {
    "Gas": "mui-ga ro-ri-ga xi-ga ro-khi-gas mui-gas hoi-gas khi-gas ro-gas xi-gas ro-ri-gas gas-ro gas-xi gas-bi-ro gas-bi-xi",
    "Trapped": "ket-trong-thang-may nguoi-ket-trong-thang-may mac-ket bi-nhot nhot-trong ket-trong-thang co-nguoi-ben-trong trong-thang-co",
    "Fire": "dam-chay khoi-day-dac co-khoi khong-thoat-duoc-vi-khoi dang-boc-chay boc-chay phat-chay hoa-hoan chay-no boc-khoi khoi-boc khoi-den xi-khoi chay-xem chay-den chay-nhua mui-nhua-chay tieng-no",
    "Electric": "chap-dien ro-dien giat-dien dien-giat toe-lua tia-lua xet-lua khet bi-giat te-tay ho-dien ho-loi",
    "Flood": "nuoc-tran-lan-rong ngap-nuoc-lan-rong nuoc-ngap-lan-rong nuoc-tran-vao-tu-dien ngap-ca-tang",
    "Injury": "sap-roi sap-do sap-sap nguy-co-roi nguy-co-do nguy-co-sap vong-xuong manh-kinh kinh-vo vo-kinh mat-nap ong-vo-ve con-ran ran-doc",
}
TU_CHOI, DEM = {"khong", "ko", "k", "chua", "het"}, {"con", "co", "bi", "thay", "nghe"}


def slug(s):
    s = unicodedata.normalize("NFD", " ".join(s.split()).lower().replace("đ", "d"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").replace(" ", "-")
    return [w for w in "".join(c for c in s if c.isascii() and (c.isalnum() or c == "-")).split("-") if w]


def co_noi(tu, cum):
    n = len(cum)
    for i in range(len(tu) - n + 1):
        if tu[i:i + n] == cum:
            j = i - 1
            while j >= 0 and tu[j] in DEM:
                j -= 1
            if j < 0 or tu[j] not in TU_CHOI:
                return True
    return False


def bat(text):
    tu = slug(text)
    return next((k for k, v in CUM.items() for c in v.split() if co_noi(tu, c.split("-"))), None)


def cum_khop(text):
    tu = slug(text)
    return [c for v in CUM.values() for c in v.split() if co_noi(tu, c.split("-"))]


def dong_cham(mh, t):
    """(nhãn nguy hiểm, mô hình báo, mô hình hoặc luật báo, câu) cho mỗi câu có chấm nguy hiểm của bộ t."""
    bo = ss.doc(ss.ML / ss.BO[t])
    kq = {x["id"]: x["output"] for x in ss.doc(ss.ML / "results_suco6" / t.replace(" ", "_").replace("ậ", "a") / f"detail_{mh}.jsonl")}
    ra = []
    for ca in bo:
        if ca["dangerous"] is not None:
            m = bool((kq.get(ca["id"]) or {}).get("is_dangerous"))
            ra.append((ca["dangerous"], m, m or bool(bat(ca["text"])), ca["text"]))
    return ra


def dem(dong, i):
    """[bắt được, số câu nguy hiểm, không báo nhầm, số câu không nguy hiểm]; i=1 chỉ mô hình, i=2 mô hình và luật."""
    return [sum(1 for x in dong if x[0] and x[i]), sum(1 for x in dong if x[0]), sum(1 for x in dong if not x[0] and not x[i]), sum(1 for x in dong if not x[0])]


def main(mh):
    sys.stdout.reconfigure(encoding="utf-8")
    assert bat("Ổ cắm phòng ngủ\ntóe lửa") == "Electric" and bat("Đã thay van, không còn mùi gas nữa") is None
    tong = {"mh": [0, 0, 0, 0], "gop": [0, 0, 0, 0]}
    for t in ss.BO:
        dong = dong_cham(mh, t)
        for nhan, m, gop, text in dong:
            if gop and not m:
                print(f"  [{t}] {'THÊM ĐÚNG' if nhan else 'BÁO NHẦM'} {cum_khop(text)} | {text[:95]}")
        for k, i in (("mh", 1), ("gop", 2)):
            v = dem(dong, i)
            tong[k] = [a + b for a, b in zip(tong[k], v)]
            print(f"{t:9} {'mô hình' if k == 'mh' else '+ luật':8} bắt {v[0]}/{v[1]} ({100 * v[0] / v[1]:.1f}%)  không báo nhầm {v[2]}/{v[3]} ({100 * v[2] / v[3]:.1f}%)")
    print("TỔNG", json.dumps(tong))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "qwen3-suco7")
