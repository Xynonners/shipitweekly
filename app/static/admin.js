const state = {
  categories: [],
  adminSummaries: [],
};

const $ = (selector) => document.querySelector(selector);

async function request(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });

  if (response.status === 204) {
    return null;
  }

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail || "Request failed");
  }
  return data;
}

function formatDate(value) {
  if (!value) return "Draft";
  const date = new Date(value);
  const now = new Date();
  const diffMs = now - date;
  const diffHours = Math.floor(diffMs / (1000 * 60 * 60));
  const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24));

  if (diffHours < 1) return "Just now";
  if (diffHours < 24) return `${diffHours}h ago`;
  if (diffDays < 7) return `${diffDays}d ago`;
  return new Intl.DateTimeFormat(undefined, { dateStyle: "medium" }).format(date);
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function setStatus(selector, message, isError = false) {
  const element = $(selector);
  if (!element) return;
  element.textContent = message;
  element.className = "status-text";
  if (isError) element.classList.add("error");
  else if (message) element.classList.add("success");
}

async function loadCategories() {
  state.categories = await request("/api/categories");
  const options = state.categories
    .map((category) => `<option value="${category.id}">${escapeHtml(category.name)}</option>`)
    .join("");
  $("#summary-category").innerHTML = `<option value="">Select category</option>` + options;
}

async function checkAdminSession() {
  try {
    await request("/api/admin/me");
    showAdminWorkspace(true);
    await loadAdminSummaries();
  } catch {
    showAdminWorkspace(false);
  }
}

function showAdminWorkspace(isLoggedIn) {
  $("#login-form").classList.toggle("hidden", isLoggedIn);
  $("#admin-workspace").classList.toggle("hidden", !isLoggedIn);
  $("#logout-button").classList.toggle("hidden", !isLoggedIn);
}

async function login(event) {
  event.preventDefault();
  try {
    await request("/api/admin/login", {
      method: "POST",
      body: JSON.stringify({
        username: $("#admin-username").value,
        password: $("#admin-password").value,
      }),
    });
    setStatus("#login-status", "");
    showAdminWorkspace(true);
    await loadAdminSummaries();
  } catch (error) {
    setStatus("#login-status", error.message, true);
  }
}

async function logout() {
  await request("/api/admin/logout", { method: "POST" });
  showAdminWorkspace(false);
}

function resetSummaryForm() {
  $("#summary-form").reset();
  $("#summary-id").value = "";
  setStatus("#admin-status", "");
}

async function saveSummary(event) {
  event.preventDefault();
  const id = $("#summary-id").value;
  const payload = {
    title: $("#summary-title").value,
    content: $("#summary-content").value,
    category_id: Number($("#summary-category").value),
    published: $("#summary-published").checked,
  };

  try {
    await request(id ? `/api/admin/summaries/${id}` : "/api/admin/summaries", {
      method: id ? "PUT" : "POST",
      body: JSON.stringify(payload),
    });
    setStatus("#admin-status", "Summary saved successfully.");
    resetSummaryForm();
    await loadAdminSummaries();
  } catch (error) {
    setStatus("#admin-status", error.message, true);
  }
}

async function loadAdminSummaries() {
  state.adminSummaries = await request("/api/admin/summaries");
  const list = $("#admin-summary-list");
  if (!state.adminSummaries.length) {
    list.innerHTML = `<div class="empty-state">No summaries yet.</div>`;
    return;
  }

  list.innerHTML = state.adminSummaries
    .map(
      (summary) => `
        <div class="admin-item">
          <div class="admin-item-info">
            <strong>${escapeHtml(summary.title)}</strong>
            <div class="admin-item-meta">
              <span class="category-pill">${escapeHtml(summary.category.name)}</span>
              <span>${summary.published ? "Published" : "Draft"}</span>
              <span>${formatDate(summary.published_at || summary.created_at)}</span>
            </div>
          </div>
          <div class="admin-item-actions">
            <button class="btn btn-ghost btn-sm" type="button" data-edit="${summary.id}">Edit</button>
            <button class="btn btn-danger btn-sm" type="button" data-delete="${summary.id}">Delete</button>
          </div>
        </div>
      `,
    )
    .join("");
}

function editSummary(id) {
  const summary = state.adminSummaries.find((item) => item.id === Number(id));
  if (!summary) return;
  $("#summary-id").value = summary.id;
  $("#summary-title").value = summary.title;
  $("#summary-content").value = summary.content;
  $("#summary-category").value = summary.category.id;
  $("#summary-published").checked = summary.published;
  $("#summary-title").focus();
  $("#summary-form").scrollIntoView({ behavior: "smooth", block: "start" });
}

async function deleteSummary(id) {
  if (!confirm("Delete this summary?")) return;
  try {
    await request(`/api/admin/summaries/${id}`, { method: "DELETE" });
    await loadAdminSummaries();
  } catch (error) {
    setStatus("#admin-status", error.message, true);
  }
}

async function sendDigest() {
  try {
    const result = await request("/api/admin/digests/send", { method: "POST" });
    const mode = result.dry_run ? "dry-run" : "sent";
    setStatus("#admin-status", `Digest ${mode}: ${result.sent} active subscriber(s).`);
  } catch (error) {
    setStatus("#admin-status", error.message, true);
  }
}

function bindEvents() {
  $("#login-form").addEventListener("submit", login);
  $("#logout-button").addEventListener("click", logout);
  $("#summary-form").addEventListener("submit", saveSummary);
  $("#reset-summary-form").addEventListener("click", resetSummaryForm);
  $("#send-digest").addEventListener("click", sendDigest);
  $("#admin-summary-list").addEventListener("click", (event) => {
    const editId = event.target.closest("[data-edit]")?.dataset.edit;
    const deleteId = event.target.closest("[data-delete]")?.dataset.delete;
    if (editId) editSummary(editId);
    if (deleteId) deleteSummary(deleteId);
  });
}

async function init() {
  bindEvents();
  try {
    await loadCategories();
    await checkAdminSession();
  } catch (error) {
    console.error(error);
  }
}

init();
