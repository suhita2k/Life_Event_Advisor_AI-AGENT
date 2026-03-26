/**
 * charts.js – Result page chart visualisations
 * Draws pie, bar, line, and gauge charts for analysis results
 */

document.addEventListener('DOMContentLoaded', function () {

    const dataEl = document.getElementById('resultData');
    if (!dataEl) return;

    const income      = parseFloat(dataEl.dataset.income) || 0;
    const expenses    = parseFloat(dataEl.dataset.expenses) || 0;
    const savings     = parseFloat(dataEl.dataset.savings) || 0;
    const loans       = parseFloat(dataEl.dataset.loans) || 0;
    const target      = parseFloat(dataEl.dataset.target) || 0;
    const timeline    = parseInt(dataEl.dataset.timeline) || 1;
    const needed      = parseFloat(dataEl.dataset.monthlyNeeded) || 0;
    const disposable  = parseFloat(dataEl.dataset.disposable) || 0;
    const health      = parseFloat(dataEl.dataset.health) || 0;
    const risk        = parseFloat(dataEl.dataset.risk) || 0;
    const sip         = parseFloat(dataEl.dataset.sip) || 0;

    // ===== 1. Income vs Expenses Pie =====
    const pieCtx = document.getElementById('resultPieChart');
    if (pieCtx) {
        new Chart(pieCtx.getContext('2d'), {
            type: 'doughnut',
            data: {
                labels: ['Expenses', 'Loan EMIs', 'Savings Potential'],
                datasets: [{
                    data: [expenses, loans, disposable],
                    backgroundColor: ['#f87171', '#fbbf24', '#34d399'],
                    borderWidth: 2,
                    borderColor: '#fff'
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { position: 'bottom', labels: { padding: 12, usePointStyle: true } }
                },
                cutout: '60%'
            }
        });
    }

    // ===== 2. Goal Progress Bar =====
    const barCtx = document.getElementById('resultBarChart');
    if (barCtx) {
        new Chart(barCtx.getContext('2d'), {
            type: 'bar',
            data: {
                labels: ['Current Savings', 'Remaining', 'Target'],
                datasets: [{
                    label: 'Amount (₹)',
                    data: [savings, Math.max(target - savings, 0), target],
                    backgroundColor: ['#34d399', '#fbbf24', '#60a5fa'],
                    borderRadius: 8,
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: function(v) { return '₹' + (v/1000) + 'K'; }
                        }
                    }
                }
            }
        });
    }

    // ===== 3. Monthly Projection Line =====
    const lineCtx = document.getElementById('resultLineChart');
    if (lineCtx) {
        const months = Math.min(timeline, 60); // show up to 60 months
        const labels = [];
        const projectedSavings = [];
        const projectedSIP = [];
        let accSaving = savings;
        let accSIP = savings;

        for (let i = 0; i <= months; i++) {
            labels.push('M' + i);
            projectedSavings.push(Math.round(accSaving));
            projectedSIP.push(Math.round(accSIP));
            accSaving += needed;
            accSIP += sip;  // SIP grows differently but simplified here
        }

        new Chart(lineCtx.getContext('2d'), {
            type: 'line',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'Flat Savings',
                        data: projectedSavings,
                        borderColor: '#60a5fa',
                        backgroundColor: 'rgba(96,165,250,0.1)',
                        fill: true,
                        tension: 0.3,
                        pointRadius: 0,
                        borderWidth: 2
                    },
                    {
                        label: 'With SIP Returns',
                        data: projectedSIP,
                        borderColor: '#34d399',
                        backgroundColor: 'rgba(52,211,153,0.1)',
                        fill: true,
                        tension: 0.3,
                        pointRadius: 0,
                        borderWidth: 2
                    },
                    {
                        label: 'Target',
                        data: Array(months + 1).fill(target),
                        borderColor: '#f87171',
                        borderDash: [6, 4],
                        pointRadius: 0,
                        borderWidth: 2,
                        fill: false
                    }
                ]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { position: 'bottom', labels: { padding: 12, usePointStyle: true } }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            callback: function(v) {
                                if (v >= 10000000) return '₹' + (v/10000000).toFixed(1) + 'Cr';
                                if (v >= 100000) return '₹' + (v/100000).toFixed(1) + 'L';
                                if (v >= 1000) return '₹' + (v/1000).toFixed(0) + 'K';
                                return '₹' + v;
                            }
                        }
                    }
                }
            }
        });
    }

    // ===== 4. Risk Meter (semi-doughnut) =====
    const riskCtx = document.getElementById('resultRiskChart');
    if (riskCtx) {
        const riskColor = risk <= 30 ? '#34d399' : risk <= 60 ? '#fbbf24' : '#f87171';
        const riskLabel = risk <= 30 ? 'Safe' : risk <= 60 ? 'Moderate' : 'Risky';

        new Chart(riskCtx.getContext('2d'), {
            type: 'doughnut',
            data: {
                labels: ['Risk', 'Safe'],
                datasets: [{
                    data: [risk, 100 - risk],
                    backgroundColor: [riskColor, '#e2e8f0'],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                circumference: 180,
                rotation: -90,
                cutout: '75%',
                plugins: {
                    legend: { display: false },
                    tooltip: { enabled: false }
                }
            },
            plugins: [{
                id: 'riskCenterText',
                afterDraw: function (chart) {
                    const ctx = chart.ctx;
                    const centerX = (chart.chartArea.left + chart.chartArea.right) / 2;
                    const centerY = chart.chartArea.bottom - 10;
                    ctx.save();
                    ctx.textAlign = 'center';
                    ctx.font = 'bold 24px Inter';
                    ctx.fillStyle = riskColor;
                    ctx.fillText(Math.round(risk) + '%', centerX, centerY);
                    ctx.font = '13px Inter';
                    ctx.fillStyle = '#64748b';
                    ctx.fillText(riskLabel, centerX, centerY + 20);
                    ctx.restore();
                }
            }]
        });
    }
});