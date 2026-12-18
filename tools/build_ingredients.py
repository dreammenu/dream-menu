#!/usr/bin/env python3
"""What is in the dream menu? (/analysis/ingredients), 18 Dec 2026.

Gordon: "Each dish has sub components and ingredients, break these down and use them as background data for the
analysis", then "Break it down based on best understanding and self research", then "Yes and do all of this".
The roll-ups come from tools/build_components.py (a typical recipe for each of the 124 most-named dishes). This page
turns them into what a kitchen and a supplier can use: the ingredients behind the dishes guests name, the kit and
methods they need, the wholesale ranges they draw on, the allergens they usually carry, and what is moving.

Reads   tools/data/components-rollup.json, tools/data/dish-components.json, tools/data/respondent-rows.json
Writes  analysis/ingredients.html     partners only: /analysis/:path+ is behind middleware.js and has no open copy
        partner/ingredient-data.js    the dish look-up (partner folder, never served signed out)
Run after build_components.py:  python3 tools/build_ingredients.py

Rules kept: typical-recipe basis is stated on every exhibit; unweighted shares of covered answers; allergen figures are
for range planning only, never for menu labelling.
"""
import collections, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from cs_kit import Ex, hbar, dumbbell, heat, sowhat, esc, table
import build_components as BC

R = json.load(open('tools/data/components-rollup.json', encoding='utf-8'))
TB = json.load(open('tools/data/dish-components.json', encoding='utf-8'))
RR = json.load(open('tools/data/respondent-rows.json', encoding='utf-8'))['rows']
C = R['courses']
ORDER = [('s', 'Starters'), ('m', 'Mains'), ('d', 'Sides'), ('p', 'Desserts')]
ONE = {'s': 'starter', 'm': 'main', 'd': 'side', 'p': 'dessert'}
W = R['whole_menu']
N = W['guests']
N_DISH = len(TB)
COV = round(sum(C[k]['covered'] for k, _ in ORDER) / sum(C[k]['answers'] for k, _ in ORDER) * 100)
fmt = lambda n: f'{n:,}'
cap = lambda t: t[:1].upper() + t[1:]
ex = Ex()
SRC = (f'Dream Menu ingredient layer: a typical recipe for each of the {N_DISH} most-named dishes, applied to {fmt(N)} guests’ answers. '
       'Typical recipes are an editorial classification; a venue’s own recipe will differ')


def tabbed(panes, label='Course'):
    """panes: [(key, tab label, html)] shown one at a time."""
    tabs = ''.join(f'<button type="button" class="pl-tab" data-course="{k}">{esc(t)}</button>' for k, t, _ in panes)
    return (f'<div class="pl-wrap"><div class="pl-bar"><div class="pl-tabs" role="group" aria-label="{esc(label)}">{tabs}</div></div>'
            + ''.join(f'<div class="pl-pane" data-course="{k}"><h4 class="pl-h">{esc(t)}</h4>{h}</div>' for k, t, h in panes) + '</div>')


# ---------------------------------------------------------------- 1. the whole menu
whole_rows = [(cap(i), v) for i, v in W['ingredients'][:16]]
whole_ex = ex('The ingredients behind the dream menu', f'Share of guests whose four courses include at least one dish usually made with the ingredient. {fmt(N)} guests.',
              hbar(whole_rows, on={r[0] for r in whole_rows[:5]}, unit='%', dec=1), SRC, act=False,
              data=(['Ingredient', 'Share of guests %'], [[cap(i), f'{v:.1f}'] for i, v in W['ingredients']]))

# ---------------------------------------------------------------- 2. course by course
ing_panes = []
for k, lab in ORDER:
    rows = [(cap(i), v) for i, v in C[k]['ingredients'][:12]]
    usual = ', '.join(f'{i} ({v:.0f}%)' for i, v in C[k]['usual'][:4])
    ing_panes.append((k, lab, hbar(rows, on={r[0] for r in rows[:3]}, unit='%', dec=1)
                      + (f'<p class="mn-note"><b>Usually served with:</b> {esc(usual)}. These are counted apart from the dish itself.</p>' if usual else '')))
