// KROV — copy address, and tell the user what happened.
// Progressive: with JS off the address is still selectable text and the
// wallet deep link still works. This only adds the clipboard affordance.
(() => {
  "use strict";

  const status = (node, msg) => {
    node.textContent = msg;
    node.classList.add("on");
    clearTimeout(node._t);
    node._t = setTimeout(() => {
      node.textContent = "";
      node.classList.remove("on");
    }, 4000);
  };

  // The live region next to each network panel.
  const hintFor = (el) =>
    el.closest(".net")?.querySelector(".hint") ?? null;

  async function write(text) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch {
      // clipboard API needs a secure context; fall back for file:// and old browsers
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.cssText = "position:fixed;top:0;left:0;opacity:0";
      document.body.appendChild(ta);
      ta.select();
      let ok = false;
      try {
        ok = document.execCommand("copy");
      } catch {
        ok = false;
      }
      ta.remove();
      return ok;
    }
  }

  document.addEventListener("click", async (e) => {
    const btn = e.target.closest("button.copy");
    if (!btn) return;

    const addr = btn.closest(".net")?.querySelector("code");
    if (!addr) return;

    const text = addr.textContent.trim();
    const ok = await write(text);

    btn.textContent = ok ? "Copied" : "Select it manually";
    setTimeout(() => {
      btn.textContent = btn.dataset.label || "Copy address";
    }, 2000);

    const hint = hintFor(btn);
    if (hint) {
      status(hint, ok ? "Address copied. Paste it in your wallet." : "");
    }
  });

  // TronLink's scheme carries no address, so the wallet link copies it first
  // and then hands over to the app.
  document.addEventListener("click", async (e) => {
    const link = e.target.closest("a[data-copy]");
    if (!link) return;
    const ok = await write(link.dataset.copy);
    const hint = hintFor(link);
    if (hint && ok) {
      status(hint, "Address copied. Paste it in TronLink.");
    }
  });

  // Remember the original label so the reset never drifts.
  for (const b of document.querySelectorAll("button.copy")) {
    b.dataset.label = b.textContent.trim();
  }
})();
