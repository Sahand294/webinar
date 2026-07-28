(function () {

  // ---- confirm on destructive forms ----
  document.addEventListener("submit", function (e) {
    const form = e.target.closest("form[data-confirm]");
    if (!form) return;
    if (!window.confirm(form.dataset.confirm || "Are you sure?")) e.preventDefault();
  });

  let currentPage = 1;

  // ---- render a single tbody row ----
  function statusBadge(status) {
    const map = {
      active:     "badge-green",
      trialing:   "badge-primary",
      canceled:   "badge-red",
      past_due:   "badge-red",
      unpaid:     "badge-red",
      incomplete: "badge-muted",
    };
    const cls   = map[status] || "badge-muted";
    const label = status.replace("_", " ");
    return `<span class="badge-pill ${cls}">${label}</span>`;
  }

  function actionBtn(sub) {
    const csrf = getCsrf();
    if (sub.status === "active" || sub.status === "trialing") {
      return `
        <form method="post" action=""
              data-confirm="Deactivate subscription #${sub.id}?"
              style="display:inline">
          <input type="hidden" name="csrfmiddlewaretoken" value="${csrf}" />
          <input type="hidden" name="subscription_id" value="${sub.id}" />
          <button class="btn btn-danger btn-xs" type="submit">Deactivate</button>
        </form>`;
    }
    return `
      <form method="post" action=""
            data-confirm="Activate subscription #${sub.id}?"
            style="display:inline">
        <input type="hidden" name="csrfmiddlewaretoken" value="${csrf}" />
        <input type="hidden" name="subscription_id" value="${sub.id}" />
        <button class="btn btn-primary btn-xs" type="submit">Activate</button>
      </form>`;
  }

  function renderRow(sub) {
    return `
      <tr data-search="${esc(sub.user)} ${esc(sub.plan)}">
        <td class="mono small">${sub.id}</td>
        <td>${esc(sub.user)}</td>
        <td class="mono small">${esc(sub.plan)}</td>
        <td class="mono small muted">${esc(sub.current_period_start || "—")}</td>
        <td class="mono small muted">${esc(sub.current_period_end   || "—")}</td>
        <td>${statusBadge(sub.status)}</td>
        <td><div class="adm-row-actions">${actionBtn(sub)}</div></td>
      </tr>`;
  }

  // ---- fetch page from view ----
  function loadPage(page) {
    const tbody = document.querySelector("#sub-table tbody");
    if (!tbody) return;
    tbody.innerHTML = `<tr><td colspan="7" class="muted small"
      style="padding:16px">Loading…</td></tr>`;

    fetch(`?load_js=1&page=${page}`, {
      headers: { "X-Requested-With": "XMLHttpRequest" }
    })
      .then(r => r.json())
      .then(data => {
        currentPage     = data.current_page;
        tbody.innerHTML = data.subscriptions.length
          ? data.subscriptions.map(renderRow).join("")
          : `<tr><td colspan="7" class="muted small"
               style="padding:16px">No subscriptions found.</td></tr>`;
        renderPagination(data);
        applySearch();
      })
      .catch(() => {
        tbody.innerHTML = `<tr><td colspan="7"
          style="padding:16px;color:#ff8a7a">Failed to load.</td></tr>`;
      });
  }

  // ---- pagination bar ----
  function renderPagination(data) {
    const bar = document.getElementById("sub-pagination");
    if (!bar) return;
    bar.innerHTML = "";

    const prev = document.createElement("button");
    prev.className   = "btn btn-ghost btn-xs";
    prev.textContent = "← Prev";
    prev.disabled    = !data.has_previous;
    prev.addEventListener("click", () => loadPage(currentPage - 1));

    const info = document.createElement("span");
    info.className   = "mono small muted";
    info.style.margin = "0 10px";
    info.textContent = `Page ${data.current_page} of ${data.total_pages}`;

    const next = document.createElement("button");
    next.className   = "btn btn-ghost btn-xs";
    next.textContent = "Next →";
    next.disabled    = !data.has_next;
    next.addEventListener("click", () => loadPage(currentPage + 1));

    bar.appendChild(prev);
    bar.appendChild(info);
    bar.appendChild(next);
  }

  // ---- live search (client-side on current page) ----
  function applySearch() {
    const q     = (document.getElementById("sub-search")?.value || "").trim().toLowerCase();
    const table = document.getElementById("sub-table");
    if (!table) return;
    table.querySelectorAll("tbody tr").forEach(row => {
      const text = (row.dataset.search || row.textContent).toLowerCase();
      row.classList.toggle("adm-hidden", q.length > 0 && !text.includes(q));
    });
  }

  document.getElementById("sub-search")
    ?.addEventListener("input", applySearch);

  // ---- helpers ----
  function getCsrf() {
    return document.querySelector("[name=csrfmiddlewaretoken]")?.value || "";
  }
  function esc(str) {
    return String(str)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  // ---- boot ----
  loadPage(1);

})();