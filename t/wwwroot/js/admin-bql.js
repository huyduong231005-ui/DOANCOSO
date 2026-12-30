// Ban quản lý: ngăn trượt chi tiết căn + lọc/tìm trên sơ đồ toà.
(function () {
    const body = document.body;
    const drawer = document.getElementById('admin-drawer');
    const content = drawer && drawer.querySelector('[data-drawer-content]');
    let lastTrigger = null, releaseTrap = null;

    // Khung xương giống bố cục ngăn trượt thật: tiêu đề, dải số liệu, danh sách người ở.
    const SKELETON =
        '<div class="skeleton" aria-busy="true" aria-label="Đang tải">' +
        '<div class="sk sk-title"></div><div class="sk sk-line short"></div>' +
        '<div class="sk-row"><div class="sk sk-block"></div><div class="sk sk-block"></div><div class="sk sk-block"></div></div>' +
        '<div class="sk sk-line"></div><div class="sk sk-line"></div><div class="sk sk-line short"></div>' +
        '<div class="sk sk-block"></div><div class="sk sk-block"></div></div>';

    async function openDrawer(url, trigger) {
        if (!drawer) { window.location.href = url; return; }
        document.querySelectorAll('.unit.selected').forEach(u => u.classList.remove('selected'));
        if (trigger) trigger.classList.add('selected');
        lastTrigger = trigger;
        content.innerHTML = SKELETON;
        body.classList.add('drawer-open');
        drawer.setAttribute('aria-hidden', 'false');
        if (!releaseTrap && window.appUi) releaseTrap = window.appUi.trapFocus(drawer);
        try {
            const res = await fetch(url, { headers: { 'X-Requested-With': 'fetch' } });
            if (!res.ok) throw new Error(res.status);
            content.innerHTML = await res.text();
            window.appUi?.playIn(content);
            const focusable = content.querySelector('[data-drawer-close], a, button');
            if (focusable) focusable.focus();
        } catch (e) {
            content.innerHTML =
                '<div class="empty-state"><span class="material-symbols-outlined">cloud_off</span>' +
                '<h3>Không tải được thông tin căn hộ</h3><p>Kiểm tra kết nối rồi thử lại.</p>' +
                '<button type="button" class="btn btn-outline" data-drawer-retry>Thử lại</button></div>';
            const retry = content.querySelector('[data-drawer-retry]');
            retry.addEventListener('click', () => openDrawer(url, trigger));
            retry.focus();
        }
    }

    function closeDrawer() {
        body.classList.remove('drawer-open');
        if (drawer) drawer.setAttribute('aria-hidden', 'true');
        if (releaseTrap) { releaseTrap(); releaseTrap = null; }
        document.querySelectorAll('.unit.selected').forEach(u => u.classList.remove('selected'));
        if (lastTrigger) lastTrigger.focus();
    }

    document.addEventListener('click', function (e) {
        const trigger = e.target.closest('[data-drawer-url]');
        if (trigger) {
            // Ctrl/Cmd-click mở trang chi tiết đầy đủ ở tab mới.
            if ((e.ctrlKey || e.metaKey) && trigger.dataset.href) { window.open(trigger.dataset.href, '_blank'); return; }
            e.preventDefault();
            openDrawer(trigger.dataset.drawerUrl, trigger);
            return;
        }
        if (e.target.closest('[data-drawer-close]')) closeDrawer();
    });
    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' && body.classList.contains('drawer-open')) closeDrawer();
    });

    // Sơ đồ toà: chip lọc theo tình trạng + ô tìm mã căn / tên cư dân.
    document.querySelectorAll('[data-plan]').forEach(function (plan) {
        const root = plan.closest('[data-plan-root]') || document;
        const chips = root.querySelectorAll('[data-plan-filter]');
        const search = root.querySelector('[data-plan-search]');
        const units = plan.querySelectorAll('.unit');
        let filter = '';

        function apply() {
            const q = (search && search.value || '').trim().toLowerCase();
            const active = !!filter || !!q;
            plan.classList.toggle('filtering', active);
            units.forEach(function (u) {
                const tags = (u.dataset.tags || '').split(' ');
                const okFilter = !filter || tags.includes(filter);
                const okSearch = !q || (u.dataset.search || '').includes(q);
                u.classList.toggle('match', okFilter && okSearch);
            });
        }

        chips.forEach(function (chip) {
            chip.setAttribute('aria-pressed', 'false');
            chip.addEventListener('click', function () {
                filter = filter === chip.dataset.planFilter ? '' : chip.dataset.planFilter;
                chips.forEach(c => {
                    const on = c.dataset.planFilter === filter && !!filter;
                    c.classList.toggle('active', on);
                    c.setAttribute('aria-pressed', String(on));
                });
                apply();
            });
        });
        if (search) search.addEventListener('input', apply);
    });

    // Thẻ thu gọn: nhớ mở/đóng theo loại trang (bỏ id cuối URL để mọi căn dùng chung một trạng thái).
    document.querySelectorAll('details.fold[data-fold]').forEach(function (d) {
        const key = 'fold:' + location.pathname.toLowerCase().replace(/\/\d+$/, '') + ':' + d.dataset.fold;
        try {
            const saved = localStorage.getItem(key);
            if (saved !== null) d.open = saved === '1';
        } catch (e) { /* trình duyệt chặn localStorage: giữ mặc định */ }
        d.addEventListener('toggle', function () {
            try { localStorage.setItem(key, d.open ? '1' : '0'); } catch (e) { /* bỏ qua */ }
        });
    });

    // Bảng ghi chỉ số: hiện tiêu thụ ngay khi nhập.
    document.querySelectorAll('[data-bulk-row]').forEach(function (row) {
        const input = row.querySelector('input[type="number"]');
        const out = row.querySelector('.consumption');
        const prev = parseFloat(row.dataset.prev || '0');
        if (!input || !out) return;
        function update() {
            if (input.value === '') { out.textContent = ''; out.classList.remove('bad'); return; }
            const used = parseFloat(input.value) - prev;
            out.textContent = isNaN(used) ? '' : used.toLocaleString('vi-VN');
            out.classList.toggle('bad', used < 0);
        }
        input.addEventListener('input', update);
        update();
    });

    // Thời hạn nhập bằng phút: ghi kèm số ngày, giờ cho dễ đọc.
    document.querySelectorAll('input[data-minutes]').forEach(function (input) {
        const show = () => {
            const m = +input.value, parts = [[Math.floor(m / 1440), 'ngày'], [Math.floor(m % 1440 / 60), 'giờ'], [m % 60, 'phút']];
            input.nextElementSibling.textContent = m < 60 ? '' : parts.filter(p => p[0] > 0).map(p => p.join(' ')).join(' ');
        };
        input.addEventListener('input', show);
        show();
    });

    // Nhập chỉ số một căn: chọn đủ căn, loại, kỳ thì điền chỉ số cũ theo kỳ trước.
    (function () {
        const form = document.querySelector('form[data-last-reading]');
        if (!form) return;
        const f = n => form.elements[n], hint = form.querySelector('[data-last-reading-hint]');
        let turn = 0;
        async function fill() {
            const mine = ++turn;
            hint.textContent = '';
            if (form.querySelector('#MeterReplaced').checked || !+f('ApartmentId').value || !+f('UtilityTypeId').value || !f('BillingMonth').value) return;
            const q = new URLSearchParams({ apartmentId: f('ApartmentId').value, utilityTypeId: f('UtilityTypeId').value, billingMonth: f('BillingMonth').value });
            const res = await fetch(form.dataset.lastReading + '?' + q).catch(() => null);
            if (!res || !res.ok || mine !== turn) return;
            const { value } = await res.json();
            if (value == null) { hint.textContent = 'Căn chưa có chỉ số kỳ trước, nhập số trên đồng hồ lúc bắt đầu.'; return; }
            f('PreviousReading').value = value;
            hint.textContent = 'Lấy từ chỉ số mới của kỳ trước.';
        }
        // Ô kỳ ẩn được cập nhật ở document nên nghe ở document, sau app.js.
        document.addEventListener('change', e => { if (e.target.matches('#ApartmentId, #UtilityTypeId, #reading-period')) fill(); });
    })();

    // Bảng ghi chỉ số mặc định chỉ hiện căn chưa ghi.
    document.querySelectorAll('[data-show-done]').forEach(function (box) {
        const sync = () => document.querySelectorAll('.bulk-table tr.done').forEach(r => { r.hidden = !box.checked; });
        box.addEventListener('change', sync);
        sync(); // trình duyệt có thể khôi phục ô đánh dấu khi bấm quay lại
    });

    // Danh sách hoá đơn: thanh thao tác hàng loạt chỉ hiện khi đã chọn ít nhất một hoá đơn.
    (function () {
        const bar = document.getElementById('bulkBar');
        if (!bar) return;
        const chkAll = document.getElementById('chkAll');
        const rows = Array.from(document.querySelectorAll('.chkRow'));
        const count = document.getElementById('bulkCount');
        if (!rows.length && chkAll) chkAll.disabled = true;
        function refresh() {
            const n = rows.filter(c => c.checked).length;
            bar.hidden = n === 0;
            count.textContent = n;
            if (chkAll) { chkAll.checked = n > 0 && n === rows.length; chkAll.indeterminate = n > 0 && n < rows.length; }
        }
        chkAll?.addEventListener('change', () => { rows.forEach(c => c.checked = chkAll.checked); refresh(); });
        rows.forEach(c => c.addEventListener('change', refresh));
        document.getElementById('bulkClear').addEventListener('click', () => { rows.forEach(c => c.checked = false); refresh(); });
        refresh();
    })();
})();
