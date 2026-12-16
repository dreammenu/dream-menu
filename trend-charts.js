/* trend-charts.js: the "menu over time" charts, drawn with the dmviz.js kit.
   Used by /analysis: course-level data in trend-public.js and bench-public.js for everyone; the full data in
   partner/trend-data.js and partner/bench-data.js (behind sign-in) adds partner charts in place. This file holds no data of its own. Built for
   tools/build_trends.py output; every value is a share of answers within a course. */
(function () {
  'use strict';
  function lowName(t) { return t.toLowerCase().replace(/\b(scottish|british|italian|asian|indian|mexican|latin|mediterranean|middle eastern|american|japanese|spanish|french|sunday)\b/g, function (w) { return w.replace(/\b[a-z]/g, function (c) { return c.toUpperCase(); }); }); }
  var V = window.DMV; if (!V) return;
  var el = V.el, h = V.h, esc = V.esc, lin = V.lin, fmt = V.fmt, pp = V.pp;
  var STAGE_COL = { 'Rising': '--v-up', 'Steady staple': '--v-s3', 'Recovering': '--v-s5', 'Peaked': '--v-s2', 'No clear pattern': '--v-ns', 'Fading': '--v-down' };
  var STAGE_ORDER = ['Rising', 'Steady staple', 'Recovering', 'Peaked', 'No clear pattern', 'Fading'];
  var STAGE_NOTE = {
    'Rising': 'Recent share clearly above the earlier quarters',
    'Steady staple': 'Above-median dish whose share holds in every full quarter',
    'Recovering': 'Dipped clearly in a middle quarter, now back up',
    'Peaked': 'Rose to a high in a middle quarter, then fell back clearly',
    'No clear pattern': 'Moves are within what sampling alone gives',
    'Fading': 'Recent share clearly below the earlier quarters'
  };
  var MIX_COL = ['--v-s1', '--v-s2', '--v-s3', '--v-s4', '--v-s5', '--v-ns'];
  function ql(q) { return q.replace(/^20(\d\d)-Q(\d)$/, 'Q$2 $1'); }
  function pv(p) { return p === null || p === undefined ? '' : p < 0.001 ? 'p < 0.001' : 'p = ' + (+p).toFixed(3); }
  function src(D) {
    return 'Source: Dream Menu interviews, ' + fmt(D.meta.n) + ' answering the dish questions, to ' + (window.DM_FRESH ? window.DM_FRESH.fmt(D.meta.last) : D.meta.last) +
      '. Shares of answers within each course. Earlier = ' + D.meta.early.map(ql).join(' and ') + '; recent = ' + D.meta.late.map(ql).join(', ') +
      '. Quarters under ' + D.meta.min_n + ' answers shown hollow.' + wnote(D);
  }
  // 8 Dec 2026: every trend figure is weighted to one respondent mix (tools/build_weights.py); say so on each chart
  function wnote(D) {
    var W = D.meta && D.meta.weight; if (!W) return '';
    return ' Weighted: each period is weighted to the whole-survey mix of respondents (Industry ' + Math.round(W.ref.Industry) + '%, Creators ' + Math.round(W.ref.Creators) +
      '%, Enthusiasts ' + Math.round(W.ref.Enthusiasts) + '%), so a change in who was asked is not read as a change in taste.';
  }

  // ------------------------------------------------------------------ who was asked, and the weighting (8 Dec 2026)
  function weighting(host, D) {
    var W = D.meta && D.meta.weight; if (!W) return;
    var G = W.groups, qs = Object.keys(W.quarters).sort(), KC = { Industry: '--v-s1', Creators: '--v-s2', Enthusiasts: '--v-s3' };
    var first = W.quarters[qs[0]], late = W.quarters[qs[qs.length - 1]];
    var c = V.card(host, { id: 'tr-weight', claim: 'Who was asked changed: creators fell from ' + Math.round(W.quarters[qs[1]].mix.Creators) + '% to ' + Math.round(late.mix.Creators) + '% of interviews, so every trend is weighted',
      title: 'Respondent groups by quarter, against the whole-survey mix every quarter is weighted to',
      sub: 'Each bar is one quarter of interviews (main course answers). The last bar is the target. On the right, the interviews and the effective sample size once weighted: weighting never adds confidence, it costs a little.',
      src: 'Source: Dream Menu interviews, the respondent group recorded at interview. ' + esc(W.method) + ' The same weighting is used for the same-season check (' + esc(W.season.a) + ' against ' + esc(W.season.b) + ').',
      legend: G.map(function (g) { return [g, KC[g]]; }), fresh: ['interviews'], csv: 'dream-menu-respondent-weighting', act: false });
    var rows = qs.map(function (q) { var x = W.quarters[q]; return { l: ql(q), mix: x.mix, n: x.n, neff: x.neff, w: x.w }; });
    rows.push({ l: 'Whole survey (target)', mix: W.ref, n: W.n, neff: null, target: true });
    var box = h('div'); c.plot.appendChild(box);
    V.responsive(box, function (Wd) {
      var narrow = Wd < 560, rowH = 30, m = { t: 8, b: 8, l: narrow ? 92 : 170, r: narrow ? 70 : 150 }, H = m.t + m.b + rows.length * rowH + 8;
      var sv = V.svg(box, Wd, H, 'Respondent mix by quarter'), x = lin(0, 100, m.l, Wd - m.r);
      rows.forEach(function (r, i) {
        var y = m.t + i * rowH + (r.target ? 8 : 0), x0 = 0;
        el('text', { x: m.l - 10, y: y + 18, 'text-anchor': 'end', fill: 'var(--v-ink)', 'font-weight': r.target ? 700 : 600 }, sv, r.l);
        G.forEach(function (g) {
          var v = r.mix[g] || 0, rc = el('rect', { x: x(x0), y: y + 4, width: Math.max(0, x(x0 + v) - x(x0)), height: rowH - 10, fill: 'var(' + KC[g] + ')', 'fill-opacity': r.target ? 1 : 0.85, stroke: 'var(--v-surface)', 'stroke-width': 1 }, sv);
          V.tip.bind(rc, '<b>' + esc(r.l) + '</b><div class="row"><span class="k">' + g + '</span><span>' + v.toFixed(1) + '%</span></div>' + (r.w ? '<div class="row"><span class="k">Weight</span><span>×' + r.w[g].toFixed(2) + '</span></div>' : ''));
          if (v >= 12 && !narrow) el('text', { x: x(x0 + v / 2), y: y + 18, 'text-anchor': 'middle', fill: '#fff', 'font-weight': 700, 'font-size': 11.5 }, sv, Math.round(v) + '%');
          x0 += v;
        });
        el('text', { x: Wd - m.r + 10, y: y + 18, fill: 'var(--v-ink2)', 'font-size': 12 }, sv, r.target ? fmt(r.n) + ' in all' : (narrow ? fmt(r.n) : fmt(r.n) + ' · effective ' + fmt(r.neff)));
      });
      // the target line for creators, so the drift is visible against it
      var tx = x(W.ref.Industry);
      el('line', { x1: tx, x2: tx, y1: m.t, y2: H - m.b, stroke: 'var(--v-ink)', 'stroke-dasharray': '3 3', 'stroke-width': 1.2 }, sv);
      el('text', { x: tx + 4, y: H - m.b - 2, fill: 'var(--v-ink2)', 'font-size': 11, 'font-weight': 600 }, sv, 'target Industry share');
    });
    var ch = W.changes || [];
    if (ch.length) {
      c.plot.insertAdjacentHTML('beforeend', '<p class="au-list"><b>What the weighting changed:</b> ' + ch.map(function (r) {
        return esc(r.l) + ' <span>(' + esc(r.course.toLowerCase()) + ', ' + pp(r.move_u) + ' unweighted, ' + pp(r.move) + ' weighted: ' + esc(r.verdict.toLowerCase()) + ')</span>';
      }).join(' · ') + '</p>');
    }
    c.setTable([{ l: 'Quarter', k: 'l' }].concat(G.map(function (g) { return { l: g + ' %', n: 1, f: function (r) { return r.mix[g]; } }; }))
      .concat([{ l: 'Interviews', n: 1, k: 'n' }, { l: 'Effective size', n: 1, f: function (r) { return r.neff == null ? '' : r.neff; } }]), rows, 'dream-menu-weighting');
  }
  function courseChips(card, D, cur, draw) {
    V.chips(card.filters, D.meta.courses.map(function (c) { return [c[0], c[1] + 's']; }), cur, draw);
  }
  function wrapText(s, n) { var w = String(s).split(' '), out = [], line = ''; w.forEach(function (x) { if ((line + ' ' + x).trim().length > n && line) { out.push(line); line = x; } else line = (line + ' ' + x).trim(); }); if (line) out.push(line); return out; }

  // ------------------------------------------------------------------ findings list
  function findings(host, D) {
    var o = h('ol', 'tr-find');
    D.find.forEach(function (f) { o.appendChild(h('li', '', esc(f))); });
    host.appendChild(o);
  }

  // ------------------------------------------------------------------ churn: observed against chance
  function churn(host, D) {
    var c = V.card(host, { id: 'tr-churn', claim: (function () { var mv = D.churn.filter(function (r) { return r.p < 0.05; }); return mv.length === 1 ? 'Only ' + mv[0].cl.toLowerCase() + 's have really changed' : mv.length ? mv.map(function (r) { return r.cl + 's'; }).join(' and ') + ' have moved beyond chance' : 'No course has moved beyond chance'; })(), title: 'Share of each course’s answers that moved to a different food group', sub: 'Recent quarters against the earlier ones. The grey band is where 95% of results fall if nothing had really changed and only sampling varied; a dot beyond it is real change.', src: src(D), fresh: ['interviews'], csv: 'dream-menu-course-churn',
      legend: [['Moved beyond chance', '--v-up'], ['Within chance', '--v-ns'], ['95% range from sampling alone', '--v-grid']] });
    var rows = D.churn;
    V.responsive(c.plot, function (W) {
      var rowH = 46, m = { t: 22, b: 30, l: 104, r: 64 }, H = m.t + m.b + rows.length * rowH;
      var s = V.svg(c.plot, W, H, 'Course churn against chance');
      var top = Math.max(20, Math.ceil(Math.max.apply(null, rows.map(function (r) { return Math.max(r.obs, r.p95); })) / 5) * 5);
      var x = lin(0, top, m.l, W - m.r);
      var g = el('g', { class: 'dmv-grid' }, s);
      for (var t = 0; t <= top; t += 5) { el('line', { x1: x(t), x2: x(t), y1: m.t - 6, y2: H - m.b }, g); el('text', { x: x(t), y: H - m.b + 18, 'text-anchor': 'middle' }, s, t + '%'); }
      rows.forEach(function (r, i) {
        var y = m.t + i * rowH + rowH / 2;
        el('text', { x: m.l - 12, y: y + 4, 'text-anchor': 'end', fill: 'var(--v-ink)', 'font-weight': 600 }, s, r.cl + 's');
        el('rect', { x: x(0), y: y - 9, width: x(r.p95) - x(0), height: 18, rx: 4, fill: 'var(--v-grid)' }, s);
        el('line', { x1: x(r.chance), x2: x(r.chance), y1: y - 9, y2: y + 9, stroke: 'var(--v-muted)', 'stroke-width': 2 }, s);
        var real = r.p < 0.05, col = real ? 'var(--v-up)' : 'var(--v-ns)';
        el('line', { x1: x(r.chance), x2: x(r.obs), y1: y, y2: y, stroke: col, 'stroke-width': 2 }, s);
        var dot = el('circle', { cx: x(r.obs), cy: y, r: 7, fill: col, stroke: 'var(--v-ring)', 'stroke-width': 2 }, s);
        el('text', { x: x(r.obs) + 13, y: y + 4, fill: 'var(--v-ink)', 'font-weight': 700 }, s, r.obs.toFixed(1) + '%');
        var hit = el('rect', { x: m.l, y: y - rowH / 2, width: W - m.l - m.r, height: rowH, fill: 'transparent' }, s);
        V.tip.bind(hit, '<b>' + esc(r.cl) + 's</b><div class="row"><span class="k">Moved group</span><span>' + r.obs.toFixed(1) + '% of answers</span></div><div class="row"><span class="k">Expected from sampling</span><span>' + r.chance.toFixed(1) + '% (95% up to ' + r.p95.toFixed(1) + '%)</span></div><div class="row"><span class="k">Beyond chance</span><span>' + pp(r.beyond) + '</span></div><div class="row"><span class="k">Chance of this much or more</span><span>' + pv(r.p) + '</span></div><div class="row"><span class="k">Answers</span><span>' + fmt(r.n1) + ' earlier, ' + fmt(r.n2) + ' recent</span></div>');
        void dot;
      });
    });
    c.setTable([{ l: 'Course', f: function (r) { return r.cl; } }, { l: 'Moved food group %', k: 'obs', n: 1 }, { l: 'Expected from sampling %', k: 'chance', n: 1 }, { l: '95% of chance results below %', k: 'p95', n: 1 }, { l: 'Beyond chance, pts', k: 'beyond', n: 1 }, { l: 'p', k: 'p', n: 1 }, { l: 'Moved dish (all tracked dishes) %', k: 'dish', n: 1 }, { l: 'Dish, expected from sampling %', k: 'dish_chance', n: 1 }], rows);
  }

  // ------------------------------------------------------------------ concentration small multiples
  function conc(host, D) {
    var c = V.card(host, { id: 'tr-conc', claim: 'Guests are not piling onto fewer favourites', title: 'Share of answers taken by each course’s five favourite dishes, by quarter', sub: 'A rising line means guests are converging on the same few dishes; a falling one means the course is opening up. Bands are 95% ranges for each quarter.', src: src(D), fresh: ['interviews'], csv: 'dream-menu-top-five-share' });
    var grid = h('div', 'tr-sm'); c.plot.appendChild(grid);
    D.conc.forEach(function (r) {
      var cell = h('div', 'tr-cell'); grid.appendChild(cell);
      cell.appendChild(h('p', 'tr-ct', '<b>' + esc(r.cl) + 's</b> <span class="tr-tag ' + (r.sig ? (r.move > 0 ? 'up' : 'dn') : 'ns') + '">' + esc(r.verdict) + '</span>'));
      cell.appendChild(h('p', 'tr-cs', esc(r.early.toFixed(1)) + '% earlier → ' + esc(r.late.toFixed(1)) + '% recent · ' + esc(r.dishes.join(', '))));
      var plot = h('div'); cell.appendChild(plot);
      V.responsive(plot, function (W) {
        var H = 150, m = { t: 10, b: 22, l: 30, r: 16 }, s = V.svg(plot, W, H, r.cl + ' top five share');
        var top = Math.max(10, Math.ceil(Math.max.apply(null, r.q.map(function (x) { return x.hi || 0; })) / 10) * 10);
        var x = lin(0, r.q.length - 1, m.l + 6, W - m.r - 6), y = lin(0, top, H - m.b, m.t);
        var g = el('g', { class: 'dmv-grid' }, s);
        [0, top / 2, top].forEach(function (t) { el('line', { x1: m.l, x2: W - m.r, y1: y(t), y2: y(t) }, g); el('text', { x: m.l - 5, y: y(t) + 4, 'text-anchor': 'end' }, s, t + '%'); });
        var band = '', bandB = '';
        r.q.forEach(function (p, i) { if (p.lo === null) return; band += (band ? 'L' : 'M') + x(i) + ' ' + y(p.hi); });
        r.q.slice().reverse().forEach(function (p, j) { var i = r.q.length - 1 - j; if (p.lo === null) return; bandB += 'L' + x(i) + ' ' + y(p.lo); });
        el('path', { d: band + bandB + 'Z', fill: 'var(--v-wash)' }, s);
        var d = '';
        r.q.forEach(function (p, i) { if (p.share === null) return; d += (d ? 'L' : 'M') + x(i) + ' ' + y(p.share); });
        el('path', { d: d, fill: 'none', stroke: 'var(--v-s1)', 'stroke-width': 2, 'stroke-linejoin': 'round' }, s);
        r.q.forEach(function (p, i) {
          if (p.share === null) return;
          var dot = el('circle', { cx: x(i), cy: y(p.share), r: 4, fill: p.low ? 'var(--v-surface)' : 'var(--v-s1)', stroke: 'var(--v-s1)', 'stroke-width': 2 }, s);
          el('text', { x: x(i), y: H - 6, 'text-anchor': 'middle' }, s, ql(p.q).replace(' ', ' '));
          var hit = el('rect', { x: x(i) - 16, y: m.t, width: 32, height: H - m.t - m.b, fill: 'transparent' }, s);
          V.tip.bind(hit, '<b>' + esc(r.cl) + 's, ' + ql(p.q) + '</b><div class="row"><span class="k">Top five share</span><span>' + p.share.toFixed(1) + '%</span></div><div class="row"><span class="k">95% range</span><span>' + p.lo + '% to ' + p.hi + '%</span></div><div class="row"><span class="k">Answers</span><span>' + fmt(p.n) + (p.low ? ' (low base)' : '') + '</span></div>');
          void dot;
        });
      });
    });
    var rows = [];
    D.conc.forEach(function (r) { r.q.forEach(function (p) { rows.push({ cl: r.cl, q: ql(p.q), share: p.share, lo: p.lo, hi: p.hi, n: p.n, low: p.low ? 'yes' : '' }); }); });
    c.setTable([{ l: 'Course', k: 'cl' }, { l: 'Quarter', k: 'q' }, { l: 'Top five share %', k: 'share', n: 1 }, { l: '95% low', k: 'lo', n: 1 }, { l: '95% high', k: 'hi', n: 1 }, { l: 'Answers', k: 'n', n: 1 }, { l: 'Low base', k: 'low' }], rows);
  }

  // ------------------------------------------------------------------ lifecycle mix per course
  function stageBar(host, D) {
    var c = V.card(host, { id: 'tr-stages', claim: (function () { var r = 0, f = 0, t = 0; D.stages.forEach(function (s) { r += s.c.Rising || 0; f += s.c.Fading || 0; for (var k in s.c) t += s.c[k]; }); return 'Of ' + t + ' tracked dishes, ' + r + (r === 1 ? ' is' : ' are') + ' clearly rising and ' + f + ' clearly fading'; })(), title: 'Where each course’s tracked dishes sit in their life cycle', sub: 'The fourteen most-named dishes in each course, sorted by the shape of their share over six quarters. Only moves that pass a significance test count as rising, fading, peaked or recovering.', src: src(D), fresh: ['interviews'], csv: 'dream-menu-lifecycle-mix',
      legend: STAGE_ORDER.map(function (s) { return [s, STAGE_COL[s]]; }) });
    var rows = D.stages;
    V.responsive(c.plot, function (W) {
      var rowH = 40, m = { t: 6, b: 6, l: 104, r: 10 }, H = m.t + m.b + rows.length * rowH;
      var s = V.svg(c.plot, W, H, 'Life-cycle mix by course');
      rows.forEach(function (r, i) {
        var y = m.t + i * rowH + 8, tot = 0; STAGE_ORDER.forEach(function (k) { tot += r.c[k] || 0; });
        el('text', { x: m.l - 12, y: y + 17, 'text-anchor': 'end', fill: 'var(--v-ink)', 'font-weight': 600 }, s, r.cl + 's');
        var x = lin(0, tot, m.l, W - m.r), acc = 0;
        STAGE_ORDER.forEach(function (k) {
          var n = r.c[k] || 0; if (!n) return;
          var x0 = x(acc), x1 = x(acc + n); acc += n;
          var seg = el('rect', { x: x0 + 1, y: y, width: Math.max(0, x1 - x0 - 2), height: 24, rx: 4, fill: 'var(' + STAGE_COL[k] + ')' }, s);
          if (x1 - x0 > 22) el('text', { x: (x0 + x1) / 2, y: y + 16, 'text-anchor': 'middle', fill: k === 'No clear pattern' ? 'var(--v-ink)' : '#fff', 'font-weight': 700 }, s, String(n));
          V.tip.bind(seg, '<b>' + esc(r.cl) + 's: ' + esc(k) + '</b><div class="row"><span class="k">Dishes</span><span>' + n + ' of ' + tot + ' (' + Math.round(100 * n / tot) + '%)</span></div><div class="row"><span class="k">Means</span><span>' + esc(STAGE_NOTE[k]) + '</span></div>');
        });
      });
    });
    c.setTable([{ l: 'Course', f: function (r) { return r.cl; } }].concat(STAGE_ORDER.map(function (k) { return { l: k, f: function (r) { return r.c[k] || 0; }, n: 1 }; })), rows);
  }

  // ------------------------------------------------------------------ steady staples: range bars
  function staples(host, D) {
    var list = D.staples || [];
    if (!list.length) return;
    var c = V.card(host, { filters: true, id: 'tr-staples', claim: esc(list[0].l) + ' is the surest thing on the menu', title: 'The steady staples: each dish’s lowest, highest and overall share of its course', sub: 'Lowest to highest share in any full quarter, with the dot at the share across all answers. Safe ground for a core range.', src: src(D), fresh: ['interviews'], csv: 'dream-menu-steady-staples' });
    var order = D.meta.courses.map(function (x) { return x[1]; });
    var rows = list.slice().sort(function (a, b) { return a.cl === b.cl ? b.pct - a.pct : order.indexOf(a.cl) - order.indexOf(b.cl); });
    var allRows = rows, selC = 'all';
    var redraw = V.responsive(c.plot, function (W) {
      rows = selC === 'all' ? allRows : allRows.filter(function (r) { return r.cl === selC; });
      var mob = W < 520, rowH = mob ? 44 : 26, m = { t: 8, b: 28, l: mob ? 14 : Math.min(250, W * 0.42), r: 46 }, H = m.t + m.b + rows.length * rowH;
      var s = V.svg(c.plot, W, H, 'Steady staples range');
      var top = Math.ceil(Math.max.apply(null, rows.map(function (r) { return r.hi; })) / 5) * 5;
      var x = lin(0, top, m.l, W - m.r), g = el('g', { class: 'dmv-grid' }, s);
      for (var t = 0; t <= top; t += 5) { el('line', { x1: x(t), x2: x(t), y1: m.t, y2: H - m.b }, g); el('text', { x: x(t), y: H - m.b + 18, 'text-anchor': 'middle' }, s, t + '%'); }
      rows.forEach(function (r, i) {
        var y = m.t + i * rowH + rowH / 2 + (mob ? 8 : 0), gs = i === 0 || rows[i - 1].cl !== r.cl;
        if (mob) el('text', { x: 2, y: y - 11, fill: 'var(--v-ink)' }, s, (gs ? r.cl + 's · ' : '') + r.l);
        else {
          el('text', { x: m.l - 10, y: y + 4, 'text-anchor': 'end', fill: 'var(--v-ink)' }, s, r.l);
          el('text', { x: 4, y: y + 4, fill: 'var(--v-muted)' }, s, gs ? r.cl + 's' : '');
        }
        el('line', { x1: x(r.lo), x2: x(r.hi), y1: y, y2: y, stroke: 'var(--v-s3)', 'stroke-width': 6, 'stroke-linecap': 'round', opacity: 0.45 }, s);
        el('circle', { cx: x(r.pct), cy: y, r: 5, fill: 'var(--v-s3)', stroke: 'var(--v-ring)', 'stroke-width': 2 }, s);
        el('text', { x: x(r.hi) + 8, y: y + 4, fill: 'var(--v-ink2)' }, s, r.pct.toFixed(1) + '%');
        var hit = el('rect', { x: 0, y: y - rowH / 2, width: W, height: rowH, fill: 'transparent' }, s);
        V.tip.bind(hit, '<b>' + esc(r.l) + '</b> <span class="k">' + esc(r.cl) + '</span><div class="row"><span class="k">Share of all answers</span><span>' + r.pct.toFixed(1) + '%</span></div><div class="row"><span class="k">Range in full quarters</span><span>' + r.lo + '% to ' + r.hi + '%</span></div>');
      });
    });
    c.setTable([{ l: 'Dish', k: 'l' }, { l: 'Course', k: 'cl' }, { l: 'Share %', k: 'pct', n: 1 }, { l: 'Lowest full quarter %', k: 'lo', n: 1 }, { l: 'Highest full quarter %', k: 'hi', n: 1 }], rows);
    var tbl = function () { c.setTable([{ l: 'Dish', k: 'l' }, { l: 'Course', k: 'cl' }, { l: 'Share %', k: 'pct', n: 1 }, { l: 'Lowest full quarter %', k: 'lo', n: 1 }, { l: 'Highest full quarter %', k: 'hi', n: 1 }], rows); };
    var cls = order.filter(function (cl) { return allRows.some(function (r) { return r.cl === cl; }); });
    if (cls.length > 1) V.chips(c.filters, [['all', 'All courses']].concat(cls.map(function (cl) { return [cl, cl + 's']; })), 'all', function (v) { selC = v; redraw(); tbl(); });
    else c.filters.style.display = 'none';
  }

  // ------------------------------------------------------------------ where the share went (partner)
  function flows(host, D) {
    var cur = D.flows.slice().sort(function (a, b) { return b.lost - a.lost; })[0].course;
    var c = V.card(host, { id: 'tr-flows', claim: (function () { var F = D.flows.filter(function (x) { return x.course === cur; })[0], g = F.groups.slice().sort(function (a, b) { return a.move - b.move; }); return 'In ' + F.cl.toLowerCase() + 's, ' + lowName(g[0].l) + ' gave way to ' + lowName(g[g.length - 1].l); })(), title: 'Where the share went: food-group gains and losses, earlier to recent', sub: 'Losses on the left add up to gains on the right. These are net shifts between two sets of guests, not individual people switching. Solid bars are clear moves.', src: src(D), fresh: ['interviews'], csv: 'dream-menu-share-flows', filters: true,
      legend: [['Clear gain', '--v-up'], ['Clear loss', '--v-down'], ['Not a clear move', '--v-ns']] });
    function draw(k) {
      cur = k; var F = D.flows.filter(function (f) { return f.course === k; })[0];
      (function () { var g = F.groups.filter(function (x) { return x.l !== 'Everything else'; }).sort(function (a, b) { return a.move - b.move; }), sig = g.filter(function (x) { return x.sig; }), h3 = c.el.querySelector('h3'); if (h3) h3.textContent = sig.length && g[0].move < 0 && g[g.length - 1].move > 0 ? 'In ' + F.cl.toLowerCase() + 's, ' + lowName(g[0].l) + ' gave way to ' + lowName(g[g.length - 1].l) : F.cl + 's: no food group has clearly gained or lost'; })();
      var rows = F.groups.slice().sort(function (a, b) { return a.move - b.move; });
      V.responsive(c.plot, function (W) {
        var mob = W < 520, rowH = mob ? 48 : 30, m = { t: 30, b: 26, l: mob ? 16 : Math.min(210, W * 0.36), r: mob ? 16 : 20 }, H = m.t + m.b + rows.length * rowH;
        var s = V.svg(c.plot, W, H, 'Share flows');
        var mx = Math.max(4, Math.ceil(Math.max.apply(null, rows.map(function (r) { return Math.abs(r.move); }))));
        var x = lin(-mx, mx, m.l, W - m.r), g = el('g', { class: 'dmv-grid' }, s);
        [-mx, -mx / 2, 0, mx / 2, mx].forEach(function (t) { el('line', { x1: x(t), x2: x(t), y1: m.t - 4, y2: H - m.b }, g); el('text', { x: x(t), y: H - m.b + 18, 'text-anchor': 'middle' }, s, (t > 0 ? '+' : '') + (Math.round(t * 10) / 10)); });
        el('text', { x: x(0) - 8, y: 16, 'text-anchor': 'end', fill: 'var(--v-ink2)', 'font-weight': 600 }, s, F.lost.toFixed(1) + ' pts lost');
        el('text', { x: x(0) + 8, y: 16, fill: 'var(--v-ink2)', 'font-weight': 600 }, s, F.won.toFixed(1) + ' pts gained');
        el('line', { x1: x(0), x2: x(0), y1: m.t - 6, y2: H - m.b, class: 'dmv-axis' }, s);
        rows.forEach(function (r, i) {
          var y = m.t + i * rowH + 5, col = r.sig ? (r.move > 0 ? 'var(--v-up)' : 'var(--v-down)') : 'var(--v-ns)';
          if (mob) { el('text', { x: 2, y: y + 12, fill: 'var(--v-ink)' }, s, r.l); y += 18; }
          else el('text', { x: m.l - 10, y: y + 14, 'text-anchor': 'end', fill: 'var(--v-ink)' }, s, r.l);
          var x0 = x(Math.min(0, r.move)), x1 = x(Math.max(0, r.move));
          var bar = el('rect', { x: x0, y: y, width: Math.max(1, x1 - x0), height: 20, rx: 4, fill: col }, s);
          var inside = r.move < 0 ? x0 - m.l < 64 : W - m.r - x1 < 64;
          el('text', { x: inside ? (r.move < 0 ? x0 + 8 : x1 - 8) : (r.move >= 0 ? x1 + 6 : x0 - 6), y: y + 14, 'text-anchor': (r.move >= 0) !== inside ? 'start' : 'end', fill: inside ? '#fff' : 'var(--v-ink2)', 'font-weight': 600 }, s, pp(r.move));
          V.tip.bind(bar, '<b>' + esc(r.l) + '</b><div class="row"><span class="k">Earlier</span><span>' + r.early + '%</span></div><div class="row"><span class="k">Recent</span><span>' + r.late + '%</span></div><div class="row"><span class="k">Change</span><span>' + pp(r.move) + '</span></div>' + (r.p !== null ? '<div class="row"><span class="k">Test</span><span>' + pv(r.p) + (r.sig ? ', clear' : ', not clear') + '</span></div>' : ''));
        });
      });
      c.setTable([{ l: 'Food group', k: 'l' }, { l: 'Earlier %', k: 'early', n: 1 }, { l: 'Recent %', k: 'late', n: 1 }, { l: 'Change, pts', k: 'move', n: 1 }, { l: 'p', k: 'p', n: 1 }, { l: 'Clear', f: function (r) { return r.sig ? 'yes' : ''; } }], rows, 'dream-menu-share-flows-' + k);
    }
    courseChips(c, D, cur, draw); draw(cur);
  }

  // ------------------------------------------------------------------ then vs now slope (partner)
  function slope(host, D) {
    // 8 Dec 2026: was a slopegraph of every dish (40 overlapping lines). Now a dumbbell sorted by change, the form the FT
    // Visual Vocabulary and Pew use for "before and after" across many items: each row reads on its own, clear moves in colour.
    var cur = 'd', CL = { s: 'starters', m: 'mains', d: 'sides', p: 'desserts' };
    var c = V.card(host, { id: 'tr-slope', claim: 'Then and now', title: 'Then and now: each tracked dish, earlier share against recent share, sorted by change', sub: 'The hollow ring is the earlier share (late 2025), the filled dot the recent share (April 2026 on). Coloured rows are clear moves; grey rows are within noise.', src: src(D), fresh: ['interviews'], csv: 'dream-menu-then-and-now', filters: true,
      legend: [['Clearly rising', '--v-up'], ['Clearly falling', '--v-down'], ['Not a clear move', '--v-ns']] });
    function draw(k) {
      cur = k; var rows = D.life.filter(function (r) { return r.course === k; }).slice().sort(function (a, b) { return b.move - a.move; });
      var up = rows.filter(function (r) { return r.sig && r.move > 0; }), dn = rows.filter(function (r) { return r.sig && r.move < 0; });
      var hd = c.el.querySelector('.dmv-head h3');
      if (hd) hd.textContent = (dn.length || up.length) ? 'In ' + CL[k] + ', ' + (dn.length ? dn[dn.length - 1].l.toLowerCase() + ' fell most (' + pp(dn[dn.length - 1].move) + ')' : '') + (dn.length && up.length ? ' and ' : '') + (up.length ? up[0].l.toLowerCase() + ' rose most (' + pp(up[0].move) + ')' : '') : 'In ' + CL[k] + ', no dish has clearly moved';
      V.responsive(c.plot, function (W) {
        var narrow = W < 560, rowH = narrow ? 40 : 24, m = { t: 26, b: 28, l: narrow ? 10 : 210, r: 64 }, H = m.t + m.b + rows.length * rowH;
        var s2 = V.svg(c.plot, W, H, 'Then and now');
        var top = Math.ceil(Math.max.apply(null, rows.map(function (r) { return Math.max(r.early, r.late); })) / 5) * 5 || 5;
        var x = lin(0, top, m.l, W - m.r), g = el('g', { class: 'dmv-grid' }, s2);
        for (var t = 0; t <= top; t += top > 20 ? 10 : 5) { el('line', { x1: x(t), x2: x(t), y1: m.t - 6, y2: H - m.b }, g); el('text', { x: x(t), y: H - m.b + 18, 'text-anchor': 'middle' }, s2, t + '%'); }
        rows.forEach(function (r, i) {
          var y = m.t + i * rowH + (narrow ? rowH - 10 : rowH / 2), col = r.sig ? (r.move > 0 ? 'var(--v-up)' : 'var(--v-down)') : 'var(--v-ns)';
          if (narrow) el('text', { x: m.l, y: y - 13, fill: r.sig ? 'var(--v-ink)' : 'var(--v-ink2)', 'font-weight': r.sig ? 700 : 500 }, s2, r.l);
          else el('text', { x: m.l - 10, y: y + 4, 'text-anchor': 'end', fill: r.sig ? 'var(--v-ink)' : 'var(--v-ink2)', 'font-weight': r.sig ? 700 : 500 }, s2, r.l);
          el('line', { x1: x(r.early), x2: x(r.late), y1: y, y2: y, stroke: col, 'stroke-width': r.sig ? 3 : 2, 'stroke-linecap': 'round', opacity: r.sig ? 0.7 : 0.5 }, s2);
          el('circle', { cx: x(r.early), cy: y, r: 5, fill: 'var(--v-card, #fff)', stroke: col, 'stroke-width': 2 }, s2);
          el('circle', { cx: x(r.late), cy: y, r: 5, fill: col }, s2);
          el('text', { x: W - m.r + 8, y: y + 4, fill: r.sig ? col : 'var(--v-muted)', 'font-weight': 700, 'font-size': 11.5 }, s2, pp(r.move));
          var hit = el('rect', { x: 0, y: y - rowH / 2, width: W, height: rowH, fill: 'transparent' }, s2);
          V.tip.bind(hit, '<b>' + esc(r.l) + '</b><div class="row"><span class="k">Earlier</span><span>' + r.early + '%</span></div><div class="row"><span class="k">Recent</span><span>' + r.late + '%</span></div><div class="row"><span class="k">Change</span><span>' + pp(r.move) + ', ' + pv(r.p) + '</span></div><div class="row"><span class="k">Stage</span><span>' + esc(r.stage) + '</span></div>');
        });
      });
      c.setTable([{ l: 'Dish', k: 'l' }, { l: 'Earlier %', k: 'early', n: 1 }, { l: 'Recent %', k: 'late', n: 1 }, { l: 'Change, pts', k: 'move', n: 1 }, { l: 'p', k: 'p', n: 1 }, { l: 'Stage', k: 'stage' }], rows, 'dream-menu-then-and-now-' + k);
    }
    courseChips(c, D, cur, draw); draw(cur);
  }

  // ------------------------------------------------------------------ menu mix by quarter (partner)
  function mix(host, D) {
    var cur = 'd';
    var c = V.card(host, { id: 'tr-mix', claim: 'How each course is made up, quarter by quarter', title: 'The shape of each course, quarter by quarter', sub: 'Each bar is one quarter’s answers split across the five biggest food groups (100% = every coded answer). Faded bars rest on fewer than ' + D.meta.min_n + ' answers.', src: src(D), fresh: ['interviews'], csv: 'dream-menu-menu-mix', filters: true });
    function draw(k) {
      cur = k; var M = D.mix.filter(function (x) { return x.course === k; })[0];
      V.legend(c.legend, M.rows.map(function (r, i) { return [r.l, MIX_COL[i]]; }));
      V.responsive(c.plot, function (W) {
        var mob = W < 520, H = 330, m = { t: 10, b: 40, l: 36, r: mob ? 6 : Math.min(190, W * 0.26) }, s = V.svg(c.plot, W, H, 'Menu mix by quarter');
        var n = M.q.length, bw = Math.min(70, (W - m.l - m.r) / n * 0.62), step = (W - m.l - m.r) / n;
        var y = lin(0, 100, H - m.b, m.t), g = el('g', { class: 'dmv-grid' }, s);
        [0, 25, 50, 75, 100].forEach(function (t) { el('line', { x1: m.l, x2: W - m.r, y1: y(t), y2: y(t) }, g); el('text', { x: m.l - 6, y: y(t) + 4, 'text-anchor': 'end' }, s, t + '%'); });
        var lastSolid = -1; M.q.forEach(function (q, i) { if (!M.low[i]) lastSolid = i; });
        M.q.forEach(function (q, i) {
          if (!M.n_q[i]) return;
          var cx = m.l + step * (i + 0.5), acc = 0;
          M.rows.forEach(function (r, j) {
            var v = r.share[i] || 0; if (v <= 0) return;
            var yt = y(acc + v), yb = y(acc); acc += v;
            var seg = el('rect', { x: cx - bw / 2, y: yt + 1, width: bw, height: Math.max(0, yb - yt - 2), rx: 3, fill: 'var(' + MIX_COL[j] + ')', opacity: M.low[i] ? 0.4 : 1 }, s);
            V.tip.bind(seg, '<b>' + esc(r.l) + '</b> <span class="k">' + ql(q) + '</span><div class="row"><span class="k">Share of answers</span><span>' + v.toFixed(1) + '%</span></div><div class="row"><span class="k">Answers that quarter</span><span>' + fmt(M.n_q[i]) + (M.low[i] ? ' (low base)' : '') + '</span></div>');
            if (!mob && i === lastSolid && v >= 6) el('text', { x: W - m.r + 10, y: (yt + yb) / 2 + 4, fill: 'var(--v-ink2)' }, s, r.l.length > 24 ? r.l.slice(0, 23) + '…' : r.l);
          });
          el('text', { x: cx, y: H - m.b + 16, 'text-anchor': 'middle' }, s, ql(q));
          el('text', { x: cx, y: H - m.b + 30, 'text-anchor': 'middle', fill: 'var(--v-muted)' }, s, fmt(M.n_q[i]) + ' ans.');
        });
      });
      var rows = M.rows.map(function (r) { var o = { l: r.l }; M.q.forEach(function (q, i) { o[q] = r.share[i]; }); return o; });
      c.setTable([{ l: 'Food group', k: 'l' }].concat(M.q.map(function (q) { return { l: ql(q) + ' %', k: q, n: 1 }; })), rows, 'dream-menu-menu-mix-' + k);
    }
    courseChips(c, D, cur, draw); draw(cur);
  }

  // ------------------------------------------------------------------ lifecycle board (partner)
  function board(host, D) {
    var cur = 'all';
    var c = V.card(host, { id: 'tr-board', title: 'The life-cycle board: every tracked dish, sorted by the shape of its share', sub: 'Six stages, each with the tests behind it. A small sparkline shows the share in each quarter (hollow = low base). Use it to separate what is growing from what is mature or tiring.', src: src(D), fresh: ['interviews'], csv: 'dream-menu-lifecycle-board', filters: true });
    function draw(k) {
      cur = k; var list = D.life.filter(function (r) { return k === 'all' || r.course === k; });
      var wrap = h('div', 'tr-board'); c.plot.innerHTML = ''; c.plot.appendChild(wrap);
      STAGE_ORDER.forEach(function (st) {
        var items = list.filter(function (r) { return r.stage === st; }).sort(function (a, b) { return b.pct - a.pct; });
        var col = h('div', 'tr-col'); wrap.appendChild(col);
        col.appendChild(h('div', 'tr-colh', '<i style="background:var(' + STAGE_COL[st] + ')"></i><b>' + esc(st) + '</b><span>' + items.length + '</span><p>' + esc(STAGE_NOTE[st]) + '</p>'));
        if (st === 'No clear pattern') {
          col.appendChild(h('p', 'tr-quiet', items.map(function (r) { return esc(r.l) + (k === 'all' ? ' <small>' + esc(r.cl.toLowerCase()) + '</small>' : ''); }).join(' · ') || '–'));
          return;
        }
        if (!items.length) col.appendChild(h('p', 'tr-quiet', 'None this read.'));
        items.forEach(function (r) {
          var it = h('div', 'tr-item');
          it.appendChild(h('div', 'tr-ih', '<b>' + esc(r.l) + '</b><span>' + r.pct.toFixed(1) + '%</span>'));
          it.appendChild(h('div', 'tr-im', esc(r.cl) + ' · ' + (r.move >= 0 ? '+' : '−') + Math.abs(r.move).toFixed(1) + ' pts'));
          var sp = h('div', 'tr-sp'); it.appendChild(sp);
          V.spark(sp, r.share, { color: 'var(' + STAGE_COL[st] + ')', w: 150, h: 30, low: (D.mix.filter(function (m) { return m.course === r.course; })[0] || { low: [] }).low, min: 0 });
          it.appendChild(h('div', 'tr-iw', esc(r.why)));
          col.appendChild(it);
          V.tip.bind(it, '<b>' + esc(r.l) + '</b> <span class="k">' + esc(r.cl) + '</span><div class="row"><span class="k">Earlier → recent</span><span>' + r.early + '% → ' + r.late + '%</span></div><div class="row"><span class="k">Test</span><span>' + pv(r.p) + '</span></div><div class="row"><span class="k">Why</span><span>' + esc(r.why) + '</span></div>');
        });
      });
      c.setTable([{ l: 'Dish', k: 'l' }, { l: 'Course', k: 'cl' }, { l: 'Stage', k: 'stage' }, { l: 'Share %', k: 'pct', n: 1 }, { l: 'Earlier %', k: 'early', n: 1 }, { l: 'Recent %', k: 'late', n: 1 }, { l: 'Change, pts', k: 'move', n: 1 }, { l: 'p', k: 'p', n: 1 }, { l: 'Why', k: 'why' }], list, 'dream-menu-lifecycle-' + k);
    }
    V.chips(c.filters, [['all', 'All courses']].concat(D.meta.courses.map(function (x) { return [x[0], x[1] + 's']; })), cur, draw);
    draw(cur);
  }

  // ------------------------------------------------------------------ forecast fans (partner)
  function fans(host, D) {
    var list = D.fc.slice(0, 8);
    if (!list.length) return;
    var c = V.card(host, { filters: true, id: 'tr-fan', claim: 'Where the clear movers are heading', title: 'Share of answers so far, and a three-quarter planning range on the recent trend', sub: 'Solid line = share so far (hollow = low base or the quarter still in progress, which is shown but not used for the trend); dashed line and band = a damped projection with a planning range. A planning range, not a forecast guarantee: use it to size orders, not to promise.', src: src(D) + ' Projection: recency-weighted trend, damped 0.7 per quarter (as in the Insight Series).', fresh: ['interviews'], csv: 'dream-menu-mover-projections',
      legend: [['Clearly rising', '--v-up'], ['Clearly falling', '--v-down']] });
    var grid = h('div', 'tr-sm'); c.plot.appendChild(grid);
    (function () {
      var sel = { cl: 'all', dir: 'all' }, cls = [];
      list.forEach(function (r) { if (cls.indexOf(r.cl) < 0) cls.push(r.cl); });
      var apply = function () { grid.querySelectorAll('.tr-cell').forEach(function (x) { x.style.display = (sel.cl === 'all' || x.getAttribute('data-cl') === sel.cl) && (sel.dir === 'all' || x.getAttribute('data-dir') === sel.dir) ? '' : 'none'; }); };
      V.chips(c.filters, [['all', 'All courses']].concat(cls.map(function (x) { return [x, x + 's']; })), 'all', function (v) { sel.cl = v; apply(); });
      var f2 = h('div', 'dmv-filters'); c.filters.insertAdjacentElement('afterend', f2);
      V.chips(f2, [['all', 'Rising and falling'], ['up', 'Rising'], ['dn', 'Falling']], 'all', function (v) { sel.dir = v; apply(); });
    })();
    list.forEach(function (r) {
      var cell = h('div', 'tr-cell'); grid.appendChild(cell); cell.setAttribute('data-cl', r.cl); cell.setAttribute('data-dir', r.move > 0 ? 'up' : 'dn');
      var col = r.move > 0 ? 'var(--v-up)' : 'var(--v-down)';
      cell.appendChild(h('p', 'tr-ct', '<b>' + esc(r.l) + '</b> <span class="tr-tag ' + (r.move > 0 ? 'up' : 'dn') + '">' + pp(r.move) + '</span>'));
      cell.appendChild(h('p', 'tr-cs', esc(r.cl) + (r.level === 'Group' ? ' · food group' : ' · dish') + ' · ' + pv(r.p)));
      var plot = h('div'); cell.appendChild(plot);
      V.responsive(plot, function (W) {
        var H = 160, m = { t: 10, b: 22, l: 30, r: 8 }, s = V.svg(plot, W, H, r.l + ' projection');
        var labs = r.q.concat(r.fq), N = labs.length;
        var vmax = Math.max.apply(null, r.share.filter(function (v) { return v !== null; }).concat(r.f.map(function (f) { return f[2]; })));
        var top = vmax * 1.1 > 10 ? Math.ceil(vmax * 1.1 / 10) * 10 : 10;
        var x = lin(0, N - 1, m.l + 4, W - m.r - 4), y = lin(0, top, H - m.b, m.t), g = el('g', { class: 'dmv-grid' }, s);
        [0, top / 2, top].forEach(function (t) { el('line', { x1: m.l, x2: W - m.r, y1: y(t), y2: y(t) }, g); el('text', { x: m.l - 5, y: y(t) + 4, 'text-anchor': 'end' }, s, Math.round(t) + '%'); });
        el('rect', { x: x(r.anchor), y: m.t, width: x(N - 1) - x(r.anchor), height: H - m.t - m.b, fill: 'var(--v-plane)' }, s);
        var a = r.share[r.anchor], up = 'M' + x(r.anchor) + ' ' + y(a), dn = '';
        r.f.forEach(function (f, j) { up += 'L' + x(r.anchor + j + 1) + ' ' + y(f[2]); });
        for (var j = r.f.length - 1; j >= 0; j--) dn += 'L' + x(r.anchor + j + 1) + ' ' + y(r.f[j][1]);
        el('path', { d: up + dn + 'L' + x(r.anchor) + ' ' + y(a) + 'Z', fill: col, opacity: 0.14 }, s);
        var d = ''; r.share.forEach(function (v, i) { if (v === null || r.low[i] && i > r.anchor) return; d += (d ? 'L' : 'M') + x(i) + ' ' + y(v); });
        el('path', { d: d, fill: 'none', stroke: col, 'stroke-width': 2, 'stroke-linejoin': 'round' }, s);
        var fd = 'M' + x(r.anchor) + ' ' + y(a); r.f.forEach(function (f, j) { fd += 'L' + x(r.anchor + j + 1) + ' ' + y(f[0]); });
        el('path', { d: fd, fill: 'none', stroke: col, 'stroke-width': 2, 'stroke-dasharray': '5 4' }, s);
        r.share.forEach(function (v, i) { if (v === null) return; el('circle', { cx: x(i), cy: y(v), r: 3.5, fill: r.low[i] ? 'var(--v-surface)' : col, stroke: col, 'stroke-width': 1.8 }, s); });
        [0, r.anchor, N - 1].forEach(function (i) { el('text', { x: x(i), y: H - 6, 'text-anchor': i === 0 ? 'start' : i === N - 1 ? 'end' : 'middle' }, s, ql(labs[i])); });
        var last = r.f[r.f.length - 1];
        var hit = el('rect', { x: m.l, y: m.t, width: W - m.l - m.r, height: H - m.t - m.b, fill: 'transparent' }, s);
        V.tip.bind(hit, '<b>' + esc(r.l) + '</b><div class="row"><span class="k">Latest full quarter</span><span>' + a + '% (' + ql(r.q[r.anchor]) + ')</span></div>' + r.f.map(function (f, j) { return '<div class="row"><span class="k">' + ql(r.fq[j]) + '</span><span>' + f[0] + '% (' + f[1] + '–' + f[2] + ')</span></div>'; }).join('') + '<div class="row"><span class="k">Earlier → recent</span><span>' + pp(r.move) + '</span></div>');
        void last;
      });
    });
    var rows = list.map(function (r) { var o = { l: r.l, cl: r.cl, level: r.level, move: r.move, p: r.p, last: r.share[r.anchor], lq: ql(r.q[r.anchor]) }; r.fq.forEach(function (q, j) { o[q] = r.f[j][0]; o[q + 'lo'] = r.f[j][1]; o[q + 'hi'] = r.f[j][2]; }); return o; });
    var cols = [{ l: 'Dish or group', k: 'l' }, { l: 'Course', k: 'cl' }, { l: 'Level', k: 'level' }, { l: 'Change, pts', k: 'move', n: 1 }, { l: 'Latest full quarter', k: 'lq' }, { l: 'Share then %', k: 'last', n: 1 }];
    list[0].fq.forEach(function (q) { cols.push({ l: ql(q) + ' %', k: q, n: 1 }, { l: ql(q) + ' low', k: q + 'lo', n: 1 }, { l: ql(q) + ' high', k: q + 'hi', n: 1 }); });
    c.setTable(cols, rows);
  }


  // ------------------------------------------------------------------ how Dream Menu compares (benchmarks)
  var VERD = { agrees: ['Agrees', '--v-s3', '<path d="M4.5 8.3 7 10.8l4.6-5.1" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'],
    differs: ['Local insight', '--v-s2', '<path d="M8 14s-4.2-4-4.2-7.1a4.2 4.2 0 0 1 8.4 0C12.2 10 8 14 8 14Z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/><circle cx="8" cy="6.9" r="1.4" fill="currentColor"/>'],
    context: ['Context', '--v-ns', '<circle cx="8" cy="4.6" r="1.1" fill="currentColor"/><path d="M8 7.2v5" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>'] };
  function vchip(v) { var x = VERD[v]; return '<span class="bm-v bm-' + v + '"><svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">' + x[2] + '</svg>' + x[0] + '</span>'; }
  var ARR = { up: '<svg viewBox="0 0 16 16" width="16" height="16" aria-label="rising" role="img"><path d="M8 13V3M3.8 7.2 8 3l4.2 4.2" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    down: '<svg viewBox="0 0 16 16" width="16" height="16" aria-label="falling" role="img"><path d="M8 3v10M3.8 8.8 8 13l4.2-4.2" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    flat: '<svg viewBox="0 0 16 16" width="16" height="16" aria-label="steady" role="img"><path d="M3 8h10M9.5 4.5 13 8l-3.5 3.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>' };
  function bench(host, D, partner) {
    var items = D.items;
    // keep the section title and intro in step with the comparisons this reader sees
    var cnt = { agree: items.filter(function (b) { return b.verdict === 'agrees'; }).length, local: items.filter(function (b) { return b.verdict === 'differs'; }).length, all: items.length };
    Array.prototype.forEach.call(document.querySelectorAll('[data-bn]'), function (el) { var k = el.getAttribute('data-bn'); if (cnt[k] != null) el.textContent = cnt[k]; });
    if (partner) Array.prototype.forEach.call(document.querySelectorAll('.bn-pnote'), function (el) { el.textContent = ''; });
    var c = V.card(host, { id: 'bm-board', claim: 'Published research backs Dream Menu on ' + items.filter(function (b) { return b.verdict === 'agrees'; }).length + ' of ' + items.length + ' topics; ' + items.filter(function (b) { return b.verdict === 'differs'; }).length + ' more are local insights', title: 'Dream Menu figures beside published outside figures on the same topic', sub: esc(D.meta.note), src: 'Outside sources as linked on each comparison. Dream Menu: ' + fmt(D.meta.n_all) + ' interviews to ' + (window.DM_FRESH ? window.DM_FRESH.fmt(D.meta.last) : D.meta.last) + '.', fresh: ['interviews'], csv: 'dream-menu-benchmarks', filters: true });
    var themes = ['All'].concat(items.map(function (b) { return b.theme; }).filter(function (t, i, a) { return a.indexOf(t) === i; }));
    function draw(th) {
      var list = items.filter(function (b) { return th === 'All' || b.theme === th; });
      var o = '<div class="bm-sum">';
      ['agrees', 'differs', 'context'].forEach(function (v) {
        var xs = list.filter(function (b) { return b.verdict === v; });
        o += '<div class="bm-col"><div class="bm-colh">' + vchip(v) + '<b>' + xs.length + '</b></div>' + (xs.length ? xs.map(function (b) {
          var dir = b.kind === 'direction' ? '<span class="bm-dirs"><span title="Dream Menu" class="bm-dm">' + ARR[b.dm.dir] + '</span><span title="Outside source" class="bm-ex">' + ARR[b.ext.dir] + '</span></span>' : b.kind === 'level' ? '<span class="bm-lv">' + b.dm.v + '% · ' + b.ext.v + '%</span>' : '';
          return '<a class="bm-pill" href="#bm-' + b.id + '">' + esc(b.topic) + dir + '</a>';
        }).join('') : '<p class="tr-quiet">None in this theme.</p>') + '</div>';
      });
      o += '</div><p class="bm-key"><span class="bm-k1"><span class="bm-dm">' + ARR.up + '</span>Dream Menu</span><span class="bm-k1"><span class="bm-ex">' + ARR.up + '</span>Outside source</span><span class="bm-k2">Arrows show which way each moved. Where two figures are shown, Dream Menu&rsquo;s comes first. Select a topic to open its evidence.</span></p><details class="iv-ref bm-more"><summary>Every comparison, with sources <small>Figures, dates and what each one means</small></summary><div class="bm-grid">';
      list.forEach(function (b) {
        o += '<article class="bm-card" id="bm-' + b.id + '"><header><h4>' + esc(b.topic) + '</h4>' + vchip(b.verdict) + '</header>';
        if (b.kind === 'level') {
          o += '<div class="bm-bars"><div><span>Dream Menu</span><i style="width:' + b.dm.v + '%" class="bm-dmbar"></i><b>' + b.dm.v + '%</b></div><div><span>Outside</span><i style="width:' + b.ext.v + '%" class="bm-exbar"></i><b>' + b.ext.v + '%</b></div></div>';
        }
        o += '<dl><dt><span class="bm-dm">' + (b.dm.dir ? ARR[b.dm.dir] : '●') + '</span>Dream Menu</dt><dd>' + esc(b.dm.text) + ' <small>' + esc(b.dm.base) + '</small></dd>' +
          '<dt><span class="bm-ex">' + (b.ext.dir ? ARR[b.ext.dir] : '●') + '</span>Outside</dt><dd>' + esc(b.ext.text) + ' <small><a href="' + esc(b.ext.url) + '" rel="noopener" target="_blank">' + esc(b.ext.who) + ', ' + esc(b.ext.date) + '</a></small>' + (b.extra ? '<br><small>' + esc(b.extra) + '</small>' : '') + '</dd></dl>' +
          '<p class="bm-read"><b>What it means</b>' + esc(b.read) + '</p></article>';
      });
      c.plot.innerHTML = o + '</div></details>';
      c.setTable([{ l: 'Topic', k: 'topic' }, { l: 'Theme', k: 'theme' }, { l: 'Verdict', f: function (b) { return VERD[b.verdict][0]; } }, { l: 'Dream Menu', f: function (b) { return b.dm.text; } }, { l: 'Outside source figure', f: function (b) { return b.ext.text; } }, { l: 'Source', f: function (b) { return b.ext.who + ', ' + b.ext.date; } }, { l: 'Link', f: function (b) { return b.ext.url; } }, { l: 'What it means', k: 'read' }], list, 'dream-menu-benchmarks');
    }
    V.chips(c.filters, themes.map(function (t) { return [t, t]; }), 'All', draw); draw('All');
  }

  // ------------------------------------------------------------------ drinks, restarted (new questions since 23 Aug 2026)
  function drinks(host, D) {
    var o = h('ol', 'tr-find'); D.find.forEach(function (f) { o.appendChild(h('li', '', esc(f))); }); host.appendChild(o);
    var grid = h('div', 'iv-grid2 even'); host.appendChild(grid);
    [['soft', '--v-s3'], ['alc', '--v-s1']].forEach(function (pair) {
      var S = D[pair[0]], col = 'var(' + pair[1] + ')', cell = h('div'); grid.appendChild(cell);
      var c = V.card(cell, { id: 'dr-' + pair[0], claim: esc(S.groups[0].l) + ' lead with ' + S.groups[0].pct + '% of answers', title: S.label + ': share of answers by type', sub: 'Bars show the share of ' + fmt(S.n) + ' answers since ' + (window.DM_FRESH ? window.DM_FRESH.fmt(D.meta.start) : D.meta.start) + '; the thin line is the 95% range. ' + (S.left_out ? S.left_out + ' answers that belonged to the other question are left out.' : ''), src: 'Source: Dream Menu interviews, new drink questions, ' + D.meta.q.map(function (q, i) { return ql(q) + ' (' + S.n_q[i] + ' answers)'; }).join(', ') + '. ' + esc(D.meta.note), fresh: ['interviews'], csv: 'dream-menu-drinks-' + pair[0] });
      var rows = S.groups;
      V.responsive(c.plot, function (W) {
        var mob = W < 520, rowH = mob ? 52 : 34, m = { t: 6, b: 26, l: mob ? 14 : Math.min(190, W * 0.4), r: 52 }, H = m.t + m.b + rows.length * rowH, s = V.svg(c.plot, W, H, S.label + ' shares');
        var top = Math.ceil(Math.max.apply(null, rows.map(function (r) { return r.hi; })) / 10) * 10, x = lin(0, top, m.l, W - m.r), g = el('g', { class: 'dmv-grid' }, s);
        for (var t = 0; t <= top; t += 10) { el('line', { x1: x(t), x2: x(t), y1: m.t, y2: H - m.b }, g); el('text', { x: x(t), y: H - m.b + 17, 'text-anchor': 'middle' }, s, t + '%'); }
        rows.forEach(function (r, i) {
          var y = m.t + i * rowH + 6;
          if (mob) { el('text', { x: 2, y: y + 11, fill: 'var(--v-ink)' }, s, r.l); y += 18; }
          else el('text', { x: m.l - 10, y: y + 15, 'text-anchor': 'end', fill: 'var(--v-ink)' }, s, r.l);
          var bar = el('path', { d: 'M' + x(0) + ' ' + y + 'H' + (x(r.pct) - 4) + 'a4 4 0 0 1 4 4v14a4 4 0 0 1 -4 4H' + x(0) + 'Z', fill: col }, s);
          el('line', { x1: x(r.lo), x2: x(r.hi), y1: y + 11, y2: y + 11, stroke: 'var(--v-ink)', 'stroke-width': 1.5, opacity: 0.55 }, s);
          el('text', { x: x(r.hi) + 7, y: y + 15, fill: 'var(--v-ink)', 'font-weight': 700 }, s, r.pct.toFixed(1) + '%');
          var hit = el('rect', { x: 0, y: y - 6, width: W, height: rowH, fill: 'transparent' }, s);
          V.tip.bind(hit, '<b>' + esc(r.l) + '</b><div class="row"><span class="k">Share of answers</span><span>' + r.pct.toFixed(1) + '% (' + r.n + ' of ' + S.n + ')</span></div><div class="row"><span class="k">95% range</span><span>' + r.lo + '% to ' + r.hi + '%</span></div>' + D.meta.q.map(function (q, j) { return '<div class="row"><span class="k">' + ql(q) + ' (early signal)</span><span>' + (r.q[j] === null ? '–' : r.q[j] + '%') + '</span></div>'; }).join(''));
          void bar;
        });
      });
      cell.querySelector('.dmv-plot').insertAdjacentHTML('afterend', '<p class="dr-top"><b>Most named:</b> ' + S.top.slice(0, 6).map(function (t) { return esc(t.l) + ' ' + t.pct + '%'; }).join(' · ') + '</p>');
      c.setTable([{ l: 'Type or drink', k: 'l' }, { l: 'Level', k: 'lv' }, { l: 'Answers', k: 'n', n: 1 }, { l: 'Share %', k: 'pct', n: 1 }, { l: '95% low', k: 'lo', n: 1 }, { l: '95% high', k: 'hi', n: 1 }],
        S.groups.map(function (r) { return { l: r.l, lv: 'Type', n: r.n, pct: r.pct, lo: r.lo, hi: r.hi }; }).concat(S.top.map(function (r) { return { l: r.l, lv: 'Drink', n: r.n, pct: r.pct, lo: '', hi: '' }; })));
    });
  }

  // ---------- demand mix: what each food course is made of (public shares)
  function demandMix(host, M) {
    // food groups, each opening into its dishes, and family dishes into their kinds (sublayers.js); nothing is split out
    var sub = function (g, co) { return window.DMSub ? DMSub.get(g.l, co.label) : null; };
    var lead = M.courses.map(function (co) { var g = co.groups[0], S = sub(g, co); return { co: co, g: g, d: S && !S.items[0].other ? S.items[0] : null }; }).sort(function (x, y) { return y.g.p - x.g.p; })[0];
    var c = V.card(host, { id: 'demand-mix', claim: lead ? esc(lead.g.l) + ' takes ' + lead.g.p.toFixed(1) + '% of ' + lead.co.label.toLowerCase() + 's' + (lead.d ? ', led by ' + esc(lead.d.l.toLowerCase()) + ' at ' + lead.d.p.toFixed(1) + '%' : '') : 'What guests name most on each course', title: 'What guests name most on each course, by food group. Open a group to see its dishes, and a dish to see the kinds inside it. Top eight groups shown',
      src: 'Source: Dream Menu interviews, ' + M.n.toLocaleString('en-GB') + ' to ' + M.last.split('-').reverse().join('/') + '. Share of answers within each course. Every answer counts once: in its group, in its dish and, for family dishes such as steak or chips and fries, in one kind.' });
    var max = Math.max.apply(null, M.courses.map(function (co) { return co.groups[0].p; }));
    c.plot.innerHTML = '<div class="dx-grid">' + M.courses.map(function (co) {
      return '<div class="dx-col"><h4>' + esc(co.label) + '<small>' + co.base.toLocaleString('en-GB') + ' answers</small></h4>' + co.groups.map(function (g, i) {
        var row = '<div class="dx-row' + (i === 0 ? ' top' : '') + '" title="' + esc(g.l) + ': ' + g.p + '% of ' + co.label.toLowerCase() + ' answers"><span>' + esc(g.l) + '</span><i><b style="width:' + (100 * g.p / max).toFixed(1) + '%"></b></i><em>' + g.p.toFixed(1) + '%</em></div>';
        var S = sub(g, co);
        return S ? '<details class="dx-sub dx-gd"><summary>' + row + '</summary>' + DMSub.list(S) + '</details>' : row;
      }).join('') + '</div>';
    }).join('') + '</div><p class="dx-note">Tap a food group to open it.</p>';
    if (V.blockToggle) V.blockToggle(c, '.dx-col');
    var rows = []; M.courses.forEach(function (co) { co.groups.forEach(function (g, i) { rows.push({ c: co.label, r: i + 1, l: g.l, d: '', k: '', p: g.p }); var S = sub(g, co); (S ? S.items : []).forEach(function (x) { rows.push({ c: co.label, r: i + 1, l: g.l, d: x.l, k: '', p: x.p }); (x.parts || []).forEach(function (y) { rows.push({ c: co.label, r: i + 1, l: g.l, d: x.l, k: y.l, p: y.p }); }); }); }); });
    c.setTable([{ l: 'Course', k: 'c' }, { l: 'Group rank', n: 1, k: 'r' }, { l: 'Food group', k: 'l' }, { l: 'Dish', k: 'd' }, { l: 'Kind', k: 'k' }, { l: 'Share of answers', n: 1, f: function (r) { return r.p + '%'; } }], rows, 'demand-mix');
  }

  // ---------- category scorecard: every food group with its movement and a buying call (partners)
  function scorecard(host, C) {
    var order = { Grow: 0, Defend: 1, Trim: 2, Core: 3, Niche: 4 }, cur = 'Due';
    var n = function (k) { return C.rows.filter(function (r) { return r.call === k; }).length; };
    var c = V.card(host, { id: 'cat-score', claim: n('Grow') + ' to grow, ' + n('Defend') + ' to defend, ' + n('Trim') + ' to trim', title: 'Every food group by course: share of demand, change since late 2025, a buying call and, where input costs are rising, a cost watch',
      src: 'Source: Dream Menu interviews to ' + C.last.split('-').reverse().join('/') + '. Change = recent quarters against late 2025, in percentage points of the course’s answers; “clear” passes a two-proportion test at p < 0.05.' });
    function draw() {
      var rows = C.rows.filter(function (r) { return cur === 'All' || (cur === 'Due' ? r.sig || r.p >= 15 : r.call === cur); }).sort(function (a, b) { return order[a.call] - order[b.call] || b.p - a.p; });
      c.plot.innerHTML = '<div class="sc-wrap"><table class="sc"><thead><tr><th>Call</th><th>Food group</th><th>Course</th><th class="num">Share</th><th class="num">Change</th><th>What to do</th></tr></thead><tbody>' + rows.map(function (r) {
        return '<tr><td><span class="sc-call sc-' + r.call.toLowerCase() + '">' + r.call + '</span></td><td><b>' + esc(r.l) + '</b></td><td>' + esc(r.course) + '</td><td class="num"><i class="sc-bar"><b style="width:' + Math.min(100, r.p * 2.5).toFixed(0) + '%"></b></i>' + r.p.toFixed(1) + '%</td><td class="num' + (r.sig ? ' sig' : '') + '">' + (r.move > 0 ? '+' : '') + r.move.toFixed(1) + ' pts' + (r.sig ? '' : '<small> within noise</small>') + '</td><td>' + esc(r.do) + (r.cost ? '<small class="sc-cost"><b>Cost watch: ' + esc(r.cost.level.toLowerCase()) + '.</b> ' + esc(r.cost.text) + ' (' + esc(r.cost.who) + ', ' + esc(r.cost.date) + ')</small>' : '') + (function () { var S = window.DMSub && DMSub.get(r.l, r.course); return S ? DMSub.details(S, 'Open: the dishes in ' + r.l.toLowerCase()) : ''; })() + '</td></tr>';
      }).join('') + '</tbody></table></div>';
    }
    V.chips(c.filters, [['Due', 'Decisions and big lines'], ['Grow', 'Grow'], ['Defend', 'Defend'], ['Trim', 'Trim'], ['Core', 'Core'], ['Niche', 'Niche'], ['All', 'All ' + C.rows.length]], cur, function (k) { cur = k; draw(); });
    draw();
    c.setTable([{ l: 'Food group', k: 'l' }, { l: 'Course', k: 'course' }, { l: 'Call', k: 'call' }, { l: 'Share', n: 1, f: function (r) { return r.p + '%'; } }, { l: 'Change (pts)', n: 1, k: 'move' }, { l: 'Clear move', f: function (r) { return r.sig ? 'yes' : 'no'; } }, { l: 'What to do', k: 'do' }, { l: 'Cost watch', f: function (r) { return r.cost ? r.cost.level + ': ' + r.cost.text + ' (' + r.cost.who + ', ' + r.cost.date + ')' : ''; } }], C.rows, 'category-scorecard');
  }

  // ---------- menu audit: what guests ask for against what venues list
  function supplyGap(host, A) {
    // 8 Dec 2026: was a 20-row table where every row read "Gap", with two hair-thin bars. Demand against supply is a
    // correlation question, so it is now a quadrant scatter (FT Visual Vocabulary: "correlation"), with the gaps named.
    var COL = { 'Opportunity': 'var(--v-up)', 'Expected': 'var(--v-s3)', 'Crowded': 'var(--v-down)', 'Specialist': 'var(--v-ns)', 'Not comparable': 'var(--v-ns)' };
    var gaps = A.rows.filter(function (r) { return r.read === 'Opportunity'; }).sort(function (a, b) { return b.demand - a.demand; }), cur = 'All';
    var c = V.card(host, { id: 'menu-gap', claim: gaps.length ? esc(gaps[0].l) + ' leads ' + gaps.length + ' dishes guests want more than menus offer' : 'Menus cover what guests ask for',
      title: 'Each dish: share of guests naming it on its course, against the share of ' + A.n + ' audited menus that list it',
      sub: 'Top left are the opportunities: wanted, on few menus. Top right, the expected dishes. Bottom right, crowded: listed often, named by few. The dashed line is ' + (A.supply || 25) + '% of menus.',
      legend: [['Opportunity: wanted, on few menus', '--v-up'], ['Expected: wanted, on most menus', '--v-s3'], ['Crowded: on many menus, wanted less', '--v-down'], ['Specialist', '--v-ns']], filters: true,
      src: 'Source: Dream Menu interviews, and the published menus of ' + A.n + ' of the most-named venues, read ' + String(A.collected || '').split('-').reverse().join('/') + (A.mapped ? ', dishes matched to the current dish list ' + String(A.mapped).split('-').reverse().join('/') : '') + '. A menu counts once however many versions of a dish it lists; each share is of the menus that print that course. A gap is a dish in the top quarter of demand on its course that fewer than a quarter of menus list.' });
    function draw() {
      var rows = A.rows.filter(function (r) { return r.read !== 'Not comparable' && (cur === 'All' || r.course === cur); });
      c.plot.innerHTML = '';
      var box = h('div'); c.plot.appendChild(box);
      V.responsive(box, function (W) {
        var H = W < 560 ? 340 : 400, m = { t: 14, b: 40, l: 46, r: 16 }, s2 = V.svg(box, W, H, 'Demand against menu supply');
        var ymax = Math.ceil(Math.max.apply(null, rows.map(function (r) { return r.demand; })) / 2) * 2 || 2;
        var x = lin(0, 100, m.l, W - m.r), y = lin(0, ymax, H - m.b, m.t), g = el('g', { class: 'dmv-grid' }, s2);
        [0, 25, 50, 75, 100].forEach(function (t) { el('line', { x1: x(t), x2: x(t), y1: m.t, y2: H - m.b }, g); el('text', { x: x(t), y: H - m.b + 16, 'text-anchor': 'middle' }, s2, t + '%'); });
        for (var t = 0; t <= ymax; t += ymax > 10 ? 4 : 2) { el('line', { x1: m.l, x2: W - m.r, y1: y(t), y2: y(t) }, g); el('text', { x: m.l - 6, y: y(t) + 4, 'text-anchor': 'end' }, s2, t + '%'); }
        el('text', { x: (m.l + W - m.r) / 2, y: H - 4, 'text-anchor': 'middle', fill: 'var(--v-ink2)', 'font-weight': 600 }, s2, 'Share of menus that list it →');
        el('text', { x: 12, y: m.t + (H - m.b - m.t) / 2, 'text-anchor': 'middle', fill: 'var(--v-ink2)', 'font-weight': 600, transform: 'rotate(-90 12 ' + (m.t + (H - m.b - m.t) / 2) + ')' }, s2, 'Share of guests naming it →');
        var sx = x(A.supply || 25);
        el('line', { x1: sx, x2: sx, y1: m.t, y2: H - m.b, stroke: 'var(--v-ink2)', 'stroke-dasharray': '4 4', 'stroke-width': 1.2 }, s2);
        el('text', { x: sx - 8, y: m.t + 12, 'text-anchor': 'end', fill: 'var(--v-up)', 'font-weight': 700 }, s2, '← Gaps');
        var narrow = W < 560;
        el('text', { x: W - m.r - 4, y: m.t + 12, 'text-anchor': 'end', fill: 'var(--v-ink2)', 'font-weight': 700 }, s2, 'Expected');
        if (!narrow) el('text', { x: W - m.r - 4, y: H - m.b - 8, 'text-anchor': 'end', fill: 'var(--v-down)', 'font-weight': 700 }, s2, 'Crowded');
        var pts = rows.slice().sort(function (a, b) { return (a.read === 'Opportunity') - (b.read === 'Opportunity'); });
        pts.forEach(function (r) {
          var col = COL[r.read] || 'var(--v-ns)', big = r.read === 'Opportunity' || r.read === 'Crowded';
          var dot = el('circle', { cx: x(r.menus), cy: y(r.demand), r: big ? 6 : 4.5, fill: col, 'fill-opacity': big ? 0.9 : 0.55, stroke: 'var(--v-ring)', 'stroke-width': 1.2 }, s2);
          V.tip.bind(dot, '<b>' + esc(r.l) + '</b> <span class="k">' + esc(r.course) + '</span><div class="row"><span class="k">Guests naming it</span><span>' + r.demand.toFixed(1) + '%</span></div><div class="row"><span class="k">On menus</span><span>' + r.menus.toFixed(0) + '%</span></div><div class="row"><span class="k">Read</span><span>' + esc(r.read) + '</span></div>' + (r.price ? '<div class="row"><span class="k">Typical price</span><span>£' + r.price.toFixed(2) + '</span></div>' : ''));
        });
        // name the biggest gaps and the most over-supplied, with simple collision avoidance
        var lab = rows.filter(function (r) { return r.read === 'Opportunity'; }).sort(function (a, b) { return b.demand - a.demand; }).slice(0, narrow ? 3 : 6)
          .concat(narrow ? [] : rows.filter(function (r) { return r.read === 'Crowded'; }).sort(function (a, b) { return b.menus - a.menus; }).slice(0, 2)), used = [];
        lab.forEach(function (r) {
          var t = r.l + (cur === 'All' && !narrow ? ' (' + r.course.toLowerCase() + ')' : ''), tw = t.length * 6.2;
          var px = x(r.menus), left = px + 9 + tw > W - m.r, lx = left ? px - 9 : px + 9, ly = y(r.demand) + 4;
          var x0 = function () { return left ? lx - tw : lx; };
          while (used.some(function (u) { return Math.abs(u[1] - ly) < 13 && x0() < u[0] + u[2] && u[0] < x0() + tw; }) && ly < H - m.b - 6) ly += 13;
          if (ly > H - m.b - 6) return;
          used.push([x0(), ly, tw]);
          el('text', { x: lx, y: ly, 'text-anchor': left ? 'end' : 'start', fill: 'var(--v-ink)', 'font-weight': 600, 'font-size': 11.5, class: 'dmv-halo' }, s2, t);
        });
      });
      var top = rows.filter(function (r) { return r.read === 'Opportunity'; }).sort(function (a, b) { return b.demand - a.demand; }).slice(0, 5);
      if (top.length) box.insertAdjacentHTML('afterend', '<p class="au-list"><b>Biggest gaps:</b> ' + top.map(function (r) { return esc(r.l) + ' <span>(' + r.demand.toFixed(1) + '% of guests, on ' + r.menus.toFixed(0) + '% of menus)</span>'; }).join(' · ') + '</p>');
    }
    V.chips(c.filters, [['All', 'Every course'], ['Starter', 'Starters'], ['Main', 'Mains'], ['Side', 'Sides'], ['Dessert', 'Desserts']], cur, function (k) { cur = k; draw(); });
    draw();
    c.setTable([{ l: 'Dish', k: 'l' }, { l: 'Course', k: 'course' }, { l: 'Read', k: 'read' }, { l: 'Guests naming it', n: 1, f: function (r) { return r.demand + '%'; } }, { l: 'On menus', n: 1, f: function (r) { return r.menus + '%'; } }, { l: 'Typical price', n: 1, f: function (r) { return r.price ? '£' + r.price : ''; } }], A.rows, 'menu-audit');
    if (A.prices && A.prices.length) {
      var p = V.card(host, { id: 'menu-price', claim: 'What a course costs at the venues guests name most', title: 'Median printed price by course, with the middle half of prices and the average number of choices', src: 'Source: published menus of ' + A.n + ' venues. Prices as printed, in pounds.' });
      p.plot.innerHTML = '<div class="dx-grid">' + A.prices.map(function (x) { return '<div class="dx-col"><h4>' + esc(x.course) + '<small>' + x.n + ' priced dishes</small></h4><div class="au-big">£' + x.median.toFixed(2) + '</div><p class="au-s">Middle half: £' + x.lo.toFixed(2) + ' to £' + x.hi.toFixed(2) + '<br>' + x.count + ' choices on an average menu</p></div>'; }).join('') + '</div>';
      p.setTable([{ l: 'Course', k: 'course' }, { l: 'Median price', n: 1, k: 'median' }, { l: 'Lower quartile', n: 1, k: 'lo' }, { l: 'Upper quartile', n: 1, k: 'hi' }, { l: 'Choices per menu', n: 1, k: 'count' }], A.prices, 'menu-prices');
    }
  }

  // ------------------------------------------------------------------ same season, year on year (partner, 8 Dec 2026)
  function season(host, D) {
    var rows = (D.season || []).slice(); if (!rows.length) return;
    var hold = rows.filter(function (r) { return /^Holds/.test(r.verdict); }).length;
    var span = function (q) { if (q.indexOf('-Q') < 0) return q; var p = q.split('-Q'); return ['', 'Jan to Mar', 'Apr to Jun', 'Jul to Sep', 'Oct to Dec'][+p[1]] + ' ' + p[0]; };
    var c = V.card(host, { id: 'tr-season', claim: hold + ' of ' + rows.length + ' clear moves hold up season for season', title: 'Each clear move, headline against the same quarter a year apart (' + span(rows[0].q0) + ' against ' + span(rows[0].q1) + ')',
      sub: 'The early quarters are autumn and winter answers and the recent ones mostly spring and summer, so a winter dish can look as if it is falling when only the season changed. A hollow ring is the headline move; the filled dot is the change between the same months a year apart (September to December), both weighted to the same respondent mix. Where the two sit on the same side of zero, the move is not a season effect.',
      src: src(D) + ' Same-season figures: the latest quarter with answers against the same quarter a year earlier.', fresh: ['interviews'], csv: 'dream-menu-season-check',
      legend: [['Holds', '--v-up'], ['Holds, smaller', '--v-s3'], ['Mostly season mix', '--v-ns'], ['Reverses', '--v-down']] });
    var COL = { 'Holds': 'var(--v-up)', 'Holds, smaller': 'var(--v-s3)', 'Mostly season mix': 'var(--v-ns)', 'Reverses': 'var(--v-down)' };
    V.responsive(c.plot, function (W) {
      var narrow = W < 560, rowH = narrow ? 44 : 30, m = { t: 26, b: 30, l: narrow ? 12 : 232, r: narrow ? 100 : 76 }, H = m.t + m.b + rows.length * rowH;
      var s = V.svg(c.plot, W, H, 'Clear moves, headline against same season');
      var mx = Math.max(2, Math.ceil(Math.max.apply(null, rows.map(function (r) { return Math.max(Math.abs(r.move), Math.abs(r.yoy)); })) / 2) * 2);
      var x = lin(-mx, mx, m.l, W - m.r), g = el('g', { class: 'dmv-grid' }, s);
      [-mx, -mx / 2, 0, mx / 2, mx].forEach(function (t) { el('line', { x1: x(t), x2: x(t), y1: m.t - 6, y2: H - m.b }, g); el('text', { x: x(t), y: H - m.b + 18, 'text-anchor': 'middle' }, s, (t > 0 ? '+' : t < 0 ? '−' : '') + Math.abs(t) + ' pts'); });
      el('line', { x1: x(0), x2: x(0), y1: m.t - 8, y2: H - m.b, stroke: 'var(--v-ink2)', 'stroke-width': 1.5 }, s);
      el('text', { x: x(0) - 8, y: m.t - 12, 'text-anchor': 'end', fill: 'var(--v-ink2)', 'font-weight': 600 }, s, '← chosen less');
      el('text', { x: x(0) + 8, y: m.t - 12, fill: 'var(--v-ink2)', 'font-weight': 600 }, s, 'chosen more →');
      rows.forEach(function (r, i) {
        var y = m.t + i * rowH + (narrow ? rowH - 12 : rowH / 2), col = COL[r.verdict] || 'var(--v-ns)', lab = r.l + (r.level === 'Group' ? ' (group)' : '') + ', ' + r.course.toLowerCase();
        if (narrow) el('text', { x: m.l, y: y - 14, fill: 'var(--v-ink)', 'font-weight': 600, stroke: 'var(--v-card, #fff)', 'stroke-width': 5, 'paint-order': 'stroke', 'stroke-linejoin': 'round' }, s, lab);
        else el('text', { x: m.l - 12, y: y + 4, 'text-anchor': 'end', fill: 'var(--v-ink)', 'font-weight': 600 }, s, lab);
        el('line', { x1: x(r.move), x2: x(r.yoy), y1: y, y2: y, stroke: col, 'stroke-width': 2.5, 'stroke-linecap': 'round', opacity: 0.55 }, s);
        el('circle', { cx: x(r.move), cy: y, r: 6, fill: 'var(--v-card, #fff)', stroke: col, 'stroke-width': 2.5 }, s);
        el('circle', { cx: x(r.yoy), cy: y, r: 6, fill: col, stroke: 'var(--v-ring)', 'stroke-width': 1.5 }, s);
        el('text', { x: W - m.r + 8, y: y + 4, fill: col, 'font-weight': 700, 'font-size': 11.5 }, s, r.verdict.replace('Mostly season mix', 'Season mix'));
        var hit = el('rect', { x: 0, y: y - rowH / 2, width: W, height: rowH, fill: 'transparent' }, s);
        V.tip.bind(hit, '<b>' + esc(lab) + '</b><div class="row"><span class="k">Headline move</span><span>' + pp(r.move) + '</span></div><div class="row"><span class="k">' + span(r.q0) + '</span><span>' + r.s0.toFixed(1) + '% of ' + r.n0 + '</span></div><div class="row"><span class="k">' + span(r.q1) + '</span><span>' + r.s1.toFixed(1) + '% of ' + r.n1 + '</span></div><div class="row"><span class="k">Same season</span><span>' + pp(r.yoy) + (r.p < 0.05 ? ' (beyond chance)' : '') + '</span></div><div class="row"><span class="k">Verdict</span><span>' + esc(r.verdict) + '</span></div>');
      });
    });
    c.setTable([{ l: 'Clear move', f: function (r) { return r.l + (r.level === 'Group' ? ' (group)' : ''); } }, { l: 'Course', k: 'course' }, { l: 'Headline change, pts', k: 'move', n: 1 },
      { l: span(rows[0].q0) + ' %', k: 's0', n: 1 }, { l: span(rows[0].q1) + ' %', k: 's1', n: 1 }, { l: 'Same-season change, pts', k: 'yoy', n: 1 }, { l: 'p', k: 'p' }, { l: 'Verdict', k: 'verdict' }], rows);
  }

  function start() {
    var P = window.DM_TRENDP, X = window.DM_TRENDX, g = function (id) { return document.getElementById(id); };
    if (X || window.DM_INTEL) document.documentElement.classList.add('dm-partner');
    var F = X || P;
    if (F && g('th-find')) findings(g('th-find'), F);
    if (window.DM_MIX && g('th-demand')) demandMix(g('th-demand'), window.DM_MIX);
    if (window.DM_AUDIT && g('th-audit')) supplyGap(g('th-audit'), window.DM_AUDIT);
    if (window.DM_CATS && g('th-cats')) scorecard(g('th-cats'), window.DM_CATS);
    if (P && g('th-churn')) { churn(g('th-churn'), P); if (X) { flows(g('th-churn'), X); season(g('th-churn'), X); } }
    if (P && g('th-conc')) { conc(g('th-conc'), P); if (X) mix(g('th-conc'), X); }
    if (P && g('th-life')) { stageBar(g('th-life'), P); staples(g('th-life'), P); if (X) { board(g('th-life'), X); slope(g('th-life'), X); } }
    // 8 Dec 2026: pages without the life-cycle section can still hold the board or then-and-now in a slot (reference drop-downs)
    else if (X) { var slot = document.createElement('div');
      if (document.querySelector('[data-card="tr-board"]')) board(slot, X);
      if (document.querySelector('[data-card="tr-slope"]')) slope(slot, X); }
    if (X && g('th-fan')) fans(g('th-fan'), X);
    if (window.DM_DRINKS && g('th-drinks')) drinks(g('th-drinks'), window.DM_DRINKS);
    var BX = window.DM_BENCHX, BP = window.DM_BENCHP;
    if ((BX || BP) && g('th-bench')) bench(g('th-bench'), BX || BP, !!BX);
    if ((X || P) && g('th-weight')) weighting(g('th-weight'), X || P);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();

  window.DMT = { bench: bench, findings: findings, churn: churn, conc: conc, stageBar: stageBar, staples: staples, flows: flows, slope: slope, mix: mix, board: board, fans: fans, wrapText: wrapText };
})();