ing_ex = ex('What each course is made of', 'Share of the course’s answers whose dish usually contains the ingredient. Switch course with the buttons.',
            tabbed(ing_panes), SRC, act=False,
            data=(['Course', 'Ingredient', 'Share of answers %'], [[lab, cap(i), f'{v:.1f}'] for k, lab in ORDER for i, v in C[k]['ingredients']]))

# ---------------------------------------------------------------- 3. the kitchen: methods
meths = collections.OrderedDict()
for k, _ in ORDER:
    for m, v in C[k]['methods']:
        meths.setdefault(m, {})[k] = v
meth_rows = sorted(meths.items(), key=lambda kv: -max(kv[1].values()))
meth_rows = [(cap(m), [vs.get(k, 0.0) for k, _ in ORDER]) for m, vs in meth_rows if m != 'varies' and max(vs.values()) >= 5]
meth_ex = ex('How the dream menu is cooked', 'Share of each course’s answers by the main cooking method of the dish. Darker cells are larger shares.',
             heat(['Method'] + [lab for _, lab in ORDER], meth_rows, fmt=lambda v: f'{v:.0f}%', key=('Smaller share', 'Larger share')), SRC, act=False,
             data=(['Method'] + [lab + ' %' for _, lab in ORDER], [[m] + [f'{v:.1f}' if v is not None else '' for v in vs] for m, vs in meth_rows]))
fry = {k: dict(C[k]['methods']).get('deep-fry', 0) for k, _ in ORDER}

# ---------------------------------------------------------------- 4. what to stock: wholesale ranges
rngs = collections.OrderedDict()
for k, _ in ORDER:
    for r, v in C[k]['ranges']:
        rngs.setdefault(r, {})[k] = v
rng_rows = [(r, [vs.get(k, 0.0) for k, _ in ORDER]) for r, vs in sorted(rngs.items(), key=lambda kv: -sum(kv[1].values()))]
rng_ex = ex('Which wholesale ranges each course draws on', 'Share of each course’s answers whose dish usually needs at least one product from the range.',
            heat(['Range'] + [lab for _, lab in ORDER], rng_rows, fmt=lambda v: f'{v:.0f}%', key=('Smaller share', 'Larger share')), SRC, act=False,
            data=(['Range'] + [lab + ' %' for _, lab in ORDER], [[r] + [f'{v:.1f}' if v is not None else '' for v in vs] for r, vs in rng_rows]))
shared = R['shared'][:12]
shared_ex = ex('The workhorses: one ingredient, many dishes', 'How many of the tracked dishes usually contain the ingredient. The note gives the share of guests who named at least one of them.',
               hbar([(cap(i), n, f'{100 * g / N:.0f}% of guests') for i, n, g in shared], on={cap(shared[0][0]), cap(shared[1][0]), cap(shared[2][0])}, unit=' dishes', dec=0, tip_unit=' dishes'), SRC, act=False,
               data=(['Ingredient', 'Dishes it is in', 'Share of guests %'], [[cap(i), str(n), f'{100 * g / N:.1f}'] for i, n, g in shared]))

# ---------------------------------------------------------------- 5. allergens (range planning only)
al_rows = [(cap(a), v) for a, v in W['allergens'] if v >= 1]
al_ex = ex('Allergens the dream menu usually carries', f'Share of guests whose four courses include at least one dish that usually contains the allergen. For range planning only: a typical recipe says nothing about any one venue’s dish.',
           hbar(al_rows, on={r[0] for r in al_rows[:3]}, unit='%', dec=1), SRC, act=False, data=(['Allergen', 'Share of guests %'], [[a, f'{v:.1f}'] for a, v in al_rows]))
als = collections.OrderedDict()
for k, _ in ORDER:
    for a, v in C[k]['allergens_with_usual']:
        als.setdefault(a, {})[k] = v
