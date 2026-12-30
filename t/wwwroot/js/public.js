// Trang công khai: hiện/ẩn mật khẩu, kiểm tra khi rời ô, chống bấm gửi hai lần.
(function () {
    'use strict';

    document.addEventListener('click', function (e) {
        const btn = e.target.closest('[data-password-toggle]');
        if (!btn) return;
        const input = document.getElementById(btn.dataset.passwordToggle);
        if (!input) return;
        const show = input.type === 'password';
        input.type = show ? 'text' : 'password';
        btn.setAttribute('aria-pressed', String(show));
        btn.setAttribute('aria-label', show ? 'Ẩn mật khẩu' : 'Hiện mật khẩu');
        const icon = btn.querySelector('.material-symbols-outlined');
        if (icon) icon.textContent = show ? 'visibility_off' : 'visibility';
    });

    // Kiểm tra khi rời ô (không báo lỗi lúc đang gõ), rồi kiểm tra lại mỗi lần sửa ô đã báo lỗi.
    if (window.jQuery && jQuery.validator) {
        jQuery.validator.setDefaults({
            onkeyup: function (el) { if (jQuery(el).hasClass('input-validation-error')) jQuery(el).valid(); },
            onfocusout: function (el) { window.appUi.afterPress(function () { if (el.value !== '' || jQuery(el).hasClass('input-validation-error')) jQuery(el).valid(); }); }
        });
    }

    // Trang chủ: các khối hiện dần khi cuộn tới, mỗi khối trong cùng hàng chậm hơn khối trước 60ms.
    if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
        const io = new IntersectionObserver(function (entries) {
            entries.forEach(function (en) {
                if (!en.isIntersecting) return;
                en.target.classList.add('is-in');
                io.unobserve(en.target);
            });
        }, { rootMargin: '0px 0px -8% 0px' });
        document.querySelectorAll('.section-head, .project-card, .feature').forEach(function (el) {
            el.style.setProperty('--i', Math.min(Array.prototype.indexOf.call(el.parentElement.children, el), 5));
            el.classList.add('reveal');
            io.observe(el);
        });
    }

    // Chống bấm gửi hai lần: khoá nút bằng window.appBusy (app.js), tự mở lại khi trang hiện lại (Back, tải lại).
    document.addEventListener('submit', function (e) {
        const form = e.target;
        if (!(form instanceof HTMLFormElement)) return;
        setTimeout(function () {
            if (!e.defaultPrevented) window.appBusy?.set(form);   // kiểm tra dữ liệu chặn gửi thì nút vẫn bấm được
        }, 0);
    });
})();
