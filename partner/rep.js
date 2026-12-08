/* The rep sheet command centre (partners, /partner/accounts). Data: partner/sell-data.js (tools/build_accounts.py)
   and partner/play-data.js (tools/build_playbook.py). Draws into #rep-ranges and #rep-app:
   range overview cards, filters, maps of Glasgow and Edinburgh, the opportunity matrix, account cards or a table,
   and a detail drawer for each venue. "Ours" ticks stay in this browser only (localStorage), as before. */
(function () {
  var S = window.DM_SELL, PL = (window.DM_PLAYS || {}).ranges || {};
  if (!S || !S.v) return;
  var KEY = 'dm-own-customers';
  var MK = ['Glasgow', 'Edinburgh', 'Rest of Scotland'];
  var COL = { 'Fish and seafood': '#2f6fb3', 'Meat and poultry': '#b8453b', 'Potatoes, vegetables and salad': '#4f8a3c', 'World foods, pasta and rice': '#d1891c',
    'Bakery, desserts and puddings': '#b0569a', 'Dairy, cheese and frozen': '#5aa7c7', 'Beer, wine and spirits': '#7a5230', 'Soups and sauces': '#8c8a2e' };
  var SHORT = { 'Fish and seafood': 'Fish and shellfish', 'Meat and poultry': 'Meat', 'Potatoes, vegetables and salad': 'Potatoes and veg', 'World foods, pasta and rice': 'World and pasta',
    'Bakery, desserts and puddings': 'Desserts', 'Dairy, cheese and frozen': 'Dairy and frozen', 'Beer, wine and spirits': 'Bar', 'Soups and sauces': 'Soups' };
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var times = function (k) { return k === 1 ? 'once' : k === 2 ? 'twice' : k + ' times'; };
  var pts = function (x) { return (x > 0 ? '+' : '−') + Math.abs(x).toFixed(1) + ' pts'; };
  function own() { try { return JSON.parse(localStorage.getItem(KEY) || '{}'); } catch (e) { return {}; } }
  function setOwn(o) { try { localStorage.setItem(KEY, JSON.stringify(o)); } catch (e) {} }
  var mine = own();
  var RANGES = Object.keys(COL).filter(function (r) { return S.v.some(function (v) { return v.r[r]; }); });
  var st = { r: 'All', m: 'All', t: 'All', q: '', o: 'all', view: 'cards', more: 24 };
  var qr = new URLSearchParams(location.search).get('range');
  if (qr && RANGES.indexOf(qr) >= 0) st.r = qr;
  var $ = function (id) { return document.getElementById(id); };

  function x(v) { return st.r === 'All' ? v.sc : (v.r[st.r] ? v.r[st.r].x : 0); }
  function lead(v) {
    var k = st.r !== 'All' && v.r[st.r] ? st.r : Object.keys(v.r).sort(function (a, b) { return v.r[b].x - v.r[a].x; })[0];
    return { r: k, s: v.r[k].s[0] };
  }
  function list() {
    return S.v.filter(function (v) {
      return (st.r === 'All' || v.r[st.r]) && (st.m === 'All' || v.mk === st.m) && (st.t === 'All' || v.tier === st.t) &&
        (!st.q || (v.n + ' ' + v.c + ' ' + v.ad + ' ' + v.cu).toLowerCase().indexOf(st.q) >= 0) &&
        (st.o === 'all' || (st.o === 'new' ? !mine[v.p] : !!mine[v.p]));
    }).sort(function (a, b) { return x(b) - x(a) || b.m - a.m; });
  }
  function why(s) {
    var d = s.s ? '<a href="/trends/' + s.s + '">' + esc(s.d) + '</a>' : esc(s.d);
    if (s.t === 'Back') return d + ', named here ' + times(s.k) + ': a dish to back (' + s.sc.toFixed(1) + '/10' + (s.cl ? ', ' + pts(s.mv) + ', rising clearly' : '') + ')';
    if (s.t === 'Watch') return d + ', named here ' + times(s.k) + ': one to watch (' + s.sc.toFixed(1) + '/10)';
    return d + ', named here ' + times(s.k) + ': part of ' + esc((s.g || '').toLowerCase()) + ', a food group to grow';
  }
  function chips(v) {
    var t = v.st || {}, out = [];
    if (t.s === 'new') out.push(['new', 'New this year']);
    else if (t.s === 'check') out.push(['check', 'Check it still trades']);
    else if (t.r === 'Improvement Required') out.push(['warn', 'Hygiene: improvement required']);
    else if (t.r === 'Pass') out.push(['ok', 'Hygiene: pass']);
    if (t.ch) out.push(['new', 'New licence holder']);
    if (t.cap) out.push(['', 'Capacity ' + t.cap]);
    return out.map(function (c) { return '<span class="rp-st ' + c[0] + '">' + esc(c[1]) + '</span>'; }).join('');
  }
  function mix(v, big) {
    var tot = v.sc || 1;
    return '<span class="rp-mix' + (big ? ' big' : '') + '" aria-hidden="true">' + Object.keys(v.r).sort(function (a, b) { return v.r[b].x - v.r[a].x; }).map(function (r) {
      return '<i style="flex:' + v.r[r].x + ' 1 0;background:' + COL[r] + '" title="' + esc(r) + '"></i>';
    }).join('') + '</span>' + (big ? '' : '') + '<span class="sr">' + Object.keys(v.r).map(function (r) { return r + ' ' + Math.round(100 * v.r[r].x / tot) + '%'; }).join(', ') + '</span>';
  }
  var TIERT = {A: 'Tier A: one of the 25 venues with the most proven demand for dishes to back. Call first.', B: 'Tier B: the next 50 venues. Strong in one range or steady across several.', C: 'Tier C: the rest. Named less often, so the figures rest on fewer guests.'};
  var tierB = function (t) { return '<b class="rp-tier t' + t + '" title="' + TIERT[t] + '">' + t + '</b>'; };

  // ------------------------------------------------------------ range overview
  function ranges() {
    var host = $('rep-ranges'); if (!host) return;
    host.innerHTML = RANGES.map(function (r) {
      var vs = S.v.filter(function (v) { return v.r[r]; }).sort(function (a, b) { return b.r[r].x - a.r[r].x; });
      var tot = vs.reduce(function (a, v) { return a + v.r[r].x; }, 0);
      var R = (S.ranges.filter(function (z) { return z.r === r; })[0] || {}).cost || [], p = PL[r];
      return '<button type="button" class="rp-rc" data-r="' + esc(r) + '" style="--rc:' + COL[r] + '"><span class="rp-rc-h">' + esc(r) + '</span>' +
        '<span class="rp-rc-n"><b>' + vs.length + '</b> venues <em>demand ' + tot.toFixed(1) + '</em></span>' +
        '<span class="rp-rc-top">' + vs.slice(0, 3).map(function (v) { return esc(v.n); }).join(' · ') + '</span>' +
        (p ? '<span class="rp-rc-p">Play: ' + esc(p.name) + '</span>' : '') + (R.length ? '<span class="rp-rc-c">Cost watch: ' + esc(R.join('; ')) + '</span>' : '') + '</button>';
    }).join('');
    host.querySelectorAll('.rp-rc').forEach(function (b) { b.onclick = function () { st.r = b.dataset.r; st.more = 24; draw(true); var a = $('rep-app'); if (a) a.scrollIntoView({ behavior: 'smooth', block: 'start' }); }; });
  }

  // ------------------------------------------------------------ maps
  var MAPS = [
    { m: 'Glasgow', bb: [55.826, 55.885, -4.335, -4.190], line: [[55.8660, -4.3500], [55.8615, -4.3200], [55.8585, -4.3000], [55.8590, -4.2870], [55.8578, -4.2720], [55.8568, -4.2600], [55.8555, -4.2500], [55.8520, -4.2420], [55.8480, -4.2340], [55.8470, -4.2250], [55.8430, -4.2150], [55.8390, -4.2000], [55.8350, -4.1850]],
      ln: 'River Clyde', lab: [['West End', 55.8760, -4.2930], ['Finnieston', 55.8655, -4.2880], ['City centre', 55.8625, -4.2560], ['Merchant City', 55.8570, -4.2420], ['Partick', 55.8705, -4.3110], ['Southside', 55.8330, -4.2800], ['Dennistoun', 55.8620, -4.2120]] },
    { m: 'Edinburgh', bb: [55.925, 55.982, -3.255, -3.125], line: [[55.9830, -3.2700], [55.9800, -3.2300], [55.9790, -3.2000], [55.9800, -3.1750], [55.9760, -3.1550], [55.9700, -3.1350], [55.9620, -3.1100]],
      ln: 'Firth of Forth', lab: [['Old Town', 55.9490, -3.1920], ['New Town', 55.9560, -3.1980], ['Leith', 55.9740, -3.1720], ['Stockbridge', 55.9590, -3.2110], ['Bruntsfield', 55.9370, -3.2060], ['Haymarket', 55.9460, -3.2200]] }
  ];
  function map(M, vs, w) {
    var b = M.bb, k = Math.cos((b[0] + b[1]) / 2 * Math.PI / 180), s = w / ((b[3] - b[2]) * k);
    var X = function (lo) { return (lo - b[2]) * k * s; }, Y = function (la) { return (b[1] - la) * s; }, H = Y(b[0]);
    var inb = vs.filter(function (v) { return v.mk === M.m && v.la && v.la > b[0] && v.la < b[1] && v.lo > b[2] && v.lo < b[3]; });
    var mx = Math.max.apply(null, vs.map(x).concat([1]));
    var out = '<rect x="0" y="0" width="' + w + '" height="' + H.toFixed(0) + '" rx="10" class="rp-land"/>';
    out += '<path class="rp-water" d="M' + M.line.map(function (p) { return X(p[1]).toFixed(1) + ',' + Y(p[0]).toFixed(1); }).join(' L') + '"/>';
    out += inb.slice().reverse().map(function (v) {
      var r = 3.5 + 13 * Math.sqrt(x(v) / mx);
      return '<circle class="rp-dot t' + v.tier + (mine[v.p] ? ' ours' : '') + '" cx="' + X(v.lo).toFixed(1) + '" cy="' + Y(v.la).toFixed(1) + '" r="' + r.toFixed(1) + '" data-p="' + v.p + '" tabindex="0"><title>' + esc(v.n) + '</title></circle>';
    }).join('');
    out += M.lab.map(function (l) { return '<text class="rp-area" x="' + X(l[2]).toFixed(1) + '" y="' + Y(l[1]).toFixed(1) + '" text-anchor="middle">' + esc(l[0]) + '</text>'; }).join('');
    out += '<text class="rp-area rp-wl2" x="' + X(M.line[1][1]).toFixed(1) + '" y="' + (Y(M.line[1][0]) + 22).toFixed(1) + '">' + esc(M.ln) + '</text>';
    var outside = vs.filter(function (v) { return v.mk === M.m; }).length - inb.length;
    return '<figure class="rp-map"><figcaption><b>' + M.m + '</b> ' + inb.length + ' on the map' + (outside > 0 ? ', ' + outside + ' further out' : '') + '</figcaption>' +
      '<svg viewBox="0 0 ' + w + ' ' + H.toFixed(0) + '" role="img" aria-label="Map of ' + M.m + ' venues on the rep sheet">' + out + '</svg></figure>';
  }
  function maps(vs) {
    var host = $('rp-maps'); if (!host) return;
    var rest = vs.filter(function (v) { return v.mk === 'Rest of Scotland'; });
    host.innerHTML = MAPS.filter(function (M) { return st.m === 'All' || st.m === M.m; }).map(function (M) { return map(M, vs, 520); }).join('') +
      (rest.length && (st.m === 'All' || st.m === 'Rest of Scotland') ? '<div class="rp-rest"><b>Rest of Scotland</b> ' + rest.length + ' venues: ' +
        rest.slice(0, 10).map(function (v) { return '<button type="button" class="rp-link" data-p="' + v.p + '">' + esc(v.n) + '</button> <small>' + esc(v.c) + '</small>'; }).join(', ') + (rest.length > 10 ? ' and ' + (rest.length - 10) + ' more' : '') + '</div>' : '');
    host.querySelectorAll('[data-p]').forEach(function (n) {
      var v = byP[n.dataset.p];
      n.addEventListener('click', function () { drawer(v); });
      n.addEventListener('keydown', function (e) { if (e.key === 'Enter') drawer(v); });
      if (window.DMV && n.tagName === 'circle') window.DMV.tip.bind(n, function () { var l = lead(v); return '<b>' + esc(v.n) + '</b> · Tier ' + v.tier + '<br>Open with ' + esc(l.s.d) + ' (named ' + times(l.s.k) + ')<br><small>Tap for the account</small>'; });
    });
  }

  // ------------------------------------------------------------ opportunity matrix
  function matrix(vs) {
    var host = $('rp-matrix'); if (!host) return;
    var rows = vs.slice(0, 20), mx = 0;
    rows.forEach(function (v) { RANGES.forEach(function (r) { if (v.r[r]) mx = Math.max(mx, v.r[r].x); }); });
    host.innerHTML = '<div class="rp-mx-wrap"><table class="rp-mx nostack"><thead><tr><th>Account</th>' + RANGES.map(function (r) { return '<th title="' + esc(r) + '"><span style="--rc:' + COL[r] + '">' + esc(SHORT[r]) + '</span></th>'; }).join('') + '<th>Ranges</th></tr></thead><tbody>' +
      rows.map(function (v) {
        var n = Object.keys(v.r).length;
        return '<tr><th><button type="button" class="rp-link" data-p="' + v.p + '">' + esc(v.n) + '</button> ' + tierB(v.tier) + '<small>' + esc(v.c) + '</small></th>' + RANGES.map(function (r) {
          var b = v.r[r];
          if (!b) return '<td class="e"></td>';
          var a = Math.max(0.16, Math.sqrt(b.x / (mx || 1)));
          return '<td><span class="rp-cell" style="--rc:' + COL[r] + ';--a:' + a.toFixed(2) + '" title="' + esc(r + ': ' + b.s[0].d + ', named ' + times(b.s[0].k) + ', score ' + b.x.toFixed(1)) + '">' + esc(b.s[0].d) + '</span></td>';
        }).join('') + '<td class="n">' + n + '</td></tr>';
      }).join('') + '</tbody></table></div>';
    host.querySelectorAll('[data-p]').forEach(function (n) { n.onclick = function () { drawer(byP[n.dataset.p]); }; });
  }

  // ------------------------------------------------------------ cards and table
  function cards(vs) {
    var host = $('rp-list'); if (!host) return;
    var rows = vs.slice(0, st.more);
    if (st.view === 'table') {
      host.innerHTML = '<div class="rp-tw"><table class="rp-table"><thead><tr><th>Ours</th><th>Venue</th><th>Tier</th><th>Where</th><th class="num">Score</th><th>Open with</th><th>Range mix</th><th>Watch out</th></tr></thead><tbody>' +
        rows.map(function (v) {
          var l = lead(v);
          return '<tr><td><input type="checkbox" data-own="' + v.p + '"' + (mine[v.p] ? ' checked' : '') + ' aria-label="' + esc(v.n) + ' is our customer"></td><td><button type="button" class="rp-link" data-p="' + v.p + '">' + esc(v.n) + '</button>' + (v.aw ? '<small>' + esc(v.aw) + '</small>' : '') + '</td>' +
            '<td>' + tierB(v.tier) + '</td><td>' + esc(v.c) + chips(v) + '</td><td class="num">' + x(v).toFixed(1) + '</td><td>' + why(l.s) + '</td><td>' + mix(v) + '</td><td>' +
            (v.w.length ? v.w.map(function (w) { return esc(w.d) + (w.mv != null ? ' ' + pts(w.mv) : ''); }).join('<br>') : '<small>Nothing falling</small>') + '</td></tr>';
        }).join('') + '</tbody></table></div>';
    } else {
      host.innerHTML = '<div class="rp-cards">' + rows.map(function (v) {
        var l = lead(v), p = PL[l.r];
        return '<article class="rp-card t' + v.tier + (mine[v.p] ? ' ours' : '') + '">' +
          '<header>' + tierB(v.tier) + '<div><h3><button type="button" class="rp-link" data-p="' + v.p + '">' + esc(v.n) + '</button></h3><p>' + esc(v.c) + (v.cu ? ' · ' + esc(v.cu) : '') + ' · named by ' + v.g + ' guests</p></div>' +
          '<label class="rp-own"><input type="checkbox" data-own="' + v.p + '"' + (mine[v.p] ? ' checked' : '') + '> Ours</label></header>' +
          (v.aw ? '<p class="rp-aw">' + esc(v.aw) + '</p>' : '') +
          '<div class="rp-open" style="--rc:' + COL[l.r] + '"><small>Open with · ' + esc(SHORT[l.r]) + '</small><b>' + esc(l.s.d) + '</b><span>named here ' + times(l.s.k) + (l.s.t !== 'Grow' ? ' · ' + l.s.t.toLowerCase() + ' ' + l.s.sc.toFixed(1) + '/10' : ' · food group to grow') + '</span></div>' +
          mix(v) + '<p class="rp-ranges">' + Object.keys(v.r).sort(function (a, b) { return v.r[b].x - v.r[a].x; }).map(function (r) { return '<span style="--rc:' + COL[r] + '">' + esc(SHORT[r]) + '</span>'; }).join('') + '</p>' +
          (p ? '<p class="rp-play">Play: ' + esc(p.name) + '</p>' : '') +
          (v.w.length ? '<p class="rp-w">Watch out: ' + v.w.map(function (w) { return esc(w.d) + (w.mv != null ? ' ' + pts(w.mv) : ''); }).join(', ') + '</p>' : '') +
          '<footer>' + chips(v) + '<button type="button" class="rp-go" data-p="' + v.p + '">Account detail</button></footer></article>';
      }).join('') + '</div>';
    }
    host.innerHTML += (vs.length > rows.length ? '<p class="rp-more"><button type="button" class="cta" id="rp-more">Show ' + Math.min(24, vs.length - rows.length) + ' more</button> <small>' + rows.length + ' of ' + vs.length + ' venues</small></p>' : (vs.length ? '<p class="rp-more"><small>All ' + vs.length + ' venues shown</small></p>' : '<p class="rp-more">No venues match. Clear a filter.</p>'));
    host.querySelectorAll('[data-p]').forEach(function (n) { n.onclick = function () { drawer(byP[n.dataset.p]); }; });
    host.querySelectorAll('[data-own]').forEach(function (i) { i.onchange = function () { if (i.checked) mine[i.dataset.own] = 1; else delete mine[i.dataset.own]; setOwn(mine); draw(); }; });
    var m = $('rp-more'); if (m) m.onclick = function () { st.more += 24; cards(list()); };
  }

  // ------------------------------------------------------------ drawer
  var dr;
  function drawer(v) {
    if (!v) return;
    if (!dr) {
      dr = document.createElement('div'); dr.className = 'rp-dr'; dr.setAttribute('role', 'dialog'); dr.setAttribute('aria-modal', 'true');
      dr.innerHTML = '<div class="rp-dr-bg"></div><aside class="rp-dr-p" tabindex="-1"></aside>';
      document.body.appendChild(dr);
      dr.querySelector('.rp-dr-bg').onclick = close;
      document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
    }
    var rs = Object.keys(v.r).sort(function (a, b) { return v.r[b].x - v.r[a].x; }), l = lead(v), p = PL[rs[0]];
    var mx = Math.max.apply(null, rs.map(function (r) { return v.r[r].x; }));
    var rank = S.v.indexOf(v) + 1;
    var gm = 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(v.n + ' ' + (v.ad || v.c));
    var P = dr.querySelector('.rp-dr-p');
    P.innerHTML = '<button type="button" class="rp-x" aria-label="Close">×</button>' +
      '<p class="rp-dr-k">' + tierB(v.tier) + ' Tier ' + v.tier + ' · number ' + rank + ' of ' + S.v.length + ' · score ' + v.sc.toFixed(1) + '</p>' +
      '<h2>' + esc(v.n) + '</h2><p class="rp-dr-a">' + esc(v.ad || v.c) + (v.cu ? ' · ' + esc(v.cu) : '') + '</p>' +
      '<p class="rp-dr-l"><a href="/venue/' + v.p + '">Venue page</a> · <a href="' + gm + '" rel="noopener" target="_blank">Google Maps</a> · <label><input type="checkbox" data-own="' + v.p + '"' + (mine[v.p] ? ' checked' : '') + '> Already our customer</label></p>' +
      (v.aw ? '<p class="rp-aw">' + esc(v.aw) + '</p>' : '') + '<div class="rp-dr-st">' + chips(v) + '</div>' +
      '<div class="rp-open big" style="--rc:' + COL[l.r] + '"><small>Open with</small><b>' + esc(l.s.d) + '</b><span>' + why(l.s) + '</span></div>' +
      '<h3>Demand by range</h3><ul class="rp-bars">' + rs.map(function (r) {
        var b = v.r[r];
        return '<li><span class="l">' + esc(r) + '</span><span class="t"><i style="width:' + (100 * b.x / mx).toFixed(1) + '%;background:' + COL[r] + '"></i></span><span class="v">' + b.x.toFixed(1) + '</span>' +
          '<span class="d">' + b.s.map(function (s) { return (s.s ? '<a href="/trends/' + s.s + '">' + esc(s.d) + '</a>' : esc(s.d)) + ' <small>' + times(s.k) + ', ' + (s.t === 'Grow' ? 'grow' : s.t.toLowerCase()) + '</small>'; }).join(' · ') + '</span></li>';
      }).join('') + '</ul>' +
      (v.w.length ? '<h3>Watch out</h3><ul class="rp-wl">' + v.w.map(function (w) { return '<li>' + esc(w.d) + (w.mv != null ? ' ' + pts(w.mv) : '') + ' <small>' + esc(w.g) + ' is falling: bring the replacement</small></li>'; }).join('') + '</ul>' : '') +
      (p ? '<h3>The play: ' + esc(p.name) + '</h3><blockquote class="rp-talk">' + p.talk + '</blockquote><p class="rp-sell"><b>What to sell</b> ' + esc(p.sell) + '</p>' + (p.cost ? '<p class="rp-sell"><b>Cost watch</b> ' + esc(p.cost) + '</p>' : '') + (p.lens ? '<p class="pb-lens"><b>Playbook lens</b> <span>' + esc(p.lens.name) + '</span> (' + esc(p.lens.who) + '). ' + esc(p.lens.line) + ' <a href="' + p.lens.href + '">Read the lesson</a></p>' : '') : '') +
      (v.q && v.q.length ? '<h3>In guests&rsquo; words</h3>' + v.q.map(function (q) { return '<blockquote class="rp-q">' + esc(q) + '</blockquote>'; }).join('') : '') +
      '<p class="rp-dr-f"><a href="/partner/playbook">The account playbook</a> · Proven demand at the venue, not who supplies it today.</p>';
    P.querySelector('.rp-x').onclick = close;
    P.querySelectorAll('[data-own]').forEach(function (i) { i.onchange = function () { if (i.checked) mine[i.dataset.own] = 1; else delete mine[i.dataset.own]; setOwn(mine); draw(); }; });
    dr.classList.add('on'); document.documentElement.classList.add('rp-lock'); P.focus();
  }
  function close() { if (dr) { dr.classList.remove('on'); document.documentElement.classList.remove('rp-lock'); } }

  // ------------------------------------------------------------ filters and layout
  var byP = {};
  S.v.forEach(function (v) { byP[v.p] = v; });
  function bar(host, opts, cur, pick) {
    host.innerHTML = opts.map(function (o) { return '<button type="button" class="dmv-btn" aria-pressed="' + (o[0] === cur) + '" data-k="' + esc(o[0]) + '"' + (o[2] ? ' style="--rc:' + o[2] + '"' : '') + '>' + (o[2] ? '<i class="rp-dotk"></i>' : '') + esc(o[1]) + '</button>'; }).join('');
    host.querySelectorAll('button').forEach(function (b) { b.onclick = function () { pick(b.dataset.k); }; });
  }
  function filters() {
    var count = function (r) { return S.v.filter(function (v) { return r === 'All' || v.r[r]; }).length; };
    bar($('rp-f-r'), [['All', 'All ranges (' + count('All') + ')']].concat(RANGES.map(function (r) { return [r, SHORT[r] + ' (' + count(r) + ')', COL[r]]; })), st.r, function (k) { st.r = k; st.more = 24; draw(true); });
    bar($('rp-f-m'), [['All', 'All Scotland']].concat(MK.map(function (m) { return [m, m]; })), st.m, function (k) { st.m = k; st.more = 24; draw(true); });
    bar($('rp-f-t'), [['All', 'Every tier'], ['A', 'Tier A · top 25'], ['B', 'Tier B · next 50'], ['C', 'Tier C · the rest']], st.t, function (k) { st.t = k; st.more = 24; draw(true); });
    bar($('rp-f-o'), [['all', 'Every venue'], ['new', 'Not yet ours'], ['ours', 'Ours']], st.o, function (k) { st.o = k; st.more = 24; draw(true); });
    bar($('rp-f-v'), [['cards', 'Cards'], ['table', 'Table']], st.view, function (k) { st.view = k; draw(true); });
  }
  function draw(refilter) {
    if (refilter) filters();
    var vs = list();
    var tA = vs.filter(function (v) { return v.tier === 'A'; }).length, ours = vs.filter(function (v) { return mine[v.p]; }).length;
    var tot = vs.reduce(function (a, v) { return a + x(v); }, 0);
    $('rp-sum').innerHTML = '<b>' + vs.length + '</b> venues · <b>' + tA + '</b> Tier A · demand score <b>' + tot.toFixed(1) + '</b>' + (ours ? ' · <b>' + ours + '</b> marked ours' : '') +
      (st.r !== 'All' && PL[st.r] ? ' · <a href="/partner/playbook#play-' + PL[st.r].id + '">' + esc(PL[st.r].name) + '</a>' : '');
    var pr = $('acct-print-h'); if (pr) pr.textContent = (st.r === 'All' ? 'All ranges' : st.r) + ' · ' + (st.m === 'All' ? 'All Scotland' : st.m) + (st.t === 'All' ? '' : ' · Tier ' + st.t) + ' · ' + vs.length + ' venues';
    maps(vs); matrix(vs); cards(vs);
  }
  function start() {
    var app = $('rep-app'); if (!app) return;
    app.innerHTML = '<div class="rp-filters"><div class="rp-fr" id="rp-f-r"></div><div class="rp-fr2"><div id="rp-f-m"></div><div id="rp-f-t"></div>' +
      '<input type="search" id="rp-q" class="sell-q" placeholder="Find a venue, street, town or cuisine" aria-label="Find a venue"><div id="rp-f-o"></div><div id="rp-f-v" class="rp-view"></div></div><p class="rp-sum" id="rp-sum"></p></div>' +
      '<section class="rp-sec"><h2 class="rp-h">Where they are</h2><p class="rp-sub">Each dot is a venue: bigger means more proven demand in the range you picked; dark is Tier A, gold Tier B, grey Tier C; a ring marks your own customers. Tap a dot for the account.</p><div class="rp-maps" id="rp-maps"></div></section>' +
      '<section class="rp-sec"><h2 class="rp-h">Where each account&rsquo;s demand sits</h2><p class="rp-sub">The top 20 accounts in your selection against every range. A filled cell is a range guests name the venue for, with the dish they name; the stronger the colour, the deeper the demand. A venue strong in one range and empty in the next is a cross-sell conversation.</p><div id="rp-matrix"></div></section>' +
      '<section class="rp-sec"><h2 class="rp-h">The accounts</h2><p class="rp-sub">Ranked by demand in your selection. Open with the dish on each card; the colour bar shows how the venue&rsquo;s demand splits across ranges.</p><div id="rp-list"></div></section>';
    $('rp-q').oninput = function () { st.q = this.value.trim().toLowerCase(); st.more = 24; draw(); };
    ranges(); draw(true);
    var qv = new URLSearchParams(location.search).get('v');
    if (qv && byP[qv]) { st.q = ''; setTimeout(function () { drawer(byP[qv]); }, 60); }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
