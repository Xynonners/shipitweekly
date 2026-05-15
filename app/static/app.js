const state = {
  categories: [],
  allSummaries: [],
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

function getReadingTime(content) {
  const words = content.split(/\s+/).length;
  const minutes = Math.ceil(words / 200);
  return `${minutes} min read`;
}

function summaryMarkup(summary) {
  return `
    <h3>${escapeHtml(summary.title)}</h3>
    <div class="meta">
      <span class="category-pill">${escapeHtml(summary.category.name)}</span>
      <span class="date">${formatDate(summary.published_at || summary.created_at)}</span>
      <span class="reading-time">${getReadingTime(summary.content)}</span>
    </div>
    <p>${escapeHtml(summary.content)}</p>
  `;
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
  $("#category").insertAdjacentHTML("beforeend", options);
  $("#stat-categories").textContent = state.categories.length;
}

async function loadLatest() {
  const latest = await request("/api/summaries/latest");
  const target = $("#latest-summary");
  if (!latest) {
    target.textContent = "No summaries have been published yet.";
    target.className = "summary-card featured empty-state";
    return;
  }
  target.innerHTML = summaryMarkup(latest);
  target.className = "summary-card featured";
}

async function loadSummaries() {
  const params = new URLSearchParams();
  const search = $("#search").value.trim();
  const category = $("#category").value;
  if (search) params.set("search", search);
  if (category) params.set("category", category);

  const summaries = await request(`/api/summaries?${params.toString()}`);
  state.allSummaries = summaries;
  const list = $("#summary-list");
  if (!summaries.length) {
    $("#archive-count").textContent = "No matching summaries. Try a broader keyword.";
    list.innerHTML = `<div class="empty-state">No results found. Try a different search or category.</div>`;
    return;
  }
  $("#archive-count").textContent = `Showing ${summaries.length} published ${
    summaries.length === 1 ? "summary" : "summaries"
  }.`;
  list.innerHTML = summaries
    .map((summary) => `<article class="summary-card">${summaryMarkup(summary)}</article>`)
    .join("");
}

async function loadStats() {
  try {
    const stats = await request("/api/stats");
    $("#stat-summaries").textContent = stats.summaries;
    $("#stat-subscribers").textContent = stats.subscribers;
  } catch {
    $("#stat-summaries").textContent = "—";
    $("#stat-subscribers").textContent = "—";
  }
}

async function handleEmailForm(event, path, inputSelector) {
  event.preventDefault();
  const email = $(inputSelector).value;
  try {
    const result = await request(path, {
      method: "POST",
      body: JSON.stringify({ email }),
    });
    setStatus("#subscription-status", result.message);
    event.target.reset();
  } catch (error) {
    setStatus("#subscription-status", error.message, true);
  }
}

function bindEvents() {
  $("#filters").addEventListener("submit", (event) => {
    event.preventDefault();
    loadSummaries();
  });
  $("#subscribe-form").addEventListener("submit", (event) =>
    handleEmailForm(event, "/api/subscriptions", "#subscribe-email"),
  );
  $("#unsubscribe-form").addEventListener("submit", (event) =>
    handleEmailForm(event, "/api/unsubscribe", "#unsubscribe-email"),
  );
}

async function init() {
  bindEvents();
  try {
    await loadCategories();
    await Promise.all([loadLatest(), loadSummaries(), loadStats()]);
  } catch (error) {
    console.error(error);
  }
}

init();
