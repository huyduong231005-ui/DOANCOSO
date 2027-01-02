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

COL, X0, POOL_HDR, LANE_HDR, POOL_GAP = 158, 66, 30, 30, 70
ROW0, ROW_GAP, LANE_H1 = 82, 132, 160
SIZE = {"start": (36, 36), "end": (36, 36), "task": (142, 98), "service": (142, 98), "user": (142, 98),
        "xor": (50, 50), "timer": (32, 32), "gio": (36, 36),
        "gio_bd": (36, 36), "tin": (32, 32)}
TAG = {"start": "startEvent", "end": "endEvent", "task": "task", "service": "serviceTask", "user": "userTask",
       "xor": "exclusiveGateway", "timer": "boundaryEvent",
       "gio": "intermediateCatchEvent", "gio_bd": "startEvent", "tin": "boundaryEvent"}
# Màu kiểu Bizagi như bản của nhóm khác cùng GVHD: bắt đầu xanh lá, kết thúc đỏ, cổng vàng, tác vụ xanh nhạt.
MAU = {"start": ("#62A716", "#E6FF97"), "end": ("#A20000", "#EEA9A9"), "xor": ("#A6A61E", "#FFFFCC"),
       "task": ("#1F6FAE", "#E8EEFF"), "service": ("#1F6FAE", "#E8EEFF"), "user": ("#1F6FAE", "#E8EEFF"), "timer": ("#A6A61E", "#FFFFFF"),
       "gio": ("#A6A61E", "#FFFFFF"), "gio_bd": ("#62A716", "#E6FF97"), "tin": ("#A6A61E", "#FFFFFF")}


