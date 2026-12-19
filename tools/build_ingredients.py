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


# v141 (19 Dec 2026). Gordon on the first version of this page: "It's all very confusing and unclear". It added every
# ingredient together, so butter, sugar and eggs led every chart, and it counted three different ways across nine chapters.
# Now: what each dish is BUILT ON leads, the kitchen basics sit apart, and the page has six short parts.
MAIN, BASICS = W['main'], W['basics']
bars = lambda rows, n_on=3: hbar(rows, on={r[0] for r in rows[:n_on]}, unit='%', dec=1)

# ---------------------------------------------------------------- 1. what the dishes are built on
main_panes = [('all', 'Whole menu', bars([(cap(i), v) for i, v in MAIN[:14]])
               + f'<p class="mn-note">How to read it: {MAIN[0][1]:.1f}% of the {fmt(N)} guests chose at least one dish built on {esc(MAIN[0][0])}.</p>')]
for k, lab in ORDER:
    rows = [(cap(i), v) for i, v in C[k]['main'][:10]]
    main_panes.append((k, lab, bars(rows) + f'<p class="mn-note">How to read it: {rows[0][1]:.1f}% of the {lab.lower()} guests chose are built on {esc(rows[0][0].lower())}.</p>'))
main_ex = ex('What the dream menu is built on', 'The ingredient at the heart of each dish. Switch between the whole menu and one course.',
             tabbed(main_panes, 'View'), SRC, act=False,
             data=(['View', 'Ingredient', 'Share %'], [['Whole menu', cap(i), f'{v:.1f}'] for i, v in MAIN] + [[lab, cap(i), f'{v:.1f}'] for k, lab in ORDER for i, v in C[k]['main']]))
basic_ex = ex('The kitchen basics behind them', f'Share of the {fmt(N)} guests who chose at least one dish that usually needs the basic.',
              bars([(cap(i), v) for i, v in BASICS[:10]]), SRC, act=False, data=(['Kitchen basic', 'Share of guests %'], [[cap(i), f'{v:.1f}'] for i, v in BASICS]))

# ---------------------------------------------------------------- 1b. the self-test (v148): recipe counts against what guests named
AU = R['audit']
au_rows = [(cap(a['i']), a['named'], a['built']) for a in AU['rows']]
audit_ex = ex('The recipe counts, tested against what guests named', f'For each ingredient: the share of the {fmt(N)} guests whose own answer names it, beside the share the recipes count as built on it.',
              dumbbell(au_rows, unit='%', dec=1, flat=3.0, a_lab='Named in the answer', b_lab='Counted by the recipes', up_lab='partly rests on our recipe', down_lab='undercounted', diff_lab='pts'),
              SRC, act=False, data=(['Ingredient', 'Named in the answer %', 'Counted by the recipes %'], [[a, f'{b:.1f}', f'{c:.1f}'] for a, b, c in au_rows]))
_g = lambda i: next(v for n, v in MAIN if n == i)
loose = [a['i'] for a in AU['rows'] if a['built'] - a['named'] > 3.0]
UN = [re.sub(r' \(other\)| / .*', '', d).lower() for d in AU['unstated_top']]
meat_note = (f'<p class="ig-warn"><b>Read the meats with care.</b> {AU["unstated"]:.0f}% of mains are dishes whose meat the guest did not state: {", ".join(UN[:-1])} and {UN[-1]}. '
             f'So beef ({_g("beef"):.1f}%) and chicken ({_g("chicken"):.1f}%) are floors, not totals. Chicken is the usual meat in several of those dishes, so it is the one most likely to be undercounted. '
             f'Beef still leads on what guests name outright: steak alone is the most-named main.</p>')

# ---------------------------------------------------------------- 2. the kitchen: methods, and the ranges to stock
meths = collections.OrderedDict()
for k, _ in ORDER:
    for m, v in C[k]['methods']:
        meths.setdefault(m, {})[k] = v
