"""Sinh sơ đồ BPMN 2.0 (file .bpmn có phần vẽ DI, mở được bằng Camunda Modeler / bpmn.io / Bizagi) rồi xuất ảnh PNG.

StarUML trên máy không có BPMN nên quy trình nghiệp vụ được mô tả ở đây: mỗi quy trình là một pool chia làn (lane),
nút đặt theo (làn, cột, hàng); đường đi vuông góc tự tính. Ảnh vẽ bằng bpmn-js (ve_bpmn.mjs, chạy trong Edge headless).

Chạy:  python sinh_bpmn.py        -> ../../bpmn/*.bpmn và ../../images_v2/Hinh B*.png
Cần:   npm install (trong thư mục này, lấy bpmn-js), Node, Edge.
"""
from __future__ import annotations

import subprocess
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "bpmn"
IMG = HERE.parents[1] / "images_v2"

COL, X0, POOL_HDR, LANE_HDR, POOL_GAP = 190, 120, 30, 30, 70
ROW0, ROW_GAP, LANE_H1 = 70, 120, 140
SIZE = {"start": (36, 36), "end": (36, 36), "task": (136, 84), "service": (136, 84), "user": (136, 84),
        "xor": (50, 50)}
TAG = {"start": "startEvent", "end": "endEvent", "task": "task", "service": "serviceTask", "user": "userTask",
       "xor": "exclusiveGateway"}
# Màu kiểu Bizagi như bản của nhóm khác cùng GVHD: bắt đầu xanh lá, kết thúc đỏ, cổng vàng, tác vụ xanh nhạt.
MAU = {"start": ("#62A716", "#E6FF97"), "end": ("#A20000", "#EEA9A9"), "xor": ("#A6A61E", "#FFFFCC"),
       "task": ("#1F6FAE", "#E8EEFF"), "service": ("#1F6FAE", "#E8EEFF"), "user": ("#1F6FAE", "#E8EEFF")}


