(function () {

  // ---- payment method toggle ----
  const methodPills  = document.querySelectorAll(".co-method-pill");
  const cardFields   = document.getElementById("card-fields");
  const paypalMsg    = document.getElementById("paypal-msg");
  const hiddenMethod = document.getElementById("hidden-method");

  methodPills.forEach(pill => {
    pill.addEventListener("click", () => {
      methodPills.forEach(p => p.classList.remove("active"));
      pill.classList.add("active");
      const method = pill.dataset.method;
      hiddenMethod.value = method;
      if (method === "paypal") {
        cardFields.style.display  = "none";
        paypalMsg.style.display   = "flex";
      } else {
        cardFields.style.display  = "block";
        paypalMsg.style.display   = "none";
      }
    });
  });

  // ---- card number: format + brand detect ----
  const cardInput = document.getElementById("co-card-number");
  const cardBrand = document.getElementById("co-card-brand");

  const BRANDS = [
    { name: "Amex",       icon: "💳 Amex",      re: /^3[47]/           },
    { name: "Mastercard", icon: "💳 MC",         re: /^5[1-5]|^2[2-7]/ },
    { name: "Visa",       icon: "💳 Visa",       re: /^4/               },
    { name: "Discover",   icon: "💳 Discover",   re: /^6(?:011|5)/      },
  ];

  if (cardInput) {
    cardInput.addEventListener("input", function () {
      let val = this.value.replace(/\D/g, "").slice(0, 16);
      this.value = val.replace(/(.{4})/g, "$1 ").trim();
      const brand = BRANDS.find(b => b.re.test(val));
      cardBrand.textContent = brand ? brand.icon : "💳";
    });
  }

  // ---- expiry auto-format ----
  const expiryInput = document.getElementById("co-expiry");
  if (expiryInput) {
    expiryInput.addEventListener("input", function () {
      let val = this.value.replace(/\D/g, "").slice(0, 4);
      if (val.length >= 3) val = val.slice(0, 2) + " / " + val.slice(2);
      this.value = val;
    });
  }

  // ---- CVC: digits only ----
  const cvcInput = document.getElementById("co-cvc");
  if (cvcInput) {
    cvcInput.addEventListener("input", function () {
      this.value = this.value.replace(/\D/g, "").slice(0, 4);
    });
  }

  // ---- Luhn check ----
  function luhn(num) {
    let sum = 0, alt = false;
    for (let i = num.length - 1; i >= 0; i--) {
      let n = parseInt(num[i], 10);
      if (alt) { n *= 2; if (n > 9) n -= 9; }
      sum += n; alt = !alt;
    }
    return sum % 10 === 0;
  }

  // ---- form validation + submit ----
  const form     = document.getElementById("checkoutForm");
  const errEl    = document.getElementById("co-error");
  const payBtn   = document.getElementById("pay-btn");
  const payLabel = document.getElementById("pay-label");

  form.addEventListener("submit", function (e) {
    errEl.textContent = "";
    const method = hiddenMethod.value;

    // paypal — skip card validation
    if (method === "paypal") {
      payBtn.disabled = true;
      payLabel.textContent = "Redirecting to PayPal…";
      return;
    }

    // card validation
    const email   = document.getElementById("co-email")?.value.trim()   || "";
    const name    = document.getElementById("co-name")?.value.trim()    || "";
    const cardNum = (cardInput?.value || "").replace(/\s/g, "");
    const expiry  = (expiryInput?.value || "").replace(/\s/g, "");
    const cvc     = cvcInput?.value.trim() || "";
    const address = document.getElementById("co-address")?.value.trim() || "";
    const city    = document.getElementById("co-city")?.value.trim()    || "";
    const zip     = document.getElementById("co-zip")?.value.trim()     || "";
    const country = document.getElementById("co-country")?.value        || "";

    if (!/^\S+@\S+\.\S+$/.test(email)) {
      e.preventDefault(); errEl.textContent = "Please enter a valid email."; return;
    }
    if (!name) {
      e.preventDefault(); errEl.textContent = "Please enter your full name."; return;
    }
    if (cardNum.length < 13 || !/^\d+$/.test(cardNum)) {
      e.preventDefault(); errEl.textContent = "Please enter a valid card number."; return;
    }
    if (!luhn(cardNum)) {
      e.preventDefault(); errEl.textContent = "Card number is invalid."; return;
    }
    if (!/^\d{2}\/\d{2}$/.test(expiry)) {
      e.preventDefault(); errEl.textContent = "Please enter a valid expiry (MM / YY)."; return;
    }
    const [mm, yy] = expiry.split("/").map(Number);
    if (new Date(2000 + yy, mm - 1) < new Date()) {
      e.preventDefault(); errEl.textContent = "Your card has expired."; return;
    }
    if (cvc.length < 3) {
      e.preventDefault(); errEl.textContent = "Please enter a valid CVC."; return;
    }
    if (!address || !city || !zip || !country) {
      e.preventDefault(); errEl.textContent = "Please complete your billing address."; return;
    }

    // all good
    payBtn.disabled = true;
    payLabel.textContent = "Processing…";
  });

})();