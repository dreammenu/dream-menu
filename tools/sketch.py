"""Hand-drawn style line sketches for Dream Menu pages (8 Dec 2026).

Everything here is original drawing: simple landmark shapes composed into a skyline, drawn as slightly wobbly ink
lines (seeded, so a city always draws the same way). Output is inline SVG that uses currentColor, so it follows the
page's ink colour in light and dark themes.

  skyline(slug, items, water=False, birds=True)  ->  '<svg ...>'   (viewBox 1000 x 190, ground at y=170)
  doodle(name)                                    ->  '<svg ...>'   small food doodles for page heroes
"""
import math, random, zlib

G = 170.0  # ground line


class Pen:
    def __init__(self, seed, wob=0.9):
        self.r = random.Random(seed)
        self.d = []
        self.wob = wob

    def j(self, v, k=1.0):
        return v + self.r.uniform(-self.wob, self.wob) * k

    def line(self, pts, close=False, step=14):
        """A polyline with a little hand tremor: long segments are split and nudged."""
        out = []
        P = list(pts) + ([pts[0]] if close else [])
        for (x1, y1), (x2, y2) in zip(P, P[1:]):
            n = max(1, int(math.hypot(x2 - x1, y2 - y1) // step))
            for i in range(n):
                t = i / n
                out.append((self.j(x1 + (x2 - x1) * t), self.j(y1 + (y2 - y1) * t)))
        out.append((self.j(P[-1][0]), self.j(P[-1][1])))
        self.d.append('M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in out))

    def arc(self, cx, cy, rx, ry, a0, a1, n=None):
        n = n or max(6, int(abs(a1 - a0) * max(rx, ry) / 9))
        pts = [(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
        self.line(pts, step=999)

    def dot(self, x, y, r=1.1):
        self.d.append(f'M{x - r:.1f} {y:.1f} a{r} {r} 0 1 0 {2 * r:.1f} 0 a{r} {r} 0 1 0 {-2 * r:.1f} 0')

    def svg(self, vb, cls, label, width=1.4):
        return (f'<svg class="{cls}" viewBox="{vb}" role="img" aria-label="{label}" fill="none" stroke="currentColor" '
                f'stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">'
                f'<path d="{" ".join(self.d)}"/></svg>')


# ------------------------------------------------------------------ landmark glyphs
# Each takes (pen, x, w-scale) and returns its width. Drawn from the ground line upward.

def windows(p, x, w, top, rows=3, cols=2):
    for r in range(rows):
        for c in range(cols):
            if p.r.random() < .6:
                p.dot(x + w * (c + 1) / (cols + 1), top + 10 + r * 11, .9)


def block(p, x, s=1):
    w = p.r.uniform(26, 44) * s; h = p.r.uniform(30, 70) * s
    p.line([(x, G), (x, G - h), (x + w, G - h), (x + w, G)])
    if p.r.random() < .5:
        windows(p, x, w, G - h, rows=min(4, int(h // 14)), cols=2)
    return w


def skyscraper(p, x, s=1):
    w = p.r.uniform(26, 36) * s; h = p.r.uniform(95, 135) * s
    p.line([(x, G), (x, G - h), (x + w, G - h), (x + w, G)])
    for k in range(1, 4):
        p.line([(x + w * k / 4, G - h + 6), (x + w * k / 4, G - 4)], step=30)
    if p.r.random() < .5:
        p.line([(x + w / 2, G - h), (x + w / 2, G - h - 16 * s)])
    return w


def stepped(p, x, s=1):  # art deco set-backs with a mast
    w = 44 * s; c = x + w / 2
    tiers = [(w, 80), (w * .72, 108), (w * .48, 130), (w * .26, 146)]
    for tw, th in tiers:
        p.line([(c - tw / 2, G - th + 26 if tw != w else G), (c - tw / 2, G - th * s), (c + tw / 2, G - th * s), (c + tw / 2, G - th + 26 if tw != w else G)])
    p.line([(c, G - 146 * s), (c, G - 170 * s)])
    return w


def crown_spire(p, x, s=1):  # tower with stacked arches and a needle top
    w = 34 * s; c = x + w / 2
    p.line([(x, G), (x, G - 100 * s), (x + w, G - 100 * s), (x + w, G)])
    for k in range(3):
        p.arc(c, G - (100 + k * 9) * s, w / 2 - k * 5, 12 - k * 2, math.pi, 2 * math.pi)
    p.line([(c, G - 128 * s), (c, G - 158 * s)])
    return w


def spire(p, x, s=1):  # church: nave, tower, spire
    w = 46 * s
    p.line([(x, G), (x, G - 34 * s), (x + 22 * s, G - 34 * s), (x + 22 * s, G)])
    p.line([(x, G - 34 * s), (x + 11 * s, G - 46 * s), (x + 22 * s, G - 34 * s)])
    tx = x + 24 * s
    p.line([(tx, G), (tx, G - 70 * s), (tx + 18 * s, G - 70 * s), (tx + 18 * s, G)])
    p.line([(tx - 1, G - 70 * s), (tx + 9 * s, G - 118 * s), (tx + 19 * s, G - 70 * s)])
    p.arc(tx + 9 * s, G - 56 * s, 4 * s, 6 * s, math.pi, 2 * math.pi)
    return w


def gothic(p, x, s=1):  # gothic monument / university tower
    w = 30 * s; c = x + w / 2
    p.line([(x, G), (x, G - 92 * s), (x + w, G - 92 * s), (x + w, G)])
    p.line([(x - 4 * s, G - 92 * s), (c, G - 140 * s), (x + w + 4 * s, G - 92 * s)])
    for dx in (0, w):
        p.line([(x + dx, G - 92 * s), (x + dx, G - 108 * s)])
    p.line([(c, G - 140 * s), (c, G - 150 * s)])
    p.arc(c, G - 60 * s, 6 * s, 10 * s, math.pi, 2 * math.pi)
    return w


def dome(p, x, s=1):  # drum, dome, lantern
    w = 64 * s; c = x + w / 2
    p.line([(x, G), (x, G - 40 * s), (x + w, G - 40 * s), (x + w, G)])
    for k in range(1, 6):
        p.line([(x + w * k / 6, G - 36 * s), (x + w * k / 6, G - 4)], step=40)
    p.line([(x + 10 * s, G - 40 * s), (x + 10 * s, G - 52 * s), (x + w - 10 * s, G - 52 * s), (x + w - 10 * s, G - 40 * s)])
    p.arc(c, G - 52 * s, w / 2 - 10 * s, 30 * s, math.pi, 2 * math.pi)
    p.line([(c - 3 * s, G - 82 * s), (c - 3 * s, G - 92 * s), (c + 3 * s, G - 92 * s), (c + 3 * s, G - 82 * s)])
    p.line([(c, G - 92 * s), (c, G - 100 * s)])
    return w


def onion(p, x, s=1):  # onion dome / minaret
    w = 30 * s; c = x + w / 2
    p.line([(x + 6 * s, G), (x + 6 * s, G - 60 * s), (x + w - 6 * s, G - 60 * s), (x + w - 6 * s, G)])
    pts = [(c + 12 * s * math.sin(t / 10 * math.pi) * (1 - t / 14), G - 60 * s - t * 3.2 * s) for t in range(0, 11)]
    p.line(pts, step=999)
    p.line([(c - (x2 - c), y) for x2, y in pts], step=999)
    p.line([(c, G - 92 * s), (c, G - 102 * s)])
    return w


def clock(p, x, s=1):  # clock tower with a pointed roof
    w = 24 * s; c = x + w / 2
    p.line([(x, G), (x, G - 104 * s), (x + w, G - 104 * s), (x + w, G)])
    p.line([(x - 3 * s, G - 104 * s), (x + w + 3 * s, G - 104 * s)])
    p.arc(c, G - 90 * s, 7 * s, 7 * s, 0, 2 * math.pi)
    p.line([(c, G - 90 * s), (c, G - 95 * s)], step=99); p.line([(c, G - 90 * s), (c + 4 * s, G - 90 * s)], step=99)
    p.line([(x - 2 * s, G - 104 * s), (c, G - 138 * s), (x + w + 2 * s, G - 104 * s)])
    p.line([(c, G - 138 * s), (c, G - 148 * s)])
    return w


def castle(p, x, s=1, hill=True):  # castle on a rock
    w = 150 * s
    if hill:
        p.line([(x, G), (x + 20 * s, G - 30 * s), (x + 50 * s, G - 44 * s), (x + 110 * s, G - 48 * s), (x + 140 * s, G - 26 * s), (x + w, G)])
    b = G - (46 if hill else 0) * s
    p.line([(x + 40 * s, b), (x + 40 * s, b - 34 * s), (x + 118 * s, b - 34 * s), (x + 118 * s, b)])
    for k in range(9):
        bx = x + 40 * s + k * 9 * s
        p.line([(bx, b - 34 * s), (bx, b - 40 * s), (bx + 5 * s, b - 40 * s), (bx + 5 * s, b - 34 * s)], step=99)
    p.line([(x + 62 * s, b - 34 * s), (x + 62 * s, b - 60 * s), (x + 78 * s, b - 60 * s), (x + 78 * s, b - 34 * s)])
    p.line([(x + 60 * s, b - 60 * s), (x + 70 * s, b - 70 * s), (x + 80 * s, b - 60 * s)])
    p.line([(x + 70 * s, b - 70 * s), (x + 70 * s, b - 82 * s), (x + 80 * s, b - 78 * s), (x + 70 * s, b - 75 * s)])
    return w


def wheel(p, x, s=1):  # observation wheel
    r = 46 * s; c = x + r + 4; cy = G - r - 14 * s
    p.arc(c, cy, r, r, 0, 2 * math.pi, n=40)
    for k in range(12):
        a = k * math.pi / 6
        p.line([(c, cy), (c + r * math.cos(a), cy + r * math.sin(a))], step=99)
        p.line([(c + (r + 3) * math.cos(a) - 2, cy + (r + 3) * math.sin(a)), (c + (r + 3) * math.cos(a) + 2, cy + (r + 3) * math.sin(a))], step=99)
    p.line([(c - 24 * s, G), (c, cy), (c + 24 * s, G)])
    return 2 * r + 8


def lattice(p, x, s=1):  # lattice tower (an A-frame with platforms)
    w = 70 * s; c = x + w / 2; h = 150 * s
    p.line([(x, G), (c - 4 * s, G - h), (c + 4 * s, G - h), (x + w, G)])
    p.arc(c, G, 20 * s, 22 * s, math.pi, 2 * math.pi)
    for f in (.32, .62):
        y = G - h * f; half = (w / 2) * (1 - f) + 4 * s
        p.line([(c - half - 3, y), (c + half + 3, y)])
    for f0, f1 in ((0, .32), (.32, .62), (.62, .95)):
        y0, y1 = G - h * f0, G - h * f1
        h0, h1 = (w / 2) * (1 - f0), (w / 2) * (1 - f1) + 4 * s
        p.line([(c - h0 + 6, y0 - 2), (c + h1 - 6, y1 + 2)], step=40)
        p.line([(c + h0 - 6, y0 - 2), (c - h1 + 6, y1 + 2)], step=40)
    p.line([(c, G - h), (c, G - h - 14 * s)])
    return w


def needle(p, x, s=1, pod=True):  # tall slim tower with a pod
    w = 34 * s; c = x + w / 2
    p.line([(c - 6 * s, G), (c - 3 * s, G - 120 * s)]); p.line([(c + 6 * s, G), (c + 3 * s, G - 120 * s)])
    if pod:
        p.line([(c - 15 * s, G - 120 * s), (c + 15 * s, G - 120 * s), (c + 10 * s, G - 134 * s), (c - 10 * s, G - 134 * s)], close=True)
    p.line([(c, G - 134 * s), (c, G - 168 * s)])
    return w


def pagoda(p, x, s=1):
    w = 60 * s; c = x + w / 2
    for k in range(5):
        y = G - k * 22 * s; hw = (w / 2) - k * 5 * s
        p.line([(c - hw + 6 * s, y), (c - hw + 6 * s, y - 14 * s)])
        p.line([(c + hw - 6 * s, y), (c + hw - 6 * s, y - 14 * s)])
        p.line([(c - hw - 4 * s, y - 12 * s), (c - hw + 2 * s, y - 20 * s), (c + hw - 2 * s, y - 20 * s), (c + hw + 4 * s, y - 12 * s)])
    p.line([(c, G - 110 * s), (c, G - 136 * s)])
    return w


def prang(p, x, s=1):  # temple tower
    w = 54 * s; c = x + w / 2
    p.line([(x, G), (x + 8 * s, G - 24 * s), (x + w - 8 * s, G - 24 * s), (x + w, G)])
    pts = [(c + (w / 2 - 12 * s) * (1 - (t / 10) ** 1.6), G - 24 * s - t * 9 * s) for t in range(11)]
    p.line(pts, step=999); p.line([(2 * c - a, b) for a, b in pts], step=999)
    for t in (3, 6):
        p.line([(c - (w / 2 - 12 * s) * (1 - (t / 10) ** 1.6), G - 24 * s - t * 9 * s), (c + (w / 2 - 12 * s) * (1 - (t / 10) ** 1.6), G - 24 * s - t * 9 * s)])
    p.line([(c, G - 114 * s), (c, G - 130 * s)])
    return w


def gherkin(p, x, s=1):
    w = 34 * s; c = x + w / 2
    pts = [(c + 17 * s * math.sin(math.pi * (t / 20) ** .8), G - t * 5.6 * s) for t in range(21)]
    p.line(pts, step=999); p.line([(2 * c - a, b) for a, b in pts], step=999)
    for k in range(1, 5):
        p.line([(c - 15 * s, G - k * 20 * s), (c + 15 * s, G - (k * 20 + 14) * s)], step=99)
    return w


def shard(p, x, s=1):
    w = 50 * s; c = x + w / 2
    p.line([(x, G), (c - 3 * s, G - 160 * s)]); p.line([(x + w, G), (c + 5 * s, G - 150 * s)])
    p.line([(x + 16 * s, G), (c, G - 120 * s)], step=40)
    return w


def pyramid(p, x, s=1):  # tall slim pyramid tower
    w = 40 * s; c = x + w / 2
    p.line([(x, G), (c, G - 150 * s), (x + w, G)])
    p.line([(x + 6 * s, G - 30 * s), (x + 2 * s, G - 44 * s)], step=99)
    p.line([(x + w - 6 * s, G - 30 * s), (x + w - 2 * s, G - 44 * s)], step=99)
    return w


def arches(p, x, s=1):  # arcade / amphitheatre
    w = 110 * s
    p.line([(x, G), (x, G - 56 * s), (x + w, G - 64 * s), (x + w, G)])
    for row, (y0, ah) in enumerate(((G, 18), (G - 22 * s, 14), (G - 40 * s, 10))):
        for k in range(7):
            ax = x + 6 * s + k * 15 * s
            p.arc(ax + 5 * s, y0 - ah * s, 5 * s, 6 * s, math.pi, 2 * math.pi, n=6)
    return w


def canal(p, x, s=1, n=None):  # gabled narrow houses
    n = n or p.r.randint(3, 5); cx = x
    for i in range(n):
        w = p.r.uniform(16, 22) * s; h = p.r.uniform(48, 74) * s
        top = G - h
        style = p.r.choice(('step', 'bell', 'point'))
        p.line([(cx, G), (cx, top)])
        if style == 'point':
            p.line([(cx, top), (cx + w / 2, top - 12 * s), (cx + w, top)])
        elif style == 'step':
            p.line([(cx, top), (cx + 3 * s, top), (cx + 3 * s, top - 5 * s), (cx + 6 * s, top - 5 * s), (cx + 6 * s, top - 10 * s), (cx + w - 6 * s, top - 10 * s),
                    (cx + w - 6 * s, top - 5 * s), (cx + w - 3 * s, top - 5 * s), (cx + w - 3 * s, top), (cx + w, top)])
        else:
            p.arc(cx + w / 2, top, w / 2, 10 * s, math.pi, 2 * math.pi, n=8)
        p.line([(cx + w, top), (cx + w, G)])
        for r in range(int(h // 16)):
            p.dot(cx + w * .3, top + 10 + r * 15, .9); p.dot(cx + w * .7, top + 10 + r * 15, .9)
        cx += w + 1
    return cx - x


def crane(p, x, s=1):  # dockside cantilever crane
    w = 90 * s
    p.line([(x + 30 * s, G), (x + 34 * s, G - 110 * s)]); p.line([(x + 46 * s, G), (x + 42 * s, G - 110 * s)])
    for k in range(5):
        y = G - k * 22 * s
        p.line([(x + 31 * s, y - 2), (x + 45 * s, y - 20 * s)], step=99)
    p.line([(x, G - 110 * s), (x + w, G - 110 * s), (x + w, G - 120 * s), (x, G - 120 * s)], close=True)
    p.line([(x + 6 * s, G - 120 * s), (x + 38 * s, G - 140 * s), (x + w - 6 * s, G - 120 * s)])
    p.line([(x + w - 12 * s, G - 110 * s), (x + w - 12 * s, G - 70 * s)], step=99)
    p.line([(x + w - 16 * s, G - 70 * s), (x + w - 8 * s, G - 70 * s)], step=99)
    return w


def gantry(p, x, s=1):  # shipyard gantry crane
    w = 80 * s
    p.line([(x + 6 * s, G), (x + 6 * s, G - 120 * s)]); p.line([(x + w - 6 * s, G), (x + w - 6 * s, G - 120 * s)])
    p.line([(x, G - 120 * s), (x + w, G - 120 * s), (x + w, G - 130 * s), (x, G - 130 * s)], close=True)
    p.line([(x + w / 2, G - 120 * s), (x + w / 2, G - 80 * s)], step=99)
    return w


def armadillo(p, x, s=1):  # overlapping shell roofs
    w = 120 * s
    for k, (cx, rx, ry) in enumerate(((x + 30 * s, 32, 30), (x + 54 * s, 34, 40), (x + 78 * s, 34, 46), (x + 98 * s, 24, 32))):
        p.arc(cx, G, rx * s, ry * s, math.pi, 1.98 * math.pi)
    return w


def susp(p, x, s=1):  # suspension bridge
    w = 230 * s; deck = G - 26 * s
    t1, t2 = x + 50 * s, x + w - 50 * s
    for t in (t1, t2):
        p.line([(t - 5 * s, G), (t - 5 * s, G - 110 * s)]); p.line([(t + 5 * s, G), (t + 5 * s, G - 110 * s)])
        p.line([(t - 5 * s, G - 70 * s), (t + 5 * s, G - 70 * s)], step=99); p.line([(t - 5 * s, G - 100 * s), (t + 5 * s, G - 100 * s)], step=99)
    p.line([(x, deck), (x + w, deck)])
    cable = [(t1 + (t2 - t1) * i / 20, G - 108 * s + 4 * 70 * s * (i / 20) * (1 - i / 20)) for i in range(21)]
    p.line(cable, step=999)
    p.line([(x, deck - 4), (t1, G - 108 * s)], step=999); p.line([(t2, G - 108 * s), (x + w, deck - 4)], step=999)
    for i in range(2, 19, 2):
        cx, cy = cable[i]
        p.line([(cx, cy), (cx, deck)], step=999)
    return w


def archbridge(p, x, s=1):  # steel arch bridge
    w = 200 * s; deck = G - 30 * s
    p.line([(x, deck), (x + w, deck)])
    p.arc(x + w / 2, deck + 18 * s, w / 2 - 12 * s, 70 * s, math.pi, 2 * math.pi, n=30)
    p.arc(x + w / 2, deck + 18 * s, w / 2 - 22 * s, 56 * s, math.pi, 2 * math.pi, n=26)
    for k in range(1, 10):
        xx = x + 12 * s + (w - 24 * s) * k / 10
        p.line([(xx, deck), (xx, deck - 8 * s - 40 * s * math.sin(math.pi * k / 10))], step=999)
    for px in (x + 4 * s, x + w - 20 * s):
        p.line([(px, G), (px, deck - 18 * s), (px + 16 * s, deck - 18 * s), (px + 16 * s, G)])
    return w


def stonebridge(p, x, s=1):  # old stone arches over water
    w = 150 * s; deck = G - 24 * s
    p.line([(x, deck), (x + w, deck)])
    for k in range(4):
        p.arc(x + 19 * s + k * 37 * s, G, 15 * s, 18 * s, math.pi, 2 * math.pi, n=10)
    return w


def sails(p, x, s=1):  # opera-house shells
    w = 150 * s
    p.line([(x, G - 8 * s), (x + w, G - 8 * s)])
    for k, (sx, h, lean) in enumerate(((20, 52, 18), (48, 66, 22), (80, 58, 20), (108, 40, 14))):
        bx = x + sx * s
        p.line([(bx, G - 8 * s), (bx + lean * s * .4, G - h * s), (bx + lean * s + 14 * s, G - 8 * s)], step=999)
        p.arc(bx + lean * s * .7, G - 8 * s, lean * .55 * s + 7 * s, h * s, math.pi * 1.05, math.pi * 1.6, n=8)
    return w


def cathedral(p, x, s=1):  # twin west towers and a long nave
    w = 120 * s
    for tx in (x, x + 30 * s):
        p.line([(tx, G), (tx, G - 96 * s), (tx + 22 * s, G - 96 * s), (tx + 22 * s, G)])
        for k in range(4):
            p.line([(tx + k * 6 * s, G - 96 * s), (tx + k * 6 * s, G - 104 * s)], step=99)
        p.arc(tx + 11 * s, G - 60 * s, 5 * s, 10 * s, math.pi, 2 * math.pi, n=6)
    p.line([(x + 52 * s, G - 60 * s), (x + w, G - 60 * s), (x + w, G)])
    p.arc(x + 41 * s, G - 30 * s, 9 * s, 14 * s, 0, 2 * math.pi, n=12)
    return w


def ruin(p, x, s=1):  # ruined abbey gable with a broken arch
    w = 90 * s
    p.line([(x, G), (x, G - 64 * s), (x + 12 * s, G - 74 * s), (x + 14 * s, G - 60 * s)])
    p.line([(x + 76 * s, G - 50 * s), (x + 80 * s, G - 86 * s), (x + 90 * s, G - 92 * s), (x + 90 * s, G)])
    p.arc(x + 45 * s, G - 40 * s, 24 * s, 34 * s, math.pi, 1.75 * math.pi, n=10)
    p.line([(x + 30 * s, G), (x + 30 * s, G - 40 * s)]); p.line([(x + 60 * s, G), (x + 60 * s, G - 40 * s)])
    return w


def lighthouse(p, x, s=1):
    w = 28 * s; c = x + w / 2
    p.line([(c - 10 * s, G), (c - 6 * s, G - 74 * s), (c + 6 * s, G - 74 * s), (c + 10 * s, G)])
    p.line([(c - 8 * s, G - 74 * s), (c - 8 * s, G - 86 * s), (c + 8 * s, G - 86 * s), (c + 8 * s, G - 74 * s)])
    p.line([(c - 9 * s, G - 86 * s), (c, G - 94 * s), (c + 9 * s, G - 86 * s)])
    for k in range(3):
        p.line([(c - 9 * s + k, G - 30 * s - k * 16 * s), (c + 9 * s - k, G - 34 * s - k * 16 * s)], step=99)
    p.line([(c + 12 * s, G - 80 * s), (c + 30 * s, G - 84 * s)], step=99); p.line([(c - 12 * s, G - 80 * s), (c - 30 * s, G - 84 * s)], step=99)
    return w


def pier(p, x, s=1):  # pier on legs with a pavilion
    w = 170 * s; deck = G - 20 * s
    p.line([(x, deck), (x + w, deck)])
    for k in range(12):
        p.line([(x + 6 * s + k * 14 * s, deck), (x + 6 * s + k * 14 * s, G + 6)], step=99)
    c = x + w - 40 * s
    p.line([(c - 24 * s, deck), (c - 24 * s, deck - 18 * s), (c + 24 * s, deck - 18 * s), (c + 24 * s, deck)])
    p.arc(c, deck - 18 * s, 14 * s, 16 * s, math.pi, 2 * math.pi, n=10)
    p.line([(c, deck - 34 * s), (c, deck - 42 * s)])
    return w


def palm(p, x, s=1):
    w = 40 * s; bx = x + 14 * s; tx = x + 22 * s; ty = G - 92 * s
    p.line([(bx, G), (bx + 3 * s, G - 40 * s), (tx, ty)], step=12)
    for a in (-2.7, -2.2, -1.6, -1.0, -.45):
        ex, ey = tx + 26 * s * math.cos(a), ty + 26 * s * math.sin(a) + 14 * s
        p.line([(tx, ty), ((tx + ex) / 2, ty + 26 * s * math.sin(a) * .6 - 4 * s), (ex, ey)], step=99)
    return w


def cypress(p, x, s=1):
    w = 18 * s; c = x + w / 2
    p.line([(c, G), (c - 7 * s, G - 30 * s), (c - 4 * s, G - 60 * s), (c, G - 74 * s), (c + 4 * s, G - 60 * s), (c + 7 * s, G - 30 * s), (c, G)], step=99)
    return w


def mountain(p, x, s=1, snow=True):
    w = 220 * s; c = x + w * .5; h = 110 * s
    p.line([(x, G), (x + w * .25, G - h * .55), (x + w * .36, G - h * .5), (c, G - h), (x + w * .66, G - h * .62), (x + w * .8, G - h * .5), (x + w, G)])
    if snow:
        p.line([(c - 22 * s, G - h * .78), (c - 10 * s, G - h * .72), (c, G - h * .8), (c + 12 * s, G - h * .72), (c + 24 * s, G - h * .8)])
    return w


def volcano(p, x, s=1, smoke=False):
    w = 200 * s; h = 96 * s
    p.line([(x, G), (x + w * .42, G - h), (x + w * .58, G - h), (x + w, G)])
    if smoke:
        for k in range(3):
            p.arc(x + w / 2 + k * 10 * s, G - h - 14 * s - k * 12 * s, 9 * s + k * 3, 6 * s, 0, 2 * math.pi, n=10)
    return w


def hill(p, x, s=1):
    w = 160 * s
    p.line([(x + w * t / 12, G - 44 * s * math.sin(math.pi * t / 12) ** 1.4) for t in range(13)], step=999)
    return w


def boat(p, x, s=1):
    w = 50 * s; y = G + 8
    p.line([(x, y - 8 * s), (x + 8 * s, y), (x + w - 8 * s, y), (x + w, y - 8 * s), (x, y - 8 * s)])
    p.line([(x + w / 2, y - 8 * s), (x + w / 2, y - 44 * s)]); p.line([(x + w / 2, y - 42 * s), (x + w / 2 + 18 * s, y - 12 * s), (x + w / 2, y - 12 * s)])
    return w


def junk(p, x, s=1):
    w = 60 * s; y = G + 8
    p.line([(x, y - 10 * s), (x + 10 * s, y), (x + w - 6 * s, y), (x + w, y - 12 * s)])
    for k, (mx, mh) in enumerate(((22, 44), (40, 34))):
        p.line([(x + mx * s, y - 4 * s), (x + mx * s, y - mh * s)], step=99)
        p.arc(x + mx * s + 8 * s, y - mh * s / 2 - 4 * s, 10 * s, mh * s / 2 - 2 * s, -math.pi / 2, math.pi / 2, n=8)
    return w


def ship(p, x, s=1):  # three-masted sailing ship
    w = 110 * s; y = G + 6
    p.line([(x, y - 16 * s), (x + 12 * s, y), (x + w - 10 * s, y), (x + w, y - 18 * s), (x, y - 16 * s)])
    for mx in (30, 56, 82):
        p.line([(x + mx * s, y - 16 * s), (x + mx * s, y - 96 * s)])
        for k in range(3):
            p.line([(x + (mx - 12) * s, y - (40 + k * 20) * s), (x + (mx + 12) * s, y - (40 + k * 20) * s)], step=99)
    p.line([(x + 30 * s, y - 96 * s), (x + 56 * s, y - 96 * s), (x + 82 * s, y - 96 * s)], step=99)
    return w


def flag(p, x, s=1):  # golf flag
    w = 20 * s
    p.line([(x + 4 * s, G), (x + 4 * s, G - 40 * s)]); p.line([(x + 4 * s, G - 40 * s), (x + 18 * s, G - 35 * s), (x + 4 * s, G - 30 * s)])
    p.arc(x + 4 * s, G, 6 * s, 2 * s, 0, 2 * math.pi, n=8)
    return w


def chimney(p, x, s=1):  # mill chimney
    w = 30 * s
    p.line([(x, G), (x, G - 50 * s), (x + 18 * s, G - 50 * s), (x + 18 * s, G)])
    p.line([(x + 4 * s, G - 50 * s), (x + 6 * s, G - 120 * s), (x + 12 * s, G - 120 * s), (x + 14 * s, G - 50 * s)])
    return w


def huts(p, x, s=1):  # beach huts
    cx = x
    for i in range(4):
        w = 16 * s
        p.line([(cx, G), (cx, G - 22 * s), (cx + w / 2, G - 32 * s), (cx + w, G - 22 * s), (cx + w, G)])
        p.line([(cx + 5 * s, G), (cx + 5 * s, G - 14 * s), (cx + 11 * s, G - 14 * s), (cx + 11 * s, G)], step=99)
        cx += w + 6 * s
    return cx - x


def wall(p, x, s=1):  # castellated city wall with a gate
    w = 120 * s
    p.line([(x, G - 30 * s), (x + w, G - 30 * s)])
    for k in range(12):
        bx = x + k * 10 * s
        p.line([(bx, G - 30 * s), (bx, G - 36 * s), (bx + 5 * s, G - 36 * s), (bx + 5 * s, G - 30 * s)], step=99)
    p.line([(x + 46 * s, G), (x + 46 * s, G - 52 * s), (x + 74 * s, G - 52 * s), (x + 74 * s, G)])
    p.arc(x + 60 * s, G - 16 * s, 8 * s, 14 * s, math.pi, 2 * math.pi, n=8)
    return w


GLYPH = {k: v for k, v in globals().items() if callable(v) and k not in ('Pen', 'windows', 'skyline', 'doodle', 'GLYPH')}


def skyline(slug, items, water=False, birds=True, label=''):
    """Lay the items out left to right on a 1000-wide strip, with a few plain buildings between."""
    p = Pen(zlib.crc32(slug.encode()))
    x = p.r.uniform(8, 30)
    seq = []
    for it in items:
        name, sc = (it, 1.0) if isinstance(it, str) else it
        seq.append((name, sc))
        if p.r.random() < .55 and name not in ('boat', 'junk', 'ship', 'hill', 'mountain', 'volcano', 'flag'):
            seq.append(('block', p.r.uniform(.7, 1.0)))
    widths = []
    for name, sc in seq:
        probe = Pen(1); widths.append(GLYPH[name](probe, 0, sc))
    scale = min(1.0, 940 / (x + sum(widths) + 8 * len(seq)))
    room = 990 - x - sum(widths) * scale
    gap = max(6, min(26, room / max(1, len(seq))))
    spans = []
    for (name, sc), w in zip(seq, widths):
        GLYPH[name](p, x, sc * scale)
        spans.append((x - 3, x + w * scale + 3))
        x += w * scale + gap
        while room > 140 and p.r.random() < .35 and name not in ('boat', 'junk', 'ship'):   # fill wide gaps
            bw = block(p, x, p.r.uniform(.6, .9)); spans.append((x - 3, x + bw + 3)); x += bw + gap; room -= 60
    # back row: a faint line of rooftops behind everything, for depth
    b = Pen(zlib.crc32((slug + 'b').encode()), wob=.6)
    bx = 0.0
    while bx < 1000:
        w = b.r.uniform(18, 40); h = b.r.uniform(18, 52)
        kind = b.r.random()
        if any(a < bx + w and bx < z for a, z in spans):   # only in the gaps, so nothing shows through a landmark
            bx += w + b.r.uniform(0, 6); continue
        if kind < .7:
            b.line([(bx, G), (bx, G - h), (bx + w, G - h), (bx + w, G)], step=30)
        elif kind < .85:
            b.line([(bx, G), (bx, G - h), (bx + w / 2, G - h - 10), (bx + w, G - h), (bx + w, G)], step=30)
        else:
            b.line([(bx, G), (bx, G - h)], step=30); b.arc(bx + w / 2, G - h, w / 2, 9, math.pi, 2 * math.pi, n=8); b.line([(bx + w, G - h), (bx + w, G)], step=30)
        bx += w + b.r.uniform(0, 6)
    back = '<path class="sk-back" d="' + ' '.join(b.d) + '"/>'
    p.line([(0, G), (1000, G)], step=40)
    if water:
        for k in range(14):
            wx = p.r.uniform(20, 960); wy = G + p.r.uniform(8, 18)
            p.line([(wx, wy), (wx + 8, wy - 2), (wx + 16, wy)], step=99)
    if birds:
        for k in range(p.r.randint(2, 4)):
            bx, by = p.r.uniform(600, 960), p.r.uniform(18, 60)
            p.line([(bx - 7, by - 3), (bx, by + 1), (bx + 7, by - 3)], step=99)
    out = p.svg('0 0 1000 190', 'sk', label or 'Sketch of the skyline', width=1.35)
    return out.replace('<path d=', back + '<path d=', 1)


# ------------------------------------------------------------------ food doodles for page heroes

def doodle(name):
    p = Pen(zlib.crc32(name.encode()), wob=.7)
    if name == 'plate':  # plate, fork and knife
        p.arc(100, 70, 46, 46, 0, 2 * math.pi, n=40); p.arc(100, 70, 32, 32, 0, 2 * math.pi, n=32)
        p.line([(36, 28), (36, 112)]); [p.line([(30 + k * 4, 28), (30 + k * 4, 50)], step=99) for k in range(4)]; p.line([(30, 50), (42, 50)], step=99)
        p.line([(164, 112), (164, 28), (170, 40), (170, 70), (164, 72)])
    elif name == 'glass':  # cocktail glass with an olive
        p.line([(50, 24), (130, 24), (90, 72), (50, 24)]); p.line([(90, 72), (90, 116)]); p.line([(66, 118), (114, 118)])
        p.line([(106, 10), (84, 52)], step=99); p.arc(88, 44, 6, 6, 0, 2 * math.pi, n=10)
    elif name == 'cup':  # coffee cup with steam
        p.line([(56, 60), (62, 112), (118, 112), (124, 60), (56, 60)])
        p.arc(130, 80, 12, 14, -math.pi / 2, math.pi / 2, n=10); p.arc(90, 118, 52, 6, 0, math.pi, n=16)
        for sx in (76, 92, 108):
            p.line([(sx, 52), (sx - 5, 42), (sx + 3, 32), (sx - 3, 20)], step=6)
    elif name == 'bowl':  # noodle bowl and chopsticks
        p.arc(100, 70, 58, 46, 0, math.pi, n=24); p.line([(42, 70), (158, 70)])
        for k in range(4):
            p.line([(70 + k * 12, 70), (72 + k * 12, 56), (66 + k * 12, 44)], step=6)
        p.line([(128, 6), (98, 64)], step=99); p.line([(140, 10), (108, 66)], step=99)
    elif name == 'wine':  # bottle and glass
        p.line([(56, 118), (56, 54), (64, 40), (64, 14), (76, 14), (76, 40), (84, 54), (84, 118), (56, 118)])
        p.line([(60, 70), (80, 70), (80, 94), (60, 94)], close=True)
        p.arc(128, 54, 20, 26, 0, math.pi, n=14); p.line([(108, 54), (148, 54)]); p.line([(128, 80), (128, 114)]); p.line([(112, 116), (144, 116)])
    elif name == 'cake':  # slice of layered cake with a cherry
        p.line([(40, 112), (150, 112), (150, 58), (40, 92), (40, 112)])
        p.line([(40, 102), (150, 84)], step=20)
        p.line([(40, 92), (60, 84), (80, 80), (100, 72), (120, 68), (150, 58)], step=99)
        p.line([(150, 58), (160, 66), (160, 116), (150, 112)])
        p.arc(118, 60, 7, 7, 0, 2 * math.pi, n=12); p.line([(118, 53), (124, 38)], step=99)
    elif name == 'lemon':  # lemon, half and leaf
        p.arc(76, 72, 34, 26, 0, 2 * math.pi, n=28); p.line([(42, 72), (36, 70)], step=99); p.line([(110, 72), (116, 74)], step=99)
        p.arc(140, 80, 24, 24, 0, 2 * math.pi, n=24)
        for k in range(6):
            a = k * math.pi / 3; p.line([(140, 80), (140 + 20 * math.cos(a), 80 + 20 * math.sin(a))], step=99)
        p.line([(80, 46), (96, 28), (112, 34), (96, 44), (80, 46)])
    elif name == 'fish':
        p.line([(40, 70), (70, 48), (120, 46), (146, 66), (120, 92), (70, 92), (40, 70)])
        p.line([(146, 66), (170, 46), (166, 70), (170, 92), (146, 74)])
        p.dot(64, 64, 2); p.arc(100, 70, 10, 18, -1.2, 1.2, n=8); p.arc(116, 70, 10, 18, -1.2, 1.2, n=8)
    elif name == 'pint':
        p.line([(70, 28), (76, 116), (124, 116), (130, 28)]); p.arc(100, 28, 30, 7, 0, 2 * math.pi, n=18)
        p.line([(72, 46), (128, 46)], step=20)
        for bx, by in ((92, 70), (108, 84), (98, 98), (112, 62)):
            p.arc(bx, by, 2.2, 2.2, 0, 2 * math.pi, n=6)
    elif name == 'croissant':
        p.arc(100, 96, 66, 46, math.pi * 1.08, math.pi * 1.92, n=26)
        p.line([(40, 104), (52, 96), (148, 96), (160, 104)], step=99)
        for k in (-34, -12, 12, 34):
            p.arc(100 + k, 96, 12, 30 - abs(k) * .35, math.pi * 1.1, math.pi * 1.9, n=8)
    elif name == 'pizza':
        p.line([(100, 120), (48, 30), (152, 30), (100, 120)])
        p.arc(100, 30, 52, 8, math.pi, 2 * math.pi, n=16)
        for cx, cy in ((100, 52), (84, 44), (116, 46), (100, 82), (92, 66)):
            p.arc(cx, cy, 5, 5, 0, 2 * math.pi, n=8)
    elif name == 'chilli':
        p.line([(130, 26), (138, 14)], step=99)
        p.line([(120, 34), (130, 26), (142, 34), (138, 52), (120, 84), (92, 108), (60, 116), (78, 100), (102, 72), (114, 46), (120, 34)], step=10)
    elif name == 'oyster':
        p.line([(40, 78), (60, 50), (100, 40), (142, 48), (164, 74), (140, 98), (96, 104), (58, 98), (40, 78)], step=10)
        p.arc(100, 74, 40, 20, 0, 2 * math.pi, n=24); p.arc(108, 72, 8, 8, 0, 2 * math.pi, n=10)
    elif name == 'cherries':
        p.arc(76, 96, 18, 18, 0, 2 * math.pi, n=20); p.arc(124, 102, 18, 18, 0, 2 * math.pi, n=20)
        p.line([(80, 78), (98, 40), (112, 18)], step=8); p.line([(120, 84), (114, 46), (112, 18)], step=8)
        p.line([(112, 18), (136, 10), (150, 22), (126, 26), (112, 18)], step=99)
    elif name == 'teapot':
        p.arc(96, 80, 40, 34, 0, 2 * math.pi, n=30); p.line([(70, 112), (122, 112)])
        p.line([(136, 76), (160, 56), (166, 50)], step=8); p.line([(134, 90), (162, 58)], step=8)
        p.arc(58, 80, 14, 18, math.pi * .5, math.pi * 1.5, n=10)
        p.arc(96, 48, 18, 6, 0, 2 * math.pi, n=12); p.arc(96, 38, 5, 5, 0, 2 * math.pi, n=8)
    else:  # herb sprig
        p.line([(60, 118), (90, 80), (110, 50), (126, 14)], step=10)
        for k, (lx, ly, d) in enumerate(((84, 88, -1), (94, 74, 1), (102, 62, -1), (112, 46, 1), (118, 32, -1))):
            ex, ey = lx + d * 26, ly - 14
            p.line([(lx, ly), ((lx + ex) / 2 + d * 2, ly - 16), (ex, ey), ((lx + ex) / 2 - d * 4, ly - 2), (lx, ly)], step=99)
    return p.svg('0 0 200 130', 'dd', '', width=1.5).replace('role="img" aria-label=""', 'aria-hidden="true"')


DOODLES = ['plate', 'glass', 'cup', 'bowl', 'wine', 'cake', 'lemon', 'fish', 'herbs', 'pint', 'croissant', 'pizza', 'chilli', 'oyster', 'cherries', 'teapot']
