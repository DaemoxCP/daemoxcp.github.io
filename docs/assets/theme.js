// Light or dark, as the reader chooses. Without a choice the site follows the device; a choice equal to the device's is
// forgotten, so that it goes on following it. Kept in this browser only, and never sent.
(function () {
  "use strict";
  var root = document.documentElement, key = "theme", device = matchMedia("(prefers-color-scheme: dark)");
  function kept() { try { return localStorage.getItem(key); } catch (e) { return null; } }
  function keep(v) { try { if (v) localStorage.setItem(key, v); else localStorage.removeItem(key); } catch (e) { /* no storage: the choice lasts for this page */ } }
  function apply(v) { if (v === "dark" || v === "light") root.dataset.theme = v; else delete root.dataset.theme; }
  function dark() { return root.dataset.theme ? root.dataset.theme === "dark" : device.matches; }
  apply(kept());
  document.addEventListener("DOMContentLoaded", function () {
    var b = document.querySelector("button.theme");
    function name() { var t = dark() ? b.dataset.light : b.dataset.dark; b.setAttribute("aria-label", t); b.title = t; }
    b.hidden = false; name();
    b.addEventListener("click", function () {
      var next = dark() ? "light" : "dark", same = (next === "dark") === device.matches;
      apply(same ? null : next); keep(same ? null : next); name();
    });
    device.addEventListener("change", name);
    addEventListener("storage", function (e) { if (e.key === key) { apply(e.newValue); name(); } });
  });
})();