class Bpmn:
    """Một hoặc nhiều pool xếp dọc; pool có nhiều làn thì chia làn. Đường giữa hai pool là luồng thông điệp (nét đứt),
    trong một pool là luồng tuần tự."""

    def __init__(self, key: str, pools: list[tuple[str, str, list[tuple[str, str]]]]):
        self.key, self.pools = key, pools
        self.pool_of = {lk: pk for pk, _, lanes in pools for lk, _ in lanes}
        self.lanes = [(lk, ln) for _, _, lanes in pools for lk, ln in lanes]
        self.nodes: dict[str, dict] = {}
        self.flows: list[dict] = []

    def n(self, key, kind, name, lane, col, row=0):
        self.nodes[key] = {"kind": kind, "name": name, "lane": lane, "col": col, "row": row}

    def f(self, a, b, name="", off=0, off_a=0, tren=False):
        """off/off_a: dời đoạn đứng ở nút đích/nguồn để hai đường cùng chạm một nút không chồng nhau.
        tren: đường quay ngược đi theo mép trên làn của nút nguồn (khi phía dưới đã có nút)."""
        self.flows.append({"a": a, "b": b, "name": name, "off": off, "off_a": off_a, "tren": tren})

    def _msg(self, fl):
        return self.pool_of[self.nodes[fl["a"]]["lane"]] != self.pool_of[self.nodes[fl["b"]]["lane"]]

    # ------------------------------------------------------------------ bố cục
    def _layout(self):
        y, self.lane_box, self.pool_box = 0, {}, {}
        for i, (pk, _, lanes) in enumerate(self.pools):
            if i:
                y += POOL_GAP
            y0 = y
            for lk, _ in lanes:
                rows = max([v["row"] for v in self.nodes.values() if v["lane"] == lk] or [0])
                h = LANE_H1 + ROW_GAP * rows
                self.lane_box[lk] = (y, h)
                y += h
            self.pool_box[pk] = (y0, y - y0)
        self.height = y
        self.width = X0 + COL * (max(v["col"] for v in self.nodes.values()) + 1) + 20
        for v in self.nodes.values():
            w, h = SIZE[v["kind"]]
            cx = X0 + COL * v["col"] + COL // 2
            cy = self.lane_box[v["lane"]][0] + ROW0 + ROW_GAP * v["row"]
            v.update(w=w, h=h, cx=cx, cy=cy, x=cx - w // 2, y=cy - h // 2)

    def _route(self, fl):
        a, b = self.nodes[fl["a"]], self.nodes[fl["b"]]
        if self._msg(fl):                                          # thông điệp: đi đứng, rẽ ở khe giữa hai pool
            down = b["cy"] > a["cy"]
            ya = a["cy"] + (a["h"] if down else -a["h"]) // 2
            yb = b["cy"] - (b["h"] if down else -b["h"]) // 2
            xa, xb = a["cx"] + fl["off_a"], b["cx"] + fl["off"]
            if xa == xb:
                return [(xa, ya), (xb, yb)]
            pa = self.pool_box[self.pool_of[a["lane"]]]
            gy = pa[0] + pa[1] + POOL_GAP // 2 if down else pa[0] - POOL_GAP // 2
            return [(xa, ya), (xa, gy), (xb, gy), (xb, yb)]
        if a["col"] == b["col"]:                                   # thẳng đứng
            down = b["cy"] > a["cy"]
            return [(a["cx"], a["cy"] + (a["h"] if down else -a["h"]) // 2),
                    (b["cx"], b["cy"] - (b["h"] if down else -b["h"]) // 2)]
        if b["col"] > a["col"]:
            sx, ex = a["cx"] + a["w"] // 2, b["cx"] - b["w"] // 2
            if a["cy"] == b["cy"]:
                return [(sx, a["cy"]), (ex, b["cy"])]
            if a["kind"] == "xor":                                 # nhánh của cổng: ra từ đỉnh dưới/trên rồi đi ngang
                down = b["cy"] > a["cy"]
                return [(a["cx"], a["cy"] + (a["h"] if down else -a["h"]) // 2), (a["cx"], b["cy"]), (ex, b["cy"])]
            mx = ex - 22 - fl["off"]                                # rẽ ngay trước nút đích
            return [(sx, a["cy"]), (mx, a["cy"]), (mx, b["cy"]), (ex, b["cy"])]
        # quay ngược: đi theo mép dưới (hoặc trên) làn của nút nguồn rồi vào nút đích từ trên hoặc dưới
        top, h = self.lane_box[a["lane"]]
        yb = top + 14 if fl["tren"] else top + h - 14
        sy = a["cy"] + (-a["h"] if fl["tren"] else a["h"]) // 2
        tx = b["cx"] + fl["off"]
        if b["cy"] > yb:
            ty = b["cy"] - b["h"] // 2
        elif b["cy"] < yb:
            ty = b["cy"] + b["h"] // 2
        else:
            ty = b["cy"]
        return [(a["cx"], sy), (a["cx"], yb), (tx, yb), (tx, ty)]

    # ------------------------------------------------------------------ XML
    def xml(self) -> str:
        self._layout()
        k = self.key
        out = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<bpmn:definitions xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL" '
               'xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI" xmlns:dc="http://www.omg.org/spec/DD/20100524/DC" '
               'xmlns:di="http://www.omg.org/spec/DD/20100524/DI" xmlns:bioc="http://bpmn.io/schema/bpmn/biocolor/1.0" '
               'xmlns:color="http://www.omg.org/spec/BPMN/non-normative/color/1.0" '
               'id="Defs_%s" targetNamespace="http://bpmn.io/schema/bpmn">' % k,
               f'<bpmn:collaboration id="Col_{k}">']
        for pk, pn, _ in self.pools:
            out.append(f'<bpmn:participant id="Pool_{k}_{pk}" name="{escape(pn)}" processRef="Process_{k}_{pk}"/>')
        for i, fl in enumerate(self.flows):
            if self._msg(fl):
                out.append(f'<bpmn:messageFlow id="F_{i}" name="{escape(fl["name"])}" sourceRef="{fl["a"]}" '
                           f'targetRef="{fl["b"]}"/>')
        out.append('</bpmn:collaboration>')
        for pk, _, lanes in self.pools:
            out.append(f'<bpmn:process id="Process_{k}_{pk}" isExecutable="false">')
            mine = {nk: v for nk, v in self.nodes.items() if self.pool_of[v["lane"]] == pk}
            if len(lanes) > 1:
                out.append(f'<bpmn:laneSet id="LS_{k}_{pk}">')
                for lk, ln in lanes:
                    out.append(f'<bpmn:lane id="Lane_{k}_{lk}" name="{escape(ln)}">')
                    out += [f"<bpmn:flowNodeRef>{nk}</bpmn:flowNodeRef>" for nk, v in mine.items() if v["lane"] == lk]
                    out.append("</bpmn:lane>")
                out.append("</bpmn:laneSet>")
            seq = [(i, fl) for i, fl in enumerate(self.flows) if not self._msg(fl)]
            for nk, v in mine.items():
                inc = "".join(f"<bpmn:incoming>F_{i}</bpmn:incoming>" for i, fl in seq if fl["b"] == nk)
                og = "".join(f"<bpmn:outgoing>F_{i}</bpmn:outgoing>" for i, fl in seq if fl["a"] == nk)
                out.append(f'<bpmn:{TAG[v["kind"]]} id="{nk}" name="{escape(v["name"])}">{inc}{og}</bpmn:{TAG[v["kind"]]}>')
            for i, fl in seq:
                if fl["a"] in mine:
                    out.append(f'<bpmn:sequenceFlow id="F_{i}" name="{escape(fl["name"])}" sourceRef="{fl["a"]}" '
                               f'targetRef="{fl["b"]}"/>')
            out.append("</bpmn:process>")
        out.append(f'<bpmndi:BPMNDiagram id="D_{k}"><bpmndi:BPMNPlane id="P_{k}" bpmnElement="Col_{k}">')
        for pk, _, lanes in self.pools:
            y, h = self.pool_box[pk]
            out.append(f'<bpmndi:BPMNShape id="Pool_{k}_{pk}_di" bpmnElement="Pool_{k}_{pk}" isHorizontal="true">'
                       f'<dc:Bounds x="0" y="{y}" width="{self.width}" height="{h}"/></bpmndi:BPMNShape>')
            if len(lanes) > 1:
                for lk, _ in lanes:
                    ly, lh = self.lane_box[lk]
                    out.append(f'<bpmndi:BPMNShape id="Lane_{k}_{lk}_di" bpmnElement="Lane_{k}_{lk}" isHorizontal="true">'
                               f'<dc:Bounds x="{POOL_HDR}" y="{ly}" width="{self.width - POOL_HDR}" height="{lh}"/>'
                               f'</bpmndi:BPMNShape>')
        for nk, v in self.nodes.items():
            lbl = ""
            if v["kind"] in ("start", "end"):                 # nhãn sự kiện nằm dưới hình
                lbl = (f'<bpmndi:BPMNLabel><dc:Bounds x="{v["cx"] - 60}" y="{v["y"] + v["h"] + 4}" width="120" '
                       f'height="28"/></bpmndi:BPMNLabel>')
            elif v["kind"] == "xor":                          # câu hỏi của cổng nằm trên hình, nhánh đi xuống không đè
                lbl = (f'<bpmndi:BPMNLabel><dc:Bounds x="{v["cx"] - 60}" y="{v["y"] - 24}" width="120" '
                       f'height="20"/></bpmndi:BPMNLabel>')
            net, nen = MAU[v["kind"]]
            out.append(f'<bpmndi:BPMNShape id="{nk}_di" bpmnElement="{nk}" bioc:stroke="{net}" bioc:fill="{nen}" '
                       f'color:border-color="{net}" color:background-color="{nen}"><dc:Bounds x="{v["x"]}" '
                       f'y="{v["y"]}" width="{v["w"]}" height="{v["h"]}"/>{lbl}</bpmndi:BPMNShape>')
        for i, fl in enumerate(self.flows):
            pts = self._route(fl)
            wp = "".join(f'<di:waypoint x="{x}" y="{y}"/>' for x, y in pts)
            lbl = ""
            if fl["name"]:
                # nhãn đặt cạnh đoạn đầu tiên đủ dài để hai nhánh ra từ cùng một cổng không đè chữ lên nhau
                nua = int(len(fl["name"]) * 3.6)      # bpmn-js canh giữa chữ trong khung nhãn rộng 150
                if len(pts) == 3:                     # nhánh cổng đi đứng rồi ngang: chữ trên đoạn ngang
                    (x1, y1), (x2, y2) = pts[1], pts[2]
                else:
                    (x1, y1), (x2, y2) = (pts[1], pts[2]) if len(pts) == 4 else (pts[0], pts[1])
                lx, ly = (x1 + 6 + nua - 75 + 2, (y1 + y2) // 2 - 9) if x1 == x2 else (min(x1, x2) + 8 + nua - 75, y1 - 22)
                lbl = f'<bpmndi:BPMNLabel><dc:Bounds x="{lx}" y="{ly}" width="150" height="18"/></bpmndi:BPMNLabel>'
            out.append(f'<bpmndi:BPMNEdge id="F_{i}_di" bpmnElement="F_{i}">{wp}{lbl}</bpmndi:BPMNEdge>')
        out.append("</bpmndi:BPMNPlane></bpmndi:BPMNDiagram></bpmn:definitions>")
        return "\n".join(out)


# ====================================================================== các quy trình
def su_co_as_is() -> Bpmn:
    p = Bpmn("AsIs", [("bql", "Xử lý sự cố hiện tại (AS-IS)",
                       [("cd", "Cư dân"), ("lt", "Lễ tân"), ("ktt", "Kỹ thuật trưởng"), ("ktv", "Kỹ thuật viên")])])
    p.n("s", "start", "Phát hiện sự cố", "cd", 0)
    p.n("goi", "task", "Gọi hotline, nhắn Zalo hoặc đến quầy", "cd", 1)
    p.n("ghi", "task", "Ghi sổ tiếp nhận hoặc Excel", "lt", 2)
    p.n("bao", "task", "Gọi điện báo kỹ thuật trưởng", "lt", 3)
    p.n("dg", "task", "Đánh giá mức độ theo kinh nghiệm", "ktt", 4)
    p.n("g", "xor", "Có thợ phù hợp đang rảnh?", "ktt", 5)
    p.n("giao", "task", "Gọi điện giao thợ", "ktt", 6)
    p.n("hen", "task", "Hẹn lại hoặc gọi nhà thầu ngoài", "ktt", 6, 1)
    p.n("sua", "task", "Đến căn hộ kiểm tra, sửa chữa", "ktv", 7)
    p.n("xong", "task", "Báo miệng hoặc nhắn tin đã xong", "ktv", 8)
    p.n("cn", "task", "Cập nhật sổ (không nghiệm thu, không báo cư dân)", "lt", 9)
    p.n("e", "end", "Kết thúc", "lt", 10)
    for a, b in [("s", "goi"), ("goi", "ghi"), ("ghi", "bao"), ("bao", "dg"), ("dg", "g"), ("hen", "giao"),
                 ("giao", "sua"), ("sua", "xong"), ("xong", "cn"), ("cn", "e")]:
        p.f(a, b)
    p.f("g", "giao", "Có")
    p.f("g", "hen", "Không")
    return p


def su_co_to_be() -> Bpmn:
    """Tác nhân và Hệ thống là hai pool; việc tác nhân làm trên hệ thống là luồng thông điệp giữa hai pool. Làn
    "Người dùng" là tác nhân cư dân, cùng tên với tác nhân ở use case, tuần tự và lớp NguoiDung."""
    p = Bpmn("ToBe", [("nd", "Tác nhân", [("cd", "Người dùng"), ("ql", "Quản lý BQL"), ("ktv", "Kỹ thuật viên")]),
                      ("ht", "Hệ thống", [("ht", "Hệ thống")])])
    p.n("s", "start", "Phát hiện sự cố", "cd", 0)
    p.n("gui", "user", "Gửi yêu cầu sự cố", "cd", 1)
    # Lưu ngay theo lựa chọn của người dùng, AI phân loại sau trong tác vụ nền (MaintenanceTriageWorker).
    p.n("luu", "service", "Lưu yêu cầu, áp luật nguy hiểm, tính hạn", "ht", 1)
    p.n("ai", "service", "Phân loại bằng AI (chạy nền)", "ht", 2)
    p.n("kt", "service", "Kiểm tra mô tả, mức nguy hiểm, thợ phù hợp", "ht", 3)
    p.n("g1", "xor", "Kết quả kiểm tra?", "ht", 4)
    p.n("hoi", "service", "Gửi câu hỏi làm rõ", "ht", 5, 1)
    p.n("bs", "user", "Trả lời câu hỏi làm rõ", "cd", 5)
    p.n("bq", "service", "Báo quản lý phân công", "ht", 6, 2)
    p.n("pc", "user", "Phân công hoặc điều người", "ql", 6)
    p.n("tg", "service", "Tự giao thợ, gửi thư giao việc", "ht", 7)
    p.n("xl", "user", "Xử lý tại hiện trường", "ktv", 7)
    p.n("kq", "user", "Ghi kết quả, ảnh nghiệm thu", "ktv", 8)
    p.n("thu", "service", "Cập nhật trạng thái, gửi thư kết quả", "ht", 9)
    p.n("ktr", "user", "Kiểm tra kết quả xử lý", "cd", 9)
    p.n("g2", "xor", "Đã khắc phục?", "cd", 10)
    p.n("xn", "user", "Xác nhận, đánh giá", "cd", 11)
    p.n("chua", "user", "Báo chưa khắc phục", "cd", 11, 1)
    p.n("e", "end", "Yêu cầu đóng", "cd", 12)
    for a, b in [("s", "gui"), ("gui", "luu"), ("luu", "ai"), ("ai", "kt"), ("kt", "g1"), ("hoi", "bs"),
                 ("bq", "pc"), ("tg", "xl"), ("pc", "xl"), ("xl", "kq"), ("ktr", "g2"), ("xn", "e"), ("chua", "xl")]:
        p.f(a, b)
    p.f("g1", "hoi", "mô tả mơ hồ")
    p.f("g1", "bq", "nguy hiểm / không có thợ")
    p.f("g1", "tg", "giao được thợ")
    p.f("bs", "ai", off_a=34, off=34)
    p.f("kq", "thu", off=-34)
    p.f("thu", "ktr", off_a=34, off=34)
    p.f("g2", "xn", "Có")
    p.f("g2", "chua", "Không")
    return p


def thu_phi() -> Bpmn:
    p = Bpmn("ThuPhi", [("nd", "Tác nhân", [("cd", "Người dùng"), ("ql", "Quản lý BQL")]),
                        ("ht", "Hệ thống", [("ht", "Hệ thống")])])
    p.n("s", "start", "Đến kỳ thu phí", "ql", 0)
    p.n("cs", "user", "Ghi chỉ số điện nước", "ql", 1)
    p.n("lap", "service", "Lập hoá đơn tháng", "ht", 1)
    p.n("nhac", "service", "Gửi thư báo phí", "ht", 2)
    p.n("xem", "user", "Xem hoá đơn, lấy mã VietQR", "cd", 2)
    p.n("ck", "task", "Chuyển khoản tại ngân hàng (ngoài hệ thống)", "cd", 3)
    p.n("gui", "user", "Gửi xác nhận chuyển khoản", "cd", 4)
    p.n("cho", "service", "Ghi thanh toán Chờ xác nhận", "ht", 4)
    p.n("dc", "user", "Đối chiếu sao kê", "ql", 5)
    p.n("g", "xor", "Khớp sao kê?", "ql", 6)
    p.n("tc", "user", "Từ chối, ghi lý do", "ql", 7)
    p.n("duyet", "user", "Duyệt thanh toán", "ql", 7, 1)
    p.n("cn", "service", "Cập nhật số đã trả, trạng thái hoá đơn", "ht", 7)
    p.n("g2", "xor", "Đã trả đủ?", "ht", 8)
    p.n("e", "end", "Hoá đơn đã thanh toán", "ht", 9)
    p.n("e2", "end", "Hoá đơn còn nợ", "ht", 9, 1)
    for a, b in [("s", "cs"), ("cs", "lap"), ("lap", "nhac"), ("nhac", "xem"), ("xem", "ck"), ("ck", "gui"),
                 ("gui", "cho"), ("dc", "g"), ("duyet", "cn"), ("cn", "g2")]:
        p.f(a, b)
    p.f("cho", "dc", off_a=34)
    p.f("g", "tc", "Không")
    p.f("g", "duyet", "Có")
    p.f("tc", "xem", off=-34, tren=True)
    p.f("g2", "e", "Đủ")
    p.f("g2", "e2", "Còn nợ")
    return p


QUY_TRINH = {"Hinh B1 BPMN xu ly su co AS-IS": su_co_as_is, "Hinh B2 BPMN xu ly su co TO-BE": su_co_to_be,
             "Hinh B3 BPMN thu phi thanh toan": thu_phi}


def main() -> None:
    OUT.mkdir(exist_ok=True)
    files = []
    for ten, fn in QUY_TRINH.items():
        p = fn()
        f = OUT / f"{p.key}.bpmn"
        f.write_text(p.xml(), encoding="utf8")
        files += [str(f), str(IMG / f"{ten}.png")]
    subprocess.run(["node", str(HERE / "ve_bpmn.mjs"), *files], check=True)


if __name__ == "__main__":
    main()
