/* Fills "What it costs, and what is in it" on /trends/<slug> for signed-in partners.
   The figures live in /partner/dish-layers.js, which middleware.js only serves after sign-in.
   Without sign-in that file returns 401, window.DM_LAYERS stays undefined and the locked card stays as it is. */
(function () {
  var box = document.getElementById('dm-layers'), D = window.DM_LAYERS;
  if (!box || !D) return;
  var A = D[box.getAttribute('data-slug')];
  if (!A) return;
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var gbp = function (v) { return '£' + Number(v).toFixed(2); };
  var HOW = { grill: 'grilled', bake: 'baked', 'deep-fry': 'deep-fried', roast: 'roasted', boil: 'boiled', simmer: 'simmered', pan: 'cooked in a pan', steam: 'steamed', chill: 'chilled', freeze: 'frozen', raw: 'served raw', assemble: 'assembled rather than cooked', pour: 'poured over ice or straight from the bottle', brew: 'brewed to order', shake: 'shaken', stir: 'stirred', build: 'built over ice in the glass', draught: 'poured on draught or from the bottle', blend: 'blended', press: 'pressed or squeezed to order', mix: 'mixed more than one way', neat: 'poured neat' };
  var name = A.l, h = '<h2>' + (A.pb ? 'What it costs, and what is in it' : 'What is in it') + '</h2>';
  if (A.pb) {
    var b = A.pb, lead = '<b class="dl-big">' + gbp(b.med) + '</b><span>typical printed price</span>';
    h += '<div class="dl-price">' + lead + '</div>';
    var top = Math.max(b.q3 * 1.3, (A.cm || 0) * 1.15), pc = function (v) { return Math.max(0, Math.min(100, v / top * 100)).toFixed(1); };
    h += '<div class="dl-track" role="img" aria-label="Middle half of printed prices ' + gbp(b.q1) + ' to ' + gbp(b.q3) + ', typical ' + gbp(b.med) + '">' +
      '<i class="dl-band" style="left:' + pc(b.q1) + '%;width:' + (pc(b.q3) - pc(b.q1)).toFixed(1) + '%"></i>' +
      (A.cm ? '<i class="dl-course" style="left:' + pc(A.cm) + '%"></i>' : '') +
      '<i class="dl-med" style="left:' + pc(b.med) + '%"></i></div>';
    h += '<p class="dl-key"><span><i class="k-band"></i>middle half, ' + gbp(b.q1) + ' to ' + gbp(b.q3) + '</span><span><i class="k-med"></i>typical</span>' + (A.cm ? '<span><i class="k-course"></i>typical ' + esc(A.cw) + ', ' + gbp(A.cm) + '</span>' : '') + '</p>';
    var lines = [];
    if (A.cm) {
      var d = Math.round((b.med / A.cm - 1) * 100);
      lines.push(Math.abs(d) < 3 ? 'In line with the typical ' + esc(A.cw) + '.' : '<b>' + Math.abs(d) + '% ' + (d > 0 ? 'above' : 'below') + '</b> the typical ' + esc(A.cw) + '.');
    }
    var spread = Math.round((b.q3 / b.q1 - 1) * 100);
    lines.push(spread >= 60 ? 'A wide spread: the dearer end of the middle half is ' + spread + '% above the cheaper end, so there is room to price on quality.' :
      spread <= 25 ? 'A tight spread (' + spread + '% across the middle half): guests have a clear idea of what this costs.' :
      'The dearer end of the middle half is ' + spread + '% above the cheaper end.');
    if (A.cg) lines.push('Edinburgh menus print it <b>' + Math.abs(A.cg[2]) + '% ' + (A.cg[2] >= 0 ? 'dearer' : 'cheaper') + '</b> than Glasgow menus (' + gbp(A.cg[1]) + ' against ' + gbp(A.cg[0]) + ').');
    h += '<ul class="dl-reads">' + lines.map(function (x) { return '<li>' + x + '</li>'; }).join('') + '</ul>';
    h += '<p class="dl-n">From ' + b.n + ' printed prices on ' + b.v + ' Scottish menus.</p>';
  }
  if (A.tr) {
    var t = A.tr, row = function (k, a, cls) { return a && a.length ? '<div><dt>' + k + '</dt><dd class="dl-chips' + (cls || '') + '">' + a.map(function (x) { return '<span>' + esc(x) + '</span>'; }).join('') + '</dd></div>' : ''; };
    h += '<dl class="dl-rec">' + row('Built on', t.mn || t.core) + row(A.dk ? 'Also in it' : 'Kitchen basics it needs', t.mn ? t.core.filter(function (i) { return t.mn.indexOf(i) < 0; }) : []) + row('Often served with', t.usual) + row(A.dk ? 'How it is made' : 'How it is cooked', [HOW[t.m] || 'more than one way']) + row('Ranges it draws on', t.rg) + row('Usually contains', t.al, ' dl-al') + '</dl>';
    h += '<p class="dl-n">A typical ' + (A.dk ? 'make-up' : 'recipe') + ' for ' + esc(name) + ', written by Dream Menu: what guests are asking for, not any venue\'s ' + (A.dk ? 'drink' : 'dish') + '.' + (t.al && t.al.length ? ' Allergens are for range planning only, never for labelling a menu.' : '') + '</p>';
  }
  h += A.dk ? '<p class="dl-n">No price is shown: the menus Dream Menu has read are food menus, so drink prices are not on file yet.</p>' : '<p><a class="go" href="/analysis/prices">Check a price</a> · <a class="go" href="/analysis/ingredients">Look up ingredients</a></p>';
  box.classList.remove('pg-lock');
  box.innerHTML = h;
})();
