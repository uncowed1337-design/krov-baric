// Fills the "donated so far" line from /api/total.
// Reserves its own height while loading so nothing on the page moves,
// and stays hidden if the endpoint returns nothing usable.
(() => {
  "use strict";

  const box = document.getElementById("total");
  if (!box) return;

  const num = box.querySelector("b");
  const cap = box.querySelector("span");
  const sr = (document.documentElement.lang || "en").toLowerCase().startsWith("sr");

  const money = new Intl.NumberFormat(sr ? "sr-RS" : undefined, {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 0,
  });

  const caption = (wallets) => {
    if (sr) {
      if (wallets === 0) return "do sada donirano u kriptovalutama";
      if (wallets === 1) return "do sada donirano u kriptovalutama, na 1 novčanik";
      return `do sada donirano u kriptovalutama, na ${wallets} novčanika`;
    }
    if (wallets === 0) return "donated in crypto so far";
    if (wallets === 1) return "donated in crypto so far, to 1 wallet";
    return `donated in crypto so far, across ${wallets} wallets`;
  };

  const show = (usd, wallets) => {
    if (!Number.isFinite(usd) || usd <= 0) {
      box.remove();
      return;
    }
    num.textContent = money.format(usd);
    cap.textContent = caption(wallets);
    box.classList.add("on");
  };

  fetch("/api/total", { headers: { accept: "application/json" } })
    .then((r) => (r.ok ? r.json() : null))
    .then((d) => {
      if (!d) return box.remove();
      show(Number(d.usd), Number(d.wallets) || 0);
    })
    .catch(() => box.remove());
})();
