// Bảng điều khiển: vẽ biểu đồ tiền thu theo tháng và cơ cấu khoản thu.
// Số liệu nằm trong <script type="application/json" id="dashboard-chart-data"> của trang (khối JSON không chạy nên
// không vướng CSP). Màu lấy theo token.
(function () {
    const holder = document.getElementById('dashboard-chart-data');
    if (!holder || !window.Chart) return;
    const d = JSON.parse(holder.textContent);
    const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
    const fmtVN = v => v >= 1000000 ? (v / 1000000).toLocaleString('vi-VN', { maximumFractionDigits: 1 }) + ' tr' : v >= 1000 ? (v / 1000).toFixed(0) + ' k' : v;
    const fmtFull = v => new Intl.NumberFormat('vi-VN').format(v) + ' đ';

    function draw() {
        const t = window.appTheme.chart();
        Chart.defaults.font.family = t.font;
        Chart.defaults.color = t.text;
        const animation = motion.matches ? false : { duration: 320 };

        const monthCanvas = document.getElementById('revenueMonthChart');
        if (monthCanvas) {
            Chart.getChart(monthCanvas)?.destroy();
            new Chart(monthCanvas, {
                type: 'bar',
                data: {
                    labels: d.labels,
                    datasets: [
                        { label: 'Đã thu', data: d.data, backgroundColor: t.series[0], borderRadius: 4, maxBarThickness: 28, order: 2 },
                        { label: 'Trung bình tháng có thu', data: d.data.map(() => d.avg), type: 'line', borderColor: t.text, borderDash: [4, 4], borderWidth: 1.5, pointRadius: 0, fill: false, order: 1 }
                    ]
                },
                options: {
                    responsive: true, maintainAspectRatio: false, animation,
                    plugins: { legend: { position: 'bottom', labels: { boxWidth: 10, boxHeight: 10, usePointStyle: true } }, tooltip: { callbacks: { label: c => c.dataset.label + ': ' + fmtFull(c.parsed.y) } } },
                    scales: { x: { grid: { display: false }, border: { color: t.border } }, y: { ticks: { callback: fmtVN }, grid: { color: t.grid }, border: { display: false } } }
                }
            });
        }

        const brkCanvas = document.getElementById('breakdownChart');
        if (brkCanvas) {
            Chart.getChart(brkCanvas)?.destroy();
            new Chart(brkCanvas, {
                type: 'doughnut',
                data: { labels: ['Phí quản lý', 'Điện / nước', 'Gửi xe & khác'], datasets: [{ data: d.parts, backgroundColor: t.series.slice(0, 3), borderWidth: 2, borderColor: t.card }] },
                options: {
                    responsive: true, maintainAspectRatio: false, cutout: '64%', animation,
                    plugins: { legend: { display: false }, tooltip: { callbacks: { label: c => c.label + ': ' + fmtFull(c.parsed) } } }
                }
            });
        }
    }
    draw();
    motion.addEventListener('change', draw);
})();
