// KROV — copy an address, and say what happened.
// Progressive: with JS off the address is still selectable text and the wallet
// deep link still works. This only adds the clipboard affordance.
(() => {
  "use strict";

  const isSr = (document.documentElement.lang || "en").toLowerCase().startsWith("sr");

  const MSG = {
    copied: isSr ? "Adresa je kopirana." : "Address copied.",
    manual: isSr ? "Kopirajte ručno." : "Copy it manually.",
    tron: isSr ? "Adresa je kopirana, nalepite je u TronLink." : "Address copied, paste it in TronLink.",
    paste: isSr ? "Adresa je kopirana. Nalepite je u novčanik." : "Address copied. Paste it in your wallet.",
    share: isSr ? "Link je kopiran." : "Link copied.",
  };

  const flash = (node, msg) => {
    node.textContent = msg;
    clearTimeout(node._t);
    node._t = setTimeout(() => (node.textContent = ""), 4000);
  };

  const hintFor = (el) => el.closest(".net")?.querySelector(".hint") ?? null;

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

  for (const b of document.querySelectorAll("button.copy")) {
    b.dataset.label = b.textContent.trim();
  }

  document.addEventListener("click", async (e) => {
    // 1. address copy
    const btn = e.target.closest("button.copy");
    if (btn) {
      const addr = btn.closest(".net")?.querySelector("code");
      if (!addr) return;
      const ok = await write(addr.textContent.trim());
      btn.textContent = ok ? MSG.copied : MSG.manual;
      setTimeout(() => (btn.textContent = btn.dataset.label), 2200);
      const hint = hintFor(btn);
      if (hint) flash(hint, ok ? MSG.paste : "");
      return;
    }

    // 2. share link
    const share = e.target.closest("button.share-copy");
    if (share) {
      const ok = await write(share.dataset.link);
      const label = share.textContent;
      share.textContent = ok ? MSG.share : MSG.manual;
      setTimeout(() => (share.textContent = label), 2200);
      return;
    }

    // 3. TronLink's scheme carries no address, so copy first, then hand over
    const link = e.target.closest("a[data-copy]");
    if (link) {
      const ok = await write(link.dataset.copy);
      const hint = hintFor(link);
      if (hint && ok) flash(hint, MSG.tron);
    }
  });
})();
