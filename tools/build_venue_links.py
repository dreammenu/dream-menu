#!/usr/bin/env python3
"""Puts a "From the venue" block on each venue page (18 Dec 2026, Gordon: "include a link to venue websites and unpack
a description from their site for each venue's page, link menus and anything else which can be provided").

  website and menu   from tools/data/menu-audit.json (the menus read for /analysis/menus): the menu address we read, and
                     the site it sits on. A menu held on a file store (not the venue's own domain) gives no website link.
  about, book, instagram   from tools/data/venue-about.json: read from the venue's own site, written in our words.

Run after tools/build_venue_pages.py (tools/refresh_all.py does). Safe to rerun: the block is replaced, not added twice.
Links open the venue's site in a new tab with rel="noopener nofollow". No guest data is involved.
"""
import collections, html, json, os, re
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
E = html.escape
NOT_A_SITE = re.compile(r'(^|\.)(cdn\.shopify\.com|squarespace-cdn\.com|static\d*\.squarespace\.com|drive\.google\.com|docs\.google\.com|dropbox\.com|amazonaws\.com|cloudfront\.net|wixstatic\.com|filesusr\.com|issuu\.com|canva\.com|linktr\.ee|facebook\.com|instagram\.com|cdn-website\.com|website-files\.com)$|^(cdn|static\d*|files|assets|media)\.')
MON = 'January February March April May June July August September October November December'.split()
nice = lambda d: f"{int(d[8:10])} {MON[int(d[5:7]) - 1]} {d[:4]}"


def main():
    audit = json.load(open('tools/data/menu-audit.json', encoding='utf-8'))
    about = json.load(open('tools/data/venue-about.json', encoding='utf-8'))['venues']
    menus = {v['id']: v for v in audit['venues'] if v.get('url')}
    pages = {f[:-5] for f in os.listdir('venue') if f.endswith('.html')}
    n = dict(pages=0, site=0, menu=0, about=0, book=0, onmenu=0)
    # 18 Dec 2026: beside the links, the dishes guests credit to this venue that its own menu lists, with the printed price.
    # Both halves are already public (the page shows what guests name here; the menu is the venue's own), and nothing is
    # compared with other venues, so no finding is added to these open pages.
    cred = collections.defaultdict(collections.Counter)
    for r in json.load(open('tools/data/venue-ledger.json', encoding='utf-8'))['records']:
        if r.get('venue') and r.get('dish_label') and r['dish_label'] != 'Other':
            cred[r['venue']][(r['course'], r['dish_label'])] += 1
    for vid in sorted(set(menus) | set(about)):
        slug = vid if vid in pages else re.sub(r'-x$', '', vid)
        if slug not in pages:
            continue
        m, a = menus.get(vid), about.get(vid, {})
        links, site = [], a.get('site')
        if m and not site:
            u = urlparse(m['url'])
            if u.scheme == 'https' and not NOT_A_SITE.search(u.netloc):
                site = f'https://{u.netloc}/'
        def btn(href, label):
            links.append(f'<a class="vl-b" href="{E(href, quote=True)}" target="_blank" rel="noopener nofollow">{label}</a>')
        if site: btn(site, 'Website'); n['site'] += 1
        if m: btn(m['url'], 'Menu'); n['menu'] += 1
        if a.get('book'): btn(a['book'], 'Book a table'); n['book'] += 1
        if a.get('instagram'): btn(a['instagram'], 'Instagram')
        for label, href in a.get('more', []): btn(href, E(label))
        if not links and not a.get('about'):
            continue
        rows = []
        if m:
            lines = collections.defaultdict(list)
            for d in m.get('dishes', []):
                if d.get('dish') and isinstance(d.get('price'), (int, float)) and 1 < d['price'] < 150:
                    lines[(d['course'], d['dish'])].append((d['name'], d['price']))
            for key, _ in cred.get(vid, collections.Counter()).most_common():
                for nm, pr in lines.get(key, [])[:2]:
                    rows.append(f'<li><b>{E(key[1])}</b><span>{E(nm[:1].upper() + nm[1:])}</span><i>£{pr:.2f}</i></li>')
            rows = rows[:5]
            if rows: n['onmenu'] += 1
        notes = []
        if a.get('about'): notes.append(f"Description from the venue's own website, in our words, read {nice(a['checked'])}."); n['about'] += 1
        if m: notes.append(f"Menu as we read it on {nice(m.get('date') or audit.get('collected'))}; menus change, so check with the venue.")
        block = ('<!--vlinks--><section class="vl-sec"><div class="wrap"><div class="card vl"><h2>From the venue</h2>'
                 + (f'<p class="vl-about">{E(a["about"])}</p>' if a.get('about') else '')
                 + f'<p class="vl-links">{"".join(links)}</p>'
                 + (f'<h3 class="vl-h3">Guests name it, the menu lists it</h3><ul class="vl-menu" data-nx-keep>{"".join(rows)}</ul>' if rows else '')
                 + f'<p class="pg-mut">{" ".join(notes)}</p></div></div></section><!--/vlinks-->')
        fn = f'venue/{slug}.html'
        s = open(fn, encoding='utf-8').read()
        s = re.sub(r'<!--vlinks-->.*?<!--/vlinks-->', '', s, flags=re.S)
        i = s.find('<section class="pg-hero"'); j = s.find('</section>', i) + len('</section>') if i >= 0 else -1
        if j < 10:
            continue
        open(fn, 'w', encoding='utf-8').write(s[:j] + block + s[j:]); n['pages'] += 1
    for fn in (f'venue/{x}.html' for x in pages):   # an earlier build of this script added a nearby block; the pages already carry one
        t = open(fn, encoding='utf-8').read()
        if '<!--vnear-->' in t:
            open(fn, 'w', encoding='utf-8').write(re.sub(r'<!--vnear-->.*?<!--/vnear-->', '', t, flags=re.S))
    print(f"venue links: {n['pages']} pages | website {n['site']} | menu {n['menu']} | description {n['about']} | booking {n['book']} | priced dishes {n['onmenu']}")


if __name__ == '__main__':
    main()