al_c_rows = [(cap(a), [vs.get(k, 0.0) for k, _ in ORDER]) for a, vs in sorted(als.items(), key=lambda kv: -sum(kv[1].values())) if max(vs.values()) >= 3]
al_c_ex = ex('Allergens course by course', 'Share of each course’s answers whose dish, with what it is usually served with, usually contains the allergen.',
             heat(['Allergen'] + [lab for _, lab in ORDER], al_c_rows, fmt=lambda v: f'{v:.0f}%', key=('Smaller share', 'Larger share')), SRC, act=False,
             data=(['Allergen'] + [lab + ' %' for _, lab in ORDER], [[a] + [f'{v:.1f}' if v is not None else '' for v in vs] for a, vs in al_c_rows]))

# ---------------------------------------------------------------- 6. what is moving
mv_panes, clear_all = [], []
for k, lab in ORDER:
    ms = [m for m in C[k]['movers'] if m[3] < 0.05][:6]
    if not ms:
        continue
    sig = {cap(m[0]) for m in ms if m[3] < 0.01}
    clear_all += [(k, m) for m in ms if m[3] < 0.01]
    mv_panes.append((k, lab, dumbbell([(cap(i), a, b) for i, a, b, p in ms], sig=sig)
                     + f'<p class="mn-note">{C[k]["early_n"]} answers in the earlier period and {C[k]["late_n"]} in the later one. Every move shown passes a one in twenty test; “clear” marks the ones that pass one in a hundred. Many ingredients are tested at once, so treat a move that is not marked clear as a lead, not a finding.</p>'))
mv_ex = (ex('Ingredients on the move', 'Share of each course’s answers whose dish usually contains the ingredient, in the first six months against the latest period.',
            tabbed(mv_panes), SRC, act=False,
            data=(['Course', 'Ingredient', 'Jul to Dec 2025 %', 'Apr 2026 onward %', 'Chance of a move this size by luck'],
                  [[lab, cap(i), f'{a:.1f}', f'{b:.1f}', f'{p:.3f}'] for k, lab in ORDER for i, a, b, p in C[k]['movers'] if p < 0.05])) if mv_panes else '')

# ---------------------------------------------------------------- 7. the dish look-up (data in the partner folder)
cnt = {k: collections.Counter(r.get(k) for r in RR if r.get(k)) for k, _ in ORDER}
tot = {k: sum(cnt[k].values()) for k, _ in ORDER}
LOOK = []
for key, t in TB.items():
    k, dish = key.split('|', 1)
    core, usual = list(t['core']), [u for u in t['usual'] if u not in t['core']]
    al = sorted({a for i in core for a in BC.V.get(i, ('', '', []))[2]})
    al_u = sorted({a for i in usual for a in BC.V.get(i, ('', '', []))[2]} - set(al))
    rg = sorted({BC.V[i][0] for i in core if i in BC.V})
    LOOK.append(dict(c=k, l=dish, s=round(100 * cnt[k].get(dish, 0) / tot[k], 1), core=core, usual=usual, m=t['method'], al=al, alu=al_u, rg=rg))
LOOK.sort(key=lambda d: (-d['s'], d['l']))
os.makedirs('partner', exist_ok=True)
open('partner/ingredient-data.js', 'w', encoding='utf-8').write('/* Generated by tools/build_ingredients.py. Partners only. */\nwindow.DM_INGR=' + json.dumps(dict(dishes=LOOK), ensure_ascii=False, separators=(',', ':')) + ';\n')
look_html = ('<div class="pc" id="il"><div class="pc-form"><label>Course<select id="il-course"></select></label><label>Dish<select id="il-dish"></select></label></div>'
             '<div class="pc-out" id="il-out" aria-live="polite"></div></div>'
             '<script src="/partner/ingredient-data.js" defer></script><script src="/partner/ingredient-lookup.js" defer></script>')

