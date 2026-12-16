// Chạy trong <head> trước khi vẽ trang: đặt giao diện sáng/tối, mật độ bảng, trạng thái thanh bên theo lựa chọn
// đã lưu để không nháy trắng, không nhảy bố cục. Tải đồng bộ (không defer) nên phải giữ thật nhỏ.
(function (d) {
    try {
        var c = d.documentElement.classList, ls = window.localStorage;
        var t = ls.getItem('theme') || 'system';
        if (t === 'dark' || (t === 'system' && window.matchMedia('(prefers-color-scheme: dark)').matches)) c.add('dark');
        if (ls.getItem('density') === 'compact') c.add('density-compact');
        var s = ls.getItem('sidebar') || (window.innerWidth < 1280 ? 'collapsed' : 'expanded');
        c.add('sb-' + s, 'sb-instant');
    } catch (e) { /* localStorage bị chặn: dùng mặc định */ }
    // Lọc, phân trang, lưu form tải lại cùng trang: không cho nội dung hiện dần lại mỗi lần (DESIGN_GUIDE 7.1).
    try {
        if (d.referrer && new URL(d.referrer).pathname === location.pathname) d.documentElement.classList.add('same-page');
    } catch (e) { /* referrer không phân tích được: vẫn chạy hiệu ứng */ }
})(document);
