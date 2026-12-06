/* Rep sheet cards on public venue and dish pages, for signed-in partners only (6 Dec 2026).
   The data lives in /partner/sell-data.js, which middleware.js serves only after sign-in. Without sign-in that file
   returns 401, window.DM_SELL stays undefined and the hidden slot (#dm-rep) stays hidden: nothing is shown. */
(function () {
  var box = document.getElementById('dm-rep'), S = window.DM_SELL;
  if (!box || !S || !S.v) return;
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var times = function (k) { return k === 1 ? 'once' : k === 2 ? 'twice' : k + ' times'; };
  var vp = box.getAttribute('data-venue'), dp = box.getAttribute('data-dish');
  if (vp) {
    var v = S.v.filter(function (x) { return x.p === vp; })[0];
    if (!v) return;
    var rs = Object.keys(v.r).sort(function (a, b) { return v.r[b].x - v.r[a].x; }), l = v.r[rs[0]].s[0];
    box.innerHTML = '<div class="rc-in"><p class="rc-k">Partners · On the rep sheet</p><h2>Tier ' + v.tier + ' account, number ' + (S.v.indexOf(v) + 1) + ' of ' + S.v.length + '</h2>' +
      '<p class="rc-open"><small>Open with</small><b>' + esc(l.d) + '</b> named here ' + times(l.k) + ' · ' + esc(rs[0]) + '</p>' +
      '<p class="rc-r">Demand in ' + rs.map(function (r) { return esc(r.toLowerCase()); }).join(', ') + '.' + (v.w.length ? ' Watch out: ' + v.w.map(function (w) { return esc(w.d); }).join(', ') + '.' : '') + '</p>' +
      '<p><a class="cta" href="/partner/accounts?v=' + encodeURIComponent(v.p) + '">Open the account</a> <a class="go" href="/partner/playbook">The playbook</a></p></div>';
  } else if (dp) {
    var rows = [];
    S.v.forEach(function (v) {
      Object.keys(v.r).forEach(function (r) { v.r[r].s.forEach(function (s) { if (s.s === dp) rows.push({ v: v, s: s, r: r }); }); });
    });
    if (!rows.length) return;
    rows.sort(function (a, b) { return b.s.k - a.s.k || b.v.sc - a.v.sc; });
    box.innerHTML = '<p class="rc-k">Partners · Rep sheet</p><h2>Venues to call for it</h2><ol class="rc-list">' + rows.slice(0, 8).map(function (o) {
      return '<li><a href="/partner/accounts?v=' + encodeURIComponent(o.v.p) + '">' + esc(o.v.n) + '</a> <small>' + esc(o.v.c) + ' · Tier ' + o.v.tier + ' · named ' + times(o.s.k) + '</small></li>';
    }).join('') + '</ol><p class="pg-mut">' + rows.length + ' Scottish venue' + (rows.length === 1 ? '' : 's') + ' on the rep sheet are named for it. <a href="/partner/accounts?range=' + encodeURIComponent(rows[0].r) + '">The full rep sheet</a></p>';
  } else return;
  box.hidden = false;
})();