meth_rows = sorted(meths.items(), key=lambda kv: -max(kv[1].values()))
meth_rows = [(cap(m), [vs.get(k, 0.0) for k, _ in ORDER]) for m, vs in meth_rows if m != 'varies' and max(vs.values()) >= 5]
meth_ex = ex('How the dream menu is cooked', 'Share of each course by the main way the dish is cooked. Darker cells are larger shares.',
             heat(['Method'] + [lab for _, lab in ORDER], meth_rows, fmt=lambda v: f'{v:.0f}%', key=('Smaller share', 'Larger share')), SRC, act=False,
             data=(['Method'] + [lab + ' %' for _, lab in ORDER], [[m] + [f'{v:.1f}' if v is not None else '' for v in vs] for m, vs in meth_rows]))
fry = {k: dict(C[k]['methods']).get('deep-fry', 0) for k, _ in ORDER}
rngs = collections.OrderedDict()
for k, _ in ORDER:
    for r, v in C[k]['ranges']:
        rngs.setdefault(r, {})[k] = v
rng_rows = [(r, [vs.get(k, 0.0) for k, _ in ORDER]) for r, vs in sorted(rngs.items(), key=lambda kv: -sum(kv[1].values()))]
rng_ex = ex('Which wholesale ranges each course draws on', 'Share of each course whose dish usually needs at least one product from the range.',
            heat(['Range'] + [lab for _, lab in ORDER], rng_rows, fmt=lambda v: f'{v:.0f}%', key=('Smaller share', 'Larger share')), SRC, act=False,
            data=(['Range'] + [lab + ' %' for _, lab in ORDER], [[r] + [f'{v:.1f}' if v is not None else '' for v in vs] for r, vs in rng_rows]))

# ---------------------------------------------------------------- 3. allergens (range planning only)
al_rows = [(cap(a), v) for a, v in W['allergens'] if v >= 1]
al_ex = ex('Allergens the dream menu usually carries', f'Share of the {fmt(N)} guests who chose at least one dish that usually contains the allergen. For range planning only: a typical recipe says nothing about any one venue’s dish.',
           hbar(al_rows, on={r[0] for r in al_rows[:3]}, unit='%', dec=1), SRC, act=False, data=(['Allergen', 'Share of guests %'], [[a, f'{v:.1f}'] for a, v in al_rows]))

# ---------------------------------------------------------------- 4. the dish look-up (data in the partner folder)
cnt = {k: collections.Counter(r.get(k) for r in RR if r.get(k)) for k, _ in ORDER}
tot = {k: sum(cnt[k].values()) for k, _ in ORDER}
LOOK = []
for key, t in TB.items():
    k, dish = key.split('|', 1)
    core, usual = list(t['core']), [u for u in t['usual'] if u not in t['core']]
    mn = BC.main_of(k, dish, set(core), core)
    al = sorted({a for i in core for a in BC.V.get(i, ('', '', []))[2]})
    al_u = sorted({a for i in usual for a in BC.V.get(i, ('', '', []))[2]} - set(al))
    rg = sorted({BC.V[i][0] for i in core if i in BC.V})
    LOOK.append(dict(c=k, l=dish, s=round(100 * cnt[k].get(dish, 0) / tot[k], 1), main=[i for i in core if i in mn], basic=[i for i in core if i not in mn],
                     side=[u for u in usual if u not in BC.BASIC], m=t['method'], al=al, alu=al_u, rg=rg))
LOOK.sort(key=lambda d: (-d['s'], d['l']))
os.makedirs('partner', exist_ok=True)
open('partner/ingredient-data.js', 'w', encoding='utf-8').write('/* Generated by tools/build_ingredients.py. Partners only. */\nwindow.DM_INGR=' + json.dumps(dict(dishes=LOOK), ensure_ascii=False, separators=(',', ':')) + ';\n')
look_html = ('<div class="pc" id="il"><div class="pc-form"><label>Course<select id="il-course"></select></label><label>Dish<select id="il-dish"></select></label></div>'
             '<div class="pc-out" id="il-out" aria-live="polite"></div></div>'
             '<script src="/partner/ingredient-data.js?v=20261219b" defer></script><script src="/partner/ingredient-lookup.js?v=20261219b" defer></script>')

