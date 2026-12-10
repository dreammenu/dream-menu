"""Rank of a starter on each measure, so its rank always sits beside the figure it belongs to (10 Dec 2026).

Gordon found soup at 6.5% in some places and 7.6% or 7.7% in others. Both soup figures are right but measure
different things: 6.5% is the share of all starter answers (pct), 7.6% the share since April 2026 (late).
7.7% is scallops' share of all starter answers. Soup is number 2 on the first measure and number 1 on the second,
so every sentence states the period and takes its rank from this module.
"""


def _lab(x):
    return x.get('l') or x['c']


def rank(P, label='Soup', course='s', key='pct'):
    """(rank, leader label, leader value) on one measure: 'pct' all answers, 'late' since April, 'early' late 2025."""
    cats = P['trends'][course]['cats']
    me = next(x for x in cats if _lab(x) == label)
    others = [x for x in cats if _lab(x) != label]
    r = 1 + sum(1 for x in others if (x.get(key) or 0) > (me.get(key) or 0))
    lead = max(others, key=lambda x: x.get(key) or 0)
    return r, _lab(lead), lead.get(key)


def ordinal(n):
    return {1: 'number 1', 2: 'number 2', 3: 'number 3'}.get(n, f'number {n}')


def since_april(P, label='Soup', course='s'):
    """'the most-named starter since April 2026' or 'number 2 starter since April 2026, behind scallops'."""
    r, lead, _ = rank(P, label, course, 'late')
    return 'the most-named starter since April 2026' if r == 1 else f'the {ordinal(r)} starter since April 2026, behind {lead.lower()}'
