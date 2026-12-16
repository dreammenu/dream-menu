/* Insights generator: the verdict, the signal strip and the charts (16 Dec 2026). Figures come from window.DM_GEN
   (behind sign-in); this file holds drawing code and words only. GNC.cards() returns the cards for one subject, with the
   chart that best answers the reader's reason first. Every card has a finding as its headline and a table view. */
(function () {
  'use strict';
  var doc = document, GN = ['Hospitality people', 'Food creators', 'Food lovers'];
  function el(t, c, x) { var e = doc.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
  function sv(t, a, x) { var e = doc.createElementNS('http://www.w3.org/2000/svg', t); for (var k in a) e.setAttribute(k, a[k]); if (x != null) e.textContent = x; return e; }
  var pc = function (x) { return x.toFixed(1) + '%'; }, p0 = function (x) { return Math.round(x) + '%'; };
  var pts = function (x) { return (x > 0 ? '+' : x < 0 ? '−' : '') + Math.abs(x).toFixed(1); };
  var clean = function (s) { return s.replace(' (all)', ''); }, dist = function (s) { return s.replace(/^.*?: /, ''); };
  var qn = function (q) { return q.replace(/^(\d{4})-(Q\d)$/, '$2 $1'); };
  function svg(w, h, label) { return sv('svg', { viewBox: '0 0 ' + w + ' ' + h, width: w, height: h, role: 'img', 'aria-label': label, 'class': 'gc-svg' }); }
  function nice(m) { var s = [1, 2, 2.5, 5, 10, 20, 25, 50]; for (var i = 0; i < s.length; i++) if (m / s[i] <= 5) return s[i]; return 100; }
  var cut = function (s, n) { return s.length > n ? s.slice(0, n - 1).trim() + '…' : s; };

  /* ---------- drawing ---------- */
  function line(w, Q, qs, Q2) {                       // Q2: a second series, for a comparison
    var h = Math.min(290, Math.max(220, w * .46)), L = 40, R = 56, T = 18, B = 34, s = svg(w, h, 'Share of answers by quarter with its margin of error');
    var P = Q.map(function (v, i) { if (!v) return null; var p = v[0] / 100, m = 196 * Math.sqrt(Math.max(p * (1 - p), .002) / v[1]); return { i: i, v: v[0], lo: Math.max(0, v[0] - m), hi: v[0] + m, n: v[2] }; }).filter(Boolean);
    var P2 = (Q2 || []).map(function (v, i) { return v ? { i: i, v: v[0], n: v[2] } : null; }).filter(Boolean);
    var mx = Math.max.apply(null, P.map(function (p) { return p.hi; }).concat(P2.map(function (p) { return p.v * 1.08; }))), st = nice(mx), top = Math.ceil(mx / st) * st;
    var X = function (i) { return L + (w - L - R) * i / (Q.length - 1); }, Y = function (v) { return T + (h - T - B) * (1 - v / top); };
    for (var g = 0; g <= top + .01; g += st) { s.appendChild(sv('line', { x1: L, x2: w - R, y1: Y(g), y2: Y(g), 'class': 'gc-gl' })); s.appendChild(sv('text', { x: L - 7, y: Y(g) + 4, 'text-anchor': 'end', 'class': 'gc-ax' }, +g.toFixed(1) + '%')); }
    qs.forEach(function (q, i) { s.appendChild(sv('text', { x: X(i), y: h - 12, 'text-anchor': 'middle', 'class': 'gc-ax' }, q.slice(5) + (i === 0 || q.slice(5) === 'Q1' ? ' ’' + q.slice(2, 4) : ''))); });
    s.appendChild(sv('path', { d: 'M' + P.map(function (p) { return X(p.i) + ' ' + Y(p.hi); }).join('L') + 'L' + P.slice().reverse().map(function (p) { return X(p.i) + ' ' + Y(p.lo); }).join('L') + 'Z', 'class': 'gc-band' }));
    s.appendChild(sv('path', { d: 'M' + P.map(function (p) { return X(p.i) + ' ' + Y(p.v); }).join('L'), 'class': 'gc-line' }));
    if (P2.length) { s.appendChild(sv('path', { d: 'M' + P2.map(function (p) { return X(p.i) + ' ' + Y(p.v); }).join('L'), 'class': 'gc-line2' })); P2.forEach(function (p, i) { s.appendChild(sv('circle', { cx: X(p.i), cy: Y(p.v), r: 4.5, 'class': 'gc-alt' })); if (i === P2.length - 1 && Math.abs(Y(p.v) - Y(P[P.length - 1].v)) > 14) s.appendChild(sv('text', { x: X(p.i) + 9, y: Y(p.v) + 5, 'class': 'gc-lab' }, pc(p.v))); }); }
    P.forEach(function (p, i) {
      s.appendChild(sv('circle', { cx: X(p.i), cy: Y(p.v), r: 5, 'class': p.n < 100 ? 'gc-dot gc-hollow' : 'gc-dot' }));
      if (i === P.length - 1) s.appendChild(sv('text', { x: X(p.i) + 9, y: Y(p.v) + 5, 'class': 'gc-lab gc-strong' }, pc(p.v)));
      s.appendChild(sv('rect', { x: X(p.i) - 22, y: T, width: 44, height: h - T - B, 'class': 'gc-hit', 'data-tip': qn(qs[p.i]) + '|' + pc(p.v) + ' of ' + p.n + ' answers' + (P2.filter(function (x) { return x.i === p.i; })[0] ? '|Compared with: ' + pc(P2.filter(function (x) { return x.i === p.i; })[0].v) : '') + '|Likely range ' + pc(p.lo) + ' to ' + pc(p.hi) }));
    });
    return s;
  }
  function scatter(w, pts_, o) {                       // pts_: {l,x,y,on,key,tip}
    var h = Math.min(400, Math.max(300, w * .56)), L = 46, R = 18, T = 20, B = 44, s = svg(w, h, o.label);
    var xs = pts_.map(function (p) { return p.x; }), ys = pts_.map(function (p) { return p.y; });
    var sx = nice(Math.max.apply(null, xs)), mx = Math.ceil(Math.max.apply(null, xs) / sx) * sx, hi = Math.max.apply(null, ys.concat(o.zero ? [1] : [0])), lo = Math.min.apply(null, ys.concat([0]));
    var sy = nice(hi - lo), y1 = Math.ceil(hi / sy) * sy, y0 = Math.floor(lo / sy) * sy;
    var fx = function (v) { return Math.sqrt(v / mx); }, X = function (v) { return L + (w - L - R) * fx(v); }, Y = function (v) { return T + (h - T - B) * (1 - (v - y0) / (y1 - y0)); };
    for (var g = y0; g <= y1 + .01; g += sy) { s.appendChild(sv('line', { x1: L, x2: w - R, y1: Y(g), y2: Y(g), 'class': o.zero && Math.abs(g) < .01 ? 'gc-base' : 'gc-gl' })); s.appendChild(sv('text', { x: L - 7, y: Y(g) + 4, 'text-anchor': 'end', 'class': 'gc-ax' }, o.zero ? pts(g).replace('.0', '') : +g.toFixed(1) + '%')); }
    [.02, .1, .25, .5, 1].forEach(function (f) { var v = mx * f; v = v < 1 || f === 1 ? +v.toFixed(1) : Math.round(v); s.appendChild(sv('text', { x: X(v), y: h - B + 18, 'text-anchor': f === 1 ? 'end' : 'middle', 'class': 'gc-ax' }, v + '%')); });
    s.appendChild(sv('text', { x: w - R, y: h - 6, 'text-anchor': 'end', 'class': 'gc-axt' }, o.x + ' →'));
    s.appendChild(sv('text', { x: L, y: 11, 'class': 'gc-axt' }, '↑ ' + o.y));
    var boxes = [], order = pts_.slice().sort(function (a, b) { return (a.on ? 1 : 0) - (b.on ? 1 : 0); });
    order.forEach(function (p) { s.appendChild(sv('circle', { cx: X(p.x), cy: Y(p.y), r: p.on ? 9 : 5, 'class': p.on ? 'gc-on' : p.key ? 'gc-alt' : 'gc-peer' })); boxes.push([X(p.x) - 5, Y(p.y) - 5, 10, 10, p]); });
    order.slice().sort(function (a, b) { return (b.on ? 1e3 : b.key ? 1e2 + b.x : b.x) - (a.on ? 1e3 : a.key ? 1e2 + a.x : a.x); }).slice(0, w < 480 ? 7 : 12).forEach(function (p) {
      var t = cut(p.l, 30), tw = t.length * (p.on ? 7.6 : 6.5) + 4, x = X(p.x), y = Y(p.y), r = p.on ? 13 : 9;
      var tries = [[x + r, y - 8], [x - r - tw, y - 8], [x - tw / 2, y - r - 14], [x - tw / 2, y + r - 1]];
      for (var i = 0; i < 4; i++) {
        var b = [tries[i][0], tries[i][1], tw, 15];
        if (b[0] < L || b[0] + tw > w - 2 || b[1] < 12 || b[1] + 15 > h - B) continue;
        if (boxes.some(function (c) { return c[4] !== p && b[0] < c[0] + c[2] && c[0] < b[0] + b[2] && b[1] < c[1] + c[3] && c[1] < b[1] + b[3]; })) continue;
        boxes.push(b); s.appendChild(sv('text', { x: b[0] + 2, y: b[1] + 12, 'class': 'gc-lab' + (p.on ? ' gc-strong' : '') }, t)); break;
      }
    });
    order.forEach(function (p) { s.appendChild(sv('circle', { cx: X(p.x), cy: Y(p.y), r: 13, 'class': 'gc-hit', 'data-tip': p.l + '|' + p.tip + (p.go ? '|Select to open' : ''), 'data-go': p.go || '' })); });
    return s;
  }
  function filtered(w, pts_, o, F) {                   // F: [label, test]; a row of chips above a scatter
    var b = el('div'), c = el('div', 'gc-chips'), h = el('div'); c.setAttribute('role', 'group'); c.setAttribute('aria-label', 'Filter the chart');
    F.forEach(function (f, i) {
      var n = pts_.filter(function (p) { return f[1](p) || p.on; }), k = el('button', null, f[0] + ' (' + pts_.filter(f[1]).length + ')'); k.type = 'button'; k.setAttribute('aria-pressed', i ? 'false' : 'true');
      k.onclick = function () { [].forEach.call(c.children, function (x) { x.setAttribute('aria-pressed', x === k ? 'true' : 'false'); }); h.textContent = ''; h.appendChild(scatter(w, n, o)); }; if (pts_.filter(f[1]).length) c.appendChild(k);
    });
    b.appendChild(c); h.appendChild(scatter(w, pts_, o)); b.appendChild(h); return b;
  }
  function bars(rows, fmt, o) {                        // rows: [label, value, href?, on?]
    o = o || {}; var b = el('div', 'gc-bars'), mx = o.max || Math.max.apply(null, rows.map(function (r) { return r[1]; })) || 1;
    rows.forEach(function (r) {
      var d = el('div', 'gc-b' + (r[3] ? ' on' : '') + (o.hl ? ' hl' : '')), g = !r[2] && (r[4] || (o.go && o.go(r))), a = el(r[2] ? 'a' : g ? 'button' : 'span', 'l', r[0]); if (r[2]) a.href = r[2]; if (g) { a.type = 'button'; a.setAttribute('data-go', g); }
      var t = el('i'), f = el('b'); f.style.width = (100 * r[1] / mx).toFixed(1) + '%'; t.appendChild(f);
      if (o.ref != null) { var m = el('u'); m.style.left = (100 * o.ref / mx).toFixed(1) + '%'; t.appendChild(m); }
      d.appendChild(a); d.appendChild(el('em', null, fmt(r))); d.appendChild(t); b.appendChild(d);
    });
    return b;
  }
  function index(rows) {                               // rows: [label, index(100 = everywhere), n]
    var b = el('div', 'gc-idx'), far = Math.max.apply(null, rows.map(function (r) { return Math.min(300, Math.abs(r[1] - 100)); })) || 1;
    rows.forEach(function (r) {
      var d = el('div', 'gc-x'), t = el('i'), f = el('b', r[1] >= 100 ? 'up' : 'dn'), k = Math.min(300, Math.abs(r[1] - 100)) / far * 50;
      f.style.width = k.toFixed(1) + '%'; f.style[r[1] >= 100 ? 'left' : 'right'] = '50%'; t.appendChild(f);
      d.appendChild(el('span', null, r[0])); d.appendChild(t); d.appendChild(el('em', null, r[1] >= 200 ? (r[1] / 100).toFixed(1) + '×' : r[1] === 100 ? 'same' : (r[1] > 100 ? '+' : '−') + Math.abs(r[1] - 100) + '%')); b.appendChild(d);
    });
    return b;
  }
  function dumbbell(w, rows, A, B, fmt) {              // rows: [label, a, b]; a = this subject, b = the comparison
    var b = el('div', 'gc-dbs'), mx = Math.max.apply(null, rows.map(function (r) { return Math.max(r[1], r[2]); })) * 1.08 || 1;
    b.appendChild(legend([['c1', A], ['cm', B]]));
    rows.forEach(function (r) {
      var d = el('div', 'gc-db'), t = el('i'), x = 100 * r[1] / mx, y = 100 * r[2] / mx, j = el('s'), u = el('u'), v = el('b');
      j.style.left = Math.min(x, y) + '%'; j.style.width = Math.abs(x - y) + '%'; u.style.left = y + '%'; v.style.left = x + '%';
      t.appendChild(j); t.appendChild(u); t.appendChild(v); t.setAttribute('data-tip', r[0] + '|' + A + ': ' + fmt(r[1]) + '|' + B + ': ' + fmt(r[2]));
      d.appendChild(el('span', null, r[0])); var m = el('em', null, fmt(r[1])); m.appendChild(el('small', null, ' v ' + fmt(r[2]))); d.appendChild(m); d.appendChild(t); b.appendChild(d);
    });
    return b;
  }
  function legend(x) { var l = el('p', 'gc-leg'); x.forEach(function (i) { var s = el('span'); s.appendChild(el('i', i[0])); s.appendChild(doc.createTextNode(i[1])); l.appendChild(s); }); return l; }
  function ranges(w, G) {                              // share per group with its margin of error
    var h = 150, L = w < 420 ? 118 : 142, R = 52, s = svg(w, h, 'Share within each group with its margin of error');
    var P = G.map(function (g) { var n = g[0] ? g[1] / g[0] * 100 : 0, p = g[0] / 100, m = n ? 196 * Math.sqrt(Math.max(p * (1 - p), .001) / n) : 0; return [g[0], Math.max(0, g[0] - m), g[0] + m, g[1]]; });
    var mx = Math.max.apply(null, P.map(function (p) { return p[2]; })) || 1, X = function (v) { return L + (w - L - R) * v / mx; };
    s.appendChild(sv('line', { x1: L, x2: L, y1: 8, y2: h - 10, 'class': 'gc-base' }));
    P.forEach(function (p, i) {
      var y = 30 + i * 44; s.appendChild(sv('text', { x: 0, y: y + 5, 'class': 'gc-lab' }, GN[i]));
      s.appendChild(sv('line', { x1: X(p[1]), x2: X(p[2]), y1: y, y2: y, 'class': 'gc-rng' })); s.appendChild(sv('circle', { cx: X(p[0]), cy: y, r: 8, 'class': 'gc-on' }));
      s.appendChild(sv('text', { x: w, y: y + 5, 'text-anchor': 'end', 'class': 'gc-lab gc-strong' }, pc(p[0])));
      s.appendChild(sv('rect', { x: L, y: y - 18, width: w - L, height: 36, 'class': 'gc-hit', 'data-tip': GN[i] + '|' + pc(p[0]) + '|Likely range ' + pc(p[1]) + ' to ' + pc(p[2]) }));
    });
    return s;
  }
  var TILE = [[0, 1, 1, 'City Centre'], [0, 0, 1, 'Finnieston'], [0, 0, 0, 'West End'], [0, 1, 0, 'Woodlands'], [0, 1, 2, 'Southside'], [0, 2, 1, 'East End'],
    [1, 1, 1, 'Old Town'], [1, 1, 0, 'New Town'], [1, 0, 0, 'Stockbridge'], [1, 2, 0, 'Leith'], [1, 1, 2, 'Southside']];
  function tiles(vals) {                               // vals[i]: {big, small, tone, on, tip} in the order of D.dist
    var box = el('div', 'gc-cities');
    ['Glasgow', 'Edinburgh'].forEach(function (c, ci) {
      var d = el('div'), g = el('div', 'gc-tiles'); d.appendChild(el('b', 'gc-city', c));
      TILE.forEach(function (t, i) {
        if (t[0] !== ci) return; var v = vals[i], x = el('div', 'gc-tile' + (v.on ? ' on' : '') + (v.tone ? '' : ' nil'));
        x.style.gridColumn = t[1] + 1; x.style.gridRow = t[2] + 1; if (v.tone) x.style.background = v.tone;
        x.appendChild(el('span', null, t[3])); x.appendChild(el('strong', null, v.big)); if (v.small) x.appendChild(el('small', null, v.small)); x.setAttribute('data-tip', v.tip + (v.go ? '|Select to open' : '')); if (v.go) { x.setAttribute('data-go', v.go); x.tabIndex = 0; x.setAttribute('role', 'button'); } g.appendChild(x);
      });
      d.appendChild(g); box.appendChild(d);
    });
    return box;
  }
  var mix = function (c, p) { return 'color-mix(in srgb, var(--' + c + ') ' + Math.round(p) + '%, var(--card))'; };
  function plates(rows) {                              // rows: {course, dish, ring 0-100, big, small}
    var b = el('div', 'gc-plates');
    rows.forEach(function (r) {
      var d = el('div', 'gc-plate'), s = svg(96, 96, r.course), c = 2 * Math.PI * 40;
      s.appendChild(sv('circle', { cx: 48, cy: 48, r: 40, 'class': 'gc-ring0' })); s.appendChild(sv('circle', { cx: 48, cy: 48, r: 30, 'class': 'gc-well' }));
      s.appendChild(sv('circle', { cx: 48, cy: 48, r: 40, 'class': 'gc-ring', 'stroke-dasharray': (c * Math.min(100, r.ring) / 100).toFixed(1) + ' ' + c.toFixed(1), transform: 'rotate(-90 48 48)' }));
      s.appendChild(sv('text', { x: 48, y: 54, 'text-anchor': 'middle', 'class': 'gc-plt' }, r.big));
      d.appendChild(s); d.appendChild(el('small', null, r.course)); var nb = el(r.go ? 'button' : 'b', 'n', r.dish); if (r.go) { nb.type = 'button'; nb.setAttribute('data-go', r.go); } d.appendChild(nb); d.appendChild(el('span', null, r.small)); b.appendChild(d);
    });
    return b;
  }
  function treemap(w, rows, hl) {                      // hl: rows carry a third value marking the subject
    var h = Math.min(300, Math.max(220, w * .5)), box = el('div', 'gc-tree'), T = rows.reduce(function (a, r) { return a + r[1]; }, 0), mx = rows[0][1]; box.style.height = h + 'px';
    var R = rows.map(function (r) { return { r: r, a: r[1] / T * w * h }; }), x = 0, y = 0, W = w, H = h;
    function worst(a, s) { var t = a.reduce(function (m, i) { return m + i.a; }, 0); return Math.max.apply(null, a.map(function (i) { return Math.max(s * s * i.a / (t * t), t * t / (s * s * i.a)); })); }
    while (R.length) {
      var s = Math.min(W, H), row = [R.shift()]; while (R.length && worst(row.concat(R[0]), s) <= worst(row, s)) row.push(R.shift());
      var t = row.reduce(function (m, i) { return m + i.a; }, 0), d = t / s, o = 0;
      row.forEach(function (i) {
        var l = i.a / d, c = el('div', 'gc-cell'), q = W >= H ? [x, y + o, d, l] : [x + o, y, l, d]; o += l;
        c.style.cssText = 'left:' + q[0] + 'px;top:' + q[1] + 'px;width:' + Math.max(0, q[2] - 2) + 'px;height:' + Math.max(0, q[3] - 2) + 'px;background:' + (hl ? i.r[2] ? 'var(--ink);color:var(--paper)' : mix('gcm', 30 + 30 * i.r[1] / mx) : mix('gc1', 12 + 34 * i.r[1] / mx));
        if (q[2] > 62 && q[3] > 40) { c.appendChild(el('b', null, p0(100 * i.r[1] / T))); if (q[3] > 54) c.appendChild(el('span', null, i.r[0])); }
        c.setAttribute('data-tip', i.r[0] + '|' + i.r[1] + ' people, ' + p0(100 * i.r[1] / T) + (i.r[3] ? '|Select to open' : '')); if (i.r[3]) { c.setAttribute('data-go', i.r[3]); c.tabIndex = 0; c.setAttribute('role', 'button'); c.setAttribute('aria-label', 'Open ' + i.r[0]); } box.appendChild(c);
      });
      if (W >= H) { x += d; W -= d; } else { y += d; H -= d; }
    }
    return box;
  }
  function web(w, name, rows) {                        // rows: [label, n, lift]; nearer = stronger pull, bigger = more people
    var h = Math.min(380, Math.max(310, w * .62)), s = svg(w, h, 'What goes with ' + name), cx = w / 2, cy = h / 2, mxl = Math.max.apply(null, rows.map(function (r) { return Math.log(r[2]); })), mnl = Math.min.apply(null, rows.map(function (r) { return Math.log(r[2]); })), mxn = Math.max.apply(null, rows.map(function (r) { return r[1]; }));
    var rx = Math.min(w / 2 - 62, 250), ry = h / 2 - 42, G = [];
    rows.forEach(function (r, i) {
      var a = -Math.PI / 2 + i * 2 * Math.PI / rows.length, k = 1 - .34 * (mxl > mnl ? (Math.log(r[2]) - mnl) / (mxl - mnl) : 0), x = cx + rx * k * Math.cos(a), y = cy + ry * k * Math.sin(a), q = 7 + 13 * Math.sqrt(r[1] / mxn);
      s.appendChild(sv('line', { x1: cx, y1: cy, x2: x, y2: y, 'class': 'gc-spoke', 'stroke-width': (1 + 4 * r[1] / mxn).toFixed(1) })); G.push([r, x, y, q]);
    });
    G.forEach(function (g) {
      s.appendChild(sv('circle', { cx: g[1], cy: g[2], r: g[3], 'class': 'gc-sat' }));
      var up = g[2] < cy - 4, ty = up ? g[2] - g[3] - 18 : g[2] + g[3] + 15;
      s.appendChild(sv('text', { x: g[1], y: ty, 'text-anchor': 'middle', 'class': 'gc-lab gc-halo' }, cut(g[0][0], 20))); s.appendChild(sv('text', { x: g[1], y: ty + 13, 'text-anchor': 'middle', 'class': 'gc-ax gc-halo' }, g[0][2].toFixed(1) + '×'));
      s.appendChild(sv('circle', { cx: g[1], cy: g[2], r: Math.max(16, g[3]), 'class': 'gc-hit', 'data-tip': g[0][0] + '|' + g[0][2].toFixed(1) + ' times as likely as in an average answer|' + g[0][1] + ' answers name both|Select to open', 'data-go': g[0][3] || '' }));
    });
    s.appendChild(sv('circle', { cx: cx, cy: cy, r: 34, 'class': 'gc-hub' })); var ws = name.split(' and '); (ws.length > 1 ? [ws[0] + ' &', ws[1]] : [name]).forEach(function (t, i, a) { s.appendChild(sv('text', { x: cx, y: cy + 4 + (i - (a.length - 1) / 2) * 13, 'text-anchor': 'middle', 'class': 'gc-hubt' }, cut(t, 11))); });
    return s;
  }
  function butterfly(rows, on, go) {
    var b = el('div', 'gc-fly'), mx = Math.max.apply(null, rows.map(function (r) { return Math.max(r[1], r[2]); })); b.appendChild(legend([['c2', 'Want it gone'], ['c1', 'Want more of it']]));
    rows.forEach(function (r) {
      var d = el('div', 'gc-f' + (r[0] === on ? ' on' : '')), L = el('i', 'a'), R = el('i', 'z'), x = el('b'), y = el('b'); x.style.width = 100 * r[1] / mx + '%'; y.style.width = 100 * r[2] / mx + '%'; L.appendChild(x); R.appendChild(y);
      var fg = go && r[0] !== on && go(r), fb = el(fg ? 'button' : 'span', 'n', r[0]); if (fg) { fb.type = 'button'; fb.setAttribute('data-go', fg); } d.appendChild(fb); d.appendChild(el('em', null, pc(r[1]))); d.appendChild(L); d.appendChild(R); d.appendChild(el('em', null, pc(r[2]))); b.appendChild(d);
    });
    return b;
  }
  function hist(w, A, B) {
    var h = 230, L = 8, s = svg(w, h, 'Confidence scores out of 10, next 3 and next 12 months'), mx = Math.max.apply(null, A.concat(B)), bw = (w - 2 * L) / 10, mid = 112, H = 84;
    for (var i = 0; i < 10; i++) {
      var x = L + i * bw + 1, a = H * A[i] / mx, c = H * B[i] / mx;
      s.appendChild(sv('rect', { x: x, y: mid - 12 - a, width: bw - 2, height: a, rx: 3, 'class': 'gc-f1' })); s.appendChild(sv('rect', { x: x, y: mid + 12, width: bw - 2, height: c, rx: 3, 'class': 'gc-f2' }));
      s.appendChild(sv('text', { x: x + bw / 2 - 1, y: mid + 5, 'text-anchor': 'middle', 'class': 'gc-lab' }, i + 1));
      s.appendChild(sv('rect', { x: x, y: 0, width: bw - 2, height: h, 'class': 'gc-hit', 'data-tip': 'Score ' + (i + 1) + ' out of 10|Next 3 months: ' + A[i] + ' operators|Next 12 months: ' + B[i] + ' operators' }));
    }
    return s;
  }
  function stack(rows, keys) {                         // rows: [label, [counts]]; keys: [class, label]
    var b = el('div', 'gc-stk'); b.appendChild(legend(keys));
    rows.forEach(function (r) {
      var t = r[1].reduce(function (a, x) { return a + x; }, 0), d = el('div', 'gc-st'); d.appendChild(el('span', null, r[0] + ' (' + t + ')')); var g = el('div');
      r[1].forEach(function (x, i) { if (!x) return; var s = el('i', keys[i][0], x / t >= .09 ? p0(100 * x / t) : ''); s.style.flexGrow = x; s.setAttribute('data-tip', keys[i][1] + '|' + x + ' of ' + t + ' operators'); g.appendChild(s); });
      d.appendChild(g); b.appendChild(d);
    });
    return b;
  }
  function heat(P) {
    var t = el('table', 'gc-heat nostack'), h = t.createTHead().insertRow(), mx = 0, mn = 100; P[2].forEach(function (r) { r.forEach(function (v) { mx = Math.max(mx, v); mn = Math.min(mn, v); }); });
    h.appendChild(el('th', null, 'Pressure')); P[1].forEach(function (a) { var x = el('th', null, a.replace(/ \(.*| \/.*|\/.*/g, '')); x.scope = 'col'; h.appendChild(x); });
    var b = t.createTBody(); P[0].forEach(function (p, i) { var r = b.insertRow(), x = el('th', null, p); x.scope = 'row'; r.appendChild(x); P[2][i].forEach(function (v, j) { var c = r.insertCell(); c.textContent = v + '%'; c.style.background = mix('gc1', 6 + 46 * (v - mn) / (mx - mn || 1)); c.setAttribute('data-tip', p + '|' + v + '% have: ' + P[1][j] + '|of ' + P[3][i] + ' operators under this pressure'); }); });
    var o = el('div', 'gc-scroll'); o.tabIndex = 0; o.appendChild(t); return o;
  }

  var gbp = function (x) { return '\u00a3' + x.toFixed(2).replace('.00', ''); };
  function price(w, pm, q) {                           // the price strip, with a slider and a simple profit sum
    var P = pm.p, b = el('div', 'gc-price'), lo = P[0][0], hi = P[P.length - 1][0], cap = Math.min(hi, pm.q ? pm.q[2] * 2.2 : hi), Q = P.filter(function (x) { return x[0] <= cap; }), over = P.length - Q.length, h = 112, L = 8, s = svg(w, h, 'Prices on Scottish menus');
    var X = function (v) { return L + (w - 2 * L) * (v - lo) / Math.max(.5, cap - lo); }, cols = {}, st = nice(cap - lo);
    if (pm.q) s.appendChild(sv('rect', { x: X(pm.q[0]), y: 4, width: Math.max(2, X(Math.min(cap, pm.q[2])) - X(pm.q[0])), height: 78, 'class': 'gc-band' }));
    Q.forEach(function (x) { var c = Math.round(X(x[0]) / 11), n = cols[c] = (cols[c] || 0) + 1; s.appendChild(sv('circle', { cx: c * 11, cy: Math.max(10, 78 - (n - 1) * 10), r: 4.6, 'class': 'gc-peer gc-live', 'data-tip': gbp(x[0]) + '|' + x[1] + '|' + x[2] + (x[3] ? ', ' + x[3] : '') })); });
    for (var g = Math.ceil(lo / st) * st; g <= cap; g += st) s.appendChild(sv('text', { x: X(g), y: 104, 'text-anchor': 'middle', 'class': 'gc-ax' }, gbp(g)));
    var m = sv('line', { y1: 0, y2: 88, 'class': 'gc-mark' }); s.appendChild(m); b.appendChild(s);
    var f = el('div', 'gc-tool'), inp = function (t, a, v, fmt) { var l = el('label'), o = el('output'), i = el('input'); i.type = 'range'; i.min = a[0]; i.max = a[1]; i.step = a[2]; i.value = v; var sp = el('span', null, t + ' '); sp.appendChild(o); l.appendChild(sp); l.appendChild(i); f.appendChild(l); return [i, o, fmt]; };
    var mid = pm.q ? pm.q[1] : P[Math.floor(P.length / 2)][0], I = [inp('Your price', [Math.max(1, Math.floor(lo)), Math.ceil(cap), .25], Math.round(mid * 4) / 4, gbp), inp('Ingredient cost, share of price before VAT', [15, 50, 1], 30, function (x) { return x + '%'; }), inp('Portions a week', [5, 200, 5], 30, function (x) { return x; })], out = el('p', 'gc-ans'); out.setAttribute('aria-live', 'polite');
    var up = function () { var v = I.map(function (x) { var n = +x[0].value; x[1].textContent = x[2](n); return n; }), below = P.filter(function (x) { return x[0] < v[0]; }).length, net = v[0] / 1.2, gp = net * (1 - v[1] / 100); m.setAttribute('x1', X(v[0])); m.setAttribute('x2', X(v[0]));
      out.textContent = ''; out.appendChild(el('b', null, below === 0 ? 'Cheaper than every one shown' : below === P.length ? 'Dearer than every one shown' : 'Dearer than ' + p0(100 * below / P.length) + ' of them')); out.appendChild(doc.createTextNode('. You would keep ' + gbp(gp) + ' a portion after VAT and ingredients, or about \u00a3' + Math.round(gp * v[2]).toLocaleString('en-GB') + ' a week. To hold that ingredient cost, spend no more than ' + gbp(net * v[1] / 100) + ' a plate.')); };
    I.forEach(function (x) { x[0].oninput = up; }); b.appendChild(f); b.appendChild(out); if (over) b.appendChild(el('p', 'gc-n', over + ' dearer ' + (over === 1 ? 'line is' : 'lines are') + ' off the right of the chart: see the table.')); up(); return b;
  }
  function explorer(rows) {
    var b = el('div', 'gc-find'), i = el('input'), n = el('p', 'gc-n'), u = el('ul'); i.type = 'search'; i.placeholder = 'Search dishes, venues or cities'; i.setAttribute('aria-label', i.placeholder); n.setAttribute('aria-live', 'polite');
    var go = function () { var t = i.value.trim().toLowerCase(), m = rows.filter(function (r) { return !t || r.slice(1).join(' ').toLowerCase().indexOf(t) >= 0; }); u.textContent = ''; m.slice(0, 12).forEach(function (r) { var l = el('li'); l.appendChild(el('b', null, r[1])); l.appendChild(el('em', null, gbp(r[0]))); l.appendChild(el('span', null, r[2] + (r[3] ? ', ' + r[3] : ''))); u.appendChild(l); }); n.textContent = m.length ? m.length + ' found' + (m.length > 12 ? ', first 12 shown' : '') : 'Nothing matches. Try another word.'; };
    i.oninput = go; b.appendChild(i); b.appendChild(n); b.appendChild(u); go(); return b;
  }
  function known(K, find) {
    var u = el('ol', 'gc-known'); K.forEach(function (k) { var l = el('li'), a = el(k[2] ? 'a' : 'b', 'v', k[0]); if (k[2]) a.href = k[2]; l.appendChild(a); l.appendChild(el('small', null, k[1] + ' people')); var d = el('div'); k[3].forEach(function (x) { var g = find('dish', x) || find('drink', x), e = el(g ? 'button' : 'span', 'gc-pill', x); if (g) { e.type = 'button'; e.setAttribute('data-go', g); } d.appendChild(e); }); l.appendChild(d); u.appendChild(l); }); return u;
  }
  /* ---------- two subjects side by side ---------- */
  function compare(S, B, f, D, low) {
    var a = S.w[''], b = B.w[''], x = el('div', 'gc-cmp'), A1 = clean(S.l), B1 = clean(B.l), rows = [], row = function (n, u, v, w) { rows.push([n, u, v, w]); };
    if (f === 'trading') { row('Trading worse', a.worse + '%', b.worse + '%'); row('Trading better', a.better + '%', b.better + '%'); row('Supplier prices rising fast', a.fast + '%', b.fast + '%'); row('Confidence, next 3 months', a.c3.toFixed(1), b.c3.toFixed(1)); row('Confidence, next 12 months', a.c12.toFixed(1), b.c12.toFixed(1)); row('Top pressure', a.ps[0][0], b.ps[0][0]); row('Operators', a.n, b.n); }
    else {
      row('Share', pc(a.p), pc(b.p), a.p > b.p ? 1 : b.p > a.p ? 2 : 0); row('People', a.n, b.n); if (a.r && b.r) row('Rank', '#' + a.r + ' of ' + a.of, '#' + b.r + ' of ' + b.of);
      if (a.mv || b.mv) { var t = function (m) { return m ? pts(m[2]) + ' points, ' + (m[3] ? 'clear' : 'not clear') : 'Too few to say'; }; row('Change since late 2025', t(a.mv), t(b.mv)); }
      if (a.su || b.su) { var z = function (s) { return s ? p0(s[1]) : 'Not read'; }; row('On Scottish menus', z(a.su), z(b.su)); }
      if ((a.pm && a.pm.q) || (b.pm && b.pm.q)) { var y = function (p) { return p && p.q ? gbp(p.q[1]) : 'Too few'; }; row('Typical price', y(a.pm), y(b.pm)); }
      var o = function (w) { return w.pl && w.pl[0] ? w.pl[0][0] + ' (' + w.pl[0][1] + ')' : 'Nobody stands out'; }; row('Named most', o(a), o(b));
      if (a.st || b.st) { var h = function (w) { return w.st ? w.st.slice(0, 2).map(function (s) { return s[0]; }).join(', ') : 'Too few'; }; row('Described as', h(a), h(b)); }
      if (a.g && b.g) GN.forEach(function (n, i) { row(n, pc(a.g[i][0]), pc(b.g[i][0]), a.g[i][0] > b.g[i][0] ? 1 : b.g[i][0] > a.g[i][0] ? 2 : 0); });
    }
    if (f !== 'trading') {
      var p = a.p / 100, r = b.p / 100, same = a.b === b.b, v = same ? (p + r - (p - r) * (p - r)) / a.b : p * (1 - p) / a.b + r * (1 - r) / b.b, sure = Math.abs(p - r) > 1.96 * Math.sqrt(v), hi = p >= r ? A1 : B1, lo = p >= r ? B1 : A1, k = Math.max(p, r) / Math.max(.0001, Math.min(p, r));
      x.appendChild(el('p', 'gc-say', a.p === b.p ? A1 + ' and ' + low(B1) + ' are level, at ' + pc(a.p) + ' each.' : sure ? hi + ' is clearly ahead of ' + low(lo) + ', named ' + k.toFixed(1) + ' times as often.' : hi + ' is ahead of ' + low(lo) + ', but the gap could be chance.'));
    }
    var t2 = el('table', 'nostack'), hr = t2.createTHead().insertRow(); ['', A1, B1].forEach(function (c) { var e = el('th', null, c); e.scope = 'col'; hr.appendChild(e); }); var tb = t2.createTBody();
    rows.forEach(function (q) { var e = tb.insertRow(), h = el('th', null, q[0]); h.scope = 'row'; e.appendChild(h); [1, 2].forEach(function (i) { var c = e.insertCell(); c.textContent = q[i]; if (q[3] === i) c.className = 'win'; }); });
    x.appendChild(t2); return x;
  }

  /* ---------- the cards ---------- */
  var ORDER = { sell: ['su', 'own', 'kf', 'gw', 'price', 'meal', 'ds', 'co', 'ps', 'act'], menu: ['su', 'gw', 'price', 'meal', 'kd', 'md', 'ex', 'hc', 'gi', 'dm', 'er'], stock: ['su', 'kd', 'md', 'ex', 'fam', 'time', 'co', 'gi'], trends: ['time', 'gtime', 'mom', 'tv', 'su'], content: ['gw', 'wy', 'own', 'kf', 'meal', 'dm', 'tv', 'co'], location: ['dz', 'ms', 'map', 'kf', 'gi', 'ci', 'own'],
    benchmark: ['kf', 'price', 'own', 'gw', 'rank', 'su', 'er', 'tr'], trading: ['vs', 'pa', 'hist'], eat: ['kf', 'own', 'map', 'dm', 'meal'] };
  function cards(q, S, W, A, D, low, find, B) {       // B: the subject compared with, if any
    var C = [], nm = clean(S.l), f = q.f, me = f + '|' + q.i, add = function (k, kick, claim, sub, draw, head, rows, note, wide) { C.push({ k: k, kick: kick, claim: claim, sub: sub, draw: draw, head: head, rows: rows, note: note, wide: wide }); };
    var cap = function (s) { return s.charAt(0).toUpperCase() + s.slice(1); };
    var peers = D.opt.filter(function (o) { return o[0] === f && (f === 'area' ? D.d[f + '|' + o[2]].c === S.c : D.d[f + '|' + o[2]].c === S.c); }).map(function (o) { return { k: f + '|' + o[2], s: D.d[f + '|' + o[2]] }; });
    var CN = { Starter: 'starters', Main: 'mains', Side: 'sides', Dessert: 'desserts', 'Soft drink': 'soft drinks', 'Alcoholic drink': 'alcoholic drinks', Ingredient: 'ingredients', 'Kind of venue': 'kinds of venue', 'What people praise': 'things people praise', District: 'districts', 'City or town': 'cities and towns', 'Trend people want gone': 'tired trends', 'Trend people want more of': 'wanted trends' }[S.c];

    if ((q.p === 'sales' || q.p === 'supplier') && S.ac) {
      var kn = S.ac.filter(function (x) { return x[5] === 'k'; }), pi = S.ac.filter(function (x) { return x[5] === 'p'; }), dd = f === 'dish' || f === 'drink' || f === 'ingredient';
      add('ac', 'Accounts to call', dd && pi.length ? 'Pitch ' + pi.length + (kn.length ? ' and protect ' + kn.length : '') : kn.length + ' account' + (kn.length > 1 ? 's' : '') + ' to start with', dd ? 'From the rep sheet. Tier A is the top 25 accounts, B the next 50' : 'From the rep sheet, best score first. Tier A is the top 25 accounts', function () {
        var b = el('div', 'gc-acs'), part = function (t, L) { if (!L.length) return; var d = el('div'), u = el('ol', 'gc-ac'); if (t) d.appendChild(el('h5', null, t)); L.forEach(function (x) { var li = el('li'), a = el('a', null, x[0]); a.href = x[1]; li.appendChild(el('i', 't' + x[3], x[3])); var m = el('div'); m.appendChild(a); m.appendChild(el('small', null, x[2] + ' · ' + x[4])); li.appendChild(m); u.appendChild(li); }); d.appendChild(u); b.appendChild(d); };
        part(dd ? (f === 'ingredient' ? 'Pitch it: named for a dish it suits, not yet for ' + low(nm) : 'Pitch it: named for something similar, not for it') : '', dd ? pi : kn); if (dd) part('Protect it: already named for it', kn);
        var all = el('a', 'gn-link', 'Open the full rep sheet'); all.href = A.rg ? '/partner/accounts?range=' + encodeURIComponent(A.rg) : '/partner/accounts'; b.appendChild(all); return b;
      }, ['Account', 'Town', 'Tier', 'Why', 'Type'], S.ac.map(function (x) { return [x[0], x[2], x[3], x[4], dd ? (x[5] === 'p' ? 'Pitch' : 'Protect') : '']; }), dd ? 'Not being named is not proof that a venue does not sell it. Check the menu first.' : null, true);
    }

    if (f === 'trading') {
      var all = D.d['trading|all'].w[''], seg = q.i !== 'all', K = [['k1', 'Much worse'], ['k2', 'Worse'], ['k0', 'About the same'], ['k3', 'Better'], ['k4', 'Much better'], ['kx', 'Unsure']];
      var rowsV = (seg ? [[nm, A.vs], ['All operators', all.vs]] : D.opt.filter(function (o) { return o[0] === 'trading'; }).map(function (o) { return [o[3], D.d['trading|' + o[2]].w[''].vs]; }));
      add('vs', 'Trading', A.worse > A.better ? A.worse + '% are trading worse than a year ago, against ' + A.better + '% trading better' : A.better + '% are trading better than a year ago, against ' + A.worse + '% trading worse', 'Trading against a year ago', function () { return stack(rowsV, K); }, ['Operators'].concat(K.map(function (k) { return k[1]; })), rowsV.map(function (r) { return [r[0]].concat(r[1]); }), null, 1);
      add('hist', 'Confidence', A.c3 > A.c12 + .05 ? 'Operators are a little surer of the next 3 months than of the next 12' : A.c12 > A.c3 + .05 ? 'Operators are a little surer of the next 12 months than of the next 3' : 'Confidence is the same for the next 3 and 12 months', 'Number of operators giving each score out of 10', function (w) { var b = el('div'); b.appendChild(legend([['c1', 'Next 3 months, average ' + A.c3.toFixed(1)], ['c2', 'Next 12 months, average ' + A.c12.toFixed(1)]])); b.appendChild(hist(w, A.h3, A.h12)); return b; }, ['Score', 'Next 3 months', 'Next 12 months'], A.h3.map(function (x, i) { return [i + 1, x, A.h12[i]]; }));
      if (seg) { var ap = {}; all.ps.forEach(function (x) { ap[x[0]] = x[1]; }); var pr = A.ps.filter(function (x) { return ap[x[0]] != null; }), gap = pr.slice().sort(function (a, b) { return Math.abs(b[1] - ap[b[0]]) - Math.abs(a[1] - ap[a[0]]); })[0];
        add('ps', 'Pressures', Math.abs(gap[1] - ap[gap[0]]) < 20 ? 'Much the same pressures as operators overall' : cap(low(gap[0])) + ' weigh' + (/s$/.test(gap[0]) ? '' : 's') + (gap[1] > ap[gap[0]] ? ' more' : ' less') + ' here than across all operators', 'Share naming each pressure', function (w) { return dumbbell(w, pr.map(function (x) { return [x[0], x[1], ap[x[0]]]; }), nm, 'All operators', p0); }, ['Pressure', nm, 'All operators'], pr.map(function (x) { return [x[0], x[1] + '%', ap[x[0]] + '%']; }), 'Small groups: a gap of under 20 points could be chance.');
      } else add('ps', 'Pressures', cap(A.ps.filter(function (x) { return x[1] === A.ps[0][1]; }).map(function (x) { return low(x[0]); }).join(' and ')) + ' top the list, each named by ' + A.ps[0][1] + '% of operators'.replace('each ', ''), 'Share of operators naming each pressure', function () { return bars(A.ps, function (r) { return r[1] + '%'; }, { max: 100 }); }, ['Pressure', 'Share'], A.ps.map(function (x) { return [x[0], x[1] + '%']; }));
      if (A.pa) { var best = [0, 0, 0]; A.pa[2].forEach(function (r, i) { r.forEach(function (v, j) { if (v > best[0]) best = [v, i, j]; }); });
        add('pa', 'Pressure and response', 'Under pressure from ' + low(A.pa[0][best[1]]) + ', ' + best[0] + '% have turned to ' + low(A.pa[1][best[2]]), 'Of the operators under each pressure, the share who have taken each action', function () { return heat(A.pa); }, ['Pressure'].concat(A.pa[1]), A.pa[0].map(function (p, i) { return [p].concat(A.pa[2][i].map(function (v) { return v + '%'; })); }), 'Operators could pick several pressures and actions, so this shows what goes together, not what caused what.', 1); }
      add('act', 'Response', cap(low(A.act[0][0])) + (/s$/.test(A.act[0][0]) ? ' are' : ' is') + ' the most common move so far', 'Operators who have done each', function () { return bars(A.act, function (r) { return r[1]; }, { max: A.n }); }, ['Action', 'Operators'], A.act);
      add('sig', 'Warning signs', cap(low(A.sig[0][0])) + (A.sig[0][1] * 2 >= A.n ? ' is the sign most operators see' : ' is the sign operators report most'), 'Operators seeing each sign', function () { return bars(A.sig, function (r) { return r[1]; }, { max: A.n }); }, ['Sign', 'Operators'], A.sig);
      add('sup', 'Support', A.sup[0][1] + ' of ' + A.n + ' want ' + low(A.sup[0][0]), 'Support operators ask for', function () { return bars(A.sup, function (r) { return r[1]; }, { max: A.n }); }, ['Support', 'Operators'], A.sup);
      return sort(C, q.r);
    }
    if (A.q && A.q.filter(Boolean).length > 2) {
      var mv = A.mv, ss = A.ss;
      add('time', 'Over time', mv && mv[3] ? (mv[2] > 0 ? 'A clear rise: ' : 'A clear fall: ') + pc(mv[0]) + ' in late 2025, ' + pc(mv[1]) + ' since April 2026' : 'No clear trend once the margin of error is counted', 'Share of answers each quarter' + (f === 'drink' ? ', original drink question' : ''), function (w) { var b2 = B && B.w[''].q; if (!b2) return line(w, A.q, D.qs); var b = el('div'); b.appendChild(legend([['c1', nm], ['c2', clean(B.l)]])); b.appendChild(line(w, A.q, D.qs, b2)); return b; },
        ['Quarter', 'Share', 'Answers'], A.q.map(function (v, i) { return [qn(D.qs[i]), v ? pc(v[0]) : 'Too few', v ? v[2] : '']; }), (ss ? 'Season check, September to December: ' + pc(ss[0]) + ' in 2025, ' + pc(ss[1]) + ' in 2026, ' + (ss[2] ? 'a clear move' : 'not a clear move') + '. ' : '') + 'The band is the likely range (95%). Hollow points have under 100 answers.' + (f === 'ingredient' ? ' Food answers only.' : ''));
    }
    var gr = A.gr && D.gr[S.c + '|' + A.gr];
    if (gr) {
      var sib = peers.filter(function (p) { return p.s.w[''].gr === A.gr; }).map(function (p) { return [p.s.l, p.s.w[''].n, p.k === me, p.k === me ? '' : p.k.replace('|', '::')]; }).sort(function (a, b) { return b[1] - a[1]; }), gl = low(A.gr), gm = gr.mv;
      if (sib.length > 2) { var sp = sib.findIndex(function (x) { return x[2]; }); add('fam', 'Its food group', sp ? 'In the ' + gl + ' group, it sits behind ' + sib.slice(0, Math.min(sp, 2)).map(function (x) { return low(x[0]); }).join(' and ') : 'It leads the ' + gl + ' group, ahead of ' + low(sib[1][0]), 'The group is ' + pc(gr.p) + ' of all ' + CN + '. Shown: dishes named by 5 or more people', function (w) { return treemap(w, sib, 1); }, ['Dish', 'People'], sib, null); }
      if (!A.q || A.n < 30) add('gtime', 'The wider trend', gm[3] ? 'The ' + gl + ' group is clearly ' + (gm[2] > 0 ? 'rising: ' : 'falling: ') + pc(gm[0]) + ' to ' + pc(gm[1]) : 'No clear trend for the ' + gl + ' group', 'Share of ' + CN + ' each quarter, the whole group', function (w) { return line(w, gr.q, D.qs); }, ['Quarter', 'Share', 'Answers'], gr.q.map(function (v, i) { return [qn(D.qs[i]), v ? pc(v[0]) : 'Too few', v ? v[2] : '']; }), 'This dish alone has few answers, so its group is the safer guide. The band is the likely range (95%).');
    }
    if (A.su && A.su[2] !== 'Not comparable') {
      var su = A.su, AU = D.au[S.c];
      add('su', 'Demand against menus', { Opportunity: 'An opening: wanted by ' + pc(su[0]) + ' of guests, on only ' + p0(su[1]) + ' of menus', Expected: 'Guests expect it: wanted by ' + pc(su[0]) + ' and already on ' + p0(su[1]) + ' of menus', Crowded: 'Crowded: on ' + p0(su[1]) + ' of menus for ' + pc(su[0]) + ' of guests', Specialist: 'A specialist dish: ' + pc(su[0]) + ' of guests, ' + p0(su[1]) + ' of menus' }[su[2]], 'Each dot is one of the ' + AU.length + ' ' + CN + ' in our audit of ' + D.aun + ' Scottish menus',
        function (w) { return filtered(w, AU.filter(function (r) { return r[3] !== 'Not comparable'; }).map(function (r) { return { l: r[0], x: Math.max(.2, r[2]), y: r[1], on: r[0] === S.l, read: r[3], go: r[0] === S.l ? '' : find('dish', r[0], S.c), tip: pc(r[1]) + ' of guests want it|On ' + pc(r[2]) + ' of menus|' + r[3] }; }), { x: 'Share of menus listing it', y: 'Share of guests wanting it', label: 'Guest demand against menu listings' }, [['All', function () { return true; }]].concat(['Opportunity', 'Expected', 'Crowded', 'Specialist'].map(function (k) { return [k, function (p) { return p.read === k; }]; }))); },
        [cap(CN), 'Guests', 'Menus', 'Reading'], AU.map(function (r) { return [r[0], pc(r[1]), pc(r[2]), r[3]]; }), (su[3] ? 'Typical price £' + su[3].toFixed(2).replace('.00', '') + '. ' : '') + 'High and left means wanted but rarely listed.', 1);
    }
    if (A.gw && A.gw.length > 2) {
      var gg = A.gw.slice().sort(function (a, b) { return Math.abs(b[1] - b[2]) - Math.abs(a[1] - a[2]); })[0], more = gg[1] > gg[2];
      add('gw', 'Guests’ words against menus’ words', more ? 'Guests talk about ' + low(gg[0]) + ', menus rarely do: ' + p0(gg[1]) + ' against ' + p0(gg[2]) : 'Menus push “' + low(gg[0]) + '” harder than guests do: ' + p0(gg[2]) + ' against ' + p0(gg[1]), 'Share of guests who mention each word, against the share of printed menu lines that do', function (w) { return dumbbell(w, A.gw, 'Guests', 'Menus', p0); }, ['Word', 'Guests', 'Menus'], A.gw.map(function (r) { return [r[0], p0(r[1]), p0(r[2])]; }), A.n + ' guest answers, ' + A.pm.n + ' printed lines. Matched words, so plurals and spellings are grouped.', 1);
    } else if (A.st && A.st.length > 2) add('gw', 'How they describe it', cap(low(A.st[0][0])) + ' is the way people describe it most', 'Share of answers using each word, against all answers to the same question', function (w) { return dumbbell(w, A.st.map(function (x) { return [x[0], x[2], x[3]]; }), nm, 'Average', p0); }, ['Word', nm, 'Average', 'People'], A.st.map(function (x) { return [x[0], pc(x[2]), pc(x[3]), x[1]]; }), 'Small numbers: read it as a lead.');
    if (A.wy && A.wy.length > 1) { var w0 = A.wy.slice().sort(function (a, b) { return (b[2] - b[3]) - (a[2] - a[3]); })[0]; add('wy', 'Why it matters to them', w0[2] >= 1.2 * w0[3] ? { 'Family and childhood': 'Family and childhood stand out', 'A place they travelled to': 'It reminds people of somewhere they have been', Comfort: 'Comfort is what sets it apart', 'Simple and classic': 'People like it simple and classic', 'A standout memory': 'It is tied to a standout memory', 'They make it themselves': 'People like to make their own', 'Always order it': 'It is something people always order' }[w0[0]] + ': ' + p0(w0[2]) + ' against ' + p0(w0[3]) : 'People choose it for the usual reasons', 'Reasons found in their answers, against the average', function (w) { return dumbbell(w, A.wy.map(function (x) { return [x[0], x[2], x[3]]; }), nm, 'Average', p0); }, ['Reason', nm, 'Average', 'People'], A.wy.map(function (x) { return [x[0], pc(x[2]), pc(x[3]), x[1]]; }), 'From words in the answers. Most people give no reason. Small numbers: read it as a lead.'); }
    if (A.pm) { var pq = A.pm.q; add('price', 'Price tester', pq ? 'Half of Scottish listings are between ' + gbp(pq[0]) + ' and ' + gbp(pq[2]) : 'What ' + A.pm.nv + ' Scottish menus charge', 'Each dot is one printed line. Move the slider to test your price', function (w) { return price(w, A.pm, q); }, ['Price', 'Printed as', 'Venue', 'City'], A.pm.p.map(function (x) { return [gbp(x[0]), x[1], x[2], x[3]]; }), A.pm.n + ' lines on ' + A.pm.nv + ' menus, read by 9 December 2026' + (A.pm.p.length < A.pm.n ? '. Priced lines shown' + (A.pm.p.length === 60 ? ', evenly sampled' : '') : '') + '. Profit is after 20% VAT and ingredients only, before staff, rent and energy.', 1); }
    if (A.ex) add('ex', 'On menus now', 'It is printed on ' + A.mi[2] + '% of Scottish menus: see how', 'Search ' + A.ex.length + ' printed dishes that use it', function (w) { return explorer(A.ex); }, ['Price', 'Printed as', 'Venue', 'City'], A.ex.map(function (x) { return [gbp(x[0]), x[1], x[2], x[3]]; }), 'Read by 9 December 2026, evenly sampled by price.', 1);
    if (A.md && A.md.length > 2) add('md', 'Where menus use it', cap(low(A.md[0][0])) + ' is where menus use it most' + (A.ds && A.ds[0] && A.ds[0][0] !== A.md[0][0] ? ', but guests want it most with ' + low(A.ds[0][0]) : ''), 'Printed menu lines naming it, by dish', function () { return bars(A.md, function (r) { return r[1]; }, { go: function (r) { return find('dish', r[0]); } }); }, ['Dish', 'Lines'], A.md);
    if (A.kf && A.kf.length > 1) add('kf', 'Who does what', A.kf[0][0] + (A.kf[0][3][0] ? ' for ' + low(A.kf[0][3][0]) : '') + (A.kf[1] ? ', ' + A.kf[1][0] + (A.kf[1][3][0] ? ' for ' + low(A.kf[1][3][0]) : '') : ''), 'The places people name most here, and what they go for', function () { return known(A.kf, find); }, ['Place', 'People', 'Known for'], A.kf.map(function (k) { return [k[0], k[1], k[3].join(', ')]; }), null, 1);
    if (A.ms && A.ms.length) add('ms', 'What is missing', cap(low(A.ms[0][0])) + ' is the clearest gap: ' + A.ms[0][1] + ' mentions, about ' + Math.round(A.ms[0][2]) + ' expected', 'Food groups named at under half the rate you would expect', function (w) { return dumbbell(w, A.ms, 'Named here', 'Expected', function (x) { return Math.round(x); }); }, ['Food group', 'Named here', 'Expected'], A.ms, 'A gap can mean an opening or low demand. Check on foot.');
    var mp = peers.filter(function (p) { return p.s.w[''].mv; });
    if (A.mv && mp.length >= 8 && f !== 'area') {
      var up = mp.filter(function (p) { return p.s.w[''].mv[3] && p.s.w[''].mv[2] > 0; }).map(function (p) { return p.s.l; }), dn = mp.filter(function (p) { return p.s.w[''].mv[3] && p.s.w[''].mv[2] < 0; }).map(function (p) { return p.s.l; });
      var oth = up.filter(function (x) { return x !== S.l; });
      add('mom', 'Momentum', A.mv[3] ? nm + ' is one of ' + (up.length + dn.length) + ' ' + CN + ' that clearly moved' : oth.length ? 'The clear riser' + (oth.length > 1 ? 's' : '') + ' among ' + CN + ': ' + oth.slice(0, 3).map(function (x, i) { return i ? low(x) : x; }).join(', ') : 'None of the ' + mp.length + ' ' + CN + ' we can test is clearly rising', 'Size of demand against change since late 2025, ' + mp.length + ' ' + CN,
        function (w) { var b = el('div'); b.appendChild(legend([['c1', nm], ['c2', 'Clear move'], ['cm', 'Within normal variation']])); b.appendChild(filtered(w, mp.map(function (p) { var m = p.s.w['']; return { l: p.s.l, x: Math.max(.1, m.p), y: m.mv[2], on: p.k === me, key: m.mv[3], go: p.k === me ? '' : p.k.replace('|', '::'), tip: pc(m.p) + ' of answers|' + pts(m.mv[2]) + ' points: ' + (m.mv[3] ? 'a clear move' : 'no clear change') }; }), { x: 'Share of answers', y: 'Change, points', zero: 1, label: 'Demand against momentum' }, [['All', function () { return true; }], ['Clear moves', function (p) { return p.key; }], ['Rising', function (p) { return p.y > 0; }], ['Falling', function (p) { return p.y < 0; }]])); return b; },
        [cap(CN), 'Share', 'Change, points', 'Clear?'], mp.map(function (p) { var m = p.s.w['']; return [p.s.l, pc(m.p), pts(m.mv[2]), m.mv[3] ? 'Yes' : 'No']; }), null, 1);
    }
    var rk = peers.slice().sort(function (a, b) { return b.s.w[''].p - a.s.w[''].p; }), at = rk.findIndex(function (p) { return p.k === me; });
    if (rk.length > 4 && f !== 'area') {
      var from = Math.max(0, Math.min(at - 4, rk.length - 9)), win = rk.slice(from, from + 9), lead = rk[0].s.w[''].p, nx = rk[at + 1];
      var above = rk.slice(0, at).filter(function (p) { return p.s.w[''].p > A.p; });
      add('rank', 'Where it ranks', !above.length ? (nx && nx.s.w[''].p === A.p ? 'Level at the top with ' + low(nx.s.l) : 'Top of the list' + (nx ? ', ' + (A.p - nx.s.w[''].p).toFixed(1) + ' points ahead of ' + low(nx.s.l) : '')) : (lead - A.p).toFixed(1) + ' points behind the leader, ' + low(rk[0].s.l), 'Its neighbours among ' + CN,
        function () { return bars(win.map(function (p) { return [p.s.l, p.s.w[''].p, null, p.k === me, p.k === me ? '' : p.k.replace('|', '::')]; }), function (r) { return pc(r[1]); }, { hl: 1, max: Math.max(lead, 1) }); }, [cap(CN), 'Share'], rk.map(function (p) { return [p.s.l, pc(p.s.w[''].p)]; }), 'Bars are scaled to the leader.');
    }
    if (A.g) {
      var l = A.lead, o = [0, 1, 2].filter(function (i) { return i !== l; });
      add('who', 'Who names it', l >= 0 ? GN[l] + ' lead, ' + (A.g[l][0] / Math.max(.1, Math.max(A.g[o[0]][0], A.g[o[1]][0]))).toFixed(1) + ' times the next group' : A.n < 30 ? 'Too few answers to separate the groups' : S.side === 'stop' ? 'All three groups are about equally tired of it' : f === 'area' ? 'All three groups name it about equally' : f === 'element' ? 'All three groups value it about equally' : 'All three groups want it about equally', 'Share within each group, with the likely range', function (w) { return ranges(w, A.g); }, ['Group', 'Share', 'People'], A.g.map(function (g, i) { return [GN[i], pc(g[0]), g[1]]; }), (l < 0 && A.n >= 30 ? 'The gaps are small enough to be chance. ' : '') + (f === 'drink' ? 'Of everyone who named any drink, so lower than the headline share.' : ''));
    }
    if (W.pl && (W.pl.length > 1 || A.own)) {
      var ow = A.own, t1 = ow && ow[2][0], sh = ow ? t1[1] / ow[0] : 0, few = ow && t1[1] < 5;
      add('own', f === 'area' ? 'Who leads the area' : 'Who owns it', !ow ? W.pl[0][0] + ' is named most' : f === 'area' ? t1[0] + ' is named by ' + p0(100 * sh) + ' of the people who name a place here' : few ? ow[1] + ' places named by ' + ow[0] + ' people, with no clear leader' : sh >= .2 ? t1[0] + ' owns it: ' + p0(100 * sh) + ' of people who name a venue say it' : sh >= .1 ? t1[0] + ' leads, with ' + p0(100 * sh) + ' of the people who name a venue' : 'Nobody owns it: ' + ow[0] + ' people name ' + ow[1] + ' different places', ow ? ow[1] + ' places named by ' + ow[0] + ' people' : 'Number of people',
        function () { return bars(W.pl, function (r) { return r[1]; }); }, ['Place', 'People'], W.pl.map(function (r) { return [r[0], r[1]]; }), 'Places named at least twice' + (q.w ? ' by the group you chose.' : '.'));
    }
    if (A.gd) {
      var gd = A.gd, hot = gd.map(function (x, i) { return [i, x[1], x[0]]; }).filter(function (x) { return x[1] != null && x[2] >= 3; }).sort(function (a, b) { return b[1] - a[1]; })[0], tot = gd.reduce(function (a, x) { return a + x[0]; }, 0);
      add('map', 'Where in the city', hot && hot[1] >= 120 && hot[2] >= 8 ? D.dist[hot[0]].replace(/^(.*): (.*)$/, '$2, $1') + ' takes ' + (hot[1] / 100).toFixed(1) + ' times its usual share' : 'Spread much as you would expect across both cities', 'Glasgow and Edinburgh by district, against how often each is named for ' + (f === 'dish' ? CN : 'anything'),
        function () { return tiles(gd.map(function (x, i) { var ok = x[1] != null && x[0] >= 3; return { big: x[0], go: find('area', D.dist[i]), small: ok ? (x[1] / 100).toFixed(1) + '×' : '', tone: ok ? mix(x[1] >= 100 ? 'gc1' : 'gc2', Math.min(46, 8 + Math.abs(x[1] - 100) / 4)) : '', tip: D.dist[i] + '|' + x[0] + ' of ' + tot + ' mentions|' + (ok ? (x[1] / 100).toFixed(1) + ' times its usual share' : 'Too few to compare') }; })); },
        ['District', 'Mentions', 'Times its usual share'], gd.map(function (x, i) { return [D.dist[i], x[0], x[1] != null && x[0] >= 3 ? (x[1] / 100).toFixed(1) : 'Too few']; }), 'Large figure: mentions. Multiple: against its usual share. Blue is above it, amber below, grey too few to say. Not to scale.');
    }
    if (A.dz) {
      var dm = Math.max.apply(null, A.dz.map(function (x) { return x[1]; }));
      add('dz', 'How it compares', pc(A.p) + ' of people name a place here, number ' + A.r + ' of ' + A.of + ' districts', 'Share of people naming a place in each district', function () { return tiles(A.dz.map(function (x) { return { big: p0(x[1]), go: x[2] ? '' : find('area', x[0]), tone: mix('gc1', 5 + 42 * x[1] / dm), on: x[2], tip: x[0] + '|' + pc(x[1]) + ' of people who named a mapped place' }; })); }, ['District', 'Share'], A.dz.map(function (x) { return [x[0], pc(x[1])]; }), 'People can name places in several districts. Not to scale.');
    }
    if (A.dm) add('dm', 'The area on a plate', 'Its dream menu: ' + A.dm.map(function (x, i) { return i ? low(x[1]) : x[1]; }).join(', '), 'The dish guests name most here for each course', function () { var m = Math.max.apply(null, A.dm.map(function (x) { return x[2]; })); return plates(A.dm.map(function (x) { return { course: x[0], dish: x[1], go: find('dish', x[1], x[0]), ring: 100 * x[2] / m, big: x[2], small: x[2] + ' mentions' }; })); }, ['Course', 'Dish', 'Mentions'], A.dm, 'Rings are scaled to the most-named dish.', 1);
    if (A.gi && A.gi.length) { var g0 = A.gi[0]; add('gi', 'What sets it apart', g0[1] >= 130 ? g0[0] + ' stands out: ' + (g0[1] / 100).toFixed(1) + ' times the usual share' : 'Its mix of food is close to everywhere else', 'Food groups named here against everywhere', function () { return index(A.gi); }, ['Food group', 'Index (100 = everywhere)', 'Mentions here'], A.gi, 'Some rest on few mentions: see the table.'); }
    if (A.cm) { var cg = A.cm.slice().sort(function (a, b) { return Math.abs(b[1] - b[2]) - Math.abs(a[1] - a[2]); })[0]; add('cm', 'What people come for', cg[0] + 's ' + (cg[1] > cg[2] ? 'over' : 'under') + '-index: ' + p0(cg[1]) + ' of mentions here, ' + p0(cg[2]) + ' everywhere', 'Share of mentions by course', function (w) { return dumbbell(w, A.cm, nm.replace(/^.*?: /, ''), 'Everywhere', p0); }, ['Course', 'Here', 'Everywhere'], A.cm.map(function (r) { return [r[0], pc(r[1]), pc(r[2])]; })); }
    if (A.meal) {
      var big = A.meal.slice().sort(function (a, b) { return (b[2] - b[3]) - (a[2] - a[3]); })[0];
      add('meal', 'The meal around it', 'The rest of their dream meal: ' + A.meal.map(function (x, i) { return i ? low(x[1]) : low(x[1]); }).join(', '), 'What the same people pick most for every other course', function () { return plates(A.meal.map(function (x) { return { course: x[0], dish: x[1], go: find('dish', x[1], x[0]), ring: x[2], big: p0(x[2]), small: 'Everyone: ' + p0(x[3]) }; })); }, ['Course', 'Top pick', 'These people', 'Everyone'], A.meal.map(function (x) { return [x[0], x[1], pc(x[2]), pc(x[3])]; }), big[2] - big[3] >= 3 ? 'Furthest above the average: ' + low(big[1]) + ', at ' + p0(big[2]) + ' against ' + p0(big[3]) + '.' : 'Close to what everyone picks, so it fits most menus.', 1);
    }
    if (A.kd) { var kt = A.kd.reduce(function (a, x) { return a + x[1]; }, 0), kn = A.kd.filter(function (x) { return !/^Other|not named/i.test(x[0]); })[0]; add('kd', 'What kind', kn[0] + ' is the kind named most: ' + p0(100 * kn[1] / kt), nm + ' split into the kinds guests describe', function (w) { return treemap(w, A.kd); }, ['Kind', 'People'], A.kd); }
    if (A.ci) { var cr = A.ci.map(function (v, i) { return [D.markets[i], v]; }).filter(function (x) { return x[1] != null; }); if (cr.length > 1) { var ch = cr.slice().sort(function (a, b) { return b[1] - a[1]; })[0]; add('ci', 'Which market', ch[1] >= 115 ? ch[0] + ' over-indexes, at ' + (ch[1] / 100).toFixed(1) + ' times the average' : 'Demand is even across markets', 'Share of the course in each market against the average', function () { return index(cr); }, ['Market', 'Index (100 = average)'], cr, 'Markets with too few answers are left out.'); } }
    if (A.hc) { var hs = A.hc.filter(function (x) { return x[2]; }).sort(function (a, b) { return b[1] - a[1]; }); if (hs.length > 1) add('hc', 'Where it turns up', hs[0][0] + (hs[0][0] === 'Home cooking' ? '' : 's') + ' lead: it is in ' + pc(hs[0][1]) + ' of those answers', 'Share of answers mentioning it', function () { return bars(hs.map(function (r) { return [r[0], r[1]]; }), function (r) { return pc(r[1]); }); }, ['Course', 'Share', 'Answers'], hs.map(function (r) { return [r[0], pc(r[1]), r[2]]; })); }
    if (A.co && A.co.length >= 3) add('co', 'What it goes with', 'Its strongest partner is ' + low(A.co.slice().sort(function (a, b) { return b[2] - a[2]; })[0][0]) + ', its most common is ' + low(A.co.slice().sort(function (a, b) { return b[1] - a[1]; })[0][0]), 'Ingredients named in the same answer more than chance would explain', function (w) { return web(w, nm, A.co.map(function (x) { return [x[0], x[1], x[2], find('ingredient', x[0])]; })); }, ['Ingredient', 'Answers naming both', 'Times as likely'], A.co.map(function (r) { return [r[0], r[1], r[2].toFixed(1)]; }), 'Closer means a stronger pairing, bigger means more answers.', 1);
    if (A.er && A.er.length > 1) { var eg = A.er.slice().sort(function (a, b) { return (b[1] - b[2]) - (a[1] - a[2]); })[0]; add('er', 'Why people recommend it', eg[1] > eg[2] ? cap(low(eg[0])) + ' comes up more than usual: ' + p0(eg[1]) + ' against ' + p0(eg[2]) : 'Praised for the same things as other places', 'Share of recommendations that mention each', function (w) { return dumbbell(w, A.er, nm, 'All kinds of venue', pc); }, ['Praise', nm, 'All', 'People'], A.er.map(function (r) { return [r[0], pc(r[1]), pc(r[2]), r[3]]; }), 'Small numbers: read it as a lead.'); }
    if (A.tr && A.tr.length > 1) add('tr', 'Where it matters', cap(low(A.tr[0][0])) + ' venues earn it most: ' + p0(A.tr[0][1]) + ' of their recommendations', 'Share of recommendations that mention it, by kind of venue', function () { return bars(A.tr.map(function (r) { return [r[0], r[1], null, 0, find('venuetype', r[0])]; }), function (r) { return pc(r[1]); }, { ref: A.p }); }, ['Kind of venue', 'Share', 'People'], A.tr.map(function (r) { return [r[0], pc(r[1]), r[2]]; }), 'The line marks the average, ' + pc(A.p) + '. Small numbers: read it as a lead.');
    if (A.tv) {
      var tv = D.tv.slice(); if (!tv.some(function (r) { return r[0] === S.l; })) { tv.push([S.l, A.tv[0], A.tv[1]]); tv.sort(function (a, b) { return (b[1] - b[2]) - (a[1] - a[2]); }); }
      add('tv', 'Love it or loathe it', Math.min(A.tv[0], A.tv[1]) >= 1 && Math.min(A.tv[0], A.tv[1]) >= .35 * Math.max(A.tv[0], A.tv[1]) ? 'It divides people: ' + pc(A.tv[0]) + ' want it gone, ' + pc(A.tv[1]) + ' want more' : A.tv[0] > A.tv[1] ? 'Little love to set against it: ' + pc(A.tv[0]) + ' want it gone, ' + pc(A.tv[1]) + ' want more' : 'Wanted, with little backlash: ' + pc(A.tv[1]) + ' want more, ' + pc(A.tv[0]) + ' want it gone', 'Share of people naming each trend', function () { return butterfly(tv, S.l, function (r) { var a = r[1] >= r[2] ? ['stop', 'more'] : ['more', 'stop']; for (var i = 0; i < 2; i++) { var o = D.opt.filter(function (o) { return o[0] === 'trend' && o[3] === r[0] && o[2].indexOf(a[i]) === 0; })[0]; if (o) return 'trend::' + o[2]; } return ''; }); }, ['Trend', 'Want it gone', 'Want more'], tv.map(function (r) { return [r[0], pc(r[1]), pc(r[2])]; }), 'Want it gone: ' + D.tvn[0].toLocaleString('en-GB') + ' people. Want more: ' + D.tvn[1] + ' people, asked since August 2026.', 1);
    }
    var GO = { ar: 'area', ds: 'dish', ig: 'ingredient', ty: 'venuetype' }, list = function (k, key, kick, claim, sub) { if (W[key] && W[key].length > 1) add(k, kick, claim(W[key]), sub, function () { return bars(W[key], function (r) { return r[1]; }, { go: function (r) { return find(GO[key], r[0]) || (key === 'ds' ? find('drink', r[0]) : ''); } }); }, ['', 'People'], W[key].map(function (r) { return [r[0], r[1]]; }), q.w ? 'Answers from the group you chose.' : null); };
    if (!A.gd) list('ar', 'ar', 'Areas', function (r) { return r[0][0].replace(/^(.*): (.*)$/, '$2, $1') + ' is named most'; }, 'Number of people');
    if (f === 'area') list('ds', 'ds', 'What they order', function (r) { return r[0][0] + ' leads'; }, 'Dishes and drinks people go there for'); else list('ds', 'ds', 'On which dishes', function (r) { return r[0][0] + ' is where people want it most'; }, 'Dishes named with it');
    if (!A.co) list('ig', 'ig', 'Ingredients', function (r) { return 'Mentioned with ' + low(r[0][0]) + ' and ' + low(r[1][0]); }, 'Number of people');
    list('ty', 'ty', 'Kinds of venue', function (r) { return cap(low(r[0][0])) + ' venues are recommended most'; }, 'Number of recommendations');
    return sort(C, q.r);
  }
  var BASE = ['time', 'su', 'gw', 'price', 'kf', 'ms', 'own', 'md', 'wy', 'ex', 'gi', 'mom', 'tv', 'map', 'dz', 'meal', 'dm', 'co', 'who', 'rank', 'kd', 'fam', 'gtime', 'hc', 'cm', 'ci', 'er', 'tr', 'vs', 'pa', 'hist', 'ps', 'act', 'sig', 'sup'];
  function sort(C, r) {
    var o = ['ac'].concat(ORDER[r] || [], BASE), ix = function (c) { var i = o.indexOf(c.k); return i < 0 ? 99 : i; };
    C.forEach(function (c, i) { c.i = i; }); C.sort(function (a, b) { return ix(a) - ix(b) || a.i - b.i; });
    // lay out without holes: wide cards take a row, the others go in pairs
    var out = [], hold = null; if (C[0]) { C[0].lead = C[0].wide = 1; }
    C.forEach(function (c) { if (c.wide) out.push(c); else if (hold) { out.push(hold, c); hold = null; } else hold = c; });
    if (hold) { hold.wide = 1; out.push(hold); }
    return out;
  }

  /* ---------- the verdict and the signal strip ---------- */
  function signals(q, S, A, D, low) {
    var s = [], f = q.f;
    if (f === 'trading') {
      return { say: (A.worse > A.better ? 'More operators are trading worse than better' : 'More operators are trading better than worse') + ', and ' + A.fast + '% see supplier prices rising fast.', s: [
        ['Trading worse', A.worse + '%', null, 'than a year ago', 'big'], ['Trading', A.worse > A.better ? 'Under strain' : 'Holding up', A.better, A.better + '% better, ' + A.worse + '% worse'], ['Supplier prices', A.fast >= 40 ? 'Rising fast' : 'Rising', A.fast, A.fast + '% say rising fast'],
        ['Confidence', A.c3 >= 7 ? 'High' : A.c3 >= 5.5 ? 'Middling' : 'Low', A.c3 * 10, A.c3.toFixed(1) + ' out of 10, next 3 months'], ['Evidence', A.n >= 50 ? 'Fair' : 'Thin', A.n >= 50 ? 50 : 25, A.n + ' operators']] };
    }
    var r = A.r ? A.r / A.of : 1, few = A.of <= 25, dem = A.r <= 3 ? 'Leading' : r <= (few ? .4 : .12) ? 'Strong' : r <= (few ? .7 : .35) ? 'Moderate' : 'Niche', stop = S.side === 'stop';
    s.push(['Share', pc(A.p), null, A.n.toLocaleString('en-GB') + ' of ' + A.b.toLocaleString('en-GB') + (f === 'ingredient' ? ' interviews' : f === 'area' ? ' people' : f === 'element' ? ' recommendations' : ' answers'), 'big']);
    if (A.r) s.push([f === 'area' ? 'Pull' : stop ? 'Backlash' : 'Demand', stop && dem === 'Leading' ? 'Widespread' : dem, 100 * (1 - (A.r - 1) / A.of), 'Number ' + A.r + ' of ' + A.of]);
    if (A.mv) s.push(['Momentum', A.mv[3] ? (A.mv[2] > 0 ? 'Rising' : 'Falling') : 'No clear change', null, pts(A.mv[2]) + ' points since late 2025', A.mv[3] ? (A.mv[2] > 0 ? 'up' : 'dn') : 'flat']);
    if (A.su && A.su[2] !== 'Not comparable') s.push(['On menus', { Opportunity: 'Under-listed', Expected: 'Well covered', Crowded: 'Over-listed', Specialist: 'Specialist' }[A.su[2]], A.su[1], p0(A.su[1]) + ' of ' + S.c.toLowerCase() + ' menus']);
    if (A.own) { var h = 100 * A.own[2][0][1] / A.own[0], tn = A.own[2][0][1] >= 5; s.push([f === 'area' ? 'Leader' : 'Ownership', !tn ? 'Wide open' : h >= 20 ? 'One clear leader' : h >= 10 ? 'Contested' : 'Wide open', h, A.own[2][0][0] + ', ' + p0(h)]); }
    if (A.g) s.push(['Audience', A.lead >= 0 ? GN[A.lead] + ' lead' : A.n < 30 ? 'Too few to say' : stop ? 'Shared by all' : 'Broad appeal', null, A.g.map(function (g) { return p0(g[0]); }).join(' / '), A.lead >= 0 ? 'one' : 'all']);
    s.push(['Evidence', A.n >= 100 ? 'Strong' : A.n >= 30 ? 'Good' : A.n >= 15 ? 'Fair' : 'Thin', Math.min(100, A.n >= 100 ? 100 : A.n >= 30 ? 75 : A.n >= 15 ? 45 : 18), A.n + ' people']);
    var CN = { dish: S.c.toLowerCase(), drink: S.c.toLowerCase(), ingredient: 'ingredient', venuetype: 'kind of venue', element: 'reason to recommend a place', trend: stop ? 'complaint' : 'wish', area: S.c === 'District' ? 'district' : 'city or town' }[f];
    var a = { Leading: 'A leading ', Strong: 'A strong ', Moderate: 'A mid-table ', Niche: 'A niche ' }[dem] + CN, b = [];
    if (A.su && A.su[2] === 'Expected') a += ' that guests expect to see';
    if (A.mv) b.push(A.mv[3] ? (A.mv[2] > 0 ? 'clearly rising' : 'clearly falling') : 'with no clear change since late 2025');
    if (A.su && A.su[2] === 'Opportunity') b.push('but few menus have caught up');
    var o = A.own ? 100 * A.own[2][0][1] / A.own[0] : 0, z = !A.own ? '' : f === 'area' ? ' ' + A.own[2][0][0] + ' is its best-known name.' : o >= 20 && A.own[2][0][1] >= 5 ? ' ' + A.own[2][0][0] + ' is the place to beat.' : o < 10 && A.own[0] >= 30 ? ' No venue owns it yet.' : '';
    return { say: a + (b.length ? ', ' + b.join(' ') : '') + '.' + z + (A.n < 15 ? ' Few answers, so treat it as a lead.' : ''), s: s };
  }
  function strip(sg) {
    var b = el('div', 'gc-sig');
    sg.s.forEach(function (x) {
      var d = el('div'); d.appendChild(el('span', null, x[0])); d.appendChild(el('b', null, x[1]));
      if (x[2] != null) { var m = el('i'), f = el('u'); f.style.width = Math.max(3, Math.min(100, x[2])) + '%'; m.appendChild(f); d.appendChild(m); }
      else if (x[4] === 'big') d.className = 'big';
      else { var g = sv('svg', { viewBox: '0 0 60 14', width: 60, height: 14, 'aria-hidden': 'true', 'class': 'gc-ic' }); g.appendChild(sv('path', { d: { up: 'M2 12 22 8 36 9 56 2M48 2h8v7', dn: 'M2 2 22 6 36 5 56 12M48 12h8V5', flat: 'M2 7h54M50 3l6 4-6 4', one: 'M8 12V7M24 12V1M40 12V7', all: 'M8 12V4M24 12V4M40 12V4' }[x[4]], 'class': /one|all/.test(x[4]) ? 'th' : '' })); d.appendChild(g); }
      d.appendChild(el('small', null, x[3])); b.appendChild(d);
    });
    return b;
  }

  /* ---------- putting the cards on the page ---------- */
  var live = [], tip = null;
  function render(host, list) {
    live = []; var g = el('div', 'gc-grid');
    list.forEach(function (c) {
      var d = el('div', 'gc-card' + (c.wide ? ' wide' : '') + (c.lead ? ' lead' : '')), h = el('div', 'gc-h'), p = el('div', 'gc-plot'), b = el('button', 'gc-tb', 'Table'); b.type = 'button'; b.setAttribute('aria-pressed', 'false'); b.setAttribute('aria-label', 'Show as a table: ' + c.claim);
      h.appendChild(el('p', 'gc-k', c.kick)); h.appendChild(b); h.appendChild(el('h4', null, c.claim)); if (c.sub) h.appendChild(el('p', 'gc-s', c.sub)); d.setAttribute('role', 'group'); d.setAttribute('aria-label', c.claim); d.appendChild(h); d.appendChild(p); if (c.note) d.appendChild(el('p', 'gc-n', c.note)); g.appendChild(d);
      var o = { c: c, p: p, t: false }; live.push(o);
      b.onclick = function () { o.t = !o.t; b.textContent = o.t ? 'Chart' : 'Table'; b.setAttribute('aria-pressed', o.t); draw(o); };
    });
    host.appendChild(g); return function () { live.forEach(draw); };
  }
  function draw(o) {
    o.p.textContent = ''; var w = Math.floor(o.p.clientWidth); o.w = w;
    if (!o.t) { o.p.appendChild(o.c.draw(Math.max(260, w))); return; }
    var x = el('div', 'gc-scroll gc-tv'), t = el('table', 'nostack'), r = t.createTHead().insertRow(); o.c.head.forEach(function (h) { var c = el('th', null, h); c.scope = 'col'; r.appendChild(c); }); var b = t.createTBody();
    o.c.rows.forEach(function (v) { var r = b.insertRow(); v.slice(0, o.c.head.length).forEach(function (y) { r.insertCell().textContent = y; }); }); x.tabIndex = 0; x.appendChild(t); o.p.appendChild(x);
  }
  var tm; window.addEventListener('resize', function () { clearTimeout(tm); tm = setTimeout(function () { live.forEach(function (o) { if (o.p.isConnected && Math.abs(o.p.clientWidth - o.w) > 4) draw(o); }); }, 150); });
  function hover(e) {
    var t = e.target.closest && e.target.closest('[data-tip]');
    if (!t) { if (tip) tip.hidden = true; return; }
    if (!tip) { tip = el('div', 'gc-tip'); tip.setAttribute('role', 'status'); doc.body.appendChild(tip); }
    tip.textContent = ''; t.getAttribute('data-tip').split('|').forEach(function (x, i) { tip.appendChild(el(i ? 'span' : 'b', null, x)); }); tip.hidden = false;
    var x = e.clientX + 14, y = e.clientY + 14, r = tip.getBoundingClientRect(); if (x + r.width > innerWidth - 8) x = Math.max(8, e.clientX - r.width - 14); if (y + r.height > innerHeight - 8) y = e.clientY - r.height - 14; tip.style.left = x + 'px'; tip.style.top = y + 'px';
  }
  doc.addEventListener('pointermove', hover); doc.addEventListener('pointerdown', hover); window.addEventListener('scroll', function () { if (tip) tip.hidden = true; }, { passive: true });
  // select a mark to open that subject; on a touch screen the first tap shows the figures and the second opens it
  var armed = null, touch = false; doc.addEventListener('pointerdown', function (e) { touch = e.pointerType === 'touch'; }, true);
  function open(e) {
    var t = e.target.closest && e.target.closest('[data-go]'); if (!t || !t.getAttribute('data-go')) { armed = null; return; }
    if (e.type === 'keydown') { if (e.key !== 'Enter' && e.key !== ' ' || t.tagName === 'BUTTON') return; e.preventDefault(); }
    else if (touch && t.hasAttribute('data-tip') && armed !== t) { armed = t; return; }
    armed = null; if (tip) tip.hidden = true; if (window.GNC.onopen) window.GNC.onopen(t.getAttribute('data-go'));
  }
  doc.addEventListener('click', open); doc.addEventListener('keydown', open);
  window.GNC = { compare: compare, gbp: gbp, cards: cards, signals: signals, strip: strip, render: render };
})();
