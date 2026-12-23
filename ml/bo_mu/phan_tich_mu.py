"""Phân tích phụ sau khi đã chấm bộ mù. Chỉ đọc ket_qua_tung_cau.jsonl, không gọi lại mô hình, không đổi kết quả chính.

Viết trong lúc lượt chấm đang chạy, trước khi có kết quả. In mã câu, không in nội dung phản ánh.
"""
import sys
from collections import Counter

import bo_mu
import cham_mu

BO = ("luat", "mo_hinh", "ket_hop")


def bao(x: dict) -> dict:
    luat, mo = bool(x["luat"]), (x["output"] or {}).get("is_dangerous") is True
    return {"luat": luat, "mo_hinh": mo, "ket_hop": luat or mo}


def in_nguy(ten: str, cau: list) -> None:
    print(f"\n{ten}: {len(cau)} câu, {sum(x['dangerous'] for x in cau)} nguy hiểm")
    for k in BO:
        r = cham_mu.nguy_hiem([(x["dangerous"], bao(x)[k]) for x in cau])
        print(f"  {k:8} TP {r['TP']} FP {r['FP']} FN {r['FN']} TN {r['TN']} | P {r['precision']['ti_le']} R {r['recall']['ti_le']} {r['recall']['ktc95']} F1 {r['F1']}")


def main() -> None:
    tat_ca = bo_mu.doc(bo_mu.HERE / "ket_qua_tung_cau.jsonl")
    ro = [x for x in tat_ca if x["dangerous"] is not None]
    in_nguy("Toàn bộ câu rõ", ro)
    in_nguy("Bỏ ca ranh giới", [x for x in ro if not x["ranh_gioi"]])
    in_nguy("Chỉ ca mức cao/khẩn cấp", [x for x in ro if x["priority"] in ("high", "urgent")])
    for k in BO:
        print(f"\n{k} bỏ sót:", [f"M{x['id']:03d}{'*' if x['ranh_gioi'] else ''}" for x in ro if x["dangerous"] and not bao(x)[k]])
        print(f"{k} báo thừa:", [f"M{x['id']:03d}" for x in ro if not x["dangerous"] and bao(x)[k]])
    print("\nchỉ luật bắt được (mô hình sót):", [x["id"] for x in ro if x["dangerous"] and bao(x)["luat"] and not bao(x)["mo_hinh"]])
    print("loại sai (nhãn chính -> mô hình):", Counter((x["category"][0], (x["output"] or {}).get("category")) for x in tat_ca
                                                         if (x["output"] or {}).get("category") not in x["category"]).most_common(12))
    chinh = sum((x["output"] or {}).get("category") == x["category"][0] for x in tat_ca)
    print("loại đúng nếu chỉ nhận nhãn chính:", cham_mu.ti_le(chinh, len(tat_ca)))
    print("mức (nhãn -> mô hình):", sorted(Counter((x["priority"], (x["output"] or {}).get("priority")) for x in tat_ca).items(), key=str))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
