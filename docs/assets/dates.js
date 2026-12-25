// How long ago a guide was last changed, next to its date, in the page's language and on the reader's own clock.
(function () {
  "use strict";
  document.querySelectorAll("time[data-ago]").forEach(function (t) {
    var p = t.dateTime.split("-").map(Number), now = new Date();
    var days = Math.round((Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) - Date.UTC(p[0], p[1] - 1, p[2])) / 864e5);
    // A clock behind the date, in a country where the day has not begun yet: the date alone
    if (!(days >= 0) || !window.Intl || !Intl.RelativeTimeFormat) return;
    var months = (now.getFullYear() - p[0]) * 12 + now.getMonth() + 1 - p[1] - (now.getDate() < p[2] ? 1 : 0);
    var say = new Intl.RelativeTimeFormat(document.documentElement.lang, { numeric: days < 2 ? "auto" : "always" });
    var words = months >= 24 ? say.format(-Math.floor(months / 12), "year") : months >= 2 ? say.format(-months, "month") : say.format(-days, "day");
    t.after(" (" + words + ")");
  });
})();
