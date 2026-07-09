(function () {

  const form    = document.getElementById("checkoutForm");
  const errEl   = document.getElementById("co-error");
  const payBtn  = document.getElementById("pay-btn");
  const payLabel = document.getElementById("pay-label");

  // ---- card number: auto-format as "1234 5678 9012 3456" ----
  const cardInput = document.getElementById("co-card-number");
  const cardBrand = document.getElementById("co-card-brand");

  const BRANDS = {
    visa:       { pattern: /^4/,             icon: "💳 Visa"       },
    mastercard: { pattern: /^5[1-5]/,        icon: "💳 MC"         },
    amex:       { pattern: /^3[47]/,         icon: "💳 Amex"       },
    discover:   { pattern: /^6(?:011|5)/,    icon: "💳 Discover"   },
  };

  cardInput.addEventListener("input", function () {
    // strip non-digits, insert spaces every 4
    let val = this.value.replace(/\D/g, "").slice(0, 16);
    this.value = val.replace(/(.{4})/g, "$1 ").trim();

    // detect brand
    const raw = val;
    let detected = "💳";
    for (const b of Object.values(BRANDS)) {
      if (b.pattern.test(raw)) { detected = b.icon; break; }
    }
    cardBrand.textContent = detected;
  });

  // ---- expiry: auto-format as "MM / YY" ----
  const expiryInput = document.getElementById("co-expiry");
  expiryInput.addEventListener("input", function () {
    let val = this.value.replace(/\D/g, "").slice(0, 4);
    if (val.length >= 3) val = val.slice(0, 2) + " / " + val.slice(2);
    this.value = val;
  });

  // ---- CVC: numbers only ----
  const cvcInput = document.getElementById("co-cvc");
  cvcInput.addEventListener("input", function () {
    this.value = this.value.replace(/\D/g, "").slice(0, 4);
  });

  // ---- validation + submit ----
  form.addEventListener("submit", function (e) {
    errEl.textContent = "";

    const email   = document.getElementById("co-email").value.trim();
    const name    = document.getElementById("co-name").value.trim();
    const cardNum = cardInput.value.replace(/\s/g, "");
    const expiry  = expiryInput.value.replace(/\s/g, "");
    const cvc     = cvcInput.value.trim();
    const address = document.getElementById("co-address").value.trim();
    const city    = document.getElementById("co-city").value.trim();
    const zip     = document.getElementById("co-zip").value.trim();
    const country = document.getElementById("co-country").value;

    if (!/^\S+@\S+\.\S+$/.test(email)) {
      e.preventDefault(); errEl.textContent = "Please enter a valid email."; return;
    }
    if (!name) {
      e.preventDefault(); errEl.textContent = "Please enter your full name."; return;
    }
    if (cardNum.length < 13 || cardNum.length > 16 || !/^\d+$/.test(cardNum)) {
      e.preventDefault(); errEl.textContent = "Please enter a valid card number."; return;
    }
    if (!luhn(cardNum)) {
      e.preventDefault(); errEl.textContent = "Card number is not valid."; return;
    }
    if (!/^\d{2}\/\d{2}$/.test(expiry)) {
      e.preventDefault(); errEl.textContent = "Please enter a valid expiry (MM / YY)."; return;
    }
    // check expiry not in the past
    const [mm, yy] = expiry.split("/").map(Number);
    const exp = new Date(2000 + yy, mm - 1, 1);
    if (exp < new Date()) {
      e.preventDefault(); errEl.textContent = "Your card has expired."; return;
    }
    if (cvc.length < 3) {
      e.preventDefault(); errEl.textContent = "Please enter a valid CVC."; return;
    }
    if (!address || !city || !zip || !country) {
      e.preventDefault(); errEl.textContent = "Please complete your billing address."; return;
    }

    // all good — disable button to prevent double submit
    payBtn.disabled = true;
    payLabel.textContent = "Processing…";
  });

  // ---- Luhn algorithm (card number check) ----
  function luhn(num) {
    let sum = 0;
    let alt = false;
    for (let i = num.length - 1; i >= 0; i--) {
      let n = parseInt(num[i], 10);
      if (alt) { n *= 2; if (n > 9) n -= 9; }
      sum += n;
      alt = !alt;
    }
    return sum % 10 === 0;
  }

})();