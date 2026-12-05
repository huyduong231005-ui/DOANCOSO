"""Sơ đồ của báo cáo sau góp ý tuần 6 của GVHD (24/11/2026), dựng bằng StarUML.

Chạy: python docs/baocao/tools/so_do_v2.py
  -> docs/baocao/staruml/BaoCao_DACN_v2.mdj   (file StarUML gốc)
  -> docs/baocao/images_v2/Hinh x.y ....png   (ảnh xuất từ StarUML, nền trắng)

Quy cách theo góp ý:
- Sơ đồ trải theo chiều ngang, đặt trên trang ngang của báo cáo (không xoay ảnh).
- Sơ đồ hoạt động: mỗi ô là một hành động cụ thể (động từ + đối tượng, không diễn giải); trước mỗi nút
  quyết định là một hành động kiểm tra, nút quyết định là một câu hỏi; nhiều luồng vào thì qua nút gộp.
- Sơ đồ tuần tự: thanh kích hoạt kéo dài tới lúc trả về, mọi mũi tên (trừ mũi tên đầu) đi ra từ thanh kích hoạt.
- ERD: thực thể (khoá chính gạch chân), mối kết hợp hình thoi, bản số (min,max) đặt cạnh thực thể;
  người dùng và cư dân là một (NGUOI_DUNG), cư trú là mối kết hợp chứ không phải hợp thành.
- Tên use case là mục tiêu của tác nhân; không vẽ bước nội bộ của hệ thống thành use case.
"""
import json
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageFont

import staruml_cli
import uml_spec_ch3  # noqa: F401  (nạp trước để tránh vòng import uml_spec <-> uml_spec_ch3)
import uml_spec

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
MDJ = ROOT / "staruml" / "BaoCao_DACN_v2.mdj"
IMG = ROOT / "images_v2"
WORK = ROOT / "staruml" / "_work_v2"

F13 = ImageFont.truetype(r"C:\Windows\Fonts\times.ttf", 13)
F13B = ImageFont.truetype(r"C:\Windows\Fonts\timesbd.ttf", 13)
F14 = ImageFont.truetype("C:/Windows/Fonts/times.ttf", 14)
F14B = ImageFont.truetype("C:/Windows/Fonts/timesbd.ttf", 14)
F15 = ImageFont.truetype(r"C:\Windows\Fonts\times.ttf", 15)       # ERD: chữ lớn hơn để in ra vẫn đọc được
F15B = ImageFont.truetype(r"C:\Windows\Fonts\timesbd.ttf", 15)


