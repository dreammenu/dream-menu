/* case.js: tooltips, contents highlighting, print button, library filters, and the exhibit toolkit
   (table view, sort, average, pin, focus, copy, saved actions and the page navigator) for /case-studies and /quarterly. */
(function () {
  'use strict';
  var tip = document.createElement('div');
  tip.className = 'cs-tip'; tip.setAttribute('role', 'status');
  document.addEventListener('DOMContentLoaded', function () { document.body.appendChild(tip); });
  function show(el, x, y) {
    tip.innerHTML = el.getAttribute('data-tip');
    tip.classList.add('on');
    var w = tip.offsetWidth, h = tip.offsetHeight;
    var left = Math.min(Math.max(8, x + 14), window.innerWidth - w - 8);
    var top = y - h - 12 < 8 ? y + 18 : y - h - 12;
    tip.style.left = left + 'px'; tip.style.top = top + 'px';
  }
  function hide() { tip.classList.remove('on'); }
  document.addEventListener('mousemove', function (e) {
    var el = e.target.closest && e.target.closest('[data-tip]');
    if (el) show(el, e.clientX, e.clientY); else hide();
  });
  document.addEventListener('focusin', function (e) {
    var el = e.target.closest && e.target.closest('[data-tip]');
    if (!el) return hide();
    var r = el.getBoundingClientRect(); show(el, r.left + r.width / 2, r.top);
  });
  document.addEventListener('focusout', hide);
  window.addEventListener('scroll', hide, { passive: true });

  // phones: a wide drawing keeps readable type and scrolls inside its own frame (16 Dec 2026)
  document.addEventListener('DOMContentLoaded', function () {
    if (window.innerWidth > 600) return;
    [].forEach.call(document.querySelectorAll('figure.ex > svg.svgc:not(.sv-wide):not(.sv-phone)'), function (s) {
      var vb = s.viewBox && s.viewBox.baseVal, have = s.getBoundingClientRect().width; if (!vb || !vb.width || !have || have / vb.width > .72) return;
      var box = document.createElement('div'), hint = document.createElement('p'); box.className = 'svg-scroll'; box.tabIndex = 0; box.setAttribute('role', 'group'); box.setAttribute('aria-label', 'Chart, scrolls sideways');
      hint.className = 'svg-hint'; hint.textContent = 'Swipe sideways to see the whole chart.';
      s.parentNode.insertBefore(box, s); s.parentNode.insertBefore(hint, box); box.appendChild(s); s.style.setProperty('min-width', Math.round(vb.width * .85) + 'px');
    });
  });

  document.addEventListener('DOMContentLoaded', function () {
    // print / save as PDF
    document.querySelectorAll('[data-print]').forEach(function (b) {
      b.addEventListener('click', function () {
        document.querySelectorAll('.ex-data').forEach(function (d) { d.setAttribute('open', ''); });
        window.print();
      });
    });
    // contents: highlight the section in view
    var links = document.querySelectorAll('.cs-toc a');
    if (links.length && 'IntersectionObserver' in window) {
      var map = {};
      links.forEach(function (a) { map[a.getAttribute('href').slice(1)] = a; });
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          if (e.isIntersecting) {
            links.forEach(function (a) { a.removeAttribute('aria-current'); });
            var a = map[e.target.id]; if (a) a.setAttribute('aria-current', 'true');
          }
        });
      }, { rootMargin: '-30% 0px -60% 0px' });
      Object.keys(map).forEach(function (id) { var s = document.getElementById(id); if (s) io.observe(s); });
    }
    // library filter
    var bar = document.querySelector('.lib-filter');
    if (bar) bar.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      bar.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      var f = b.getAttribute('data-f');
      document.querySelectorAll('.lib a').forEach(function (a) {
        a.hidden = f !== 'all' && (' ' + a.getAttribute('data-for') + ' ').indexOf(' ' + f + ' ') < 0;
      });
    });
  });

  // ------------------------------------------------------------------ exhibit toolkit (7 Dec 2026)
  // Every exhibit gets a toolbar: table view (sortable, filterable, with in-cell bars), sort and average for bar
  // charts, click-to-pin readouts, focus mode, copy link and copy insight. Recommendations can be saved to an
  // action list kept in this browser (localStorage). A page navigator lists every exhibit and every action.
  // No data leaves the page as a file: copying is the headline, the readings and the actions as text.
  var KEY = 'dm-actions-v1';
  function loadA() { try { return JSON.parse(localStorage.getItem(KEY) || '[]'); } catch (e) { return []; } }
  function saveA(a) { try { localStorage.setItem(KEY, JSON.stringify(a)); } catch (e) {} }
  function txt(el) { return el ? el.textContent.replace(/\s+/g, ' ').trim() : ''; }
  function num(t) {
    var m = String(t).replace(/,/g, '').replace(/−/g, '-').match(/-?\d+(\.\d+)?/);
    return m ? parseFloat(m[0]) : NaN;
  }
  function unitOf(t) { t = String(t); return t.indexOf('%') > -1 ? '%' : t.indexOf('£') > -1 ? '£' : ''; }
  function fmt(v, u) { var s = Math.abs(v) >= 100 || u === '' && v === Math.round(v) ? String(Math.round(v)) : v.toFixed(1); return u === '£' ? '£' + v.toFixed(2) : s + u; }
  function copy(t, btn) {
    var done = function () { if (!btn) return; var o = btn.textContent; btn.textContent = 'Copied'; setTimeout(function () { btn.textContent = o; }, 1400); };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(t).then(done, done);
    else { var a = document.createElement('textarea'); a.value = t; document.body.appendChild(a); a.select(); try { document.execCommand('copy'); } catch (e) {} a.remove(); done(); }
  }
  function btn(label, act, title) {
    var b = document.createElement('button'); b.type = 'button'; b.className = 'ext-b'; b.textContent = label;
    b.setAttribute('data-act', act); if (title) b.title = title; return b;
  }
  function pageTitle() { return txt(document.querySelector('h1')) || document.title; }

  function tableize(fig) {
    var tb = fig.querySelector('.ex-data table'); if (!tb || tb.getAttribute('data-x')) return;
    tb.setAttribute('data-x', '1');
    var rows = Array.prototype.slice.call(tb.tBodies[0].rows);
    var heads = Array.prototype.slice.call(tb.tHead.rows[0].cells);
    heads.forEach(function (th, j) {
      var vals = rows.map(function (r) { return r.cells[j] ? num(r.cells[j].textContent) : NaN; });
      var okn = vals.filter(function (v) { return !isNaN(v); });
      var numeric = j > 0 && okn.length >= Math.max(2, rows.length * 0.7);
      th.tabIndex = 0; th.setAttribute('role', 'button'); th.setAttribute('aria-sort', 'none'); th.title = 'Sort by ' + txt(th);
      if (numeric) {
        var mx = Math.max.apply(null, okn.map(Math.abs)) || 1;
        rows.forEach(function (r, i) {
          var c = r.cells[j]; if (!c || isNaN(vals[i])) return;
          c.classList.add('tbar'); c.style.setProperty('--w', (100 * Math.abs(vals[i]) / mx).toFixed(1) + '%');
          if (vals[i] < 0) c.classList.add('neg');
        });
      }
      var sortIt = function () {
        var dir = th.getAttribute('aria-sort') === 'descending' ? 'ascending' : 'descending';
        heads.forEach(function (h) { h.setAttribute('aria-sort', 'none'); }); th.setAttribute('aria-sort', dir);
        var k = dir === 'descending' ? -1 : 1;
        rows.slice().sort(function (a, b) {
          var x = a.cells[j] ? a.cells[j].textContent : '', y = b.cells[j] ? b.cells[j].textContent : '';
          if (numeric) { var nx = num(x), ny = num(y); nx = isNaN(nx) ? -Infinity : nx; ny = isNaN(ny) ? -Infinity : ny; return k * (nx - ny); }
          return k * x.localeCompare(y);
        }).forEach(function (r) { tb.tBodies[0].appendChild(r); });
      };
      th.addEventListener('click', sortIt);
      th.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); sortIt(); } });
    });
    if (rows.length > 7) {
      var f = document.createElement('input'); f.type = 'search'; f.className = 'ext-filter'; f.placeholder = 'Filter ' + rows.length + ' rows';
      f.setAttribute('aria-label', 'Filter the table');
      f.addEventListener('input', function () {
        var q = f.value.toLowerCase();
        rows.forEach(function (r) { r.hidden = q && r.textContent.toLowerCase().indexOf(q) < 0; });
      });
      tb.parentNode.insertBefore(f, tb);
    }
    rows.forEach(function (r) { r.tabIndex = 0; r.addEventListener('click', function () { r.classList.toggle('pin'); }); });
  }

  function hbInfo(ul) {
    var items = Array.prototype.slice.call(ul.children).map(function (li, i) {
      var v = li.querySelector('.v'), l = li.querySelector('.l'); return { li: li, i: i, lab: l ? txt(l.firstChild) : '', raw: txt(v), v: num(txt(v)), w: parseFloat((li.querySelector('.t i') || {}).style ? li.querySelector('.t i').style.width : 'NaN') };
    }).filter(function (o) { return !isNaN(o.v); });
    return items;
  }

  function readout(fig, html) {
    var r = fig.querySelector('.ext-read');
    if (!r) { r = document.createElement('p'); r.className = 'ext-read'; r.setAttribute('aria-live', 'polite'); var a = fig.querySelector('.ex-act') || fig.querySelector('.ex-src'); fig.insertBefore(r, a); }
    r.innerHTML = html; r.hidden = !html;
  }


  // 7 Dec 2026: where an exhibit's table has a column with two to six repeated values (course, city, group, guest
  // type), show chips that filter the bars and the table by it
  function filterChips(fig, hb) {
    var tb = fig.querySelector('.ex-data table'); if (!tb || !tb.tBodies[0]) return;
    var rows = [].slice.call(tb.tBodies[0].rows); if (rows.length < 5) return;
    var heads = [].slice.call(tb.tHead.rows[0].cells), col = -1, vals = [];
    for (var j = 1; j < heads.length && col < 0; j++) {
      var v = rows.map(function (r) { return r.cells[j] ? txt(r.cells[j]) : ''; });
      if (v.some(function (x) { return !isNaN(num(x)) && /\d/.test(x); })) continue;
      var u = v.filter(function (x, i) { return x && v.indexOf(x) === i; });
      if (u.length >= 2 && u.length <= 6 && u.length < rows.length) { col = j; vals = u; }
    }
    if (col < 0) return;
    var wrap = document.createElement('div'); wrap.className = 'ext-chips'; wrap.setAttribute('role', 'group'); wrap.setAttribute('aria-label', 'Filter by ' + txt(heads[col]));
    wrap.innerHTML = '<span>' + txt(heads[col]).replace(/</g, '&lt;') + '</span>' + ['All'].concat(vals).map(function (x, i) { return '<button type="button" class="ext-b" aria-pressed="' + (i ? 'false' : 'true') + '" data-v="' + x.replace(/"/g, '&quot;') + '">' + x.replace(/</g, '&lt;') + '</button>'; }).join('');
    var bar = fig.querySelector('.ext'); bar.insertAdjacentElement('afterend', wrap);
    var labOf = {}; rows.forEach(function (r) { labOf[txt(r.cells[0])] = r.cells[col] ? txt(r.cells[col]) : ''; });
    wrap.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      wrap.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      var v = b.getAttribute('data-v'), all = v === 'All';
      rows.forEach(function (r) { r.hidden = !all && (r.cells[col] ? txt(r.cells[col]) : '') !== v; });
      if (hb) [].slice.call(hb.children).forEach(function (li) { var l = li.querySelector('.l'), k = l ? txt(l.firstChild) : ''; li.hidden = !all && labOf[k] !== undefined && labOf[k] !== v; });
      // scatter charts: fade the dots and names that do not match (the tip ends with the grade, or gives the course in brackets)
      [].forEach.call(fig.querySelectorAll('svg.mn-sc, svg.qr-scatter'), function (sv) {
        var on = {}, off = {};
        [].forEach.call(sv.querySelectorAll('circle[data-tip]'), function (c) {
          var t = c.getAttribute('data-tip').toLowerCase(), w = v.toLowerCase(), ok = all || t.slice(-w.length - 4) === '<br>' + w || t.indexOf('</b> (' + w + ')') > 0, n = (t.match(/<b>(.*?)<\/b>/) || [])[1];
          c.style.opacity = ok ? (all ? '' : 1) : .08; c.style.pointerEvents = ok ? '' : 'none'; (ok ? on : off)[n] = 1;
        });
        [].forEach.call(sv.querySelectorAll('text'), function (x) { var n = x.textContent.toLowerCase(); x.style.opacity = off[n] && !on[n] ? .12 : ''; });
      });
    });
  }

  function setupFig(fig) {
    if (fig.querySelector('.pgate') || fig.getAttribute('data-tk')) return;
    fig.setAttribute('data-tk', '1');
    var bar = document.createElement('div'); bar.className = 'ext'; bar.setAttribute('role', 'toolbar'); bar.setAttribute('aria-label', 'Exhibit tools');
    var hb = fig.querySelector('ul.hb');
    if (fig.querySelector('.ex-data')) bar.appendChild(btn('Table', 'table', 'Switch between the chart and a sortable table'));
    if (hb && hb.children.length > 2) { bar.appendChild(btn('Sort', 'sort', 'Original order, highest first, A to Z')); bar.appendChild(btn('Average', 'avg', 'Mark the average on every bar')); }
    bar.appendChild(btn('Focus', 'focus', 'Open this exhibit full screen'));
    bar.appendChild(btn('Copy insight', 'copy', 'Copy the headline, readings and actions as text'));
    bar.appendChild(btn('Link', 'link', 'Copy a link to this exhibit'));
    fig.insertBefore(bar, fig.firstChild);
    filterChips(fig, hb);
    var sortMode = 0, orig = hb ? Array.prototype.slice.call(hb.children) : [];
    bar.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      var act = b.getAttribute('data-act');
      if (act === 'table') {
        var on = fig.classList.toggle('tview'); b.setAttribute('aria-pressed', on ? 'true' : 'false'); b.textContent = on ? 'Chart' : 'Table';
        var d = fig.querySelector('.ex-data'); if (d && on) d.setAttribute('open', ''); tableize(fig);
      } else if (act === 'sort' && hb) {
        sortMode = (sortMode + 1) % 3;
        var its = hbInfo(hb), list = orig.slice();
        if (sortMode === 1) list = its.slice().sort(function (a, c) { return c.v - a.v; }).map(function (o) { return o.li; });
        if (sortMode === 2) list = its.slice().sort(function (a, c) { return a.lab.localeCompare(c.lab); }).map(function (o) { return o.li; });
        list.forEach(function (li) { hb.appendChild(li); });
        b.textContent = ['Sort', 'Highest first', 'A to Z'][sortMode]; b.setAttribute('aria-pressed', sortMode ? 'true' : 'false');
      } else if (act === 'avg' && hb) {
        var its2 = hbInfo(hb), on2 = !hb.classList.contains('avg');
        hb.classList.toggle('avg', on2); b.setAttribute('aria-pressed', on2 ? 'true' : 'false');
        hb.querySelectorAll('.ext-avg').forEach(function (x) { x.remove(); });
        if (on2 && its2.length) {
          var mv = its2.reduce(function (s, o) { return s + o.v; }, 0) / its2.length;
          var mw = its2.reduce(function (s, o) { return s + (isNaN(o.w) ? 0 : o.w); }, 0) / its2.length;
          var u = unitOf(its2[0].raw);
          its2.forEach(function (o) { var t = o.li.querySelector('.t'); if (!t) return; var m = document.createElement('b'); m.className = 'ext-avg'; m.style.left = mw.toFixed(1) + '%'; t.appendChild(m); });
          var above = its2.filter(function (o) { return o.v > mv; }).length;
          readout(fig, '<b>Average ' + fmt(mv, u) + '</b> across ' + its2.length + ' items; ' + above + ' sit above it.');
        } else readout(fig, '');
      } else if (act === 'focus') {
        toggleFocus(fig, b);
      } else if (act === 'link') {
        copy(location.origin + location.pathname + '#' + fig.id, b);
      } else if (act === 'copy') {
        var lines = [txt(fig.querySelector('.ex-cap h3')), txt(fig.querySelector('.exh-sub'))];
        fig.querySelectorAll('.ex-reads li').forEach(function (li) { lines.push('- ' + txt(li)); });
        fig.querySelectorAll('.ex-recs li').forEach(function (li) { lines.push('> ' + txt(li.querySelector('.aud')) + ': ' + txt(li.querySelector('.ex-rt'))); });
        lines.push(pageTitle() + ', ' + txt(fig.querySelector('.ex-n')) + ': ' + location.origin + location.pathname + '#' + fig.id);
        copy(lines.filter(Boolean).join('\n'), b);
      }
    });
    if (hb) hb.addEventListener('click', function (e) {
      var li = e.target.closest('li'); if (!li || li.parentNode !== hb) return;
      var its = hbInfo(hb), me = its.filter(function (o) { return o.li === li; })[0]; if (!me) return;
      var was = li.classList.contains('pin');
      hb.querySelectorAll('li.pin').forEach(function (x) { x.classList.remove('pin'); });
      hb.classList.toggle('pinned', !was);
      if (was) { readout(fig, ''); return; }
      li.classList.add('pin');
      var u = unitOf(me.raw), mv = its.reduce(function (s, o) { return s + o.v; }, 0) / its.length;
      var rank = its.filter(function (o) { return o.v > me.v; }).length + 1, top = Math.max.apply(null, its.map(function (o) { return o.v; }));
      var bits = ['rank ' + rank + ' of ' + its.length];
      if (mv > 0) bits.push((me.v / mv).toFixed(1) + '× the average (' + fmt(mv, u) + ')');
      if (me.v < top) bits.push(u === '%' ? (top - me.v).toFixed(1) + ' pts behind the leader' : fmt(top - me.v, u) + ' behind the leader');
      readout(fig, '<b>' + me.lab.replace(/</g, '&lt;') + ': ' + me.raw + '</b>, ' + bits.join(', ') + '. <button type="button" class="ext-x">Clear</button>');
    });
    fig.addEventListener('click', function (e) {
      if (e.target.closest('.ext-x')) { hb && hb.querySelectorAll('li.pin').forEach(function (x) { x.classList.remove('pin'); }); hb && hb.classList.remove('pinned'); readout(fig, ''); }
    });
  }

  var shade, modal, holder;
  function toggleFocus(fig, b) {
    var cur = modal && modal.firstChild;
    if (cur) {   // close: put the exhibit back where it came from
      cur.classList.remove('ex-full'); var x = cur.querySelector('[data-act=focus]'); if (x) x.textContent = 'Focus';
      holder.parentNode.replaceChild(cur, holder); shade.classList.remove('on'); modal.hidden = true;
      document.documentElement.classList.remove('ext-lock'); cur.scrollIntoView({ block: 'center' });
      if (!fig || fig === cur) return;
    }
    if (!fig) return;
    if (!shade) {
      shade = document.createElement('div'); shade.className = 'ext-shade'; shade.addEventListener('click', function () { toggleFocus(null); });
      modal = document.createElement('div'); modal.className = 'ext-modal'; modal.hidden = true; modal.setAttribute('role', 'dialog'); modal.setAttribute('aria-modal', 'true');
      holder = document.createElement('div'); document.body.appendChild(shade); document.body.appendChild(modal);
    }
    fig.parentNode.replaceChild(holder, fig); modal.appendChild(fig); modal.hidden = false; shade.classList.add('on');
    fig.classList.add('ex-full'); if (b) b.textContent = 'Close'; modal.setAttribute('aria-label', txt(fig.querySelector('.ex-cap h3')));
    document.documentElement.classList.add('ext-lock'); modal.scrollTop = 0; if (b) b.focus();
  }
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { if (modal && modal.firstChild) toggleFocus(null); closeNav(); } });

  // ---------------- saved actions
  function syncSaves() {
    var a = loadA(), keys = {};
    a.forEach(function (x) { keys[x.k] = 1; });
    document.querySelectorAll('.ex-save').forEach(function (b) {
      var on = !!keys[b.getAttribute('data-k')]; b.setAttribute('aria-pressed', on ? 'true' : 'false'); b.textContent = on ? 'Saved' : 'Save';
    });
    var c = document.querySelector('.extn-count'); if (c) c.textContent = a.length;
    renderMine();
  }
  function recKey(li) { var fig = li.closest('figure'); return location.pathname + '#' + (fig ? fig.id : '') + '|' + txt(li.querySelector('.ex-rt')).slice(0, 80); }
  document.addEventListener('click', function (e) {
    var b = e.target.closest('.ex-save'); if (!b) return;
    var li = b.closest('li'), k = b.getAttribute('data-k'), a = loadA(), i = -1;
    a.forEach(function (x, j) { if (x.k === k) i = j; });
    if (i > -1) a.splice(i, 1);
    else {
      var fig = li.closest('figure');
      a.push({ k: k, aud: txt(li.querySelector('.aud')), t: txt(li.querySelector('.ex-rt')), ex: fig ? txt(fig.querySelector('.ex-cap h3')) : '', page: pageTitle(), href: location.pathname + (fig ? '#' + fig.id : ''), d: new Date().toISOString().slice(0, 10) });
    }
    saveA(a); syncSaves();
  });

  // ---------------- page navigator: exhibits, actions on this page, my action list
  var nav, navBtn;
  function closeNav() { if (nav && !nav.hidden) { nav.hidden = true; navBtn.setAttribute('aria-expanded', 'false'); } }
  function renderMine() {
    if (!nav) return;
    var box = nav.querySelector('[data-pane=mine]'), a = loadA();
    if (!a.length) { box.innerHTML = '<p class="extn-empty">Nothing saved yet. Press Save on any recommendation to build a list you can copy into an email or a sales plan. The list stays in this browser and follows you across reports.</p>'; return; }
    box.innerHTML = '<div class="extn-row"><button type="button" class="ext-b" data-n="copyall">Copy list</button><button type="button" class="ext-b" data-n="clear">Clear</button></div><ol class="extn-mine">' +
      a.map(function (x, i) { return '<li><span class="aud">' + x.aud + '</span> ' + x.t.replace(/</g, '&lt;') + '<small><a href="' + x.href + '">' + x.page.replace(/</g, '&lt;') + ': ' + x.ex.replace(/</g, '&lt;') + '</a></small><button type="button" class="ext-b" data-n="rm" data-i="' + i + '" aria-label="Remove">Remove</button></li>'; }).join('') + '</ol>';
  }
  function buildNav(figs) {
    navBtn = document.createElement('button'); navBtn.type = 'button'; navBtn.className = 'extn-btn'; navBtn.setAttribute('aria-expanded', 'false');
    var nrec = document.querySelectorAll('.ex-recs li').length;
    navBtn.innerHTML = 'Insights' + (nrec ? ' &amp; actions' : '') + ' <span class="extn-count" title="Saved actions">' + loadA().length + '</span>';
    nav = document.createElement('aside'); nav.className = 'extn'; nav.hidden = true; nav.setAttribute('aria-label', 'Insights and actions');
    var auds = {};
    document.querySelectorAll('.ex-recs li').forEach(function (li) { auds[li.getAttribute('data-aud')] = (auds[li.getAttribute('data-aud')] || 0) + 1; });
    var kinds = {}; figs.forEach(function (f) { var k = f.getAttribute('data-kind') || 'chart'; kinds[k] = (kinds[k] || 0) + 1; });
    nav.innerHTML = '<div class="extn-h"><b>' + figs.length + ' exhibits' + (nrec ? ', ' + nrec + ' actions' : '') + '</b><button type="button" class="ext-b" data-n="close" aria-label="Close">Close</button></div>' +
      '<div class="extn-tabs" role="tablist"><button type="button" role="tab" aria-selected="true" data-tab="ex">Exhibits</button>' + (nrec ? '<button type="button" role="tab" aria-selected="false" data-tab="act">Actions</button>' : (document.querySelector('.ex-act-locked') ? '<a class="extn-lock" href="/login?next=' + encodeURIComponent(location.pathname) + '" title="Recommendations are for partners: sign in to see them"><svg viewBox="0 0 16 16" width="11" height="11" aria-hidden="true"><path fill="currentColor" d="M4 7V5a4 4 0 1 1 8 0v2h1v8H3V7h1Zm2 0h4V5a2 2 0 1 0-4 0v2Z"/></svg> Actions</a>' : '')) + '<button type="button" role="tab" aria-selected="false" data-tab="mine">My list</button></div>' +
      '<div data-pane="ex"><input type="search" class="ext-filter" placeholder="Search exhibits" aria-label="Search exhibits"><div class="extn-chips" data-g="kind"><button type="button" aria-pressed="true" data-v="">All</button>' +
      Object.keys(kinds).map(function (k) { return '<button type="button" aria-pressed="false" data-v="' + k + '">' + k + ' ' + kinds[k] + '</button>'; }).join('') + '</div><ol class="extn-list">' +
      figs.map(function (f) { return '<li data-kind="' + (f.getAttribute('data-kind') || 'chart') + '"><a href="#' + f.id + '"><span>' + txt(f.querySelector('.ex-n')).replace('Exhibit ', '') + '</span>' + txt(f.querySelector('.ex-cap h3')).replace(/</g, '&lt;') + '</a>' + (f.querySelector('.ex-recs li') ? '<small>' + f.querySelectorAll('.ex-recs li').length + ' actions</small>' : '') + '</li>'; }).join('') + '</ol></div>' +
      (nrec ? '<div data-pane="act" hidden><div class="extn-chips" data-g="aud"><button type="button" aria-pressed="true" data-v="">All</button>' + Object.keys(auds).map(function (a) { return '<button type="button" aria-pressed="false" data-v="' + a + '">' + a + ' ' + auds[a] + '</button>'; }).join('') + '</div><ul class="extn-acts"></ul></div>' : '') +
      '<div data-pane="mine" hidden></div>';
    document.body.appendChild(navBtn); document.body.appendChild(nav);
    // actions pane: a live copy of every recommendation on the page, with its exhibit
    var acts = nav.querySelector('.extn-acts');
    if (acts) document.querySelectorAll('.ex-recs li').forEach(function (li) {
      var fig = li.closest('figure'), c = document.createElement('li');
      c.setAttribute('data-aud', li.getAttribute('data-aud'));
      c.innerHTML = '<span class="aud">' + txt(li.querySelector('.aud')) + '</span> ' + li.querySelector('.ex-rt').innerHTML + '<small><a href="#' + fig.id + '">' + txt(fig.querySelector('.ex-n')) + ': ' + txt(fig.querySelector('.ex-cap h3')).replace(/</g, '&lt;') + '</a></small>';
      var sb = li.querySelector('.ex-save').cloneNode(true); c.appendChild(sb); acts.appendChild(c);
    });
    navBtn.addEventListener('click', function () { nav.hidden = !nav.hidden; navBtn.setAttribute('aria-expanded', nav.hidden ? 'false' : 'true'); if (!nav.hidden) { var i = nav.querySelector('[data-pane]:not([hidden]) input'); if (i) i.focus(); } });
    nav.addEventListener('click', function (e) {
      var t = e.target.closest('button,a'); if (!t) return;
      if (t.matches('[data-tab]')) {
        nav.querySelectorAll('[data-tab]').forEach(function (x) { x.setAttribute('aria-selected', x === t ? 'true' : 'false'); });
        nav.querySelectorAll('[data-pane]').forEach(function (p) { p.hidden = p.getAttribute('data-pane') !== t.getAttribute('data-tab'); });
        if (t.getAttribute('data-tab') === 'mine') renderMine();
      } else if (t.closest('.extn-chips')) {
        var g = t.closest('.extn-chips'); g.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === t ? 'true' : 'false'); });
        var v = t.getAttribute('data-v'), sel = g.getAttribute('data-g') === 'kind' ? '.extn-list li' : '.extn-acts li', at = g.getAttribute('data-g') === 'kind' ? 'data-kind' : 'data-aud';
        nav.querySelectorAll(sel).forEach(function (li) { li.hidden = v && li.getAttribute(at) !== v; });
      } else if (t.getAttribute('data-n') === 'close') closeNav();
      else if (t.getAttribute('data-n') === 'copyall') {
        copy(loadA().map(function (x, i) { return (i + 1) + '. [' + x.aud + '] ' + x.t + ' (' + x.page + ', ' + x.ex + ': ' + location.origin + x.href + ')'; }).join('\n'), t);
      } else if (t.getAttribute('data-n') === 'clear') { saveA([]); syncSaves(); }
      else if (t.getAttribute('data-n') === 'rm') { var a = loadA(); a.splice(+t.getAttribute('data-i'), 1); saveA(a); syncSaves(); }
      else if (t.tagName === 'A' && t.getAttribute('href').charAt(0) === '#') {
        var f = document.querySelector(t.getAttribute('href'));
        if (f) { f.classList.remove('ext-flash'); void f.offsetWidth; f.classList.add('ext-flash'); }
        if (window.innerWidth < 760) closeNav();
      }
    });
    var q = nav.querySelector('[data-pane=ex] .ext-filter');
    q.addEventListener('input', function () { var v = q.value.toLowerCase(); nav.querySelectorAll('.extn-list li').forEach(function (li) { li.hidden = v && li.textContent.toLowerCase().indexOf(v) < 0; }); });
  }

  document.addEventListener('DOMContentLoaded', function () {
    var figs = Array.prototype.slice.call(document.querySelectorAll('figure.ex[id]'));
    figs.forEach(setupFig);
    document.querySelectorAll('.ex-save').forEach(function (b) { b.setAttribute('data-k', recKey(b.closest('li'))); });
    if (figs.length >= 3) buildNav(figs);
    syncSaves();
  });
})();
