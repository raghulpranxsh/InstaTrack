// ── dashboard.js ─────────────────────────────────────────────────────────

let platformChart = null;

async function loadDashboard() {
    await Promise.all([loadKPIs(), loadRecentOrders()]);
}

// ── KPI Cards ─────────────────────────────────────────────────────────────
async function loadKPIs() {
    try {
        const res = await fetch(`${API}/api/analytics/kpis`);
        const d = await res.json();
        renderKPIs(d);
    } catch {
        document.getElementById("kpi-grid").innerHTML =
            `<div class="kpi-card"><p class="empty-state">Could not load KPIs</p></div>`;
    }
}

function renderKPIs(d) {
    document.getElementById("kpi-grid").innerHTML = `
    <div class="kpi-card kpi-orders">
      <span class="kpi-icon">🛍️</span>
      <div class="kpi-value">${d.today_orders}</div>
      <div class="kpi-label">Today's Orders</div>
      <div class="kpi-sublabel">${d.month_total_orders} this month</div>
    </div>
    <div class="kpi-card kpi-revenue">
      <span class="kpi-icon">💰</span>
      <div class="kpi-value">${fmtPrice(d.monthly_revenue)}</div>
      <div class="kpi-label">Monthly Revenue</div>
      <div class="kpi-sublabel">Current month</div>
    </div>
    <div class="kpi-card kpi-pending">
      <span class="kpi-icon">⏳</span>
      <div class="kpi-value">${d.pending_orders}</div>
      <div class="kpi-label">Pending Orders</div>
      <div class="kpi-sublabel">Received + Packed</div>
    </div>
    <div class="kpi-card kpi-rate">
      <span class="kpi-icon">🚀</span>
      <div class="kpi-value">${d.delivery_rate}%</div>
      <div class="kpi-label">Delivery Rate</div>
      <div class="kpi-sublabel">${d.total_customers} customers</div>
    </div>
  `;
}

// ── Recent Orders ─────────────────────────────────────────────────────────
async function loadRecentOrders() {
    try {
        const res = await fetch(`${API}/api/orders?limit=8`);
        const data = await res.json();
        renderRecentOrders(data.orders || []);
        renderStatusOverview(data.orders || []);
        renderPlatformChart(data.orders || []);
    } catch {
        document.getElementById("recent-orders-table").innerHTML =
            `<p class="empty-state">Could not load orders</p>`;
    }
}

function renderRecentOrders(orders) {
    if (!orders.length) {
        document.getElementById("recent-orders-table").innerHTML =
            `<p class="empty-state">No orders yet. Click "Load Sample Data" to populate.</p>`;
        return;
    }
    document.getElementById("recent-orders-table").innerHTML = `
    <table>
      <thead>
        <tr>
          <th>Order</th><th>Customer</th><th>Product</th>
          <th>Price</th><th>Platform</th><th>Status</th><th>Date</th>
        </tr>
      </thead>
      <tbody>
        ${orders.map(o => `
          <tr class="clickable-row" onclick="showOrderModal(${o.id})">
            <td><strong>#${String(o.id).padStart(4, "0")}</strong></td>
            <td>${o.customer?.name || "—"}</td>
            <td>${o.product_name}</td>
            <td>${fmtPrice(o.price * o.quantity)}</td>
            <td>${platformPill(o.platform)}</td>
            <td>${statusPill(o.status)}</td>
            <td>${fmtDate(o.created_at)}</td>
          </tr>`).join("")}
      </tbody>
    </table>`;
}

function renderStatusOverview(orders) {
    const counts = { Received: 0, Packed: 0, Shipped: 0, Delivered: 0 };
    orders.forEach(o => counts[o.status] = (counts[o.status] || 0) + 1);
    const colors = { Received: "var(--status-received)", Packed: "var(--status-packed)", Shipped: "var(--status-shipped)", Delivered: "var(--status-delivered)" };
    document.getElementById("status-overview").innerHTML =
        Object.entries(counts).map(([s, c]) => `
      <div class="status-overview-item">
        <div class="so-count" style="color:${colors[s]}">${c}</div>
        <div class="so-label">${s}</div>
      </div>`).join("");
}

function renderPlatformChart(orders) {
    const ig = orders.filter(o => o.platform === "Instagram").length;
    const wa = orders.filter(o => o.platform === "WhatsApp").length;
    const ctx = document.getElementById("platform-chart");
    if (!ctx) return;
    if (platformChart) platformChart.destroy();
    platformChart = new Chart(ctx, {
        type: "doughnut",
        data: {
            labels: ["Instagram", "WhatsApp"],
            datasets: [{
                data: [ig, wa],
                backgroundColor: ["rgba(225,48,108,0.75)", "rgba(37,211,102,0.75)"],
                borderColor: ["#e1306c", "#25d366"],
                borderWidth: 2,
            }],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { labels: { color: "#8b91a8", font: { family: "Inter", size: 12 } } },
            },
            cutout: "65%",
        },
    });
}
