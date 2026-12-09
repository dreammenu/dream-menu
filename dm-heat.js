/* dm-heat.js (9 Dec 2026). Gordon: "more heat maps and colour coding of grading for charts, all aligned, well
   presented and sorted when required". Loaded on every page by nav.js. For each data table on the page it:
   - right-aligns number columns with even-width digits, headers included;
   - shades number columns as a heat map: one hue from light to dark for amounts and shares, and green against red
     for changes and differences (anything signed, or headed change, difference, spread, gap, vs);
   - colours grading words (Gap, Table stakes, Back, Watch, Grow, Review, Rising, Falling, Tier A and so on) as chips;
   - makes the columns sortable by clicking the header, numbers high to low first.
   A table opts out with class "dm-noheat". Heat maps already drawn by the page (.heat) and tool tables are left alone. */
(function () {
  'use strict';
  var SKIP = '.heat,.dm-noheat,.rk,.stack,.leaflet-container,#map,nav,header,footer.site,form,.mx';
  var CSS = [
    '.dmh-num{text-align:right!important;font-variant-numeric:tabular-nums;white-space:nowrap}',
    'table:not(.heat) td.dmh-num,table:not(.heat) th.dmh-num{width:1%}',
    'th.dmh-num{text-align:right!important;white-space:normal!important}',
    'td.dmh-h{background-clip:padding-box}',
    'th.dmh-sort{cursor:pointer;user-select:none}',
    'th.dmh-sort::after,th.dmh-sort.dmh-num::before{content:"\\2195";display:inline-block;margin-left:5px;font-size:10px;opacity:.35;vertical-align:1px}',
    'th.dmh-sort.dmh-num::after{content:none}',
    'th.dmh-sort.dmh-num::before{margin:0 5px 0 0}',
    'th.dmh-sort[aria-sort="descending"]::after,th.dmh-sort.dmh-num[aria-sort="descending"]::before{content:"\\25BC";opacity:.85}',
    'th.dmh-sort[aria-sort="ascending"]::after,th.dmh-sort.dmh-num[aria-sort="ascending"]::before{content:"\\25B2";opacity:.85}',
    'th.dmh-sort:hover::after,th.dmh-sort.dmh-num:hover::before{opacity:.85}',
    'table:not(.heat) th.dmh-num,table:not(.heat) td.dmh-num{padding-right:12px!important}',
    'th.dmh-sort:focus-visible{outline:2px solid currentColor;outline-offset:-2px}',
    '.dmh-chip{display:inline-block;padding:2px 9px;border-radius:999px;font-size:.86em;font-weight:700;line-height:1.5;white-space:nowrap}',
    '.dmh-g{background:#d9efe4;color:#0b5a3c}.dmh-a{background:#fbecc6;color:#6b4a00}.dmh-r{background:#f8dcd8;color:#8a1f12}',
    '.dmh-b{background:#dfe3f7;color:#26307f}.dmh-n{background:#eceae4;color:#4a4a45}',
    ':root[data-theme="dark"] .dmh-g{background:#173d2d;color:#a9e3c6}:root[data-theme="dark"] .dmh-a{background:#3d3214;color:#f1d58b}',
    ':root[data-theme="dark"] .dmh-r{background:#43201c;color:#f3aea4}:root[data-theme="dark"] .dmh-b{background:#232a5c;color:#c5cbf5}:root[data-theme="dark"] .dmh-n{background:#2c2c2a;color:#cfcdc6}',
    '@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .dmh-g{background:#173d2d;color:#a9e3c6}:root:not([data-theme="light"]) .dmh-a{background:#3d3214;color:#f1d58b}:root:not([data-theme="light"]) .dmh-r{background:#43201c;color:#f3aea4}:root:not([data-theme="light"]) .dmh-b{background:#232a5c;color:#c5cbf5}:root:not([data-theme="light"]) .dmh-n{background:#2c2c2a;color:#cfcdc6}}',
    '.dmh-key{display:flex;align-items:center;gap:6px;flex-wrap:wrap;font-size:12px;color:var(--muted,#666);margin:6px 0 0}',
    '.dmh-key i{display:inline-block;width:22px;height:10px;border-radius:2px}'
  ].join('\n');

  // grading words, matched on the whole cell (case and spacing ignored)
  var G = {
    g: ['gap', 'opportunity', 'back', 'grow', 'rising', 'rise', 'up', 'strong', 'high', 'opportunity', 'buy', 'yes', 'tier a', 'a', 'growing', 'clearly rising', 'lead with it', 'add'],
    a: ['watch', 'steady', 'medium', 'niche', 'specialist', 'hold', 'defend', 'mixed', 'tier b', 'b', 'stable', 'flat', 'maybe', 'test', 'emerging', 'moderate'],
    r: ['review', 'falling', 'fall', 'down', 'weak', 'low', 'over-supplied', 'oversupplied', 'crowded', 'trim', 'avoid', 'watch out', 'no', 'declining', 'cut', 'drop', 'not supported'],
    b: ['table stakes', 'expected', 'core', 'must have', 'established'],
    n: ['tier c', 'c', 'not comparable', 'n/a', 'too few']
  };
  var GRADE = {};
  Object.keys(G).forEach(function (k) { G[k].forEach(function (w) { GRADE[w] = k; }); });

  var num = function (s) {
    s = (s || '').replace(/[ \s,]/g, '').replace(/−|–/g, '-');
    var m = s.match(/^([+-]?)£?([+-]?)(\d+(?:\.\d+)?)(%|pts?|pp|x|m|k|km)?$/i);
    if (!m) return null;
    var v = parseFloat(m[3]);
    if (m[1] === '-' || m[2] === '-') v = -v;
    return v;
  };
  var signed = function (s) { return /^\s*[+−\-–]\s*[£\d]/.test(s || ''); };
  var NOHEAT = /^(#|no\.?|rank|year|date|postcode|phone|id|tier|quarter|month|week|day|time)$/i;
  var DIVERGE = /change|differ|spread|gap|vs\b|versus|against|lift|swing|movement|moved|net|Δ/i;

  function cellsOf(tb) { return [].slice.call(tb.rows).filter(function (r) { return !r.querySelector('td[colspan],th[colspan],[rowspan]'); }); }

  function enhance(t) {
    if (t.dmh || t.closest(SKIP)) return;
    var head = t.tHead && t.tHead.rows[t.tHead.rows.length - 1], tb = t.tBodies[0];
    if (!head || !tb) return;
    var rows = cellsOf(tb);
    if (rows.length < 2) return;
    t.dmh = 1;
    var ths = [].slice.call(head.cells), nc = ths.length;
    for (var c = 0; c < nc; c++) {
      var vals = [], text = 0, sgn = false;
      rows.forEach(function (r) {
        var td = r.cells[c]; if (!td) return;
        var s = td.textContent.trim(); if (!s || s === '-' || s === '–' || s === 'n/a') return;
        text++;
        var v = num(s); if (v !== null) { vals.push(v); if (signed(s)) sgn = true; }
        var g = GRADE[s.toLowerCase().replace(/\s+/g, ' ')];
        if (g && !td.querySelector('.dmh-chip') && td.children.length === 0 && s.length < 24) {
          td.innerHTML = '<span class="dmh-chip dmh-' + g + '">' + td.innerHTML + '</span>';
        }
      });
      var hd = (ths[c] && ths[c].textContent.trim()) || '';
      if (c > 0 && text && vals.length >= 3 && vals.length / text >= 0.7) {
        if (ths[c]) ths[c].classList.add('dmh-num');
        var div = sgn || DIVERGE.test(hd);
        var lo = Math.min.apply(null, vals), hi = Math.max.apply(null, vals), amax = Math.max(Math.abs(lo), Math.abs(hi)) || 1;
        var heat = !NOHEAT.test(hd) && hi > lo && !t.classList.contains('dm-noshade');
        rows.forEach(function (r) {
          var td = r.cells[c]; if (!td) return;
          td.classList.add('dmh-num');
          var v = num(td.textContent.trim());
          if (!heat || v === null || td.style.background) return;
          var a;
          if (div) {
            a = Math.round(8 + 40 * Math.abs(v) / amax);
            td.style.background = v === 0 ? '' : 'color-mix(in srgb, ' + (v > 0 ? '#1f9d6a' : '#d0452f') + ' ' + a + '%, transparent)';
          } else {
            a = Math.round(4 + 44 * (v - lo) / (hi - lo));
            td.style.background = 'color-mix(in srgb, #4c58c9 ' + a + '%, transparent)';
          }
          td.classList.add('dmh-h');
          td.dataset.dmhv = v;
        });
      }
      if (ths[c]) ths[c].dataset.dmhc = c;
    }
    // sortable headers, unless the page already sorts this table
    if (rows.length >= 4 && !t.querySelector('th[aria-sort]') && !t.closest('[data-nosort]')) {
      ths.forEach(function (th, c) {
        if (th.colSpan > 1) return;
        th.classList.add('dmh-sort'); th.tabIndex = 0; th.setAttribute('aria-sort', 'none');
        th.title = 'Sort by ' + th.textContent.trim();
        var go = function () {
          var desc = th.getAttribute('aria-sort') !== 'descending';
          ths.forEach(function (o) { if (o !== th) o.setAttribute('aria-sort', 'none'); });
          th.setAttribute('aria-sort', desc ? 'descending' : 'ascending');
          var isNum = th.classList.contains('dmh-num');
          var rs = cellsOf(tb);
          rs.sort(function (a, b) {
            var x = a.cells[c] ? a.cells[c].textContent.trim() : '', y = b.cells[c] ? b.cells[c].textContent.trim() : '';
            if (isNum) { var p = num(x), q = num(y); p = p === null ? -Infinity : p; q = q === null ? -Infinity : q; return desc ? q - p : p - q; }
            return desc ? y.localeCompare(x) : x.localeCompare(y);
          });
          rs.forEach(function (r) { tb.appendChild(r); });
        };
        th.addEventListener('click', go);
        th.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } });
      });
    }
  }

  function run() {
    if (!document.getElementById('dmh-css')) {
      var st = document.createElement('style'); st.id = 'dmh-css'; st.textContent = CSS; document.head.appendChild(st);
    }
    [].forEach.call(document.querySelectorAll('main table, article table, .cs-table, .r26-t, .q-table, .cg-table'), enhance);
  }
  run();
  var mt;
  if (window.MutationObserver) new MutationObserver(function () { clearTimeout(mt); mt = setTimeout(run, 300); })
    .observe(document.body, { childList: true, subtree: true });
  window.dmHeat = run;
})();
