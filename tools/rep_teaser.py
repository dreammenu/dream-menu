"""The rep sheet, surfaced across the site (6 Dec 2026).

teaser(): a public, locked panel with counts only (no venue names), for /for-business, /quarterly and /analysis/openings.
hub_panel(): the partner panel for the partner briefing (partner/hub.js, behind sign-in), with the top Tier A accounts.
Both read partner/sell-data.js (tools/build_accounts.py). Styles: .rt-* in brand.css.
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = lambda x: html.escape(str(x), quote=True)


def _load():
    fn = os.path.join(ROOT, 'partner', 'sell-data.js')
    if not os.path.exists(fn):
        return None
    s = open(fn, encoding='utf-8').read()
    m = re.search(r'window\.DM_SELL\s*=\s*', s)
    return json.JSONDecoder().raw_decode(s[m.end():])[0]


def _counts(S):
    V = S['v']
    rngs = sorted({r for v in V for r in v['r']})
    return dict(n=len(V), a=sum(1 for v in V if v.get('tier') == 'A'), leads=len(S.get('leads') or []), prot=sum(1 for v in V if v['w']),
                g=sum(1 for v in V if v['mk'] == 'Glasgow'), e=sum(1 for v in V if v['mk'] == 'Edinburgh'), r=len(rngs))


GHOST = ''.join(f'<i style="left:{x}%;top:{y}%;width:{d}px;height:{d}px"></i>' for x, y, d in
                ((18, 30, 22), (26, 44, 14), (31, 38, 30), (37, 52, 12), (44, 40, 18), (52, 60, 10), (61, 34, 16), (68, 48, 24), (74, 62, 12), (82, 36, 14), (22, 66, 10), (48, 24, 12), (88, 56, 18)))


def teaser(where=''):
    S = _load()
    if not S:
        return ''
    c = _counts(S)
    nxt = '/login?next=/partner/accounts'
    return (f'<section class="rt"><div class="wrap rt-in"><div class="rt-txt"><p class="rt-k">For partners · The rep sheet</p>'
            f'<h2>{c["n"]} Scottish venues to call, <em>ranked by what guests name there</em></h2>'
            f'<p>Every venue guests name for dishes in a supplier&rsquo;s ranges, scored by proven demand and tiered for the sales team, on a map, with the dish to open with and the play for each account. '
            f'Updated every Monday from the interviews.</p>'
            f'<ul class="rt-n"><li><b>{c["a"]}</b>Tier A accounts</li><li><b>{c["r"]}</b>supplier ranges</li><li><b>{c["leads"]}</b>new openings to call</li><li><b>{c["prot"]}</b>accounts to protect</li></ul>'
            f'<p class="rt-act"><a class="cta" href="{nxt}">Partner sign-in</a> <a class="go" href="/for-business#work">Become a partner</a></p></div>'
            f'<div class="rt-pv" aria-hidden="true"><div class="rt-map">{GHOST}</div><div class="rt-cards"><span></span><span></span><span></span></div>'
            f'<p class="rt-lock">Partner only</p></div></div></section>')


def hub_panel():
    S = _load()
    if not S:
        return ''
    c = _counts(S)
    top = [v for v in S['v'] if v.get('tier') == 'A'][:6]

    def card(v):
        rs = sorted(v['r'], key=lambda r: -v['r'][r]['x'])
        l = v['r'][rs[0]]['s'][0]
        k = l['k']
        return (f'<a class="rt-acc" href="/partner/accounts?v={E(v["p"])}"><b>{E(v["n"])}</b><small>{E(v["c"])} · {E(rs[0])}</small>'
                f'<span>Open with {E(l["d"])}, named {"once" if k == 1 else "twice" if k == 2 else str(k) + " times"}</span></a>')
    return (f'<section class="ph-sec" id="rep-sheet"><div class="wrap"><div class="ph-head"><h2 data-short="Rep sheet">The rep sheet this week</h2>'
            f'<p>{c["n"]} Scottish venues scored for supplier ranges: {c["g"]} in Glasgow, {c["e"]} in Edinburgh. Start with Tier A.</p></div>'
            f'<ul class="rt-n rt-n2"><li><b>{c["n"]}</b>venues scored</li><li><b>{c["a"]}</b>Tier A</li><li><b>{c["leads"]}</b>new openings</li><li><b>{c["prot"]}</b>to protect</li></ul>'
            f'<div class="rt-accs">{"".join(card(v) for v in top)}</div>'
            '<p class="ph-actions"><a class="cta" href="/partner/accounts">Open the rep sheet</a> <a class="ph-ghost" href="/partner/playbook">The account playbook</a> <a class="ph-ghost" href="/partner/accounts#new-openings">New openings</a></p></div></section>\n')
