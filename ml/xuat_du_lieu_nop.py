"""Xuất bộ file dữ liệu AI gửi kèm báo cáo: docs/du-lieu-ai/ (jsonl mỗi dòng một câu, một file Excel gộp, README) và file zip.

    python ml/xuat_du_lieu_nop.py
"""
import json
import sys
import zipfile
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

ML = Path(__file__).resolve().parent
sys.path[:0] = [str(ML / "thuc_te"), str(ML / "thuc_nghiem")]
from cham_thuc_te import c, che_them  # noqa: E402
import do_luat  # noqa: E402

RA = ML.parent / "docs" / "du-lieu-ai"
LOAI, MUC = c.LOAI_VI, c.MUC_VI
NHOM = {"technician": "Thợ kỹ thuật", "cleaning_team": "Vệ sinh", "pest_control": "Diệt côn trùng", "network_provider": "Nhà mạng",
        "security": "Bảo vệ", "building_engineering": "Kỹ thuật toà nhà", "accounting": "Kế toán", "management": "Quản lý"}
VAI = {True: "có", False: "không", None: "không chấm"}
MO_HINH = "qwen3-suco7"
NGUONG_NGHI = 0.003
LUAT = {"Gas": "rò gas", "Trapped": "mắc kẹt", "Fire": "cháy", "Electric": "điện", "Injury": "thương tích"}


def doc(p):
    return [json.loads(x) for x in (ML / p).read_text(encoding="utf8").splitlines() if x.strip()]


def ghi_jsonl(ten, ds):
    (RA / ten).write_text("".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) + "\n" for x in ds), encoding="utf8", newline="\n")


def hoi_thoai(x):
    """Mẫu huấn luyện đúng khuôn mô hình nhận: hướng dẫn hệ thống, câu của cư dân, câu trả lời JSON."""
    import run_test
    tra_loi = {k: x[k] for k in ("category", "handler", "priority", "is_dangerous", "need_more_info", "follow_up_question", "summary")}
    return {"messages": [{"role": "system", "content": run_test.SYSTEM_PROMPT}, {"role": "user", "content": x["text"]},
                         {"role": "assistant", "content": json.dumps(tra_loi, ensure_ascii=False)}]}


def trang(wb, ten, cot, dong, rong):
    ws = wb.create_sheet(ten)
    ws.append(cot)
    for d in dong:
        ws.append(d)
    for o, w in zip(ws[1], rong):
        o.font, o.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F4E79")
        ws.column_dimensions[o.column_letter].width = w
    for r in ws.iter_rows(min_row=2):
        for o in r:
            o.alignment = Alignment(wrap_text=False, vertical="top")
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions


def ten_loai(x):
    return LOAI[x] if isinstance(x, str) else " / ".join(LOAI[k] for k in x)


def du_doan(o):
    """Cột kết quả của mô hình từ đầu ra JSON."""
    if not o:
        return ["không trả lời", "", "", "", ""]
    return [LOAI.get(o.get("category"), o.get("category")), MUC.get(o.get("priority"), o.get("priority")), VAI[bool(o.get("is_dangerous"))],
            VAI[bool(o.get("need_more_info"))], o.get("follow_up_question", "")]


