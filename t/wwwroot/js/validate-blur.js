// Kiểm tra ô khi rời ô, nhưng đợi nhả chuột để nút sắp bấm không xê dịch (appUi.afterPress trong app.js).
(function ($) {
    'use strict';
    const check = $.validator.defaults.onfocusout;
    $.validator.setDefaults({
        onfocusout: function (el, e) { window.appUi.afterPress(() => check.call(this, el, e)); }
    });
})(jQuery);
