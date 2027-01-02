"""Cấy lỗi vào sơ đồ và kiểm tra bộ kiểm tra bắt được (bộ kiểm tra mà không bắt lỗi thì vô dụng)."""
import copy

import kiem_tra_so_do as kt
import so_do_v2 as sd

ALL = sd.diagrams()


def run(mutate):
    ds = copy.deepcopy(ALL)
    mutate({d["name"]: d for d in ds})
    return kt.check_all(ds)


def find(prefix, ds):
    return next(d for n, d in ds.items() if n.startswith(prefix))


def drop_check_before_decision(ds):
    d = find("Hinh 3.15", ds)
    next(n for n in d["nodes"] if n["key"] == "w1")["name"] = "Áp luật nguy hiểm"   # trước nút quyết định không còn là hành động kiểm tra


def diamond_to_diamond(ds):
    d = find("Hinh 3.7", ds)
    for e in d["edges"]:
        if e["from"] == "d3" and e["to"] == "b9":
            e["to"], e["points"] = "d4", []   # nhánh AI lỗi đi thẳng vào nút quyết định sau
    d["edges"] = [e for e in d["edges"] if e["from"] != "b9"]
    d["nodes"] = [n for n in d["nodes"] if n["key"] != "b9"]


def rd_crossing_lines(ds):
    d = find("Hinh 2.2", ds)
    e = next(e for e in d["edges"] if e["from"] == "CanHo" and e["to"] == "HoaDon")
    e["points"] = [[1590, 450], [1200, 450], [1200, 790]]   # cắt đường khu vực chung của toà


def use_case_line_through_ellipse(ds):
    d = find("Hinh 1.6", ds)
    e = next(e for e in d["edges"] if e["from"] == "ktv" and e["to"] == "uc16")
    e["from"], e["to"] = "cd", "uc14"; e.pop("points", None)   # nối người dùng sang UC14 ở cột bên kia, xuyên qua các use case ở giữa


def isolated_entity(ds):
    d = find("Hinh 2.1", ds)
    d["edges"] = [e for e in d["edges"] if "NHAT_KY_HE_THONG" not in (e["from"], e["to"])]


def tiny_text(ds):
    find("Hinh 2.1", ds)["fontSize"] = 8


def message_without_activation(ds):
    d = find("Hinh 3.13", ds)
    d["edges"][1].pop("activationHeight", None)
    d["edges"][0].pop("activationHeight", None)


def composite_on_restrict(ds):
    d = find("Hinh 3.8", ds)
    next(e for e in d["edges"] if e["from"] == "CanHo" and e["to"] == "CuTru")["agg1"] = "composite"


def wrong_cardinality(ds):
    d = find("Hinh 2.1", ds)
    next(e for e in d["edges"] if e["from"] == "MUC_UU_TIEN")["mult1"] = "(1,1)"


def one_to_one_as_many(ds):
    d = find("Hinh 2.1", ds)
    next(e for e in d["edges"] if e["from"] == "NGUOI_DUNG" and e["to"] == "r25")["mult1"] = "(0,n)"


def rd_missing_key(ds):
    d = find("Hinh 2.2", ds)
    n = next(n for n in d["nodes"] if n["key"] == "ChiTietHoaDon")
    n["columns"] = [c for c in n["columns"] if c["name"] != "LoaiDichVuId"]


def internal_use_case(ds):
    d = find("Hinh 1.6", ds)
    next(n for n in d["nodes"] if n["key"] == "uc22")["name"] = "Hỏi lại AI"


def stale_attribute(ds):
    d = find("Hinh 2.1", ds)
    next(n for n in d["nodes"] if n["key"] == "TOA_NHA")["attrs"].append({"name": "SoLuongTang"})


def two_questions_in_one_decision(ds):
    next(n for n in find("Hinh 3.15", ds)["nodes"] if n["key"] == "d2_q")["name"] = "Khẩn cấp hoặc mô tả rõ?"


def rd_missing_erd_column(ds):
    n = next(n for n in find("Hinh 2.2", ds)["nodes"] if n["key"] == "HoSoTho")
    n["columns"] = [c for c in n["columns"] if c["name"] != "SanSang"]


def use_case_outside_frame(ds):
    next(n for n in find("Hinh 1.6", ds)["nodes"] if n["key"] == "uc03")["x"] -= 60


def test_clean():
    assert run(lambda ds: None) == []


def test_each_injected_bug_is_caught():
    for mutate, needle in [(drop_check_before_decision, "Kiểm tra"), (message_without_activation, "thanh kích hoạt"),
                           (composite_on_restrict, "hợp thành"), (wrong_cardinality, "MucUuTien"),
                           (internal_use_case, "bước nội bộ"), (stale_attribute, "SoLuongTang"),
                           (diamond_to_diamond, "hai hình thoi"), (rd_crossing_lines, "cắt đường"),
                           (use_case_line_through_ellipse, "đi xuyên"), (isolated_entity, "đứng lẻ"), (tiny_text, "chữ chỉ còn"),
                           (rd_missing_key, "thiếu khoá LoaiDichVuId"),
                           (one_to_one_as_many, "HoSoTho.NguoiDungId"),
                           (two_questions_in_one_decision, "gộp hai câu hỏi"), (rd_missing_erd_column, "thiếu cột SanSang"),
                           (use_case_outside_frame, "chạm khung")]:
        errs = run(mutate)
        assert any(needle in e for e in errs), (mutate.__name__, errs)


if __name__ == "__main__":
    test_clean()
    test_each_injected_bug_is_caught()
    print("ok: sơ đồ sạch, 16/16 lỗi cấy đều bị bắt")