class Bpmn:
    """Một hoặc nhiều pool xếp dọc; pool có nhiều làn thì chia làn. Đường giữa hai pool là luồng thông điệp (nét đứt),
    trong một pool là luồng tuần tự."""

    def __init__(self, key: str, pools: list[tuple[str, str, list[tuple[str, str]]]]):
        self.key, self.pools = key, pools
        self.pool_of = {lk: pk for pk, _, lanes in pools for lk, _ in lanes}
        self.lanes = [(lk, ln) for _, _, lanes in pools for lk, ln in lanes]
        self.nodes: dict[str, dict] = {}
        self.flows: list[dict] = []
        self.ghi_chu: list[dict] = []

    def n(self, key, kind, name, lane, col, row=0, nhan="tren"):
        """nhan: câu hỏi của cổng đặt "tren" hay "duoi" hình thoi, chọn phía không có đường đi ra."""
        self.nodes[key] = {"kind": kind, "name": name, "lane": lane, "col": col, "row": row, "nhan": nhan}

    def chu_thich(self, text, toi, col, rong=236, cao=74):
        """Chú thích chữ (textAnnotation) cùng làn, cùng hàng với nút toi, đặt ở cột col, nối bằng nét chấm."""
        self.ghi_chu.append({"text": text, "toi": toi, "col": col, "w": rong, "h": cao})

    def hen_gio(self, key, name, host, dx=0, nhan="tren"):
        """Sự kiện hẹn giờ gắn trên cạnh dưới của một công việc."""
        h = self.nodes[host]
        self.nodes[key] = {"kind": "timer", "name": name, "lane": h["lane"], "col": h["col"], "row": h["row"],
                           "host": host, "dx": dx, "nhan": nhan}

    def bao_tin(self, key, name, host, dx=0, nhan="tren"):
        """Sự kiện tín hiệu ngắt, gắn trên cạnh dưới của một công việc (BPMN chỉ dùng thông điệp giữa hai pool)."""
        self.hen_gio(key, name, host, dx, nhan)
        self.nodes[key]["kind"] = "tin"

    def f(self, a, b, name="", off=0, off_a=0, tren=False, qua=None, trai=False):
        """off/off_a: dời đoạn đứng ở nút đích/nguồn để hai đường cùng chạm một nút không chồng nhau.
        tren: đường quay ngược đi theo mép trên làn của nút nguồn (khi phía dưới đã có nút).
        qua: đường tự vạch (cạnh ra, các bước, cạnh vào); mỗi bước là ("x", cột, lệch) hoặc ("y", làn, lệch), lệch âm
        ở "y" tính từ mép dưới làn. off dời điểm vào trên cạnh trên/dưới của nút đích."""
        self.flows.append({"a": a, "b": b, "name": name, "off": off, "off_a": off_a, "tren": tren, "qua": qua, "trai": trai})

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
        for v in self.nodes.values():
            if v["kind"] in ("timer", "tin"):
                h = self.nodes[v["host"]]
                cx, cy = h["cx"] + v["dx"], h["cy"] + h["h"] // 2
                v.update(cx=cx, cy=cy, x=cx - v["w"] // 2, y=cy - v["h"] // 2)

    @staticmethod
    def _canh(v, canh, off=0):
        return {"L": (v["cx"] - v["w"] // 2, v["cy"]), "R": (v["cx"] + v["w"] // 2, v["cy"]),
                "T": (v["cx"] + off, v["cy"] - v["h"] // 2), "B": (v["cx"] + off, v["cy"] + v["h"] // 2)}[canh]

    def _route(self, fl):
        a, b = self.nodes[fl["a"]], self.nodes[fl["b"]]
        if fl["qua"]:
            ra, buoc, vao = fl["qua"]
            pts, dich = [self._canh(a, ra, fl["off_a"])], self._canh(b, vao, fl["off"])
            for truc, cho, lech in buoc:
                x, y = pts[-1]
                if truc == "x":
                    pts.append((X0 + COL * cho + COL // 2 + lech, y))
                else:
                    top, h = self.lane_box[cho]
                    pts.append((x, top + lech if lech > 0 else top + h + lech))
            x, y = pts[-1]
            if x != dich[0] and y != dich[1]:
                pts.append((x, dich[1]) if vao in "LR" else (dich[0], y))
            return pts + [dich]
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
            mx = max(ex - 22, (sx + ex) // 2) - fl["off"]            # rẽ ngay trước nút đích, giữa khe nếu khe hẹp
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
                host = f' attachedToRef="{v["host"]}"' if v["kind"] in ("timer", "tin") else ""
                gio = (f'<bpmn:timerEventDefinition id="{nk}_def"/>' if v["kind"] in ("timer", "gio", "gio_bd") else
                       f'<bpmn:signalEventDefinition id="{nk}_def"/>' if v["kind"] == "tin" else "")
                out.append(f'<bpmn:{TAG[v["kind"]]} id="{nk}" name="{escape(v["name"])}"{host}>{inc}{og}{gio}'
                           f'</bpmn:{TAG[v["kind"]]}>')
            for i, fl in seq:
                if fl["a"] in mine:
                    out.append(f'<bpmn:sequenceFlow id="F_{i}" name="{escape(fl["name"])}" sourceRef="{fl["a"]}" '
                               f'targetRef="{fl["b"]}"/>')
            for i, g in enumerate(self.ghi_chu):
                if g["toi"] in mine:
                    out.append(f'<bpmn:textAnnotation id="TA_{i}"><bpmn:text>{escape(g["text"])}</bpmn:text></bpmn:textAnnotation>'
                               f'<bpmn:association id="AS_{i}" sourceRef="{g["toi"]}" targetRef="TA_{i}"/>')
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
            if v["kind"] in ("start", "end", "gio_bd"):                 # nhãn sự kiện nằm dưới hình
                ly = v["y"] - 28 if v["nhan"] == "tren_sk" else v["y"] + v["h"] + 4
                lbl = (f'<bpmndi:BPMNLabel><dc:Bounds x="{v["cx"] - 74}" y="{ly}" width="148" '
                       f'height="48"/></bpmndi:BPMNLabel>')
            elif v["kind"] == "xor":                          # câu hỏi của cổng nằm trên hình, nhánh đi xuống không đè
                cao = 24 if len(v["name"]) <= 17 else 46
                ly = v["y"] + v["h"] + 4 if v["nhan"] == "duoi" else v["y"] - 4 - cao
                lx, rong = v["cx"] - 74 + (24 if v["nhan"] == "tren_phai" else 0), 148
                if v["nhan"] == "phai":                    # trên, dưới, trái đều có đường: câu hỏi nằm bên phải
                    lx, ly, rong = v["cx"] + 27, v["cy"] - 23, 104
                lbl = (f'<bpmndi:BPMNLabel><dc:Bounds x="{lx}" y="{ly}" width="{rong}" '
                       f'height="{cao}"/></bpmndi:BPMNLabel>')
            elif v["kind"] == "gio":                          # hẹn giờ giữa luồng: nhãn nằm trên, phía dưới có đường vào
                lbl = (f'<bpmndi:BPMNLabel><dc:Bounds x="{v["cx"] - 80}" y="{v["y"] - 27}" width="160" '
                       f'height="24"/></bpmndi:BPMNLabel>')
            elif v["kind"] == "tin":              # chữ bên phải đường đi ra, tránh đường đi vào công việc
                lbl = (f'<bpmndi:BPMNLabel><dc:Bounds x="{v["cx"] + 6}" y="{v["cy"] + 15}" width="124" '
                       f'height="24"/></bpmndi:BPMNLabel>')
            elif v["kind"] == "timer" and v["nhan"] == "trai":
                lbl = (f'<bpmndi:BPMNLabel><dc:Bounds x="{v["x"] - 80}" y="{v["cy"] + 10}" width="84" '
                       f'height="24"/></bpmndi:BPMNLabel>')
            elif v["kind"] == "timer":
                lbl = (f'<bpmndi:BPMNLabel><dc:Bounds x="{v["cx"] - 3}" y="{v["cy"] + ROW_GAP + 3}" width="104" '
                       f'height="24"/></bpmndi:BPMNLabel>')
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
                nua = int(len(fl["name"]) * 4.8)      # bpmn-js canh giữa chữ trong khung nhãn rộng 150
                if fl["qua"]:                         # đường tự vạch: chữ cạnh đoạn ra khỏi cổng
                    (x1, y1), (x2, y2) = pts[0], pts[1]
                elif len(pts) == 3:                   # nhánh cổng đi đứng rồi ngang: chữ trên đoạn ngang
                    (x1, y1), (x2, y2) = pts[1], pts[2]
                else:
                    (x1, y1), (x2, y2) = (pts[1], pts[2]) if len(pts) == 4 else (pts[0], pts[1])
                lx, ly = (x1 + 6 + nua - 75 + 2, (y1 + y2) // 2 - 11) if x1 == x2 else (min(x1, x2) + 8 + nua - 75, y1 - 26)
                if fl["trai"]:                        # bên phải có đường khác: chữ sang trái đường đứng
                    lx = x1 - 10 - nua - 75
                lbl = f'<bpmndi:BPMNLabel><dc:Bounds x="{lx}" y="{ly}" width="150" height="23"/></bpmndi:BPMNLabel>'
            out.append(f'<bpmndi:BPMNEdge id="F_{i}_di" bpmnElement="F_{i}">{wp}{lbl}</bpmndi:BPMNEdge>')
        for i, g in enumerate(self.ghi_chu):
            v = self.nodes[g["toi"]]
            x, y = X0 + COL * g["col"] + 8, v["cy"] - g["h"] // 2
            out.append(f'<bpmndi:BPMNShape id="TA_{i}_di" bpmnElement="TA_{i}"><dc:Bounds x="{x}" y="{y}" width="{g["w"]}" '
                       f'height="{g["h"]}"/></bpmndi:BPMNShape><bpmndi:BPMNEdge id="AS_{i}_di" bpmnElement="AS_{i}">'
                       f'<di:waypoint x="{v["cx"] + v["w"] // 2}" y="{v["cy"]}"/><di:waypoint x="{x}" y="{v["cy"]}"/></bpmndi:BPMNEdge>')
        out.append("</bpmndi:BPMNPlane></bpmndi:BPMNDiagram></bpmn:definitions>")
        return "\n".join(out)


# ====================================================================== các quy trình
def su_co_as_is() -> Bpmn:
    """Theo mục 1.2.3. Không có thợ rảnh thì hoặc hẹn lại rồi chọn thợ lần nữa, hoặc thuê nhà thầu ngoài và xong việc ở đó."""
    p = Bpmn("AsIs", [("bql", "Xử lý sự cố hiện tại (AS-IS)",
                       [("cd", "Cư dân"), ("lt", "Lễ tân"), ("ktt", "Kỹ thuật trưởng"), ("ktv", "Kỹ thuật viên")])])
    p.n("s", "start", "Phát hiện sự cố", "cd", 0)
    p.n("goi", "task", "Gọi hotline, nhắn Zalo hoặc đến quầy", "cd", 1)
    p.n("ghi", "task", "Ghi sổ tiếp nhận hoặc Excel", "lt", 1)
    p.n("bao", "task", "Gọi điện báo kỹ thuật trưởng", "lt", 2)
    p.n("hen", "task", "Hẹn lại cư dân", "ktt", 3)
    p.n("dg", "task", "Đánh giá mức độ, chọn thợ theo kinh nghiệm", "ktt", 2, 1)
    p.n("g", "xor", "Có thợ phù hợp đang rảnh?", "ktt", 3, 1, nhan="tren")
    p.n("g5", "xor", "Hẹn lại được?", "ktt", 4, 1, nhan="duoi")
    p.n("nt", "task", "Thuê nhà thầu ngoài xử lý", "ktt", 5, 1)
    p.n("giao", "task", "Gọi điện giao thợ", "ktt", 3, 2)
    p.n("sua", "task", "Đến căn hộ kiểm tra, sửa chữa", "ktv", 3)
    p.n("xong", "task", "Báo miệng hoặc nhắn tin đã xong", "ktv", 6)
    p.n("cn", "task", "Cập nhật sổ tiếp nhận", "lt", 6)
    p.n("e", "end", "Kết thúc", "lt", 7)
    # Báo cáo cuối tháng là luồng riêng, khởi động theo lịch.
    p.n("ct", "gio_bd", "Cuối tháng", "lt", 3)
    p.n("bc", "task", "Tổng hợp báo cáo sự cố từ sổ", "lt", 4)
    p.n("e3", "end", "Đã báo cáo", "lt", 5)
    for a, b in [("s", "goi"), ("goi", "ghi"), ("ghi", "bao"), ("dg", "g"), ("giao", "sua"), ("sua", "xong"), ("xong", "cn"),
                 ("cn", "e"), ("ct", "bc"), ("bc", "e3")]:
        p.f(a, b, off=24 if a == "xong" else 0, qua=("T", [], "B") if a == "xong" else None)
    p.f("bao", "dg")
    p.f("g", "giao", "Có")
    p.f("g", "g5", "Không")
    p.f("g5", "nt", "Không")
    p.f("g5", "hen", "Có", qua=("T", [("y", "ktt", ROW0)], "R"))
    p.f("hen", "dg", off=40, qua=("L", [("x", 2, 40)], "T"))
    p.f("nt", "cn", off=-24, qua=("R", [("x", 6, -24)], "B"))
    return p


def su_co_to_be() -> Bpmn:
    """Một pool chia làn theo vai trò như AS-IS để so được từng bước; hệ thống là một làn. Mọi bước nối liền bằng
    luồng tuần tự. Huỷ và tạm dừng là chuyển trạng thái của yêu cầu, vẽ ở sơ đồ trạng thái."""
    p = Bpmn("ToBe", [("bql", "Xử lý sự cố đề xuất (TO-BE)",
                       [("cd", "Người dùng"), ("ht", "Hệ thống"), ("ql", "Quản lý BQL"), ("ktv", "Kỹ thuật viên")])])
    p.n("s", "start", "Phát hiện sự cố", "cd", 0)
    p.n("gui", "user", "Gửi yêu cầu sự cố", "cd", 1)
    # Lưu ngay theo lựa chọn của người dùng; luật nâng mọi ca nguy hiểm lên Khẩn cấp; Khẩn cấp không chờ AI (MaintenanceTriageWorker).
    p.n("luu", "service", "Lưu, áp luật nguy hiểm", "ht", 1)
    p.n("g0", "xor", "Mức Khẩn cấp?", "ht", 2)
    p.n("ai", "service", "Phân loại bằng AI", "ht", 3)
    p.n("g1", "xor", "Mô tả đủ rõ?", "ht", 4, nhan="duoi")
    p.n("bs", "user", "Trả lời câu hỏi làm rõ", "cd", 4)
    p.chu_thich("Câu hỏi được gửi thư cho cả người dùng và quản lý", "bs", 5)
    # Người dùng chưa trả lời thì quản lý, đã nhận câu hỏi, vẫn phân công hoặc từ chối được.
    p.bao_tin("qlx", "Quản lý xử lý trước", "bs", dx=48)
    p.n("tim", "service", "Tìm thợ đúng chuyên môn", "ht", 5)
    p.n("g2", "xor", "Giao được thợ?", "ht", 6, nhan="tren_phai")
    p.n("tg", "service", "Giao thợ, gửi thư giao việc", "ht", 7)
    p.n("xet", "user", "Xem xét yêu cầu", "ql", 6)
    p.n("g3", "xor", "Tiếp nhận?", "ql", 6, 1, nhan="duoi")
    p.n("pc", "user", "Phân công người xử lý", "ql", 7, 1)
    p.n("tc", "user", "Từ chối, ghi lý do", "ql", 5, 1)
    p.n("e2", "end", "Yêu cầu bị từ chối", "ql", 4, 1)
    p.n("xl", "user", "Xử lý tại hiện trường", "ktv", 8)
    p.n("kq", "user", "Ghi kết quả, ảnh nghiệm thu", "ktv", 9)
    p.n("thu", "service", "Gửi thư báo kết quả", "ht", 9, 1)
    p.n("ktr", "user", "Kiểm tra kết quả xử lý", "cd", 9)
    p.hen_gio("t3", "Quá 3 ngày", "ktr", dx=44)
    p.n("g4", "xor", "Đã khắc phục?", "cd", 10)
    p.n("xn", "user", "Xác nhận, đánh giá", "cd", 10, 1)
    p.n("chua", "user", "Báo chưa khắc phục", "cd", 11)
    p.n("dong", "service", "Đóng yêu cầu", "ht", 10)
    # Hỏng hóc trong căn: quản lý lập hoá đơn phí sửa chữa, thu theo Hình 1.4 (MaintenanceController.Charge).
    p.n("g6", "xor", "Thu phí sửa chữa?", "ql", 10, nhan="phai")
    p.n("phi", "user", "Lập hoá đơn phí sửa chữa", "ql", 10, 1)
    p.n("e", "end", "Kết thúc", "ql", 9.38, 0, nhan="tren_sk")
    for a, b in [("s", "gui"), ("gui", "luu"), ("luu", "g0"), ("ai", "g1"), ("tim", "g2"), ("xet", "g3"), ("tc", "e2"),
                 ("xl", "kq"), ("kq", "thu"), ("thu", "ktr"), ("ktr", "g4"), ("xn", "dong"), ("dong", "g6")]:
        p.f(a, b, qua=("L", [], "R") if a == "tc" else None)
    p.f("pc", "xl", qua=("R", [("x", 8, -40)], "T"), off=-40)
    p.f("g0", "ai", "Không")
    p.f("g0", "tim", "Có", qua=("B", [("y", "ht", ROW0 + ROW_GAP)], "B"))
    p.f("g1", "tim", "Có")
    p.f("g1", "bs", "Không", trai=True)
    p.f("bs", "luu", off=40, qua=("L", [("x", 2, -COL // 2 - 2), ("y", "cd", -20)], "T"))
    p.f("g2", "tg", "Có")
    p.f("g2", "xet", "Không")
    p.f("qlx", "xet", off=-46, qua=("B", [("y", "cd", -14), ("x", 6, -46)], "T"))
    p.f("g3", "pc", "Có")
    p.f("g3", "tc", "Không", qua=("L", [], "R"))
    p.f("tg", "xl", qua=("R", [("x", 8, 0)], "T"))
    p.f("g4", "xn", "Có")
    p.f("g4", "chua", "Không")
    p.f("t3", "dong", qua=("B", [], "L"))
    p.f("chua", "xl", qua=("B", [("y", "ktv", -12)], "B"))
    p.f("g6", "phi", "Có")
    p.f("g6", "e", "Không", qua=("L", [], "R"))
    p.f("phi", "e", qua=("L", [], "B"))
    return p


def thu_phi() -> Bpmn:
    """Hoá đơn tháng do tác vụ nền lập vào ngày lập phí của toà (InvoiceGenerationService). Quá hạn và phí trễ là một luồng
    riêng của tác vụ hằng ngày: quá hạn thì đổi trạng thái ngay, phí trễ chỉ cộng sau số ngày ân hạn và chỉ một lần (BR-TP-04).
    Hoá đơn phí sửa chữa, phát sinh do quản lý lập cũng đi vào bước xem hoá đơn."""
    p = Bpmn("ThuPhi", [("bql", "Thu phí và thanh toán", [("cd", "Người dùng"), ("ht", "Hệ thống"),
                                                           ("ql", "Quản lý BQL"), ("ht2", "Tác vụ nền")])])
    p.n("s", "gio_bd", "Đến kỳ ghi chỉ số", "ql", 0)
    p.n("cs", "user", "Ghi chỉ số điện nước", "ql", 1)
    p.n("lich", "gio", "Đến ngày lập phí", "ht", 1)
    p.n("lap", "service", "Lập hoá đơn tháng", "ht", 2)
    p.n("s2", "start", "Hoá đơn phát sinh do quản lý lập", "cd", 1)
    p.n("xem", "user", "Xem hoá đơn, lấy mã VietQR", "cd", 2)
    p.n("cach", "xor", "Chuyển khoản?", "cd", 3)
    p.n("ck", "task", "Chuyển khoản tại ngân hàng", "cd", 4)
    p.n("gui", "user", "Gửi xác nhận chuyển khoản", "cd", 5)
    p.n("tt", "user", "Thu tại BQL, ghi nhận", "ql", 3)
    p.n("cho", "service", "Ghi thanh toán Chờ xác nhận", "ht", 5)
    p.n("dc", "user", "Đối chiếu sao kê", "ql", 5)
    p.n("g", "xor", "Khớp sao kê?", "ql", 6)
    p.n("tc", "user", "Từ chối, ghi lý do", "ql", 6, 1)
    p.n("duyet", "user", "Duyệt thanh toán", "ql", 7)
    p.n("cn", "service", "Cập nhật số đã thu của hoá đơn", "ht", 7)
    p.n("g2", "xor", "Đã trả đủ?", "ht", 8, nhan="duoi")
    p.n("e", "end", "Hoá đơn đã thanh toán", "ht", 9)
    # Tác vụ hằng ngày, chạy độc lập với từng hoá đơn.
    p.n("ngay", "gio_bd", "Mỗi ngày", "ht2", 1)
    p.n("qh", "service", "Chuyển hoá đơn quá hạn sang Quá hạn", "ht2", 2)
    p.n("phi", "service", "Cộng phí trễ một lần khi hết ngày ân hạn", "ht2", 3)
    p.n("e4", "end", "Đã cập nhật công nợ", "ht2", 4)
    for a, b in [("s", "cs"), ("lich", "lap"), ("lap", "xem"), ("s2", "xem"), ("xem", "cach"), ("ck", "gui"), ("gui", "cho"),
                 ("cho", "dc"), ("dc", "g"), ("duyet", "cn"), ("cn", "g2"), ("ngay", "qh"), ("qh", "phi"), ("phi", "e4")]:
        p.f(a, b)
    p.f("cs", "lich")
    p.f("cach", "ck", "Có")
    p.f("cach", "tt", "Không")
    p.f("tt", "cn", off=-40, qua=("R", [("x", 3, COL // 2), ("y", "ht", -14)], "B"))
    p.f("g", "duyet", "Có")
    p.f("g", "tc", "Không")
    p.f("tc", "xem", off=44, qua=("L", [("x", 2, COL // 2), ("y", "cd", -14)], "B"))
    p.f("g2", "e", "Có")
    p.f("g2", "xem", "Không", qua=("T", [("y", "cd", 14)], "T"))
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
