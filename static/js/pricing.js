(function () {

  const INTERVALS = {
    month:    { multiplier: 1,    label: "monthly",        per: "/ mo", save: null  },
    "3month": { multiplier: 2.85, label: "every 3 months", per: "/ mo", save: "5%"  },
    "6month": { multiplier: 5.4,  label: "every 6 months", per: "/ mo", save: "10%" },
    year:     { multiplier: 9.6,  label: "yearly",         per: "/ mo", save: "20%" },
  };

  function getMonths(iv) {
    if (iv === "3month") return 3;
    if (iv === "6month") return 6;
    if (iv === "year")   return 12;
    return 1;
  }

  let currentInterval = "month";
  let selectedPlan    = null;

  const stepPlan     = document.getElementById("pg-step-plan");
  const stepInterval = document.getElementById("pg-step-interval");
  const subText      = document.getElementById("pg-sub-text");
  const intBtns      = document.querySelectorAll(".pg-int-btn");
  const saveBadge    = document.getElementById("save-badge");
  const backBtn      = document.getElementById("pg-back-btn");

  function updateSummary() {
    if (!selectedPlan) return;

    const iv      = INTERVALS[currentInterval];
    const base    = selectedPlan.basePrice;
    const monthly = currentInterval === "month"
      ? base
      : (base * iv.multiplier / getMonths(currentInterval)).toFixed(2);

    document.getElementById("pg-summary-name").textContent     = selectedPlan.name;
    document.getElementById("pg-summary-currency").textContent = selectedPlan.currency;
    document.getElementById("pg-summary-amount").textContent   = monthly;
    document.getElementById("pg-summary-per").textContent      = iv.per;
    document.getElementById("pg-summary-billed").textContent   = iv.multiplier === 1
      ? "Billed monthly"
      : `Billed ${iv.label} · ${(base * iv.multiplier).toFixed(2)} total`;

    document.getElementById("pg-checkout-cta").href =
      `/subscription/Subscription/${selectedPlan.id}?interval=${currentInterval}`;

    if (iv.save) {
      saveBadge.textContent  = `Save ${iv.save}`;
      saveBadge.style.opacity = "1";
    } else {
      saveBadge.style.opacity = "0";
    }
  }

  function showIntervalStep(planEl) {
    selectedPlan = {
      id:        planEl.dataset.planId,
      name:      planEl.dataset.planName,
      basePrice: parseFloat(planEl.dataset.basePrice),
      currency:  planEl.dataset.currency,
    };

    // reset to monthly each time
    currentInterval = "month";
    intBtns.forEach(b => b.classList.remove("active"));
    document.querySelector('.pg-int-btn[data-interval="month"]').classList.add("active");

    stepPlan.classList.add("pg-hidden");
    stepInterval.classList.remove("pg-hidden");
    if (subText) subText.textContent = `Choose how often you'd like to be billed for ${selectedPlan.name}.`;

    updateSummary();
    stepInterval.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  function showPlanStep() {
    stepInterval.classList.add("pg-hidden");
    stepPlan.classList.remove("pg-hidden");
    if (subText) subText.textContent = "Simple pricing. Cancel any time.";
    selectedPlan = null;
  }

  document.querySelectorAll(".pg-choose-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      showIntervalStep(btn.closest(".pg-card"));
    });
  });

  backBtn.addEventListener("click", showPlanStep);

  intBtns.forEach(btn => {
    btn.addEventListener("click", () => {
      intBtns.forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      currentInterval = btn.dataset.interval;
      updateSummary();
    });
  });

})();