// Khung ứng dụng: thanh bên, mật độ bảng, menu người dùng,
// bảng lệnh Ctrl K, chip bộ lọc, cảnh báo rời trang khi chưa lưu.
(function () {
    'use strict';
    const root = document.documentElement;
    const store = {
        get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
        set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* trình duyệt chặn: chỉ không nhớ */ } }
    };
    const isDesktop = () => window.matchMedia('(min-width: 1024px)').matches;

    // Chuyển động đầu trang: bỏ hiệu ứng thu/mở ở lần vẽ đầu.
    requestAnimationFrame(() => requestAnimationFrame(() => root.classList.remove('sb-instant')));

    // ───────────── Bẫy focus dùng chung (ngăn kéo, ngăn trượt) ─────────────
    const FOCUSABLE = 'a[href], button:not([disabled]), input:not([disabled]):not([type="hidden"]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';
    function trapFocus(container) {
        function onKey(e) {
            if (e.key !== 'Tab') return;
            const items = Array.from(container.querySelectorAll(FOCUSABLE)).filter(el => el.offsetParent !== null);
            if (items.length === 0) return;
            const first = items[0], last = items[items.length - 1];
            if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
            else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
        }
        container.addEventListener('keydown', onKey);
        return () => container.removeEventListener('keydown', onKey);
    }
    // Khối vừa hiện vì người dùng bấm: chạy lại hiệu ứng .just-in / .just-swapped trong app-motion.css.
    function playIn(el, cls = 'just-in') {
        el.classList.remove(cls);
        void el.offsetWidth;
        el.classList.add(cls);
        el.addEventListener('animationend', () => el.classList.remove(cls), { once: true });
    }
    // Nhấn chuột làm ô đang nhập mất focus; nếu báo lỗi hiện hay ẩn ngay lúc đó thì nút xê dịch và cú bấm bị mất.
    // Vì vậy việc nào đổi bố cục khi rời ô phải đợi nhả chuột.
    let pressing = false, afterRelease = [];
    document.addEventListener('mousedown', () => { pressing = true; }, true);
    document.addEventListener('mouseup', () => setTimeout(() => {
        pressing = false;
        const jobs = afterRelease;
        afterRelease = [];
        jobs.forEach(job => job());
    }), true);
    const afterPress = job => { if (pressing) afterRelease.push(job); else job(); };
    window.appUi = { trapFocus, playIn, afterPress };

    function setDensity(d) {
        store.set('density', d);
        root.classList.toggle('density-compact', d === 'compact');
        document.querySelectorAll('[data-density-set]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.densitySet === d)));
    }

    // Màu biểu đồ đọc từ token.
    window.appTheme = {
        color(name) { return getComputedStyle(root).getPropertyValue('--' + name).trim(); },
        chart() {
            const c = this.color.bind(this);
            return {
                series: [c('chart-1'), c('chart-2'), c('chart-3'), c('chart-4'), c('chart-5')],
                grid: c('chart-grid'), text: c('muted-foreground'), fg: c('foreground'),
                card: c('card'), border: c('border'), font: getComputedStyle(document.body).fontFamily
            };
        }
    };

    // ───────────── Thanh bên ─────────────
    const sidebar = document.getElementById('app-sidebar');
    const topbar = document.querySelector('.topbar');
    if (topbar) {
        const syncTopbar = () => topbar.classList.toggle('is-scrolled', window.scrollY > 4);
        window.addEventListener('scroll', syncTopbar, { passive: true });
        window.addEventListener('pageshow', syncTopbar);
        syncTopbar();
    }
    let releaseTrap = null, lastOpener = null;

    function setCollapsed(collapsed, persist) {
        root.classList.toggle('sb-collapsed', collapsed);
        root.classList.toggle('sb-expanded', !collapsed);
        if (persist) store.set('sidebar', collapsed ? 'collapsed' : 'expanded');
        syncToggles();
    }
    function openMobile(opener) {
        lastOpener = opener || document.activeElement;
        root.classList.add('nav-open');
        releaseTrap = trapFocus(sidebar);
        syncToggles();
        const target = sidebar.querySelector('[aria-current="page"]') || sidebar.querySelector(FOCUSABLE);
        if (target) setTimeout(() => target.focus(), 50);
    }
    function closeMobile() {
        if (!root.classList.contains('nav-open')) return;
        root.classList.remove('nav-open');
        if (releaseTrap) { releaseTrap(); releaseTrap = null; }
        syncToggles();
        if (lastOpener && lastOpener.focus) lastOpener.focus();
    }
    function toggleSidebar(opener) {
        if (!sidebar) return;
        if (isDesktop()) setCollapsed(!root.classList.contains('sb-collapsed'), true);
        else if (root.classList.contains('nav-open')) closeMobile();
        else openMobile(opener);
    }
    function syncToggles() {
        const expanded = isDesktop() ? !root.classList.contains('sb-collapsed') : root.classList.contains('nav-open');
        document.querySelectorAll('[data-sidebar-toggle]').forEach(b => {
            b.setAttribute('aria-expanded', String(expanded));
            const label = isDesktop() ? (expanded ? 'Thu gọn điều hướng' : 'Mở rộng điều hướng') : (expanded ? 'Đóng menu' : 'Mở menu');
            b.setAttribute('aria-label', label + ' (Ctrl+B)');
            if (b.title !== undefined && !b.classList.contains('sidebar-rail')) b.title = label + ' (Ctrl+B)';
        });
    }
    if (sidebar) {
        document.addEventListener('click', e => {
            const t = e.target.closest('[data-sidebar-toggle]');
            if (t) { toggleSidebar(t); return; }
            if (e.target.closest('[data-sidebar-close]')) { closeMobile(); return; }
            if (!isDesktop() && e.target.closest('#app-sidebar a[href]')) closeMobile();
        });
        // Chưa chọn lần nào thì 1024–1279px tự thu về icon, ≥1280px mở rộng.
        const wide = window.matchMedia('(min-width: 1280px)');
        wide.addEventListener('change', () => { if (!store.get('sidebar')) setCollapsed(!wide.matches, false); });
        window.matchMedia('(min-width: 1024px)').addEventListener('change', () => { closeMobile(); syncToggles(); });
        syncToggles();
    }

    // Chú thích bên phải icon khi thanh bên thu gọn.
    let tip = null;
    function showTip(el) {
        if (!isDesktop() || !root.classList.contains('sb-collapsed')) return;
        const text = el.dataset.tip; if (!text) return;
        tip = tip || Object.assign(document.createElement('div'), { className: 'app-tooltip', role: 'tooltip' });
        tip.textContent = text;
        document.body.appendChild(tip);
        const r = el.getBoundingClientRect();
        tip.style.left = (r.right + 8) + 'px';
        tip.style.top = (r.top + r.height / 2 - tip.offsetHeight / 2) + 'px';
        requestAnimationFrame(() => tip && tip.classList.add('show'));
    }
    function hideTip() { if (tip) { tip.classList.remove('show'); tip.remove(); } }
    if (sidebar) {
        sidebar.addEventListener('mouseover', e => { const el = e.target.closest('[data-tip]'); if (el) showTip(el); });
        sidebar.addEventListener('mouseout', e => { if (e.target.closest('[data-tip]')) hideTip(); });
        sidebar.addEventListener('focusin', e => { const el = e.target.closest('[data-tip]'); if (el) showTip(el); });
        sidebar.addEventListener('focusout', hideTip);
    }

    // ───────────── Menu nổi (menu người dùng) ─────────────
    function closeMenus(except) {
        document.querySelectorAll('[data-menu-trigger][aria-expanded="true"]').forEach(btn => {
            if (btn === except) return;
            btn.setAttribute('aria-expanded', 'false');
            const pop = document.getElementById(btn.getAttribute('aria-controls'));
            if (pop) pop.classList.remove('open');
        });
    }
    document.addEventListener('click', e => {
        const btn = e.target.closest('[data-menu-trigger]');
        if (btn) {
            const pop = document.getElementById(btn.getAttribute('aria-controls'));
            const open = btn.getAttribute('aria-expanded') !== 'true';
            closeMenus(btn);
            btn.setAttribute('aria-expanded', String(open));
            if (pop) {
                pop.classList.toggle('open', open);
                if (open) { hideTip(); const first = pop.querySelector('[data-density-set][aria-pressed="true"], .menu-item'); if (first) setTimeout(() => first.focus(), 30); }
            }
            return;
        }
        if (!e.target.closest('.menu-pop')) closeMenus();
        const dn = e.target.closest('[data-density-set]'); if (dn) setDensity(dn.dataset.densitySet);
    });
    document.addEventListener('keydown', e => {
        const pop = e.target.closest && e.target.closest('.menu-pop.open');
        if (pop && (e.key === 'ArrowDown' || e.key === 'ArrowUp')) {
            e.preventDefault();
            const items = Array.from(pop.querySelectorAll('.menu-item, [data-density-set]'));
            const i = items.indexOf(document.activeElement);
            const next = items[(i + (e.key === 'ArrowDown' ? 1 : -1) + items.length) % items.length];
            if (next) next.focus();
        }
    });
    setDensity(store.get('density') || 'comfortable');

    // ───────────── Phím tắt chung ─────────────
    document.addEventListener('keydown', e => {
        const mod = e.ctrlKey || e.metaKey;
        if (mod && !e.shiftKey && !e.altKey && e.key.toLowerCase() === 'b' && sidebar) { e.preventDefault(); toggleSidebar(); }
        else if (mod && e.key.toLowerCase() === 'k') { e.preventDefault(); openPalette(); }
        else if (e.key === 'Escape') {
            if (document.querySelector('[data-menu-trigger][aria-expanded="true"]')) { closeMenus(); return; }
            closeMobile();
        }
    });

    // ───────────── Bảng lệnh Ctrl K ─────────────
    const fold = s => (s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd').replace(/Đ/g, 'D').toLowerCase();
    const esc = s => String(s).replace(/[&<>"']/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch]));
    let dlg = null, staticItems = [], remoteItems = [], shown = [], sel = 0, remoteTimer, remoteCtrl;

    function collectStatic() {
        const items = [];
        document.querySelectorAll('#app-sidebar a.nav-item[href], #app-sidebar .sidebar-cta a[href]').forEach(a => {
            const label = (a.querySelector('.nav-label') || a).textContent.trim();
            const icon = (a.querySelector('.material-symbols-outlined') || {}).textContent || 'arrow_forward';
            items.push({ group: 'Trang', label, icon: icon.trim(), href: a.getAttribute('href') });
        });
        document.querySelectorAll('template[data-cmdk-actions]').forEach(tpl => {
            tpl.content.querySelectorAll('a[href]').forEach(a => items.push({
                group: a.dataset.group || 'Hành động', label: a.textContent.trim(), icon: a.dataset.icon || 'bolt',
                href: a.getAttribute('href'), keywords: a.dataset.keywords || ''
            }));
        });
        items.push(
            { group: 'Giao diện', label: 'Bảng gọn (hàng thấp)', icon: 'density_small', run: () => setDensity('compact') },
            { group: 'Giao diện', label: 'Bảng thoáng (hàng cao)', icon: 'density_medium', run: () => setDensity('comfortable') }
        );
        if (sidebar) items.push({ group: 'Giao diện', label: 'Thu gọn / mở rộng thanh bên', icon: 'left_panel_close', hint: 'Ctrl B', run: () => toggleSidebar() });
        return items;
    }

    function buildPalette() {
        dlg = document.createElement('dialog');
        dlg.className = 'cmdk';
        dlg.setAttribute('aria-label', 'Bảng lệnh');
        dlg.innerHTML =
            '<div class="cmdk-head"><span class="material-symbols-outlined">search</span>' +
            '<input class="cmdk-input" type="text" placeholder="Tìm trang, căn hộ, hoá đơn hoặc lệnh…" role="combobox" aria-expanded="true" aria-controls="cmdk-list" aria-autocomplete="list" />' +
            '<kbd>Esc</kbd></div>' +
            '<div class="cmdk-list" id="cmdk-list" role="listbox"></div>' +
            '<div class="cmdk-foot"><span><kbd>↑</kbd><kbd>↓</kbd> chọn</span><span><kbd>Enter</kbd> mở</span><span><kbd>Ctrl</kbd><kbd>K</kbd> mở bảng lệnh</span></div>';
        document.body.appendChild(dlg);
        const input = dlg.querySelector('.cmdk-input');
        input.addEventListener('input', () => { sel = 0; render(); queueRemote(input.value.trim()); });
        input.addEventListener('keydown', e => {
            if (e.key === 'ArrowDown') { e.preventDefault(); move(1); }
            else if (e.key === 'ArrowUp') { e.preventDefault(); move(-1); }
            else if (e.key === 'Enter') { e.preventDefault(); choose(shown[sel]); }
        });
        dlg.addEventListener('click', e => {
            if (e.target === dlg) { dlg.close(); return; }
            const it = e.target.closest('.cmdk-item');
            if (it) choose(shown[+it.dataset.i]);
        });
        dlg.addEventListener('mousemove', e => {
            const it = e.target.closest('.cmdk-item');
            if (it && +it.dataset.i !== sel) { sel = +it.dataset.i; mark(); }
        });
    }
    function move(d) { if (!shown.length) return; sel = (sel + d + shown.length) % shown.length; mark(true); }
    function mark(scroll) {
        dlg.querySelectorAll('.cmdk-item').forEach(el => {
            const on = +el.dataset.i === sel;
            el.setAttribute('aria-selected', String(on));
            if (on && scroll) el.scrollIntoView({ block: 'nearest' });
        });
        const cur = dlg.querySelector('.cmdk-item[aria-selected="true"]');
        dlg.querySelector('.cmdk-input').setAttribute('aria-activedescendant', cur ? cur.id : '');
    }
    function highlight(label, q) {
        if (!q) return esc(label);
        const i = fold(label).indexOf(fold(q));
        return i < 0 ? esc(label) : esc(label.slice(0, i)) + '<mark>' + esc(label.slice(i, i + q.length)) + '</mark>' + esc(label.slice(i + q.length));
    }
    function render() {
        const q = dlg.querySelector('.cmdk-input').value.trim();
        const fq = fold(q);
        const words = fq.split(/\s+/).filter(Boolean);
        const match = it => words.every(w => fold(it.label + ' ' + (it.keywords || '') + ' ' + (it.sub || '') + ' ' + it.group).includes(w));
        shown = staticItems.filter(match).concat(q.length >= 2 ? remoteItems : []);
        const list = dlg.querySelector('.cmdk-list');
        if (!shown.length) {
            list.innerHTML = '<div class="cmdk-empty">' + (q.length >= 2 ? 'Không có kết quả cho “' + esc(q) + '”.' : 'Không có kết quả.') + '</div>';
            return;
        }
        let html = '', group = '';
        shown.forEach((it, i) => {
            if (it.group !== group) { group = it.group; html += '<div class="cmdk-group" role="presentation">' + esc(group) + '</div>'; }
            html += '<div class="cmdk-item" role="option" id="cmdk-opt-' + i + '" data-i="' + i + '" aria-selected="false">' +
                '<span class="material-symbols-outlined">' + esc(it.icon || 'arrow_forward') + '</span>' +
                '<span>' + highlight(it.label, q) + '</span>' +
                (it.sub || it.hint ? '<span class="cmdk-sub">' + esc(it.sub || it.hint) + '</span>' : '') + '</div>';
        });
        list.innerHTML = html;
        if (sel >= shown.length) sel = 0;
        mark();
    }
    function queueRemote(q) {
        clearTimeout(remoteTimer);
        remoteItems = [];
        const sources = document.querySelectorAll('template[data-cmdk-source]');
        if (q.length < 2 || !sources.length) return;
        remoteTimer = setTimeout(async () => {
            if (remoteCtrl) remoteCtrl.abort();
            remoteCtrl = new AbortController();
            const results = await Promise.all(Array.from(sources).map(async s => {
                try {
                    const url = s.dataset.url + (s.dataset.url.includes('?') ? '&' : '?') + 'q=' + encodeURIComponent(q);
                    const r = await fetch(url, { signal: remoteCtrl.signal, headers: { Accept: 'application/json' } });
                    if (!r.ok) return [];
                    const data = await r.json();
                    return (Array.isArray(data) ? data : []).slice(0, 5).map(d => ({
                        group: s.dataset.label, label: d.title || '', sub: d.subtitle || '', icon: d.icon || s.dataset.icon || 'search', href: d.url
                    }));
                } catch (e) { return []; }
            }));
            remoteItems = results.flat();
            if (dlg && dlg.open) render();
        }, 250);
    }
    function choose(it) {
        if (!it) return;
        dlg.close();
        if (it.run) it.run();
        else if (it.href) { if (window.uxProgress) window.uxProgress.start(); window.location.href = it.href; }
    }
    function openPalette() {
        if (document.body.hasAttribute('data-no-cmdk')) return;
        if (!dlg) buildPalette();
        if (dlg.open) return;
        closeMobile(); closeMenus();
        staticItems = collectStatic();
        const input = dlg.querySelector('.cmdk-input');
        input.value = ''; sel = 0; remoteItems = [];
        render();
        dlg.showModal();
        input.focus();
    }
    window.appPalette = { open: openPalette };
    document.addEventListener('click', e => { if (e.target.closest('[data-cmdk-open]')) { e.preventDefault(); openPalette(); } });

    // ───────────── Chip bộ lọc đang áp dụng + Xoá lọc ─────────────
    function initFilterChips(form) {
        if (form.hasAttribute('data-no-chips')) return; // bộ lọc luôn có giá trị mặc định (khoảng ngày báo cáo)
        const fields = Array.from(form.elements).filter(el => (el.name || el.dataset.monthTo) && !el.disabled && el.type !== 'hidden' && el.type !== 'submit' && el.type !== 'button');
        const active = fields.filter(el => (el.type === 'checkbox' ? el.checked : el.value.trim() !== '') && !(el.tagName === 'SELECT' && el.selectedIndex === 0 && el.options[0] && el.options[0].value === ''));
        if (!active.length) return;
        const reset = el => {
            if (el.tagName === 'SELECT') el.selectedIndex = 0; else if (el.type === 'checkbox') el.checked = false; else el.value = '';
            if (el.dataset.monthTo) document.getElementById(el.dataset.monthTo).value = '';
        };
        const box = document.createElement('div');
        box.className = 'filter-chips';
        box.setAttribute('aria-label', 'Bộ lọc đang áp dụng');
        active.forEach(el => {
            const name = el.getAttribute('aria-label') || (el.labels && el.labels[0] && el.labels[0].textContent.trim()) || el.placeholder || el.name;
            const val = el.tagName === 'SELECT' ? el.options[el.selectedIndex].text : el.type === 'checkbox' ? 'có' : el.type === 'month' ? el.value.split('-').reverse().join('/') : el.value;
            const chip = document.createElement('span');
            chip.className = 'filter-chip';
            chip.innerHTML = '<span>' + esc(name.replace(/…$/, '')) + ': <b>' + esc(val) + '</b></span>' +
                '<button type="button" aria-label="Bỏ lọc ' + esc(name) + '"><span class="material-symbols-outlined">close</span></button>';
            chip.querySelector('button').addEventListener('click', () => {
                reset(el);
                form.requestSubmit ? form.requestSubmit() : form.submit();
            });
            box.appendChild(chip);
        });
        const clear = document.createElement('button');
        clear.type = 'button'; clear.className = 'filter-clear'; clear.textContent = 'Xoá lọc';
        clear.addEventListener('click', () => {
            fields.forEach(reset);
            form.requestSubmit ? form.requestSubmit() : form.submit();
        });
        box.appendChild(clear);
        form.appendChild(box);
    }

    // ───────────── Cảnh báo rời trang khi biểu mẫu chưa lưu ─────────────
    function initUnsavedGuard() {
        let dirty = null;
        document.querySelectorAll('main form[method="post"]').forEach(form => {
            if (form.classList.contains('filter-bar') || form.hasAttribute('data-no-unsaved') || !form.querySelector('.form-field, .inline-form, textarea')) return;
            form.addEventListener('input', () => { dirty = form; });
            form.addEventListener('submit', () => { dirty = null; });
        });
        window.addEventListener('beforeunload', e => { if (dirty && document.body.contains(dirty)) { e.preventDefault(); e.returnValue = ''; } });
    }

    // Hàng bảng bấm được: dùng được bằng bàn phím.
    function initRowKeys() {
        document.querySelectorAll('tr[data-href]').forEach(tr => { if (!tr.hasAttribute('tabindex')) tr.tabIndex = 0; });
        document.addEventListener('keydown', e => {
            if (e.key !== 'Enter') return;
            const tr = e.target.closest && e.target.closest('tr[data-href]');
            if (tr && e.target === tr) { e.preventDefault(); tr.click(); }
        });
    }

    // Hành vi nhỏ gắn bằng data-* thay cho onclick/onchange viết trong thẻ (CSP script-src 'self' chặn chúng).
    // Bắt ở document nên chạy cả với nội dung nạp sau vào ngăn trượt.
    // navigator.clipboard chỉ có trên https/localhost; mở qua http://IP-máy (điện thoại cùng mạng) thì dùng execCommand.
    function copyText(text) {
        const legacy = () => new Promise((resolve, reject) => {
            const ta = Object.assign(document.createElement('textarea'), { value: text, readOnly: true });
            ta.style.cssText = 'position:fixed;opacity:0;top:0;left:0';
            document.body.appendChild(ta);
            ta.select();
            const ok = document.execCommand('copy');
            ta.remove();
            ok ? resolve() : reject(new Error('copy'));
        });
        return navigator.clipboard && window.isSecureContext
            ? navigator.clipboard.writeText(text).catch(legacy)
            : legacy();
    }

    function initDataActions() {
        document.addEventListener('change', e => {
            const el = e.target;
            if (el.matches('select[data-autosubmit]')) el.form.requestSubmit();
            // <input type="month" data-month-to="id">: 2026-12 → 202612 vào ô ẩn.
            if (el.dataset.monthTo) document.getElementById(el.dataset.monthTo).value = el.value.replace('-', '');
            // Radio data-reveal="id" data-reveal-on="giá trị": hiện khối khi chọn đúng giá trị đó.
            // data-reveal-else="id": khối ngược lại, hiện khi khối kia ẩn.
            const reveal = (id, on) => { const box = document.getElementById(id); if (box.hidden && on) playIn(box); box.hidden = !on; };
            if (el.dataset.reveal) reveal(el.dataset.reveal, el.value === el.dataset.revealOn);
            if (el.dataset.revealElse) reveal(el.dataset.revealElse, el.value !== el.dataset.revealOn);
        });
        document.addEventListener('click', e => {
            if (e.target.closest('[data-reload]')) { location.reload(); return; }
            // Nút data-copy="giá trị": chép vào bộ nhớ tạm, đổi biểu tượng thành dấu tích 1,5 giây.
            const copy = e.target.closest('[data-copy]');
            if (copy) {
                const icon = copy.querySelector('.material-symbols-outlined');
                copyText(copy.dataset.copy).then(() => {
                    if (icon) { icon.textContent = 'check'; playIn(icon, 'just-swapped'); setTimeout(() => { icon.textContent = 'content_copy'; }, 1500); }
                    window.toast?.success('Đã sao chép ' + copy.dataset.copy, 2000);
                }, () => window.toast?.danger('Trình duyệt không cho sao chép, hãy chọn và chép tay.'));
                return;
            }
            // Nút data-toggle-target="id": mở/đóng form ẩn (lý do từ chối) và đưa con trỏ vào ô lý do.
            const btn = e.target.closest('[data-toggle-target]');
            if (!btn) return;
            const f = document.getElementById(btn.dataset.toggleTarget);
            f.hidden = !f.hidden;
            btn.setAttribute('aria-expanded', String(!f.hidden));
            if (!f.hidden) playIn(f);
            if (!f.hidden) f.querySelector('input[name=reason], textarea, input:not([type=hidden])')?.focus();
        });
    }

    // Nút gửi đang chờ máy chủ. Dùng lớp is-busy + aria-disabled, không dùng thuộc tính disabled: Firefox nhớ trạng thái
    // disabled khi tải lại trang nên nút cứ quay vòng; quay lại bằng nút Back (bfcache) cũng giữ nguyên nút đang quay.
    const BUSY_HTML = '<span class="material-symbols-outlined ux-spin" aria-hidden="true">progress_activity</span><span>Đang xử lý…</span>';
    function setBusy(form) {
        form.dataset.uxBusy = '1';
        form.querySelectorAll('button[type="submit"], button:not([type])').forEach(b => {
            if (b.disabled || b.classList.contains('is-busy')) return;
            b.classList.add('is-busy');
            b.setAttribute('aria-disabled', 'true');
            b.dataset.uxOriginal = b.innerHTML;
            b.innerHTML = b.textContent.trim() ? BUSY_HTML : BUSY_HTML.replace(/<span>.*<\/span>$/, '');
        });
    }
    function resetBusy() {
        document.querySelectorAll('.is-busy').forEach(b => {
            b.classList.remove('is-busy');
            b.removeAttribute('aria-disabled');
            if (b.dataset.uxOriginal !== undefined) { b.innerHTML = b.dataset.uxOriginal; delete b.dataset.uxOriginal; }
        });
        document.querySelectorAll('form[data-ux-busy]').forEach(f => { delete f.dataset.uxBusy; });
    }
    window.appBusy = { set: setBusy, reset: resetBusy };
    window.addEventListener('pageshow', resetBusy);
    // Form đang chờ thì chặn gửi lần hai (bấm đúp, Enter liên tục).
    document.addEventListener('submit', e => {
        if (e.target instanceof HTMLFormElement && e.target.dataset.uxBusy === '1') { e.preventDefault(); e.stopImmediatePropagation(); }
    }, true);

    initDataActions();
    // Khối data-triage-poll="url": hỏi máy chủ mỗi 2 giây, xong thì tải lại trang. Thôi hỏi sau 3 phút
    // (quá Ollama:TimeoutSeconds máy chủ đã tự xong theo lựa chọn của cư dân).
    const POLL_MS = 2000, POLL_MAX = 90;
    function initTriagePoll() {
        const box = document.querySelector('[data-triage-poll]');
        if (!box) return;
        let left = POLL_MAX;
        const tick = () => {
            if (left-- <= 0) return;
            fetch(box.dataset.triagePoll, { headers: { Accept: 'application/json' }, cache: 'no-store' })
                .then(r => r.ok ? r.json() : { pending: false })
                .then(s => { if (s.pending) setTimeout(tick, POLL_MS); else location.reload(); },
                      () => setTimeout(tick, POLL_MS * 2));
        };
        setTimeout(tick, POLL_MS);
    }

    // Trang chi tiết chia thẻ: <nav data-tabs> gồm các liên kết #id tới khối data-tab-panel. Tắt JS thì mọi khối đều hiện.
    // Nhớ thẻ đang mở theo địa chỉ trang để gửi form xong vẫn ở đúng thẻ vừa thao tác.
    function initTabs() {
        document.querySelectorAll('[data-tabs]').forEach(nav => {
            const tabs = [...nav.querySelectorAll('a[href^="#"]')];
            const panel = a => document.getElementById(a.hash.slice(1));
            const key = 'tab:' + location.pathname.toLowerCase();
            // Gạch chân trượt từ thẻ cũ sang thẻ mới để mắt theo kịp.
            const slideInk = (from, to) => {
                if (!from || from === to || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
                const at = a => `translateX(${a.offsetLeft}px) scaleX(${a.offsetWidth / 100})`;
                nav.querySelector('.tab-ink')?.remove();
                const ink = nav.appendChild(Object.assign(document.createElement('span'), { className: 'tab-ink' }));
                ink.style.width = '100px';
                nav.classList.add('ink-moving');
                ink.animate([{ transform: at(from) }, { transform: at(to) }], { duration: 220, easing: 'cubic-bezier(0.32, 0.72, 0, 1)', fill: 'forwards' })
                    .onfinish = () => { if (ink.isConnected) { ink.remove(); nav.classList.remove('ink-moving'); } };
            };
            const show = (tab, focus) => {
                const before = tabs.find(a => a.classList.contains('active'));
                tabs.forEach(a => {
                    const on = a === tab;
                    a.setAttribute('aria-selected', String(on));
                    a.classList.toggle('active', on);
                    a.tabIndex = on ? 0 : -1;
                    panel(a).hidden = !on;
                });
                if (before && before !== tab) { slideInk(before, tab); playIn(panel(tab)); tab.scrollIntoView({ block: 'nearest', inline: 'nearest' }); }
                try { sessionStorage.setItem(key, tab.hash); } catch (e) { /* không nhớ được thì mở thẻ đầu */ }
                if (focus) tab.focus();
            };
            nav.setAttribute('role', 'tablist');
            tabs.forEach(a => {
                a.setAttribute('role', 'tab');
                a.setAttribute('aria-controls', a.hash.slice(1));
                panel(a).setAttribute('role', 'tabpanel');
            });
            nav.addEventListener('click', e => {
                const a = e.target.closest('a[href^="#"]');
                if (!a) return;
                e.preventDefault();
                show(a);
                history.replaceState(null, '', a.hash);
            });
            nav.addEventListener('keydown', e => {
                const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
                if (!step) return;
                e.preventDefault();
                show(tabs[(tabs.indexOf(document.activeElement) + step + tabs.length) % tabs.length], true);
            });
            // Liên kết trong trang trỏ tới một thẻ ("Xem hoá đơn") cũng mở đúng thẻ đó.
            window.addEventListener('hashchange', () => { const a = tabs.find(x => x.hash === location.hash); if (a) show(a); });
            let saved = null;
            try { saved = sessionStorage.getItem(key); } catch (e) { /* bỏ qua */ }
            show(tabs.find(a => a.hash === location.hash) || tabs.find(a => a.hash === saved) || tabs[0]);
        });
    }

    // Thời hạn hợp đồng: chọn "1 năm" thì ngày kết thúc tự tính từ ngày bắt đầu; sửa tay ngày kết thúc thì về "Khác".
    function initTerm() {
        const term = document.querySelector('[data-term]');
        if (!term) return;
        const start = document.getElementById(term.dataset.start), end = document.getElementById(term.dataset.end);
        const endOf = months => {
            const [y, m, d] = start.value.split('-').map(Number);
            if (!y) return '';
            const lastDay = new Date(Date.UTC(y, m - 1 + months + 1, 0)).getUTCDate();
            const day = new Date(Date.UTC(y, m - 1 + months, Math.min(d, lastDay)) - 864e5);
            return isNaN(day) ? '' : day.toISOString().slice(0, 10);
        };
        const fill = () => {
            if (term.value === 'none') end.value = '';
            else if (term.value) end.value = endOf(+term.value);
        };
        const match = () => {
            const hit = [...term.options].find(o => +o.value > 0 && endOf(+o.value) === end.value);
            term.value = !end.value && term.querySelector('[value=none]') ? 'none' : hit ? hit.value : '';
        };
        term.addEventListener('change', fill);
        start.addEventListener('change', fill);
        end.addEventListener('change', match);
        match();
    }

    // Bộ lọc và menu ba chấm: bấm ra ngoài hoặc Esc thì đóng.
    function initPopovers() {
        const open = () => document.querySelectorAll('.filter-more[open], .more[open]');
        document.addEventListener('click', e => open().forEach(d => { if (!d.contains(e.target)) d.open = false; }));
        document.addEventListener('keydown', e => {
            if (e.key === 'Escape') open().forEach(d => { d.open = false; d.querySelector('summary').focus(); });
        });
    }

    // Máy chủ trả biểu mẫu về vì có ô sai: đưa con trỏ tới ô sai đầu tiên.
    function focusFirstError() {
        const bad = [...document.querySelectorAll('main .input-validation-error')].find(el => el.offsetParent);
        if (bad) { bad.focus({ preventScroll: true }); bad.scrollIntoView({ block: 'center' }); }
    }

    // Chrome tăng giảm giá trị khi lăn chuột trong ô số đang nhập: rời ô trước để số tiền, chỉ số không tự đổi.
    document.addEventListener('wheel', () => {
        const el = document.activeElement;
        if (el && el.type === 'number') el.blur();
    }, { passive: true, capture: true });

    document.addEventListener('DOMContentLoaded', () => {
        focusFirstError();
        document.querySelectorAll('form.filter-bar').forEach(initFilterChips);
        initUnsavedGuard();
        initRowKeys();
        initTriagePoll();
        initTabs();
        initTerm();
        initPopovers();
    });
})();
