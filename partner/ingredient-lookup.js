/* Dish look-up on /analysis/ingredients: the typical recipe behind a dish. Data: /partner/ingredient-data.js. */
(function () {
  var D = window.DM_INGR, root = document.getElementById('il');
  if (!D || !root) return;
  var CN = { s: 'Starters', m: 'Mains', d: 'Sides', p: 'Desserts' }, ONE = { s: 'starter', m: 'main', d: 'side', p: 'dessert' };
  var course = document.getElementById('il-course'), dish = document.getElementById('il-dish'), out = document.getElementById('il-out');
  var HOW = { grill: 'grilled', bake: 'baked', 'deep-fry': 'deep-fried', roast: 'roasted', boil: 'boiled', simmer: 'simmered', pan: 'cooked in a pan', steam: 'steamed', chill: 'chilled', freeze: 'frozen', raw: 'served raw', assemble: 'assembled rather than cooked' };
  var esc = function (t) { return String(t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var cap = function (t) { return t.charAt(0).toUpperCase() + t.slice(1); };
  var chips = function (xs, cls) { return xs.length ? '<ul class="il-chips ' + cls + '">' + xs.map(function (x) { return '<li>' + esc(cap(x)) + '</li>'; }).join('') + '</ul>' : '<p class="il-none">None in the typical recipe</p>'; };
  ['s', 'm', 'd', 'p'].forEach(function (k) { var o = document.createElement('option'); o.value = k; o.textContent = CN[k]; course.appendChild(o); });
  course.value = 'm';
  function fill() {
    dish.innerHTML = '';
    D.dishes.filter(function (x) { return x.c === course.value; }).forEach(function (x) { var o = document.createElement('option'); o.value = x.l; o.textContent = x.l + ' (' + x.s.toFixed(1) + '%)'; dish.appendChild(o); });
  }
  function draw() {
    var x = D.dishes.filter(function (r) { return r.c === course.value && r.l === dish.value; })[0];
    if (!x) return;
    out.innerHTML = '<p class="il-say">' + esc(x.l) + ': chosen by ' + x.s.toFixed(1) + '% of guests as their ' + ONE[x.c] + '. Usually ' + (HOW[x.m] || 'cooked in more than one way') + '.</p>'
      + '<div class="il-grid"><div><h4>Built on</h4>' + chips(x.main, 'core') + '</div>'
      + '<div><h4>Kitchen basics it needs</h4>' + (x.basic.length ? chips(x.basic, '') : '<p class="il-none">None beyond what it is built on</p>') + '</div>'
      + '<div><h4>Often served with</h4>' + (x.side.length ? chips(x.side, '') : '<p class="il-none">Nothing in particular</p>') + '</div>'
      + '<div><h4>Wholesale ranges</h4>' + chips(x.rg, '') + '</div>'
      + '<div><h4>Usually contains (allergens)</h4>' + chips(x.al.concat(x.alu.map(function (a) { return a + ' (from what it is served with)'; })), 'al') + '</div></div>'
      + '<p class="il-foot">A typical recipe, for range planning. It does not describe any venue’s dish and must not be used to label a menu.</p>';
  }
  course.addEventListener('change', function () { fill(); draw(); });
  dish.addEventListener('change', draw);
  fill(); draw();
})();
