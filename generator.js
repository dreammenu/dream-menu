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
  var SUGGEST = { operator: ['menu', 'dish'], supplier: ['stock', 'dish'], brand: ['trends', 'ingredient'], creator: ['content', 'trend'], investor: ['location', 'area'], tourism: ['location', 'area'], lover: ['eat', 'dish'] };
  var pc = function (x) { return x.toFixed(1) + '%'; }, num = function (x) { return x.toLocaleString('en-GB'); };
  var pts = function (x) { return (x > 0 ? '+' : x < 0 ? '−' : '') + Math.abs(x).toFixed(1) + ' pts'; };
  var and = function (a) { return a.length < 2 ? a[0] || '' : a.slice(0, -1).join(', ') + ' and ' + a[a.length - 1]; };
  var names = function (a, n) { return (a || []).slice(0, n || 2).map(function (x) { return x[0]; }); };
  // lower case for use mid-sentence, keeping names that always take a capital
  var CAPS = {}; ('Irn Bru Guinness Caesar Scottish British Coke Diet Aperol Negroni Yorkshire Indian Pakistani Italian Chinese Japanese Thai Mexican Middle Eastern Turkish Persian French Vietnamese Spanish African Caribbean Greek Korean Asian Sunday Basque Victoria BBQ BYOB Wellington Parmesan').split(' ').forEach(function (w) { CAPS[w.toLowerCase()] = w; });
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
    var add = function (x) { if (x) finds.push(x); }, rec = function (x) { if (x && recs.length < 4) recs.push(x); };
    if (f === 'trading') {
      add(W.worse + '% of operators say trading is worse than a year ago and ' + W.better + '% say it is better.');
      add(W.fast + '% see supplier prices rising fast.');
      if (W.press[0]) add('The pressures named most are ' + and(names(W.press).map(low)) + '.');
      add('Confidence averages ' + W.c3.toFixed(1) + ' out of 10 for the next 3 months and ' + W.c12.toFixed(1) + ' for the next 12.');
      add('Based on ' + n + ' operators surveyed in April and May 2026, so read it as a pulse, not a census.');
      var act = W.act[0] && low(W.act[0][0]), sup = W.sup[0] && low(W.sup[0][0]);
      ({ operator: ['The most common move so far is ' + act + '. Check whether you have looked at it too.', 'Compare supplier quotes and terms: ' + W.fast + '% of operators are facing fast price rises.'],
         supplier: ['Lead with price stability and reliable delivery before new lines. Costs dominate what operators worry about.', 'Open calls by asking about ' + and(names(W.press).map(low)) + '.'],
         brand: ['Pitch on margin and time saved before novelty.', 'Show how the product cuts prep, waste or energy use.'],
         creator: ['Tell the operators’ side: ' + W.worse + '% say trading is worse than a year ago.', 'Pair it with places you rate so your audience can back them.'],
         investor: ['Expect cautious tenants. The support operators want most is ' + sup + '.', 'Test any plan against costs rising faster than spend.'],
         tourism: ['The support operators want most is ' + sup + '.', 'Footfall schemes and events help most in quiet months.'],
         lover: ['Book, go midweek and tell friends. It helps independent places now.'] }[q.p] || []).forEach(rec);
      if (W.sig[0]) rec('Watch for ' + and(names(W.sig).map(low)) + ', the warning signs operators report most.');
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

    if (stop) {
      rec({ operator: 'Do not use it as a selling point. If it is on your menu, let the dish speak without the trend label.', supplier: 'Do not build new lines on it.', brand: 'Avoid campaigns built on it.',
            creator: 'A post on why people are over it fits the mood. Avoid it as a hook for new content.', investor: 'Avoid a concept that depends on it.', tourism: 'Keep it out of visitor-facing food promotion.', lover: 'You are not alone in being tired of it.' }[q.p]);
      rec(W.p >= 5 ? 'Take it seriously: this is one of the most common complaints.' : 'Keep it in proportion: most people named something else.');
      rec('See what people want more of: choose “A food trend” and look under “Trends people want more of”.');
      next.push(['trend', 'more|', 'Trends people want more of']);
      return { finds: finds, recs: recs, next: next };
    }
    if (more) {
      rec({ operator: 'Try it as a special before it earns a permanent place.', supplier: 'Ask customers about it before you stock for it.', brand: 'Test the idea with a few venues first.', creator: 'Ask your audience whether they want more of it too.',
            investor: 'Treat it as a prompt for research, not proof of demand.', tourism: 'Look for local venues already doing it.', lover: 'Ask your favourite places whether they plan to try it.' }[q.p]);
      rec('This question has only been asked since August 2026, so check back as answers build up.');
      return { finds: finds, recs: recs, next: next };
    }
    var P = {
      operator: [f === 'area' && at ? 'Visit ' + at + ' to see what people already travel here for.' : pr ? 'Offer it alongside ' + low(pr[0].replace(/ \(.*/, '')) + ', which the same people like.' : at ? 'Study how ' + at + ' handle it, then make yours distinct.' : thin ? 'Test it as a special first. There are too few answers to plan around.' : 'No venue stands out for it, so there is room to be the place known for it.',
                 'Ask your regulars the same question to check your crowd matches.'],
      supplier: [f === 'area' && W.ds ? 'Plan calls here around ' + low(and(names(W.ds))) + ', which people already come for.' : at ? 'Start with venues like ' + at + ', where people already go for it.' : 'No venue stands out for it, so use the share above as your opening line.',
                 ig.length ? 'Check your range covers ' + low(and(names(ig))) + ', which people mention with it.' : ''],
      brand: [at ? 'Approach ' + at + ' about working together.' : 'Find a venue willing to make it their own.', lead ? 'Aim the message at ' + lead + ', who choose it most.' : 'Aim broadly: no one group stands out.'],
      creator: [at ? 'Film at ' + at + ', where people already go for it.' : 'Ask your audience who does it best. No venue stands out.', dir === 'up' ? 'Post soon, while it is gaining ground.' : thin ? 'Present it as a niche favourite, not a trend.' : 'Lead with the share above. It is a figure people can react to.'],
      investor: [f === 'area' ? (W.ty ? 'The kind of place recommended most here is ' + low(W.ty[0][0]) + '. Decide whether you add to it or offer what is missing.' : 'Look at what is missing here as well as what is busy.') : strong ? 'Demand is broad enough to anchor part of a concept.' : 'Demand is narrow, so a concept built on it needs another reason to visit.',
                 'Check trading conditions before you commit.'],
      tourism: [at ? 'Include ' + at + ' in food trails and visitor guides.' : 'Use it in visitor guides alongside better-known names.', ar[0] && f !== 'area' ? 'Feature ' + ar[0][0].replace(/^(.*): (.*)$/, '$2, $1') + ', where it is named most.' : ''],
      lover: [pl[0] ? 'Try ' + pl[0][0] + (pl[1] ? ', then ' + pl[1][0] : '') + '.' : 'Ask your favourite local places about it.', pr ? 'If you love it, try ' + low(pr[0].replace(/ \(.*/, '')) + ' too.' : '']
    };
    (P[q.p] || []).forEach(rec);
    var dishy = f === 'dish' || f === 'drink';
    rec({ menu: dishy && !thin ? (strong ? 'Keep it on all year and do it well. Guests expect it.' : 'Run it as a special first and watch how it sells.') : f === 'ingredient' && W.ds ? 'Use it where people already want it: ' + low(and(names(W.ds))) + '.' : '',
          stock: dishy || f === 'ingredient' ? (strong || W.p >= 10 ? 'Hold it as a core line.' : 'Stock it to order until you see repeat demand.') : '',
          trends: dir === 'up' ? 'Act within the next quarter, while it is moving.' : dir === 'down' ? 'Keep it if it sells, but do not build new lines on it.' : mv ? 'Plan on steady demand. The data does not show a trend.' : '',
          content: 'Plan three posts: who loves it, where to find it and how it is made.',
          location: f === 'area' ? 'Run the same search for a neighbouring area and compare.' : ar[0] ? 'Start your search in ' + ar[0][0].replace(/^(.*): (.*)$/, '$2, $1') + '.' : '',
          benchmark: pl[0] ? 'Visit ' + pl[0][0] + ' to see what the most-named place does.' : '',
          trading: 'Choose “Trading conditions” for what operators say.',
          eat: pl[0] && q.p !== 'lover' ? 'Book ' + pl[0][0] + ' first.' : '' }[q.r]);
    var link = function (fo, label, pre) { var o = D.opt.filter(function (o) { return o[0] === fo && o[3].replace(' (all)', '') === label; })[0]; if (o) next.push([fo, o[2], pre + o[3]]); };
    if (ar[0] && f !== 'area') link('area', ar[0][0], 'Area: ');
    if (ig[0]) link('ingredient', ig[0][0], 'Ingredient: ');
    if (W.ds && W.ds[0]) { link('dish', W.ds[0][0], 'Dish: '); }
    if (W.ty && W.ty[0]) link('venuetype', W.ty[0][0], 'Kind of venue: ');
    if (q.r === 'trading' || q.p === 'investor') next.push(['trading', 'all', 'Trading conditions']);
    return { finds: finds, recs: recs, next: next };
  }

  function bars(title, rows, fmt, note, max) {
    var w = el('div'); w.appendChild(el('h4', null, title));
    max = max || Math.max.apply(null, rows.map(function (r) { return r[1]; })) || 1;
    rows.forEach(function (r) {
      var b = el('div', 'gn-bar'), l = el(r[2] && typeof r[2] === 'string' ? 'a' : 'span', null, r[0]); if (l.tagName === 'A') l.href = r[2];
      var t = el('i'), x = el('b'); x.style.width = (100 * r[1] / max).toFixed(1) + '%'; t.appendChild(x); t.setAttribute('aria-hidden', 'true');
      b.appendChild(l); b.appendChild(el('em', null, fmt(r))); b.appendChild(t); w.appendChild(b);
    });
    if (note) w.appendChild(el('p', null, note));
    return w;
  }
  var cnt = function (r) { return num(r[1]); };

  function show(scroll) {
    var q = state(), S = D.d[q.f + '|' + q.i]; out.textContent = '';
    if (!S) return;
    var A = S.w[''], W = q.f === 'trading' ? A : S.w[q.w] || A, T = read(q, S, W, A), box = el('div', 'gn-res');
    box.appendChild(el('p', 'eyebrow', 'Insights for you')); box.appendChild(el('h2', null, S.l));
    box.appendChild(el('p', 'gn-sub', S.c + (q.f === 'trading' ? ', 2026 Look Ahead survey' : ', views of ' + WHO[q.w])));
    var K = q.f === 'trading' ? [['Trading worse than a year ago', W.worse + '%', 'of ' + W.n + ' operators'], ['Supplier prices rising fast', W.fast + '%', 'of ' + W.n + ' operators'], ['Confidence, next 3 months', W.c3.toFixed(1), 'average out of 10'], ['Confidence, next 12 months', W.c12.toFixed(1), 'average out of 10']]
      : [['People', num(W.n), q.f === 'area' ? 'named a place here' : q.f === 'ingredient' || q.f === 'element' ? 'mention it' : 'gave this answer'], ['Share', pc(W.p), 'of ' + num(W.b) + (q.f === 'ingredient' ? ' interviews' : q.f === 'area' ? ' who named a mapped place' : q.f === 'element' ? ' recommendations' : ' answers')]];
    if (q.f !== 'trading' && W.r) K.push(['Rank', '#' + W.r, 'of ' + W.of]);
    if (!q.w && W.mv) K.push(['Change', pts(W.mv[2]), 'late 2025 to since April 2026: ' + (W.mv[3] ? 'a clear move' : 'no clear change')]);
    var k = el('div', 'gn-kpis'); K.forEach(function (x) { var d = el('div'); d.appendChild(el('span', null, x[0])); d.appendChild(el('b', null, x[1])); d.appendChild(el('small', null, x[2])); k.appendChild(d); }); box.appendChild(k);
    var two = el('div', 'gn-two');
    [['What the data says', T.finds, 'ul', ''], ['What to do', T.recs, 'ol', 'gn-recs']].forEach(function (x) {
      if (!x[1].length) return; var d = el('div', x[3]), u = el(x[2]); d.appendChild(el('h3', null, x[0])); x[1].forEach(function (t) { u.appendChild(el('li', null, t)); }); d.appendChild(u); two.appendChild(d);
    }); box.appendChild(two);

    var g = el('div', 'gn-grid'), put = function (key, t, note) { if (W[key] && W[key].length) g.appendChild(bars(t, W[key], cnt, note)); };
    if (q.f === 'trading') { put('press', 'Biggest pressures'); put('act', 'What operators have done'); put('sup', 'Support they want'); put('sig', 'Warning signs they see'); }
    else if (W.n) {
      if (!q.w && W.mv) g.appendChild(bars('Over time', [['Late 2025', W.mv[0]], ['Since April 2026', W.mv[1]]], function (r) { return pc(r[1]); }, 'Share of answers' + (q.f === 'drink' ? ' to the original drink question.' : ', weighted to the same mix of respondents.')));
      if (A.g) g.appendChild(bars('Who names it', A.g.map(function (x, i) { return [GN[i], x[0]]; }), function (r) { return pc(r[1]); }, q.f === 'drink' ? 'Share of each group who named any drink, soft or alcoholic, so lower than the headline share.' : 'Share within each group.'));
      put('pl', q.f === 'area' ? 'Places people name here' : q.f === 'element' ? 'Places praised for it' : q.f === 'venuetype' ? 'Places recommended' : 'Where people go for it', 'Number of people. Places named at least twice.');
      put('ar', 'Areas'); put('wh', 'Where it turns up'); put('ds', q.f === 'area' ? 'What people go there for' : 'Dishes it goes with');
      put('ig', 'Mentioned with it'); put('ty', 'Kinds of venue'); put('el', 'What people praise here');
      if (W.pr) g.appendChild(bars('The same people also choose', W.pr, function (r) { return r[1].toFixed(1) + '×'; }, 'How many times as likely as average. Each rests on at least 5 people.'));
    }
    if (g.children.length) { var e = el('div', 'gn-ev'); e.appendChild(el('h3', null, 'The evidence')); e.appendChild(g); box.appendChild(e); }

    var acts = el('div', 'gn-acts');
    if (S.u) { var a = el('a', 'tl-btn', 'Read more: ' + S.l.replace(' (all)', '')); a.href = S.u; acts.appendChild(a); }
    T.next.slice(0, 3).forEach(function (n) { var b = el('button', 'tl-btn alt', n[2]); b.type = 'button'; b.onclick = function () { F.f.value = n[0]; var o = D.opt.filter(function (o) { return o[0] === n[0] && o[2].indexOf(n[1]) === 0; })[0]; items(n[0], o && o[2]); show(true); }; acts.appendChild(b); });
    var c = el('button', 'tl-btn alt', 'Copy these insights'); c.type = 'button';
    c.onclick = function () {
      var t = [S.l + ' (' + S.c + ')', ''].concat(T.finds.map(function (x) { return '• ' + x; }), T.recs.length ? ['', 'What to do'] : [], T.recs.map(function (x, i) { return (i + 1) + '. ' + x; }), ['', 'Source: Dream Menu, www.dream-menu.com']).join('\n');
      var done = function (ok) { c.textContent = ok ? 'Copied' : 'Could not copy'; setTimeout(function () { c.textContent = 'Copy these insights'; }, 2500); };
      if (navigator.clipboard) navigator.clipboard.writeText(t).then(function () { done(true); }, function () { done(false); }); else done(false);
    };
    acts.appendChild(c); box.appendChild(acts); out.appendChild(box);
    try { history.replaceState(null, '', url(q)); } catch (x) {}
    if (scroll) out.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
  }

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
    if (D) show(true); else locked(q, true);
  };
  [].forEach.call(doc.querySelectorAll('[data-q]'), function (b) {
    b.onclick = function () {
      var x = b.getAttribute('data-q').split('|'), q = { p: x[0], r: x[1], f: x[2], i: x.slice(3).join('|'), w: '' };
      F.p.value = q.p; F.r.value = q.r; F.f.value = q.f; F.w.value = ''; $('gn-miss').hidden = true;
      if (D) { items(q.f, q.i); show(true); } else locked(q, true);
    };
  });
  var u = new URLSearchParams(location.search), q0 = {}; ['p', 'r', 'f', 'i', 'w'].forEach(function (k) { q0[k] = u.get(k) || ''; });
  ['p', 'r', 'f', 'w'].forEach(function (k) { if (q0[k]) F[k].value = q0[k]; });
  if (!F.f.value) F.f.value = 'dish';
  items(F.f.value, q0.i);
  if (!D) locked(q0.p && q0.r && q0.i ? q0 : null);
  else if (q0.p && q0.r && q0.i && D.d[q0.f + '|' + q0.i]) show(false);
  else out.appendChild(el('p', 'gn-empty', 'Your insights will appear here. Fill in the four boxes or pick a quick start.'));
})();
