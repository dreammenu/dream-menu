#!/usr/bin/env python3
"""The whole rebuild after new interviews, in the right order (16 Dec 2026). Stops at the first failure.

  python3 tools/refresh_all.py            rebuild every page, then run the checks
  python3 tools/refresh_all.py --list     print the order

Run it after add_interviews.py, add_venues.py, clean_venues.py and make_generator_rows.py. It adds no data of its own,
so it is safe to run twice. This list is the one place the order is kept: a new builder goes here.
"""
import os, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORDER = '''build_weights refresh_static build_other_awards build_intel build_trends build_benchmarks build_drinks build_partner
build_pages build_case_studies build_press build_briefing_extras build_venue_pages build_venue_links build_menus build_prices build_components build_ingredients build_dashboard build_quarterly build_playbook
build_alert build_og build_evidence build_reports build_generator build_dish_layers build_home build_digest build_hubs build_info build_investor build_next build_nav
build_gate'''.split()
CHECKS = ['check_data', 'check_consistency']


def main():
    if '--list' in sys.argv:
        print('\n'.join(ORDER + CHECKS)); return 0
    for n in ORDER + CHECKS:
        t = time.time()
        p = subprocess.run([sys.executable, f'tools/{n}.py'], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        out = p.stdout.strip().splitlines()
        print(f'{n}: {"ok" if not p.returncode else "FAILED"} ({time.time() - t:.0f}s) {out[-1][:140] if out else ""}', flush=True)
        if p.returncode or (n == 'build_info' and 'not found' in p.stdout.lower()):
            print('\n'.join(out[-25:])); print(f'\nSTOPPED at {n}. Do not publish.'); return 1
    print('\nAll built and checked.'); return 0


if __name__ == '__main__':
    sys.exit(main())
