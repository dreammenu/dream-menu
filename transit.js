/* Transport lines on the venue map (9 Dec 2026).
   A switchable layer with London's Underground, Elizabeth line, Overground, DLR, Tramlink and cable car,
   plus the Glasgow Subway, Edinburgh Trams and Manchester Metrolink (these three drawn stop to stop),
   drawn in each line's own colour with stations shown from zoom 12. The line data (transit-london.js, about
   120 KB) is only fetched the first time the layer is switched on. The choice is remembered on this device,
   and /map?transit=1 opens the map with the layer on, centred on London.
   Where lines share track (Circle, District and Hammersmith & City, for example) the colours alternate in
   short dashes so every line stays visible. */
(function () {
  var map = window.dmMap, box = document.getElementById('fTransit');
  if (!map || !box) return;

  var COL = {
    'Bakerloo': '#B36305', 'Central': '#E32017', 'Circle': '#FFD300', 'District': '#00782A',
    'Hammersmith & City': '#F3A9BB', 'Jubilee': '#A0A5A9', 'Metropolitan': '#9B0056', 'Northern': '#000000',
    'Piccadilly': '#003688', 'Victoria': '#0098D4', 'Waterloo & City': '#95CDBA', 'Elizabeth line': '#6950A1',
    'London Overground': '#EE7C0E', 'DLR': '#00A4A7', 'Tramlink': '#84B817', 'IFS Cloud Cable Car': '#E21836',
    'Glasgow Subway': '#FF6600', 'Edinburgh Trams': '#B5121B', 'Metrolink': '#E8A800'
  };
  var SHOW = { 'IFS Cloud Cable Car': 'Cable car' };
  var LONDON = L.latLngBounds([51.28, -0.52], [51.70, 0.34]);
  /* Cities with lines on the layer: switching it on elsewhere opens London. */
  var COVER = [LONDON, L.latLngBounds([55.80, -4.40], [55.92, -4.15]), L.latLngBounds([55.90, -3.40], [56.00, -3.10]), L.latLngBounds([53.33, -2.45], [53.65, -2.05])];
  function covered(c) { return COVER.some(function (b) { return b.contains(c); }); }
  var KEY = 'dm-transit';

  map.createPane('transit').style.zIndex = 420;
  var renderer = L.svg({ pane: 'transit', padding: 0.4 });
  var group = L.layerGroup(), stations = L.layerGroup(), lines = [], casings = [], built = false, loading = false;

  function dark() {
    var t = document.documentElement.getAttribute('data-theme');
    return t ? t === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
  }
  function colour(name) { return name === 'Northern' && dark() ? '#d9d9d9' : COL[name]; }
  function label(name) { return SHOW[name] || name; }
  function width() { var z = map.getZoom(); return z >= 15 ? 6 : z >= 13 ? 4.5 : z >= 11 ? 3.2 : 2.2; }

  function load(cb) {
    if (window.DM_TRANSIT) return cb();
    if (loading) return;
    loading = true;
    var s = document.createElement('script');
    s.src = '/transit-london.js?v=20261209b'; /* change v whenever the line data changes, so cached copies are skipped */
    s.onload = function () { loading = false; cb(); };
    s.onerror = function () { loading = false; box.checked = false; note('The transport lines could not load. Try again in a moment.'); };
    document.head.appendChild(s);
  }

  function note(t) { var n = document.getElementById('trNote'); if (n) { n.textContent = t || ''; n.hidden = !t; } }

  function build() {
    var T = window.DM_TRANSIT, names = T.lines;
    T.seg.forEach(function (s) {
      var flat = s[1], pts = [];
      for (var i = 0; i < flat.length; i += 2) pts.push([flat[i], flat[i + 1]]);
      var c = L.polyline(pts, { renderer: renderer, interactive: false, color: '#fff', weight: 4, opacity: 0.9, lineCap: 'round', lineJoin: 'round' });
      casings.push(c); group.addLayer(c);
      var n = s[0].length, tip = s[0].map(function (k) { return label(names[k]); }).join(', ');
      s[0].forEach(function (k, j) {
        var p = L.polyline(pts, { renderer: renderer, color: COL[names[k]], weight: 2, opacity: 1, lineCap: n > 1 ? 'butt' : 'round', lineJoin: 'round' });
        p._dm = { name: names[k], n: n, j: j };
        p.bindTooltip(tip, { sticky: true, direction: 'top', className: 'tr-tip' });
        lines.push(p); group.addLayer(p);
      });
    });
    T.st.forEach(function (s) {
      var many = s[3].length > 1;
      var m = L.circleMarker([s[1], s[2]], { renderer: renderer, radius: many ? 4.5 : 3, weight: many ? 2 : 1.5, color: '#1a1a1a', fillColor: '#fff', fillOpacity: 1 });
      m.bindTooltip('<b>' + s[0].replace(/[<>&]/g, '') + '</b><br>' + s[3].map(function (k) {
        return '<i class="tr-dot" style="background:' + COL[names[k]] + '"></i>' + label(names[k]);
      }).join('<br>'), { direction: 'top', offset: [0, -4], className: 'tr-tip' });
      stations.addLayer(m);
    });
    built = true;
  }

  function restyle() {
    if (!built) return;
    var w = width(), d = Math.max(6, w * 2.4), dk = dark(), z = map.getZoom();
    casings.forEach(function (c) { c.setStyle({ weight: w + 2.5, color: dk ? '#141414' : '#ffffff' }); });
    lines.forEach(function (p) {
      var o = p._dm;
      p.setStyle({
        weight: w, color: colour(o.name),
        dashArray: o.n > 1 ? d + ' ' + d * (o.n - 1) : null,
        dashOffset: o.n > 1 ? String(-o.j * d) : null
      });
    });
    var stroke = dk ? '#f2f2f2' : '#1a1a1a', fill = dk ? '#1a1a1a' : '#ffffff';
    stations.eachLayer(function (m) { m.setStyle({ color: stroke, fillColor: fill }); });
    if (z >= 12) { if (!group.hasLayer(stations)) group.addLayer(stations); }
    else if (group.hasLayer(stations)) group.removeLayer(stations);
  }

  var ATTR = 'Transport lines: <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors, NaPTAN (OGL), Wikipedia';
  function on(fly) {
    load(function () {
      if (!built) build();
      if (!map.hasLayer(group)) group.addTo(map);
      map.attributionControl.addAttribution(ATTR);
      restyle();
      document.getElementById('trKey').hidden = false;
      if (fly && !covered(map.getCenter())) goLondon();
      else if (fly && map.getZoom() < 10) map.setView(map.getCenter(), 11);
    });
  }
  /* Open the London guide on the map (panel, breadcrumb and view), or just move there if that is not available. */
  function goLondon() {
    if (!(window.dmGoMarket && window.dmGoMarket('city-london-united-kingdom'))) map.flyToBounds(LONDON.pad(-0.2), { duration: 0.8 });
  }
  function off() {
    if (map.hasLayer(group)) map.removeLayer(group);
    map.attributionControl.removeAttribution(ATTR);
    document.getElementById('trKey').hidden = true;
  }
  function save(v) { try { localStorage.setItem(KEY, v ? '1' : '0'); } catch (e) {} }

  box.addEventListener('change', function () { note(''); save(box.checked); box.checked ? on(true) : off(); });
  map.on('zoomend', restyle);
  try { matchMedia('(prefers-color-scheme: dark)').addEventListener('change', restyle); } catch (e) {}
  new MutationObserver(restyle).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });

  /* Start on if the link asks for it, or if this visitor left it on last time (without moving their view). */
  var q = null, kept = null;
  try { q = new URLSearchParams(location.search).get('transit'); } catch (e) {}
  try { kept = localStorage.getItem(KEY); } catch (e) {}
  if (q === '1') { box.checked = true; on(!location.hash); }
  else if (q !== '0' && kept === '1') { box.checked = true; on(false); }
})();
