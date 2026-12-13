(function () {

  // ---- confirm on destructive/status-changing forms ----
  document.addEventListener("submit", function (e) {
    const form = e.target.closest("form[data-confirm]");
    if (!form) return;
    if (!window.confirm(form.dataset.confirm || "Are you sure?")) e.preventDefault();
  });

  // ---- pagination state ----
  let currentPage = 1;

  // ---- render a single tbody row from a plan object ----
  function renderRow(plan) {
    const statusBadge = plan.is_active
      ? `<span class="badge-pill badge-green">Active</span>`
      : `<span class="badge-pill badge-red">Inactive</span>`;

    const editBtn = `<button type="button" class="btn btn-ghost btn-xs js-edit-plan"
        data-id="${plan.id}"
        data-name="${escHtml(plan.name)}"
        data-description="${escHtml(plan.description || "")}"
        data-price="${plan.price}"
        data-currency="${escHtml(plan.currency)}"
        data-interval="${escHtml(plan.interval)}"
        data-features="${escHtml(plan.benefit || "")}"
        data-is-active="${plan.is_active ? "1" : "0"}">
        Edit
      </button>`;

    const statusForm = plan.is_active
      ? `<form method="post" action="/admin/deactivate_plan/${plan.id}"
              data-confirm="Deactivate plan “${escHtml(plan.name)}”? Existing subscribers keep it until it ends, but no one new can pick it."
              style="display:inline">
           <input type="hidden" name="csrfmiddlewaretoken" value="${getCsrf()}" />
           <input type="hidden" name="plan_id" value="${plan.id}" />
           <button class="btn btn-danger btn-xs" type="submit">Deactivate</button>
         </form>`
      : `<form method="post" action="/admin/activate_plan/${plan.id}"
              data-confirm="Activate plan “${escHtml(plan.name)}”?"
              style="display:inline">
           <input type="hidden" name="csrfmiddlewaretoken" value="${getCsrf()}" />
           <input type="hidden" name="plan_id" value="${plan.id}" />
           <button class="btn btn-primary btn-xs" type="submit">Activate</button>
         </form>`;

    const deleteForm = `<form method="post" action="/admin/delete_plan/${plan.id}"
              data-confirm="Permanently delete plan “${escHtml(plan.name)}”? This cannot be undone."
              style="display:inline">
           <input type="hidden" name="csrfmiddlewaretoken" value="${getCsrf()}" />
           <input type="hidden" name="plan_id" value="${plan.id}" />
           <button class="btn btn-ghost btn-xs btn-danger" type="submit">Delete</button>
         </form>`;

    return `<tr data-search="${escHtml(plan.name)}">
      <td class="mono small">${plan.id}</td>
      <td>${escHtml(plan.name)}</td>
      <td class="mono small">${escHtml(plan.currency)} ${plan.price}</td>
      <td class="mono small muted">${escHtml(plan.interval_display || plan.interval)}</td>

      <td>${statusBadge}</td>
      <td><div class="adm-row-actions">${editBtn}${statusForm}</div></td>
    </tr>`;
  }

  // ---- fetch a page and re-render table ----
  function loadPage(page) {
    const tbody = document.querySelector("#plan-table tbody");
    if (!tbody) return;
    tbody.innerHTML = `<tr><td colspan="7" class="muted small" style="padding:16px">Loading…</td></tr>`;

    fetch(`?load_js=1&page=${page}`)
      .then(r => r.json())
      .then(data => {
        currentPage = data.current_page;
        tbody.innerHTML = data.plans.length
          ? data.plans.map(renderRow).join("")
          : `<tr><td colspan="7" class="muted small" style="padding:16px">No plans found.</td></tr>`;
        renderPagination(data);
        applySearch();
      })
      .catch(() => {
        tbody.innerHTML = `<tr><td colspan="7" class="muted small" style="padding:16px;color:#ff8a7a">Failed to load plans.</td></tr>`;
      });
  }

  // ---- pagination controls ----
  function renderPagination(data) {
    let bar = document.getElementById("plan-pagination");
    if (!bar) {
      bar = document.createElement("div");
      bar.id = "plan-pagination";
      bar.className = "adm-pagination";
      const card = document.querySelector(".adm-table-card");
      if (card) card.appendChild(bar);
    }

    bar.innerHTML = "";

    const prev = document.createElement("button");
    prev.className = "btn btn-ghost btn-xs";
    prev.textContent = "← Prev";
    prev.disabled = !data.has_previous;
    prev.addEventListener("click", () => loadPage(currentPage - 1));

    const info = document.createElement("span");
    info.className = "mono small muted";
    info.style.margin = "0 10px";
    info.textContent = `Page ${data.current_page} of ${data.total_pages}`;

    const next = document.createElement("button");
    next.className = "btn btn-ghost btn-xs";
    next.textContent = "Next →";
    next.disabled = !data.has_next;
    next.addEventListener("click", () => loadPage(currentPage + 1));

    bar.appendChild(prev);
    bar.appendChild(info);
    bar.appendChild(next);
  }

  // ---- live search ----
  function applySearch() {
    const search = document.getElementById("plan-search");
    const table  = document.getElementById("plan-table");
    if (!search || !table) return;
    const q = search.value.trim().toLowerCase();
    table.querySelectorAll("tbody tr").forEach(row => {
      const text = (row.dataset.search || row.textContent).toLowerCase();
      row.classList.toggle("adm-hidden", q.length > 0 && !text.includes(q));
    });
  }

  const searchEl = document.getElementById("plan-search");
  if (searchEl) searchEl.addEventListener("input", applySearch);

  // ---- helpers ----
  function getCsrf() {
    const el = document.querySelector("[name=csrfmiddlewaretoken]");
    return el ? el.value : "";
  }
  function escHtml(str) {
    return String(str).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
  }

  // ==================================================================
  // MODALS — Edit plan + New plan
  // ==================================================================

  const editOverlay = document.getElementById("edit-plan-overlay");
  const editForm     = document.getElementById("edit-plan-form");

  const editFields = {
    id:            document.getElementById("edit-plan-id"),
    name:          document.getElementById("edit-plan-name"),
    description:   document.getElementById("edit-plan-description"),
    price:         document.getElementById("edit-plan-price"),
    currency:      document.getElementById("edit-plan-currency"),
    interval:      document.getElementById("edit-plan-interval"),
    features:      document.getElementById("edit-plan-features"),
    active:        document.getElementById("edit-plan-active"),
  };

  const newOverlay = document.getElementById("new-plan-overlay");
  const newBtn     = document.getElementById("new-plan-btn");

  function openModal(overlay) {
    if (overlay) overlay.classList.remove("adm-hidden");
  }
  function closeModal(overlay) {
    if (overlay) overlay.classList.add("adm-hidden");
  }

  // open Edit modal from any row's "Edit" button (delegated — works for
  // both server-rendered rows and JS-rendered rows after loadPage())
  document.addEventListener("click", function (e) {
    const btn = e.target.closest(".js-edit-plan");
    if (!btn || !editOverlay) return;

    editFields.id.value          = btn.dataset.id || "";
    editFields.name.value        = btn.dataset.name || "";
    editFields.description.value = btn.dataset.description || "";
    editFields.price.value       = btn.dataset.price || "";
    if (btn.dataset.currency) editFields.currency.value = btn.dataset.currency.toUpperCase();
    if (btn.dataset.interval) editFields.interval.value = btn.dataset.interval;
    editFields.features.value      = btn.dataset.features || "";
    editFields.active.checked      = btn.dataset.isActive === "1";

    editForm.action = `/admin/update_plan/${btn.dataset.id}`;

    openModal(editOverlay);
  });

  // open New-plan modal
  if (newBtn) {
    newBtn.addEventListener("click", () => openModal(newOverlay));
  }

  // close on Cancel button, backdrop click, or Escape
  document.addEventListener("click", function (e) {
    if (e.target.classList && e.target.classList.contains("js-close-modal")) {
      closeModal(e.target.closest(".adm-modal-overlay"));
      return;
    }
    if (e.target.classList && e.target.classList.contains("adm-modal-overlay")) {
      closeModal(e.target);
    }
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") {
      closeModal(editOverlay);
      closeModal(newOverlay);
    }
  });

  // ---- kick off ----
  loadPage(1);

})();