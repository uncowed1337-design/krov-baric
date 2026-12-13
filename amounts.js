// KROV — the counter, the progress bar, and the quick-amount chips.
//
// The amount chips rewrite the wallet deep link so the sum is prefilled in the
// wallet. That needs a euro→coin rate, so the rates arrive from /api/total
// alongside the total. Stablecoins are 1:1.
(() => {
  "use strict";

  const isSr = (document.documentElement.lang || "en").toLowerCase().startsWith("sr");
  const GOAL = Number(document.getElementById("bar")?.getAttribute("aria-valuemax") || 0);

  /* ---------- money ---------- */

  const money = new Intl.NumberFormat(isSr ? "sr-RS" : "en-US", {
    style: "currency",
    currency: "EUR",
    maximumFractionDigits: 0,
  });

  const raised = document.getElementById("raised");
  const fill = document.getElementById("fill");
  const bar = document.getElementById("bar");

  let rates = { SOL: 0, ETH: 0, BNB: 0, BTC: 0, USDT: 1, USDC: 1 };

  const paint = (usd) => {
    const eur = usd; // EUR≈USD for the scale this page works at
    if (raised) raised.textContent = money.format(eur);
    const pct = GOAL > 0 ? Math.min(100, (eur / GOAL) * 100) : 0;
    if (fill) fill.style.width = pct.toFixed(2) + "%";
    if (bar) bar.setAttribute("aria-valuenow", String(Math.round(eur)));
  };

  /* ---------- amounts ---------- */

  const give = document.querySelector(".give");
  const line = document.querySelector(".amountline");
  const chips = [...document.querySelectorAll(".chip")];

  const SENDING = isSr ? "Šaljete" : "Sending";

  const build = (btn, kind, base, eur) => {
    if (!eur) {
      btn.setAttribute("href", base);
      return null;
    }
    switch (kind) {
      case "sol": {
        const amt = eur / (rates.SOL || 0);
        if (!Number.isFinite(amt) || amt <= 0) return `${SENDING} ${eur} € SOL`;
        btn.setAttribute("href", `${base}&amount=${amt.toFixed(6)}`);
        return `${SENDING} ${amt.toFixed(4)} SOL`;
      }
      case "soltoken": {
        const amt = eur / (rates.USDT || 1);
        btn.setAttribute("href", `${base}&amount=${amt.toFixed(2)}`);
        return `${SENDING} ${amt.toFixed(2)} (SPL)`;
      }
      case "eth": {
        const amt = eur / (rates.ETH || 0);
        if (!Number.isFinite(amt) || amt <= 0) return `${SENDING} ${eur} € ETH`;
        btn.setAttribute("href", `${base}?value=${Math.round(amt * 1e18)}`);
        return `${SENDING} ${amt.toFixed(5)} ETH`;
      }
      case "erctoken":
      case "beptoken": {
        const amt = eur / (rates.USDT || 1);
        btn.setAttribute("href", `${base}&uint256=${Math.round(amt * 1e6)}`);
        return `${SENDING} ${amt.toFixed(2)} USDT`;
      }
      case "btc": {
        const amt = eur / (rates.BTC || 0);
        if (!Number.isFinite(amt) || amt <= 0) return `${SENDING} ${eur} € BTC`;
        btn.setAttribute("href", `${base}&amount=${amt.toFixed(8)}`);
        return `${SENDING} ${amt.toFixed(6)} BTC`;
      }
      case "tron":
        return isSr ? `Upišite ${eur} € USDT u TronLink` : `Type ${eur} € USDT in TronLink`;
      default:
        return null;
    }
  };

  let current = 0; // euros, 0 = no amount chosen

  const apply = () => {
    let note = null;
    for (const panel of document.querySelectorAll(".panel")) {
      const btn = panel.querySelector(".btn");
      if (!btn) continue;
      const base = btn.dataset.base || btn.getAttribute("href").split("&amount=")[0].split("?value=")[0].split("&uint256=")[0];
      btn.dataset.base = base;
      const text = build(btn, panel.dataset.kind, base, current);
      if (text && !note) note = text;
    }
    if (line && note) {
      line.textContent = note;
      line.hidden = false;
    } else if (line) {
      line.hidden = true;
    }
    for (const c of chips) {
      c.classList.toggle("is-on", Number(c.dataset.amount) === current);
    }
  };

  for (const c of chips) {
    c.addEventListener("click", () => {
      current = Number(c.dataset.amount) || 0;
      apply();
    });
  }

  /* ---------- counter ---------- */

  fetch("/api/total", { headers: { accept: "application/json" } })
    .then((r) => (r.ok ? r.json() : null))
    .then((d) => {
      if (!d) return;
      const usd = Number(d.usd) || 0;
      if (d.prices) rates = { ...rates, ...d.prices };
      paint(usd);
      apply();
    })
    .catch(() => {});
})();