# ======================================================================= sơ đồ hoạt động
class Act:
    """Sơ đồ hoạt động làn dọc. Toạ độ theo (làn, độ lệch trong làn, hàng). Mọi nút được ghi lại kích thước
    để tính điểm gấp của luồng."""

    LW, ROW, AW, AH = 270, 62, 170, 40

    def __init__(self, lanes, title, name, model, widths=None):
        self.lanes, self.title, self.name, self.model = lanes, title, name, model
        self.widths = widths or [self.LW] * len(lanes)
        self.nodes, self.edges, self.g = [], [], {}
        self.x0 = [20 + sum(self.widths[:i]) for i in range(len(lanes))]

    def cx(self, lane, dx=0):
        return self.x0[lane] + self.widths[lane] // 2 + dx

    def y(self, row):
        return 60 + row * self.ROW

    def _add(self, key, kind, lane, row, w, h, dx=0, name=None):
        x, y = self.cx(lane, dx) - w // 2, self.y(row) - h // 2
        n = {"key": key, "kind": kind, "x": x, "y": y, "w": w, "h": h}
        if name:
            n["name"] = name
        self.nodes.append(n)
        self.g[key] = (x, y, w, h)

    def act(self, key, lane, row, name, dx=0, w=None):
        self._add(key, "action", lane, row, w or self.AW, self.AH, dx, name)

    def dec(self, key, lane, row, question, dx=0, left=False):
        """Nút quyết định. Vị trí câu hỏi chọn ở spec(), khi đã biết các nhánh đi ra phía nào."""
        self._add(key, "decision", lane, row, 34, 34, dx)
        x, y, w, h = self.g[key]
        tw = int(F13.getlength(question)) + 10
        self.nodes.append({"key": key + "_q", "kind": "text", "name": question, "x": x + w + 4, "y": y - 20,
                           "w": tw, "h": 18})

    def merge(self, key, lane, row, dx=0):
        self._add(key, "merge", lane, row, 34, 34, dx)

    def start(self, key, lane, row, dx=0):
        self._add(key, "initial", lane, row, 20, 20, dx)

    def final(self, key, lane, row, dx=0):
        self._add(key, "final", lane, row, 26, 26, dx)

    # điểm neo
    def T(self, k): x, y, w, h = self.g[k]; return [x + w // 2, y]
    def B(self, k): x, y, w, h = self.g[k]; return [x + w // 2, y + h]
    def L(self, k): x, y, w, h = self.g[k]; return [x, y + h // 2]
    def R(self, k): x, y, w, h = self.g[k]; return [x + w, y + h // 2]

    def flow(self, a, b, guard=None, points=None):
        e = {"kind": "flow", "from": a, "to": b}
        if guard:
            e["guard"] = guard
        if points is None:
            points = self.auto(a, b)
        if points:
            e["points"] = points
        if guard and points:
            # Nhãn điều kiện gắn ở đầu đường (sát hình thoi), lệch dọc theo đường rồi lệch sang trái của hướng đi:
            # nhánh ngang thì chữ nằm trên đường, nhánh đi xuống thì chữ nằm bên phải đường; không chữ nào đè lên đường.
            (x1, y1), (x2, y2) = points[0], points[1]
            tw = F13.getlength("[" + guard + "]")
            doc = x1 == x2
            doc_theo, ngang = (16, tw / 2 + 6) if doc else (tw / 2 + 8, 13)
            goc = math.atan2(ngang, doc_theo)
            e["labelEdgePosition"] = 2          # đầu đường (tail)
            e["labelDistance"] = int(math.hypot(doc_theo, ngang))
            e["labelAlpha"] = round(goc if (x2 > x1 or y2 > y1) else -goc, 4)
        self.edges.append(e)

    def auto(self, a, b):
        """Thẳng nếu thẳng hàng; ngược lại đi ngang rồi xuống (hoặc xuống rồi ngang)."""
        ax, ay, aw, ah = self.g[a]
        bx, by, bw, bh = self.g[b]
        acx, acy, bcx, bcy = ax + aw // 2, ay + ah // 2, bx + bw // 2, by + bh // 2
        if abs(acx - bcx) < 4:
            return [self.B(a), self.T(b)] if bcy > acy else [self.T(a), self.B(b)]
        if abs(acy - bcy) < 4:
            return [self.R(a), self.L(b)] if bcx > acx else [self.L(a), self.R(b)]
        # ngang từ cạnh bên của a tới trục của b, rồi dọc vào đỉnh (hoặc đáy) của b
        start = self.R(a) if bcx > acx else self.L(a)
        end = self.T(b) if bcy > acy else self.B(b)
        return [start, [bcx, start[1]], end]

    def spec(self):
        # Câu hỏi của nút quyết định: thử lần lượt các chỗ (bên không có nhánh đi ngang, trên lệch phải, trên lệch
        # trái), lấy chỗ đầu tiên nằm gọn trong làn và không đè lên hộp, hình thoi nào.
        hop = [(n["x"], n["y"], n["x"] + n["w"], n["y"] + n["h"]) for n in self.nodes
               if n["kind"] in ("action", "decision", "merge", "initial", "final")]

        def trung(r):
            return any(r[0] < b[2] and b[0] < r[2] and r[1] < b[3] and b[1] < r[3] for b in hop)

        for n in self.nodes:
            if not n["key"].endswith("_q"):
                continue
            k = n["key"][:-2]
            x, y, w, h = self.g[k]
            lane = max(i for i, x0 in enumerate(self.x0) if x0 <= x)
            l0, l1 = self.x0[lane] + 4, self.x0[lane] + self.widths[lane] - 4
            huong = set()
            for e in self.edges:
                if e["from"] == k and e.get("points"):
                    (ax, ay), (bx, by) = e["points"][0], e["points"][1]
                    if ay == by:
                        huong.add("phai" if bx > ax else "trai")
            tw, cy = n["w"], y + h // 2 - 20
            cho = []
            if "phai" not in huong:
                cho.append((x + w + 4, cy))
            if "trai" not in huong:
                cho.append((x - 4 - tw, cy))
            cho += [(x + w // 2 + 8, y - 24), (x + w // 2 - 8 - tw, y - 24)]
            for qx, qy in cho:
                if l0 <= qx and qx + tw <= l1 and not trung((qx, qy, qx + tw, qy + n["h"])):
                    n["x"], n["y"] = qx, qy
                    break
            else:
                n["x"], n["y"] = cho[-2]
        bottom = max(n["y"] + n["h"] for n in self.nodes) + 30
        parts = [{"key": f"lane{i}", "kind": "partition", "name": n, "x": self.x0[i], "y": 10,
                  "w": self.widths[i], "h": bottom - 10} for i, n in enumerate(self.lanes)]
        return {"kind": "activity", "model": self.model, "owner": self.title, "name": self.name,
                "title": self.title, "fontSize": 13, "nodes": parts + self.nodes, "edges": self.edges}


def as_is():
    a = Act(["Cư dân", "Lễ tân", "Kỹ thuật trưởng", "Kỹ thuật viên"], "Tiếp nhận và xử lý sự cố (AS-IS)",
            "Hinh 1.1 Quy trinh AS-IS", "Quy trình AS-IS")
    CD, LT, KT, TV = 0, 1, 2, 3
    a.start("i", CD, 0)
    a.act("a1", CD, 1, "Phát hiện sự cố")
    a.act("a2", CD, 2, "Báo sự cố cho lễ tân")
    a.act("b1", LT, 2, "Ghi sổ tiếp nhận")
    a.act("b2", LT, 3, "Báo kỹ thuật trưởng")
    a.act("c1", KT, 3, "Đánh giá mức độ sự cố")
    a.merge("m1", KT, 4)
    a.act("c2", KT, 5, "Kiểm tra thợ đang rảnh")
    a.dec("d1", KT, 6, "Có thợ phù hợp?")
    a.act("c3", KT, 7, "Hẹn lại cư dân", dx=-62, w=118)
    a.act("c4", KT, 7, "Gọi thợ giao việc", dx=62, w=118)
    a.act("t1", TV, 7, "Đến căn hộ kiểm tra")
    a.act("t2", TV, 8, "Sửa chữa sự cố")
    a.act("t3", TV, 9, "Báo đã xử lý xong")
    a.act("b3", LT, 9, "Cập nhật sổ tiếp nhận")
    a.final("f", LT, 10)
    for x, y in [("i", "a1"), ("a1", "a2"), ("a2", "b1"), ("b1", "b2"), ("b2", "c1"), ("c1", "m1"), ("m1", "c2"),
                 ("c2", "d1"), ("c4", "t1"), ("t1", "t2"), ("t2", "t3"), ("t3", "b3"), ("b3", "f")]:
        a.flow(x, y)
    a.flow("d1", "c3", "không", [a.L("d1"), [a.T("c3")[0], a.L("d1")[1]], a.T("c3")])
    a.flow("d1", "c4", "có", [a.R("d1"), [a.T("c4")[0], a.R("d1")[1]], a.T("c4")])
    xl = a.x0[KT] + 12
    a.flow("c3", "m1", points=[a.L("c3"), [xl, a.L("c3")[1]], [xl, a.L("m1")[1]], a.L("m1")])
    return a.spec()


def to_be():
    a = Act(["Cư dân", "Hệ thống", "Quản lý BQL", "Kỹ thuật viên"], "Tiếp nhận và xử lý sự cố (TO-BE)",
            "Hinh 1.4 Quy trinh TO-BE", "Quy trình TO-BE", widths=[252, 264, 240, 214])
    CD, HT, QL, TV = 0, 1, 2, 3
    a.start("i", CD, 0)
    a.merge("m0", CD, 1)
    a.act("a1", CD, 2, "Gửi yêu cầu sự cố", w=146)
    a.act("s1", HT, 2, "Kiểm tra thông tin yêu cầu")
    a.dec("d0", HT, 3, "Thông tin hợp lệ?")
    a.act("s0", HT, 4, "Báo lỗi nhập liệu", dx=-62, w=118)
    a.act("s2", HT, 4, "Phân loại bằng AI", dx=62, w=118)
    a.act("s3", HT, 5, "Lưu yêu cầu", dx=62, w=118)
    a.act("s4", HT, 6, "Kiểm tra thợ phù hợp", dx=62, w=134)
    a.dec("d1", HT, 7, "Có thợ phù hợp?", dx=62, left=True)
    a.act("s5", HT, 8, "Giao việc cho thợ", dx=62, w=118)
    a.act("q1", QL, 7, "Kiểm tra nội dung yêu cầu")
    a.dec("d2", QL, 8, "Chấp nhận yêu cầu?")
    a.act("q2", QL, 9, "Từ chối yêu cầu", dx=-60, w=112)
    a.final("f1", QL, 10, dx=-60)
    a.act("q3", QL, 9, "Phân công thợ", dx=60, w=112)
    a.merge("m2", TV, 10)
    a.act("t1", TV, 11, "Nhận việc được giao")
    a.merge("m3", TV, 12)
    a.act("t2", TV, 13, "Xử lý sự cố")
    a.act("t3", TV, 14, "Cập nhật kết quả xử lý")
    a.act("c1", CD, 14, "Kiểm tra kết quả xử lý")
    a.dec("d3", CD, 15, "Đã khắc phục?")
    a.act("c2", CD, 16, "Báo chưa khắc phục", dx=-60, w=128)
    a.act("c3", CD, 16, "Xác nhận kết quả", dx=64, w=112)
    a.act("s6", HT, 16, "Đóng yêu cầu")
    a.final("f", HT, 17)
    for x, y in [("i", "m0"), ("m0", "a1"), ("a1", "s1"), ("s1", "d0"), ("s2", "s3"), ("s3", "s4"), ("s4", "d1"),
                 ("q1", "d2"), ("q2", "f1"), ("m2", "t1"), ("t1", "m3"), ("m3", "t2"), ("t2", "t3"), ("t3", "c1"),
                 ("c1", "d3"), ("c3", "s6"), ("s6", "f")]:
        a.flow(x, y)
    a.flow("d0", "s0", "không", [a.L("d0"), [a.T("s0")[0], a.L("d0")[1]], a.T("s0")])
    a.flow("d0", "s2", "có", [a.R("d0"), [a.T("s2")[0], a.R("d0")[1]], a.T("s2")])
    yl, xl = a.B("s0")[1] + 14, a.x0[CD] + 14
    a.flow("s0", "m0", points=[a.B("s0"), [a.B("s0")[0], yl], [xl, yl], [xl, a.L("m0")[1]], a.L("m0")])
    a.flow("d1", "s5", "có")
    a.flow("d1", "q1", "không", [a.R("d1"), [a.T("q1")[0], a.R("d1")[1]], a.T("q1")])
    a.flow("d2", "q2", "không", [a.L("d2"), [a.T("q2")[0], a.L("d2")[1]], a.T("q2")])
    a.flow("d2", "q3", "có", [a.R("d2"), [a.T("q3")[0], a.R("d2")[1]], a.T("q3")])
    y10 = a.y(10)
    a.flow("s5", "m2", points=[a.B("s5"), [a.B("s5")[0], y10 + 29], [a.cx(TV) - 40, y10 + 29],
                               [a.cx(TV) - 40, y10], a.L("m2")])
    a.flow("q3", "m2", points=[a.R("q3"), [a.T("m2")[0], a.R("q3")[1]], a.T("m2")])
    a.flow("d3", "c2", "không", [a.L("d3"), [a.T("c2")[0], a.L("d3")[1]], a.T("c2")])
    a.flow("d3", "c3", "có", [a.R("d3"), [a.T("c3")[0], a.R("d3")[1]], a.T("c3")])
    yb = a.y(17) + 34
    xk = a.cx(TV) + 98
    a.flow("c2", "m3", points=[a.B("c2"), [a.B("c2")[0], yb], [xk, yb], [xk, a.R("m3")[1]], a.R("m3")])
    return a.spec()


def activity_ai():
    """Nửa đầu: từ lúc cư dân gửi tới lúc lưu yêu cầu."""
    a = Act(["Cư dân", "Hệ thống web", "Dịch vụ phân loại AI", "Dịch vụ email"],
            "Tiếp nhận và phân loại sự cố", "Hinh 3.7 Hoat dong tiep nhan phan loai",
            "Hoạt động tiếp nhận – phân loại", widths=[200, 400, 200, 200])
    CD, WB, AI, EM = 0, 1, 2, 3
    a.start("i", CD, 0)
    a.merge("m0", CD, 1)
    a.act("a1", CD, 2, "Gửi yêu cầu sự cố", w=146)
    a.act("w1", WB, 2, "Kiểm tra dữ liệu nhập")
    a.dec("d1", WB, 3, "Dữ liệu hợp lệ?", left=True)
    a.act("w0", WB, 4, "Hiển thị lỗi nhập liệu", dx=-95, w=176)
    a.act("w2", WB, 4, "Kiểm tra AI có bật", dx=95, w=176)
    a.dec("d2", WB, 5, "AI đang bật?", dx=95, left=True)
    a.act("x1", AI, 5, "Phân loại mô tả")
    a.act("x2", WB, 6, "Kiểm tra kết quả AI", dx=95, w=176)
    a.dec("d3", WB, 7, "Kết quả hợp lệ?", dx=95)
    # AI tắt và AI trả kết quả hỏng đi chung một nhánh: TriageAsync trả null, yêu cầu giữ lựa chọn của cư dân.
    a.merge("m9", WB, 7, dx=-95)
    a.act("w3", WB, 8, "Gộp lựa chọn cư dân", dx=95, w=176)
    a.act("w9", WB, 8, "Giữ lựa chọn cư dân", dx=-95, w=176)
    a.merge("m1", WB, 9, dx=95)
    a.act("w6", WB, 10, "Áp luật từ khoá nguy hiểm", dx=95, w=176)
    a.act("w4", WB, 11, "Tính hạn xử lý", dx=95, w=176)
    a.act("w5", WB, 12, "Lưu yêu cầu", dx=95, w=176)
    # Thư báo AI lỗi gửi sau khi lưu (trong DispatchAsync), chỉ khi AI đang bật mà không trả kết quả.
    a.act("w7", WB, 13, "Kiểm tra lỗi AI", dx=95, w=176)
    a.dec("d5", WB, 14, "AI bật nhưng lỗi?", dx=95, left=True)
    a.act("x3", EM, 14, "Báo quản trị AI lỗi")
    a.final("f", WB, 15, dx=95)
    a.final("fx3", EM, 15)
    for x, y in [("i", "m0"), ("m0", "a1"), ("a1", "w1"), ("w1", "d1"), ("w2", "d2"), ("x2", "d3"), ("w3", "m1"),
                 ("m1", "w6"), ("w6", "w4"), ("w4", "w5"), ("w5", "w7"), ("w7", "d5"), ("m9", "w9"), ("x3", "fx3")]:
        a.flow(x, y)
    a.flow("d5", "f", "không")
    a.flow("d5", "x3", "có", [a.R("d5"), a.L("x3")])
    a.flow("d1", "w0", "không", [a.L("d1"), [a.T("w0")[0], a.L("d1")[1]], a.T("w0")])
    a.flow("d1", "w2", "có", [a.R("d1"), [a.T("w2")[0], a.R("d1")[1]], a.T("w2")])
    yl, xl = a.B("w0")[1] + 14, a.x0[CD] + 14
    a.flow("w0", "m0", points=[a.B("w0"), [a.B("w0")[0], yl], [xl, yl], [xl, a.L("m0")[1]], a.L("m0")])
    a.flow("d2", "x1", "có", [a.R("d2"), a.L("x1")])
    # Nhánh AI tắt cũng phải qua một hành động: hai hình thoi không nối thẳng vào nhau.
    a.flow("d2", "m9", "không", [a.L("d2"), [a.T("m9")[0], a.L("d2")[1]], a.T("m9")])
    a.flow("w9", "m1", points=[a.B("w9"), [a.B("w9")[0], a.L("m1")[1]], a.L("m1")])
    a.flow("x1", "x2", points=[a.B("x1"), [a.B("x1")[0], a.R("x2")[1]], a.R("x2")])
    a.flow("d3", "m9", "không", [a.L("d3"), a.R("m9")])
    a.flow("d3", "w3", "có")
    return a.spec()


def activity_dieu_phoi():
    """Nửa sau: từ lúc yêu cầu đã lưu tới lúc giao thợ hoặc nhờ quản lý (MaintenanceDispatcher.DispatchAsync)."""
    a = Act(["Hệ thống web", "Dịch vụ email"], "Điều phối sau khi lưu yêu cầu",
            "Hinh 3.15 Hoat dong dieu phoi", "Hoạt động điều phối", widths=[330, 330])
    WB, EM = 0, 1
    a.start("i", WB, 0)
    a.act("w1", WB, 1, "Kiểm tra dấu hiệu nguy hiểm", w=220)
    a.dec("d1", WB, 2, "Rò gas hoặc mắc kẹt?")
    a.act("e0", EM, 2, "Báo quản lý điều người", dx=-40)
    a.act("w2", WB, 3, "Kiểm tra mô tả")
    a.dec("d2", WB, 4, "Mô tả rõ ràng?")
    a.act("e1", EM, 4, "Gửi câu hỏi làm rõ", dx=-40)
    a.act("w3", WB, 5, "Kiểm tra thợ phù hợp")
    a.dec("d3", WB, 6, "Có thợ phù hợp?")
    a.act("e2", EM, 6, "Báo quản lý phân công", dx=-40)
    a.act("w4", WB, 7, "Giao việc cho thợ")
    a.act("w5", WB, 8, "Kiểm tra mức ưu tiên")
    a.dec("d4", WB, 9, "Mức khẩn cấp?")
    a.act("e3", EM, 9, "Gửi thư giao việc", dx=-40)
    a.act("e4", EM, 10, "Báo cả thợ và quản lý", dx=-40)
    for x, y in [("i", "w1"), ("w1", "d1"), ("w2", "d2"), ("w3", "d3"), ("w4", "w5"), ("w5", "d4")]:
        a.flow(x, y)
    a.flow("d1", "e0", "có", [a.R("d1"), a.L("e0")])
    a.flow("d1", "w2", "không")
    a.flow("d2", "e1", "không", [a.R("d2"), a.L("e1")])
    a.flow("d2", "w3", "có")
    a.flow("d3", "e2", "không", [a.R("d3"), a.L("e2")])
    a.flow("d3", "w4", "có")
    a.flow("d4", "e3", "không", [a.R("d4"), a.L("e3")])
    # Sự cố khẩn cấp đã giao thợ: quản lý vẫn nhận thư để theo dõi.
    a.flow("d4", "e4", "có", [a.B("d4"), [a.B("d4")[0], a.L("e4")[1]], a.L("e4")])
    # Mỗi nhánh gửi thư xong là kết thúc: nút kết thúc đặt ngay bên phải, không kéo đường dài về một nút gộp.
    for e, row in (("e0", 2), ("e1", 4), ("e2", 6), ("e3", 9), ("e4", 10)):
        a.final("f" + e, EM, row, dx=120)
        a.flow(e, "f" + e)
    return a.spec()


# ======================================================================= ERD (thực thể – mối kết hợp)
# Mỗi thực thể chỉ ghi khoá và các thuộc tính chính để ERD tổng vừa một trang.
ATTR = {
    "KHU": ["KhuId*", "TenKhu", "DiaChi"],
    "TOA_NHA": ["ToaNhaId*", "MaToaNha", "NgayLapPhi", "TiLePhiTre"],
    "CAN_HO": ["CanHoId*", "MaCanHo", "SoTang", "DienTich", "TinhTrangCanHo"],
    "NGUOI_DUNG": ["NguoiDungId*", "HoTen", "Email", "SoDienThoai"],
    "VAI_TRO": ["VaiTroId*", "TenVaiTro"],
    "QUYEN": ["QuyenId*", "MaQuyen", "TenQuyen"],
    "NHAT_KY_HE_THONG": ["NhatKyHeThongId*", "TenBang", "LoaiThaoTac", "ThoiDiem"],
    "MUC_UU_TIEN": ["MucUuTienId*", "TenMucUuTien", "PhutPhanHoi", "PhutHoanTat"],
    "YEU_CAU_BAO_TRI": ["YeuCauBaoTriId*", "SoYeuCau", "LoaiSuCo", "TrangThaiYeuCau", "NgayBao", "HanXuLy"],
    "ANH_YEU_CAU": ["AnhYeuCauId*", "DuongDan", "GiaiDoan"],
    "LICH_SU_YEU_CAU": ["LichSuYeuCauId*", "TrangThaiMoi", "ThoiDiem"],
    "LOAI_DICH_VU": ["LoaiDichVuId*", "TenLoaiDichVu", "DonViTinh", "DonGia", "CachTinh"],
    "CHI_SO_DICH_VU": ["ChiSoDichVuId*", "Ky", "ChiSoCu", "ChiSoMoi"],
    "HOA_DON": ["HoaDonId*", "SoHoaDon", "LoaiHoaDon", "Ky", "HanThanhToan", "TienPhi", "PhiTreHan", "DaThu", "/ConNo", "TrangThaiHoaDon"],
    "THANH_TOAN": ["ThanhToanId*", "SoTien", "PhuongThuc", "TrangThaiThanhToan"],
}
# Thuộc tính của các mối kết hợp n – n (ghi trong khung nối vào hình thoi).
CU_TRU_ATTR = ["VaiTroTrongHo", "NgayVaoO", "NgayChuyenDi"]
DANG_KY_ATTR = ["SoLuong"]
CHI_TIET_ATTR = ["SoLuong", "DonGia", "/ThanhTien"]


def ent_size(name, attrs):
    w = max([F15B.getlength(name)] + [F15.getlength(a.rstrip("*")) for a in attrs]) + 12
    return int(w), int(34 + 17.5 * len(attrs))


class Er:
    """Thực thể đặt theo toạ độ; hình thoi mặc định ở giữa hai thực thể (có thể đặt tay)."""

    DW, DH = 112, 54

    def __init__(self, name, title, model):
        self.name, self.title, self.model = name, title, model
        self.nodes, self.edges, self.box = [], [], {}

    def ent(self, key, x, y, attrs=None, short=False):
        attrs = ATTR[key] if attrs is None else attrs
        if short:   # thực thể đã mô tả đủ ở hình khác: chỉ ghi khoá chính
            attrs = [attrs[0]]
        w, h = ent_size(key, attrs)
        self.box[key] = (x, y, w, h)
        self.nodes.append({"key": key, "kind": "class", "name": key, "x": x, "y": y, "w": w, "h": h, "autosize": True,
                           "hideVisibility": True,
                           "attrs": [{"name": a.rstrip("*"), "static": a.endswith("*"), "vis": "public"} for a in attrs]})

    def c(self, k):
        x, y, w, h = self.box[k]
        return x + w / 2, y + h / 2

    def rel(self, key, name, a, ca, b, cb, at=None, attrs=None):
        if at is None:
            (ax, ay), (bx, by) = self.c(a), self.c(b)
            at = ((ax + bx) / 2, (ay + by) / 2)
        dw = max(self.DW, int(F13.getlength(name)) + 48)
        x, y = int(at[0] - dw / 2), int(at[1] - self.DH / 2)
        self.nodes.append({"key": key, "kind": "nary", "name": name, "x": x, "y": y, "w": dw, "h": self.DH})
        self.box[key] = (x, y, dw, self.DH)
        for ent, card in ((a, ca), (b, cb)):
            self.edges.append({"kind": "assoc", "from": ent, "to": key, "mult1": card, "lineStyle": 1})
        if attrs:   # thuộc tính của mối kết hợp: ghi trong khung chú thích nối vào hình thoi
            text = "\n".join(attrs)
            w = int(max(F13.getlength(t) for t in attrs)) + 24
            h = int(18 * len(attrs)) + 14
            nx, ny = x + dw // 2 - w // 2, y + self.DH + 40
            self.nodes.append({"key": key + "_a", "kind": "note", "name": text, "x": nx, "y": ny, "w": w, "h": h})
            self.edges.append({"kind": "notelink", "from": key + "_a", "to": key})

    def tam(self, key, cx, cy):
        """Đặt thực thể theo tâm."""
        w, h = ent_size(key, ATTR[key])
        self.ent(key, round(cx - w / 2), round(cy - h / 2))

    def noi(self, key, name, at, a, ca, pa, b, cb, pb, sa=1, sb=1, attrs=None, attr_at=None):
        """Mối kết hợp có đường vuông góc tự đặt. pa, pb: các điểm từ thực thể tới đỉnh hình thoi, đỉnh ghi bằng
        "L", "R", "T", "B" (trái, phải, trên, dưới). sa, sb: phía đặt bản số (1: bên trái hướng đi, -1: bên phải)."""
        dw = max(self.DW, int(F15.getlength(name)) + 52)
        x, y = int(at[0] - dw / 2), int(at[1] - self.DH / 2)
        self.nodes.append({"key": key, "kind": "nary", "name": name, "x": x, "y": y, "w": dw, "h": self.DH})
        self.box[key] = (x, y, dw, self.DH)
        dinh = {"L": [x, at[1]], "R": [x + dw, at[1]], "T": [at[0], y], "B": [at[0], y + self.DH]}
        for ent, card, pts, side in ((a, ca, pa, sa), (b, cb, pb, sb)):
            pts = [dinh[q] if isinstance(q, str) else list(q) for q in pts]
            doc = pts[0][0] == pts[1][0]      # đoạn đầu đi dọc: đẩy bản số ra ngang xa hơn để không đè đường
            self.edges.append({"kind": "assoc", "from": ent, "to": key, "mult1": card, "lineStyle": 0, "points": pts,
                               "multAlpha": side * (1.0 if doc else 0.55), "multDistance": 30 if doc else 31})
        if attrs:
            text = "\n".join(attrs)
            w = int(max(F15.getlength(t) for t in attrs)) + 28
            h = int(19 * len(attrs)) + 16
            self.nodes.append({"key": key + "_a", "kind": "note", "name": text, "x": int(attr_at[0] - w / 2),
                               "y": int(attr_at[1] - h / 2), "w": w, "h": h})
            self.edges.append({"kind": "notelink", "from": key + "_a", "to": key, "lineStyle": 1})

    def ghi_chu(self, key, text, at, toi):
        """Khung ghi chú nối tới các mối kết hợp trong danh sách toi."""
        w = int(max(F15.getlength(t) for t in text.split("\n"))) + 28
        h = 19 * len(text.split("\n")) + 16
        self.nodes.append({"key": key, "kind": "note", "name": text, "x": int(at[0] - w / 2), "y": int(at[1] - h / 2),
                           "w": w, "h": h})
        self.edges += [{"kind": "notelink", "from": key, "to": t, "lineStyle": 1} for t in toi]

    def spec(self):
        return {"kind": "class", "model": self.model, "name": self.name, "title": self.title, "fontSize": 15,
                "nodes": self.nodes, "edges": self.edges}


def erd_tong():
    """ERD toàn hệ thống, trải ngang. Cột trái: tài khoản, phân quyền, nhật ký; giữa: yêu cầu sự cố; phải: toà, căn;
    dưới phải: thu phí. Mọi đường đi vuông góc, vào đúng đỉnh hình thoi, không đường nào cắt đường nào.
    Tầng không có thuộc tính riêng nên là thuộc tính SoTang của căn, không thành thực thể."""
    e = Er("Hinh 2.1 ERD toan he thong", "ERD toàn hệ thống", "ERD – toàn hệ thống")
    for key, cx, cy in [("QUYEN", 80, 120), ("VAI_TRO", 80, 350), ("NGUOI_DUNG", 390, 350), ("NHAT_KY_HE_THONG", 100, 590),
                        ("ANH_YEU_CAU", 480, 120), ("MUC_UU_TIEN", 790, 120), ("YEU_CAU_BAO_TRI", 740, 350),
                        ("LICH_SU_YEU_CAU", 740, 610), ("TOA_NHA", 1060, 120), ("KHU", 1380, 120), ("CAN_HO", 1380, 350),
                        ("CHI_SO_DICH_VU", 1390, 562), ("LOAI_DICH_VU", 1390, 800), ("HOA_DON", 1060, 780),
                        ("THANH_TOAN", 640, 805)]:
        e.tam(key, cx, cy)
    # cơ cấu
    e.noi("r1", "gồm toà", (1230, 120), "KHU", "(0,n)", [(1352, 120), "R"], "TOA_NHA", "(1,1)", [(1104, 120), "L"], 1, 1)
    e.noi("r2", "có căn", (1230, 235), "TOA_NHA", "(0,n)", [(1080, 170), (1080, 235), "L"],
          "CAN_HO", "(1,1)", [(1380, 295), (1380, 235), "R"], 1, -1)
    # tài khoản
    e.noi("r6", "đóng vai", (230, 350), "NGUOI_DUNG", "(0,n)", [(336, 350), "R"], "VAI_TRO", "(0,n)", [(120, 350), "L"], 1, 1)
    e.noi("r7", "được cấp", (80, 235), "VAI_TRO", "(0,n)", [(80, 316), "B"], "QUYEN", "(0,n)", [(80, 162), "T"], -1, 1)
    e.noi("r24", "thao tác", (280, 590), "NGUOI_DUNG", "(0,n)", [(360, 400), (360, 590), "R"],
          "NHAT_KY_HE_THONG", "(0,1)", [(182, 590), "L"], -1, 1)
    e.noi("r5", "cư trú", (930, 30), "NGUOI_DUNG", "(0,n)", [(360, 300), (360, 30), "L"],
          "CAN_HO", "(0,n)", [(1436, 350), (1488, 350), (1488, 30), "R"], 1, 1, CU_TRU_ATTR, (927, 122))
    # sự cố
    e.noi("r11", "báo sự cố", (560, 318), "NGUOI_DUNG", "(0,n)", [(444, 318), "L"],
          "YEU_CAU_BAO_TRI", "(1,1)", [(660, 318), "R"], 1, -1)
    e.noi("r12", "phụ trách", (560, 384), "NGUOI_DUNG", "(0,n)", [(444, 384), "L"],
          "YEU_CAU_BAO_TRI", "(0,1)", [(660, 384), "R"], -1, 1)
    e.noi("r13", "có ảnh", (640, 120), "YEU_CAU_BAO_TRI", "(0,n)", [(700, 284), (700, 120), "R"],
          "ANH_YEU_CAU", "(1,1)", [(546, 120), "L"], 1, 1)
    e.noi("r10", "có mức ưu tiên", (790, 215), "MUC_UU_TIEN", "(0,n)", [(790, 162), "T"],
          "YEU_CAU_BAO_TRI", "(1,1)", [(790, 284), "B"], 1, -1)
    e.noi("r9", "ở khu vực chung", (960, 250), "TOA_NHA", "(0,n)", [(1035, 170), (1035, 205), (960, 205), "T"],
          "YEU_CAU_BAO_TRI", "(0,1)", [(820, 318), (960, 318), "B"], -1, 1)
    e.noi("r8", "xảy ra tại căn", (1120, 350), "CAN_HO", "(0,n)", [(1322, 350), "R"],
          "YEU_CAU_BAO_TRI", "(0,1)", [(820, 350), "L"], 1, -1)
    e.noi("r15", "có lịch sử", (740, 490), "YEU_CAU_BAO_TRI", "(1,n)", [(740, 416), "T"],
          "LICH_SU_YEU_CAU", "(1,1)", [(740, 568), "B"], 1, -1)
    e.noi("r16", "thực hiện", (540, 610), "NGUOI_DUNG", "(0,n)", [(425, 400), (425, 610), "L"],
          "LICH_SU_YEU_CAU", "(0,1)", [(660, 610), "R"], -1, 1)
    e.noi("r23", "phát sinh phí", (930, 600), "YEU_CAU_BAO_TRI", "(0,n)", [(820, 395), (930, 395), "T"],
          "HOA_DON", "(0,1)", [(990, 730), (930, 730), "B"], -1, 1)
    # thu phí
    e.noi("r17", "ghi chỉ số", (1405, 454), "CAN_HO", "(0,n)", [(1405, 406), "T"],
          "CHI_SO_DICH_VU", "(1,1)", [(1405, 510), "B"], 1, -1)
    e.noi("r18", "thuộc loại", (1405, 668), "LOAI_DICH_VU", "(0,n)", [(1405, 738), "B"],
          "CHI_SO_DICH_VU", "(1,1)", [(1405, 615), "T"], -1, 1)
    e.noi("r20", "được lập", (1060, 560), "CAN_HO", "(0,n)", [(1310, 392), (1060, 392), "T"],
          "HOA_DON", "(1,1)", [(1060, 670), "B"], 1, -1)
    e.noi("r19", "đăng ký", (1235, 560), "CAN_HO", "(0,n)", [(1340, 406), (1340, 440), (1235, 440), "T"],
          "LOAI_DICH_VU", "(0,n)", [(1315, 755), (1235, 755), "B"], -1, -1, DANG_KY_ATTR, (1150, 635))
    e.noi("r21", "gồm dịch vụ", (1225, 825), "HOA_DON", "(1,n)", [(1126, 825), "L"],
          "LOAI_DICH_VU", "(0,n)", [(1314, 825), "R"], -1, 1, CHI_TIET_ATTR, (1225, 915))
    e.noi("r22", "được thanh toán", (845, 805), "HOA_DON", "(0,n)", [(994, 805), "R"],
          "THANH_TOAN", "(1,1)", [(725, 805), "L"], 1, 1)
    e.ghi_chu("xor", "Mỗi yêu cầu ở đúng\nmột trong hai nơi", (1190, 293), ["r8", "r9"])
    return e.spec()


# ======================================================================= lược đồ quan hệ (từ CSDL thật)
SCHEMA = json.loads((HERE / "luoc_do.json").read_text(encoding="utf8"))
def _table(ent):
    """Tên thực thể ERD (YEU_CAU_BAO_TRI) → tên bảng (YeuCauBaoTri)."""
    return "".join(w.capitalize() for w in ent.split("_"))


# Bảng trung gian của các mối kết hợp n – n trên ERD.
JUNCTION = {"đóng vai": "NguoiDung_VaiTro", "được cấp": "VaiTro_Quyen", "cư trú": "CuTru",
            "đăng ký": "DangKyDichVu", "gồm dịch vụ": "ChiTietHoaDon"}


def many_min1():
    """Cặp (bảng cha, bảng con) mà mỗi dòng cha phải có ít nhất một dòng con: đầu (1,n) trên ERD."""
    out = set()
    for spec in (erd_tong(),):
        ends = {}
        for e in spec["edges"]:
            if e["kind"] == "assoc":
                ends.setdefault(e["to"], []).append((e["from"], e.get("mult1", "")))
        names = {n["key"]: n["name"] for n in spec["nodes"] if n["kind"] == "nary"}
        for rel, pair in ends.items():
            (a, ca), (b, cb) = pair
            for x, cx, y, cy in ((a, ca, b, cb), (b, cb, a, ca)):
                if cx == "(1,n)":
                    child = JUNCTION.get(names[rel]) or _table(y)
                    out.add((_table(x), child))
    return out




# Cột thường hiện trên lược đồ quan hệ tổng: các thuộc tính chính như ERD (khoá chính, khoá ngoại luôn hiện).
RD_COT = {_table(k): [a.lstrip("/").rstrip("*") for a in v[1:]] for k, v in ATTR.items()}
RD_COT.update(CuTru=CU_TRU_ATTR, DangKyDichVu=DANG_KY_ATTR, ChiTietHoaDon=[a.lstrip("/") for a in CHI_TIET_ATTR])


def rd_cols(table, short=False):
    cols = SCHEMA[table]["columns"]
    keep = RD_COT.get(table, [])
    order = [c for c in cols if c["pk"]] + [c for c in cols if c["fk"] and not c["pk"]] + \
            [c for n in keep for c in cols if c["name"] == n and not c["pk"] and not c["fk"]]
    if short:
        order = [c for c in order if c["pk"]]
    # "/" trước tên: cột CSDL tự tính (thuộc tính suy diễn), cùng ký hiệu với ERD.
    # Không ghi kiểu dữ liệu để lược đồ tổng gọn, chữ đủ lớn khi in.
    return [{"name": ("/" if c.get("generated") else "") + c["name"], "type": "", "pk": c["pk"], "fk": bool(c["fk"]),
             "nullable": c["null"], "unique": c["name"] in natural_keys(table)} for c in order]


def natural_keys(table):
    """Cột là khoá duy nhất đơn. Chỉ mục có điều kiện chỉ tính khi điều kiện là xoá mềm hoặc khác NULL;
    chỉ mục một phần như "mỗi căn một người đại diện" không phải khoá. Khoá ghép nêu ở bảng ràng buộc duy nhất."""
    keys = set()
    for u in SCHEMA[table]["unique"]:
        w = u["where"]
        if len(u["cols"]) == 1 and not any(k in w for k in ("LaDaiDien", "LoaiHoaDon", "NgayChuyenDi", "TrangThaiHoaDon")):
            keys.add(u["cols"][0].replace("NormalizedEmail", "Email").replace("NormalizedUserName", "TenDangNhap")
                     .replace("NormalizedName", "TenVaiTro"))
    return keys


class Rd:
    def __init__(self, name, title, model, skip=()):
        self.name, self.title, self.model = name, title, model
        self.nodes, self.keys, self.skip = [], set(), set(skip)
        self.routes = {}       # (cha, con, cột khoá ngoại) -> hàm(box) trả về danh sách điểm

    def route(self, parent, child, col, fn):
        self.routes[(parent, child, col)] = fn

    def box(self, key):
        n = next(n for n in self.nodes if n["key"] == key)
        return n["x"], n["y"], n["w"], n["h"]

    def anchor(self, parent, child, shift=0):
        """Nối từ cạnh của bảng cha tới cạnh đối diện của bảng con, qua một điểm giữa.
        StarUML tự tính lại hai đầu mút theo điểm giữa, nên điểm giữa quyết định đường vẽ; hai khoá ngoại
        tới cùng một bảng có điểm giữa lệch nhau (shift) để không chồng lên nhau."""
        p, q = self._ends(parent, child)
        mid = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]
        if abs(p[0] - q[0]) >= abs(p[1] - q[1]):
            mid[1] += shift * 2.5
        else:
            mid[0] += shift * 2.5
        return [p, [round(mid[0]), round(mid[1])], q]

    def _ends(self, parent, child, shift=0):
        ax, ay, aw, ah = self.box(parent)
        bx, by, bw, bh = self.box(child)
        lo, hi = max(ax, bx), min(ax + aw, bx + bw)
        if hi - lo > 30:                                   # chồng theo chiều ngang: nối dọc
            x = (lo + hi) // 2 + shift
            return [[x, ay + ah], [x, by]] if ay + ah <= by else [[x, ay], [x, by + bh]]
        lo, hi = max(ay, by), min(ay + ah, by + bh)
        if hi - lo > 20:                                   # chồng theo chiều dọc: nối ngang
            y = (lo + hi) // 2 + shift
            return [[ax + aw, y], [bx, y]] if ax + aw <= bx else [[ax, y], [bx + bw, y]]
        px = ax + aw if ax + aw <= bx else ax              # chéo: cạnh bên bảng cha -> cạnh trên/dưới bảng con
        qy = by if ay + ah <= by else by + bh
        return [[px, ay + ah // 2 + shift], [bx + bw // 2 + shift, qy]]

    def t(self, table, x, y, short=False):
        cols = rd_cols(table, short)
        w, h = uml_spec.entity_size(table, cols)
        self.nodes.append({"key": table, "kind": "entity", "name": table, "x": x, "y": y, "w": w, "h": h,
                           "columns": cols})
        self.keys.add(table)

    def spec(self):
        edges, min1 = [], many_min1()
        for child in sorted(self.keys):
            fks = [c for c in SCHEMA[child]["columns"]
                   if c["fk"] and c["fk"] in self.keys and (c["fk"], child) not in self.skip]
            for c in fks:
                parent = c["fk"]
                cung = [x["name"] for x in fks if x["fk"] == parent]       # nhiều khoá tới cùng một bảng cha
                k = cung.index(c["name"])
                fn = self.routes.get((parent, child, c["name"]))
                e = {"kind": "relation", "from": parent, "to": child, "lineStyle": 0,
                     "card1": "0..1" if c["null"] else "1", "card2": "1..*" if (parent, child) in min1 else "0..*",
                     "points": fn(self.box) if fn else self.anchor(parent, child, (k - (len(cung) - 1) / 2) * 36)}
                if len(cung) > 1:
                    e["name"] = c["name"]
                edges.append(e)
        return {"kind": "erd", "model": self.model, "name": self.name, "title": self.title, "fontSize": 14,
                "nodes": self.nodes, "edges": edges}


def rd_tong():
    """Lược đồ quan hệ toàn hệ thống, trải ngang, cùng bố cục với ERD: tài khoản bên trái, sự cố ở giữa, toà – căn bên
    phải, thu phí phía dưới. Mọi đường vuông góc và không cắt nhau."""
    r = Rd("Hinh 2.2 Luoc do quan he toan he thong", "Lược đồ quan hệ toàn hệ thống", "RD – toàn hệ thống")
    for t, x, y in [("Quyen", 20, 60), ("VaiTro_Quyen", 20, 215), ("VaiTro", 20, 350), ("NguoiDung_VaiTro", 245, 350),
                    ("NguoiDung", 505, 335), ("NhatKyHeThong", 20, 560), ("CuTru", 245, 60), ("AnhYeuCau", 580, 80),
                    ("MucUuTien", 815, 80), ("YeuCauBaoTri", 800, 270), ("LichSuYeuCau", 575, 600), ("HoaDon", 870, 640),
                    ("ThanhToan", 570, 790), ("ToaNha", 1060, 70), ("Khu", 1330, 80), ("CanHo", 1340, 330),
                    ("DangKyDichVu", 1185, 540), ("ChiSoDichVu", 1440, 540), ("ChiTietHoaDon", 1160, 770),
                    ("LoaiDichVu", 1440, 770)]:
        r.t(t, x, y)
    for cha, con, cot, diem in [
            ("VaiTro", "VaiTro_Quyen", "VaiTroId", [(100, 350), (100, 291)]),
            ("Quyen", "VaiTro_Quyen", "QuyenId", [(100, 152), (100, 215)]),
            ("VaiTro", "NguoiDung_VaiTro", "VaiTroId", [(180, 388), (245, 388)]),
            ("NguoiDung", "NguoiDung_VaiTro", "NguoiDungId", [(505, 388), (437, 388)]),
            ("NguoiDung", "CuTru", "NguoiDungId", [(530, 335), (530, 150), (429, 150)]),
            ("CanHo", "CuTru", "CanHoId", [(1532, 400), (1575, 400), (1575, 25), (337, 25), (337, 60)]),
            ("NguoiDung", "NhatKyHeThong", "NguoiThaoTacId", [(550, 443), (550, 615), (221, 615)]),
            ("NguoiDung", "LichSuYeuCau", "NguoiThucHienId", [(630, 443), (630, 600)]),
            ("NguoiDung", "YeuCauBaoTri", "NguoiBaoId", [(681, 365), (800, 365)]),
            ("NguoiDung", "YeuCauBaoTri", "NguoiPhuTrachId", [(681, 415), (800, 415)]),
            ("YeuCauBaoTri", "AnhYeuCau", "YeuCauBaoTriId", [(825, 270), (825, 235), (674, 235), (674, 188)]),
            ("MucUuTien", "YeuCauBaoTri", "MucUuTienId", [(905, 172), (905, 270)]),
            ("ToaNha", "YeuCauBaoTri", "ToaNhaId", [(1095, 194), (1095, 320), (1010, 320)]),
            ("CanHo", "YeuCauBaoTri", "CanHoId", [(1340, 385), (1010, 385)]),
            ("YeuCauBaoTri", "LichSuYeuCau", "YeuCauBaoTriId", [(840, 490), (840, 545), (730, 545), (730, 600)]),
            ("YeuCauBaoTri", "HoaDon", "YeuCauBaoTriId", [(960, 490), (960, 640)]),
            ("Khu", "ToaNha", "KhuId", [(1330, 125), (1223, 125)]),
            ("ToaNha", "CanHo", "ToaNhaId", [(1160, 194), (1160, 260), (1436, 260), (1436, 330)]),
            ("CanHo", "HoaDon", "CanHoId", [(1340, 440), (1050, 440), (1050, 640)]),
            ("CanHo", "DangKyDichVu", "CanHoId", [(1362, 470), (1362, 540)]),
            ("CanHo", "ChiSoDichVu", "CanHoId", [(1490, 470), (1490, 540)]),
            ("LoaiDichVu", "ChiSoDichVu", "LoaiDichVuId", [(1565, 770), (1565, 680)]),
            ("LoaiDichVu", "DangKyDichVu", "LoaiDichVuId", [(1475, 770), (1475, 722), (1340, 722), (1340, 632)]),
            ("LoaiDichVu", "ChiTietHoaDon", "LoaiDichVuId", [(1440, 850), (1356, 850)]),
            ("HoaDon", "ChiTietHoaDon", "HoaDonId", [(1097, 830), (1160, 830)]),
            ("HoaDon", "ThanhToan", "HoaDonId", [(870, 850), (786, 850)])]:
        r.route(cha, con, cot, lambda b, d=diem: [list(q) for q in d])
    return r.spec()


# ======================================================================= use case
def state_machine():
    d = uml_spec.states()
    d["name"] = "Hinh 1.5 So do trang thai yeu cau su co"
    return d


def deployment():
    d = uml_spec_ch3.deployment()
    d["name"] = "Hinh 3.1 Kien truc trien khai"
    return d


UW, UH = 200, 52


def _uc(key, name, cx, cy):
    return {"key": key, "kind": "usecase", "name": name, "x": cx - UW // 2, "y": cy - UH // 2, "w": UW, "h": UH}


def _actor(key, name, cx, top):
    return {"key": key, "kind": "actor", "name": name, "x": cx - 45, "y": top, "w": 90, "h": 80}


def use_case_overview():
    """Chỉ gồm mục tiêu của tác nhân người. Mô hình AI và Dịch vụ email là tác nhân phụ của UC người dùng kích hoạt;
    phân loại, điều phối là bước bên trong UC03 nên không thành use case.
    Đường là đường thẳng nối tâm (StarUML vẽ đường xiên theo tâm hai hình), nên use case của mỗi tác nhân xếp trên
    cung tròn quanh tác nhân đó: các đường toả ra như nan quạt, không đường nào cắt qua use case bên cạnh."""
    Y = 95                                      # chừa hàng trên cho hai tác nhân phụ
    # Thứ tự trên cung và chỗ hai tác nhân phụ được dò sao cho kiem_tra_so_do không báo đường cắt nhau hay xuyên use case.
    cd = [("uc03", "UC03 Báo sự cố"), ("uc22", "UC22 Bổ sung thông tin sự cố"), ("uc02", "UC02 Kích hoạt tài khoản"),
          ("uc04", "UC04 Theo dõi sự cố"), ("uc05", "UC05 Huỷ yêu cầu sự cố"), ("uc06", "UC06 Xác nhận kết quả xử lý"),
          ("uc07", "UC07 Báo sự cố chưa khắc phục"), ("uc19", "UC19 Thanh toán hoá đơn")]
    ql = [("uc10", "UC10 Quản lý cư dân"), ("uc11", "UC11 Phân công xử lý sự cố"),
          ("uc09", "UC09 Quản lý cơ cấu khu – toà – căn hộ"), ("uc08", "UC08 Thu phí sửa chữa"), ("uc12", "UC12 Xem báo cáo sự cố"),
          ("uc17", "UC17 Ghi chỉ số điện nước"), ("uc18", "UC18 Lập hoá đơn"), ("uc20", "UC20 Xử lý thanh toán"),
          ("uc21", "UC21 Xem báo cáo tài chính")]
    qt = [("uc13", "UC13 Quản lý người dùng và phân quyền"), ("uc14", "UC14 Xem nhật ký hệ thống")]

    def cung(cx, cy, r, n, phai=True):
        """n điểm trên cung từ -60° đến 60° quanh (cx, cy), phía phải (hoặc trái) của tâm."""
        goc = [math.radians(-60 + 120 * i / (n - 1)) for i in range(n)]
        return [(round(cx + (1 if phai else -1) * r * math.cos(g)), round(cy + r * math.sin(g))) for g in goc]

    CD, QL, QT = (60, 460 + Y), (1310, 410 + Y), (1310, 850 + Y)
    nodes = [{"key": "sub", "kind": "subject", "name": " ", "x": 140, "y": Y + 10, "w": 1090, "h": 930},
             {"key": "ten", "kind": "text", "name": "Hệ thống quản lý vận hành chung cư", "x": 150, "y": Y + 16, "w": 250, "h": 20}]
    for (k, n), (x, y) in zip(cd, cung(*CD, 335, len(cd))):
        nodes.append(_uc(k, n, x, y))
    for (k, n), (x, y) in zip(ql, cung(*QL, 360, len(ql), phai=False)):
        nodes.append(_uc(k, n, x, y))
    for (k, n), (x, y) in zip(qt, [(1060, 805 + Y), (1060, 890 + Y)]):
        nodes.append(_uc(k, n, x, y))
    nodes += [_uc("uc15", "UC15 Xem việc được giao", 590, 650 + Y), _uc("uc16", "UC16 Cập nhật tiến độ xử lý", 750, 770 + Y),
              _uc("uc01", "UC01 Đăng nhập", 290, 870 + Y)]
    for n in nodes:
        if n["kind"] == "usecase":
            n["h"], n["y"] = 46, n["y"] + 3
    nodes += [_actor("cd", "Cư dân", CD[0], CD[1] - 40), _actor("ql", "Quản lý BQL", QL[0], QL[1] - 40),
              _actor("qt", "Quản trị viên", QT[0], QT[1] - 40), _actor("ai", "Mô hình AI", 360, 0),
              _actor("mail", "Dịch vụ email", 920, 0), _actor("ktv", "Kỹ thuật viên", 620, 955 + Y),
              _actor("nd", "Người dùng", CD[0], 830 + Y)]
    a = lambda x, y: {"kind": "assoc", "from": x, "to": y, "lineStyle": 1}
    edges = [a("cd", k) for k, _ in cd] + [a("ql", k) for k, _ in ql] + [a("qt", k) for k, _ in qt]
    edges += [a("ktv", "uc15"), a("ktv", "uc16"), a("nd", "uc01"), {"kind": "include", "from": "uc16", "to": "uc15", "lineStyle": 1}]
    # UC22 là phần nối tiếp của UC03 khi mô tả mơ hồ: phân loại lại bằng AI và điều phối lại như UC03.
    edges += [{"kind": "extend", "from": "uc22", "to": "uc03", "lineStyle": 1, "stLabelAlpha": -2.32, "stLabelDistance": 42},
              a("ai", "uc03")]
    # Thư: điều phối (UC03, UC22 qua UC03), thư mời cư dân (UC10), giao việc và từ chối (UC11), báo kết quả (UC16),
    # liên kết đặt lại mật khẩu khi quên (UC01).
    edges += [a("mail", k) for k in ("uc03", "uc10", "uc11", "uc16", "uc01")]
    edges += [{"kind": "generalization", "from": "cd", "to": "nd", "lineStyle": 1},
              {"kind": "generalization", "from": "ktv", "to": "nd", "lineStyle": 1},
              {"kind": "generalization", "from": "qt", "to": "ql", "lineStyle": 1},
              # Quản lý ở bên phải, Người dùng ở góc dưới trái: đường thẳng sẽ cắt cả sơ đồ nên đi vòng mép ngoài.
              {"kind": "generalization", "from": "ql", "to": "nd", "lineStyle": 0,
               "points": [[QL[0] + 45, QL[1]], [QL[0] + 90, QL[1]], [QL[0] + 90, 1060 + Y], [CD[0], 1060 + Y], [CD[0], 910 + Y]]}]
    return {"kind": "usecase", "model": "Use case tổng quát", "name": "Hinh 1.6 So do use case tong quat",
            "fontSize": 14, "nodes": nodes, "edges": edges}


def uc_detail(name, title, ucs, rels, actors, links, w, h):
    nodes = [{"key": "sub", "kind": "subject", "name": title, "x": 160, "y": 10, "w": w, "h": h}]
    nodes += [_uc(k, n, x, y) for k, (n, x, y) in ucs.items()]
    nodes += [_actor(k, n, x, y) for k, (n, x, y) in actors.items()]
    # Mỗi quan hệ: (loại, từ, tới) hoặc thêm dict tuỳ chọn, vd lật nhãn «extend» sang phía trống của đường.
    edges = [{"kind": r[0], "from": r[1], "to": r[2], "lineStyle": 1, **(r[3] if len(r) > 3 else {})} for r in rels]
    edges += [{"kind": "assoc", "from": a, "to": u, "lineStyle": 1} for a, u in links]
    return {"kind": "usecase", "model": title, "name": name, "title": title, "fontSize": 13,
            "nodes": nodes, "edges": edges}


def uc03():
    """UC03 phân rã tới chức năng lá mà cư dân thực hiện. AI phân loại và điều phối là bước hệ thống, nằm ở đặc tả."""
    ucs = {"root": ("UC03 Báo sự cố", 500, 300), "vitri": ("Ghi vị trí khu vực chung", 290, 70),
           "noi": ("Chọn nơi xảy ra sự cố", 290, 180), "mota": ("Nhập mô tả sự cố", 710, 130),
           "loai": ("Chọn loại và mức ưu tiên", 290, 460), "anh": ("Đính kèm ảnh hiện trạng", 500, 500),
           "xem": ("Xem kết quả tiếp nhận", 710, 460)}
    rels = [("include", "root", "noi"), ("include", "root", "mota"), ("extend", "vitri", "noi"),
            ("extend", "loai", "root"), ("extend", "anh", "root"), ("include", "root", "xem")]
    actors = {"cd": ("Cư dân", 60, 260), "ai": ("Mô hình AI", 960, 200), "mail": ("Dịch vụ email", 960, 320)}
    d = uc_detail("Hinh 3.2 Use case UC03 Bao su co", "UC03 – Báo sự cố", ucs, rels, actors,
                  [("cd", "root"), ("ai", "root"), ("mail", "root")], 690, 560)
    d["fontSize"] = 14
    return d


def uc11():
    ucs = {"root": ("UC11 Phân công xử lý sự cố", 470, 70),
           "xem": ("Xem danh sách sự cố", 280, 200), "giao": ("Giao kỹ thuật viên", 680, 200),
           "pl": ("Phân loại lại sự cố", 360, 330), "tc": ("Từ chối yêu cầu sự cố", 600, 330)}
    rels = [("include", "root", "xem"), ("include", "root", "giao"),
            ("extend", "pl", "root", {"stLabelAlpha": -1.5708, "stLabelDistance": 36}), ("extend", "tc", "root")]
    actors = {"ql": ("Quản lý BQL", 70, 30), "mail": ("Dịch vụ email", 980, 160)}
    return uc_detail("Hinh 3.3 Use case UC11 Phan cong xu ly su co", "UC11 – Phân công xử lý sự cố", ucs, rels, actors,
                     [("ql", "root"), ("mail", "giao")], 700, 390)


def uc16():
    """UC16 phân rã tới chức năng lá: xem việc, bắt đầu, hoàn tất (ghi kết quả, ảnh), tạm dừng và tiếp tục."""
    X = 100
    ucs = {"root": ("UC16 Cập nhật tiến độ xử lý", 340 + X, 320),
           "u15": ("UC15 Xem việc được giao", 340 + X, 110), "ct": ("Xem chi tiết yêu cầu", 680 + X, 110),
           "bd": ("Bắt đầu xử lý", 640 + X, 200), "ht": ("Hoàn tất xử lý", 640 + X, 400),
           "kq": ("Ghi kết quả xử lý", 920 + X, 340), "anh": ("Tải ảnh nghiệm thu", 920 + X, 470),
           "td": ("Tạm dừng xử lý", 260 + X, 560), "lydo": ("Ghi lý do tạm dừng", 260 + X, 680),
           "tt": ("Tiếp tục xử lý", 560 + X, 600)}
    rels = [("include", "root", "u15"), ("extend", "ct", "u15"), ("extend", "bd", "root"), ("extend", "ht", "root"),
            ("include", "ht", "kq"), ("extend", "anh", "ht"), ("extend", "td", "root"), ("include", "td", "lydo"),
            ("extend", "tt", "root")]
    return uc_detail("Hinh 3.4 Use case UC16 Cap nhat tien do xu ly", "UC16 – Cập nhật tiến độ xử lý", ucs, rels,
                     {"ktv": ("Kỹ thuật viên", 60, 280), "mail": ("Dịch vụ email", 60, 440)},
                     [("ktv", "root"), ("mail", "root")], 1000, 740)


def uc06():
    ucs = {"u6": ("UC06 Xác nhận kết quả xử lý", 400, 130), "u6b": ("UC07 Báo sự cố chưa khắc phục", 400, 340),
           "dg": ("Đánh giá mức hài lòng", 740, 70), "xem": ("Xem kết quả xử lý", 740, 235),
           "lydo": ("Ghi lý do chưa khắc phục", 740, 410)}
    rels = [("include", "u6", "xem"), ("include", "u6b", "xem"), ("extend", "dg", "u6"), ("include", "u6b", "lydo")]
    return uc_detail("Hinh 3.5 Use case UC06 Xac nhan ket qua xu ly", "UC06, UC07 – Xác nhận kết quả xử lý", ucs,
                     rels, {"cd": ("Cư dân", 70, 195)}, [("cd", "u6"), ("cd", "u6b")], 720, 470)


def uc20():
    ucs = {"root": ("UC20 Xử lý thanh toán", 550, 70),
           "xem": ("Xem thanh toán chờ duyệt", 260, 210), "tc": ("Từ chối thanh toán", 840, 210),
           "gn": ("Thu tiền trực tiếp", 300, 370), "duyet": ("Duyệt thanh toán", 550, 390),
           "ht": ("Hoàn tiền", 800, 370)}
    rels = [("include", "root", "xem"), ("extend", "duyet", "root"), ("extend", "tc", "root"),
            ("extend", "gn", "root"), ("extend", "ht", "root")]
    return uc_detail("Hinh 3.6 Use case UC20 Xu ly thanh toan", "UC20 – Xử lý thanh toán", ucs, rels,
                     {"ql": ("Quản lý BQL", 70, 30)}, [("ql", "root")], 840, 450)


# ======================================================================= sơ đồ lớp
def _p(name, typ):
    return {"name": name, "type": typ, "vis": "private"}


def _o(name, params=(), ret=None):
    return {"name": name, "params": [[p, ""] for p in params], "ret": ret, "vis": "public"}


CLS = {
    "Khu": ([_p("tenKhu", "string"), _p("diaChi", "string")], [_o("taoMoi"), _o("capNhat")]),
    "ToaNha": ([_p("maToaNha", "string"), _p("trangThaiToaNha", "int"), _p("ngayLapPhi", "int"),
                _p("soNgayAnHan", "int"), _p("tiLePhiTre", "int")],
               [_o("taoMoi"), _o("capNhat"), _o("tenToa", ret="string")]),
    "CanHo": ([_p("maCanHo", "string"), _p("soTang", "int"), _p("dienTich", "decimal"), _p("soPhongNgu", "int"), _p("tinhTrangCanHo", "int")],
              [_o("taoMoi"), _o("doiTinhTrang"), _o("dangCoNguoiO", ret="bool"), _o("layNguoiDaiDien", ret="CuTru")]),
    "CuTru": ([_p("vaiTroTrongHo", "int"), _p("laDaiDien", "bool"), _p("ngayVaoO", "date"),
               _p("ngayChuyenDi", "date"), _p("ngayXacNhan", "datetime")],
              [_o("themNguoiCuTru"), _o("xacNhanQuaThuMoi"), _o("chuyenDi"), _o("dangO", ret="bool")]),
    "NguoiDung": ([_p("tenDangNhap", "string"), _p("email", "string"), _p("hoTen", "string"),
                   _p("soDienThoai", "string"), _p("soGiayTo", "string")],
                  [_o("dangNhap"), _o("kichHoat", ["matKhau"]), _o("khoaTaiKhoan"), _o("xemViecDuocGiao")]),
    "VaiTro": ([_p("tenVaiTro", "string")], [_o("luuPhanQuyen")]),
    "Quyen": ([_p("maQuyen", "string"), _p("phanHe", "string"), _p("tenQuyen", "string")], [_o("dsVaiTro")]),
    "YeuCauBaoTri": ([_p("soYeuCau", "string"), _p("tieuDe", "string"), _p("moTa", "string"),
                      _p("viTri", "string"), _p("loaiSuCo", "LoaiSuCo"), _p("trangThaiYeuCau", "TrangThaiYeuCau"),
                      _p("ngayBao", "datetime"), _p("hanXuLy", "datetime"), _p("diemDanhGia", "int")],
                     [_o("guiYeuCau"), _o("phanLoaiBangAI"), _o("tinhHanXuLy"), _o("giaoViec", ["kyThuatVien"]),
                      _o("chuyenTrangThai", ["trangThaiMoi", "ghiChu"]), _o("hoanTat", ["ketQuaXuLy"]), _o("boSungThongTin", ["noiDung"]),
                      _o("xacNhanVaDanhGia", ["diem"]), _o("quaHan", ret="bool")]),
    "MucUuTien": ([_p("tenMucUuTien", "string"), _p("phutPhanHoi", "int"), _p("phutHoanTat", "int")],
                  [_o("tinhHan", ["ngayBao"], "datetime")]),
    "AnhYeuCau": ([_p("duongDan", "string"), _p("giaiDoan", "int"), _p("ngayTai", "datetime")], [_o("luuAnh")]),
    "LichSuYeuCau": ([_p("trangThaiMoi", "TrangThaiYeuCau"), _p("thoiDiem", "datetime"), _p("ghiChu", "string")],
                     [_o("ghiLichSu"), _o("trangThaiTruoc", ret="TrangThaiYeuCau")]),
    "NhatKyHeThong": ([_p("tenBang", "string"), _p("loaiThaoTac", "int"), _p("thoiDiem", "datetime")],
                      [_o("ghiNhatKy"), _o("xemNhatKy")]),
    "LoaiDichVu": ([_p("maLoaiDichVu", "string"), _p("tenLoaiDichVu", "string"), _p("donViTinh", "string"),
                    _p("donGia", "decimal"), _p("cachTinh", "CachTinh")], [_o("capNhatDonGia")]),
    "ChiSoDichVu": ([_p("ky", "int"), _p("chiSoCu", "decimal"), _p("chiSoMoi", "decimal")],
                    [_o("ghiChiSo"), _o("nhapTheoToa"), _o("tieuThu", ret="decimal"), _o("daXuatHoaDon", ret="bool")]),
    "DangKyDichVu": ([_p("soLuong", "int")], [_o("dangKy"), _o("huyDangKy")]),
    "HoaDon": ([_p("soHoaDon", "string"), _p("ky", "int"), _p("ngayLap", "date"), _p("hanThanhToan", "date"),
                _p("tienPhi", "decimal"), _p("phiTreHan", "decimal"), _p("daThu", "decimal"),
                _p("trangThaiHoaDon", "TrangThaiHoaDon")],
               [_o("lapHoaDonThang", ["canHo", "ky"]), _o("lapHoaDonPhatSinh"), _o("congPhiTre"), _o("huy", ["lyDo"]),
                _o("tongTien", ret="decimal"), _o("conNo", ret="decimal")]),
    "ChiTietHoaDon": ([_p("soLuong", "decimal"), _p("donGia", "decimal")], [_o("thanhTien", ret="decimal")]),
    "ThanhToan": ([_p("soThanhToan", "string"), _p("soTien", "decimal"), _p("phuongThuc", "int"),
                   _p("trangThaiThanhToan", "TrangThaiThanhToan"), _p("soTienHoanTra", "decimal")],
                  [_o("guiXacNhan"), _o("ghiNhanTrucTiep"), _o("duyet"), _o("tuChoi", ["lyDo"]), _o("hoanTien", ["soTien"])]),
}
ENUMS = {
    "TrangThaiYeuCau": ["MoiGui", "DaTiepNhan", "DangXuLy", "DaXuLy", "DaDong", "TuChoi", "TamDung", "DaHuy"],
    "LoaiSuCo": ["Nuoc", "Dien", "ThietBi", "KetCau", "VeSinh", "ConTrung", "Mang", "Khac"],
    "TrangThaiHoaDon": ["BanNhap", "DaPhatHanh", "TraMotPhan", "DaThanhToan", "QuaHan", "DaHuy", "DaHoanTien"],
    "TrangThaiThanhToan": ["ChoXacNhan", "ThanhCong", "ThatBai", "DaHoan", "HoanMotPhan", "DaHuy"],
    "CachTinh": ["TheoDienTich", "TheoChiSo", "TheoDangKy", "TheoLan"],
}


class Cls:
    def __init__(self, name, title):
        self.name, self.title, self.nodes, self.edges = name, title, [], []

    def c(self, key, x, y, short=False):
        if key in ENUMS:
            n = {"key": key, "kind": "enum", "name": key, "x": x, "y": y, "literals": ENUMS[key]}
        else:
            attrs, ops = CLS[key]
            n = {"key": key, "kind": "class", "name": key, "x": x, "y": y,
                 "attrs": [] if short else attrs, "ops": [] if short else ops}
        w, h = uml_spec_ch3.estimate(n)
        n.update(w=w, h=h, autosize=True)
        self.nodes.append(n)

    def box(self, key):
        n = next(n for n in self.nodes if n["key"] == key)
        return n["x"], n["y"], n["w"], n["h"]

    def a(self, x, y, m1, m2, name=None, comp=False, pts=None):
        e = {"kind": "assoc", "from": x, "to": y, "mult1": m1, "mult2": m2, "lineStyle": 1}
        if pts:
            e["points"] = pts
        if name:
            e["name"] = name
        if comp:
            e["agg1"] = "composite"
        self.edges.append(e)

    def spec(self):
        return {"kind": "class", "model": self.title, "name": self.name, "title": self.title, "fontSize": 14,
                "nodes": self.nodes, "edges": self.edges}


def class_tong():
    """Sơ đồ lớp toàn hệ thống, trải ngang, cùng bố cục với ERD; kiểu liệt kê đặt ở rìa, không nối đường."""
    k = Cls("Hinh 3.8 So do lop tong", "Sơ đồ lớp của hệ thống")
    for key, x, y in [("Quyen", 20, 40), ("VaiTro", 20, 350), ("NguoiDung", 230, 290), ("NhatKyHeThong", 20, 560),
                      ("AnhYeuCau", 470, 60), ("MucUuTien", 660, 60), ("YeuCauBaoTri", 620, 235), ("LichSuYeuCau", 420, 650),
                      ("CuTru", 220, 30), ("ToaNha", 960, 40), ("Khu", 1210, 60), ("CanHo", 1190, 300),
                      ("ThanhToan", 390, 825), ("HoaDon", 740, 680), ("ChiTietHoaDon", 1050, 850), ("DangKyDichVu", 1030, 580),
                      ("ChiSoDichVu", 1250, 580), ("LoaiDichVu", 1250, 850), ("TrangThaiYeuCau", 1460, 40), ("LoaiSuCo", 1480, 260),
                      ("CachTinh", 1460, 860), ("TrangThaiHoaDon", 20, 760), ("TrangThaiThanhToan", 190, 760)]:
        k.c(key, x, y)
    # Mọi liên kết vẽ vuông góc theo điểm đặt tay.

    def a(*args, nhan=None, **kw):
        """nhan: (khoảng cách, góc) đẩy tên liên kết ra khỏi đường."""
        k.a(*args, **kw)
        k.edges[-1]["lineStyle"] = 0
        if nhan:
            k.edges[-1].update(labelDistance=nhan[0], labelAlpha=nhan[1])

    a("VaiTro", "Quyen", "0..*", "0..*", pts=[[73, 350], [73, 140]])
    a("NguoiDung", "VaiTro", "0..*", "0..*", pts=[[230, 385], [140, 385]])
    a("NguoiDung", "NhatKyHeThong", "0..1", "0..*", pts=[[250, 480], [250, 620], [130, 620]])
    a("NguoiDung", "CuTru", "1", "0..*", pts=[[300, 290], [300, 215]])
    a("CanHo", "CuTru", "1", "0..*", pts=[[1340, 380], [1430, 380], [1430, 12], [300, 12], [300, 30]])
    a("NguoiDung", "YeuCauBaoTri", "1", "0..*", name="nguoiBao", pts=[[380, 340], [620, 340]])
    a("NguoiDung", "YeuCauBaoTri", "0..1", "0..*", name="nguoiPhuTrach", pts=[[380, 410], [620, 410]])
    a("NguoiDung", "LichSuYeuCau", "0..1", "0..*", pts=[[345, 480], [345, 700], [420, 700]])
    a("YeuCauBaoTri", "AnhYeuCau", "1", "0..*", comp=True, pts=[[640, 235], [640, 195], [522, 195], [522, 156]])
    a("MucUuTien", "YeuCauBaoTri", "1", "0..*", pts=[[740, 156], [740, 235]])
    a("YeuCauBaoTri", "LichSuYeuCau", "1", "1..*", comp=True, pts=[[660, 553], [660, 600], [520, 600], [520, 650]])
    a("ToaNha", "YeuCauBaoTri", "0..1", "0..*", name="toaNha", pts=[[985, 205], [985, 290], [900, 290]])
    a("CanHo", "YeuCauBaoTri", "0..1", "0..*", pts=[[1190, 365], [900, 365]])
    a("YeuCauBaoTri", "HoaDon", "0..1", "0..*", name="phiSuaChua", pts=[[800, 553], [800, 680]], nhan=(46, 1.57))
    a("Khu", "ToaNha", "1", "0..*", pts=[[1210, 105], [1082, 105]])
    a("ToaNha", "CanHo", "1", "0..*", pts=[[1050, 205], [1050, 250], [1265, 250], [1265, 300]])
    a("CanHo", "HoaDon", "1", "0..*", pts=[[1190, 470], [930, 470], [930, 680]])
    a("CanHo", "DangKyDichVu", "1", "0..*", comp=True, pts=[[1215, 500], [1215, 540], [1090, 540], [1090, 580]])
    a("CanHo", "ChiSoDichVu", "1", "0..*", pts=[[1320, 500], [1320, 580]])
    a("LoaiDichVu", "ChiSoDichVu", "1", "0..*", pts=[[1340, 850], [1340, 750]])
    a("LoaiDichVu", "DangKyDichVu", "1", "0..*", pts=[[1270, 850], [1270, 800], [1090, 800], [1090, 675]])
    a("LoaiDichVu", "ChiTietHoaDon", "1", "0..*", pts=[[1250, 915], [1180, 915]])
    a("HoaDon", "ChiTietHoaDon", "1", "1..*", comp=True, pts=[[960, 900], [1050, 900]])
    a("HoaDon", "ThanhToan", "1", "0..*", pts=[[740, 900], [660, 900]])
    # Hai liên kết căn hộ / toà loại trừ nhau (CHECK trong CSDL): ghi ràng buộc {xor}.
    k.nodes.append({"key": "xor", "kind": "note", "name": "{xor} Mỗi yêu cầu ở đúng một nơi:\ncăn hộ hoặc khu vực chung của toà",
                    "x": 945, "y": 392, "w": 232, "h": 46})
    k.edges.append({"kind": "notelink", "from": "xor", "to": "YeuCauBaoTri"})
    return k.spec()


# ======================================================================= sơ đồ tuần tự (có thanh kích hoạt)
class Seq(uml_spec_ch3.Seq):
    """Mỗi lời gọi mở một thanh kích hoạt ở đối tượng nhận, kéo dài tới lần trả về tương ứng; mọi lời gọi tiếp theo
    của đối tượng đó nằm trong thanh này. Trả về sớm trong nhánh opt/alt (close=False) không đóng thanh.
    Khoảng cách giữa hai lifeline giãn theo chữ của thông điệp nằm giữa chúng để chữ không đè lên thanh, lên đường."""

    def __init__(self, lifelines):
        super().__init__(lifelines)
        self.open = []          # (chỉ số cạnh, bên gọi, bên nhận)
        self.canh = []          # (lifeline trái, lifeline phải) của từng khung, theo thứ tự đóng khung

    def m(self, a, c, name, sort="synchCall", close=True):
        if a == c:
            self.bottom -= 8    # chữ của tự gọi nằm bên phải vòng lặp nên không cần chỗ phía trên
        super().m(a, c, name, sort)
        e = self.edges[-1]
        if a == c:
            e["labelAlpha"], e["labelDistance"] = 1.5708, int(F14.getlength("99 : " + name) / 2) + 8
        if sort == "reply":
            if not close:
                return
            for i in range(len(self.open) - 1, -1, -1):
                idx, caller, callee = self.open[i]
                if callee == a and caller == c:
                    self.edges[idx]["activationHeight"] = e["y"] - self.edges[idx]["y"]
                    del self.open[i]
                    break
        elif a != c:
            self.open.append((len(self.edges) - 1, a, c))

    def begin(self, op, guard, a, c):
        super().begin(op, guard, a, c)
        self.stack[-1].update(a=a, c=c, cap=len(self.stack) - 1)

    def end(self):
        f = self.stack[-1]
        super().end()
        self.canh.append(f)

    def diagram(self, name, title):
        ks, w = self.keys, {n["key"]: max(130, int(F14B.getlength(n["name"])) + 24) for n in self.nodes}
        trai = max([0] + [F14.getlength("[" + g + "]") + 38 for f in self.canh if f["a"] == ks[0] for g in f["guards"][:2]])
        gap = [w[a] / 2 + w[b] / 2 + 18 for a, b in zip(ks, ks[1:])]
        for e in self.edges:
            i, k = sorted((ks.index(e["from"]), ks.index(e["to"])))
            tw = F14.getlength("99 : " + e["name"]) + 30
            if i == k and i < len(gap):
                gap[i] = max(gap[i], tw + 42)       # vòng tự gọi 30px, chữ nằm bên phải vòng
            elif i != k:
                thieu = tw - sum(gap[i:k])
                if thieu > 0:
                    gap[k - 1] += thieu
        for f in self.canh:                         # chữ điều kiện của khung lồng nằm bên trái lifeline đầu khung
            i = ks.index(f["a"])
            if i:
                gap[i - 1] = max(gap[i - 1], max(F14.getlength("[" + g + "]") for g in f["guards"]) + 60)
        x = 20 + max(w[ks[0]] / 2, trai)
        for n, g in zip(self.nodes, gap + [0]):
            n["x"], n["w"], n["y"] = int(x - w[n["key"]] / 2), w[n["key"]], 40
            self.X[n["key"]] = int(x)
            x += g
        cuoi = [e["name"] for e in self.edges if e["from"] == e["to"] == ks[-1]]
        self.right = self.X[ks[-1]] + max([w[ks[-1]] / 2 + 12] + [F14.getlength(c) + 90 for c in cuoi])
        for n, f in zip(self.frags, self.canh):
            tw = max(F14.getlength("[" + g + "]") for g in f["guards"]) + 34
            x1 = max(22 + 14 * f["cap"], self.X[f["a"]] - max(80, tw))
            x2 = min(self.right - 8 - 14 * f["cap"], self.X[f["c"]] + 80)
            n["x"], n["w"] = int(x1), int(x2 - x1)
        return {**super().diagram(name, title), "fontSize": 14}


def seq_bao_su_co():
    s = Seq([("cd", "Cư dân"), ("tn", ":Tiếp nhận sự cố"), ("pl", ":Phân loại sự cố"), ("ai", ":Mô hình AI"),
             ("qt", ":Quy trình sự cố"), ("db", ":CSDL"), ("dp", ":Điều phối sự cố")])
    s.m("cd", "tn", "gửi yêu cầu(mô tả, ảnh)")
    s.m("tn", "tn", "kiểm tra căn đang ở, dữ liệu nhập")
    s.begin("alt", "không hợp lệ", "cd", "dp")
    s.m("tn", "cd", "báo lỗi nhập liệu", "reply", close=False)
    s.other("hợp lệ")
    s.m("tn", "pl", "phân loại(mô tả)")
    s.begin("opt", "AI đang bật", "pl", "ai")
    s.m("pl", "ai", "phân loại(mô tả)")
    s.m("ai", "pl", "loại, mức ưu tiên, nguy hiểm, câu hỏi lại", "reply")
    s.end()
    s.m("pl", "pl", "gộp lựa chọn cư dân, áp luật từ khoá")
    s.m("pl", "tn", "loại, mức ưu tiên", "reply")
    s.m("tn", "qt", "tạo yêu cầu(loại, mức ưu tiên)")
    s.m("qt", "db", "đọc thời hạn của mức ưu tiên")
    s.m("db", "qt", "thời hạn SLA", "reply")
    s.m("qt", "qt", "tính hạn xử lý")
    s.m("qt", "db", "lưu yêu cầu, dòng lịch sử đầu")
    s.m("db", "qt", "đã lưu", "reply")
    s.m("qt", "tn", "yêu cầu đã tạo", "reply")
    s.m("tn", "dp", "điều phối(yêu cầu, kết quả AI)")
    s.m("dp", "tn", "đã điều phối", "reply")
    s.m("tn", "cd", "trang chi tiết yêu cầu", "reply")
    s.end()
    return s.diagram("Hinh 3.11 Tuan tu bao su co AI phan loai", "Báo sự cố và AI phân loại")


def seq_dieu_phoi():
    s = Seq([("tn", ":Tiếp nhận sự cố"), ("dp", ":Điều phối sự cố"), ("qt", ":Quy trình sự cố"), ("db", ":CSDL"),
             ("mail", ":Dịch vụ email")])
    s.m("tn", "dp", "điều phối(yêu cầu, kết quả AI)")
    s.begin("opt", "mô tả rõ và loại sự cố có thợ chuyên trách", "dp", "db")
    s.m("dp", "db", "tìm thợ đúng chuyên môn, đếm việc đang mở")
    s.m("db", "dp", "danh sách thợ, số việc", "reply")
    s.m("dp", "dp", "chọn thợ ít việc nhất")
    s.end()
    s.begin("alt", "đã chọn được thợ", "dp", "mail")
    s.m("dp", "qt", "giao việc(yêu cầu, thợ)")
    s.m("qt", "db", "lưu người phụ trách, lịch sử")
    s.m("db", "qt", "đã lưu", "reply")
    s.m("qt", "dp", "đã giao", "reply")
    s.m("dp", "mail", "gửi thư giao việc(thợ)")
    s.m("mail", "dp", "đã gửi", "reply")
    s.begin("opt", "mức Khẩn cấp", "dp", "mail")
    s.m("dp", "mail", "gửi thư theo dõi(quản lý)")
    s.m("mail", "dp", "đã gửi", "reply")
    s.end()
    s.other("mô tả mơ hồ")
    s.m("dp", "mail", "gửi thư hỏi lại cư dân(quản lý)")
    s.m("mail", "dp", "đã gửi", "reply")
    s.other("không có thợ phù hợp")
    s.m("dp", "mail", "gửi thư nhờ phân công(quản lý)")
    s.m("mail", "dp", "đã gửi", "reply")
    s.end()
    s.begin("opt", "AI đang bật nhưng không trả kết quả", "dp", "mail")
    s.m("dp", "mail", "gửi thư báo AI lỗi(quản trị viên)")
    s.m("mail", "dp", "đã gửi", "reply")
    s.end()
    s.m("dp", "tn", "đã điều phối", "reply")
    return s.diagram("Hinh 3.12 Tuan tu dieu phoi sau khi luu", "Điều phối sau khi lưu yêu cầu")


def seq_hoan_tat():
    s = Seq([("ktv", "Kỹ thuật viên"), ("xl", ":Xử lý việc được giao"), ("qt", ":Quy trình sự cố"),
             ("db", ":CSDL"), ("mail", ":Dịch vụ email")])
    s.m("ktv", "xl", "hoàn tất(yêu cầu, kết quả, ảnh)")
    s.m("xl", "db", "tìm yêu cầu được giao cho mình")
    s.m("db", "xl", "yêu cầu hoặc rỗng", "reply")
    s.begin("alt", "không tìm thấy", "ktv", "mail")
    s.m("xl", "ktv", "báo không tìm thấy", "reply", close=False)
    s.other("tìm thấy")
    s.m("xl", "qt", "chuyển sang Đã xử lý(kết quả, ảnh)")
    s.m("qt", "qt", "kiểm tra bảng chuyển, kết quả")
    s.begin("alt", "vi phạm quy tắc", "xl", "mail")
    s.m("qt", "xl", "lỗi vi phạm", "reply", close=False)
    s.other("hợp lệ")
    s.m("qt", "db", "lưu kết quả, ảnh, lịch sử")
    s.m("db", "qt", "đã lưu", "reply")
    s.m("qt", "xl", "thành công", "reply")
    s.m("xl", "mail", "gửi thư báo kết quả(cư dân)")
    s.m("mail", "xl", "đã gửi", "reply")
    s.end()
    s.m("xl", "ktv", "trang chi tiết kèm thông báo", "reply")
    s.end()
    return s.diagram("Hinh 3.13 Tuan tu ky thuat vien hoan tat", "Kỹ thuật viên hoàn tất xử lý")


def seq_duyet_thanh_toan():
    s = Seq([("ql", "Quản lý BQL"), ("xl", ":Xử lý thanh toán"), ("db", ":CSDL")])
    s.m("ql", "xl", "duyệt(thanh toán)")
    s.m("xl", "db", "đọc thanh toán, hoá đơn")
    s.m("db", "xl", "thanh toán, hoá đơn", "reply")
    s.m("xl", "xl", "kiểm tra trạng thái, số còn lại")
    s.begin("alt", "không hợp lệ", "ql", "db")
    s.m("xl", "ql", "báo lỗi, không lưu", "reply", close=False)
    s.other("hợp lệ")
    s.m("xl", "db", "lưu thanh toán Thành công, số đã trả, trạng thái hoá đơn")
    s.m("db", "xl", "đã lưu", "reply")
    s.m("xl", "ql", "đã duyệt", "reply")
    s.end()
    return s.diagram("Hinh 3.14 Tuan tu quan ly duyet thanh toan", "Quản lý duyệt xác nhận chuyển khoản")


# ======================================================================= dựng và xuất ảnh
def build(diagrams, only=None):
    """Dựng và xuất ảnh. only: danh sách tiền tố tên hình (vd "Hinh 3.9") để chỉ dựng lại các hình đó vào file
    tạm (nhanh); bỏ trống thì dựng cả bộ vào BaoCao_DACN_v2.mdj."""
    WORK.mkdir(parents=True, exist_ok=True)
    IMG.mkdir(parents=True, exist_ok=True)
    if only:
        diagrams = [d for d in diagrams if any(d["name"].startswith(o) for o in only)]
    mdj = WORK / "partial.mdj" if only else MDJ
    spec = {"project": "Hệ thống quản lý vận hành chung cư tích hợp AI phân loại và điều phối sự cố",
            "output": str(mdj), "diagrams": diagrams}
    spec_path = WORK / "spec.json"
    spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf8")
    staruml_cli.build(spec_path, WORK)
    print((WORK / "spec.json.log").read_text(encoding="utf8"))
    names = {d["name"] for d in diagrams}
    for old in IMG.glob("Hinh *.png"):
        if old.stem in names:
            old.unlink()
    staruml_cli.export(mdj, IMG)
    for p in IMG.glob("Hinh *.png"):
        if p.stem in names:
            uml_spec.flatten(p)
            cat_le(p)


def cat_le(png, le=16):
    """Cắt lề trắng thừa để hình đặt vào trang được to hơn."""
    im = Image.open(png)
    x1, y1, x2, y2 = ImageChops.difference(im.convert("RGB"), Image.new("RGB", im.size, "white")).getbbox()
    im.crop((max(0, x1 - le), max(0, y1 - le), min(im.width, x2 + le), min(im.height, y2 + le))).save(png, dpi=(300, 300))


def diagrams():
    return [as_is(), to_be(), state_machine(), use_case_overview(), deployment(), uc03(), uc11(), uc16(), uc06(), uc20(),
            activity_ai(), activity_dieu_phoi(), erd_tong(), rd_tong(), class_tong(),
            seq_bao_su_co(), seq_hoan_tat(), seq_duyet_thanh_toan()]   # điều phối: đã có ở sơ đồ hoạt động


if __name__ == "__main__":
    import sys
    build(diagrams(), sys.argv[1:])