def dung(ca, o):
    """Chấm như Bảng 5.3 (run_test.score_case): câu mơ hồ cũng tính, để lọc cột đúng/sai ra đúng tỉ lệ trong báo cáo."""
    if not o:
        return ["sai", "sai", "sai" if ca["dangerous"] is not None else ""]
    d = lambda v: "đúng" if v else "sai"
    return [d(o.get("category") in ca["category"]), d(o.get("priority") == ca["priority"]),
            d(bool(o.get("is_dangerous")) == ca["dangerous"]) if ca["dangerous"] is not None else ""]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    RA.mkdir(exist_ok=True)
    train, val = doc("train/train_suco7.jsonl"), doc("train/val_suco7.jsonl")
    b120, b200, b1000 = doc("test_cases.jsonl"), doc("probe_cases.jsonl"), doc("thuc_nghiem/bo_1000.jsonl")
    that = [{"id": x["id"], "text": che_them(x["text"]), "category": x["category"], "priority": x["priority"], "dangerous": x["dangerous"], "vague": x["vague"],
             "source": x["duong_dan"]} for x in doc("thuc_te/bo_giu_lai.jsonl")]
    moi = [{**x, "text": che_them(x["text"])} for x in doc("bo_mu/ket_qua_tung_cau.jsonl")]
    # Bộ đo mức "nghi nguy hiểm" của ứng dụng (MaintenanceTriageService.SuspicionThreshold).
    nghi = [{"id": x["id"], "text": che_them(x["text"]), "priority": x["priority"], "dangerous": x["dangerous"], "ai_dangerous": x["goc"],
             "rule_dangerous": x["luat"], "ai_probability": x["that"], "suspected": not x["goc"] and not x["luat"] and x["that"] >= NGUONG_NGHI}
            for x in doc("bo_mu2/mu2/tung_cau.jsonl")]
    giu = lambda ds: [{k: x[k] for k in ("id", "text", "category", "priority", "dangerous", "vague")} for x in ds]
    ghi_jsonl("train.jsonl", train)
    ghi_jsonl("validation.jsonl", val)
    ghi_jsonl("train_chat.jsonl", map(hoi_thoai, train))
    ghi_jsonl("validation_chat.jsonl", map(hoi_thoai, val))
    ghi_jsonl("test_120.jsonl", giu(b120))
    ghi_jsonl("test_200.jsonl", giu(b200))
    ghi_jsonl("test_1000.jsonl", giu(b1000))
    ghi_jsonl("test_phan_anh_that.jsonl", that)
    ghi_jsonl("test_phan_anh_moi.jsonl", giu(moi))
    ghi_jsonl("test_nghi_nguy_hiem.jsonl", nghi)

    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    cot = ["STT", "Mô tả của cư dân", "Loại sự cố", "Nhóm tiếp nhận", "Mức ưu tiên", "Nguy hiểm", "Cần hỏi lại", "Câu hỏi lại", "Tóm tắt"]
    hang = lambda ds: [[i, x["text"], LOAI[x["category"]], NHOM.get(x["handler"], x["handler"]), MUC[x["priority"]], VAI[x["is_dangerous"]], VAI[x["need_more_info"]],
                        x["follow_up_question"], x["summary"]] for i, x in enumerate(ds, 1)]
    trang(wb, f"Train {len(train)}", cot, hang(train), [6, 100, 12, 18, 12, 11, 12, 50, 50])
    trang(wb, f"Validation {len(val)}", cot, hang(val), [6, 100, 12, 18, 12, 11, 12, 50, 50])
    ct = ["STT", "Mô tả", "Loại đúng", "Mức đúng", "Nguy hiểm", "Mô tả mơ hồ"]
    kq = ["AI: loại", "AI: mức", "AI: nguy hiểm", "AI: hỏi lại", "AI: câu hỏi", "Loại", "Mức", "Nguy hiểm"]
    ket = lambda bo: {x["id"]: x["output"] for x in doc(f"results_suco6/{bo}/detail_{MO_HINH}.jsonl")}
    for ten, ds, kq_bo in (("Thử 120", b120, ket("120")), ("Thử 200 khó", b200, ket("200")), ("Thử 1000", b1000, ket("1000")), ("Phản ánh thật", that, ket("that_500")),
                          ("Phản ánh mới 208", moi, {x["id"]: x["output"] for x in moi})):
        trang(wb, ten, ct + ["Nguồn"] * (ten == "Phản ánh thật") + [f"{k}" if i < 5 else f"{k}: đúng/sai" for i, k in enumerate(kq)] + ["Luật từ khoá"],
              [[x["id"], x["text"], ten_loai(x["category"]), MUC[x["priority"]], VAI[x["dangerous"]], VAI[bool(x.get("vague"))]] + ([x["source"]] if ten == "Phản ánh thật" else [])
               + du_doan(kq_bo[x["id"]]) + dung(x, kq_bo[x["id"]]) + [LUAT.get(do_luat.bat(x["text"]), "")] for x in ds],
              [6, 95, 16, 12, 12, 12] + ([30] if ten == "Phản ánh thật" else []) + [14, 12, 14, 12, 40, 14, 14, 16, 16])
    trang(wb, "Nghi nguy hiểm 208", ct[:2] + ["Mức đúng", "Nguy hiểm", "AI báo nguy hiểm", "Luật từ khoá bắt", "Xác suất nguy hiểm của AI", "Đánh dấu nghi nguy hiểm"],
          [[x["id"], x["text"], MUC[x["priority"]], VAI[x["dangerous"]], VAI[x["ai_dangerous"]], VAI[x["rule_dangerous"]], x["ai_probability"], VAI[x["suspected"]]]
           for x in nghi], [6, 95, 12, 12, 18, 18, 26, 26])
    wb.save(RA / "DuLieu_va_KetQua_AI.xlsx")
    (RA / "README.txt").write_text(f"""DỮ LIỆU MÔ HÌNH PHÂN LOẠI SỰ CỐ ({MO_HINH})
Mỗi file .jsonl là UTF-8, mỗi dòng một câu.

train.jsonl                {len(train)} câu huấn luyện, gồm cả phản ánh thật đã che tên, số điện thoại
validation.jsonl           {len(val)} câu kiểm tra trong lúc huấn luyện
train_chat.jsonl           như train.jsonl, ở khuôn hội thoại (system, user, assistant) đưa vào mô hình
validation_chat.jsonl      như validation.jsonl, ở khuôn hội thoại
test_120.jsonl             {len(b120)} câu thường gặp, do nhóm viết
test_200.jsonl             {len(b200)} câu khó (không dấu, viết tắt, nói giảm), do nhóm viết
test_1000.jsonl            {len(b1000)} câu tự xây dựng: 250 tình huống, mỗi tình huống bốn cách viết; không phải dữ liệu thật
test_phan_anh_that.jsonl   {len(that)} phản ánh thật từ cổng công khai tuongtac.hue.gov.vn, giữ riêng, không có trong train;
                           nhãn do AI gắn, nhóm đã rà lại toàn bộ
test_phan_anh_moi.jsonl    {len(moi)} phản ánh cùng cổng, gửi từ 29/11 đến 20/12/2026, lấy sau khi mô hình và luật đã cố định, chỉ chấm
                           một lần; nhãn do AI gắn, sau đó nhóm đã rà lại toàn bộ
test_nghi_nguy_hiem.jsonl  {len(nghi)} phản ánh khác trên cùng cổng, dùng đo mức "nghi nguy hiểm"; ngưỡng xác suất {str(NGUONG_NGHI).replace(".", ",")} và nhãn được
                           chốt trước khi chạy mô hình, chỉ chấm một lần; nhãn do AI gắn, sau đó nhóm đã rà lại
DuLieu_va_KetQua_AI.xlsx   toàn bộ dữ liệu trên, câu trả lời của mô hình cho từng câu thử và cột luật từ khoá nguy hiểm
                           (ứng dụng coi là nguy hiểm khi mô hình hoặc luật báo). Lọc cột "Loại: đúng/sai" hoặc "Mức: đúng/sai" ở
                           mỗi trang thử ra đúng tỉ lệ trong Bảng 5.3; câu mơ hồ cũng được chấm.

Câu thử trùng câu huấn luyện: bộ 120 có hai câu ngắn (số 84 và 89) chỉ khác câu huấn luyện ở dấu tiếng Việt; bộ 200 có hai câu
không có chữ (số 86 và 87). Các bộ còn lại không có câu trùng.

Trang "Nghi nguy hiểm 208" và tệp test_nghi_nguy_hiem.jsonl: ai_dangerous mô hình báo nguy hiểm, rule_dangerous luật bắt, ai_probability xác suất
nguy hiểm mô hình đưa ra, suspected ứng dụng đánh dấu nghi nguy hiểm để quản lý xem lại (không đổi mức ưu tiên).

Các trường: category loại sự cố; handler nhóm tiếp nhận; priority mức ưu tiên (low, medium, high, urgent); is_dangerous / dangerous nguy hiểm
(null là không chấm); need_more_info cần hỏi lại; follow_up_question câu hỏi lại; summary tóm tắt; vague mô tả mơ hồ. Ở bộ thử, category là
danh sách các loại được chấp nhận.
""", encoding="utf8")
    z = RA.parent / "DuLieu_AI.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
        for p in sorted(RA.iterdir()):
            f.write(p, p.name)
    for p in sorted(RA.iterdir()):
        n = sum(1 for _ in open(p, encoding="utf8")) if p.suffix == ".jsonl" else ""
        print(p.name, n, p.stat().st_size)
    print(z, z.stat().st_size)


if __name__ == "__main__":
    main()
