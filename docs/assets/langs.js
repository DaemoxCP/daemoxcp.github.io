// The list of the languages closes with Esc, giving the focus back to its globe, and with a click anywhere else.
// It opens and works without this file too.
(function () {
  "use strict";
  var list = document.querySelector("details.langs");
  document.addEventListener("click", function (e) { if (!list.contains(e.target)) list.open = false; });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape" || !list.open) return;
    list.open = false; list.querySelector("summary").focus();
  });
})();