# ---------------------------------------------------------------- the page
kp = lambda b, s: f'<div class=cs-kpi><b>{b}</b><span>{s}</span></div>'
cover = (f'<section class="cs-cover"><div class="wrap"><div class="cs-series"><span class="no">Analysis</span><span>Dream Menu &middot; Ingredients</span></div>'
         f'<h1>What the dream menu <em>is made of</em></h1>'
         f'<p class="cs-stand">Guests name dishes. Kitchens buy ingredients. We wrote down what each of the {N_DISH} most-named dishes is usually made from, then added it up: '
         f'what the menu is built on, the basics behind it and how it is cooked.</p>'
         f'<dl class="cs-meta"><div><dt>The question</dt><dd>What do the dishes guests want ask of a kitchen and its suppliers?</dd></div>'
         f'<div><dt>Evidence</dt><dd>{N_DISH} dishes, {fmt(N)} guests, about {COV}% of all answers covered</dd></div>'
         f'<div><dt>Basis</dt><dd>One typical recipe per dish, not any venue’s recipe</dd></div></dl>'
         f'<div class="cs-kpis">{kp(N_DISH, "dishes broken down")}{kp(f"{MAIN[0][1]:.0f}%", f"of guests chose a dish built on {esc(MAIN[0][0])}")}'
         f'{kp(f"{MAIN[1][1]:.0f}%", f"chose a dish built on {esc(MAIN[1][0])}")}{kp(f"{fry["d"]:.0f}%", "of sides are deep-fried")}</div></div></section>')

tile = lambda big, line, sub: f'<div class="ig-tile"><b>{big}</b><strong>{line}</strong><span>{sub}</span></div>'
brief = ('<div class="ig-tiles">'
         + tile(f'{MAIN[0][1]:.0f}%', f'{cap(MAIN[0][0])} sits behind the most dream menus',
                f'{MAIN[0][1]:.1f}% of guests chose at least one dish built on it. {cap(MAIN[1][0])} ({MAIN[1][1]:.1f}%), {MAIN[2][0]} ({MAIN[2][1]:.1f}%) and {MAIN[3][0]} ({MAIN[3][1]:.1f}%) follow.')
         + tile(f'{BASICS[0][1]:.0f}%', f'{cap(BASICS[0][0])} is the basic most dishes need',
                f'Guests rarely say the word, yet {BASICS[0][1]:.1f}% of them chose a dish that usually needs it. {cap(BASICS[1][0])} ({BASICS[1][1]:.1f}%) and {BASICS[2][0]} ({BASICS[2][1]:.1f}%) follow.')
         + tile(f'{fry["d"]:.0f}%', 'Sides lean on the fryer',
                f'{fry["d"]:.1f}% of sides are usually deep-fried, against {fry["s"]:.1f}% of starters and {fry["m"]:.1f}% of mains.')
         + '</div>')
warn = ('<p class="ig-warn"><b>How to read this page.</b> Each dish has one typical recipe, written by Dream Menu, in two parts: what the dish is built on, and the kitchen basics behind it. '
        'It shows what the demand usually asks of a kitchen. It is not a record of any venue’s dish, and nothing here may be used to label a menu or advise a guest about allergens.</p>')

