// Google rating for one venue (13 Dec 2026). Called by /gplace.js when someone opens a venue on /map or a venue page.
// Looks the venue up live with the Google Places API (Text Search, New) and returns its Google rating, review count
// and Google Maps link. Nothing is stored: Google's terms do not allow keeping ratings, so each look-up is live.
// Needs GOOGLE_PLACES_API_KEY in Vercel (Project > Settings > Environment Variables, Production). Without it the
// function answers 204 and the page shows only the Google Maps search link.
const LOOSE = new Set(['the', 'and', 'bar', 'cafe', 'restaurant', 'kitchen', 'co', 'coffee', 'at', 'of', 'by', 'pub', 'hotel', 'house', 'glasgow', 'edinburgh']);
const words = s => String(s || '').normalize('NFKD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[’'`]/g, '').split(/[^a-z0-9]+/).filter(w => w && !LOOSE.has(w));
// how far (km) Google's place may be from our pin, by how exactly the pin is placed
const RANGE = { exact: 1.5, street: 2, neighbourhood: 5, area: 5, town: 15, citycentre: 15, city: 20, region: 40 };
function km(a, b, c, d) {
  const r = Math.PI / 180, x = Math.sin((c - a) * r / 2) ** 2 + Math.cos(a * r) * Math.cos(c * r) * Math.sin((d - b) * r / 2) ** 2;
  return 12742 * Math.asin(Math.sqrt(x));
}
module.exports = async (req, res) => {
  res.setHeader('Cache-Control', 'no-store');
  const key = process.env.GOOGLE_PLACES_API_KEY;
  const ref = String(req.headers.referer || req.headers.origin || '');
  if (!/^https?:\/\/([a-z0-9-]+\.)*(dream-menu\.com|vercel\.app)(:|\/|$)|^https?:\/\/localhost(:|\/|$)/.test(ref)) { res.statusCode = 403; return res.end(); }
  if (!key) { res.statusCode = 204; return res.end(); }
  const q = req.query || {};
  const n = String(q.n || '').slice(0, 120), where = String(q.w || '').slice(0, 160);
  const la = parseFloat(q.la), lo = parseFloat(q.lo), p = String(q.p || '');
  if (!n || !isFinite(la) || !isFinite(lo) || !RANGE[p]) { res.statusCode = 204; return res.end(); }
  try {
    const r = await fetch('https://places.googleapis.com/v1/places:searchText', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-Goog-Api-Key': key,
        'X-Goog-FieldMask': 'places.displayName,places.rating,places.userRatingCount,places.googleMapsUri,places.location' },
      body: JSON.stringify({ textQuery: where ? n + ', ' + where : n, pageSize: 3,
        locationBias: { circle: { center: { latitude: la, longitude: lo }, radius: Math.min(50000, RANGE[p] * 1000) } } })
    });
    if (!r.ok) { res.statusCode = 204; return res.end(); }
    const want = words(n);
    const hit = ((await r.json()).places || []).find(pl => {
      const got = words(pl.displayName && pl.displayName.text);
      const named = want.length ? want.some(w => got.includes(w)) : true;
      const near = pl.location && km(la, lo, pl.location.latitude, pl.location.longitude) <= RANGE[p];
      return named && near && pl.rating;
    });
    if (!hit) { res.statusCode = 204; return res.end(); }
    res.setHeader('Content-Type', 'application/json');
    res.end(JSON.stringify({ r: hit.rating, c: hit.userRatingCount || 0, u: hit.googleMapsUri, n: hit.displayName && hit.displayName.text }));
  } catch (e) { res.statusCode = 204; res.end(); }
};
