/* Price check on /analysis/prices: where a price sits among the printed prices read for a dish. Data: /partner/price-data.js. */
(function () {
  var D = window.DM_PRICE, root = document.getElementById('pc');
  if (!D || !root) return;
  var CN = { m: 'Mains', s: 'Starters', d: 'Sides', p: 'Desserts' }, WHERE = { a: 'Scotland', g: 'Glasgow', e: 'Edinburgh' };
  var $ = function (id) { return document.getElementById(id); };
  var course = $('pc-course'), dish = $('pc-dish'), city = $('pc-city'), price = $('pc-price'), out = $('pc-out');
  var gbp = function (v) { return '£' + v.toFixed(2); };
  function q(xs, p) { if (xs.length === 1) return xs[0]; var i = (xs.length - 1) * p, lo = Math.floor(i), hi = Math.min(lo + 1, xs.length - 1); return xs[lo] + (xs[hi] - xs[lo]) * (i - lo); }
  ['m', 's', 'd', 'p'].forEach(function (k) {
    if (D.dishes.some(function (x) { return x.c === k; })) { var o = document.createElement('option'); o.value = k; o.textContent = CN[k]; course.appendChild(o); }
  });
  function fillDishes() {
    dish.innerHTML = '';
    D.dishes.filter(function (x) { return x.c === course.value; }).forEach(function (x) { var o = document.createElement('option'); o.value = x.l; o.textContent = x.l; dish.appendChild(o); });
  }
  function draw() {
    var x = D.dishes.filter(function (r) { return r.c === course.value && r.l === dish.value; })[0];
    if (!x) return;
    var xs = x[city.value] || [], where = WHERE[city.value], note = '';
    if (xs.length < 6) { note = 'Too few ' + where + ' prices for this dish (' + xs.length + '), so this uses all of Scotland. '; xs = x.a; where = 'Scotland'; }
    var p = parseFloat(price.value), has = isFinite(p) && p > 0;
    var q1 = q(xs, .25), med = q(xs, .5), q3 = q(xs, .75), lo = xs[0], hi = xs[xs.length - 1];
    var W = Math.max(280, Math.min(900, out.clientWidth || 640)), H = 92, L = 14, R = 14, max = Math.max(hi, has ? p : 0) * 1.06, min = Math.min(lo, has ? p : lo) * 0.9;
    var X = function (v) { return L + (W - L - R) * (v - min) / (max - min); };
    var g = '<rect x="' + X(q1).toFixed(1) + '" y="26" width="' + Math.max(2, X(q3) - X(q1)).toFixed(1) + '" height="30" rx="4" fill="var(--c1)" fill-opacity=".22"/>';
    xs.forEach(function (v) { g += '<line x1="' + X(v).toFixed(1) + '" x2="' + X(v).toFixed(1) + '" y1="30" y2="52" stroke="var(--ink)" stroke-opacity=".38" stroke-width="1.5"/>'; });
    g += '<line x1="' + X(med).toFixed(1) + '" x2="' + X(med).toFixed(1) + '" y1="24" y2="58" stroke="var(--c1)" stroke-width="2.5"/>';
    var tx = Math.max(L + 44, Math.min(W - R - 44, X(med)));
    g += '<text x="' + tx.toFixed(1) + '" y="74" text-anchor="middle">typical ' + gbp(med) + '</text>';
    g += '<text x="' + L + '" y="88">' + gbp(lo) + '</text><text x="' + (W - R) + '" y="88" text-anchor="end">' + gbp(hi) + '</text>';
    var say, sub;
    if (has) {
      var below = xs.filter(function (v) { return v < p; }).length, share = Math.round(100 * below / xs.length);
      g += '<path d="M' + X(p).toFixed(1) + ' 22 l-7 -12 h14 z" fill="var(--c2)"/><line x1="' + X(p).toFixed(1) + '" x2="' + X(p).toFixed(1) + '" y1="22" y2="58" stroke="var(--c2)" stroke-width="2.5"/>';
      var band = p < q1 ? 'below the middle half of the market' : p > q3 ? 'above the middle half of the market' : 'inside the middle half of the market';
      say = gbp(p) + ' is dearer than ' + share + '% of the ' + xs.length + ' ' + x.l.toLowerCase() + ' prices read in ' + where + '.';
      sub = note + 'That is ' + band + ', which runs from ' + gbp(q1) + ' to ' + gbp(q3) + '. ' + (p > med ? 'It is ' + Math.round(100 * (p / med - 1)) + '% above the typical price.' : p < med ? 'It is ' + Math.round(100 * (1 - p / med)) + '% below the typical price.' : 'It matches the typical price.');
    } else {
      say = x.l + ' typically costs ' + gbp(med) + ' in ' + where + '.';
      sub = note + 'The middle half of the ' + xs.length + ' prices read run from ' + gbp(q1) + ' to ' + gbp(q3) + '. Type a price to see where it sits.';
    }
    out.innerHTML = '<p class="pc-say">' + say + '</p><p class="pc-sub">' + sub + '</p>'
      + '<svg class="pc-strip" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Every ' + x.l + ' price read in ' + where + ', from ' + gbp(lo) + ' to ' + gbp(hi) + '">' + g + '</svg>'
      + '<div class="pc-facts"><div><b>' + gbp(med) + '</b><span>typical price</span></div><div><b>' + gbp(q1) + ' to ' + gbp(q3) + '</b><span>middle half</span></div>'
      + '<div><b>' + xs.length + '</b><span>prices read</span></div>' + (x.d ? '<div><b>' + x.d.toFixed(1) + '%</b><span>of guests name it</span></div>' : '') + '</div>';
  }
  course.addEventListener('change', function () { fillDishes(); draw(); });
  [dish, city].forEach(function (el) { el.addEventListener('change', draw); });
  price.addEventListener('input', draw);
  fillDishes(); draw();
  var rt; window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(draw, 150); });
})();
