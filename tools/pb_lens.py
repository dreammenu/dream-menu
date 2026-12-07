"""The hospitality playbooks lens (6 Dec 2026).

tools/build_case_studies.py writes tools/data/playbooks.json from the Insight Series report
/case-studies/playbooks (ten books, eight lessons, a scorecard). This module turns one lesson into a short
"Playbook lens" note, so the openings findings, State of the Menu, the account playbook, the rep sheet,
the operator toolkit and the press kit all quote the same lessons and verdicts. Text only: safe on public pages.
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_P = None

# the lesson each account-playbook play (tools/build_playbook.py) reads through
PLAY_LENS = {'seafood': 'remembered', 'grill': 'value', 'dessert': 'last', 'world': 'essential', 'sides': 'people', 'bar': 'dots'}


def data():
    global _P
    if _P is None:
        fn = os.path.join(ROOT, 'tools', 'data', 'playbooks.json')
        _P = json.load(open(fn, encoding='utf-8')) if os.path.exists(fn) else {}
    return _P


def lesson(key):
    return (data().get('lessons_by_id') or {}).get(key)


def note(key, extra=''):
    """One-paragraph lens note: lesson name, authors, the line, optional extra sentence, link to the lesson."""
    L = lesson(key)
    if not L:
        return ''
    return (f'<p class="pb-lens"><b>Playbook lens</b> <span>{L["name"]}</span> ({L["who"]}). {L["line"]}'
            + (f' {extra}' if extra else '') + (f' <i>Try this:</i> {L["tip"]}' if L.get('tip') else '') + f' <a href="{L["href"]}">Read the lesson</a></p>')


def plain(key):
    """The lesson as plain text for data files (the rep sheet drawer)."""
    L = lesson(key)
    return dict(name=L['name'], who=L['who'], line=L['line'], tip=L.get('tip', ''), href=L['href']) if L else None


CSS = ('.pb-lens{border-left:4px solid var(--navy,#14213d);background:var(--panel,#f4f2ec);padding:10px 14px;margin:10px 0 16px;max-width:72ch;font-size:15px}'
       '.pb-lens b{display:block;font-size:11px;letter-spacing:.08em;text-transform:uppercase;margin-bottom:4px;color:var(--navy,#14213d)}'
       '.pb-lens span{font-weight:600}.pb-lens a{white-space:nowrap}')
