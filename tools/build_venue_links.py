#!/usr/bin/env python3
"""Puts a "From the venue" block on each venue page (18 Dec 2026, Gordon: "include a link to venue websites and unpack
a description from their site for each venue's page, link menus and anything else which can be provided").

  website and menu   from tools/data/menu-audit.json (the menus read for /analysis/menus): the menu address we read, and
                     the site it sits on. A menu held on a file store (not the venue's own domain) gives no website link.
  about, book, instagram   from tools/data/venue-about.json: read from the venue's own site, written in our words.

Run after tools/build_venue_pages.py (tools/refresh_all.py does). Safe to rerun: the block is replaced, not added twice.
Links open the venue's site in a new tab with rel="noopener nofollow". No guest data is involved.
"""
import html, json, os, re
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
    n = dict(pages=0, site=0, menu=0, about=0, book=0)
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
        notes = []
        if a.get('about'): notes.append(f"Description from the venue's own website, in our words, read {nice(a['checked'])}."); n['about'] += 1
        if m: notes.append(f"Menu as we read it on {nice(m.get('date') or audit.get('collected'))}; menus change, so check with the venue.")
        block = ('<!--vlinks--><section class="vl-sec"><div class="wrap"><div class="card vl"><h2>From the venue</h2>'
                 + (f'<p class="vl-about">{E(a["about"])}</p>' if a.get('about') else '')
                 + f'<p class="vl-links">{"".join(links)}</p><p class="pg-mut">{" ".join(notes)}</p></div></div></section><!--/vlinks-->')
        fn = f'venue/{slug}.html'
        s = open(fn, encoding='utf-8').read()
        s = re.sub(r'<!--vlinks-->.*?<!--/vlinks-->', '', s, flags=re.S)
        i = s.find('<section class="pg-hero"'); j = s.find('</section>', i) + len('</section>') if i >= 0 else -1
        if j < 10:
            continue
        open(fn, 'w', encoding='utf-8').write(s[:j] + block + s[j:]); n['pages'] += 1
    print(f"venue links: {n['pages']} pages | website {n['site']} | menu {n['menu']} | description {n['about']} | booking {n['book']}")


if __name__ == '__main__':
    main()