# ---------------------------------------------------------------- the page
top = W['ingredients']
g = dict(top)
kp = lambda b, s: f'<div class=cs-kpi><b>{b}</b><span>{s}</span></div>'
cover = (f'<section class="cs-cover"><div class="wrap"><div class="cs-series"><span class="no">Analysis</span><span>Dream Menu &middot; The ingredient layer</span></div>'
         f'<h1>What is in the dream menu, <em>and what does a kitchen need?</em></h1>'
         f'<p class="cs-stand">Guests name dishes. Kitchens buy ingredients. This page breaks the {N_DISH} most-named dishes into what they are usually made of, '
         f'how they are cooked and which ranges they draw on, so the demand can be read the way a buyer reads it.</p>'
         f'<dl class="cs-meta"><div><dt>The question</dt><dd>What do the dishes guests want ask of a kitchen and its suppliers?</dd></div>'
         f'<div><dt>Evidence</dt><dd>{N_DISH} dishes with a typical recipe, {fmt(N)} guests, about {COV}% of all answers covered</dd></div>'
         f'<div><dt>Basis</dt><dd>Typical recipes, not venue recipes</dd></div></dl>'
         f'<div class="cs-kpis">{kp(N_DISH, "dishes broken down")}{kp(f"{top[0][1]:.0f}%", f"of guests name a dish made with {esc(top[0][0])}")}'
         f'{kp(f"{fry["d"]:.0f}%", "of sides need the fryer")}{kp(f"{dict(W["allergens"]).get("milk", 0):.0f}%", "of dream menus usually carry milk")}{kp(f"{COV}%", "of answers covered")}</div></div></section>')

brief = '<ul class="mn-brief">'
brief += (f'<li><b>{cap(top[0][0])} is in the dishes {top[0][1]:.1f}% of guests name.</b> {cap(top[1][0])} ({top[1][1]:.1f}%), {top[2][0]} ({top[2][1]:.1f}%) and {top[3][0]} ({top[3][1]:.1f}%) follow. '
          'Guests rarely say these words; they are what the dishes are made of.</li>')
brief += (f'<li><b>The fryer carries the sides.</b> {fry["d"]:.1f}% of sides are deep-fried, against {fry["s"]:.1f}% of starters and {fry["m"]:.1f}% of mains.</li>')
if clear_all:
    k0, m0 = sorted(clear_all, key=lambda x: x[1][3])[0]
    brief += (f'<li><b>{cap(m0[0])} is {"falling" if m0[2] < m0[1] else "rising"} in {dict(ORDER)[k0].lower()}:</b> from {m0[1]:.1f}% of answers to {m0[2]:.1f}%. '
              f'{len(clear_all)} ingredient moves across the four courses pass a one in a hundred test.</li>')
brief += (f'<li><b>{cap(shared[0][0])} appears in {shared[0][1]} of the {N_DISH} dishes,</b> {shared[1][0]} in {shared[1][1]} and {shared[2][0]} in {shared[2][1]}. '
          'A short list of workhorse ingredients sits behind most of what guests want.</li>')
wa = dict(W['allergens'])
brief += (f'<li><b>Milk, gluten and egg run through most dream menus:</b> {wa.get("milk", 0):.1f}%, {wa.get("gluten", 0):.1f}% and {wa.get("egg", 0):.1f}% of guests name at least one dish that usually contains them. '
          'This is for range planning, never for labelling a menu.</li></ul>')

secs = [('brief', 'In brief'), ('lookup', 'Dish look-up'), ('whole', 'The whole menu'), ('courses', 'Course by course'), ('kitchen', 'The kitchen'),
        ('stock', 'What to stock'), ('allergens', 'Allergens'), ('moving', 'What is moving'), ('method', 'How it is built')]
toc = '<nav class="cs-toc" aria-label="Contents"><b>Contents</b><ol>' + ''.join(f'<li><a href="#{i}"><span>{n + 1:02d}</span>{esc(t)}</a></li>' for n, (i, t) in enumerate(secs)) + '</ol></nav>'
sec = lambda i, n, kick, h2, lede, body: f'<section id="{i}"><p class="cs-kicker">{n:02d} · {kick}</p><h2>{h2}</h2><p class="cs-lede">{lede}</p>{body}</section>'
warn = ('<p class="ig-warn"><b>Read this first.</b> Every figure on this page rests on a typical recipe for each dish, written by Dream Menu. It shows what the demand usually asks of a kitchen. '
        'It does not describe any venue’s dish, and the allergen figures must never be used to label a menu or advise a guest.</p>')
