// ── inbox.js — Message Simulator ─────────────────────────────────────────

const EXAMPLE_MESSAGES = [
    {
        label: "👗 Kurti Order",
        text: "Hi! I want to order the floral kurti in size M. My name is Priya Sharma. Please deliver to 12, MG Road, Bangalore 560001. Price ₹449.",
    },
    {
        label: "👟 Shoes Order",
        text: "Can I get 2 pairs of sneakers in size 8? Interested in buying. Deliver to Flat 5B, Powai Lake Drive, Mumbai 400076. Cost around 1200 rupees.",
    },
    {
        label: "👜 Handbag",
        text: "I'd like to purchase 1 handbag. My address is 45 Anna Nagar, Chennai 600040. Rs 849 right?",
    },
    {
        label: "💬 Non-Order",
        text: "Hey! What are your timings? Do you have cash on delivery?",
    },
    {
        label: "🧥 Hoodie",
        text: "Book 1 casual hoodie XL size for me. name is Ritu. Address: 22, Residency Road Jaipur 302001. ₹699 total.",
    },
];

const messageHistory = [];

function initInbox() {
    const chips = document.getElementById("example-chips");
    if (!chips) return;
    chips.innerHTML = EXAMPLE_MESSAGES.map((ex, i) =>
        `<button class="example-chip" onclick="loadExample(${i})">${ex.label}</button>`
    ).join("");
}

function loadExample(i) {
    const ex = EXAMPLE_MESSAGES[i];
    document.getElementById("msg-text").value = ex.text;
}

async function processMessage() {
    const platform = document.getElementById("msg-platform").value;
    const handle = document.getElementById("msg-handle").value.trim() || "@customer";
    const text = document.getElementById("msg-text").value.trim();

    if (!text) {
        document.getElementById("msg-text").classList.add("error-flash");
        setTimeout(() => document.getElementById("msg-text").classList.remove("error-flash"), 600);
        return;
    }

    const btn = document.getElementById("process-btn");
    btn.innerHTML = `<span>⏳ Processing…</span>`;
    btn.disabled = true;

    try {
        const res = await fetch(`${API}/api/messages/process`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ platform, sender_handle: handle, raw_text: text }),
        });
        const data = await res.json();
        renderExtractionResult(data, text, platform, handle);
        addToHistory(data, text, platform, handle);

        // Update inbox badge
        if (data.is_order) {
            const badge = document.getElementById("inbox-badge");
            badge.style.display = "inline";
            badge.textContent = parseInt(badge.textContent || "0") + 1;
            // Also refresh dashboard
            loadDashboard();
        }
    } catch (err) {
        console.error(err);
    } finally {
        btn.innerHTML = `<span>🤖 Process Message</span>`;
        btn.disabled = false;
    }
}

function renderExtractionResult(data, rawText, platform, handle) {
    const card = document.getElementById("result-card");
    const confBadge = document.getElementById("confidence-badge");
    card.style.display = "block";

    const confPct = Math.round(data.confidence * 100);
    let confClass = "conf-low";
    if (confPct >= 60) confClass = "conf-high";
    else if (confPct >= 30) confClass = "conf-med";

    confBadge.textContent = `${confPct}% confidence`;
    confBadge.className = `confidence-badge ${confClass}`;

    const orderBanner = data.is_order
        ? `<div class="order-created-banner">✅ Order #${String(data.order_id || "").padStart(4, "0")} created successfully!</div>`
        : `<div class="order-created-banner" style="background:rgba(239,68,68,0.1);border-color:rgba(239,68,68,0.25);color:#ef4444;">
        ❌ Not detected as an order — sending help reply</div>`;

    const fields = [
        { label: "Customer Name", val: data.customer_name },
        { label: "Product", val: data.product_name },
        { label: "Quantity", val: data.quantity > 1 ? data.quantity : data.is_order ? "1" : null },
        { label: "Size", val: data.size },
        { label: "Price", val: data.price ? fmtPrice(data.price) : null },
        { label: "Delivery Address", val: data.delivery_address },
    ];

    const fieldsHtml = fields.map(f => `
    <div class="extract-field">
      <div class="extract-label">${f.label}</div>
      <div class="extract-value ${f.val ? "" : "empty"}">${f.val || "Not found"}</div>
    </div>`).join("");

    document.getElementById("extraction-result").innerHTML = `
    ${orderBanner}
    <div class="extraction-grid">${fieldsHtml}</div>`;

    document.getElementById("reply-bubble").textContent = data.auto_reply || "—";
    document.getElementById("autoreply-section").style.display = "block";
}

function addToHistory(data, text, platform, handle) {
    messageHistory.unshift({ data, text, platform, handle, time: new Date() });
    const icon = platform === "Instagram" ? "📸" : "💬";
    const avClass = platform === "Instagram" ? "msg-av-ig" : "msg-av-wa";
    const isOrderTag = data.is_order
        ? `<span class="status-pill status-Received" style="font-size:10.5px">Order ✓</span>`
        : `<span class="status-pill" style="background:rgba(84,90,110,0.2);color:var(--text-muted);font-size:10.5px">Not an order</span>`;

    const list = document.getElementById("message-history-list");
    const emptyEl = list.querySelector("p.empty-state");
    if (emptyEl) emptyEl.remove();

    const item = document.createElement("div");
    item.className = "msg-history-item";
    item.innerHTML = `
    <div class="msg-avatar ${avClass}">${icon}</div>
    <div class="msg-info">
      <div class="msg-meta">
        <span class="msg-handle">${handle}</span>
        ${isOrderTag}
        <span class="msg-time">${fmtDateTime(new Date())}</span>
      </div>
      <div class="msg-text">${text.substring(0, 120)}${text.length > 120 ? "…" : ""}</div>
    </div>`;
    list.prepend(item);
}

// Init chips after DOM ready
window.addEventListener("DOMContentLoaded", initInbox);
