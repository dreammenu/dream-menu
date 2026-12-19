/* Insights generator (/generator), 16 Dec 2026. Turns a role, a reason and a subject into findings, recommendations and
   evidence. Figures: window.DM_GEN (partner/generator-data.js, behind sign-in, built by tools/build_generator.py).
   Signed out, the file answers 401 and the page shows a sign-in bar instead of results. This file holds words only. */
(function () {
  'use strict';
  var D = window.DM_GEN, doc = document, $ = function (i) { return doc.getElementById(i); };
  var form = $('gn-form'), out = $('gn-out');
  if (!form || !out) return;
  var F = { p: $('gn-persona'), r: $('gn-reason'), f: $('gn-focus'), i: $('gn-item'), w: $('gn-who') };
  var WHO = { '': 'everyone interviewed', I: 'hospitality people', C: 'food creators', E: 'food lovers' };
  var GN = ['Hospitality people', 'Food creators', 'Food lovers'];
  var SUGGEST = { operator: ['menu', 'dish'], sales: ['sell', 'dish'], supplier: ['stock', 'dish'], brand: ['trends', 'ingredient'], creator: ['content', 'trend'], investor: ['location', 'area'], tourism: ['location', 'area'], lover: ['eat', 'dish'] };
  var pc = function (x) { return x.toFixed(1) + '%'; }, num = function (x) { return x.toLocaleString('en-GB'); };
  var pts = function (x) { return (x > 0 ? '+' : x < 0 ? '−' : '') + Math.abs(x).toFixed(1) + ' pts'; };
  var and = function (a) { return a.length < 2 ? a[0] || '' : a.slice(0, -1).join(', ') + ' and ' + a[a.length - 1]; };
  var HOW = { grill: 'usually grilled', bake: 'usually baked', 'deep-fry': 'usually deep-fried', roast: 'usually roasted', boil: 'usually boiled', simmer: 'usually simmered', pan: 'usually cooked in a pan', steam: 'usually steamed', chill: 'usually chilled', freeze: 'usually frozen', raw: 'usually served raw', assemble: 'usually assembled rather than cooked', pour: 'usually poured over ice or straight from the bottle', brew: 'usually brewed to order', shake: 'usually shaken', stir: 'usually stirred', build: 'usually built over ice in the glass', draught: 'usually poured on draught or from the bottle', blend: 'usually blended', press: 'usually pressed or squeezed to order', mix: 'usually mixed more than one way', neat: 'usually poured neat' };
  var names = function (a, n) { return (a || []).slice(0, n || 2).map(function (x) { return x[0]; }); };
  // lower case for use mid-sentence, keeping names that always take a capital
  var CAPS = {}; ('Irn Bru Guinness Caesar Scottish British Coke Diet Aperol Negroni Yorkshire Indian Pakistani Italian Chinese Japanese Thai Mexican Middle Eastern Turkish Persian French Vietnamese Spanish African Caribbean Greek Korean Asian Sunday Basque Victoria Dubai TikTok ASMR AI Michelin Edinburgh Glasgow Basque BBQ BYOB Wellington Parmesan').split(' ').forEach(function (w) { CAPS[w.toLowerCase()] = w; });
  var low = function (s) { return String(s).toLowerCase().replace(/[a-z]+/g, function (w) { return CAPS[w] || w; }); };
  function el(t, c, x) { var e = doc.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
  function state() { var s = {}; for (var k in F) s[k] = F[k].value; return s; }
  function url(s) { return '/generator?' + ['p', 'r', 'f', 'i', 'w'].filter(function (k) { return s[k]; }).map(function (k) { return k + '=' + encodeURIComponent(s[k]); }).join('&'); }

  function items(focus, want) {
    if (!D) return;
    F.i.textContent = '';
    var g = null, last = null, n = 0, has = false;
    D.opt.forEach(function (o) {
      if (o[0] !== focus) return;
      if (o[1] !== last) { g = el('optgroup'); g.label = last = o[1]; F.i.appendChild(g); }
      var x = new Option(o[3] + ' (' + o[4] + ')', o[2]); g.appendChild(x); n++; if (o[2] === want) has = true;
    });
    if (has) F.i.value = want;
  }

  /* ---------- what the data says, and what to do about it ---------- */
  function read(q, S, W, A) {
    var finds = [], recs = [], next = [], f = q.f, stop = S.side === 'stop', more = S.side === 'more';
    var nm = S.l.replace(' (all)', '').replace(/^(Glasgow|Edinburgh): (.*)$/, '$2, $1'), n = W.n;
    var add = function (x) { if (x) finds.push(x); }, _ = 0;
    if (f === 'trading') {
      add(W.worse + '% of operators say trading is worse than a year ago and ' + W.better + '% say it is better.');
      add(W.fast + '% see supplier prices rising fast.');
      if (W.press[0]) add('The pressures named most are ' + and(names(W.press).map(low)) + '.');
      add('Confidence averages ' + W.c3.toFixed(1) + ' out of 10 for the next 3 months and ' + W.c12.toFixed(1) + ' for the next 12.');
      add('Based on ' + n + ' operators surveyed in April and May 2026, so read it as a pulse, not a census.');
      return { finds: finds, recs: recs, next: next };
    }
    if (!n) return { finds: ['None of the ' + WHO[q.w] + ' gave this answer. Choose “Everyone” under “Whose views”, or another subject.'], recs: [], next: [] };
    var strong = W.r && W.r <= 5, thin = n < 15, pl = W.pl || A.pl || [], at = and(names(pl)), ar = W.ar || [], ig = W.ig || [], mv = !q.w && W.mv;
    var dir = mv && mv[3] ? (mv[2] > 0 ? 'up' : 'down') : mv ? 'flat' : '';
    var rank = W.r ? (W.r === 1 ? 'the top answer' : 'number ' + W.r + ' of ' + W.of) : '';
    var base = 'of ' + num(W.b);
    add(stop ? pc(W.p) + ' of people who named a trend they are tired of chose this one' + (rank ? ', ' + rank : '') + '.'
      : more ? pc(W.p) + ' of people who named a trend they want more of chose this one' + (rank ? ', ' + rank : '') + '.'
      : f === 'area' ? num(n) + ' people named a place here: ' + pc(W.p) + ' ' + base + ' who named a place we can map.'
      : f === 'element' ? pc(W.p) + ' of people who recommended a place mention it' + (rank ? ', ' + rank + ' things they praise' : '') + '.'
      : f === 'ingredient' ? pc(W.p) + ' of ' + WHO[q.w] + ' mention it somewhere in their answers.'
      : f === 'venuetype' ? pc(W.p) + ' of recommendations with a clear kind of venue are for this one' + (rank ? ', ' + rank : '') + '.'
      : f === 'drink' && q.w ? pc(W.p) + ' of ' + WHO[q.w] + ' who named any drink chose it.'
      : pc(W.p) + ' of ' + S.c.toLowerCase() + ' answers' + (q.w ? ' from ' + WHO[q.w] : '') + ' name it' + (rank ? ', ' + rank : '') + '.');
    if (mv) {
      var was = pc(mv[0]) + ' in late 2025 to ' + pc(mv[1]) + ' since April 2026';
      add(dir === 'up' ? (stop ? 'The backlash is growing: from ' : 'It is gaining ground: from ') + was + ', a clear move.'
        : dir === 'down' ? (stop ? 'The backlash is easing: from ' : 'It is losing ground: from ') + was + ', a clear move.'
        : 'No clear change: from ' + was + ', which is within normal survey variation.');
    } else if (f !== 'area' && !q.w) add('There are not enough answers to say whether it is rising or falling.');
    var su = !q.w && f === 'dish' && A.su && A.su[2] !== 'Not comparable' && A.su;
    if (su) add(su[2] === 'Opportunity' ? 'It is under-listed: on ' + Math.round(su[1]) + '% of the ' + S.c.toLowerCase() + ' menus we read' + (su[3] ? ', at a typical £' + su[3].toFixed(2).replace('.00', '') : '') + '.' : 'It is on ' + Math.round(su[1]) + '% of the ' + S.c.toLowerCase() + ' menus we read' + (su[3] ? ', at a typical £' + su[3].toFixed(2).replace('.00', '') : '') + '.');
    var lead = A.lead >= 0 && !q.w ? GN[A.lead].toLowerCase() : '';
    if (lead) add((lead.charAt(0).toUpperCase() + lead.slice(1)) + ' choose it more than others do (' + pc(A.g[A.lead][0]) + ').');
    else if (!q.w && n >= 30 && f !== 'area') add('There is no clear difference between hospitality people, food creators and food lovers.');
    var pr = (W.pr || [])[0];
    if (pr) add('People who choose it are ' + pr[1].toFixed(1) + ' times as likely as average to pick ' + low(pr[0].replace(/ \((.*)\)$/, ' as their $1')) + '.');
    if (f === 'ingredient' && W.wh) add('It turns up most in ' + W.wh[0][0].toLowerCase() + (W.ds ? ', above all with ' + low(and(names(W.ds))) : '') + '.');
    if (f === 'ingredient' && W.ch && W.ch[0]) add(W.ch[0] + ' of ' + W.ch[1] + ' chefs and venues mention it in their own interviews.');
    if (f === 'area' && W.ds) add('The dishes and drinks people go there for most are ' + low(and(names(W.ds, 3))) + '.');
    if (f === 'element' && W.ty) add('It comes up most for these kinds of venue: ' + low(and(names(W.ty))) + '.');
    if (W.pl) add((pl.length === 1 ? 'The place named most ' : 'The places named most ') + (f === 'area' ? '' : 'for it ') + (pl.length === 1 ? 'is ' : 'are ') + and(names(pl, 3)) + '.');
    if (thin) add('Only ' + n + ' answers sit behind this, so treat it as a lead to explore, not a finding.');

    if (f === 'dish' && A.pm && A.pm.q && !q.w) add('Half of the ' + A.pm.n + ' printed on Scottish menus cost between ' + GNC.gbp(A.pm.q[0]) + ' and ' + GNC.gbp(A.pm.q[2]) + '.');
    if (f === 'dish' && A.cg && !q.w) add('Edinburgh menus price it ' + Math.abs(A.cg[2]) + '% ' + (A.cg[2] >= 0 ? 'above' : 'below') + ' Glasgow: ' + GNC.gbp(A.cg[1]) + ' against ' + GNC.gbp(A.cg[0]) + '.');
    if (f === 'dish' && A.tr && !q.w) {
      add('A typical version is built on ' + and(A.tr.mn || A.tr.core) + ', and is ' + (HOW[A.tr.m] || 'cooked in more than one way') + (A.tr.rg.length ? '. It draws on ' + and(A.tr.rg.map(function (x) { return x.toLowerCase(); })) : '') + '.');
      if (A.tr.al.length) add('It usually carries ' + and(A.tr.al) + '. That is for planning a range, never for labelling a menu.');
    }
    if (!q.w && A.kd) { var kn = A.kd.filter(function (x) { return !/^Other|not named/i.test(x[0]); })[0]; add('The kind named most is ' + low(kn[0]) + '.'); }
    if (!q.w && f === 'area' && A.ms && A.ms[0]) add(low(A.ms[0][0]).replace(/^./, function (c) { return c.toUpperCase(); }) + ' is thin on the ground: ' + A.ms[0][1] + ' mentions, where the usual mix would give about ' + Math.round(A.ms[0][2]) + '.');
    if (stop) { next.push(['trend', 'more|', 'Trends people want more of']); return { finds: finds, recs: recs, next: next }; }
    if (more) return { finds: finds, recs: recs, next: next };
    var link = function (fo, label, pre) { var o = D.opt.filter(function (o) { return o[0] === fo && o[3].replace(' (all)', '') === label; })[0]; if (o) next.push([fo, o[2], pre + o[3]]); };
    if (ar[0] && f !== 'area') link('area', ar[0][0], 'Area: ');
    if (ig[0]) link('ingredient', ig[0][0], 'Ingredient: ');
    if (W.ds && W.ds[0]) { link('dish', W.ds[0][0], 'Dish: '); }
    if (W.ty && W.ty[0]) link('venuetype', W.ty[0][0], 'Kind of venue: ');
    if (q.r === 'trading' || q.p === 'investor') next.push(['trading', 'all', 'Trading conditions']);
    return { finds: finds, recs: recs, next: next };
  }

  // the key of a subject by its name: find('dish', 'Steak', 'Main') gives 'dish::m|steak'
  var IX = {}; if (D) D.opt.forEach(function (o) { var c = D.d[o[0] + '|' + o[2]].c.toLowerCase(), l = o[3].replace(' (all)', '').toLowerCase(), k = o[0] + '::' + o[2]; IX[o[0] + '/' + l + '/' + c] = k; if (!IX[o[0] + '/' + l]) IX[o[0] + '/' + l] = k; });
  function find(f, l, c) { l = String(l || '').replace(' (all)', '').toLowerCase(); return (c ? IX[f + '/' + l + '/' + String(c).toLowerCase()] : IX[f + '/' + l]) || ''; }
  var H = { low: low, D: D, find: find }, V = null, vs = '';
  var store = { get: function (k) { try { return JSON.parse(localStorage.getItem(k) || '[]'); } catch (e) { return []; } }, set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} } };
  function nameOf(k) { var x = D.d[k.replace('::', '|')]; return x ? x.l : ''; }

  function selector(label, src, cb) {
    var l = el('label'), s = src.cloneNode(true); s.removeAttribute('id'); s.value = src.value; [].slice.call(s.options).forEach(function (o) { if (!o.value) s.removeChild(o); }); s.value = src.value;
    s.onchange = function () { src.value = s.value; cb(); }; l.appendChild(el('span', null, label)); l.appendChild(s); return l;
  }
  function toolbar(q, S) {
    var t = el('div', 'gn-bar'), a = el('div', 'gn-sel');
    a.appendChild(selector('As a', F.p, again)); a.appendChild(selector('I want to', F.r, again));
    var l = el('label'), s = el('select'), g = null, last = null; l.appendChild(el('span', null, 'Compare with')); s.appendChild(new Option('Nothing', ''));
    D.opt.forEach(function (o) { if (o[0] !== q.f || o[2] === q.i) return; if (o[1] !== last) { g = el('optgroup'); g.label = last = o[1]; s.appendChild(g); } g.appendChild(new Option(o[3], o[2])); });
    s.value = vs; s.onchange = function () { vs = s.value; show(false, 'push'); }; l.appendChild(s); a.appendChild(l); t.appendChild(a);
    if (q.f !== 'trading') {
      var c = el('div', 'gc-chips'); c.setAttribute('role', 'group'); c.setAttribute('aria-label', 'Whose views'); c.appendChild(el('span', null, 'Whose views'));
      [['', 'Everyone'], ['I', 'Hospitality people'], ['C', 'Food creators'], ['E', 'Food lovers']].forEach(function (w) { var n = w[0] && S.w[w[0]] ? S.w[w[0]].n : S.w[''].n, b = el('button', null, w[1] + ' (' + num(n) + ')'); b.type = 'button'; b.setAttribute('aria-pressed', q.w === w[0] ? 'true' : 'false'); b.onclick = function () { F.w.value = w[0]; again(); }; c.appendChild(b); });
      t.appendChild(c);
    }
    return t;
  }
  function again() { show(false, 'replace'); }
  function trail(q) {                                  // what you opened before this, newest last
    var st = (history.state && history.state.trail) || []; if (!st.length) return null;
    var n = el('nav', 'gn-trail'), b = el('button', null, '← Back to ' + st[st.length - 1]); n.setAttribute('aria-label', 'Back'); b.type = 'button'; b.onclick = function () { history.back(); }; n.appendChild(b); return n;
  }
  function copier(b, text, label) {
    b.onclick = function () {
      var done = function (ok) { b.textContent = ok ? 'Copied' : 'Could not copy'; setTimeout(function () { b.textContent = label; }, 2500); };
      if (navigator.clipboard) navigator.clipboard.writeText(text()).then(function () { done(true); }, function () { done(false); }); else done(false);
    };
  }
  function script(T) { return T.say.map(function (x) { return x[0] + ': ' + x[1]; }).concat(T.obj.map(function (x) { return 'If they say “' + x[0] + '” ' + x[1]; }), T.team ? ['For the team: ' + T.team] : []); }
  function pitch(q, S, T) {
    var s = el('section', 'gn-pitch'), h = el('div', 'gn-ph'), b = el('button', 'tl-btn alt', 'Copy the script'), g = el('div', 'gn-pg'), a = el('dl'), o = el('div', 'gn-ob'); b.type = 'button';
    h.appendChild(el('h3', null, 'What to say')); h.appendChild(b); s.appendChild(h); copier(b, function () { return script(T).join('\n'); }, 'Copy the script');
    T.say.forEach(function (x) { a.appendChild(el('dt', null, x[0])); a.appendChild(el('dd', null, x[1])); }); g.appendChild(a);
    o.appendChild(el('h4', null, 'If they push back')); T.obj.forEach(function (x, i) { var d = el('details'); d.open = !i; d.appendChild(el('summary', null, '“' + x[0] + '”')); d.appendChild(el('p', null, x[1])); o.appendChild(d); }); g.appendChild(o); s.appendChild(g);
    if (T.team) { var t = el('p', 'gn-team'); t.appendChild(el('b', null, 'For the team: ')); t.appendChild(doc.createTextNode(T.team)); s.appendChild(t); }
    s.appendChild(el('p', 'gn-sub', 'Figures come from Dream Menu. The wording is a suggestion: put it in your own words.')); return s;
  }
  function plan(q, S, B) {
    var key = 'dm-plan:' + [q.p, q.f, q.i].join(':'), done = store.get(key), d = el('section', 'gn-plan'), o = el('ol'), h = el('div', 'gn-planh'), n = el('span'), m = el('i'), f = el('b'); m.appendChild(f);
    var tally = function () { n.textContent = done.length + ' of ' + B.plan.length + ' done'; f.style.width = 100 * done.length / B.plan.length + '%'; };
    h.appendChild(el('h3', null, 'Your next steps')); h.appendChild(n); h.appendChild(m); d.appendChild(h);
    B.plan.forEach(function (s, i) {
      var li = el('li', done.indexOf(i) >= 0 ? 'done' : ''), l = el('label'), c = el('input'), x = el('div'); c.type = 'checkbox'; c.checked = done.indexOf(i) >= 0;
      c.onchange = function () { done = done.filter(function (y) { return y !== i; }); if (c.checked) done.push(i); li.className = c.checked ? 'done' : ''; store.set(key, done); tally(); };
      l.appendChild(c); x.appendChild(el('small', null, s.t)); x.appendChild(el('span', null, s.d)); l.appendChild(x); li.appendChild(l); var y = el('p'); y.appendChild(el('b', null, 'Done when: ')); y.appendChild(doc.createTextNode(s.m + '.')); li.appendChild(y);
      if (s.url || s.go) { var a = el(s.url ? 'a' : 'button', 'gn-link', s.lab); if (s.url) a.href = s.url; else { a.type = 'button'; a.setAttribute('data-go', s.go); } li.appendChild(a); } o.appendChild(li);
    });
    tally(); d.appendChild(o); d.appendChild(el('p', 'gn-sub', 'Ticks are saved on this device only.')); return d;
  }

  // what a dish is usually made of and what menus charge for it: the ingredient and price layers, in one panel
  function made(S, A) {
    var s = el('div', 'gn-made'), cap = function (x) { return x.charAt(0).toUpperCase() + x.slice(1); };
    var chips = function (title, xs, cls) { if (!xs || !xs.length) return; var d = el('div', 'gn-mcol'); d.appendChild(el('h4', null, title)); var u = el('ul', 'gn-chips' + (cls ? ' ' + cls : '')); xs.forEach(function (x) { u.appendChild(el('li', null, cap(x))); }); d.appendChild(u); g.appendChild(d); };
    s.appendChild(el('h3', null, (A.pm && A.pm.q) ? 'What is in it, and what it costs' : 'What is in it'));
    var g = el('div', 'gn-mgrid');
    if (A.tr) {
      chips('Built on', A.tr.mn || A.tr.core, 'core'); if (A.tr.mn) chips(/^(pour|brew|shake|stir|build|draught|blend|press|mix|neat)$/.test(A.tr.m) ? 'Also in it' : 'Kitchen basics it needs', A.tr.core.filter(function (i) { return A.tr.mn.indexOf(i) < 0; })); chips('Often served with', A.tr.usual);
      chips(/drink/i.test(S.c || '') || /^(pour|brew|shake|stir|build|draught|blend|press|mix|neat)$/.test(A.tr.m) ? 'How it is made' : 'How it is cooked', [(HOW[A.tr.m] || 'more than one way').replace(/^usually /, '')]); chips('Ranges it draws on', A.tr.rg);
      chips('Allergens it usually carries', A.tr.al.concat((A.tr.alu || []).map(function (a) { return a + ' (from what it is served with)'; })), 'al');
    }
    if (A.pm && A.pm.q) {
      var d = el('div', 'gn-mcol gn-price'), q = A.pm.q, lo = q[0] * 0.75, hi = q[2] * 1.2, X = function (v) { return Math.max(0, Math.min(100, 100 * (v - lo) / (hi - lo))); };
      d.appendChild(el('h4', null, 'What Scottish menus charge'));
      var b = el('b', 'gn-pbig', GNC.gbp(q[1])); d.appendChild(b); d.appendChild(el('span', 'gn-pcap', 'typical price across ' + A.pm.n + ' menu lines'));
      var tr = el('div', 'gn-ptrack'), band = el('i'), dot = el('em'); band.style.left = X(q[0]) + '%'; band.style.width = (X(q[2]) - X(q[0])) + '%'; dot.style.left = X(q[1]) + '%'; tr.appendChild(band); tr.appendChild(dot); d.appendChild(tr);
      d.appendChild(el('span', 'gn-pcap', 'Half cost between ' + GNC.gbp(q[0]) + ' and ' + GNC.gbp(q[2]) + (A.cg ? '. Edinburgh is ' + Math.abs(A.cg[2]) + '% ' + (A.cg[2] >= 0 ? 'dearer' : 'cheaper') + ' than Glasgow' : '') + '.'));
      g.appendChild(d);
    }
    s.appendChild(g);
    var f = el('p', 'gn-mfoot'); f.appendChild(doc.createTextNode(A.tr ? 'The recipe is a typical one, for planning a range. It does not describe any venue’s dish and must not be used to label a menu. ' : ''));
    var a1 = el('a', null, 'All ingredients'), a2 = el('a', null, 'All prices'); a1.href = '/analysis/ingredients'; a2.href = '/analysis/prices'; f.appendChild(a1); f.appendChild(doc.createTextNode(' · ')); f.appendChild(a2); s.appendChild(f);
    return s;
  }
  function show(scroll, hist) {
    var q = state(), S = D.d[q.f + '|' + q.i]; if (!S) { out.textContent = ''; return; }
    var y = window.scrollY, top0 = out.firstChild && !scroll; if (vs === q.i || !D.d[q.f + '|' + vs]) vs = '';
    if (hist) { var tr = (history.state && history.state.trail) || []; if (hist === 'open' && V) tr = tr.concat(nameOf(V)).slice(-8); if (hist === 'fresh') tr = []; try { history[hist === 'replace' ? 'replaceState' : 'pushState']({ trail: tr }, '', url(q) + (vs ? '&c=' + encodeURIComponent(vs) : '')); } catch (x) {} }
    V = q.f + '::' + q.i; if (top0) out.style.minHeight = out.offsetHeight + 'px'; out.textContent = '';
    var A = S.w[''], W = q.f === 'trading' ? A : S.w[q.w] || A, T = read(q, S, W, A), G = GNP.build(q, S, W, A, H), C = vs && D.d[q.f + '|' + vs], box = el('div', 'gn-res'), bk = trail(q);
    if (bk) box.appendChild(bk);
    box.appendChild(el('p', 'eyebrow', 'Insights for you')); box.appendChild(el('h2', null, S.l));
    box.appendChild(el('p', 'gn-sub', S.c + (q.f === 'trading' ? ', 2026 Look Ahead survey' : ', views of ' + WHO[q.w]))); box.appendChild(toolbar(q, S));
    var sg = GNC.signals(q, S, A, D, low); box.appendChild(el('p', 'gn-say', sg.say)); box.appendChild(GNC.strip(sg));
    if (C) { var cw = el('section', 'gn-cw'); cw.appendChild(el('h3', null, 'Side by side')); cw.appendChild(GNC.compare(S, C, q.f, D, low)); box.appendChild(cw); }
    if (q.w && q.f !== 'trading') box.appendChild(el('p', 'gn-note', 'The verdict and most charts use everyone’s answers. The figures and findings just below are for ' + WHO[q.w] + ' only.'));
    if (q.w && q.f !== 'trading') {
      var K = [['People', num(W.n), 'among ' + WHO[q.w]], ['Share', pc(W.p), 'of ' + num(W.b) + '; everyone: ' + pc(A.p)]]; if (W.r) K.push(['Rank', '#' + W.r, 'of ' + W.of + (A.r ? '; everyone: #' + A.r : '')]);
      var k = el('div', 'gn-kpis'); K.forEach(function (x) { var d = el('div'); d.appendChild(el('span', null, x[0])); d.appendChild(el('b', null, x[1])); d.appendChild(el('small', null, x[2])); k.appendChild(d); }); box.appendChild(k);
    }
    var rs = el('section', 'gn-recs'), ol = el('ol'); rs.appendChild(el('h3', null, 'What to do about ' + (q.f === 'trading' ? 'trading' : q.f === 'area' ? S.l.replace(' (all)', '').replace(/^(.*?): (.*)$/, '$2') : low(S.l))));
    if (G.recs[0] && G.recs[0].thin) rs.appendChild(el('p', 'gn-sub', 'Few answers sit behind this one, so try things cheaply before you commit.'));
    G.recs.forEach(function (c, i) {
      var li = el('li'); li.setAttribute('data-n', i + 1); li.appendChild(el('b', null, c.d)); var w = el('p'); if (c.idea) { w.appendChild(el('em', 'idea', 'Idea to test')); w.appendChild(doc.createTextNode(c.w || 'Our suggestion, not a finding from the interviews.')); } else { w.appendChild(el('em', null, 'Why')); w.appendChild(doc.createTextNode(c.w)); }
      if (c.url) { var a = el('a', 'gn-link', 'See the place'); a.href = c.url; w.appendChild(doc.createTextNode(' ')); w.appendChild(a); } else if (c.go) { var b = el('button', 'gn-link', 'Open ' + (/^area/.test(c.go) ? nameOf(c.go) : low(nameOf(c.go)))); b.type = 'button'; b.setAttribute('data-go', c.go); w.appendChild(doc.createTextNode(' ')); w.appendChild(b); }
      li.appendChild(w); ol.appendChild(li);
    }); rs.appendChild(ol);
    var two = el('div', 'gn-two'); two.appendChild(rs); two.appendChild(plan(q, S, G)); box.appendChild(two);
    if (G.pitch) box.appendChild(pitch(q, S, G.pitch));
    if ((q.f === 'dish' && (A.tr || (A.pm && A.pm.q))) || (q.f === 'drink' && A.tr)) box.appendChild(made(S, A));
    var fd = el('details', 'gn-finds'), ul = el('ul'); fd.open = true; fd.appendChild(el('summary', null, 'What the data says')); T.finds.forEach(function (t) { ul.appendChild(el('li', null, t)); }); fd.appendChild(ul); box.appendChild(fd);

    var cs = GNC.cards(q, S, W, A, D, low, find, C), paint = null;
    if (cs.length) { var e = el('div', 'gn-ev'); e.appendChild(el('h3', null, 'The evidence')); e.appendChild(el('p', 'gn-sub', cs.length + ' charts, starting with the one that best answers “' + F.r.options[F.r.selectedIndex].text.toLowerCase() + '”. Select an item in most charts to open it.')); paint = GNC.render(e, cs); box.appendChild(e); }

    var acts = el('div', 'gn-acts');
    if (S.u) { var a = el('a', 'tl-btn', 'Read more: ' + S.l.replace(' (all)', '')); a.href = S.u; acts.appendChild(a); }
    T.next.slice(0, 3).forEach(function (n) { var o = D.opt.filter(function (o) { return o[0] === n[0] && o[2].indexOf(n[1]) === 0; })[0]; if (!o) return; var b = el('button', 'tl-btn alt', n[2]); b.type = 'button'; b.setAttribute('data-go', n[0] + '::' + o[2]); acts.appendChild(b); });
    var c = el('button', 'tl-btn alt', 'Copy the plan'); c.type = 'button';
    c.onclick = function () {
      var t = [S.l + ' (' + S.c + ')', sg.say, '', 'What to do'].concat(G.recs.map(function (x, i) { return (i + 1) + '. ' + x.d + (x.idea ? ' (idea to test)' : ' Why: ' + x.w); }), ['', 'Next steps'], G.plan.map(function (x) { return '• ' + x.t + ': ' + x.d + ' Done when: ' + x.m + '.'; }), G.pitch ? ['', 'What to say'].concat(script(G.pitch)) : [], G.pitch && S.ac ? ['', 'Accounts'].concat(S.ac.map(function (x) { return '• ' + x[0] + ', ' + x[2] + ' (tier ' + x[3] + '): ' + x[4]; })) : [], ['', 'What the data says'], T.finds.map(function (x) { return '• ' + x; }), ['', 'Source: Dream Menu, www.dream-menu.com']).join('\n');
      var done = function (ok) { c.textContent = ok ? 'Copied' : 'Could not copy'; setTimeout(function () { c.textContent = 'Copy the plan'; }, 2500); };
      if (navigator.clipboard) navigator.clipboard.writeText(t).then(function () { done(true); }, function () { done(false); }); else done(false);
    };
    acts.appendChild(c); box.appendChild(acts); out.appendChild(box); if (paint) paint(); out.style.minHeight = '';
    if (scroll) out.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' }); else window.scrollTo(0, y);
  }
  if (D) GNC.onopen = function (k) { var x = k.split('::'); if (!D.d[x[0] + '|' + x[1]]) return; F.f.value = x[0]; items(x[0], x[1]); vs = ''; show(true, 'open'); };
  window.addEventListener('popstate', function () { if (D) load(false); });

  function locked(q, scroll) {
    out.textContent = '';
    var g = el('div', 'pgate'), a = el('a', 'pgate-bar'); a.href = '/login?next=' + encodeURIComponent(q ? url(q) : '/generator');
    a.appendChild(el('span', null, q ? 'Your insights are ready for partners' : 'Results are for partners')); a.appendChild(el('b', null, 'Sign in to see them')); g.appendChild(a);
    g.appendChild(el('p', 'gn-empty', 'Signed in, you get the findings, what to do about them for your role, and the evidence: shares, ranks, change over time, who names it and where people go.')).style.padding = '4px 16px 16px';
    out.appendChild(g); if (scroll) out.scrollIntoView({ block: 'center' });
  }

  F.p.onchange = function () { var s = SUGGEST[F.p.value]; if (!s) return; if (!F.r.value) F.r.value = s[0]; F.f.value = s[1]; items(s[1]); };
  F.f.onchange = function () { items(F.f.value); };
  form.onsubmit = function (e) {
    e.preventDefault(); var q = state(), ok = q.p && q.r && (q.i || !D); $('gn-miss').hidden = !!ok; if (!ok) return;
    vs = ''; if (D) show(true, 'fresh'); else locked(q, true);
  };
  [].forEach.call(doc.querySelectorAll('[data-q]'), function (b) {
    b.onclick = function () {
      var x = b.getAttribute('data-q').split('|'), q = { p: x[0], r: x[1], f: x[2], i: x.slice(3).join('|'), w: '' };
      F.p.value = q.p; F.r.value = q.r; F.f.value = q.f; F.w.value = ''; $('gn-miss').hidden = true;
      vs = ''; if (D) { items(q.f, q.i); show(true, 'fresh'); } else locked(q, true);
    };
  });
  var EMPTY = 'Your insights will appear here. Fill in the four boxes or pick a quick start.';
  function load(first) {
    var u = new URLSearchParams(location.search), q0 = {}; ['p', 'r', 'f', 'i', 'w', 'c'].forEach(function (k) { q0[k] = u.get(k) || ''; });
    ['p', 'r', 'f', 'w'].forEach(function (k) { if (q0[k] || !first) F[k].value = q0[k]; }); if (!F.f.value) F.f.value = 'dish';
    items(F.f.value, q0.i); vs = q0.c;
    if (!D) locked(q0.p && q0.r && q0.i ? q0 : null);
    else if (q0.p && q0.r && q0.i && D.d[q0.f + '|' + q0.i]) show(!first);
    else { out.textContent = ''; out.appendChild(el('p', 'gn-empty', EMPTY)); }
  }
  load(true);
})();