secs = [('brief', 'The short version'), ('whole', 'What it is built on'), ('kitchen', 'Cooking and stock'), ('lookup', 'Look up a dish'), ('allergens', 'Allergens'), ('method', 'How it is worked out')]
toc = '<nav class="cs-toc" aria-label="Contents"><b>Contents</b><ol>' + ''.join(f'<li><a href="#{i}"><span>{n + 1:02d}</span>{esc(t)}</a></li>' for n, (i, t) in enumerate(secs)) + '</ol></nav>'
sec = lambda i, n, kick, h2, lede, body: f'<section id="{i}"><p class="cs-kicker">{n:02d} · {kick}</p><h2>{h2}</h2><p class="cs-lede">{lede}</p>{body}</section>'
body = (sec('brief', 1, 'The short version', 'Three things to know', f'{N_DISH} dishes, {fmt(N)} guests, about {COV}% of all answers covered.', brief + warn)
        + sec('whole', 2, 'What it is built on', 'The ingredients guests are really ordering',
              'Start with the ingredient at the heart of each dish. A guest counts once for an ingredient, however many of their dishes are built on it.',
              main_ex + meat_note + sowhat('suppliers', f'{cap(MAIN[0][0])}, {MAIN[1][0]} and {MAIN[2][0]} carry more of the demand than any single dish does. Quality and price on these lines reach the most guests.')
              + '<h3 class="ig-h3">And the basics behind them</h3><p class="ig-p">These are the lines a kitchen reorders every week. They come from the typical recipes, so read them as a guide to scale, not a precise count.</p>'
              + basic_ex)
        + sec('kitchen', 3, 'Cooking and stock', 'How it is cooked, and what to stock', 'Each dish has one main way of cooking, and each ingredient belongs to one wholesale range.',
              meth_ex + sowhat('venues', 'Sides lean on the fryer more than any other course leans on one piece of kit. A second fryer, or sides that come off the grill or out of the oven, takes the pressure off the busiest station.')
              + sowhat('suppliers', 'Frying oil, coatings and frozen potato lines follow the sides. Oven and chilled lines follow the desserts, where baking and chilling cover most of what guests name.')
              + rng_ex)
        + sec('lookup', 4, 'Look up a dish', 'What is in a dish?', 'Pick a dish to see what it is built on, the basics it needs, how it is cooked and what it is often served with.', look_html)
        + sec('allergens', 5, 'Allergens', 'What the dream menu usually carries', 'For range planning only. A typical recipe cannot tell you what is in a particular venue’s dish.', al_ex
              + sowhat('suppliers', 'Milk, gluten and egg sit in most of the demand, so a strong free-from line has to replace dishes guests already want rather than sit beside them.'))
        + sec('method', 6, 'How it is worked out', 'The method, and how we tested it',
              f'<span>Each of the {N_DISH} dishes named 12 times or more on a course has one typical recipe, written by Dream Menu from general cookery knowledge. It is not guest data and has not been checked with venues. '
              'What a dish is built on is its lead ingredients: the first few in the recipe that are not kitchen basics. Beef in a steak, potato in chips, chocolate in a brownie. '
              'The kitchen basics are what most versions also need: butter, sugar, eggs, flour, garlic, oil, lemon, stock, herbs, tomato and the like. Where a basic is the point of the dish, as lemon is in a lemon tart or tomato in a tomato salad, it counts as what the dish is built on. '
              'An ingredient the guest named outright always counts, even when the dish is too rare to have a recipe. A roast dinner counts as roast meat, because the guest did not say which. '
              f'About {COV}% of all answers fall on a dish with a recipe; drinks are covered on their own pages. Shares are simple counts, not weighted.</span>',
              '<h3 class="ig-h3">The test</h3><p class="ig-p">We count each ingredient a second way, using only the words in the answer, and set the two side by side. Where they are close, the figure rests on what guests said. '
              + (f'Where the recipe count is more than three points higher ({", ".join(loose)}), part of it rests on our recipe: cheese in a burger, pork in a dumpling. ' if loose else '')
              + 'This test changed the page on 19 December 2026: tomato had ranked third because it sits in so many sauces, chicken was undercounted, and a roast dinner had been assumed to be beef. All three are corrected.</p>' + audit_ex))

PR = open('tools/build_prices.py', encoding='utf-8').read()
TABJS = PR[PR.index('<script>\ndocument.addEventListener'):PR.index("</script>'''") + len('</script>')]
CSS = '''<style>
.mn .mn-brief{font-size:17px;line-height:1.5;padding-left:20px;max-width:72ch}.mn .mn-brief li{margin:0 0 12px}
.mn .mn-note{font-size:13.5px;color:var(--muted);margin:10px 0 18px}
.ig-tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr));gap:14px;margin:6px 0 20px}
.ig-tile{border:1px solid var(--rule,#d9d6cf);border-radius:22px;padding:20px 20px 18px;background:var(--card,transparent);display:grid;gap:6px;align-content:start}
.ig-tile b{font-family:var(--serif,inherit);font-weight:520;font-size:clamp(40px,4.4vw,60px);line-height:1;letter-spacing:-.02em;color:var(--nx-gold,var(--c2))}
.ig-tile strong{font-size:17px;line-height:1.25}.ig-tile span{font-size:14px;line-height:1.45;color:var(--muted)}
.ig-h3{margin:34px 0 6px}.ig-p{max-width:68ch;margin:0 0 14px;color:var(--muted)}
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
print(f'analysis/ingredients.html: {N_DISH} dishes, {N} guests, {COV}% of answers covered')