body = (sec('brief', 1, 'In brief', 'What the dishes are made of', f'{N_DISH} dishes, {fmt(N)} guests, about {COV}% of all answers covered.', warn + brief)
        + sec('lookup', 2, 'Dish look-up', 'What is in a dish?', 'Pick a dish to see its typical recipe, how it is cooked, the ranges it draws on and the allergens it usually carries.', look_html)
        + sec('whole', 3, 'The whole menu', 'The ingredients behind what guests want', 'Counted across all four courses: a guest counts once for an ingredient, however many of their dishes use it.',
              whole_ex + sowhat('suppliers', 'These are the lines that sit under the most demand. Quality and price on the top five reach more of what guests want than any single dish does.'))
        + sec('courses', 4, 'Course by course', 'What each course is made of', 'The same count inside each course.', ing_ex)
        + sec('kitchen', 5, 'The kitchen', 'How the dream menu is cooked', 'Each dish has one main method. The table shows where each course puts its load.',
              meth_ex + sowhat('venues', 'Sides lean on the fryer more than any other course leans on one piece of kit. A second fryer, or sides that come off the grill or out of the oven, takes the pressure off the busiest station.')
              + sowhat('suppliers', 'Frying oil, coatings and frozen potato lines follow the sides. Oven and chilled lines follow the desserts, where baking and chilling cover most of what guests name.'))
        + sec('stock', 6, 'What to stock', 'The ranges the demand draws on', 'Each ingredient belongs to one wholesale range. A dish counts for a range when it usually needs at least one product from it.',
              rng_ex + shared_ex)
        + sec('allergens', 7, 'Allergens', 'What the dream menu usually carries', 'For range planning only. A typical recipe cannot tell you what is in a particular venue’s dish.', al_ex + al_c_ex
              + sowhat('suppliers', 'Milk, gluten and egg sit in most of the demand, so a strong free-from line has to replace dishes guests already want rather than sit beside them.'))
        + (sec('moving', 8, 'What is moving', 'Ingredients rising and falling', 'The first six months of interviews against the latest period. Only moves that pass a one in twenty test are shown.', mv_ex) if mv_ex else '')
        + sec('method', 9, 'How it is built', 'The method',
              f'<span>Each of the {N_DISH} dishes named 12 times or more on a course has a typical recipe: the ingredients every usual version shares, its main cooking method, and what it is usually served with. '
              'Where a guest named a precise version (carbonara, butter chicken, Cullen skink) the recipe is adjusted for it. The recipes are Dream Menu’s own classification from general cookery knowledge; they are not guest data and have not been checked with venues. '
              f'About {COV}% of all answers fall on a dish with a recipe; the rest are spread over dishes named too rarely to break down, and drinks are not covered. '
              'Shares are simple counts of covered answers, not weighted. Broad answers such as “steak” or “curry” carry only what every version shares, so they under-count ingredients that vary by version. '
              'Each ingredient is mapped to the allergens it usually carries (oats count under gluten). '
              'Movers compare interviews to December 2025 with those from April 2026. Each is tested against chance on its own; because dozens of ingredients are tested, a few would pass a one in twenty test by luck, which is why only the one in a hundred moves are called clear.</span>', ''))

