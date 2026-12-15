// SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
// SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
// Site behaviour (tools/preview.py copies this file to assets/preview.js; CSP script-src 'self'):
// 1. Mobile menu: a disclosure button collapses the main navigation on small screens. Issues & feedback and the
//    extension catalogue (data-quick) stay visible beside it. Without JavaScript, the full navigation is shown.
// 2. Row filter above long tables: the box directly precedes the table (or its scroll region); a status line
//    announces the number of matching rows.
"use strict";
(function () {
  var nav = document.querySelector("nav.top");
  var links = document.getElementById("site-nav-links");
  if (!nav || !links) { return; }
  var btn = document.createElement("button");
  btn.type = "button"; btn.className = "menu-toggle";
  btn.setAttribute("aria-expanded", "false"); btn.setAttribute("aria-controls", "site-nav-links");
  btn.textContent = "Menu";
  function set(open) {
    btn.setAttribute("aria-expanded", open ? "true" : "false");
    nav.classList.toggle("open", open);
  }
  btn.addEventListener("click", function () { set(btn.getAttribute("aria-expanded") !== "true"); });
  nav.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && nav.classList.contains("open")) { set(false); btn.focus(); }
  });
  links.appendChild(btn);
  nav.classList.add("has-menu");
})();
document.querySelectorAll("table").forEach(function (t) {
  var rows = Array.prototype.slice.call(t.querySelectorAll("tbody tr"));
  if (rows.length < 15) { return; }
  var anchor = t.parentNode.classList && t.parentNode.classList.contains("table-scroll") ? t.parentNode : t;
  var status = document.createElement("span");
  status.className = "visually-hidden"; status.setAttribute("role", "status");
  var box = document.createElement("input");
  box.type = "search"; box.className = "filter"; box.placeholder = "Filter these " + rows.length + " rows";
  box.setAttribute("aria-label", "Filter table rows");
  box.addEventListener("input", function () {
    var q = box.value.toLowerCase(), shown = 0;
    rows.forEach(function (r) {
      var hit = r.textContent.toLowerCase().indexOf(q) >= 0;
      r.style.display = hit ? "" : "none";
      if (hit) { shown++; }
    });
    status.textContent = q ? shown + " of " + rows.length + " rows shown" : "";
  });
  anchor.parentNode.insertBefore(status, anchor);
  anchor.parentNode.insertBefore(box, anchor);
});
