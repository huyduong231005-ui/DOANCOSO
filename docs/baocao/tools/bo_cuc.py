"""Gỡ thụt lề chồng nhau (08/12/2026).

Kiểu "Gach dau dong" kế thừa "Noi dung" (thụt dòng đầu 1 cm) và tự đặt thụt treo; đoạn tài liệu tham khảo
cũng đặt thụt treo trực tiếp trên kiểu "Noi dung". Word lấy thụt treo nên bản PDF đúng, nhưng WPS và một số
trình xem lấy thụt dòng đầu, nên gạch đầu dòng và dòng thứ hai lệch nhau. Sửa: kiểu/đoạn có thụt treo không
còn kế thừa thụt dòng đầu ở bất cứ cấp nào.
"""
import copy

from docx.oxml.ns import qn

W_IND, W_PPR, W_BASED = qn("w:ind"), qn("w:pPr"), qn("w:basedOn")
SAU_IND = {"contextualSpacing", "mirrorIndents", "suppressOverlap", "jc", "textDirection", "textAlignment",
           "textboxTightWrap", "outlineLvl", "divId", "cnfStyle", "rPr", "sectPr", "pPrChange"}


def _chuoi(st):
    while st is not None:
        yield st
        st = st.base_style


def _ind(el):
    ppr = el.find(W_PPR)
    return None if ppr is None else ppr.find(W_IND)


def _co(st, thuoc_tinh):
    return any(i is not None and i.get(qn("w:" + thuoc_tinh)) is not None for i in (_ind(s.element) for s in _chuoi(st)))


def _phang(st, normal_id):
    """Chép pPr/rPr của các kiểu cha vào st (con đè cha), bỏ firstLine, rồi cho st dựa thẳng vào Normal."""
    chuoi = list(_chuoi(st))[::-1]            # cha trước, con sau
    ppr, rpr = None, None
    for s in chuoi:
        p, r = s.element.find(W_PPR), s.element.find(qn("w:rPr"))
        if p is not None:
            if ppr is None:
                ppr = copy.deepcopy(p)
            else:
                for c in p:
                    cu = ppr.find(c.tag)
                    if cu is None:
                        ppr.append(copy.deepcopy(c))
                    elif c.tag == W_IND:      # thụt lề của con thay hẳn của cha
                        ppr.replace(cu, copy.deepcopy(c))
                    else:
                        for k, v in c.attrib.items():
                            cu.set(k, v)
        if r is not None and rpr is None:
            rpr = copy.deepcopy(r)
    ind = ppr.find(W_IND)
    if ind is not None:
        ind.attrib.pop(qn("w:firstLine"), None)
    el = st.element
    for tag in (W_PPR, qn("w:rPr")):
        cu = el.find(tag)
        if cu is not None:
            el.remove(cu)
    el.append(ppr)
    if rpr is not None:
        el.append(rpr)
    based = el.find(W_BASED)
    if based is None:
        based = el.makeelement(W_BASED, {})
        el.find(qn("w:name")).addnext(based)
    based.set(qn("w:val"), normal_id)


def sua_thut(doc):
    """Trả về (số kiểu đã làm phẳng, số đoạn chuyển sang kiểu treo)."""
    normal_id = doc.styles["Normal"].style_id
    kieu = [s for s in doc.styles if s.type == 1 and s.base_style is not None
            and _co(s, "hanging") and _co(s, "firstLine")]
    for s in kieu:
        _phang(s, normal_id)
    treo, so_doan = {}, 0
    for p in doc.paragraphs:     # ghi thẳng thụt treo lên đoạn: trình xem nào cũng đọc định dạng trực tiếp
        ind_kieu = _ind(p.style.element)
        if ind_kieu is not None and ind_kieu.get(qn("w:hanging")) is not None and _ind(p._p) is None:
            ppr = p._p.get_or_add_pPr()
            sau = next((c for c in ppr if c.tag.split("}")[1] in SAU_IND), None)   # giữ đúng thứ tự phần tử
            (sau.addprevious if sau is not None else ppr.append)(copy.deepcopy(ind_kieu))
    for p in doc.paragraphs:
        i = p._p.pPr.find(W_IND) if p._p.pPr is not None else None
        if i is None or i.get(qn("w:hanging")) is None or not _co(p.style, "firstLine"):
            continue
        ten = p.style.name + " treo"
        if ten not in treo:
            moi = copy.deepcopy(p.style.element)
            moi.set(qn("w:styleId"), p.style.style_id + "treo")
            moi.find(qn("w:name")).set(qn("w:val"), ten)
            doc.styles.element.append(moi)
            treo[ten] = doc.styles[ten]
            _phang(treo[ten], normal_id)
            ppr = treo[ten].element.find(W_PPR)
            if ppr.find(W_IND) is not None:      # thụt lề lấy từ đoạn (left, hanging)
                ppr.remove(ppr.find(W_IND))
        p.style = treo[ten]
        so_doan += 1
    return len(kieu), so_doan


def con_chong(doc):
    """Các kiểu/đoạn còn thụt treo cùng thụt dòng đầu (phải rỗng)."""
    loi = [s.name for s in doc.styles if s.type == 1 and _co(s, "hanging") and _co(s, "firstLine")]
    for p in doc.paragraphs:
        i = p._p.pPr.find(W_IND) if p._p.pPr is not None else None
        if i is not None and i.get(qn("w:hanging")) is not None and _co(p.style, "firstLine"):
            loi.append(p.text[:40])
    return loi


if __name__ == "__main__":
    import sys

    import docx
    d = docx.Document(sys.argv[1] if len(sys.argv) > 1 else r"C:/Users/ACER/Downloads/BaoCao_DACN.docx")
    print("còn chồng:", con_chong(d) or "không")
