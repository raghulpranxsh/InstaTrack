// ── app.js — SPA Router + Global Utilities ────────────────────────────────

const API = "";   // same-origin API

// ── Clock ─────────────────────────────────────────────────────────────────
function updateClock() {
  const el = document.getElementById("topbar-time");
  if (el) el.textContent = new Date().toLocaleString("en-IN", {
    hour: "2-digit", minute: "2-digit", second: "2-digit",
    day: "2-digit", month: "short",
  });
}
setInterval(updateClock, 1000);
updateClock();

// ── Router ────────────────────────────────────────────────────────────────
const PAGE_TITLES = {
  dashboard: "Dashboard",
  inbox: "Message Inbox",
  orders: "Orders",
  analytics: "Analytics",
  storage: "Cloud Storage",
};

function navigateTo(page) {
  document.querySelectorAll(".page").forEach(p => p.classList.remove("active"));
  document.querySelectorAll(".nav-item").forEach(n => n.classList.remove("active"));

  const pageEl = document.getElementById(`page-${page}`);
  if (pageEl) pageEl.classList.add("active");

  const navEl = document.getElementById(`nav-${page}`);
  if (navEl) navEl.classList.add("active");

  document.getElementById("topbar-title").textContent = PAGE_TITLES[page] || page;

  // Close sidebar on mobile
  if (window.innerWidth <= 768) {
    document.getElementById("sidebar").classList.remove("open");
  }

  // Lazy-load page data
  if (page === "dashboard") loadDashboard();
  if (page === "orders") loadOrders();
  if (page === "analytics") loadAnalytics();
  if (page === "storage") loadStorage();
}

document.querySelectorAll("[data-page]").forEach(el => {
  el.addEventListener("click", e => {
    e.preventDefault();
    navigateTo(el.dataset.page);
  });
});

// ── Sidebar Toggle (mobile) ───────────────────────────────────────────────
function toggleSidebar() {
  document.getElementById("sidebar").classList.toggle("open");
}

// ── Modal ─────────────────────────────────────────────────────────────────
function openModal(html) {
  document.getElementById("modal-content").innerHTML = html;
  document.getElementById("modal-overlay").style.display = "flex";
}
function closeModal() {
  document.getElementById("modal-overlay").style.display = "none";
}

// ── Seed Database ─────────────────────────────────────────────────────────
async function seedDatabase() {
  const btn = document.getElementById("seed-btn");
  btn.textContent = "⏳ Loading…";
  btn.disabled = true;
  try {
    const res = await fetch(`${API}/api/seed`, { method: "POST" });
    const data = await res.json();
    btn.textContent = `✅ ${data.message}`;
    setTimeout(() => {
      btn.textContent = "⚡ Load Sample Data";
      btn.disabled = false;
    }, 2500);
    loadDashboard();
  } catch (err) {
    btn.textContent = "❌ Error";
    btn.disabled = false;
  }
}

// ── Helpers ───────────────────────────────────────────────────────────────
function statusPill(status) {
  return `<span class="status-pill status-${status}">${status}</span>`;
}
function platformPill(platform) {
  const icon = platform === "Instagram" ? "📸" : "💬";
  return `<span class="platform-pill platform-${platform}">${icon} ${platform}</span>`;
}
function fmtPrice(p) {
  return `₹${Number(p).toLocaleString("en-IN")}`;
}
function fmtDate(d) {
  return new Date(d).toLocaleDateString("en-IN", { day: "2-digit", month: "short", year: "numeric" });
}
function fmtDateTime(d) {
  return new Date(d).toLocaleString("en-IN", { day: "2-digit", month: "short", hour:"2-digit", minute:"2-digit" });
}

// Init — load dashboard on start
window.addEventListener("DOMContentLoaded", () => loadDashboard());