PR = open('tools/build_prices.py', encoding='utf-8').read()
TABJS = PR[PR.index('<script>\ndocument.addEventListener'):PR.index("</script>'''") + len('</script>')]
CSS = '''<style>
.mn .mn-brief{font-size:17px;line-height:1.5;padding-left:20px;max-width:72ch}.mn .mn-brief li{margin:0 0 12px}
.mn .mn-note{font-size:13.5px;color:var(--muted);margin:10px 0 18px}
.ig-warn{border-left:4px solid var(--c2);padding:10px 14px;margin:0 0 18px;font-size:14.5px;line-height:1.5;background:color-mix(in srgb,var(--c2) 10%,transparent);border-radius:0 10px 10px 0;max-width:72ch}
.pl-bar{display:flex;flex-wrap:wrap;gap:10px 18px;justify-content:space-between;margin:4px 0 14px}.pl-tabs{display:flex;flex-wrap:wrap;gap:6px}
.pl-tab{font:inherit;font-size:13.5px;padding:7px 13px;border-radius:999px;border:1px solid var(--rule,#d9d6cf);background:transparent;color:var(--ink);cursor:pointer;min-height:36px}
.pl-tab.on{background:var(--ink);color:var(--card,#fff);border-color:var(--ink)}.pl-tab:focus-visible{outline:2px solid var(--c1);outline-offset:2px}
.pl-h{margin:18px 0 8px;font-size:15px}.pl-wrap.js .pl-h{display:none}.pl-wrap.js .pl-pane[hidden]{display:none}
.pc{border:1px solid var(--rule,#d9d6cf);border-radius:14px;padding:18px;background:var(--card,transparent)}
.pc-form{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,170px),1fr));gap:12px}
.pc-form label{display:grid;gap:5px;font-size:12.5px;color:var(--muted)}
.pc-form select{font:inherit;font-size:16px;color:var(--ink);background:transparent;border:1px solid var(--rule,#d9d6cf);border-radius:9px;padding:10px 11px;min-height:44px;width:100%;box-sizing:border-box}
.pc-form select option{color:#111}.pc-out{margin-top:16px}
.il-say{font-size:19px;line-height:1.35;margin:0 0 12px;font-weight:600}
.il-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,210px),1fr));gap:14px}
.il-grid div{border-top:2px solid var(--rule,#d9d6cf);padding-top:8px}.il-grid h4{margin:0 0 6px;font-size:12.5px;color:var(--muted);font-weight:600}
.il-chips{display:flex;flex-wrap:wrap;gap:6px;margin:0;padding:0;list-style:none}
.il-chips li{font-size:13.5px;padding:4px 10px;border-radius:999px;border:1px solid var(--rule,#d9d6cf)}
.il-chips.core li{background:color-mix(in srgb,var(--c1) 18%,transparent);border-color:transparent}
.il-chips.al li{background:color-mix(in srgb,var(--c2) 18%,transparent);border-color:transparent}
.il-none{font-size:13.5px;color:var(--muted);margin:0}.il-foot{font-size:12.5px;color:var(--muted);margin:14px 0 0}
</style>
''' + TABJS
TPL = open('tools/data/page-shell.html', encoding='utf-8').read()
HEAD, FOOT = TPL[:TPL.find('<main>')], TPL[TPL.find('</main>') + len('</main>'):]
TITLE = 'What is in the dream menu? The ingredient layer | Dream Menu'
DESC = f'The {N_DISH} most-named dishes broken into what they are usually made of: ingredients, cooking methods, wholesale ranges and allergens, with what is moving.'
h = re.sub(r'<title>[^<]*</title>', f'<title>{html.escape(TITLE)}</title>', HEAD).replace(' aria-current="true"', '')
for prop in ('name="description"', 'property="og:description"'):
    h = re.sub(r'(<meta ' + prop + r' content=")[^"]*', lambda m: m.group(1) + html.escape(DESC), h)
h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + html.escape(TITLE), h)
h = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + 'https://www.dream-menu.com/analysis/ingredients', h)
h = h.replace('<link rel="stylesheet" href="/brand.css">', '<link rel="stylesheet" href="/brand.css">\n<link rel="stylesheet" href="/case.css"><script src="/case.js" defer></script>', 1)
h = h.replace('</head>', CSS + '\n</head>', 1)
os.makedirs('analysis', exist_ok=True)
open('analysis/ingredients.html', 'w', encoding='utf-8').write(h + '<main class="mn ig">\n' + cover + f'<div class="wrap cs-body">{toc}<article class="cs-art">{body}</article></div>\n</main>' + FOOT)
print(f'analysis/ingredients.html: {N_DISH} dishes, {N} guests, {COV}% of answers covered, {len(clear_all)} clear moves')
