/* dmviz.js: small chart toolkit for Dream Menu analysis pages. No dependencies.
   Every chart sits in a card with: an action title, optional filters, a table view, CSV download,
   a source line and a "Data to ... · Updated ..." stamp (from dm-fresh.js). */
(function () {
  'use strict';
  var NS = 'http://www.w3.org/2000/svg';
  var ICON = {
    table: '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 3h12v10H2zM2 6.5h12M2 10h12M6.5 3v10" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>',
    csv: '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 2v8m0 0-3-3m3 3 3-3M3 12.5h10" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    link: '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M6.5 9.5l3-3M7 4.5l1-1a2.5 2.5 0 0 1 3.5 3.5l-1 1M9 11.5l-1 1A2.5 2.5 0 0 1 4.5 9l1-1" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>'
  };

  function el(tag, attrs, parent, text) {
    var n = document.createElementNS(NS, tag);
    if (attrs) for (var k in attrs) if (attrs[k] !== undefined && attrs[k] !== null) n.setAttribute(k, attrs[k]);
    if (text !== undefined) n.textContent = text;
    if (parent) parent.appendChild(n);
    return n;
  }
  function h(tag, cls, html) { var n = document.createElement(tag); if (cls) n.className = cls; if (html !== undefined) n.innerHTML = html; return n; }
  function esc(s) { return String(s === undefined || s === null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function lin(d0, d1, r0, r1) { var k = (r1 - r0) / ((d1 - d0) || 1); var f = function (v) { return r0 + (v - d0) * k; }; f.inv = function (p) { return d0 + (p - r0) / k; }; return f; }
  function nice(lo, hi, n) {
    var span = hi - lo || 1, step = Math.pow(10, Math.floor(Math.log10(span / (n || 5)))), err = (n || 5) / span * step;
    if (err <= 0.15) step *= 10; else if (err <= 0.35) step *= 5; else if (err <= 0.75) step *= 2;
    var a = Math.floor(lo / step) * step, b = Math.ceil(hi / step) * step, t = [];
    for (var v = a; v <= b + step / 2; v += step) t.push(+v.toFixed(10));
    return { lo: a, hi: b, ticks: t, step: step };
  }
  function fmt(v, d) { if (v === null || v === undefined || isNaN(v)) return '–'; return (+v).toLocaleString('en-GB', { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 }); }
  function pp(v, d) { if (v === null || v === undefined) return '–'; d = d === undefined ? 1 : d; return (v > 0 ? '+' : v < 0 ? '−' : '±') + Math.abs(v).toFixed(d) + ' pts'; }
  function css(name) { return getComputedStyle(document.documentElement).getPropertyValue(name).trim(); }

  // ---------- tooltip
  var tipEl;
  function tip() { if (!tipEl) { tipEl = h('div', 'dmv-tip'); tipEl.setAttribute('role', 'status'); document.body.appendChild(tipEl); } return tipEl; }
  function showTip(evt, html) {
    var t = tip(); t.innerHTML = html; t.classList.add('on');
    var x, y;
    if (evt && evt.clientX !== undefined && (evt.clientX || evt.clientY)) { x = evt.clientX; y = evt.clientY; }
    else if (evt && evt.target && evt.target.getBoundingClientRect) { var r = evt.target.getBoundingClientRect(); x = r.left + r.width / 2; y = r.top; }
    var w = t.offsetWidth, hh = t.offsetHeight, vw = window.innerWidth;
    var left = Math.min(Math.max(8, x + 14), vw - w - 8), top = y - hh - 12;
    if (top < 8) top = y + 18;
    t.style.left = left + 'px'; t.style.top = top + 'px';
  }
  function hideTip() { if (tipEl) tipEl.classList.remove('on'); }
  function bindTip(node, html) {
    node.classList.add('dmv-hit');
    node.setAttribute('tabindex', '0');
    var f = typeof html === 'function' ? html : function () { return html; };
    node.addEventListener('mousemove', function (e) { showTip(e, f()); });
    node.addEventListener('mouseleave', hideTip);
    node.addEventListener('focus', function (e) { showTip(e, f()); });
    node.addEventListener('blur', hideTip);
    node.addEventListener('touchstart', function (e) { var t = e.touches[0]; showTip({ clientX: t.clientX, clientY: t.clientY }, f()); }, { passive: true });
  }
  document.addEventListener('scroll', hideTip, { passive: true });
  document.addEventListener('touchstart', function (e) { if (!e.target.closest || !e.target.closest('.dmv-hit')) hideTip(); }, { passive: true });

  // ---------- CSV
  function csv(name, cols, rows) {
    var q = function (v) { v = v === null || v === undefined ? '' : String(v); return /[",\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v; };
    var body = [cols.map(function (c) { return q(c.l || c); }).join(',')].concat(rows.map(function (r) { return cols.map(function (c) { return q(typeof c === 'string' ? r[c] : (c.csv ? c.csv(r) : r[c.k])); }).join(','); })).join('\n');
    var blob = new Blob(['﻿' + body], { type: 'text/csv;charset=utf-8' });
    var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name + '.csv';
    document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 500);
  }


  // ---------- "How to read this" notes, one per chart id (kept short: what it shows, how to read, one caution)
  // A plain name for every chart, shown above its headline finding, so readers know exactly what they are looking at (2 Dec 2026)
  var LABEL = { "city-index": "City index: which dishes each city names more", "agreement": "Guests and critics: share of top venues with a guide award", "concentration": "Venue concentration: share of mentions by top venues", "champions": "Word-of-mouth favourites with no guide award", "award-favourites": "Award winners guests name most", "settled": "Course agreement: share held by the top three food groups", "demand-mix": "Demand by course: share of answers by food group", "menu-gap": "Menu gap: guest demand against what menus list", "menu-price": "Menu prices: median price by course", "sell": "Where to sell it: venues to call by range", "rep-sheet": "Rep sheet: every venue to call", "new-leads": "New openings to call", "cat-score": "Category scorecard: grow, defend, trim, core or niche", "tr-churn": "Course change against chance", "tr-conc": "Favourites over time: top five share by quarter", "tr-stages": "Dish life cycle: emerging, growing, established, fading", "tr-staples": "Staples: dishes that hold their share", "tr-flows": "Where the share went: food groups gaining and losing", "tr-season": "Season check: each clear move against the same months a year apart", "tr-weight": "Who was asked: respondent mix by quarter and the weighting", "tr-slope": "Then and now: dish share, earlier against recent quarters", "tr-mix": "Course mix by quarter", "tr-board": "Life-cycle board: every tracked dish", "tr-fan": "Forecast: dish projections three quarters ahead", "bm-board": "Benchmarks: Dream Menu against outside research", "dr-soft": "Drinks baseline: soft drinks", "dr-alc": "Drinks baseline: alcoholic drinks and alcohol-free", "matrix": "Momentum matrix: size against growth", "confidence": "Confidence ranges: which moves are real", "trend-wall": "Trend wall: every food group by quarter", "dish-heat": "Dish heat map: each dish against its own average", "segments": "Who buys: top items by guest group", "opportunity": "Opportunity score: a score out of 10 for every dish and drink", "pressure-gap": "Operator pulse: pressures against actions", "trade-call": "Operator pulse: trading outlook" };
  var INFO = {
    'city-index': 'Pick a dish and read across. Use the key above the table: cells towards the "bigger share" end mean that city names the dish more than the panel as a whole does, cells towards the other end less, and neutral cells are about average. Because every cell is a share of that city’s own mentions, a city with 40 interviews compares fairly with one that has 600.\nCaution: greyed cells rest on fewer than five mentions. Treat them as a hint, not a finding.',
    'agreement': 'Each bar takes the venues guests name most, from the top 10 out to every venue, and shows the share holding at least one guide award. Bars that fall from left to right mean guests and critics agree most about the very top places.\nCaution: "no award" means no award in the guides we track, not a judgement on quality.',
    'concentration': 'Read along the curve: at any point across, it tells you what share of all mentions goes to that top slice of venues. The steeper the early rise, the more guests pile onto the same few places.\nUse it to judge how hard it is for a new venue to be noticed.',
    'champions': 'These are the places guests name most that the big guides leave out. The bar is the number of times guests named each venue.\nUse it to find word-of-mouth favourites before the guides do. Small counts are normal here: two or three mentions is already notable.',
    'award-favourites': 'Award-holding venues, ranked by how often guests name them. The bar is the number of mentions.\nRead it as the places where public opinion and critical opinion meet.',
    'settled': 'Each bar is one course. The taller the bar, the more of its answers go to just three food groups, so the more guests agree on what that course should be.\nUse it to see where a menu must play safe (tall bars) and where there is room to stand out (short bars).',
    'demand-mix': 'One panel per course. Each bar is a food group’s share of that course’s answers, so the panels compare fairly even though courses get different numbers of answers. The top bar in each panel is the group to lead with.\nGroups outside the top six are not shown, so the bars do not add up to 100%.',
    'menu-gap': 'Two different measures side by side. "Guests naming it" is the share of guests whose dream answer for that course is this dish. "On menus" is the share of audited menus printing that course that list it (a menu with no dessert list is left out of the dessert figures). Both bars are drawn on the same scale, so equal lengths mean equal shares. An Opportunity is a dish in the top quarter of its course for demand that fewer than one menu in four lists; Crowded is a dish in the lower half for demand that one menu in four or more lists; Expected dishes are wanted and widely listed; Specialist dishes are wanted by few and listed by few.\nThe audit covers the venues guests name most, not the whole market, and menus change: check the date in the source line. A guest who says "steak" is counted as served by any steak on the menu. "Other pasta" is not compared, because on menus it takes in every pasta dish. Sunday roasts rarely appear on an evening menu, so their low figure is partly the choice of menu read.',
    'menu-price': 'The median is the middle printed price for the course across the audited menus; the middle half is the range that half of all prices fall inside.\nThese are the venues guests name most, which skew above the market average.',
    'sell': 'One row per Scottish venue guests have named at least twice. Pick a range: venues are ranked by how often guests name them for dishes in that range that are worth backing (Back counts most, then Watch, then dishes in a food group to grow). The first dish is the one to open with; Watch out lists anything falling there.\nUse it as a call list, not a market share. It shows proven demand at the venue, not who supplies it, and a venue named twice is a lead, not a certainty.',
    'rep-sheet': 'Every Scottish venue guests have named at least twice, ranked for the range you pick. Tick the venues that already buy from you; the ticks stay in this browser.\nUse it as a call list, not a market share: it shows proven demand at the venue, not who supplies it.',
    'cat-score': 'One row per food group in each course. Share is how much of the course’s demand it holds; change is how that share has moved since late 2025. A call is only Grow, Defend or Trim when the move passes a significance test; otherwise the group is Core (large) or Niche (small).\nUse the filter to see one call at a time. This is guest demand, not sales: read it beside your own sell-out data.',
    'tr-churn': 'Each dot is how much of a course has changed food group since late 2025. The grey band is how much change you would see from chance alone if nothing had really moved. A dot inside the band is noise; a dot clearly to its right is a real shift.\nThe further right, the more that course is being rewritten.',
    'tr-conc': 'Each line follows the share taken by a course’s five favourite dishes, quarter by quarter. Rising means tastes are narrowing onto the same favourites; falling means guests are spreading out to other dishes.\nCaution: where the shaded bands of two quarters overlap, the difference between them could be chance.',
    'tr-stages': 'Each bar splits a course’s 14 most-named dishes into life-cycle stages, from rising to fading. A dish only counts as rising or fading if its move passes a statistical test; otherwise it sits in "no clear pattern".\nA course with many staples is stable; one with many risers and faders is in flux.',
    'tr-staples': 'Each line runs from a dish’s lowest to its highest quarterly share, and the dot is its share overall. A short line means the dish barely moves from quarter to quarter.\nThese are the dishes to keep on a menu while other courses change.',
    'tr-flows': 'Pick a course. Bars to the left are food groups that lost share; bars to the right gained it. Losses and gains always balance.\nCaution: these are shifts between two sets of interviews, not individual guests changing their minds. Only solid bars are clear moves.',
    'tr-slope': 'Each line joins a dish’s share in the earlier quarters (left) to the recent ones (right). Steeper means bigger change. Coloured lines passed a significance test; grey lines did not.\nStart with the coloured lines: they are the moves worth acting on.',
    'tr-mix': 'Each bar is one quarter, split into the five biggest food groups, so every bar adds to 100%. Watch how the size of one colour changes from bar to bar.\nCaution: faded bars have few answers and can swing on a handful of interviews.',
    'tr-board': 'Every tracked dish, filed under the stage its share pattern fits best. The tiny chart beside each dish shows its share each quarter.\nRead it as a portfolio: protect staples, trial risers, and plan an exit for faders.',
    'tr-fan': 'The solid line is what has happened; the dashed line is where the recent trend points; the shaded fan is a sensible planning range around it. The fan widens because the further ahead you look, the less certain the path.\nUse the range for stock and range decisions, never the single line.',
    'bm-board': 'Each card sets a Dream Menu figure beside published research on the same topic. "Agrees" means the same direction or a similar picture. "Local insight" means the two differ for a reason the card explains, usually because Dream Menu hears from food-led guests and the trade, who lead the wider public.\nOutside figures measure different people and things (all adults, sales, menus), so they are compared on direction and rough level only, and never mixed into Dream Menu data.',
    'dr-soft': 'Each bar is the share of soft drink answers in that group; the thin line is the range the true share very likely sits in. Narrow lines mean a firm figure.\nCaution: this series only started in late August 2026, so it shows levels, not trends yet.',
    'dr-alc': 'Each bar is the share of alcoholic drink answers in that group; the thin line is the range the true share very likely sits in. "Alcohol-free instead" counts guests who chose not to drink.\nCaution: this series only started in late August 2026, so it shows levels, not trends yet.',
    'matrix': 'Across = how big a dish is (its share of answers). Up = how fast that share is growing. Bigger bubbles have more answers behind them.\nTop right: big and growing, back it. Top left: small but rising, the next staples. Bottom right: big but slipping, review it.',
    'confidence': 'Each dot is the best estimate of how much a dish’s share changed. The line around it is the range the true change very likely sits in.\nThe rule is simple: if the line crosses zero, the change could be chance. Act only on lines that sit wholly to one side.',
    'trend-wall': 'One small chart per food group, all on the same scale within a cell, so shapes compare at a glance. The shaded area marks the recent quarters used in the test; a coloured frame means the move is clear.\nScan for frames first, then check the detail in the other partner chapters.',
    'dish-heat': 'Each row is a dish and each column a quarter. Colour compares the dish only with its own average, so a small dish having a strong quarter shows up as clearly as a big one.\nUse it to spot specials worth trying. Caution: hatched columns have few answers.',
    'segments': 'Each column is one group of guests, with its six most-named items as a share of that group’s answers. Compare the same item across columns to see who wants it most.\nUse it to plan a range for the customer you sell to rather than the average guest.',
    'opportunity': 'One score out of 10 per dish or drink, combining how big it is, how fast it is moving, how firm the evidence is and how crowded the field is. Back = act now, Watch = promising, Review = losing ground.\nThe score is a way to rank a shortlist, not a forecast of sales.',
    'pressure-gap': 'For each pressure, the first bar is the share of operators feeling it and the second the share taking the action that answers it. A big gap between the two is unmet need.\nThat gap is where a supplier can offer help.',
    'trade-call': 'Each bar is all operator answers, split from "much worse" on the left to "much better" on the right. More of the bar to the right of the line means more optimism.\nCompare the rows to see whether the mood has improved on last year.'
  };

  function info(t) {
    if (!t) return '';
    return '<details class="vinfo"><summary><span class="vi-i" aria-hidden="true">i</span>How to read this</summary><div class="vi-b">' +
      t.split('\n').map(function (p) { return '<p>' + p + '</p>'; }).join('') + '</div></details>';
  }

  // ---------- chart insights (7 Dec 2026): key reads, recommendations by audience, a playbook lens and a tip under
  // every chart that has a data table. Computed from the chart's own table; values quoted as the table shows them.
  // Signed out (no partner data file), the readings and recommendations are not drawn: a greyed, locked line says how
  // many there are and who they are for, and only the playbook lesson and its tip (public words) show.
  var LOCKI = '<svg viewBox="0 0 16 16" width="13" height="13" aria-hidden="true"><path fill="currentColor" d="M4 7V5a4 4 0 1 1 8 0v2h1v8H3V7h1Zm2 0h4V5a2 2 0 1 0-4 0v2Z"/></svg>';
  var TOPICS = [
    [/dessert|pudding|tiramisu|cheesecake|toffee|ice cream|gelato|sweet/, 'Bakery, desserts and puddings', 'dessert', 'last'],
    [/drink|cocktail|wine|beer|cider|spirit|whisky|gin\b|lager|alcohol-free|soft drink|irn|fizz/, 'Beer, wine and spirits', 'bar', 'dots'],
    [/seafood|scallop|oyster|fish|langoustine|prawn|crab|mussel|shellfish|cullen/, 'Fish and seafood', 'seafood', 'remembered'],
    [/steak|grill|burger|beef|meat|chicken|lamb|pork/, 'Meat and poultry', 'grill', 'value'],
    [/\bside|chips|fries|potato|greens|vegetable|salad/, 'Potatoes, vegetables and salad', 'sides', 'people'],
    [/pasta|italian|pizza|curry|indian|asian|ramen|noodle|thai|japanese|sushi|mediterranean|mexican/, 'World foods, pasta and rice', 'world', 'essential']];
  var THEMES = [
    [/price|cost|£|supplier|energy|labour|staff|rates|margin|pressure/, 'discipline', ['Operators', 'Protect the dishes guests remember first when costs bite; cut what they do not notice.', 0]],
    [/trade|chef|critic|industry|creators|enthusiasts|who wants/, 'people', ['Marketing', 'Test menus on guests, not on the trade: the groups dream of different dishes.', 0]],
    [/city|cities|market|glasgow|edinburgh|neighbourhood|district/, 'recommend', ['Operators', 'Lead with the dish your city over-orders: it is the one locals already go out for.', 0]],
    [/trend|rise|rising|fall|falling|forecast|move|life cycle|quarter/, 'dots', ['Category buyers', 'Add the clear movers to the quarterly watch list and recheck them when the next quarter lands.', 1]],
    [/venue|owner|owns|recommend|favourite|signature|named/, 'recommend', ['Operators', 'Pick one dish to be known for and make it the one guests would send a friend for.', 0]],
    [/menu|course|demand|staple|list/, 'essential', ['Operators', 'Check your menu against the dishes guests ask for most before adding anything new.', 0]]];
  function num(t) { var m = String(t).replace(/,/g, '').replace(/−/g, '-').match(/^[^\d-]{0,2}(-?\d+(\.\d+)?)/); return m ? parseFloat(m[1]) : NaN; }
  function unitOf(t) { t = String(t); return t.indexOf('%') > -1 ? '%' : t.indexOf('£') > -1 ? '£' : ''; }
  var PER = /(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|20\d\d|earl(y|ier)|recent|later|before|after|then|now|q[1-4])/i;
  // 8 Dec 2026: a value keeps its unit even when the table cell carries it only in the column header
  function withUnit(t, hd) {
    t = String(t); if (/[%£]/.test(t)) return t;
    if (/%|share|rate|penetration/i.test(hd)) return t + '%';
    if (/price|£|cost|spend/i.test(hd)) return '£' + t;
    var m = String(hd).match(/mentions|answers|guests|venues|menus|dishes|times named|interviews|picks/i);
    return m ? t + ' ' + m[0].toLowerCase() : t;
  }
  function analyse(text, head, rows) {
    var reads = [], recs = [], neg = /gone|fatigue|hype|tired|overdone|worst|divisive/i.test(text);
    if (head.length >= 2 && rows.length >= 2) {
      var labs = rows.map(function (r) { return String(r[0]); });
      var cols = [];
      for (var j = 1; j < head.length; j++) {
        if (/^(p\b|p against|clear|rank|n$)/i.test(head[j]) || /change/i.test(head[j])) continue;
        var v = rows.map(function (r) { var t = String(r[j] == null ? '' : r[j]); return t.length <= 14 && (t.match(/\d+(\.\d+)?/g) || []).length === 1 ? num(t) : NaN; });
        var ok = v.filter(function (x) { return !isNaN(x); });
        if (ok.length >= Math.max(2, rows.length * 0.7)) cols.push(j);
      }
      var per = cols.filter(function (j) { return PER.test(head[j]) && !/low|high|range|lower|upper|band/i.test(head[j]); });   // 8 Dec 2026: a forecast band is not a move
      var dem = cols.filter(function (j) { return /^(demand|share of answers|share|guests|answers)$/i.test(head[j]); })[0];
      var sup = cols.filter(function (j) { return /on menus|menu/i.test(head[j]); })[0];
      var val = function (i, j) { return num(rows[i][j]); }, raw = function (i, j) { return withUnit(rows[i][j], head[j]); };
      if (dem != null && sup != null && dem !== sup) {
        var g = [];
        rows.forEach(function (r, i) { var a = val(i, dem), b = val(i, sup); if (!isNaN(a) && b > 0) g.push([labs[i], a / b, raw(i, dem), raw(i, sup), a > b, a, b]); });
        if (g.length >= 3) {
          // 8 Dec 2026: compare ranks, not a ratio of two different scales (which always crowned the rarest dish)
          var rk = function (k) { var o = g.map(function (_, i) { return i; }).sort(function (x, y) { return g[x][k] - g[y][k]; }), r = []; o.forEach(function (i, p) { r[i] = p / (g.length - 1); }); return r; };
          var rd = rk(5), rs = rk(6), ui = -1, oi = -1;
          g.forEach(function (_, i) { if (rd[i] >= 0.5 && (ui < 0 || rd[i] - rs[i] > rd[ui] - rs[ui])) ui = i; if (rd[i] < 0.5 && (oi < 0 || rs[i] - rd[i] > rs[oi] - rd[oi])) oi = i; });
          var u = g[ui < 0 ? 0 : ui], ov = g[oi < 0 ? g.length - 1 : oi];
          reads.push('Biggest gap for its demand: <b>' + esc(u[0]) + '</b>, ' + esc(u[2]) + ' of answers, among the most named here, but on only ' + esc(u[3]) + ' of menus.');
          reads.push('Most over-listed: <b>' + esc(ov[0]) + '</b>, on ' + esc(ov[3]) + ' of menus though only ' + esc(ov[2]) + ' of answers name it.');
          recs.push(['Sales teams', 'Pitch ' + esc(u[0]) + ' to the venues that do not list it yet: it ranks high on demand and low on menus.', 1]);
          recs.push(['Operators', 'If ' + esc(ov[0]) + ' is on your menu, check it earns its place.', 1]);
        }
      } else if (per.length >= 2) {
        var a = per[0], b = per[per.length - 1], mv = [];
        // 8 Dec 2026: where the table carries a p-value or a "clear" column, only a clear move earns a recommendation
        var pj = head.findIndex(function (hd) { return /^p$|^p against|^clear/i.test(String(hd).trim()); });
        var isClear = function (i) { if (pj < 0) return null; var t = String(rows[i][pj] == null ? '' : rows[i][pj]).trim(); if (/^(yes|clear|true|✓)/i.test(t)) return true; if (/^(no|false|–|-)?$/i.test(t) && !/^p/i.test(head[pj])) return false; var pv = num(t); return isNaN(pv) ? null : pv < 0.05; };
        rows.forEach(function (r, i) { var x = val(i, a), y = val(i, b); if (!isNaN(x) && !isNaN(y)) mv.push([labs[i], y - x, raw(i, a), raw(i, b), isClear(i)]); });
        if (mv.length >= 2) {
          mv.sort(function (p, q) { return q[1] - p[1]; });
          var up = mv[0], dn = mv[mv.length - 1], pu = unitOf(up[2]) === '%' ? ' pts' : '';
          var sigKnown = mv.some(function (m) { return m[4] != null; });
          if (sigKnown) {
            var cu = mv.filter(function (m) { return m[4] && m[1] > 0; })[0], cd = mv.filter(function (m) { return m[4] && m[1] < 0; }).pop();
            if (cu) { reads.push('Biggest clear gain: <b>' + esc(cu[0]) + '</b>, ' + esc(cu[2]) + ' to ' + esc(cu[3]) + ' (+' + cu[1].toFixed(1) + pu + ').'); if (!neg) recs.push(['Sales teams', 'Open conversations with ' + esc(cu[0]) + ': the biggest clear gain here.', 1]); }
            else if (up[1] > 0) reads.push('Nothing here rose clearly. The biggest rise, <b>' + esc(up[0]) + '</b> (+' + up[1].toFixed(1) + pu + '), is within the noise.');
            if (cd) { reads.push('Biggest clear fall: <b>' + esc(cd[0]) + '</b>, ' + esc(cd[2]) + ' to ' + esc(cd[3]) + ' (−' + Math.abs(cd[1]).toFixed(1) + pu + ').'); recs.push(['Category buyers', 'Review range depth and promotions on ' + esc(cd[0]) + '.', 1]); }
            else if (dn[1] < 0) reads.push('Nothing here fell clearly. The biggest drop, <b>' + esc(dn[0]) + '</b> (−' + Math.abs(dn[1]).toFixed(1) + pu + '), is within the noise.');
          } else {
          if (up[1] > 0) { reads.push('Biggest gain: <b>' + esc(up[0]) + '</b>, ' + esc(up[2]) + ' to ' + esc(up[3]) + ' (+' + up[1].toFixed(1) + pu + ').'); if (!neg) recs.push(['Sales teams', 'Open conversations with ' + esc(up[0]) + ': the biggest gain here.', 1]); }
          if (dn[1] < 0) { reads.push('Biggest fall: <b>' + esc(dn[0]) + '</b>, ' + esc(dn[2]) + ' to ' + esc(dn[3]) + ' (−' + Math.abs(dn[1]).toFixed(1) + pu + ').'); recs.push(['Category buyers', 'Review range depth and promotions on ' + esc(dn[0]) + '.', 1]); }
          }
        }
      } else if (cols.length && (dem != null || cols.length === 1) && !head.some(function (hd, j) {
          // 8 Dec 2026: no leader read across courses (steak against tiramisu) or on a guessed column
          return /^course$/i.test(hd) && new Set(rows.map(function (r) { return r[j]; })).size > 1; })) {
        var jj = dem != null ? dem : cols[0], pts = [];
        rows.forEach(function (r, i) { var x = val(i, jj); if (!isNaN(x) && !/^(total|all\b|overall|average)/i.test(labs[i])) pts.push([labs[i], x, raw(i, jj)]); });
        var shift = /gave way|share went|gains and losses|lost|fell|falling|fading|earlier to recent|moved|shift/i.test(text), money = unitOf(pts.length ? pts[0][2] : '') === '£';
        var uniq = pts.length === new Set(pts.map(function (p) { return p[0]; })).size;
        var hasMove = head.some(function (hd) { return /change|move|momentum|growth|trend/i.test(hd); });
        if (pts.length >= 2 && uniq && !pts.every(function (p) { return /^[\d.]+%?$/.test(p[0]); })) {
          pts.sort(function (p, q) { return q[1] - p[1]; });
          var l1 = pts[0], l2 = pts[1], ratio = l2[1] > 0 ? l1[1] / l2[1] : 0;
          if (shift) { /* a change chart: the text above names the move; a leader ratio says nothing */ }
          else if (l1[1] > 0 && ratio >= 1.15) reads.push('<b>' + esc(l1[0]) + '</b> ' + (money ? 'is the highest at ' : 'leads with ') + esc(l1[2]) + ', ' + ratio.toFixed(1) + '× ' + esc(l2[0]) + ' (' + esc(l2[2]) + '), the next' + (money ? ' highest.' : '.'));
          else if (l1[1] > 0) reads.push('<b>' + esc(l1[0]) + '</b> and <b>' + esc(l2[0]) + '</b> are close: ' + esc(l1[2]) + ' against ' + esc(l2[2]) + '.');
          var tot = pts.reduce(function (s, p) { return s + p[1]; }, 0);
          if (pts.length >= 5 && unitOf(l1[2]) === '%' && tot >= 95 && tot <= 105) {
            var t3 = pts[0][1] + pts[1][1] + pts[2][1];
            reads.push('The top three take ' + (100 * t3 / tot).toFixed(1) + '% of the total; the other ' + (pts.length - 3) + ' share ' + (100 - 100 * t3 / tot).toFixed(1) + '%.');
          }
          if (pts.length >= 4 && !shift) reads.push('Range: from ' + esc(l1[2]) + ' (' + esc(l1[0]) + ') down to ' + esc(pts[pts.length - 1][2]) + ' (' + esc(pts[pts.length - 1][0]) + ').');
          var items = /dish|drink|dessert|side|main|starter|group|type|category|item|cuisine/i.test(head[0]);
          if (shift || money || hasMove) { /* a shift, price or momentum chart: the leader's size is not a buying signal */ }
          else if (items && neg) recs.push(['Operators', 'Handle ' + esc(l1[0]) + ' with care: it tops a list guests are tiring of.', 1]);
          else if (items && ratio >= 1.5) { recs.push(['Category buyers', 'Build range depth around ' + esc(l1[0]) + ': ' + ratio.toFixed(1) + '× the next choice.', 1]); recs.push(['Operators', 'Get ' + esc(l1[0]) + ' right every time before adding variety.', 1]); }
          else if (items && ratio < 1.15 && l1[1] > 0) recs.push(['Operators', 'Offer ' + esc(l1[0]) + ' and ' + esc(l2[0]) + ' side by side and let sales choose.', 1]);
        }
      }
    }
    var lt = text.toLowerCase(), lesson = null, costly = THEMES[0][0].test(lt);
    for (var t = 0; t < TOPICS.length && !costly; t++) if (TOPICS[t][0].test(lt)) {
      recs.push(['Sales teams', 'Take it to accounts on the <a href="/partner/accounts?range=' + encodeURIComponent(TOPICS[t][1]) + '">' + TOPICS[t][1] + '</a> range; the <a href="/partner/playbook#play-' + TOPICS[t][2] + '">account playbook</a> has the talk track.', 1]);
      lesson = TOPICS[t][3]; break;
    }
    for (var k = 0; k < THEMES.length; k++) if (THEMES[k][0].test(lt)) { if (recs.length < 5) recs.push(THEMES[k][2]); lesson = lesson || THEMES[k][1]; break; }
    return { reads: reads.slice(0, 4), recs: recs.slice(0, 5), lesson: lesson };
  }
  // partner data can arrive after the first charts are drawn: redraw the insight blocks once everything has loaded
  window.addEventListener('load', function () {
    if (!window.DM_PARTNER) return;
    document.querySelectorAll('.dmv-card').forEach(function (c) { if (c._act && c.querySelector('.dmv-locked') && !c.getAttribute('data-gated')) try { act(c, c._act[0], c._act[1], c._act[2], c._act[3]); } catch (e) {} });
  });
  var PB_WAIT = [];
  function pb(cb) {
    if (window.DM_PB) return cb(window.DM_PB);
    PB_WAIT.push(cb);
    if (PB_WAIT.length > 1) return;
    var sc = document.createElement('script'); sc.src = '/pb-data.js'; sc.onload = function () { PB_WAIT.splice(0).forEach(function (f) { if (window.DM_PB) f(window.DM_PB); }); };
    document.head.appendChild(sc);
  }
  // 8 Dec 2026: a page shows each recommendation and each playbook lens once, under the first chart it fits,
  // so the advice under later charts is the advice specific to them
  var SEEN_REC = {}, SEEN_LENS = {};
  function act(c, o, cols, rows, foot) {
    c._act = [o, cols, rows, foot];
    var cid = o.id || (c._uid = c._uid || 'c' + Math.random().toString(36).slice(2));
    var text = [o.claim, o.title, o.sub].filter(Boolean).join(' ').replace(/<[^>]+>/g, '');
    var head = cols.map(function (cl) { return cl.l; });
    var vals = rows.map(function (r) { return cols.map(function (cl) { var v = cl.f ? cl.f(r) : r[cl.k]; return v == null ? '' : String(v); }); });
    var A = analyse(text, head, vals), signed = !!window.DM_PARTNER;
    A.recs = A.recs.filter(function (x) { var key = x[0] + '|' + String(x[1]).replace(/<[^>]+>/g, ''); if (SEEN_REC[key] && SEEN_REC[key] !== cid) return false; SEEN_REC[key] = cid; return true; });
    if (A.lesson && SEEN_LENS[A.lesson] && SEEN_LENS[A.lesson] !== cid) A.lesson = null; else if (A.lesson) SEEN_LENS[A.lesson] = cid;
    var old = c.querySelector('.dmv-act'); if (old) old.remove();
    if (!A.reads.length && !A.recs.length && !A.lesson) return;
    var box = h('div', 'dmv-act'), html = '';
    if (signed) {
      if (A.reads.length) html += '<div class="dmv-reads"><b>Key reads</b><ul>' + A.reads.map(function (x) { return '<li>' + x + '</li>'; }).join('') + '</ul></div>';
      if (A.recs.length) html += '<div class="dmv-recs"><b>Recommendations</b><ul>' + A.recs.map(function (x) { return '<li data-aud="' + x[0] + '"><span class="aud">' + x[0] + '</span><span>' + x[1] + '</span></li>'; }).join('') + '</ul></div>';
    } else {
      var open = A.recs.filter(function (x) { return !x[2] && !/^(Sales teams|Category buyers)/.test(x[0]); }), shut = A.recs.filter(function (x) { return x[2] || /^(Sales teams|Category buyers)/.test(x[0]); });
      if (open.length) html += '<div class="dmv-recs"><b>Ideas</b><ul>' + open.map(function (x) { return '<li data-aud="' + x[0] + '"><span class="aud">' + x[0] + '</span><span>' + x[1] + '</span></li>'; }).join('') + '</ul></div>';
      var n = A.reads.length + shut.length;
      if (n) {
        var who = shut.map(function (x) { return x[0]; }).filter(function (x, i, a) { return a.indexOf(x) === i; });
        var sec = c.closest('section[id]'), back = location.pathname.replace(/\.html$/, '') + (o.id ? '#' + o.id : sec ? '#' + sec.id : '');
        html += '<div class="dmv-locked"><a class="pgate-bar" href="/login?next=' + encodeURIComponent(back) + '">' + LOCKI + '<span>' +
          (A.reads.length ? A.reads.length + ' key read' + (A.reads.length > 1 ? 's' : '') + (shut.length ? ', ' : '') : '') +
          (shut.length ? shut.length + ' partner recommendation' + (shut.length > 1 ? 's' : '') + (who.length ? ' for ' + who.join(', ') : '') : '') +
          '</span><b>Sign in to see them</b></a><ul class="xl-ghost" aria-hidden="true">' +
          new Array(Math.min(n, 4)).join('.').split('.').map(function (_, i) { return '<li><i style="width:' + (88 - i * 14) + '%"></i></li>'; }).join('') + '</ul></div>';
      }
    }
    html += '<p class="dmv-lens" data-lesson="' + (A.lesson || '') + '"></p>';
    box.innerHTML = html;
    c.insertBefore(box, foot);
    if (A.lesson) pb(function (P) {
      var L = P.lessons[A.lesson], p = box.querySelector('.dmv-lens'); if (!L || !p) return;
      p.innerHTML = '<b>Playbook lens</b> <a href="' + L.href + '">' + esc(L.name) + '</a> (' + esc(L.who) + '). ' + esc(L.line) + (L.tip ? ' <span class="dmv-tip"><i>Try this:</i> ' + esc(L.tip) + '</span>' : '');
    });
  }
  // ---------- card
  function card(host, o) {
    var c = h('div', 'dmv-card');
    if (o.id) { c.id = o.id; var slot = document.querySelector('[data-card="' + o.id + '"]'); if (slot) host = slot; }   // a page can place any chart by id
    var head = h('div', 'dmv-head');
    // Editorial order: the finding as the headline, what is measured as the line beneath, reading notes folded away.
    var note = o.info || INFO[o.id] || '';
    var lab = o.label || LABEL[o.id] || (o.id && o.id.indexOf('dr-') === 0 ? LABEL['dr-alc'] : '');
    var kind = lab ? '<p class="dmv-kind">' + lab + '</p>' : '';
    var tt = o.claim
      ? h('div', '', kind + '<h3>' + o.claim + '</h3>' + (o.title ? '<p>' + o.title + '</p>' : '') + info((o.sub ? o.sub + '\n' : '') + note))
      : h('div', '', kind + (o.title ? '<h3>' + o.title + '</h3>' : '') + (o.sub ? '<p>' + o.sub + '</p>' : '') + info(note));
    head.appendChild(tt);
    var tools = h('div', 'dmv-tools');
    c.appendChild(head);
    var filters = h('div', 'dmv-filters'); c.appendChild(filters);
    if (!o.filters) filters.style.display = 'none';
    var legend = h('ul', 'dmv-legend'); c.appendChild(legend);
    if (!o.legend) legend.style.display = 'none'; else setLegend(legend, o.legend);
    var plot = h('div', 'dmv-plot'); c.appendChild(plot);
    var tbl = h('div', 'dmv-table'); c.appendChild(tbl);
    var foot = h('div', 'dmv-foot');
    foot.appendChild(h('p', 'dmv-src', o.src || ''));
    c.appendChild(foot);
    if (o.fresh && window.DM_FRESH) foot.appendChild(window.DM_FRESH.stamp(o.fresh));
    foot.appendChild(tools);
    host.appendChild(c);
    var api = { el: c, plot: plot, filters: filters, legend: legend, data: null };
    api.setTable = function (cols, rows, name) {
      api.data = { cols: cols, rows: rows, name: name || o.csv || 'dream-menu-data' };
      var t = '<table><thead><tr>' + cols.map(function (cl) { return '<th' + (cl.n ? ' class="n"' : '') + ' scope="col">' + esc(cl.l) + '</th>'; }).join('') + '</tr></thead><tbody>' +
        rows.map(function (r) { return '<tr>' + cols.map(function (cl, i) { var v = cl.f ? cl.f(r) : r[cl.k]; return (i === 0 ? '<th scope="row">' : '<td' + (cl.n ? ' class="n"' : '') + '>') + esc(v) + (i === 0 ? '</th>' : '</td>'); }).join('') + '</tr>'; }).join('') + '</tbody></table>';
      tbl.innerHTML = t;
      if (o.act !== false) try { act(c, o, cols, rows, foot); } catch (e) {}   // 8 Dec 2026: o.act false for method charts
    };
    var bt = h('button', 'dmv-btn', ICON.table + 'Table'); bt.type = 'button'; bt.setAttribute('aria-pressed', 'false');
    bt.onclick = function () { var on = c.classList.toggle('show-table'); bt.setAttribute('aria-pressed', on ? 'true' : 'false'); };
    var bc = h('button', 'dmv-btn', ICON.csv + 'CSV'); bc.type = 'button';
    bc.onclick = function () { if (api.data) csv(api.data.name, api.data.cols.map(function (cl) { return { l: cl.l, csv: function (r) { return cl.csv ? cl.csv(r) : cl.f ? cl.f(r) : r[cl.k]; } }; }), api.data.rows); };
    tools.appendChild(bt);   // no CSV button (24 Nov 2026): figures are read on the site, never downloaded
    if (o.id) {
      var bl = h('button', 'dmv-btn', ICON.link + 'Link'); bl.type = 'button'; bl.title = 'Copy a link to this chart';
      bl.onclick = function () { var u = location.origin + location.pathname + '#' + o.id; (navigator.clipboard ? navigator.clipboard.writeText(u) : Promise.reject()).then(function () { bl.innerHTML = ICON.link + 'Copied'; setTimeout(function () { bl.innerHTML = ICON.link + 'Link'; }, 1600); }, function () { location.hash = o.id; }); };
      tools.appendChild(bl);
    }
    return api;
  }
  function setLegend(ul, items) {
    ul.innerHTML = items.map(function (it) { return '<li><i class="dmv-sw' + (it[2] ? ' ' + it[2] : '') + '" style="background:var(' + it[1] + ')"></i>' + esc(it[0]) + '</li>'; }).join('');
    ul.style.display = '';
  }
  function chips(host, opts, cur, onPick) {
    host.style.display = '';
    host.innerHTML = '';
    opts.forEach(function (op) {
      var b = h('button', 'dmv-btn', esc(op[1])); b.type = 'button';
      b.setAttribute('aria-pressed', op[0] === cur ? 'true' : 'false');
      b.onclick = function () { host.querySelectorAll('.dmv-btn').forEach(function (x) { x.setAttribute('aria-pressed', 'false'); }); b.setAttribute('aria-pressed', 'true'); onPick(op[0]); };
      host.appendChild(b);
    });
  }
  // 7 Dec 2026: show one block of a multi-course chart at a time (columns or rows headed by an h4)
  function blockToggle(card, sel, extra) {
    var blocks = [].slice.call(card.plot.querySelectorAll(sel)); if (blocks.length < 2) return;
    var names = blocks.map(function (b) { var t = b.querySelector('h4'); return t ? (t.firstChild && t.firstChild.nodeType === 3 ? t.firstChild.nodeValue : t.textContent).trim() : ''; });
    card.filters.style.display = '';
    chips(card.filters, [['all', 'All courses']].concat(names.map(function (n) { return [n, /s$/.test(n) ? n : n + 's']; })), 'all', function (v) {
      blocks.forEach(function (b, i) { b.style.display = v === 'all' || names[i] === v ? '' : 'none'; });
      card.plot.classList.toggle('dmv-one', v !== 'all');
    });
    if (extra) { var f2 = h('div', 'dmv-filters'); card.filters.insertAdjacentElement('afterend', f2); chips(f2, extra[0], extra[1], extra[2]); }
  }
  // re-draw on width change
  function responsive(node, draw) {
    var last = 0, t;
    function go() { var w = Math.round(node.clientWidth); if (w && w !== last) { last = w; draw(w); } }
    go();
    if (window.ResizeObserver) new ResizeObserver(function () { clearTimeout(t); t = setTimeout(go, 80); }).observe(node);
    else window.addEventListener('resize', function () { clearTimeout(t); t = setTimeout(go, 120); });
    return function () { last = 0; go(); };
  }
  function svg(parent, w, hgt, label) {
    parent.innerHTML = '';
    var s = el('svg', { viewBox: '0 0 ' + w + ' ' + hgt, width: w, height: hgt, role: 'img', 'aria-label': label || '' }, parent);
    return s;
  }
  // a short spark line, for KPI tiles and small multiples
  function spark(parent, vals, o) {
    o = o || {};
    var w = o.w || 160, hh = o.h || 34, pad = 4;
    var v = vals.map(function (x) { return x === null ? null : +x; });
    var ok = v.filter(function (x) { return x !== null; });
    var lo = o.min !== undefined ? o.min : Math.min.apply(null, ok), hi = o.max !== undefined ? o.max : Math.max.apply(null, ok);
    if (hi === lo) { hi += 1; lo -= 1; }
    var x = lin(0, v.length - 1, pad, w - pad), y = lin(lo, hi, hh - pad, pad);
    var s = el('svg', { viewBox: '0 0 ' + w + ' ' + hh, preserveAspectRatio: 'none', 'aria-hidden': 'true' }, parent);
    if (o.band) el('rect', { x: x(o.band[0]), y: 0, width: x(o.band[1]) - x(o.band[0]), height: hh, fill: 'var(--v-wash)' }, s);
    var d = '', area = '', started = false, first = null, lastx = null;
    v.forEach(function (val, i) {
      if (val === null) return;
      d += (started ? 'L' : 'M') + x(i).toFixed(1) + ' ' + y(val).toFixed(1);
      if (!started) first = x(i);
      lastx = x(i); started = true;
    });
    if (o.area) { el('path', { d: d + 'L' + lastx + ' ' + hh + 'L' + first + ' ' + hh + 'Z', fill: o.color || 'var(--v-brand)', opacity: .1 }, s); }
    el('path', { d: d, fill: 'none', stroke: o.color || 'var(--v-brand)', 'stroke-width': 2, 'stroke-linejoin': 'round', 'stroke-linecap': 'round', 'vector-effect': 'non-scaling-stroke' }, s);
    if (o.low) v.forEach(function (val, i) { if (val !== null && o.low[i]) el('circle', { cx: x(i), cy: y(val), r: 2.2, fill: 'var(--v-surface)', stroke: o.color || 'var(--v-brand)', 'stroke-width': 1.4, 'vector-effect': 'non-scaling-stroke' }, s); });
    var li = v.length - 1; while (li > 0 && v[li] === null) li--;
    if (o.dot !== false) el('circle', { cx: x(li), cy: y(v[li]), r: 3, fill: o.color || 'var(--v-brand)' }, s);
    return s;
  }
  var TIER = {
    Back: '<svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="7" fill="currentColor"/><path d="M4.8 8.2 7 10.4l4.2-4.6" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    Watch: '<svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="7" fill="currentColor"/><circle cx="8" cy="8" r="2.2" fill="#0b0b0b"/></svg>',
    Review: '<svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="7" fill="currentColor"/><path d="M5.2 5.2l5.6 5.6M10.8 5.2l-5.6 5.6" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/></svg>'
  };
  function tier(t) { return '<span class="tier ' + t.toLowerCase() + '">' + TIER[t] + t + '</span>'; }

  window.DMV = { el: el, h: h, esc: esc, lin: lin, nice: nice, fmt: fmt, pp: pp, css: css, card: card, chips: chips, blockToggle: blockToggle, legend: setLegend,
    responsive: responsive, svg: svg, spark: spark, tip: { show: showTip, hide: hideTip, bind: bindTip }, csv: csv, tier: tier };
})();
