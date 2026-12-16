// Bảng dòng hoá đơn (tạo hoá đơn phát sinh, sửa dòng): thêm/xoá dòng, điền đơn giá theo bảng giá, cộng tổng.
(function () {
    'use strict';
    const table = document.querySelector('[data-lines-table]');
    if (!table) return;
    const tbody = table.querySelector('tbody');
    const totalEl = document.querySelector('[data-lines-total]');
    const tpl = document.getElementById('svcTpl');
    const fmt = n => n.toLocaleString('vi-VN');

    function recompute() {
        let total = 0;
        tbody.querySelectorAll('.line-row').forEach(row => {
            const q = parseFloat(row.querySelector('.qty').value) || 0;
            const p = parseFloat(row.querySelector('.price').value) || 0;
            const lt = Math.round(q * p);
            row.querySelector('.lineTotal').textContent = fmt(lt);
            total += lt;
        });
        if (totalEl) totalEl.textContent = fmt(total);
        const empty = document.querySelector('[data-lines-empty]');
        if (empty) empty.hidden = tbody.querySelectorAll('.line-row').length > 0;
    }
    function reindex() {
        tbody.querySelectorAll('.line-row').forEach((row, idx) => {
            row.querySelectorAll('input,select').forEach(inp => { inp.name = inp.name.replace(/Lines\[\d+\]/, 'Lines[' + idx + ']'); });
        });
    }
    function bindRow(row) {
        row.querySelectorAll('input').forEach(i => i.addEventListener('input', recompute));
        // Chọn loại dịch vụ thì điền sẵn đơn giá của bảng giá (vẫn sửa được).
        row.querySelector('.svc').addEventListener('change', e => {
            const rate = e.target.selectedOptions[0] && e.target.selectedOptions[0].dataset.rate;
            if (rate) row.querySelector('.price').value = Math.round(parseFloat(rate));
            recompute();
        });
        row.querySelector('.rm').addEventListener('click', () => {
            const next = row.nextElementSibling || row.previousElementSibling;
            row.remove(); reindex(); recompute();
            const focus = next && next.querySelector('select') || document.getElementById('addLineBtn');
            if (focus) focus.focus();
        });
    }
    tbody.querySelectorAll('.line-row').forEach(bindRow);

    const add = document.getElementById('addLineBtn');
    if (add && tpl) add.addEventListener('click', () => {
        const idx = tbody.querySelectorAll('.line-row').length;
        const tr = document.createElement('tr');
        tr.className = 'line-row';
        tr.innerHTML =
            '<td class="svc-cell"></td>' +
            '<td class="num"><input name="Lines[' + idx + '].Quantity" type="number" step="0.01" min="0" class="qty" value="1" aria-label="Số lượng" /></td>' +
            '<td class="num"><input name="Lines[' + idx + '].UnitPrice" type="number" step="1" min="0" class="price" value="0" aria-label="Đơn giá" /></td>' +
            '<td class="num lineTotal">0</td>' +
            '<td><button type="button" class="btn btn-ghost btn-sm btn-icon-only rm" aria-label="Xoá dòng" title="Xoá dòng"><span class="material-symbols-outlined" aria-hidden="true">delete</span></button></td>';
        const sel = tpl.content.firstElementChild.cloneNode(true);
        sel.name = 'Lines[' + idx + '].UtilityTypeId';
        tr.querySelector('.svc-cell').appendChild(sel);
        tbody.appendChild(tr);
        bindRow(tr);
        recompute();
        sel.focus();
    });
    recompute();
})();
