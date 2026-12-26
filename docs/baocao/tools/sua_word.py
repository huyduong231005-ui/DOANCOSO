"""Hàm sửa tại chỗ tệp Word cho bước 8: thay chữ trong run, thêm dòng bảng, đổi ảnh. Giữ nguyên định dạng của bản gốc."""
import re
from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image

EMU = 12700


def chu(el) -> str:
    return "".join(t.text or "" for t in el.iter(qn("w:t")))


def _ghi(t, s: str) -> None:
    t.text = s
    if s != s.strip():
        t.set(qn("xml:space"), "preserve")


def thay_doan(p, cu: str, moi: str, nhieu: bool = False) -> None:
    """Thay cu bằng moi trong một đoạn, chữ mới nằm ở run đầu tiên bị chạm tới. cu phải xuất hiện đúng một lần
    (nhieu=True: thay chỗ đầu tiên)."""
    ts = list(p.iter(qn("w:t")))
    toan = "".join(t.text or "" for t in ts)
    if toan.count(cu) != 1 and not (nhieu and cu in toan):
        raise ValueError(f"tìm thấy {toan.count(cu)} lần: {cu!r} trong {toan[:120]!r}")
    a = toan.index(cu)
    b, vt, dat = a + len(cu), 0, False
    for t in ts:
        s = t.text or ""
        x, y = max(a - vt, 0), min(b - vt, len(s))
        vt += len(s)
        if x < y:
            _ghi(t, s[:x] + ("" if dat else moi) + s[y:])
            dat = True


def dat_doan(p, moi: str) -> None:
    """Đặt toàn văn một đoạn, giữ dấu gạch đầu dòng nếu có."""
    ts = [t for t in p.iter(qn("w:t")) if (t.text or "") != "–"]
    _ghi(ts[0], moi)
    for t in ts[1:]:
        t.text = ""


class TaiLieu:
    """Mở tệp gốc và giữ chỉ số khối của bản gốc trong suốt lúc sửa."""

    def __init__(self, nguon: Path) -> None:
        self.doc = Document(str(nguon))
        self.body = self.doc.element.body
        self.b = list(self.body)

    # --- đoạn văn
    def P(self, i: int, cu: str, moi: str) -> None:
        thay_doan(self.b[i], cu, moi)

    def D(self, i: int, dau: str, moi: str) -> None:
        """Viết lại cả đoạn i; dau là phần đầu của câu cũ, để chắc đúng đoạn."""
        if not chu(self.b[i]).lstrip("–").startswith(dau):
            raise ValueError(f"khối {i}: {chu(self.b[i])[:80]!r} không bắt đầu bằng {dau!r}")
        dat_doan(self.b[i], moi)

    def them_doan(self, mau: int, sau, moi: str):
        """Chép kiểu của khối mau, đặt sau phần tử (hoặc chỉ số) sau."""
        p = deepcopy(self.b[mau])
        for x in list(p):
            if x.tag in (qn("w:bookmarkStart"), qn("w:bookmarkEnd")):
                p.remove(x)
        sect = p.find(qn("w:pPr") + "/" + qn("w:sectPr"))
        if sect is not None:
            sect.getparent().remove(sect)
        dat_doan(p, moi)
        (self.b[sau] if isinstance(sau, int) else sau).addnext(p)
        return p

    # --- bảng
    def dong(self, i):
        return (self.b[i] if isinstance(i, int) else i).findall(qn("w:tr"))

    def o(self, i, r: int, c: int):
        return self.dong(i)[r].findall(qn("w:tc"))[c]

    def C(self, i, r: int, c: int, cu: str, moi: str) -> None:
        """Thay một phần chữ trong ô."""
        ps = [p for p in self.o(i, r, c).iter(qn("w:p")) if cu in chu(p)]
        if len(ps) != 1:
            raise ValueError(f"bảng {i} ô {r},{c}: {len(ps)} đoạn chứa {cu!r}; ô: {chu(self.o(i, r, c))[:120]!r}")
        thay_doan(ps[0], cu, moi)

    def O(self, i, r: int, c: int, dau: str, moi: str) -> None:
        """Viết lại cả ô; dau là phần đầu chữ cũ."""
        tc = self.o(i, r, c)
        if not chu(tc).startswith(dau):
            raise ValueError(f"bảng {i} ô {r},{c}: {chu(tc)[:80]!r} không bắt đầu bằng {dau!r}")
        dat_o(tc, moi)

    def them_dong(self, i, sau: int, o_moi: list[str]):
        """Chép dòng sau, điền chữ mới, đặt ngay dưới nó."""
        goc = self.dong(i)[sau]
        tr = deepcopy(goc)
        tcs = tr.findall(qn("w:tc"))
        assert len(tcs) == len(o_moi), (len(tcs), o_moi)
        for tc, s in zip(tcs, o_moi):
            dat_o(tc, s)
        goc.addnext(tr)
        return tr

    def dat_bang(self, i, dong_moi: list[list[str]]) -> None:
        """Giữ dòng tiêu đề, thay toàn bộ thân bảng."""
        trs = self.dong(i)
        mau = trs[1]
        cuoi = trs[0]
        for r in dong_moi:
            tr = deepcopy(mau)
            tcs = tr.findall(qn("w:tc"))
            assert len(tcs) == len(r), r
            for tc, s in zip(tcs, r):
                dat_o(tc, s)
            cuoi.addnext(tr)
            cuoi = tr
        for tr in trs[1:]:
            tr.getparent().remove(tr)

    def rong_cot(self, i, rong: list[int]) -> None:
        tbl = self.b[i] if isinstance(i, int) else i
        luoi = tbl.find(qn("w:tblGrid"))
        for g in list(luoi):
            luoi.remove(g)
        for w in rong:
            g = OxmlElement("w:gridCol")
            g.set(qn("w:w"), str(w))
            luoi.append(g)
        for tr in tbl.findall(qn("w:tr")):
            for tc, w in zip(tr.findall(qn("w:tc")), rong, strict=True):
                tc.find(qn("w:tcPr") + "/" + qn("w:tcW")).set(qn("w:w"), str(w))

    def them_cot(self, i, truoc: int, o_moi: list[str], rong: list[int]) -> None:
        """Thêm một cột trước cột truoc (truoc = số cột thì thêm vào cuối)."""
        trs = self.dong(i)
        assert len(trs) == len(o_moi), (len(trs), len(o_moi))
        for tr, s in zip(trs, o_moi):
            tcs = tr.findall(qn("w:tc"))
            tc = deepcopy(tcs[min(truoc, len(tcs) - 1)])
            dat_o(tc, s)
            tcs[truoc].addprevious(tc) if truoc < len(tcs) else tcs[-1].addnext(tc)
        self.rong_cot(i, rong)

    # --- hình
    def hinh(self, i: int, anh: Path, rong_pt: float, cao_pt: float) -> tuple[float, float]:
        """Thay ảnh ở khối i, vừa khung rong × cao (pt), đúng tỉ lệ ảnh thật."""
        p = self.b[i]
        rid = next(p.iter(qn("a:blip"))).get(qn("r:embed"))
        self.doc.part.rels[rid].target_part._blob = anh.read_bytes()
        w, h = Image.open(anh).size
        k = min(rong_pt / w, cao_pt / h)
        cx, cy = int(w * k * EMU), int(h * k * EMU)
        cho = [next(p.iter(qn("wp:extent"))), next(p.iter(qn("pic:spPr"))).find(qn("a:xfrm") + "/" + qn("a:ext"))]
        for e in cho:
            e.set("cx", str(cx))
            e.set("cy", str(cy))
        return w * k, h * k


