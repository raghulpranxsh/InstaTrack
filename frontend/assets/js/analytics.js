// ── analytics.js — Charts & Monthly Reports ───────────────────────────────

let revenueChart = null;
let statusChart = null;

function initAnalyticsControls() {
    const yearSel = document.getElementById("analytics-year");
    if (!yearSel || yearSel.options.length > 0) return;
    const now = new Date();
    for (let y = now.getFullYear(); y >= now.getFullYear() - 2; y--) {
        const opt = document.createElement("option");
        opt.value = y; opt.textContent = y;
        if (y === now.getFullYear()) opt.selected = true;
        yearSel.appendChild(opt);
    }
    document.getElementById("analytics-month").value = now.getMonth() + 1;
}

async function loadAnalytics() {
    initAnalyticsControls();
    const year = document.getElementById("analytics-year")?.value || new Date().getFullYear();
    const month = document.getElementById("analytics-month")?.value || new Date().getMonth() + 1;

    try {
        const [summaryRes, revenueRes] = await Promise.all([
            fetch(`${API}/api/analytics/monthly?year=${year}&month=${month}`),
            fetch(`${API}/api/analytics/revenue?year=${year}&month=${month}`),
        ]);
        const summary = await summaryRes.json();
        const revenue = await revenueRes.json();

        renderAnalyticsKPIs(summary);
        renderRevenueChart(revenue);
        renderStatusChart(summary.status_breakdown || {});
        renderTopProducts(summary.top_products || []);
    } catch (err) {
        console.error("Analytics load error", err);
    }
}

function renderAnalyticsKPIs(s) {
    document.getElementById("analytics-kpis").innerHTML = `
    <div class="kpi-card kpi-orders">
      <span class="kpi-icon">📦</span>
      <div class="kpi-value">${s.total_orders}</div>
      <div class="kpi-label">Total Orders</div>
    </div>
    <div class="kpi-card kpi-revenue">
      <span class="kpi-icon">💸</span>
      <div class="kpi-value">${fmtPrice(s.total_revenue)}</div>
      <div class="kpi-label">Total Revenue</div>
    </div>
    <div class="kpi-card kpi-pending">
      <span class="kpi-icon">🧾</span>
      <div class="kpi-value">${fmtPrice(s.avg_order_value)}</div>
      <div class="kpi-label">Avg Order Value</div>
    </div>
    <div class="kpi-card kpi-rate">
      <span class="kpi-icon">✅</span>
      <div class="kpi-value">${s.status_breakdown?.Delivered || 0}</div>
      <div class="kpi-label">Delivered</div>
    </div>`;
}

function renderRevenueChart(data) {
    const ctx = document.getElementById("revenue-chart");
    if (!ctx) return;
    if (revenueChart) revenueChart.destroy();

    const labels = data.map(d => {
        const dt = new Date(d.date);
        return dt.getDate() === 1 || dt.getDay() === 0
            ? dt.toLocaleDateString("en-IN", { day: "2-digit", month: "short" })
            : dt.getDate();
    });

    revenueChart = new Chart(ctx, {
        type: "line",
        data: {
            labels,
            datasets: [{
                label: "Revenue (₹)",
                data: data.map(d => d.revenue),
                borderColor: "#7c5cfc",
                backgroundColor: "rgba(124,92,252,0.12)",
                borderWidth: 2.5,
                fill: true,
                tension: 0.4,
                pointRadius: 3,
                pointBackgroundColor: "#7c5cfc",
            }],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: ctx => `₹${ctx.parsed.y.toLocaleString("en-IN")} · ${data[ctx.dataIndex].orders} orders`,
                    },
                },
            },
            scales: {
                x: {
                    ticks: { color: "#545a6e", font: { size: 10 }, maxTicksLimit: 10 },
                    grid: { color: "rgba(255,255,255,0.04)" },
                },
                y: {
                    ticks: {
                        color: "#545a6e",
                        font: { size: 10 },
                        callback: v => `₹${Number(v).toLocaleString("en-IN")}`,
                    },
                    grid: { color: "rgba(255,255,255,0.04)" },
                },
            },
        },
    });
}

function renderStatusChart(breakdown) {
    const ctx = document.getElementById("status-chart");
    if (!ctx) return;
    if (statusChart) statusChart.destroy();

    const labels = Object.keys(breakdown);
    const values = Object.values(breakdown);
    const colors = {
        Received: "rgba(245,158,11,0.75)",
        Packed: "rgba(59,130,246,0.75)",
        Shipped: "rgba(168,85,247,0.75)",
        Delivered: "rgba(34,197,94,0.75)",
    };

    statusChart = new Chart(ctx, {
        type: "doughnut",
        data: {
            labels,
            datasets: [{
                data: values,
                backgroundColor: labels.map(l => colors[l] || "#666"),
                borderWidth: 2,
                borderColor: "#13161e",
            }],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { labels: { color: "#8b91a8", font: { family: "Inter", size: 11 } } },
            },
            cutout: "60%",
        },
    });
}

function renderTopProducts(products) {
    const max = products[0]?.count || 1;
    document.getElementById("top-products-list").innerHTML = products.length
        ? products.map((p, i) => `
        <div class="top-product-item">
          <div class="tp-rank">${i + 1}</div>
          <div style="flex:1">
            <div class="tp-name">${p.name}</div>
            <div class="tp-bar-wrap">
              <div class="tp-bar" style="width:${Math.round((p.count / max) * 100)}%"></div>
            </div>
          </div>
          <div class="tp-count">${p.count} sold · ${fmtPrice(p.revenue)}</div>
        </div>`).join("")
        : `<p class="empty-state">No orders this month</p>`;
}

// Init year/month dropdowns on DOMContentLoaded
window.addEventListener("DOMContentLoaded", initAnalyticsControls);
