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

    def __init__(self, lanes, title, name, model, widths=None, fs=13):
        """fs: cỡ chữ của sơ đồ. Sơ đồ đặt trên trang dọc dùng 17 để khi in ra chữ trên 7pt."""
        self.lanes, self.title, self.name, self.model, self.fs = lanes, title, name, model, fs
        self.font = ImageFont.truetype(r"C:\Windows\Fonts\times.ttf", fs)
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
        tw = int(self.font.getlength(question)) + 10
        self.nodes.append({"key": key + "_q", "kind": "text", "name": question, "x": x + w + 4, "y": y - 20,
                           "w": tw, "h": self.fs + 5})

    def merge(self, key, lane, row, dx=0):
        self._add(key, "merge", lane, row, 34, 34, dx)

    def start(self, key, lane, row, dx=0):
        self._add(key, "initial", lane, row, 20, 20, dx)

    def final(self, key, lane, row, dx=0):
        self._add(key, "final", lane, row, 26, 26, dx)

    def het_luong(self, key, lane, row, dx=0):
        """Nút kết thúc luồng (⊗): chỉ dừng luồng đi vào nó. Nút kết thúc hoạt động (◉) dừng mọi luồng, nên nhánh song
        song kết thúc riêng phải dùng nút này."""
        self._add(key, "flowfinal", lane, row, 26, 26, dx)

    def fork(self, key, lane, row, w=160, dx=0):
        self._add(key, "fork", lane, row, w, 8, dx)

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
            tw = self.font.getlength("[" + guard + "]")
            doc = x1 == x2
            doc_theo, ngang = (self.fs + 3, tw / 2 + 6) if doc else (tw / 2 + 8, self.fs)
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
               if n["kind"] in ("action", "decision", "merge", "initial", "final", "flowfinal")]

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
            tren = y - self.fs - 7
            cho += [(x + w // 2 + 8, tren), (x + w // 2 - 8 - tw, tren)]
            for qx, qy in cho:
                if l0 <= qx and qx + tw <= l1 and not trung((qx, qy, qx + tw, qy + n["h"])):
                    n["x"], n["y"] = qx, qy
                    break
            else:
                n["x"], n["y"] = cho[-2]
            # Câu hỏi nằm phía trên nhánh ngang nào thì nhãn điều kiện của nhánh đó chuyển xuống dưới đường.
            if n["y"] < cy:
                for e in self.edges:
                    if e["from"] == k and "labelAlpha" in e:
                        (ax, ay), (bx, by) = e["points"][0], e["points"][1]
                        if ay == by and (bx > ax) == (n["x"] > x):
                            e["labelAlpha"] = -e["labelAlpha"]
        bottom = max(n["y"] + n["h"] for n in self.nodes) + 30
        parts = [{"key": f"lane{i}", "kind": "partition", "name": n, "x": self.x0[i], "y": 10,
                  "w": self.widths[i], "h": bottom - 10} for i, n in enumerate(self.lanes)]
        return {"kind": "activity", "model": self.model, "owner": self.title, "name": self.name,
                "title": self.title, "fontSize": self.fs, "nodes": parts + self.nodes, "edges": self.edges}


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
    a = Act(["Người dùng", "Hệ thống", "Quản lý BQL", "Kỹ thuật viên"], "Tiếp nhận và xử lý sự cố (TO-BE)",
            "Hinh 1.4 Quy trinh TO-BE", "Quy trình TO-BE", widths=[252, 264, 240, 214])
    CD, HT, QL, TV = 0, 1, 2, 3
    a.start("i", CD, 0)
    a.merge("m0", CD, 1)
    a.act("a1", CD, 2, "Gửi yêu cầu sự cố", w=146)
    a.act("s1", HT, 2, "Kiểm tra thông tin yêu cầu")
    a.dec("d0", HT, 3, "Thông tin hợp lệ?")
    a.act("s0", HT, 4, "Báo lỗi nhập liệu", dx=-62, w=118)
    a.act("s2", HT, 4, "Lưu yêu cầu", dx=62, w=118)
    a.act("s3", HT, 5, "Phân loại yêu cầu", dx=62, w=118)
    a.act("s4", HT, 6, "Kiểm tra thợ phù hợp", dx=62, w=134)
    a.dec("d1", HT, 7, "Giao được thợ?", dx=62, left=True)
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
    """Nửa đầu, theo ba lớp MVC như sơ đồ tuần tự: trang gửi, Controller kiểm tra; Model lưu ngay theo lựa chọn của
    người dùng, Controller đưa vào hàng đợi rồi trả trang. Tác vụ nền thuộc Model: bỏ qua AI nếu khẩn cấp, gọi AI, gộp, cập nhật, điều phối
    (MaintenanceTriageWorker). AI mặc định bật; AI lỗi hoặc quá thời gian chờ thì giữ lựa chọn của người dùng."""
    a = Act(["Trang báo sự cố (View)", "Điều khiển báo sự cố (Controller)", "Yêu cầu sự cố (Model)"],
            "Tiếp nhận và phân loại sự cố", "Hinh 3.7 Hoat dong tiep nhan phan loai",
            "Hoạt động tiếp nhận – phân loại", widths=[215, 275, 690], fs=17)
    a.ROW = 63             # thấp nhất mà câu hỏi của nút quyết định chưa đè hộp phía trên
    V, C, M = 0, 1, 2
    L, R = -230, 230       # cột trái, phải trong làn Model
    a.start("i", V, 0)
    a.merge("m0", V, 1)
    a.act("a1", V, 2, "Gửi yêu cầu sự cố", w=180)
    a.act("w1", C, 2, "Kiểm tra dữ liệu nhập", w=200)
    a.dec("d1", C, 3, "Dữ liệu hợp lệ?")
    a.act("a0", V, 3, "Hiện lỗi tại ô nhập", w=180)
    a.act("w2", M, 3, "Áp luật nguy hiểm", dx=L, w=190)
    a.act("w5", M, 3, "Tính hạn xử lý", w=180)
    a.act("w3", M, 4, "Lưu yêu cầu", w=232)
    a.act("w4", C, 4, "Đưa vào hàng đợi", w=200)
    # Hai việc song song: người dùng xem ngay yêu cầu đã lưu; Model phân loại và điều phối ở tác vụ nền.
    a.fork("k", C, 5, w=200)
    a.act("a2", V, 6, "Hiện yêu cầu đã lưu", w=180)
    a.het_luong("fa", V, 7)       # người dùng xem xong, phần phân loại ở nền vẫn chạy tiếp
    # Yêu cầu khẩn cấp hoặc có dấu hiệu nguy hiểm đi thẳng tới điều phối, không chờ AI.
    a.act("b0", M, 6, "Kiểm tra mức khẩn cấp", w=232)
    a.dec("d2", M, 7, "Khẩn cấp, nguy hiểm?")
    a.act("b1", M, 8, "Gọi AI phân loại mô tả", w=232)
    a.act("b2", M, 9, "Kiểm tra kết quả AI", w=232)
    a.dec("d3", M, 10, "Kết quả hợp lệ?")
    a.act("b3", M, 11, "Gộp lựa chọn người dùng", w=232)
    a.act("b9", M, 11, "Giữ lựa chọn người dùng", dx=L, w=222)
    a.merge("m1", M, 12)
    # Trong lúc chờ AI, quản lý có thể đã giao việc hoặc người dùng đã huỷ: khi đó không ghi đè, không điều phối.
    a.act("b4", M, 13, "Kiểm tra trạng thái yêu cầu", w=232)
    a.dec("d4", M, 14, "Chưa ai tiếp nhận?")
    a.het_luong("fb", M, 15, dx=L)
    a.act("b5", M, 15, "Cập nhật phân loại", w=180)
    a.act("b6", M, 15, "Điều phối yêu cầu", dx=R, w=180)
    # Thư báo AI lỗi gửi lúc điều phối (DispatchAsync), chỉ khi đã gọi AI mà không có kết quả hợp lệ.
    a.act("b7", M, 16, "Kiểm tra lỗi AI", dx=R, w=180)
    a.dec("d5", M, 17, "AI bị lỗi?", dx=R)
    a.act("x3", M, 17, "Báo quản trị AI lỗi", w=180)
    a.het_luong("f", M, 18, dx=R)
    a.het_luong("fx3", M, 17, dx=L)
    for x, y in [("i", "m0"), ("m0", "a1"), ("a1", "w1"), ("w1", "d1"), ("w2", "w5"), ("w5", "w3"), ("w4", "k"), ("a2", "fa"),
                 ("b0", "d2"), ("b1", "b2"), ("b2", "d3"), ("b3", "m1"), ("m1", "b4"), ("b4", "d4"), ("b5", "b6"), ("b6", "b7"),
                 ("b7", "d5"), ("x3", "fx3")]:
        a.flow(x, y)
    a.flow("d1", "w2", "có", [a.R("d1"), a.L("w2")])
    a.flow("d1", "a0", "không", [a.L("d1"), a.R("a0")])
    xl = a.x0[V] + 12
    a.flow("a0", "m0", points=[a.L("a0"), [xl, a.L("a0")[1]], [xl, a.L("m0")[1]], a.L("m0")])
    a.flow("w3", "w4", points=[a.L("w3"), a.R("w4")])
    kx, ky = a.g["k"][0], a.B("k")[1]
    a.flow("k", "a2", points=[[kx + 10, ky], [kx + 10, ky + 14], [a.T("a2")[0], ky + 14], a.T("a2")])
    a.flow("k", "b0", points=[[kx + 190, ky], [kx + 190, ky + 14], [a.T("b0")[0], ky + 14], a.T("b0")])
    a.flow("d2", "b1", "không")
    xr = a.cx(M, R)
    a.flow("d2", "m1", "có", [a.R("d2"), [xr, a.R("d2")[1]], [xr, a.R("m1")[1]], a.R("m1")])
    a.flow("d3", "b3", "có")
    a.flow("d3", "b9", "không", [a.L("d3"), [a.T("b9")[0], a.L("d3")[1]], a.T("b9")])
    a.flow("b9", "m1", points=[a.B("b9"), [a.B("b9")[0], a.L("m1")[1]], a.L("m1")])
    a.flow("d4", "fb", "không", [a.L("d4"), [a.T("fb")[0], a.L("d4")[1]], a.T("fb")])
    a.flow("d4", "b5", "có")
    a.flow("d5", "f", "không")
    a.flow("d5", "x3", "có", [a.L("d5"), a.R("x3")])
    return a.spec()

def activity_dieu_phoi():
    """Nửa sau, ba lớp MVC như Hình 3.8. Làn Model: tác vụ nền điều phối yêu cầu đã lưu, giao thợ hoặc nhờ quản lý
    (MaintenanceDispatcher.DispatchAsync). Làn View/Controller: luồng song song có nút bắt đầu riêng, trang chi tiết hỏi
    Controller mỗi 2 giây (TriageStatus) tới khi hàng đợi xong thì tự tải lại."""
    a = Act(["Trang báo sự cố (View)", "Điều khiển báo sự cố (Controller)", "Yêu cầu sự cố (Model)"],
            "Điều phối sau khi lưu yêu cầu", "Hinh 3.15 Hoat dong dieu phoi", "Hoạt động điều phối",
            widths=[225, 260, 690], fs=17)
    V, C, M = 0, 1, 2
    G, P, K = -133, 167, 322    # cột chính, cột gửi thư, cột nút kết thúc trong làn Model
    # Một nút bắt đầu (yêu cầu đã lưu), tách hai luồng song song: trang chi tiết hỏi trạng thái; Model điều phối.
    a.start("i", C, 0)
    a.fork("k", C, 1, w=200)
    a.merge("mv", V, 2)
    a.act("v1", V, 3, "Hỏi đã phân loại xong", w=190)
    a.act("c1", C, 3, "Kiểm tra hàng đợi", w=200)
    a.dec("dc", C, 4, "Phân loại xong?")
    a.act("v0", V, 4, "Chờ 2 giây", w=190)
    a.act("v2", V, 5, "Tải lại trang chi tiết", w=190)
    a.het_luong("fv", V, 6)      # chỉ hết luồng hỏi; Model vẫn điều phối tiếp
    for x, y in [("i", "k"), ("mv", "v1"), ("v1", "c1"), ("c1", "dc"), ("v2", "fv")]:
        a.flow(x, y)
    a.flow("dc", "v0", "không", [a.L("dc"), a.R("v0")])
    xl = a.x0[V] + 12
    a.flow("v0", "mv", points=[a.L("v0"), [xl, a.L("v0")[1]], [xl, a.L("mv")[1]], a.L("mv")])
    a.flow("dc", "v2", "có", [a.B("dc"), [a.B("dc")[0], a.R("v2")[1]], a.R("v2")])
    # Model điều phối.
    a.act("w1", M, 2, "Kiểm tra dấu hiệu nguy hiểm", dx=G, w=250)
    a.dec("d1", M, 3, "Rò gas hoặc mắc kẹt?", dx=G)
    a.act("e0", M, 3, "Báo quản lý điều người", dx=P, w=200)
    a.act("w2", M, 4, "Kiểm tra mô tả", dx=G, w=250)
    a.dec("d2", M, 5, "Khẩn cấp hoặc mô tả rõ?", dx=G)
    a.act("e1", M, 5, "Gửi câu hỏi làm rõ", dx=P, w=200)
    a.act("e5", M, 6, "Báo quản lý cần làm rõ", dx=P, w=215)
    # Chấm điểm: đúng toà, tải việc, việc gần hạn; loại thợ nghỉ, ngoài ca, đủ tải (MaintenanceDispatchScoring).
    a.act("w3", M, 6, "Kiểm tra thợ đúng chuyên môn", dx=G, w=250)
    a.dec("d3", M, 7, "Có thợ nhận được?", dx=G)
    a.act("e2", M, 7, "Báo quản lý phân công", dx=P, w=200)
    a.act("w4", M, 8, "Giao việc cho thợ", dx=G, w=250)
    a.act("w5", M, 9, "Kiểm tra mức ưu tiên", dx=G, w=250)
    a.dec("d4", M, 10, "Mức khẩn cấp?", dx=G)
    a.act("e3", M, 10, "Gửi thư giao việc", dx=P, w=200)
    a.act("e4", M, 11, "Báo cả thợ và quản lý", dx=P, w=200)
    for x, y in [("w1", "d1"), ("w2", "d2"), ("w3", "d3"), ("w4", "w5"), ("w5", "d4")]:
        a.flow(x, y)
    kx, ky = a.g["k"][0], a.B("k")[1]
    a.flow("k", "mv", points=[[kx + 10, ky], [kx + 10, ky + 14], [a.T("mv")[0], ky + 14], a.T("mv")])
    a.flow("k", "w1", points=[[kx + 190, ky], [kx + 190, ky + 14], [a.T("w1")[0], ky + 14], a.T("w1")])
    a.flow("d1", "e0", "có", [a.R("d1"), a.L("e0")])
    a.flow("d1", "w2", "không")
    a.flow("d2", "e1", "không", [a.R("d2"), a.L("e1")])
    a.flow("d2", "w3", "có")
    a.flow("d3", "e2", "không", [a.R("d3"), a.L("e2")])
    a.flow("d3", "w4", "có")
    a.flow("d4", "e3", "không", [a.R("d4"), a.L("e3")])
    # Sự cố khẩn cấp đã giao thợ: quản lý vẫn nhận thư để theo dõi.
    a.flow("d4", "e4", "có", [a.B("d4"), [a.B("d4")[0], a.L("e4")[1]], a.L("e4")])
    a.flow("e1", "e5")          # mô tả mơ hồ: thư gửi cho cả người báo và quản lý (ManagerMail)
    # Mỗi nhánh gửi thư xong là hết luồng (⊗); trang chi tiết vẫn hỏi tiếp tới khi tải lại nên không dùng ◉.
    for e, row in (("e0", 3), ("e5", 6), ("e2", 7), ("e3", 10), ("e4", 11)):
        a.het_luong("f" + e, M, row, dx=K)
        a.flow(e, "f" + e)
    return a.spec()

# ======================================================================= ERD (thực thể – mối kết hợp)
# Mỗi thực thể chỉ ghi khoá và các thuộc tính chính để ERD tổng vừa một trang.
ATTR = {
    "KHU": ["KhuId*", "TenKhu", "DiaChi"],
    "TOA_NHA": ["ToaNhaId*", "MaToaNha", "TrangThaiToaNha", "NgayLapPhi", "TiLePhiTre", "SoNgayAnHan"],
    "CAN_HO": ["CanHoId*", "MaCanHo", "SoTang", "DienTich", "SoPhongNgu", "TinhTrangCanHo"],
    "NGUOI_DUNG": ["NguoiDungId*", "HoTen", "Email", "SoDienThoai", "MatKhauBam"],
    "VAI_TRO": ["VaiTroId*", "TenVaiTro"],
    "QUYEN": ["QuyenId*", "MaQuyen", "TenQuyen"],
    "NHAT_KY_HE_THONG": ["NhatKyHeThongId*", "TenBang", "LoaiThaoTac", "ThoiDiem"],
    "MUC_UU_TIEN": ["MucUuTienId*", "TenMucUuTien", "PhutPhanHoi", "PhutHoanTat"],
    "YEU_CAU_SU_CO": ["YeuCauSuCoId*", "SoYeuCau", "TieuDe", "MoTa", "ViTri", "LoaiSuCo", "TrangThaiYeuCau", "NgayBao", "HanXuLy",
                      "KetQuaXuLy", "ChiPhiSuaChua", "DiemDanhGia"],
    "ANH_YEU_CAU": ["AnhYeuCauId*", "DuongDan", "GiaiDoan"],
    "LICH_SU_YEU_CAU": ["LichSuYeuCauId*", "LoaiSuKien", "TrangThaiMoi", "ThoiDiem"],
    "LOAI_DICH_VU": ["LoaiDichVuId*", "TenLoaiDichVu", "DonViTinh", "DonGia", "CachTinh"],
    "CHI_SO_DICH_VU": ["ChiSoDichVuId*", "Ky", "ChiSoCu", "ChiSoMoi"],
    "HOA_DON": ["HoaDonId*", "SoHoaDon", "LoaiHoaDon", "Ky", "NgayLap", "HanThanhToan", "TienPhi", "PhiTreHan", "/TongTien", "DaThu", "/ConNo", "TrangThaiHoaDon"],
    "THANH_TOAN": ["ThanhToanId*", "SoThanhToan", "SoTien", "SoTienHoanTra", "PhuongThuc", "TrangThaiThanhToan"],
    # Điều phối, phân loại, duyệt mẫu và kiểm tra định kỳ.
    "HO_SO_THO": ["SanSang", "PhutVaoCa", "PhutHetCa", "SoViecToiDa"],
    "NHAT_KY_PHAN_LOAI": ["NhatKyPhanLoaiId*", "ThoiDiem", "LoaiSuCoAi", "MucUuTienAi", "LoaiSuCoSau", "MucUuTienSau",
                          "KetQuaMoHinh", "DaDuyet", "NguoiDuyet", "NgayDuyet", "LoaiSuCoDuyet", "MucUuTienDuyet"],
    "LICH_KIEM_TRA": ["LichKiemTraId*", "SoTang", "LoaiSuCo", "NgayKiemTra", "NgayHoanThanh"],
}
# Thuộc tính của các mối kết hợp n – n (ghi trong khung nối vào hình thoi).
CU_TRU_ATTR = ["VaiTroTrongHo", "LaDaiDien", "NgayVaoO", "NgayChuyenDi", "NgayXacNhan"]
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

    def vien_kep(self, key, le=6):
        """Viền kép của ký pháp Chen (thực thể yếu, mối kết hợp nhận diện): một hình cùng loại, rộng hơn, nằm
        dưới hình key nên chỉ lộ ra đường viền ngoài."""
        i = next(i for i, n in enumerate(self.nodes) if n["key"] == key)
        n = self.nodes[i]
        ngoai = {"key": key + "_v", "kind": n["kind"], "name": "", "x": n["x"] - le, "y": n["y"] - le,
                 "w": n["w"] + 2 * le, "h": n["h"] + 2 * le, "vien": True}
        if n["kind"] == "class":
            ngoai.update(attrs=[], hideVisibility=True)
        self.nodes.insert(i, ngoai)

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
    """ERD toàn hệ thống, trải ngang. Cột trái: tài khoản, phân quyền, nhật ký; giữa: yêu cầu sự cố, nhật ký phân
    loại; trên: hồ sơ thợ; phải: toà, căn, lịch kiểm tra; dưới phải: thu phí. Mọi đường đi vuông góc, vào đúng
    đỉnh hình thoi, không đường nào cắt đường nào. Tầng không có thuộc tính riêng nên là thuộc tính SoTang của căn."""
    e = Er("Hinh 2.1 ERD toan he thong", "ERD toàn hệ thống", "ERD – toàn hệ thống")
    rong = {k: ent_size(k, ATTR[k])[0] / 2 for k in ("HO_SO_THO", "LICH_KIEM_TRA")}
    CANH = {"HST_T": 760 - rong["HO_SO_THO"], "HST_P": 760 + rong["HO_SO_THO"],
            "LKT_T": 1680 - rong["LICH_KIEM_TRA"]}
    for key, cx, cy in [("QUYEN", 80, 260), ("VAI_TRO", 80, 490), ("NGUOI_DUNG", 390, 490), ("NHAT_KY_HE_THONG", 100, 730),
                        ("HO_SO_THO", 760, 130), ("ANH_YEU_CAU", 535, 260), ("MUC_UU_TIEN", 850, 262),
                        ("YEU_CAU_SU_CO", 800, 490), ("LICH_SU_YEU_CAU", 780, 750),
                        ("NHAT_KY_PHAN_LOAI", 1040, 800), ("TOA_NHA", 1330, 272),
                        ("KHU", 1680, 260), ("LICH_KIEM_TRA", 1680, 125), ("CAN_HO", 1680, 490),
                        ("CHI_SO_DICH_VU", 1700, 705), ("LOAI_DICH_VU", 1700, 940), ("HOA_DON", 1370, 920),
                        ("THANH_TOAN", 950, 1000)]:
        e.tam(key, cx, cy)
    # cơ cấu
    e.noi("r1", "gồm toà", (1505, 260), "KHU", "(0,n)", [(1652, 260), "R"], "TOA_NHA", "(1,1)", [(1374, 260), "L"], 1, 1)
    e.noi("r2", "có căn", (1505, 375), "TOA_NHA", "(0,n)", [(1350, 310), (1350, 375), "L"],
          "CAN_HO", "(1,1)", [(1680, 435), (1680, 375), "R"], 1, -1)
    e.noi("r30", "có lịch kiểm tra", (1450, 125), "TOA_NHA", "(0,n)", [(1345, 208), (1345, 125), "L"],
          "LICH_KIEM_TRA", "(1,1)", [(CANH["LKT_T"], 125), "R"], -1, 1)
    # tài khoản
    e.noi("r6", "đóng vai", (230, 490), "NGUOI_DUNG", "(0,n)", [(336, 490), "R"], "VAI_TRO", "(0,n)", [(120, 490), "L"], 1, 1)
    e.noi("r7", "được cấp", (80, 375), "VAI_TRO", "(0,n)", [(80, 456), "B"], "QUYEN", "(0,n)", [(80, 302), "T"], -1, 1)
    e.noi("r24", "thao tác", (280, 730), "NGUOI_DUNG", "(0,n)", [(360, 540), (360, 730), "R"],
          "NHAT_KY_HE_THONG", "(0,1)", [(182, 730), "L"], -1, 1)
    e.noi("r5", "cư trú", (1225, 30), "NGUOI_DUNG", "(0,n)", [(360, 440), (360, 30), "L"],
          "CAN_HO", "(0,n)", [(1736, 490), (1812, 490), (1812, 30), "R"], 1, 1, CU_TRU_ATTR, (1190, 115))
    e.noi("r25", "có hồ sơ thợ", (545, 130), "NGUOI_DUNG", "(0,1)", [(425, 440), (425, 130), "L"],
          "HO_SO_THO", "(1,1)", [(CANH["HST_T"], 130), "R"], -1, -1)
    # Hồ sơ thợ không có khoá riêng (định danh theo người dùng): thực thể yếu, mối kết hợp nhận diện vẽ viền kép.
    e.vien_kep("HO_SO_THO")
    e.vien_kep("r25", 7)
    e.noi("r26", "phụ trách toà", (1010, 130), "TOA_NHA", "(0,n)", [(1312, 208), (1312, 174), (1112, 174), (1112, 130), "R"],
          "HO_SO_THO", "(0,1)", [(CANH["HST_P"], 130), "L"], 1, 1)
    # sự cố
    e.noi("r11", "báo sự cố", (590, 458), "NGUOI_DUNG", "(0,n)", [(444, 458), "L"],
          "YEU_CAU_SU_CO", "(1,1)", [(728, 458), "R"], 1, -1)
    e.noi("r12", "phụ trách", (590, 524), "NGUOI_DUNG", "(0,n)", [(444, 524), "L"],
          "YEU_CAU_SU_CO", "(0,1)", [(728, 524), "R"], -1, 1)
    e.noi("r13", "có ảnh", (698, 260), "YEU_CAU_SU_CO", "(0,n)", [(757, 412), (757, 260), "R"],
          "ANH_YEU_CAU", "(1,1)", [(600, 260), "L"], 1, 1)
    e.noi("r10", "có mức ưu tiên", (850, 361), "MUC_UU_TIEN", "(0,n)", [(850, 304), "T"],
          "YEU_CAU_SU_CO", "(1,1)", [(850, 412), "B"], 1, 1)
    # Nhóm sự cố liên quan: mỗi yêu cầu trỏ về tối đa một yêu cầu gốc, một yêu cầu gốc có nhiều thành viên.
    e.noi("r27", "có yêu cầu gốc", (1070, 330), "YEU_CAU_SU_CO", "(0,n)", [(871, 422), (955, 422), (955, 330), "L"],
          "YEU_CAU_SU_CO", "(0,1)", [(871, 448), (1070, 448), "B"], 1, 1)
    e.noi("r9", "ở khu vực chung", (1270, 385), "TOA_NHA", "(0,n)", [(1270, 322), "T"],
          "YEU_CAU_SU_CO", "(0,1)", [(871, 474), (1270, 474), "B"], -1, 1)
    e.noi("r8", "xảy ra tại căn", (1500, 500), "CAN_HO", "(0,n)", [(1622, 500), "R"],
          "YEU_CAU_SU_CO", "(0,1)", [(871, 500), "L"], 1, 1)
    e.noi("r15", "có lịch sử", (780, 630), "YEU_CAU_SU_CO", "(1,n)", [(780, 568), "T"],
          "LICH_SU_YEU_CAU", "(1,1)", [(780, 708), "B"], 1, -1)
    e.noi("r16", "thực hiện", (560, 750), "NGUOI_DUNG", "(0,n)", [(425, 540), (425, 750), "L"],
          "LICH_SU_YEU_CAU", "(0,1)", [(700, 750), "R"], -1, 1)
    e.noi("r28", "được phân loại", (1040, 612), "YEU_CAU_SU_CO", "(0,n)", [(858, 568), (858, 612), "L"],
          "NHAT_KY_PHAN_LOAI", "(1,1)", [(1040, 704), "B"], 1, -1)
    e.noi("r23", "phát sinh phí", (1240, 745), "YEU_CAU_SU_CO", "(0,n)", [(871, 545), (1240, 545), "T"],
          "HOA_DON", "(0,1)", [(1307, 870), (1240, 870), "B"], -1, 1)
    # thu phí
    e.noi("r17", "ghi chỉ số", (1705, 600), "CAN_HO", "(0,n)", [(1705, 551), "T"],
          "CHI_SO_DICH_VU", "(1,1)", [(1705, 653), "B"], 1, -1)
    e.noi("r18", "thuộc loại", (1705, 812), "LOAI_DICH_VU", "(0,n)", [(1705, 879), "B"],
          "CHI_SO_DICH_VU", "(1,1)", [(1705, 757), "T"], -1, 1)
    e.noi("r20", "được lập", (1370, 655), "CAN_HO", "(0,n)", [(1622, 534), (1370, 534), "T"],
          "HOA_DON", "(1,1)", [(1370, 806), "B"], 1, -1)
    e.noi("r19", "đăng ký", (1540, 700), "CAN_HO", "(0,n)", [(1650, 551), (1650, 570), (1540, 570), "T"],
          "LOAI_DICH_VU", "(0,n)", [(1637, 900), (1540, 900), "B"], 1, -1, DANG_KY_ATTR, (1458, 768))
    e.noi("r21", "gồm dịch vụ", (1535, 965), "HOA_DON", "(1,n)", [(1433, 965), "L"],
          "LOAI_DICH_VU", "(0,n)", [(1637, 965), "R"], -1, 1, CHI_TIET_ATTR, (1535, 1055))
    e.noi("r22", "được thanh toán", (1215, 945), "HOA_DON", "(0,n)", [(1307, 945), "R"],
          "THANH_TOAN", "(1,1)", [(1022, 945), "L"], 1, 1)
    # Ràng buộc có điều kiện và ràng buộc giữa các bảng (CSDL kiểm tra bằng CHECK, trigger).
    e.ghi_chu("xor", "Mỗi yêu cầu ở đúng\nmột trong hai nơi", (1430, 432), ["r8", "r9"])
    e.ghi_chu("dd", "Căn đang có người ở có\nđúng một người đại diện", (1000, 58), ["r5"])
    e.ghi_chu("tt", "Tổng đã thu không vượt\nTongTien của hoá đơn", (1215, 1040), ["r22"])
    return gian_doc(e.spec(), lambda y: y + 44 * (y >= 420) + 44 * (y >= 560))


def gian_doc(spec, fy):
    """Giãn sơ đồ theo chiều dọc khi có hộp cao thêm: dời tâm mỗi nút và mỗi điểm gấp qua fy, giữ nguyên bề cao."""
    for n in spec["nodes"]:
        n["y"] = round(fy(n["y"] + n["h"] / 2) - n["h"] / 2)
    for e in spec["edges"]:
        if "points" in e:
            e["points"] = [[x, fy(y)] for x, y in e["points"]]
    return spec


# ======================================================================= lược đồ quan hệ (từ CSDL thật)
SCHEMA = json.loads((HERE / "luoc_do.json").read_text(encoding="utf8"))
def _table(ent):
    """Tên thực thể ERD (YEU_CAU_SU_CO) → tên bảng (YeuCauSuCo)."""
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


def mot_mot(table, col):
    """Khoá ngoại của quan hệ 1 – 1: cột duy nhất, hoặc chính là khoá chính một cột của bảng con."""
    return col["unique"] or (col["pk"] and sum(c["pk"] for c in SCHEMA[table]["columns"]) == 1)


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
                     "card1": "0..1" if c["null"] else "1", "card2": "0..1" if mot_mot(child, c) else "1..*" if (parent, child) in min1 else "0..*",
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
    for t, x, y in [("Quyen", 20, 220), ("VaiTro_Quyen", 20, 375), ("VaiTro", 20, 510), ("NguoiDung_VaiTro", 235, 510),
                    ("NguoiDung", 480, 495), ("NhatKyHeThong", 20, 720), ("CuTru", 235, 60), ("HoSoTho", 760, 45),
                    ("AnhYeuCau", 650, 235), ("MucUuTien", 857, 235), ("YeuCauSuCo", 850, 410),
                    ("LichSuYeuCau", 575, 760), ("NhatKyPhanLoai", 860, 755),
                    ("ToaNha", 1290, 230), ("Khu", 1640, 245), ("LichKiemTra", 1585, 60), ("CanHo", 1590, 490),
                    ("HoaDon", 1150, 790), ("ThanhToan", 850, 1030), ("DangKyDichVu", 1435, 690), ("ChiSoDichVu", 1700, 690),
                    ("ChiTietHoaDon", 1435, 950), ("LoaiDichVu", 1700, 940)]:
        r.t(t, x, y)
    for cha, con, cot, diem in [
            ("VaiTro", "VaiTro_Quyen", "VaiTroId", [(100, 510), (100, 451)]),
            ("Quyen", "VaiTro_Quyen", "QuyenId", [(100, 312), (100, 375)]),
            ("VaiTro", "NguoiDung_VaiTro", "VaiTroId", [(180, 548), (235, 548)]),
            ("NguoiDung", "NguoiDung_VaiTro", "NguoiDungId", [(480, 548), (427, 548)]),
            ("NguoiDung", "CuTru", "NguoiDungId", [(510, 495), (510, 150), (419, 150)]),
            ("CanHo", "CuTru", "CanHoId", [(1782, 560), (1830, 560), (1830, 25), (327, 25), (327, 60)]),
            ("NguoiDung", "HoSoTho", "NguoiDungId", [(600, 495), (600, 115), (760, 115)]),
            ("ToaNha", "HoSoTho", "ToaNhaId", [(1330, 230), (1330, 115), (950, 115)]),
            ("ToaNha", "LichKiemTra", "ToaNhaId", [(1415, 230), (1415, 130), (1585, 130)]),
            ("NguoiDung", "NhatKyHeThong", "NguoiThaoTacId", [(525, 603), (525, 782), (235, 782)]),
            ("NguoiDung", "LichSuYeuCau", "NguoiThucHienId", [(625, 603), (625, 760)]),
            ("NguoiDung", "YeuCauSuCo", "NguoiBaoId", [(656, 525), (850, 525)]),
            ("NguoiDung", "YeuCauSuCo", "NguoiPhuTrachId", [(656, 575), (850, 575)]),
            ("YeuCauSuCo", "AnhYeuCau", "YeuCauSuCoId", [(880, 410), (880, 376), (744, 376), (744, 343)]),
            ("MucUuTien", "YeuCauSuCo", "MucUuTienId", [(955, 343), (955, 410)]),
            ("YeuCauSuCo", "YeuCauSuCo", "YeuCauGocId", [(1030, 410), (1030, 365), (1130, 365), (1130, 430), (1060, 430)]),
            ("ToaNha", "YeuCauSuCo", "ToaNhaId", [(1325, 386), (1325, 480), (1060, 480)]),
            ("CanHo", "YeuCauSuCo", "CanHoId", [(1590, 545), (1060, 545)]),
            ("YeuCauSuCo", "LichSuYeuCau", "YeuCauSuCoId", [(880, 710), (880, 730), (740, 730), (740, 760)]),
            ("YeuCauSuCo", "NhatKyPhanLoai", "YeuCauSuCoId", [(970, 710), (970, 755)]),
            ("YeuCauSuCo", "HoaDon", "YeuCauSuCoId", [(1060, 630), (1200, 630), (1200, 790)]),
            ("Khu", "ToaNha", "KhuId", [(1640, 291), (1453, 291)]),
            ("ToaNha", "CanHo", "ToaNhaId", [(1420, 386), (1420, 425), (1686, 425), (1686, 490)]),
            ("CanHo", "HoaDon", "CanHoId", [(1590, 605), (1320, 605), (1320, 790)]),
            ("CanHo", "DangKyDichVu", "CanHoId", [(1612, 630), (1612, 690)]),
            ("CanHo", "ChiSoDichVu", "CanHoId", [(1748, 630), (1748, 690)]),
            ("LoaiDichVu", "ChiSoDichVu", "LoaiDichVuId", [(1810, 940), (1810, 830)]),
            ("LoaiDichVu", "DangKyDichVu", "LoaiDichVuId", [(1735, 940), (1735, 885), (1535, 885), (1535, 782)]),
            ("LoaiDichVu", "ChiTietHoaDon", "LoaiDichVuId", [(1700, 1010), (1631, 1010)]),
            ("HoaDon", "ChiTietHoaDon", "HoaDonId", [(1363, 1010), (1435, 1010)]),
            ("HoaDon", "ThanhToan", "HoaDonId", [(1150, 1050), (1066, 1050)])]:
        r.route(cha, con, cot, lambda b, d=diem: [list(q) for q in d])
    # Hộp người dùng, căn hộ (cao thêm 16) và yêu cầu sự cố (cao thêm 80) đẩy phần phía dưới xuống.
    return gian_doc(r.spec(), lambda y: y + 16 * (y >= 600) + 16 * (y >= 682))


# ======================================================================= use case
def state_machine():
    d = uml_spec.states()
    d["name"], d["title"] = "Hinh 1.5 So do trang thai yeu cau su co", "Trạng thái của yêu cầu sự cố"
    return d


def deployment():
    d = uml_spec_ch3.deployment()
    d["name"] = "Hinh 3.1 Kien truc trien khai"
    return d


def _actor(key, name, cx, top):
    return {"key": key, "kind": "actor", "name": name, "x": cx - 45, "y": top, "w": 90, "h": 80}


def lui_cung(dy, w, h, gan=250, ho=9):
    """Khoảng lùi ngang của từng hàng use case so với tâm tác nhân (dy: độ lệch dọc của từng hàng). Hàng xa nhất đặt gần
    tác nhân, hàng gần tầm tác nhân lùi dần tới khi không đường nào tới hàng xa hơn cắt qua nó (hở ho px)."""
    a, b, lui = w / 2 + ho, h / 2 + ho, {}
    for i in sorted(range(len(dy)), key=lambda k: -abs(dy[k])):
        d = gan
        for k in lui:
            if dy[k] * dy[i] < 0 or abs(dy[k]) == abs(dy[i]):
                continue
            # đường từ tác nhân (0, 0) tới (lui[k], dy[k]) không cắt elip tâm (d, dy[i])
            while (lui[k] * dy[i] - d * dy[k]) ** 2 <= (a * dy[k]) ** 2 + (b * lui[k]) ** 2:
                d += 2
        lui[i] = d
    return [lui[i] for i in range(len(dy))]


def use_case_overview():
    """Mỗi use case là một mục tiêu tác nhân đạt được trọn vẹn; nhập liệu, đính kèm ảnh, bấm nút nằm ở đặc tả và sơ đồ
    hoạt động. Đăng nhập là tiền điều kiện nên không vẽ. Hai cột theo phía tác nhân: trái là người dùng, kỹ thuật viên;
    phải là quản lý BQL (sự cố, cư trú, thu phí), quản trị viên. Hai tác nhân phụ (Mô hình AI, Dịch vụ email) đặt
    phía trên, nối như ở hình phân hệ sự cố."""
    cd = [("uc03", "UC03 Báo sự cố"), ("uc22", "UC22 Bổ sung thông tin sự cố"), ("uc04", "UC04 Theo dõi sự cố"),
          ("uc05", "UC05 Huỷ yêu cầu sự cố"), ("uc06", "UC06 Nghiệm thu kết quả xử lý"),
          ("uc19", "UC19 Thanh toán hoá đơn"), ("uc02", "UC02 Kích hoạt tài khoản")]
    # UC15: quản lý nhập yêu cầu cho người gọi điện, không qua AI và không tự giao thợ nên không phải UC03.
    ql = [("uc27", "UC15 Tạo yêu cầu thay người dùng"), ("uc11", "UC11 Điều phối xử lý sự cố"), ("uc08", "UC08 Thu phí sửa chữa"),
          ("uc12", "UC12 Đánh giá hiệu quả xử lý sự cố"), ("uc25", "UC01 Phòng ngừa sự cố lặp lại"),
          ("uc26", "UC07 Kiểm định phân loại AI"), ("uc10", "UC10 Quản lý cư trú"),
          ("uc09", "UC09 Quản lý khu, toà, căn hộ"), ("uc24", "UC24 Quản lý bảng giá dịch vụ"),
          ("uc17", "UC17 Ghi chỉ số điện nước"), ("uc18", "UC18 Lập hoá đơn"), ("uc20", "UC20 Đối soát thanh toán"),
          ("uc23", "UC23 Hoàn tiền"), ("uc21", "UC21 Theo dõi thu phí và công nợ"),
          ("uc14", "UC14 Truy vết thay đổi dữ liệu")]
    qt = [("uc13", "UC13 Quản lý tài khoản, quyền")]
    TA, W, H, Y0, B = 105, 330, 38, 176, 50
    lui, lui_trai = lui_cung([B * (i - 7) for i in range(15)], W, H), lui_cung([88 * (i - 3) for i in range(7)], W, H)
    PA = TA + max(lui_trai) + W + 40 + max(lui)
    nodes = [{"key": "sub", "kind": "subject", "name": " ", "x": TA + 65, "y": Y0 - 66, "w": PA - TA - 130, "h": B * 15 + 106},
             {"key": "ten", "kind": "text", "name": "Hệ thống quản lý vận hành chung cư", "x": (TA + PA) // 2 - 125, "y": Y0 - 58, "w": 250, "h": 20}]
    o = lambda k, n, x, y: {"key": k, "kind": "usecase", "name": n, "x": x - W // 2, "y": y - H // 2, "w": W, "h": H}
    nodes += [o(k, n, TA + lui_trai[i], Y0 + 88 * i) for i, (k, n) in enumerate(cd)]
    nodes += [o("uc16", "UC16 Xử lý sự cố được giao", TA + 250, Y0 + B * 15)]
    nodes += [o(k, n, PA - d, Y0 + B * i) for i, ((k, n), d) in enumerate(zip(ql + qt, lui + [250]))]
    nodes += [_actor("cd", "Người dùng", TA, Y0 + 88 * 3 - 40), _actor("ktv", "Kỹ thuật viên", TA, Y0 + B * 15 - 40),
              _actor("ql", "Quản lý BQL", PA, Y0 + B * 7 - 40), _actor("qt", "Quản trị viên", PA, Y0 + B * 15 - 40),
              _actor("ai", "Mô hình AI", TA, 0), _actor("mail", "Dịch vụ email", (TA + PA) // 2 - 30, 0)]
    a = lambda x, y: {"kind": "assoc", "from": x, "to": y, "lineStyle": 1}
    edges = [a("cd", k) for k, _ in cd] + [a("ktv", "uc16")] + [a("ql", k) for k, _ in ql] + [a("qt", k) for k, _ in qt]
    edges += [a("ai", "uc03")] + [a("mail", k) for k in ("uc03", "uc11")]
    # Đường tới UC16 bẻ xuống khoảng trống giữa hai cột để không cắt use case nào.
    edges += [{**a("mail", "uc16"), "points": [[TA + 625, 80], [TA + 541, 160], [TA + 541, Y0 + B * 15], [TA + 415, Y0 + B * 15]]}]
    # Phân loại xong mà mô tả chưa đủ rõ thì người dùng trả lời câu hỏi, yêu cầu được phân loại lại.
    edges += [{"kind": "extend", "from": "uc22", "to": "uc03", "lineStyle": 1, "stLabelAlpha": -2.3, "stLabelDistance": 44}]
    # Quản trị viên có mọi quyền của quản lý.
    edges += [{"kind": "generalization", "from": "qt", "to": "ql", "lineStyle": 1}]
    return {"kind": "usecase", "model": "Use case tổng quát", "name": "Hinh 1.6 So do use case tong quat", "title": "Use case tổng quát",
            "fontSize": 14, "nodes": nodes, "edges": edges}


def uc_su_co():
    """Phân hệ sự cố: mục tiêu của mọi tác nhân quanh một sự cố, kèm hai tác nhân phụ. Phân loại, tự giao thợ, gửi thư
    là bước bên trong UC03, UC11, UC16 nên không thành use case; AI chỉ đề xuất, không phê duyệt."""
    W, H = 330, 44
    trai = [("uc03", "UC03 Báo sự cố", 170), ("uc22", "UC22 Bổ sung thông tin sự cố", 275), ("uc04", "UC04 Theo dõi sự cố", 385),
            ("uc05", "UC05 Huỷ yêu cầu sự cố", 470), ("uc06", "UC06 Nghiệm thu kết quả xử lý", 555)]
    phai = [("uc11", "UC11 Điều phối xử lý sự cố", 170), ("uc27", "UC15 Tạo yêu cầu thay người dùng", 246),
            ("uc08", "UC08 Thu phí sửa chữa", 322), ("uc12", "UC12 Đánh giá hiệu quả xử lý sự cố", 398),
            ("uc25", "UC01 Phòng ngừa sự cố lặp lại", 474), ("uc26", "UC07 Kiểm định phân loại AI", 550)]
    PA = 1450
    ucs = [(k, n, 50 + d, y) for (k, n, y), d in zip(trai, lui_cung([y - 380 for *_, y in trai], W, H, 305))]
    ucs += [(k, n, PA - d, y) for (k, n, y), d in zip(phai, lui_cung([y - 360 for *_, y in phai], W, H, 305))]
    ucs += [("uc16", "UC16 Xử lý sự cố được giao", 690, 640)]
    nodes = [{"key": "sub", "kind": "subject", "name": " ", "x": 170, "y": 110, "w": PA - 100 - 170, "h": 570},
             {"key": "ten", "kind": "text", "name": "Phân hệ sự cố", "x": 180, "y": 118, "w": 110, "h": 20}]
    nodes += [{"key": k, "kind": "usecase", "name": n, "x": x - W // 2, "y": y - H // 2, "w": W, "h": H} for k, n, x, y in ucs]
    nodes += [_actor("cd", "Người dùng", 50, 340), _actor("ktv", "Kỹ thuật viên", 50, 600),
              _actor("ql", "Quản lý BQL", PA, 320), _actor("ai", "Mô hình AI", 340, 0),
              _actor("mail", "Dịch vụ email", 740, 0),
              {"key": "dk", "kind": "note", "name": "Khi phân loại xong mà\nmô tả chưa đủ rõ", "x": 530, "y": 360, "w": 158, "h": 46}]
    a = lambda x, y: {"kind": "assoc", "from": x, "to": y, "lineStyle": 1}
    edges = [a("cd", k) for k in ("uc03", "uc22", "uc04", "uc05", "uc06")] + [a("ktv", "uc16")]
    edges += [a("ql", k) for k in ("uc11", "uc27", "uc08", "uc12", "uc25", "uc26")]
    edges += [a("ai", "uc03")] + [a("mail", k) for k in ("uc03", "uc11", "uc16")]
    edges += [{"kind": "extend", "from": "uc22", "to": "uc03", "lineStyle": 1, "stLabelAlpha": -1.5708, "stLabelDistance": 34},
              {"kind": "notelink", "from": "dk", "to": "uc22", "lineStyle": 1}]
    return {"kind": "usecase", "model": "Phân hệ sự cố", "name": "Hinh 3.2 Use case phan he su co", "title": "Use case phân hệ sự cố",
            "fontSize": 14, "nodes": nodes, "edges": edges}


def dfd_ngu_canh():
    """Sơ đồ ngữ cảnh (DFD mức 0): một tiến trình là cả hệ thống, các tác nhân ngoài và luồng dữ liệu vào/ra.
    Tác nhân đặt hai bên, mỗi luồng một đường thẳng riêng, chữ nằm trên đường."""
    px, pw, ph = 570, 220, 400
    luong = {   # tác nhân: (tên, x, y, vào hệ thống, ra khỏi hệ thống)
        "cd": ("Người dùng", 0, 150, "yêu cầu sự cố, ảnh; xác nhận chuyển khoản; đánh giá", "câu hỏi làm rõ, tiến độ, kết quả; hoá đơn, mã VietQR"),
        "ktv": ("Kỹ thuật viên", 0, 400, "kết quả, ảnh nghiệm thu; lý do tạm dừng", "việc được giao"),
        "ql": ("Quản lý BQL", 1200, 150, "căn hộ, cư trú; chỉ số, bảng giá; phân công; duyệt thu", "báo cáo sự cố, tài chính, công nợ; nhật ký"),
        "qt": ("Quản trị viên", 1200, 400, "tài khoản, phân quyền", "danh sách tài khoản, quyền"),
    }
    W, H = 160, 110
    nodes = [{"key": "ht", "kind": "dfdproc", "name": "0. Hệ thống quản lý vận hành chung cư", "x": px, "y": 130, "w": pw, "h": ph},
             {"key": "ai", "kind": "dfdext", "name": "Mô hình AI", "x": px + 20, "y": 0, "w": pw - 40, "h": 50},
             {"key": "mail", "kind": "dfdext", "name": "Dịch vụ email", "x": px + 20, "y": 610, "w": pw - 40, "h": 50}]
    edges = []

    def luong_dl(a, b, ten, p, q, goc, xa=13):
        edges.append({"kind": "dfdflow", "from": a, "to": b, "name": ten, "lineStyle": 0, "points": [p, q],
                      "labelAlpha": goc, "labelDistance": xa})

    for k, (ten, x, y, vao, ra) in luong.items():
        nodes.append({"key": k, "kind": "dfdext", "name": ten, "x": x, "y": y, "w": W, "h": 160 if k == "cd" else H})
        trai = x < px
        e, h = (W, px) if trai else (x, px + pw)          # mép tác nhân, mép tiến trình
        luong_dl(k, "ht", vao, [e, y + 30], [h, y + 30], math.pi / 2 if trai else -math.pi / 2)
        luong_dl("ht", k, ra, [h, y + 85], [e, y + 85], -math.pi / 2 if trai else math.pi / 2)
    # Người dùng còn một luồng vào nữa; ô tác nhân này cao thêm cho đủ chỗ.
    luong_dl("cd", "ht", "trả lời câu hỏi; báo chưa khắc phục; mật khẩu kích hoạt", [W, 150 + 135], [px, 150 + 135],
             math.pi / 2)
    xa = px + pw // 2
    luong_dl("ht", "ai", "mô tả sự cố", [xa - 40, 130], [xa - 40, 50], math.pi / 2, 50)
    luong_dl("ai", "ht", "kết quả phân loại", [xa + 40, 50], [xa + 40, 130], math.pi / 2, 64)
    luong_dl("ht", "mail", "thư mời, giao việc, kết quả, nhắc phí", [xa, 530], [xa, 610], math.pi / 2, 130)
    return {"kind": "dfd", "model": "Sơ đồ ngữ cảnh", "name": "Hinh 1.9 So do ngu canh", "title": "Sơ đồ ngữ cảnh",
            "fontSize": 14, "nodes": nodes, "edges": edges}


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
    "YeuCauSuCo": ([_p("soYeuCau", "string"), _p("tieuDe", "string"), _p("moTa", "string"),
                      _p("viTri", "string"), _p("loaiSuCo", "LoaiSuCo"), _p("trangThaiYeuCau", "TrangThaiYeuCau"),
                      _p("ngayBao", "datetime"), _p("hanXuLy", "datetime"), _p("diemDanhGia", "int")],
                     [_o("guiYeuCau"), _o("phanLoaiBangAI"), _o("tinhHanXuLy"), _o("giaoViec", ["kyThuatVien"]),
                      _o("chuyenTrangThai", ["trangThaiMoi", "ghiChu"]), _o("hoanTat", ["ketQuaXuLy"]), _o("boSungThongTin", ["noiDung"]),
                      _o("xacNhanVaDanhGia", ["diem"]), _o("quaHan", ret="bool"),
                      _o("lienKetNhom", ["yeuCauKhac"]), _o("tachNhom")]),
    "MucUuTien": ([_p("tenMucUuTien", "string"), _p("phutPhanHoi", "int"), _p("phutHoanTat", "int")],
                  [_o("tinhHan", ["ngayBao"], "datetime")]),
    "AnhYeuCau": ([_p("duongDan", "string"), _p("giaiDoan", "int"), _p("ngayTai", "datetime")], [_o("luuAnh")]),
    "LichSuYeuCau": ([_p("loaiSuKien", "int"), _p("trangThaiMoi", "TrangThaiYeuCau"), _p("thoiDiem", "datetime"), _p("ghiChu", "string")],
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
    "HoSoTho": ([_p("sanSang", "bool"), _p("phutVaoCa", "int"), _p("phutHetCa", "int"), _p("soViecToiDa", "int")],
                           [_o("capNhat"), _o("nhanDuocViec", ret="bool")]),
    "NhatKyPhanLoai": ([_p("thoiDiem", "datetime"), _p("loaiSuCoAi", "LoaiSuCo"), _p("mucUuTienAi", "int"),
                        _p("loaiSuCoSau", "LoaiSuCo"), _p("mucUuTienSau", "int"), _p("daDuyet", "bool"), _p("ngayDuyet", "datetime")],
                       [_o("ghiPhanLoai"), _o("duyetMau"), _o("loaiMau"), _o("xuatMau")]),
    "LichKiemTra": ([_p("soTang", "int"), _p("loaiSuCo", "LoaiSuCo"), _p("ngayKiemTra", "date"),
                           _p("ngayHoanThanh", "datetime"), _p("ketQua", "string")], [_o("lenLich"), _o("ghiKetQua", ["ketQua"])]),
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
    for key, x, y in [("Quyen", 20, 230), ("VaiTro", 20, 520), ("NguoiDung", 230, 470), ("NhatKyHeThong", 20, 740),
                      ("CuTru", 210, 60), ("HoSoTho", 560, 45), ("AnhYeuCau", 510, 250), ("MucUuTien", 690, 250),
                      ("YeuCauSuCo", 640, 430), ("LichSuYeuCau", 400, 845),
                      ("NhatKyPhanLoai", 700, 845), ("ToaNha", 1110, 215), ("Khu", 1390, 240),
                      ("LichKiemTra", 1370, 45), ("CanHo", 1340, 480), ("ThanhToan", 400, 993), ("HoaDon", 1060, 840),
                      ("ChiTietHoaDon", 1362, 1000), ("DangKyDichVu", 1340, 760), ("ChiSoDichVu", 1560, 760),
                      ("LoaiDichVu", 1560, 980), ("TrangThaiYeuCau", 1610, 40), ("LoaiSuCo", 1620, 240), ("CachTinh", 1610, 450),
                      ("TrangThaiHoaDon", 20, 920), ("TrangThaiThanhToan", 170, 920)]:
        k.c(key, x, y)
    # Mọi liên kết vẽ vuông góc theo điểm đặt tay.

    def a(*args, nhan=None, **kw):
        """nhan: (khoảng cách, góc) đẩy tên liên kết ra khỏi đường."""
        k.a(*args, **kw)
        k.edges[-1]["lineStyle"] = 0
        if nhan:
            k.edges[-1].update(labelDistance=nhan[0], labelAlpha=nhan[1])

    a("VaiTro", "Quyen", "0..*", "0..*", pts=[[73, 520], [73, 326]])
    a("NguoiDung", "VaiTro", "0..*", "0..*", pts=[[230, 555], [140, 555]])
    a("NguoiDung", "NhatKyHeThong", "0..1", "0..*", pts=[[250, 645], [250, 800], [130, 800]])
    a("NguoiDung", "CuTru", "1", "0..*", pts=[[285, 470], [285, 236]])
    a("CanHo", "CuTru", "1", "0..*", pts=[[1490, 560], [1575, 560], [1575, 20], [285, 20], [285, 60]])
    a("NguoiDung", "HoSoTho", "1", "0..1", comp=True, pts=[[345, 470], [345, 350], [440, 350], [440, 110], [560, 110]])
    a("ToaNha", "HoSoTho", "0..1", "0..*", pts=[[1140, 215], [1140, 110], [700, 110]])
    a("ToaNha", "LichKiemTra", "1", "0..*", pts=[[1210, 215], [1210, 110], [1370, 110]])
    a("NguoiDung", "YeuCauSuCo", "1", "0..*", name="nguoiBao", pts=[[380, 520], [640, 520]])
    a("NguoiDung", "YeuCauSuCo", "0..1", "0..*", name="nguoiPhuTrach", pts=[[380, 590], [640, 590]])
    a("NguoiDung", "LichSuYeuCau", "0..1", "0..*", pts=[[340, 645], [340, 910], [400, 910]])
    a("YeuCauSuCo", "AnhYeuCau", "1", "0..*", comp=True, pts=[[665, 430], [665, 390], [562, 390], [562, 346]])
    a("MucUuTien", "YeuCauSuCo", "1", "0..*", pts=[[767, 346], [767, 430]])
    a("YeuCauSuCo", "YeuCauSuCo", "0..1", "0..*", name="yeuCauGoc", pts=[[850, 430], [850, 388], [950, 388], [950, 455], [890, 455]], nhan=(46, 1.57))
    a("YeuCauSuCo", "LichSuYeuCau", "1", "1..*", comp=True, pts=[[690, 790], [690, 822], [500, 822], [500, 845]])
    a("YeuCauSuCo", "NhatKyPhanLoai", "1", "0..*", pts=[[790, 790], [790, 845]])
    a("ToaNha", "YeuCauSuCo", "0..1", "0..*", name="toaNha", pts=[[1135, 380], [1135, 490], [890, 490]])
    a("CanHo", "YeuCauSuCo", "0..1", "0..*", pts=[[1340, 550], [890, 550]])
    a("YeuCauSuCo", "HoaDon", "0..1", "0..*", name="phiSuaChua", pts=[[890, 710], [1100, 710], [1100, 840]], nhan=(46, 1.57))
    a("Khu", "ToaNha", "1", "0..*", pts=[[1390, 290], [1235, 290]])
    a("ToaNha", "CanHo", "1", "0..*", pts=[[1210, 380], [1210, 420], [1415, 420], [1415, 480]])
    a("CanHo", "HoaDon", "1", "0..*", pts=[[1340, 640], [1200, 640], [1200, 840]])
    a("CanHo", "DangKyDichVu", "1", "0..*", comp=True, pts=[[1390, 660], [1390, 760]])
    a("CanHo", "ChiSoDichVu", "1", "0..*", pts=[[1465, 660], [1465, 705], [1625, 705], [1625, 760]])
    a("LoaiDichVu", "ChiSoDichVu", "1", "0..*", pts=[[1645, 980], [1645, 910]])
    a("LoaiDichVu", "DangKyDichVu", "1", "0..*", pts=[[1580, 980], [1580, 940], [1400, 940], [1400, 850]])
    a("LoaiDichVu", "ChiTietHoaDon", "1", "0..*", pts=[[1560, 1045], [1490, 1045]])
    a("HoaDon", "ChiTietHoaDon", "1", "1..*", comp=True, pts=[[1275, 1045], [1362, 1045]])
    a("HoaDon", "ThanhToan", "1", "0..*", pts=[[1060, 1083], [661, 1083]])
    # Hai liên kết căn hộ / toà loại trừ nhau (CHECK trong CSDL): ghi ràng buộc {xor}.
    k.nodes.append({"key": "xor", "kind": "note", "name": "{xor} Mỗi yêu cầu ở đúng một nơi:\ncăn hộ hoặc khu vực chung của toà",
                    "x": 930, "y": 580, "w": 232, "h": 46})
    k.edges.append({"kind": "notelink", "from": "xor", "to": "YeuCauSuCo"})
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
        elif a != c and sort != "asynchCall":
            self.open.append((len(self.edges) - 1, a, c))
        elif sort == "asynchCall":
            # Gọi không chờ (đưa vào hàng đợi): không có lần trả về; thanh của bên nhận kéo tới khi gọi xong(c).
            self.cho = getattr(self, "cho", {})
            self.cho[c] = len(self.edges) - 1

    def xong(self, c):
        """Đóng thanh kích hoạt mở bởi lời gọi không chờ tới c, ngay dưới thông điệp cuối cùng."""
        idx, cuoi = self.cho.pop(c), self.edges[-1]
        du = 46 if cuoi["from"] == cuoi["to"] else 16     # thanh tự gọi cao 30, thanh ngoài phải ôm trọn nó
        self.edges[idx]["activationHeight"] = cuoi["y"] + du - self.edges[idx]["y"]

    def begin(self, op, guard, a, c):
        super().begin(op, guard, a, c)
        cha = self.stack[-2] if len(self.stack) > 1 else None    # khung lồng phải nằm gọn trong khung cha
        self.stack[-1].update(a=a, c=c, cap=len(self.stack) - 1, cha=cha)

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
            x1 = min(x1, f.get("con_x1", x1))           # khung con đóng trước nên đã ghi mép trái của nó
            if f["cha"] is not None:
                f["cha"]["con_x1"] = min(f["cha"].get("con_x1", x1 - 14), x1 - 14)
            x2 = self.right - 8 - 14 * f["cap"]     # khung tới lifeline cuối thì ôm cả chữ vòng tự gọi
            if f["c"] != ks[-1]:
                x2 = min(x2, self.X[f["c"]] + 80)
            n["x"], n["w"] = int(x1), int(x2 - x1)
        return {**super().diagram(name, title), "fontSize": 14}


class SeqTang(Seq):
    """Sơ đồ tuần tự theo ba lớp MVC: lifeline ghi «View» (trang người dùng thao tác), «Controller» (nhận yêu cầu,
    điều phối), «Model» (dữ liệu và quy tắc nghiệp vụ) hoặc «dịch vụ ngoài». Tên và thông điệp viết bằng tiếng
    Việt, không dùng tên lớp hay phương thức trong mã."""

    def __init__(self, lifelines):
        super().__init__([(k, n) for k, n, *_ in lifelines])
        for node, (_, n, *st) in zip(self.nodes, lifelines):
            if st:
                node["stereotype"] = st[0]
                node["name"] = n

    def diagram(self, name, title):
        d = super().diagram(name, title)
        for n in d["nodes"]:                 # chữ «lớp» có thể dài hơn tên lifeline
            if n.get("stereotype"):
                n["w"] = max(n["w"], int(F14.getlength("«" + n["stereotype"] + "»")) + 24)
        return d


def seq_bao_su_co():
    s = SeqTang([("nd", "Người dùng"), ("v", ":Trang báo sự cố", "View"),
                 ("c", ":Điều khiển báo sự cố", "Controller"), ("m", ":Yêu cầu sự cố", "Model"),
                 ("db", ":PostgreSQL", "CSDL"), ("ai", ":Mô hình AI", "dịch vụ ngoài")])
    s.m("nd", "v", "nhập mô tả, nơi xảy ra, ảnh; bấm Gửi")
    s.m("v", "c", "gửi biểu mẫu báo sự cố")
    s.m("c", "m", "tìm căn người dùng đang ở")
    s.m("m", "db", "đọc căn đang cư trú")
    s.m("db", "m", "căn hộ hoặc không có", "reply")
    s.m("m", "c", "căn hộ hoặc không có", "reply")
    # break: gặp lỗi thì phần còn lại của sơ đồ không chạy. Với alt, phần phân loại phía dưới vẫn chạy cả khi dữ liệu sai.
    s.begin("break", "không ở căn nào hoặc dữ liệu sai", "nd", "ai")
    s.m("c", "v", "trả trang kèm lỗi", "reply", close=False)
    s.m("v", "nd", "hiện lỗi tại ô nhập", "reply", close=False)
    s.end()
    # Lưu ngay theo lựa chọn của người dùng, không chờ AI (GPU 4 GB có lúc mất vài chục giây).
    s.m("c", "m", "tạo yêu cầu theo lựa chọn người dùng")
    s.m("m", "db", "lưu yêu cầu đã áp luật nguy hiểm, cấp số, tính hạn")
    s.m("db", "m", "đã lưu", "reply")
    s.m("m", "c", "yêu cầu đã lưu", "reply")
    # Tác vụ nền thuộc Model: Controller đưa vào hàng đợi rồi trả trang ngay, Model phân loại sau.
    s.m("c", "m", "đưa vào hàng đợi phân loại", "asynchCall")
    s.m("c", "v", "chuyển sang trang chi tiết", "reply")
    s.m("v", "nd", "yêu cầu đã lưu, đang phân loại", "reply")
    s.begin("opt", "không khẩn cấp, không có dấu hiệu nguy hiểm", "m", "ai")
    s.m("m", "ai", "gửi mô tả cần phân loại")
    s.begin("alt", "trả kết quả hợp lệ trong thời gian chờ", "m", "ai")   # Ollama:TimeoutSeconds (mặc định 90)
    s.m("ai", "m", "loại, mức ưu tiên, nguy hiểm", "reply")
    s.other("lỗi hoặc quá thời gian chờ")
    s.m("m", "m", "giữ lựa chọn người dùng")
    s.end()
    s.end()
    s.m("m", "db", "đọc lại yêu cầu")
    s.m("db", "m", "trạng thái hiện tại", "reply")
    s.begin("opt", "chưa ai tiếp nhận", "m", "db")
    s.m("m", "db", "lưu loại, mức ưu tiên, hạn sau khi gộp")
    s.m("db", "m", "đã lưu", "reply")
    s.m("m", "m", "điều phối (Hình 3.8)")
    s.end()
    s.xong("m")
    return s.diagram("Hinh 3.11 Tuan tu bao su co AI phan loai", "Người dùng báo sự cố, AI phân loại")

def seq_hoan_tat():
    s = SeqTang([("ktv", "Kỹ thuật viên"), ("v", ":Trang chi tiết việc", "View"),
                 ("c", ":Điều khiển việc kỹ thuật", "Controller"), ("m", ":Yêu cầu sự cố", "Model"),
                 ("db", ":PostgreSQL", "CSDL"), ("mail", ":Dịch vụ email", "dịch vụ ngoài")])
    s.m("ktv", "v", "ghi kết quả, ảnh; bấm Hoàn tất")
    s.m("v", "c", "gửi kết quả xử lý")
    s.m("c", "m", "tìm việc được giao cho mình")
    s.m("m", "db", "đọc yêu cầu theo người phụ trách")
    s.m("db", "m", "yêu cầu hoặc không có", "reply")
    s.m("m", "c", "yêu cầu hoặc không có", "reply")
    s.begin("alt", "không tìm thấy", "ktv", "mail")
    s.m("c", "v", "báo không tìm thấy", "reply", close=False)
    s.m("v", "ktv", "trang không tìm thấy", "reply", close=False)
    s.other("tìm thấy")
    s.m("c", "m", "chuyển sang Đã xử lý")
    s.m("m", "m", "kiểm tra bảng chuyển, có kết quả")
    s.begin("alt", "vi phạm quy tắc", "c", "mail")
    s.m("m", "c", "thông báo lỗi, không lưu", "reply", close=False)
    s.other("hợp lệ")
    s.m("m", "db", "lưu kết quả, ảnh, lịch sử")
    s.m("db", "m", "đã lưu", "reply")
    s.m("m", "mail", "gửi thư kết quả cho người báo")
    s.m("mail", "m", "đã gửi", "reply")
    s.m("m", "c", "thành công", "reply")
    s.end()
    s.m("c", "v", "trả trang chi tiết kèm thông báo", "reply")
    s.m("v", "ktv", "kết quả hoặc lỗi", "reply")
    s.end()
    return s.diagram("Hinh 3.13 Tuan tu ky thuat vien hoan tat", "Kỹ thuật viên hoàn tất xử lý")


def seq_duyet_thanh_toan():
    """Hai phần của một khoản chuyển khoản: người dùng gửi xác nhận, quản lý đối soát rồi duyệt. Tiền chuyển ở
    ngân hàng, ngoài hệ thống. Hai tác nhân đặt bên trái để mọi lời gọi đi sang phải (lời gọi ngược chiều làm
    StarUML đặt nhãn đè lên nhãn trả về)."""
    s = SeqTang([("nd", "Người dùng"), ("ql", "Quản lý BQL"), ("v", ":Hoá đơn của tôi", "View"),
                 ("c", ":Điều khiển người dùng", "Controller"),
                 ("v2", ":Trang đối soát", "View"), ("c2", ":Điều khiển quản lý", "Controller"), ("m", ":Hoá đơn, thanh toán", "Model"),
                 ("db", ":PostgreSQL", "CSDL")])
    s.m("nd", "v", "nhập số tiền đã chuyển; bấm Gửi xác nhận")
    s.m("v", "c", "gửi xác nhận chuyển khoản")
    s.m("c", "m", "ghi nhận xác nhận(hoá đơn, số tiền)")
    s.m("m", "db", "đọc hoá đơn của căn mình, các xác nhận đang chờ")
    s.m("db", "m", "hoá đơn, số còn nợ, tổng chờ duyệt", "reply")
    # SubmitPayment: tổng các xác nhận đang chờ cộng số mới không vượt số còn nợ.
    s.m("m", "m", "kiểm tra tổng chờ duyệt + số tiền ≤ còn nợ")
    s.begin("break", "không hợp lệ", "nd", "db")          # chưa có xác nhận nào thì không có phần duyệt phía dưới
    s.m("m", "c", "lỗi", "reply", close=False)
    s.m("c", "v", "trả trang kèm lỗi", "reply", close=False)
    s.m("v", "nd", "hiện lỗi", "reply", close=False)
    s.end()
    s.m("m", "db", "lưu thanh toán Chờ xác nhận")
    s.m("db", "m", "đã lưu", "reply")
    s.m("m", "c", "đã lưu", "reply")
    s.m("c", "v", "trả trang hoá đơn", "reply")
    s.m("v", "nd", "thanh toán Chờ xác nhận", "reply")
    s.m("ql", "v2", "đối chiếu sao kê; bấm Duyệt")
    s.m("v2", "c2", "duyệt thanh toán")
    s.m("c2", "m", "duyệt(thanh toán)")
    s.m("m", "db", "đọc thanh toán, hoá đơn")
    s.m("db", "m", "thanh toán, số còn nợ", "reply")
    s.m("m", "m", "kiểm tra Chờ xác nhận, số tiền ≤ còn nợ")
    s.begin("alt", "không hợp lệ", "ql", "db")
    s.m("m", "c2", "lỗi, không lưu", "reply", close=False)
    s.m("c2", "v2", "trả trang kèm lỗi", "reply", close=False)
    s.m("v2", "ql", "hiện lỗi", "reply", close=False)
    s.other("hợp lệ")
    s.m("m", "db", "cộng số đã trả, cập nhật trạng thái hoá đơn")
    s.m("db", "m", "đã lưu", "reply")
    s.m("m", "c2", "đã lưu", "reply")
    s.m("c2", "v2", "trả trang đối soát", "reply")
    s.m("v2", "ql", "đã duyệt, hoá đơn cập nhật số đã trả", "reply")
    s.end()
    return s.diagram("Hinh 3.14 Tuan tu quan ly duyet thanh toan", "Thanh toán hoá đơn: gửi xác nhận và duyệt")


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
    return [as_is(), to_be(), state_machine(), use_case_overview(), dfd_ngu_canh(), deployment(), uc_su_co(),
            activity_ai(), activity_dieu_phoi(), erd_tong(), rd_tong(), class_tong(),
            seq_bao_su_co(), seq_hoan_tat(), seq_duyet_thanh_toan()]   # điều phối: đã có ở sơ đồ hoạt động


if __name__ == "__main__":
    import sys
    build(diagrams(), sys.argv[1:])
