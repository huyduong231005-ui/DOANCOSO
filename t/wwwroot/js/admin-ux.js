(function () {
    'use strict';

    // ─────────────────────────────────────────────────────────────────
    // Top progress bar (shows when navigating away / submitting forms)
    // ─────────────────────────────────────────────────────────────────
    let bar;
    function ensureBar() {
        if (bar) return bar;
        bar = document.createElement('div');
        bar.className = 'ux-progress';
        document.body.appendChild(bar);
        return bar;
    }
    // Chỉ hiện khi chờ quá ~400ms: chờ dưới 1 giây thì không cần chỉ báo (DESIGN_GUIDE 6.5).
    // Trang không rời đi (huỷ ở hộp "Rời trang?", tệp tải xuống, mạng rớt) thì tự tắt sau 20 giây, không treo ở 85%.
    const PROGRESS_GIVE_UP_MS = 20000;
    let showTimer, giveUpTimer;
    function startProgress() {
        const b = ensureBar();
        clearTimeout(showTimer);
        clearTimeout(giveUpTimer);
        giveUpTimer = setTimeout(stopProgress, PROGRESS_GIVE_UP_MS);
        b.style.transition = 'none';
        b.style.transform = 'scaleX(0)';
        b.style.opacity = '0';
        showTimer = setTimeout(() => {
            b.style.opacity = '1';
            requestAnimationFrame(() => {
                b.style.transition = 'transform 8s cubic-bezier(.1,.7,.1,1)';
                b.style.transform = 'scaleX(0.85)';
            });
        }, 400);
    }
    function stopProgress() {
        clearTimeout(showTimer);
        clearTimeout(giveUpTimer);
        if (!bar) return;
        bar.style.transition = 'transform .2s ease, opacity .3s ease .2s';
        bar.style.transform = 'scaleX(1)';
        bar.style.opacity = '0';
        setTimeout(() => { bar.style.transition = 'none'; bar.style.transform = 'scaleX(0)'; }, 500);
    }
    window.addEventListener('pageshow', () => {
        stopProgress();
        document.querySelectorAll('.is-opening').forEach(tr => tr.classList.remove('is-opening'));
    });
    window.uxProgress = { start: startProgress, stop: stopProgress };

    // ─────────────────────────────────────────────────────────────────
    // Modal confirm (replaces window.confirm)
    //   <form data-confirm="..." data-confirm-tone="danger|info"
    //         data-confirm-title="..." data-confirm-ok="..."> ... </form>
    // ─────────────────────────────────────────────────────────────────
    function openConfirm(opts) {
        return new Promise(resolve => {
            const tone = opts.tone === 'info' ? 'info' : 'danger';
            const overlay = document.createElement('div');
            overlay.className = 'ux-modal-overlay';
            const opener = document.activeElement;
            overlay.innerHTML =
                '<div class="ux-modal" role="alertdialog" aria-modal="true" aria-labelledby="ux-modal-title" aria-describedby="ux-modal-msg">' +
                  '<div class="ux-modal-head">' +
                    '<div class="ux-modal-icon ' + tone + '" aria-hidden="true">' +
                      '<span class="material-symbols-outlined">' + (tone === 'danger' ? 'warning' : 'help') + '</span>' +
                    '</div>' +
                    '<div>' +
                      '<h3 class="ux-modal-title" id="ux-modal-title">' + escapeHtml(opts.title || 'Xác nhận') + '</h3>' +
                      '<p class="ux-modal-msg" id="ux-modal-msg">' + escapeHtml(opts.message || '') + '</p>' +
                    '</div>' +
                  '</div>' +
                  '<div class="ux-modal-actions">' +
                    '<button type="button" class="btn btn-outline" data-ux-cancel>' + escapeHtml(opts.cancelText || 'Huỷ') + '</button>' +
                    '<button type="button" class="btn ' + (tone === 'danger' ? 'btn-danger' : 'btn-primary') + '" data-ux-ok>' + escapeHtml(opts.okText || 'Xác nhận') + '</button>' +
                  '</div>' +
                '</div>';
            document.body.appendChild(overlay);
            requestAnimationFrame(() => overlay.classList.add('ux-modal-show'));
            const release = window.appUi ? window.appUi.trapFocus(overlay) : null;

            const close = (val) => {
                overlay.classList.remove('ux-modal-show');
                setTimeout(() => overlay.remove(), 200);
                document.removeEventListener('keydown', onKey, true);
                if (release) release();
                if (!val && opener && opener.focus) opener.focus();
                resolve(val);
            };
            // Esc huỷ. Enter chỉ bấm nút đang được focus (không tự xác nhận, tránh lỡ tay xoá).
            const onKey = (ev) => {
                if (ev.key === 'Escape') { ev.stopPropagation(); close(false); }
            };
            overlay.querySelector('[data-ux-ok]').addEventListener('click', () => close(true));
            overlay.querySelector('[data-ux-cancel]').addEventListener('click', () => close(false));
            overlay.addEventListener('click', e => { if (e.target === overlay) close(false); });
            document.addEventListener('keydown', onKey, true);
            // Hành động nguy hiểm: focus nút Huỷ trước; hành động thường: focus nút xác nhận.
            setTimeout(() => overlay.querySelector(tone === 'danger' ? '[data-ux-cancel]' : '[data-ux-ok]').focus(), 50);
        });
    }
    function escapeHtml(s) {
        return String(s).replace(/[&<>"']/g, ch => ({
            '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
        }[ch]));
    }
    window.uxConfirm = openConfirm;

    // Intercept any form submit
    document.addEventListener('submit', async function (e) {
        const form = e.target;
        if (!(form instanceof HTMLFormElement)) return;

        // 1) data-confirm — open modal first
        const msg = form.dataset.confirm;
        if (msg && form.dataset.uxConfirmed !== '1') {
            e.preventDefault();
            const ok = await openConfirm({
                title:   form.dataset.confirmTitle || 'Xác nhận',
                message: msg,
                tone:    form.dataset.confirmTone  || 'danger',
                okText:  form.dataset.confirmOk    || 'Xác nhận'
            });
            if (!ok) return;
            form.dataset.uxConfirmed = '1';
            form.requestSubmit ? form.requestSubmit() : form.submit();
            return;
        }

        // 2) Thanh tiến trình + khoá nút (bỏ qua thanh lọc). Đợi một nhịp: kiểm tra dữ liệu phía trình duyệt (jQuery
        //    validate) chạy sau lớp capture này; nếu nó chặn gửi thì không khoá nút, không chạy thanh tiến trình.
        if (!form.classList.contains('filter-bar') && form.dataset.uxNoDisable === undefined) {
            setTimeout(() => {
                if (e.defaultPrevented) return;
                startProgress();
                window.appBusy?.set(form);
            }, 0);
        }
    }, true);

    // ─────────────────────────────────────────────────────────────────
    // Filter form auto-submit (debounce on input, instant on change)
    // Inputs with data-suggest-url are SKIPPED (handled by autocomplete).
    // ─────────────────────────────────────────────────────────────────
    document.addEventListener('DOMContentLoaded', function () {
        document.querySelectorAll('form.filter-bar').forEach(form => {
            let timer;
            const submit = () => {
                clearTimeout(timer);
                startProgress();
                form.requestSubmit ? form.requestSubmit() : form.submit();
            };
            const debounced = () => {
                clearTimeout(timer);
                timer = setTimeout(submit, 450);
            };
            form.querySelectorAll('input[type="search"], input[type="text"], input[type="number"]').forEach(el => {
                if (el.dataset.suggestUrl) return; // autocomplete owns this input
                el.addEventListener('input', debounced);
            });
            form.querySelectorAll('select').forEach(el => {
                el.addEventListener('change', submit);
            });
            keepTyping(form);
            // Keep the manual "Lọc" button working as-is.
        });

        // ─────────────────────────────────────────────────────────────
        // Autocomplete (input[data-suggest-url])
        //   Response shape:
        //   [{ title, subtitle?, url, icon?, thumb? }]
        // ─────────────────────────────────────────────────────────────
        document.querySelectorAll('input[data-suggest-url]').forEach(initSuggest);
    });

    // Lọc xong trang tải lại: trả con trỏ về ô đang gõ và giữ cả chữ gõ thêm trong lúc chờ.
    const TYPING_KEY = 'filter-typing';
    function keepTyping(form) {
        const usable = el => el && el.matches('input[type="search"], input[type="text"], input[type="number"]') && !el.dataset.suggestUrl;
        window.addEventListener('pagehide', () => {
            const el = document.activeElement;
            if (!form.contains(el) || !usable(el)) return;
            try { sessionStorage.setItem(TYPING_KEY, JSON.stringify([location.pathname, el.name, el.value])); } catch (e) { /* như trên */ }
        });
        let saved = null;
        try {
            saved = JSON.parse(sessionStorage.getItem(TYPING_KEY));
            sessionStorage.removeItem(TYPING_KEY);
        } catch (e) { /* bộ nhớ phiên bị chặn hoặc hỏng: chỉ không nhớ */ }
        // Chỉ khi tải lại chính trang này; rời đi rồi mở lại sau thì không giành con trỏ.
        if (!saved || saved[0] !== location.pathname || !document.documentElement.classList.contains('same-page')) return;
        const el = form.elements[saved[1]];
        if (!usable(el)) return;
        const more = el.value !== saved[2];
        el.focus({ preventScroll: true });
        el.value = saved[2];
        if (el.type !== 'number') el.setSelectionRange(el.value.length, el.value.length); // ô số không cho đặt con trỏ
        if (more) el.dispatchEvent(new Event('input', { bubbles: true }));
    }

    function initSuggest(input) {
        const url = input.dataset.suggestUrl;
        if (!url) return;
        const defaultIcon = input.dataset.suggestIcon || 'search';

        // Wrap input so dropdown can be absolutely positioned
        const wrap = document.createElement('div');
        wrap.className = 'ux-suggest-wrap';
        input.parentNode.insertBefore(wrap, input);
        wrap.appendChild(input);

        const dd = document.createElement('div');
        dd.className = 'ux-suggest-dd';
        dd.setAttribute('role', 'listbox');
        wrap.appendChild(dd);

        let items = [];
        let active = -1;
        let timer, ctrl;

        function close() {
            dd.classList.remove('open');
            dd.innerHTML = '';
            items = []; active = -1;
        }
        function render() {
            if (items.length === 0) {
                dd.innerHTML = '<div class="ux-suggest-empty">Không tìm thấy kết quả</div>';
                dd.classList.add('open');
                return;
            }
            dd.innerHTML = items.map((it, i) =>
                '<a class="ux-suggest-item' + (i === active ? ' active' : '') + '" href="' + escapeAttr(it.url) + '" data-idx="' + i + '">' +
                  (it.thumb
                    ? '<img class="ux-suggest-thumb" src="' + escapeAttr(it.thumb) + '" alt="" />'
                    : '<span class="ux-suggest-icon material-symbols-outlined">' + escapeAttr(it.icon || defaultIcon) + '</span>') +
                  '<span class="ux-suggest-body">' +
                    '<span class="ux-suggest-title">' + escapeHtml(it.title || '') + '</span>' +
                    (it.subtitle ? '<span class="ux-suggest-sub">' + escapeHtml(it.subtitle) + '</span>' : '') +
                  '</span>' +
                '</a>'
            ).join('');
            dd.classList.add('open');
        }
        async function fetchSuggest(q) {
            if (ctrl) ctrl.abort();
            ctrl = new AbortController();
            const sep = url.includes('?') ? '&' : '?';
            try {
                const r = await fetch(url + sep + 'q=' + encodeURIComponent(q), {
                    signal: ctrl.signal,
                    headers: { 'Accept': 'application/json' }
                });
                if (!r.ok) { close(); return; }
                const data = await r.json();
                items = Array.isArray(data) ? data : [];
                active = -1;
                render();
            } catch (e) { /* aborted or net error */ }
        }
        function trigger() {
            clearTimeout(timer);
            const q = input.value.trim();
            if (q.length < 1) { close(); return; }
            timer = setTimeout(() => fetchSuggest(q), 220);
        }

        input.setAttribute('autocomplete', 'off');
        input.addEventListener('input', trigger);
        input.addEventListener('focus', () => { if (input.value.trim().length >= 1) trigger(); });
        input.addEventListener('keydown', (e) => {
            if (!dd.classList.contains('open') || items.length === 0) return;
            if (e.key === 'ArrowDown') { e.preventDefault(); active = (active + 1) % items.length; render(); }
            else if (e.key === 'ArrowUp')   { e.preventDefault(); active = (active - 1 + items.length) % items.length; render(); }
            else if (e.key === 'Enter' && active >= 0) {
                e.preventDefault();
                startProgress();
                window.location.href = items[active].url;
            }
            else if (e.key === 'Escape') { close(); }
        });
        document.addEventListener('click', (e) => {
            if (!wrap.contains(e.target)) close();
        });
        dd.addEventListener('mousedown', (e) => {
            const a = e.target.closest('.ux-suggest-item');
            if (a) startProgress();
        });
    }
    function escapeAttr(s) {
        return String(s).replace(/[&<>"']/g, ch => ({
            '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
        }[ch]));
    }

    // Also show progress on plain <a> clicks (admin navigation)
    document.addEventListener('click', function (e) {
        const a = e.target.closest('a');
        if (!a) return;
        const href = a.getAttribute('href');
        if (!href || href.startsWith('#') || href.startsWith('javascript:')) return;
        if (a.target === '_blank' || a.hasAttribute('download')) return;
        if (e.ctrlKey || e.metaKey || e.shiftKey || e.button !== 0) return;
        startProgress();
    }, true);

    // ─────────────────────────────────────────────────────────────────
    // Clickable rows: <tr data-href="...">  → click anywhere on row
    // Skips clicks on a / button / input / form / .actions-cell.
    // Ctrl/Cmd-click opens in new tab.
    // ─────────────────────────────────────────────────────────────────
    document.addEventListener('click', function (e) {
        const tr = e.target.closest('tr[data-href]');
        if (!tr) return;
        // Hàng có ngăn trượt do admin-bql.js lo: bấm mở ngăn trượt, Ctrl + bấm mở trang ở tab mới.
        if (tr.hasAttribute('data-drawer-url')) return;
        // Don't hijack clicks meant for interactive children
        if (e.target.closest('a, button, input, label, select, textarea, form, .actions-cell, .no-row-click')) return;
        const href = tr.dataset.href;
        if (!href) return;
        if (e.ctrlKey || e.metaKey || e.shiftKey || e.button !== 0) {
            window.open(href, '_blank');
            return;
        }
        startProgress();
        tr.classList.add('is-opening'); // hàng sáng lên ngay, không đợi trang mới
        window.location.href = href;
    });
})();