def dat_o(tc, moi: str) -> None:
    """Đặt chữ một ô; mỗi dòng là một đoạn cùng kiểu."""
    ps = tc.findall(qn("w:p"))
    p0 = ps[0]
    for p in ps[1:]:
        tc.remove(p)
    rs = p0.findall(qn("w:r"))
    if not rs:
        r = OxmlElement("w:r")
        p0.append(r)
        rs = [r]
    for r in rs[1:]:
        p0.remove(r)
    for x in list(rs[0]):
        if x.tag != qn("w:rPr"):
            rs[0].remove(x)
    t = OxmlElement("w:t")
    rs[0].append(t)
    cuoi = p0
    for k, s in enumerate(moi.split("\n")):
        p = p0 if k == 0 else deepcopy(p0)
        _ghi(next(p.iter(qn("w:t"))), s)
        if k:
            cuoi.addnext(p)
        cuoi = p


MA = re.compile(r"\b(?:BR-[A-Z]{2}|N?FR|YC-\d{6}|T[DT](?:-\d\d)?)-\d+|BR-[A-Z]{2}(?=-)")


def ma_khong_ngat(t: TaiLieu) -> None:
    """Thay dấu nối trong mã (BR-SC-01, YC-202611-0001) bằng dấu nối không ngắt dòng, trừ chú thích và mục lục."""
    for p in t.body.iter(qn("w:p")):
        kieu = p.find(qn("w:pPr") + "/" + qn("w:pStyle"))
        if kieu is not None and re.search(r"TOC|Chuthich|Heading|\d+$", kieu.get(qn("w:val")), re.I):
            continue
        for w in list(p.iter(qn("w:t"))):
            if not MA.search(w.text or ""):
                continue
            manh = MA.sub(lambda m: m[0].replace("-", "\0"), w.text).split("\0")
            _ghi(w, manh[0])
            truoc = w
            for s in manh[1:]:
                for x in (OxmlElement("w:noBreakHyphen"), OxmlElement("w:t")):
                    truoc.addnext(x)
                    truoc = x
                _ghi(truoc, s)


if __name__ == "__main__":
    d = Document()
    p = d.add_paragraph("ab")
    p.add_run("cd")
    p.add_run("ef")
    thay_doan(p._p, "bcde", "X")
    assert [r.text for r in p.runs] == ["aX", "", "f"], [r.text for r in p.runs]
    t = d.add_table(2, 2)
    dat_o(t.cell(1, 1)._tc, "một\nhai")
    assert [x.text for x in t.cell(1, 1).paragraphs] == ["một", "hai"]
    assert MA.sub(lambda m: m[0].replace("-", "_"), "a BR-SC-07, YC-202611-0001 AS-IS TT-43-05") == "a BR_SC_07, YC_202611_0001 AS-IS TT_43_05"
    print("sua_word: ổn")
