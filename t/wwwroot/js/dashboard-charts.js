// Trang chính: biểu đồ cột tiền thu theo tháng.
// Số liệu nằm trong <script type="application/json" id="dashboard-chart-data"> của trang (khối JSON không chạy nên
// không vướng CSP). Màu lấy theo token.
(function () {
    const holder = document.getElementById('dashboard-chart-data');
    const canvas = document.getElementById('revenueMonthChart');
    if (!holder || !canvas || !window.Chart) return;
    const d = JSON.parse(holder.textContent);
    const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
    const short = v => v >= 1000000 ? (v / 1000000).toLocaleString('vi-VN', { maximumFractionDigits: 1 }) + ' tr' : v.toLocaleString('vi-VN');
    const full = v => v.toLocaleString('vi-VN') + ' đ';

    function draw() {
        const t = window.appTheme.chart();
        Chart.defaults.font.family = t.font;
        Chart.defaults.color = t.text;
        Chart.getChart(canvas)?.destroy();
        new Chart(canvas, {
            type: 'bar',
            data: { labels: d.labels, datasets: [{ label: 'Đã thu', data: d.data, backgroundColor: t.series[0], borderRadius: 2, maxBarThickness: 36 }] },
            options: {
                responsive: true, maintainAspectRatio: false, animation: motion.matches ? false : { duration: 320 },
                plugins: { legend: { display: false }, tooltip: { callbacks: { label: c => full(c.parsed.y) } } },
                scales: { x: { grid: { display: false }, border: { color: t.border } }, y: { ticks: { callback: short, maxTicksLimit: 5 }, grid: { color: t.grid }, border: { display: false } } }
            }
        });
    }
    draw();
    motion.addEventListener('change', draw);
})();
