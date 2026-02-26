// ── orders.js — Orders Table & Detail Modal ───────────────────────────────

let allOrders = [];

async function loadOrders() {
    try {
        const res = await fetch(`${API}/api/orders?limit=200`);
        const data = await res.json();
        allOrders = data.orders || [];
        renderOrdersTable(allOrders);
    } catch {
        document.getElementById("orders-table-wrap").innerHTML =
            `<p class="empty-state">Could not load orders.</p>`;
    }
}

function filterOrders() {
    const search = (document.getElementById("order-search")?.value || "").toLowerCase();
    const status = document.getElementById("order-status-filter")?.value || "";
    const platform = document.getElementById("order-platform-filter")?.value || "";

    const filtered = allOrders.filter(o => {
        const matchSearch = !search ||
            o.product_name.toLowerCase().includes(search) ||
            (o.customer?.name || "").toLowerCase().includes(search) ||
            String(o.id).includes(search);
        const matchStatus = !status || o.status === status;
        const matchPlatform = !platform || o.platform === platform;
        return matchSearch && matchStatus && matchPlatform;
    });
    renderOrdersTable(filtered);
}

function renderOrdersTable(orders) {
    const wrap = document.getElementById("orders-table-wrap");
    if (!orders.length) {
        wrap.innerHTML = `<p class="empty-state">No orders match your filters.</p>`;
        return;
    }
    wrap.innerHTML = `
    <table>
      <thead>
        <tr>
          <th>Order ID</th><th>Customer</th><th>Product</th>
          <th>Size</th><th>Qty</th><th>Total</th>
          <th>Platform</th><th>Status</th><th>Date</th>
        </tr>
      </thead>
      <tbody>
        ${orders.map(o => `
          <tr class="clickable-row" onclick="showOrderModal(${o.id})">
            <td><strong>#${String(o.id).padStart(4, "0")}</strong></td>
            <td>${o.customer?.name || "—"}</td>
            <td>${o.product_name}</td>
            <td>${o.size || "—"}</td>
            <td>${o.quantity}</td>
            <td>${fmtPrice(o.price * o.quantity)}</td>
            <td>${platformPill(o.platform)}</td>
            <td>
              <select class="status-select" onclick="event.stopPropagation()"
                      onchange="updateStatus(${o.id}, this.value)">
                ${["Received", "Packed", "Shipped", "Delivered"].map(s =>
        `<option value="${s}" ${o.status === s ? "selected" : ""}>${s}</option>`
    ).join("")}
              </select>
            </td>
            <td>${fmtDate(o.created_at)}</td>
          </tr>`).join("")}
      </tbody>
    </table>`;
}

async function updateStatus(orderId, newStatus) {
    try {
        await fetch(`${API}/api/orders/${orderId}/status`, {
            method: "PATCH",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ status: newStatus }),
        });
        // Update local array
        const o = allOrders.find(x => x.id === orderId);
        if (o) o.status = newStatus;
    } catch (err) {
        console.error("Failed to update status", err);
    }
}

async function showOrderModal(orderId) {
    try {
        const res = await fetch(`${API}/api/orders/${orderId}`);
        const o = await res.json();
        const customer = o.customer || {};
        openModal(`
      <div class="modal-order-header">
        <div>
          <div style="display:flex;align-items:center;gap:10px">
            <div class="modal-order-id">Order #${String(o.id).padStart(4, "0")}</div>
            ${statusPill(o.status)}
          </div>
          <div style="color:var(--text-muted);font-size:12px;margin-top:4px">${fmtDateTime(o.created_at)}</div>
        </div>
        ${platformPill(o.platform)}
      </div>

      <div class="modal-fields">
        <div class="modal-field">
          <div class="modal-field-label">👤 Customer</div>
          <div class="modal-field-value">${customer.name || "Unknown"}</div>
        </div>
        <div class="modal-field">
          <div class="modal-field-label">📱 Handle</div>
          <div class="modal-field-value">${customer.handle || "—"}</div>
        </div>
        <div class="modal-field">
          <div class="modal-field-label">🛍️ Product</div>
          <div class="modal-field-value">${o.product_name}</div>
        </div>
        <div class="modal-field">
          <div class="modal-field-label">📐 Size</div>
          <div class="modal-field-value">${o.size || "—"}</div>
        </div>
        <div class="modal-field">
          <div class="modal-field-label">🔢 Quantity</div>
          <div class="modal-field-value">${o.quantity}</div>
        </div>
        <div class="modal-field">
          <div class="modal-field-label">💰 Total</div>
          <div class="modal-field-value">${fmtPrice(o.price * o.quantity)}</div>
        </div>
        <div class="modal-field modal-full">
          <div class="modal-field-label">📍 Delivery Address</div>
          <div class="modal-field-value">${o.delivery_address || "Not provided"}</div>
        </div>
      </div>

      <div class="modal-status-controls">
        <label>Update Status</label>
        <select class="select-field" id="modal-status-select"
                onchange="updateStatus(${o.id}, this.value)">
          ${["Received", "Packed", "Shipped", "Delivered"].map(s =>
            `<option value="${s}" ${o.status === s ? "selected" : ""}>${s}</option>`
        ).join("")}
        </select>
      </div>

      ${o.raw_message ? `
        <div style="margin-bottom:6px;font-size:12px;color:var(--text-secondary);font-weight:600">📩 Original Message</div>
        <div class="modal-raw-msg">${o.raw_message}</div>` : ""}

      ${o.auto_reply ? `
        <div class="modal-reply">
          <h4>📤 Auto-Reply Sent</h4>
          <div class="reply-bubble">${o.auto_reply}</div>
        </div>` : ""}
    `);
    } catch (err) {
        console.error(err);
    }
}
