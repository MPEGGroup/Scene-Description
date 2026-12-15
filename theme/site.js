// SPDX-FileCopyrightText: ISO/IEC JTC 1/SC 29/WG 3 contributors
// SPDX-License-Identifier: LicenseRef-TBD-MPEG-SD-Tools
// Row filter above long tables (tools/preview.py copies this file to assets/preview.js; CSP script-src 'self').
// The filter box directly precedes the table (or its scroll region); a status line announces the result.
"use strict";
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
