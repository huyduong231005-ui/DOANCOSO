// <input type="file" data-upload="thư mục" data-target="#ô-lưu-địa-chỉ">: tải ảnh ngay khi chọn, ghi địa chỉ vào ô ẩn
// (cách nhau bởi dấu phẩy), hiện ảnh nhỏ gỡ được. Bấm gửi khi ảnh đang tải thì đợi tải xong rồi tự gửi.
(function () {
    'use strict';

    function attach(input) {
        if (input.dataset.uploadBound === '1') return;
        input.dataset.uploadBound = '1';
        const box = input.parentElement;
        const target = document.querySelector(input.dataset.target);
        const preview = box.querySelector('[data-upload-preview]');
        const status = box.querySelector('[data-upload-status]');
        const urls = () => target.value.split(',').map(s => s.trim()).filter(Boolean);
        let loading = false, waiting = null;

        function save(list) {
            target.value = list.join(', ');
            target.dispatchEvent(new Event('change', { bubbles: true }));
        }

        function tile(url) {
            const item = document.createElement('div');
            item.className = 'upload-item';
            const img = Object.assign(document.createElement('img'), { src: url, className: 'photo-thumb sm', alt: 'Ảnh đã chọn' });
            const remove = Object.assign(document.createElement('button'), { type: 'button' });
            remove.setAttribute('aria-label', 'Gỡ ảnh này');
            remove.innerHTML = '<span class="material-symbols-outlined" aria-hidden="true">close</span>';
            remove.addEventListener('click', () => {
                save(urls().filter(u => u !== url));
                item.remove();
                status.textContent = 'Đã gỡ ảnh.';
                input.focus();
            });
            item.append(img, remove);
            return item;
        }

        input.addEventListener('change', async () => {
            const files = [...input.files];
            if (!files.length || loading) return;
            loading = true;
            status.textContent = 'Đang tải ' + files.length + ' ảnh…';
            const holders = files.map(() => Object.assign(document.createElement('div'), { className: 'upload-item busy' }));
            preview.append(...holders);
            const data = new FormData();
            files.forEach(f => data.append('files', f));
            let failed = [];
            try {
                const token = document.querySelector('input[name="__RequestVerificationToken"]');
                const res = await fetch('/admin/uploads/multi/' + encodeURIComponent(input.dataset.upload), {
                    method: 'POST', body: data, credentials: 'same-origin', headers: token ? { RequestVerificationToken: token.value } : {}
                });
                if (!res.ok) throw new Error('HTTP ' + res.status);
                const { items } = await res.json();
                const done = items.filter(i => i.success).map(i => i.url);
                failed = items.filter(i => !i.success).map(i => i.name + ': ' + i.error);
                if (done.length) {
                    save(urls().concat(done));
                    done.forEach(url => { const item = tile(url); preview.append(item); window.appUi?.playIn(item, 'just-swapped'); });
                }
                status.textContent = failed.length ? 'Chưa tải được ' + failed.join('; ') : 'Đã thêm ' + done.length + ' ảnh.';
            } catch (e) {
                failed = [e.message];
                status.textContent = 'Chưa tải được ảnh, kiểm tra kết nối rồi chọn lại.';
            }
            holders.forEach(h => h.remove());
            input.value = '';
            loading = false;
            const send = waiting;
            waiting = null;
            if (send && !failed.length) input.form.requestSubmit(send.button);
        });

        input.form?.addEventListener('submit', e => {
            if (!loading) return;
            e.preventDefault();
            waiting = { button: e.submitter };
            status.textContent = 'Đang tải ảnh, tải xong sẽ tự gửi.';
        });

        // Trang trả về vì ô khác sai: ảnh đã tải vẫn còn trong ô ẩn, hiện lại để người dùng thấy.
        urls().forEach(url => preview.append(tile(url)));
    }

    function bindAll() { document.querySelectorAll('input[type=file][data-upload]').forEach(attach); }

    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', bindAll);
    else bindAll();
})();
