// ── storage.js — Cloud Storage Folder Tree ────────────────────────────────

let storageFolders = [];

async function loadStorage() {
    try {
        const res = await fetch(`${API}/api/storage`);
        storageFolders = await res.json();
        renderFolderTree(storageFolders);
    } catch {
        document.getElementById("folder-tree").innerHTML =
            `<p class="empty-state">Could not load storage.</p>`;
    }
}

function renderFolderTree(folders) {
    const tree = document.getElementById("folder-tree");
    if (!folders.length) {
        tree.innerHTML = `<p class="empty-state">No folders yet. Load sample data or process a message.</p>`;
        return;
    }

    // Group: year → month → folders
    const grouped = {};
    folders.forEach(f => {
        const parts = f.path.split("/");  // ["InstaTrack Drive","Orders","2026","February","#0001_..."]
        const year = parts[2] || "Unknown";
        const month = parts[3] || "Unknown";
        if (!grouped[year]) grouped[year] = {};
        if (!grouped[year][month]) grouped[year][month] = [];
        grouped[year][month].push(f);
    });

    let html = "";
    Object.keys(grouped).sort((a, b) => b - a).forEach(year => {
        html += `<div class="folder-year" onclick="toggleYearNode(this)">📁 ${year}</div>`;
        html += `<div class="year-node">`;
        Object.keys(grouped[year]).forEach(month => {
            html += `<div class="folder-month" onclick="toggleMonthNode(this)">📂 ${month} (${grouped[year][month].length})</div>`;
            html += `<div class="month-node">`;
            grouped[year][month].forEach(f => {
                const folderName = f.path.split("/").pop();
                html += `
          <div class="folder-item" onclick="selectFolder(${f.id})" id="folder-item-${f.id}">
            <span class="folder-icon">📋</span>
            <span title="${f.path}">${folderName}</span>
          </div>`;
            });
            html += `</div>`;
        });
        html += `</div>`;
    });

    tree.innerHTML = html;
}

function toggleYearNode(el) {
    const node = el.nextElementSibling;
    if (node) node.style.display = node.style.display === "none" ? "block" : "none";
}

function toggleMonthNode(el) {
    const node = el.nextElementSibling;
    if (node) node.style.display = node.style.display === "none" ? "block" : "none";
}

function selectFolder(folderId) {
    // Highlight
    document.querySelectorAll(".folder-item").forEach(el => el.classList.remove("selected"));
    const el = document.getElementById(`folder-item-${folderId}`);
    if (el) el.classList.add("selected");

    const folder = storageFolders.find(f => f.id === folderId);
    if (!folder) return;

    const detail = document.getElementById("folder-detail-body");

    const MOCK_FILES = [
        { icon: "📄", name: "order_summary.txt", size: "2.1 KB" },
        { icon: "🖼️", name: "product_image.jpg", size: "148 KB" },
        { icon: "📊", name: "receipt.pdf", size: "45 KB" },
        { icon: "💬", name: "customer_chat.txt", size: "3.8 KB" },
    ];

    detail.innerHTML = `
    <div style="margin-bottom:14px">
      <div style="font-size:11px;color:var(--text-muted);margin-bottom:3px">Full Path</div>
      <div style="font-size:12.5px;color:var(--text-secondary);word-break:break-all">${folder.path}</div>
    </div>

    <div class="modal-fields" style="margin-bottom:14px">
      <div class="modal-field">
        <div class="modal-field-label">👤 Customer</div>
        <div class="modal-field-value">${folder.customer}</div>
      </div>
      <div class="modal-field">
        <div class="modal-field-label">🛍️ Product</div>
        <div class="modal-field-value">${folder.product}</div>
      </div>
      <div class="modal-field">
        <div class="modal-field-label">📋 Order</div>
        <div class="modal-field-value">#${String(folder.order_id).padStart(4, "0")}</div>
      </div>
      <div class="modal-field">
        <div class="modal-field-label">Status</div>
        <div class="modal-field-value">${statusPill(folder.status)}</div>
      </div>
    </div>

    <div style="font-size:12px;color:var(--text-secondary);font-weight:600;margin-bottom:8px">📁 Files</div>
    <div class="folder-files">
      ${MOCK_FILES.map(f => `
        <div class="folder-file">
          <span class="file-icon">${f.icon}</span>
          <span class="file-name">${f.name}</span>
          <span class="file-size">${f.size}</span>
        </div>`).join("")}
    </div>`;
}
