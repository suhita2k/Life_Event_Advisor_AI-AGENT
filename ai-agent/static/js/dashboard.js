/**
 * dashboard.js – Dashboard charts and interactivity
 * Uses Chart.js for data visualisation
 */

document.addEventListener('DOMContentLoaded', function () {

    const dataEl = document.getElementById('chartData');
    if (!dataEl) return;

    const income   = parseFloat(dataEl.dataset.income) || 0;
    const expenses = parseFloat(dataEl.dataset.expenses) || 0;
    const savings  = parseFloat(dataEl.dataset.savings) || 0;
    const loans    = parseFloat(dataEl.dataset.loans) || 0;
    const health   = parseFloat(dataEl.dataset.health) || 0;
    const risk     = parseFloat(dataEl.dataset.risk) || 0;

    // Skip charts if no income data
    if (income <= 0) return;

    const disposable = Math.max(income - expenses - loans, 0);

    // ===== Income Breakdown Doughnut =====
    const pieCtx = document.getElementById('incomeChart');
    if (pieCtx) {
        new Chart(pieCtx.getContext('2d'), {
            type: 'doughnut',
            data: {
                labels: ['Expenses', 'Loan EMIs', 'Available'],
                datasets: [{
                    data: [expenses, loans, disposable],
                    backgroundColor: ['#f87171', '#fbbf24', '#34d399'],
                    borderWidth: 2,
                    borderColor: '#ffffff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: { padding: 16, usePointStyle: true }
                    }
                },
                cutout: '65%'
            }
        });
    }

    // ===== Financial Health Gauge =====
    const healthCtx = document.getElementById('healthChart');
    if (healthCtx) {
        new Chart(healthCtx.getContext('2d'), {
            type: 'doughnut',
            data: {
                labels: ['Health Score', 'Remaining'],
                datasets: [{
                    data: [health, 100 - health],
                    backgroundColor: [
                        health >= 60 ? '#34d399' : health >= 40 ? '#fbbf24' : '#f87171',
                        '#e2e8f0'
                    ],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                circumference: 180,
                rotation: -90,
                cutout: '75%',
                plugins: {
                    legend: { display: false },
                    tooltip: { enabled: false }
                }
            },
            plugins: [{
                id: 'centerText',
                afterDraw: function (chart) {
                    const ctx = chart.ctx;
                    const centerX = (chart.chartArea.left + chart.chartArea.right) / 2;
                    const centerY = chart.chartArea.bottom - 10;
                    ctx.save();
                    ctx.textAlign = 'center';
                    ctx.font = 'bold 28px Inter';
                    ctx.fillStyle = '#1e293b';
                    ctx.fillText(Math.round(health), centerX, centerY);
                    ctx.font = '12px Inter';
                    ctx.fillStyle = '#64748b';
                    ctx.fillText('out of 100', centerX, centerY + 18);
                    ctx.restore();
                }
            }]
        });
    }
});