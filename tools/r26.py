#!/usr/bin/env python3
"""The 2026 report's content, carried into the live sections (8 Dec 2026).

Gordon: "remove the report 2026, but include any information in other sections, it is valuable". The report was written
once at a spring and autumn data date. Its editorial reads (occasions, theses, neighbourhoods, the traits of
recommended venues, the case studies) are kept here as they were written; every count in them is now read from the
live data, and claims the data no longer supports are corrected or dropped. Each function returns HTML for one host:

  glasgow_depth()        /city/glasgow            (build_venue_pages.py)
  openings_more(O)       /analysis/openings       (openings.py)
  course_notes()         /analysis/demand         (build_pages.py)
  fatigue()              /analysis/change         (build_pages.py)
  operator_more(LK)      /quarterly, operator view (quarterly_report.py)
  about_more()           /about                   (build_reports.py)
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape


def _load(fn):
    t = open(os.path.join(ROOT, fn), encoding='utf-8').read()
    m = re.search(r'window\.\w+\s*=\s*', t)
    return json.JSONDecoder().raw_decode(t[m.end():])[0]


_C = {}


def PD():
    if 'P' not in _C:
        _C['P'] = _load('partner-data.js')
    return _C['P']


def DM():
    if 'D' not in _C:
        _C['D'] = _load('dm-data.js')
    return _C['D']


def guests(name, city='Glasgow'):
    """Live count of guests naming a venue (dm-data.js), matched on the start of the name."""
    for v in DM()['venues']:
        if v.get('c') == city and v['n'].lower().startswith(name.lower()):
            return v.get('g') or 0
    return 0


def item(k, label):
    t = PD()['trends'][k]
    for it in t.get('all', []) + t.get('cats', []) + t.get('few', []) + t['groups'] + [x for v in (t.get('parts') or {}).values() for x in v]:
        if (it.get('l') or it['c']) == label or it['c'] == label:
            return it
    return None


def n_of(k, label):
    it = item(k, label)
    return it['n'] if it else 0


def pct_of(k, label):
    it = item(k, label)
    return it['pct'] if it else 0


def _tbl(head, rows, cls='r26-t'):
    return (f'<div class="tablewrap"><table class="{cls}"><thead><tr>' + ''.join(f'<th>{h}</th>' for h in head) + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows) + '</tbody></table></div>')


SRC_R26 = ('An editorial read; counts are live from Dream Menu interviews '
           'and venue answers, refreshed with every batch.')

AREA = {'finnieston': '/area/glasgow-finnieston-and-charing-cross', 'centre': '/area/glasgow-city-centre-and-merchant-city',
        'east': '/area/glasgow-east-end-and-dennistoun', 'west': '/area/glasgow-west-end', 'south': '/area/glasgow-southside'}


# ---------------------------------------------------------------- Glasgow in depth (city guide)
def glasgow_depth():
    g = guests
    nb = [
        (f'<a href="{AREA["finnieston"]}">Finnieston and Argyle Street</a>', 'The established quality corridor: the best-known food street in Glasgow',
         f'Crabshakk ({g("Crabshakk Finnieston")}), Gloriosa ({g("Gloriosa")}), Ox and Finch ({g("Ox and Finch")})', 'Mature. Rents reflect success; new entries are limited and expensive.'),
        (f'<a href="{AREA["centre"]}">Merchant City and the city centre</a>', 'Destination dining, hotel-adjacent, the most visitors',
         f'Sebb&rsquo;s ({g("Sebb")}), Margo ({g("Margo")}), Dishoom ({g("Dishoom")})', 'Hotel partnerships growing; independent sites at the right price are scarce.'),
        (f'<a href="{AREA["east"]}">The Barras and the Gallowgate</a>', 'The most exciting emerging food district: community-driven and authentic',
         f'Eight Coffee ({g("Eight Coffee")}), Fook Mei ({g("Fook Mei")})', 'Potentially the highest-opportunity district, with lower entry costs than Finnieston.'),
        (f'<a href="{AREA["west"]}">The West End</a>', 'University-adjacent, high food literacy, evening dining',
         f'Ka Pao ({g("Ka Pao")}), Sugo Pasta ({g("Sugo Pasta")}), The Clarence ({g("The Clarence")})', 'A strong existing offer; new formats need to fill a specific gap.'),
        (f'<a href="{AREA["south"]}">The Southside and Shawlands</a>', 'Neighbourhood dining with a growing quality cluster',
         f'Big Counter ({g("Big Counter")}), The Loveable Rogue ({g("The Loveable Rogue")})', 'The district most likely to surprise: lower rents, loyal locals, gaps in several categories.'),
        ('The East End and Duke Street', 'Underserved for quality dining, with a growing residential base', 'A few independents', 'High opportunity relative to the competition: the people are there, the offer is not yet.'),
        ('Broomielaw and Tradeston', 'Development-led, mixed residential and commercial', 'Little established offer', 'Medium term, as residential density rises.'),
    ]
    traits = [('A dish the venue is known for', 'Not a theme: a dish people name. The scallops, the focaccia, the miso old fashioned, the spiced fries.'),
              ('Pricing that feels honest', 'None of these venues is cheap. All are described as &ldquo;worth it&rdquo;.'),
              ('A clear, sayable identity', 'Guests can describe it in one sentence before recommending it, so they recommend it more often.'),
              ('Visible, genuine warmth', 'Not formal service: knowledge, and the feeling that the person serving cares.'),
              ('Counter seats or walk-ins', 'Bar dining and walk-in-friendly formats signal confidence.'),
              ('Consistency across visits', 'The most repeated phrase in positive recommendations is &ldquo;every time&rdquo;.'),
              ('An authentic concept', 'It feels built by someone who wanted it to exist, not by a committee chasing a market.')]
    cases = [('Crabshakk', g('Crabshakk Finnieston'), 'Category ownership. The scallops are described as definitive, &ldquo;the ones I judge everything else against&rdquo;. After a rebrand removed favourites, recommendations picked up a qualifier: &ldquo;go for the scallops&rdquo;. Dishes people love belong to the community as much as the kitchen.'),
             ('Margo', g('Margo'), 'Named after the owner&rsquo;s late mother: a personal story builds ownership faster than brand strategy. One dessert and one drink (the chocolate nemesis, the frozen martini) are good enough to travel on their own. A Bib Gourmand within months of opening.'),
             ('Gloriosa', g('Gloriosa'), 'The focaccia, from flour milled from a named grower&rsquo;s grain, is a reference point for a whole category. When it closed briefly in 2025, people talked about it as something that was theirs.'),
             ('Sebb&rsquo;s', g('Sebb'), 'Every sensory element is a decision. The spiced fries and the margaritas are reasons to visit in their own right; reported first-year sales put one side dish alone at over £100,000.'),
             ('Trust by Modou', g('Trust by Modou'), 'Five courses at a fixed price. The fixed menu is an act of trust, and the language guests use for it is the most intense in the data, per guest.')]
    insights = [f'The Southside has the widest gap between how often guests name it and how much attention it gets. Big Counter is named by {g("Big Counter")} guests.',
                f'Vegan has crossed into the mainstream: Suissi Vegan Kitchen is named by {g("Suissi")} guests, many of them meat-eaters.',
                f'Two chains earn real respect: Dishoom ({g("Dishoom")} guests) and Mowgli ({g("Mowgli")}), more than many long-standing independents.',
                'Korean, Ethiopian and Eritrean, Colombian and Venezuelan food each have one well-loved operator and little competition.',
                'The market-to-permanent route works: Eight Coffee, Fook Mei and the Crumbleologist went from the Barras to their own sites with a following already built.',
                'Pop-ups build real followings before anyone signs a lease.']
    mich = [('Cail Bruich', 'One MICHELIN Star', 'Lorna McNee; Glasgow&rsquo;s Star since 2021.'),
            ('Unalome by Graeme Cheevers', 'One MICHELIN Star', 'Classical European with Japanese influence.'),
            ('Ox and Finch', 'Bib Gourmand', 'Scoop group; the most consistently held Bib in the city.'),
            ('Ka Pao', 'Bib Gourmand', 'Scoop group; south-east Asian influence.'),
            ('Margo', 'Bib Gourmand', 'Scoop group; the fastest Bib in Glasgow.'),
            ('Sebb&rsquo;s', 'Bib Gourmand and Exceptional Cocktail Award', 'Scoop group; both in year one.'),
            ('The Clarence', 'Bib Gourmand', 'Cultar group&rsquo;s accessible offshoot.'),
            ('Angeethi', 'Bib Gourmand', 'Regional Indian in Cardonald: recognition is not about postcode.'),
            ('GaGa', 'Bib Gourmand', 'One of few Malaysian Bibs in Scotland.')]
    return ('<section id="glasgow-depth"><div class="wrap">'
            '<h2 class="pg-h2">Glasgow in depth</h2><p class="pg-mut" style="margin:-6px 0 12px">Neighbourhoods, what recommended venues share, five case studies and the guides. '
            'Venue figures are guests naming the venue, live.</p>'
            '<div class="card ct-wide"><h2>Neighbourhoods</h2>'
            + _tbl(['District', 'Character', 'Venues guests name (guests)', 'Trajectory'], nb)
            + '<p><b>The site-selection signal.</b> The most useful pattern is not where the best venues are but where guests&rsquo; enthusiasm is ahead of the quality on offer: '
              'the Barras, the East End and parts of the Southside. Prime food and drink rents rose to about £50 a square foot in 2025; the Barras and the Southside are better value.</p></div>'
            '<div class="pg-grid">'
            '<div class="card"><h2>Six things the data says about Glasgow</h2><ul>' + ''.join(f'<li>{x}</li>' for x in insights) + '</ul></div>'
            '<div class="card"><h2>Seven things recommended venues share</h2><ol class="r26-ol">' + ''.join(f'<li><b>{a}.</b> {b}</li>' for a, b in traits) + '</ol></div>'
            '</div>'
            '<div class="card ct-wide"><h2>Five case studies</h2><div class="r26-cases">'
            + ''.join(f'<article><h3>{a}</h3><p class="r26-n">{n} guests name it</p><p>{b}</p></article>' for a, n, b in cases)
            + '</div></div>'
            '<div class="card ct-wide"><h2>The guides in Glasgow</h2><p>Nine Glasgow recognitions in the 2026 MICHELIN Guide: two Stars and seven Bib Gourmands, four of them from one group. '
              'The Scoop model rests on a long talent pipeline and venues with completely distinct identities.</p>'
            + _tbl(['Venue', 'Recognition', 'Context'], mich) + '<p class="pg-mut">Every MICHELIN, 50 Best and guide award is on the <a href="/awards">award winners page</a>.</p></div>'
            f'<p class="pg-mut">{SRC_R26}</p></div></section>')


# ---------------------------------------------------------------- openings: occasions, formats, theses, questions, risks
def openings_more(O):
    ns = json.load(open(os.path.join(ROOT, 'tools', 'data', 'next-stop-categories.json'), encoding='utf-8'))
    c = ns['counts']
    sweet = c.get('Cafe / brunch spot', 0) + c.get('Bakery', 0) + c.get('Dessert / ice cream / gelato', 0)
    occ = [('The celebration', 'To feel special and have a story to tell.', 'Cail Bruich, Unalome, Margo, The Clarence', 'No mid-market venue has built a full celebration package: a pre-ordered dessert, a booking conversation, a small surprise.'),
           ('The first date', 'To look good and avoid awkward logistics.', 'Sebb&rsquo;s, Margo, Roya', 'The West End and the Southside have no clear walk-in cocktail equivalent.'),
           ('The work lunch', 'Efficiency, and to be back in time.', 'The Clarence, Sugo, The Spanish Butcher', 'A quality 45-minute fixed-price lunch is almost absent.'),
           ('The treat', 'Permission to enjoy without organising anything.', 'Trust by Modou, Gloriosa', 'Solo dining: a counter-first format that makes eating alone feel chosen.'),
           ('The group dinner', 'Logistics removed and something for everyone.', 'Ka Pao, Margo, Ox and Finch', 'Groups above eight are poorly served outside private dining rooms.'),
           ('The neighbourhood regular', 'Reliability and the feeling of being known.', 'The Loveable Rogue, Gloriosa', 'Partick, Dennistoun and Shawlands each need a habitual quality local.'),
           ('The spontaneous discovery', 'Low risk, easy to commit to.', 'Sebb&rsquo;s, the Barras operators', 'Most of the best venues need a booking; the walk-in that rewards impulse is rare.')]
    theses = [('Back the next quality independent group', 'The Scoop template: distinct venues, shared infrastructure, a long talent pipeline. A five to seven-year horizon.'),
              ('The dessert destination', 'The highest-confidence, lowest-capital gap in the concept list above: a small site of 30 to 40 covers, with a two to three-year first-mover window.'),
              ('District formation', 'Back the district at the turn from emerging to arrived: mixed use with quality food and drink below, as Glasgow&rsquo;s Finnieston was in 2012 and the Barras is now.'),
              ('Hotel and independent partnerships', 'The hotel brings the space and footfall, the concept brings the identity.'),
              ('Brunch and the café', f'The most underprovided occasion against demand: a café, brunch spot or bakery is the next stop for {c.get("Cafe / brunch spot", 0) + c.get("Bakery", 0)} guests, with weekly repeat custom and low acquisition cost.')]
    qs = [('Is there a clear reason to visit?', 'One sentence a guest could use to recommend you.'),
          ('Is there a signature dish, drink or experience?', 'A named asset that travels in conversation on its own.'),
          ('Are the digital basics in order?', 'A current menu everywhere, a Google profile, honest photos, review replies.'),
          ('Are the unit economics modelled, not assumed?', 'Covers, spend per head, revenue per seat hour, drinks mix, dish margin.'),
          ('Is the venue built for a specific occasion?', 'Celebration, treat, regular, group or work lunch.')]
    bins = dict(PD()['extra']['bin'])
    risks = ['Reading the interviews as the whole market. They describe the food-literate audience, not every diner, and the operator survey is directional.',
             f'Following trends guests already reject: matcha ({bins.get("Matcha", 0)} want it gone), Dubai chocolate ({bins.get("Dubai chocolate", 0)}), filming food and gimmick plating.',
             'Cost pressure in a hard year: food, energy, labour and rent are each named by more than half of operators.',
             'No clear identity or signature. The middle-market independent, squeezed between differentiated venues and chains, is where the pain concentrates.',
             'Treating a one-off event (the 2026 Commonwealth Games) as the end point. The value is in turning first visits into regulars.']
    return ('<div class="op-f" id="occasions"><p class="op-k"><span>9</span>Occasions and formats</p><h3 class="iv-h3">Seven dining occasions, and the gap in each</h3>'
            '<div class="op-txt"><p>People do not just go out to eat. They go for a birthday, a first date or a Tuesday when they cannot face cooking. Each is a different commercial job, '
            'and venues built for one occasion well outperform venues built for all of them equally.</p></div>'
            + _tbl(['Occasion', 'What the guest needs', 'Who does it well, in the data', 'The gap'], occ)
            + f'<div class="op-txt"><p><b>Coffee, bakeries and sweet treats.</b> A café, bakery, dessert or gelato venue is the next stop for {sweet} guests. Specialists win moments restaurants cannot: '
              'the mid-morning coffee, the walk for gelato after dinner. Own one item completely, treat gluten-free as a market rather than a constraint, and price for regulars.</p>'
              '<p><b>Breakfast and brunch.</b> Desire without a destination. Guests want craft applied to formats they love: a proper hollandaise, seasonal French toast, a full Scottish that earns the name.</p>'
              '<p><b>The market-to-permanent pathway.</b> The least risky route to an opening now runs through a market or pop-up. Fook Mei spent two years at the Barras and opened its permanent site '
              'into an audience that was already queuing.</p></div></div>'
            '<div class="op-f" id="theses"><p class="op-k"><span>10</span>For investors</p><h3 class="iv-h3">Five investable theses</h3>'
            '<div class="op-txt"><p>Five places for capital, read with the concept gaps above. The evidence is deepest in Glasgow, so the examples are Glasgow&rsquo;s; the theses travel to any city with the same pattern of demand ahead of supply.</p><ol>'
            + ''.join(f'<li><b>{a}.</b> {b}</li>' for a, b in theses) + '</ol></div></div>'
            '<div class="op-f" id="before-you-invest"><p class="op-k"><span>11</span>Before you commit</p><h3 class="iv-h3">Five questions before you invest time or money</h3>'
            '<div class="op-txt"><p>If a venue, concept or investment cannot answer all five clearly, it is not ready yet.</p><ol>'
            + ''.join(f'<li><b>{a}</b> {b}</li>' for a, b in qs) + '</ol>'
            '<p><b>The risks to read alongside.</b></p><ul>' + ''.join(f'<li>{r}</li>' for r in risks) + f'</ul><p class="pg-mut">{SRC_R26}</p></div></div>')


# ---------------------------------------------------------------- what to do, course by course (demand)
def course_notes():
    P = PD()
    st = lambda k, l: f'{n_of(k, l)} guests'
    rows = {
        'Starters': [('Scallops', st('s', 'Scallops'), 'One venue owns this. Challenge with a distinct identity, not the same format.'),
                     ('Focaccia and sourdough', st('d', 'Sourdough and butter'), 'Named grain, house fermentation, house butter: the difference between a commodity and a signature.'),
                     ('Haggis bon bons', st('s', 'Haggis bon bons'), 'No definitive venue. Name the black pudding supplier; make your own chutney.'),
                     ('Burrata', 'wanted, not owned', 'Still wanted but needs a reason to exist. &ldquo;Burrata alone is 2019.&rdquo;')],
        'Mains': [('Steak', st('m', 'Steak'), 'Explain the animal, the farm and the ageing. Provenance sells premium cuts.'),
                  ('Pasta', st('m', 'Pasta'), '&ldquo;House pasta&rdquo; says more than &ldquo;linguine&rdquo;. The process is part of the value.'),
                  ('Whole fish', st('m', 'Cod, hake and white fish'), 'The format gap: few venues serve a whole turbot or sea bass.'),
                  ('Sunday roast', st('m', 'Sunday roast'), 'Ritual language and few destinations. Price it at £30 or more and book it like a restaurant.'),
                  ('Curry', st('m', 'Curry'), 'Regional specificity is the differentiator: &ldquo;Chettinad lamb&rdquo;, not &ldquo;curry&rdquo;.')],
        'Sides': [('Chips and fries', st('d', 'Chips and fries'), 'The biggest side and losing share: build a fries programme that justifies the order (spiced, hand-cut, beef dripping).'),
                  ('Truffle fries', st('d', 'Truffle fries'), 'A real truffle product, named, is still interesting; flavouring spray is not.'),
                  ('Mac and cheese', st('d', 'Mac and cheese'), 'Named cheese, house béchamel, a crisp top. Easy to add, earns outsized comment, and on few menus.')],
        'Desserts': [('Tiramisu', st('p', 'Tiramisu'), 'Not a menu filler. The ones people remember have a cultural relationship with the dish.'),
                     ('Sticky toffee pudding', st('p', 'Sticky toffee pudding'), 'The dessert that makes people come back.'),
                     ('Dessert as revenue', 'every table', 'When guests leave for dessert elsewhere, another operator gets the final spend and the final memory.')],
        'Drinks': [('Margarita', st('a', 'Margarita'), 'Three variants: classic, spicy, seasonal. Name the tequila.'),
                   ('Martini', st('a', 'Martini'), 'Own one variation with a story rather than seven generic ones.'),
                   ('Spritz', st('a', 'Spritz'), 'Lead with Hugo or a house spritz; Aperol as an option, not the lead.'),
                   ('Guinness', st('a', 'Guinness and stout'), 'Pour it properly, at temperature. People notice a bad pour.'),
                   ('No and low', st('k', 'No and low alcohol'), 'At least four designed alcohol-free drinks, named with the same care as cocktails.')]}
    body = ''.join(f'<details class="iv-ref r26-course"><summary>{course} <small>what to do with the dishes guests name most</small></summary>'
                   + _tbl(['Dish or format', 'Dream answers', 'What to do'], r) + '</details>' for course, r in rows.items())
    return ('<h3 class="iv-h3 iv-h3b" id="course-notes">What to do, course by course</h3>'
            '<p class="iv-sub">Menu calls for the dishes guests name most, with today&rsquo;s counts. Guests were asked for an ideal, not a recent meal, so these read as what they really want.</p>'
            + body)


# ---------------------------------------------------------------- trend fatigue, with what to do instead (change)
def fatigue():
    bins = PD()['extra']['bin']
    instead = {'Matcha': 'Leave matcha to specialists who do it brilliantly. For green in desserts, try mint, basil or shiso.',
               'Dubai chocolate': 'Technically excellent classics: a chocolate nemesis, a properly tempered mousse, a restrained fondant.',
               'Filming food and mukbang': 'Make the room good to eat in, not only to film in.',
               'Viral TikTok food': 'Lead with culinary intent rather than following feeds.',
               'Small plates': 'Keep sharing where it suits the format; give guests a clear path through the menu.',
               'Hot honey': 'Use sparingly and with a reason.',
               'Pistachio (everything)': 'Hazelnut, walnut, brown butter and praline are underused.',
               'Deconstructed and gimmick plating': 'The test: does it make the food taste better, or only photograph better?',
               'Loaded and dirty food': 'Keep one loaded item at most, and make it properly.',
               'Liquorice, mint and divisive flavours': 'Offer them as a choice, not as the only version.'}
    rows = [(E(n), v, instead.get(n, '')) for n, v in bins[:10]]
    return ('<h3 class="iv-h3 iv-h3b" id="fatigue">Trend fatigue: what to stop doing, and what to do instead</h3>'
            '<p class="iv-sub">Unprompted answers to &ldquo;Do you have a food trend you wish would quietly disappear?&rdquo;, live. '
            'AI-generated food imagery is also called out unprompted: these are people who make food content, and they can spot it.</p>'
            + _tbl(['Trend', 'Guests who want it gone', 'Do this instead'], rows))


# ---------------------------------------------------------------- the operator view, in more depth (State of the Menu)
def operator_more(LK):
    n = LK['n']
    sig = [(a, b) for a, b in LK.get('signals', []) if b > 1 and a != 'None']
    sup = [(a, b) for a, b in LK.get('support', []) if b > 1]
    pcn = lambda b: f'{100 * b / n:.0f}%'
    return ('<div class="prose r26-ops">'
            '<h3>The signals operators watch</h3><p>' + '; '.join(f'{E(a.lower())} ({pcn(b)})' for a, b in sig[:6]) + '. '
            'Spend per head is flat for most and down for some; with costs rising, flat spend is a real-terms fall. Guests are trading down, not out: skipping the starter, the second cocktail, the dessert.</p>'
            '<h3>What would help most</h3><p>' + '; '.join(f'{E(a.lower())} ({pcn(b)})' for a, b in sup[:6]) + '. VAT comes up unprompted more than anything else in the open answers.</p>'
            '<h3>What actually made a difference</h3><ul>'
            '<li><b>Revenue:</b> menu engineering to a clear price point, such as a three-course lunch at £30 that &ldquo;has taken off&rdquo;, and lunch vouchers that kept January and February full.</li>'
            '<li><b>Demand:</b> social media pushes, TikTok, and &ldquo;creating a sales team within my existing team&rdquo;.</li>'
            '<li><b>Cost:</b> supplier renegotiation, and equipment that cut waiting times.</li>'
            '<li><b>Difference:</b> &ldquo;creating a unique offering unavailable elsewhere&rdquo;.</li></ul>'
            '<p>Less successful: shorter opening hours, and smaller menus that some guests missed.</p>'
            '<blockquote>People are still dining out, but they&rsquo;re holding back, trading down, or skipping extras. <cite>Restaurant operator</cite></blockquote>'
            '<blockquote>The industry isn&rsquo;t dying: it&rsquo;s being watered down. <cite>Restaurant operator</cite></blockquote>'
            '<h3>For operators</h3><ul><li>Audit food, energy, labour and rent as one cost stack, not four lines.</li>'
            '<li>Pull the rent and rates lever: a lease conversation or a rates appeal is more likely to work than most assume, and it is the least-used lever.</li>'
            '<li>Watch spend per head more closely than covers, and plan on rolling 13-week forecasts while predictability is this low.</li></ul>'
            '<h3>For decision makers</h3><ul><li>VAT relief in line with European hospitality norms, the ask the sector has organised around.</li>'
            '<li>Structural business rates reform, not a one-off relief; energy support for hospitality SMEs; tourism and footfall initiatives; a single point of engagement for the sector.</li></ul>'
            f'<p class="iv-src">2026 Look Ahead survey, {n} operators, April to May 2026; quotes are from the open answers.</p></div>')


# ---------------------------------------------------------------- about: the sponsor, independence and the datasets
def about_more():
    P, D = PD(), DM()
    return ('<!--r26-about--><section id="partnership"><div class="wrap"><h2>How partners work with Dream Menu</h2>'
            '<p>Dream Menu works with partners across the industry: wholesalers and suppliers, operators and groups, investors, and the public sector. '
            'Partners get the full figures, the quarterly briefing and reports built around their own questions.</p>'
            '<h3>Editorial independence</h3><p>Dream Menu keeps complete editorial control over all research, analysis, rankings, commentary and conclusions. No partner has influence over the method, '
            'the interview data, the findings, the recommendations or the commercial assessments, or any right of approval or veto. A partner approves the artwork and copy of its own branded elements and nothing else. '
            'Where a partner&rsquo;s commercial interests and the data disagree, the data is published as found. No venue, supplier, operator or brand has paid for inclusion, ranking or endorsement.</p>'
            f'<h3>The data behind it</h3><p>{P["n_all"]:,} interviews with chefs, hospitality people, food writers and food-led diners since September 2025, '
            f'{D["meta"]["venues"]:,} venues named, a field survey of {P["look"]["n"]} operators (April to May 2026), chef and owner interviews and the Dream Fringe responses. '
            'Everything is stated preference, not sales data. The people interviewed are the ones others listen to when deciding where to eat.</p>'
            '</div></section><!--/r26-about-->')


CSS = ('.r26-t{width:100%}.r26-t td{vertical-align:top}.r26-ol li{margin:6px 0}'
       '.r26-cases{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:16px}.r26-cases article{border-top:3px solid var(--gold,#e5b80b);padding-top:10px}'
       '.r26-cases h3{margin:0 0 2px;font-size:18px}.r26-n{margin:0 0 6px;font-size:13px;color:var(--muted,#666);font-weight:600}'
       '.r26-course summary small{font-weight:400;color:var(--muted,#666);margin-left:6px}'
       '.r26-ops h3{margin-top:18px}.r26-ops blockquote{margin:12px 0;padding-left:14px;border-left:3px solid var(--gold,#e5b80b)}.r26-ops cite{display:block;font-size:13px;color:var(--muted,#666);font-style:normal}')
