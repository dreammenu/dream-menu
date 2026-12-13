/* Google rating and Google Maps link for a venue (13 Dec 2026).
   Any element with class "gplace" and data-n (name), data-w (address or town), data-la, data-lo, data-p (pin precision)
   gets a Google Maps link straight away; /api/place then swaps in the live Google rating when Google has a confident match.
   Ratings are fetched live each time (Google's terms do not allow storing them). */
(function () {
  var seen = {};
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function fill(el) {
    if (!el || el.dataset.done) return; el.dataset.done = '1';
    var n = el.dataset.n || '', w = el.dataset.w || '';
    var search = 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(w ? n + ', ' + w : n);
    el.innerHTML = '<a class="gp-link" href="' + esc(search) + '" target="_blank" rel="noopener">Google Maps &#8599;</a>';
    if (!el.dataset.la || !el.dataset.p) return;
    var qs = 'n=' + encodeURIComponent(n) + '&w=' + encodeURIComponent(w) + '&la=' + el.dataset.la + '&lo=' + el.dataset.lo + '&p=' + encodeURIComponent(el.dataset.p);
    var job = seen[qs] || (seen[qs] = fetch('/api/place?' + qs).then(function (r) { return r.status === 200 ? r.json() : null; }).catch(function () { return null; }));
    job.then(function (g) {
      if (!g || !g.r || !el.isConnected) return;
      el.innerHTML = '<a class="gp-link gp-rated" href="' + esc(g.u || search) + '" target="_blank" rel="noopener" title="' + esc((g.n || n) + ' on Google Maps') + '">'
        + '<b>&#9733; ' + Number(g.r).toFixed(1) + '</b> <span>' + Number(g.c).toLocaleString('en-GB') + ' Google review' + (g.c === 1 ? '' : 's') + '</span> &#8599;</a>';
    });
  }
  window.DMPlace = { fill: fill, scan: function (root) { (root || document).querySelectorAll('.gplace').forEach(fill); } };
  if (document.readyState !== 'loading') window.DMPlace.scan(); else document.addEventListener('DOMContentLoaded', function () { window.DMPlace.scan(); });
})();
