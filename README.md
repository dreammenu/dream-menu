# Dream Menu website

The files for www.dream-menu.com. Vercel deploys this repository: anything merged to `main` goes live.

- Public pages and the venue map sit at the top level.
- The partner area, report sections and partner data are protected by `middleware.js`, which checks the `DM_PASSWORD` environment variable set in Vercel. The password is not stored here.
- `dm-data.js`, `dm-cat.js` and `dm-labels.js` hold the venue data, the refined dish categories and the plain labels with parent groups.
- `partner-data.js` holds the partner briefing data; `partner/render.js` draws the briefing, insights and one-pager from it, and `partner/downloads.js` builds the CSV downloads in the browser.

## Navigation

The header menus (including the "I'm a..." audience menu), the footer links, search and the Explore page all come from one list in `tools/build_nav.py`. To add or rename a page or section, edit that list and run `python3 tools/build_nav.py` from the repository root. `nav.js` makes the menus work; `nav-data.js` is generated, so don't edit it by hand. The `tools/` folder is not deployed.

## Analysis pages and data freshness

- `/analysis` (public) and `/intelligence` (partner, locked) are built from the site's own data files. After a data refresh run, from the repository root:
  `python3 tools/build_intel.py && python3 tools/build_trends.py && python3 tools/build_benchmarks.py && python3 tools/build_drinks.py && python3 tools/build_partner.py && python3 tools/build_pages.py && python3 tools/build_evidence.py && python3 tools/build_nav.py && python3 tools/build_gate.py`
  `build_intel.py` writes `analysis-data.js` (headline analysis only, nothing about quarterly movement) and `partner/intel-data.js` (behind sign-in). The charts are drawn by `analysis.js` and `partner/intel.js` using the small chart toolkit in `dmviz.js` / `dmviz.css`; every chart has a table view, a CSV download and a link.
- `dm-fresh.js` loads on every page. It adds a "Data to ... · Updated ..." line under each visual or block of figures, a "Last updated" chip under the page title and a data status panel in the footer. When a dataset is refreshed, change its dates in the `SETS` list at the top of that file.

## Case studies

`/case-studies` is the Dream Menu Insight Series (locked behind the partner sign-in since 29 October 2026): a library page and fifteen reports, built by `tools/build_case_studies.py` with the chart kit in `tools/cs_kit.py` and the styles and behaviour in `case.css` and `case.js` (shell copied from `restaurant-mot.html`). No. 01 is Gordon's night-out briefing set as a page; Nos. 02 to 11 are provisional samples whose figures are read from the live data files (`partner-data.js`, `analysis-data.js`, `dm-data.js`, `awards.js`, `tools/data/static-counts.json`, `tools/data/look-ahead-2026-scores.json`), so rerun the script after each data refresh, then `tools/build_nav.py`. Nos. 12 to 15 are trend and forecast reports: their projections come from `project()` in `cs_kit.py` (a recency-weighted, damped trend with a widening planning range), and No. 15 also reads hand-coded "more of" answers from `tools/data/positive-trends-2026.json`, which needs updating by hand as new answers arrive. Chart colours (indigo, amber, teal) were checked with the dataviz palette validator in light and dark mode.

## Awards between full rebuilds

`tools/update_awards.py` applies a small JSON of new award editions to `awards.js` (new ranked lists for places already on the map, swapped records, new places) and recomputes counts and tiers; `refresh_static.py` then carries the counts into the pages. Awards from other lists (AA Rosettes, National Restaurant Awards, bar and steak lists, Scottish trade awards) live in `tools/data/other-awards.json`; the hand-checked venue links are in `other-awards-links.json` (with a list of rejected look-alikes), and `build_other_awards.py` writes `other-awards.js`. See `tools/data/awards-update-2026-10-29.json`.

## Adding new interviews between full rebuilds

The full build pipeline (sheet export, machine coding, venue matching) is not in this repository. To fold a small batch of new interviews into the live data:

1. Code the batch by hand into a JSON file in `tools/data/` (see `new-interviews-2026-10-28.json`: one row per interview with the refined dish category for each course, the debate answers, and any guilty pleasure or "bin it" answer that matches a published label). List the venues they name in a second file (see `new-venues-2026-10-28.json`): existing venue ids where the venue is already on the map, and new venues with an address or the place the guest named.
2. From the repository root:
   `python3 tools/add_interviews.py tools/data/<interviews>.json`
   `python3 tools/add_venues.py tools/data/<venues>.json tools/data/<interviews>.json <path to ukpostcodes.csv>`
   `python3 tools/build_weights.py && python3 tools/refresh_static.py && python3 tools/build_other_awards.py && python3 tools/build_intel.py && python3 tools/build_trends.py && python3 tools/build_benchmarks.py && python3 tools/build_drinks.py && python3 tools/build_partner.py && python3 tools/build_pages.py && python3 tools/build_case_studies.py && python3 tools/build_press.py && python3 tools/build_briefing_extras.py && python3 tools/build_venue_pages.py && python3 tools/build_menus.py && python3 tools/build_quarterly.py && python3 tools/build_playbook.py && python3 tools/build_alert.py && python3 tools/build_og.py && python3 tools/build_evidence.py && python3 tools/build_nav.py && python3 tools/build_gate.py`
   Since 17 November 2026, run `python3 tools/clean_venues.py` straight after `add_venues.py` (it folds any listed duplicate venues and tidies names; harmless when there is nothing to do), and `python3 tools/build_map_awards.py` after any change to `awards.js`.
   Run each step once per batch: the first two add to the existing counts. `add_venues.py` needs the dwyl UK postcode file (github.com/dwyl/uk-postcodes-latitude-longitude-complete-csv) to place exact UK addresses.

   **Since 16 December 2026 use one command instead of the long line above.** After `add_interviews.py`, `add_venues.py` and `clean_venues.py`:
   `python3 tools/make_generator_rows.py --add <new sheet rows>.json` then `python3 tools/refresh_all.py`
   `refresh_all.py` holds the only current build order (`--list` prints it), includes the home page and the insights generator, stops at the first failure and ends with `check_data.py` and `check_consistency.py`. Each new answer that names a place also needs a record in `venue-ledger.json` or `gem-ledger.json`, or `check_data.py` fails. Allow about 6 minutes, so run it in the background.

`build_weights.py` (run first) rebuilds every food trend figure from `tools/data/respondent-rows.json` (one coded row per interview, no names), weighted to the whole-survey mix of respondent groups; unweighted figures are kept as `share_u`, `early_u`, `move_u`, `p_u`, `sig_u`, and `ss` holds the same-season check (September to December, both years). `add_interviews.py` appends each batch to the respondent rows. `add_interviews.py` recovers each quarter's counts exactly from the published shares, adds the new answers, and reruns the two-proportion test, so movers and clear flags stay correct. `refresh_static.py` rewrites every figure that is written into the static pages (home, insights, for business, how it works, partner pages, footer dates and `dm-fresh.js`); the 2026 report pages keep their edition figures on purpose. Counts that the data files do not hold (debates, home course cards) live in `tools/data/static-counts.json`.

## Added 30 October 2026

- **Home market tabs** are Glasgow, Edinburgh, Rest of Scotland and Beyond Scotland (built in `refresh_static.py` from each venue's dishes in `dm-cat.js`), so no tab repeats Glasgow. Each dish shows its share and an index chip (×1.5 = named 1.5 times as often as across all markets) where it is named at least 5 times (8 in a thin market) at three or more venues.
- **Place labels**: venues the geocoder labelled "Seafield" are relabelled Leith (EH6) or Portobello (EH15) on every refresh.
- **Water debate**: "Scottish tap water" answers count as Tap.
- **For business**: the evidence cards and the Work with us section (email, enquiry form that opens the visitor's own mail app, free sample) are generated by `refresh_static.py` between `<!--fb-cards-->` and `<!--fb-contact-->` markers.
- **Free sample report**: `/case-studies/guests-and-critics` is public (`PUBLIC` in `middleware.js`, `FREE` in `build_case_studies.py`, `PUBLIC` in `build_nav.py`, robots and sitemap). Every other report stays locked.
- **Sign-in preview**: `/login?next=...` shows what the locked page holds, from `nav-data.js` and `case-previews.js` (report titles, questions and chapter names only, no figures).
- **Press kit**: `/press`, built by `tools/build_press.py` from the live data.
- **Partner briefing**: `tools/build_briefing_extras.py` writes `partner/briefing-extra.js` (locked) for three new sections: what changed since the last briefing (against the newest snapshot in `tools/data/briefing-snapshots/`; it saves a new one each run), the trend scorecard (score out of 10) and By Dunns range (indicative grouping, to be matched to Dunns' own category list). `/intelligence` now shows scores out of 10.

## Added 30 October 2026, later: UK-wide

- **Positioning**: the site is UK-wide. The home page has a Coverage section (venue mentions by nation, each marked Deep or Early signal: deep = 30+ guests and 300+ venue mentions) and five market tabs: Glasgow, Edinburgh, Rest of Scotland, Rest of UK, Outside the UK.
- **Venue pages** `/venue/<slug>` (every venue named at least twice) and **dish pages** `/trends/<slug>` plus the `/trends` index: `tools/build_venue_pages.py`. Quotes appear on a venue page only if they name the venue. The same script writes `badge.svg`, the `/badge` page and `rank-data.js` (the slim data file `/rankings` now loads), and updates the sitemap. It also writes `partner/dish-moves.js` (quarterly shares, clear-move test, 95% range and trend score per dish; behind sign-in), which `/dish-move.js` uses to fill the "Is it rising?" card on each dish page for signed-in partners.
- **State of the Menu** `/quarterly` (and `quarterly/<yyyy-qn>.html`) is a consultancy-style quarterly market report since 6 Dec 2026: `tools/build_quarterly.py` prepares the data and `tools/quarterly_report.py` writes the report in the Insight Series layout (case.css, cs_kit exhibits): executive summary, the evidence, the shape of demand (dishes that cover half of answers against dishes on the average list), the dream menu course by course with menu presence, what is moving (partner exhibits only; public text names only soup and cocktails), demand against supply (menu audit scatter, gaps, prices), ownership, trade against guests and cities, drinks, the operator view (Look Ahead survey), recommendations with an impact and effort matrix, watch list and method. Exhibit titles never name a riser or faller, because the open copy keeps captions.
- **Rep sheet command centre** `/partner/accounts` (6 Dec 2026): `partner/rep.js` and `partner/rep.css` draw range cards, filters (range, market, tier, ours, search), SVG maps of Glasgow and Edinburgh, the opportunity matrix (top 20 accounts by range), account cards or a table, and an account drawer (`?v=<slug>` opens one) with demand by range, the play, talk track and guest quotes. `build_accounts.py` adds score, tier, coordinates, cuisine and venue-naming quotes to each row; `build_playbook.py` writes `partner/play-data.js`. Across the site: nav items b7 and b8 (locked), the partner briefing panel (`tools/rep_teaser.py` hub_panel), a locked public teaser with counts only on /for-business, /quarterly and /analysis/openings (teaser), and partner-only cards on venue and dish pages (`rep-card.js`, which reads `/partner/sell-data.js` and shows nothing without sign-in).
- **Account playbook** `/partner/playbook` (partner only, noindex): `tools/build_playbook.py`, run after build_accounts.py. Tiers the rep sheet (A top 25, B next 50, C the rest), six sales plays with target venues, talk tracks and cost watch, the dessert gap list from the menu audit, new openings, accounts to protect, recommendations by Dunns team, objection handling, a 90-day plan and measures.
- The opt-in **guest menus** page `/menus` (built only once `tools/data/guest-menus.json` has entries) and the **email sign-up** boxes (`<!--signup-->` markers): `tools/build_quarterly.py`. Set the Google Form in `tools/data/signup.json`; until then the box opens an email.
- **Take part** embeds the Dream Menu Google Form.
- **Partner alert**: `tools/build_alert.py` writes `tools/data/alerts/<date>.txt/.html`; Claude drafts it in Gmail for Gordon to send.
- **Testimonials** on /for-business come from `tools/data/testimonials.json` (hidden while empty; real quotes with permission only).
- Structured data: Organization and WebSite on the home page, Dataset on how-it-works, Restaurant on venue pages, Article on dish pages.

## Added 18 December 2026: the experience layer (v130)

One look and one set of behaviours across every page, added without rebuilding the pages' content. Nothing in it reads or changes a figure.

- **Files**: `dm-next.css` and `dm-next.js`, loaded last in `<head>` on every page. `tools/build_nav.py` stamps them (`NEXT_TAGS`); bump `NEXT_V` there when either file changes, so returning visitors get both new files together. `tools/build_gate.py` then carries the stamp into the `/open/` copies.
- **Page to page**: a short cross-fade between pages with the header held still (CSS view transitions), and links fetched a moment before they are opened (speculation rules; never `/login`, `/logout` or `/partner/`). Browsers without these simply change page as before.
- **Mastheads**: every page opens on the same navy band as the home page, the analysis and the reports (`.pg-hero`, `main>.hero`, `.navyband`, `.iv-hero`). It works by resetting the colour tokens inside the band, so tiles, links, sketches and masked figures follow. It is wrapped in `@media screen`: print and Save as PDF keep the white version.
- **The home atlas**: the hero draws every venue guests have named in Britain and Ireland as points of light, names the larger cities, shows a venue's name under the pointer and opens it on the map on a click. Data comes from `nx-atlas.js`, written by `tools/build_next.py` from `dm-data.js` (now in `refresh_all.py`, before `build_nav`). It shows only what the public map shows: a name and link only where the pin is an exact address, and no counts, shares or ranks. Approximate pins are scattered a few pixels around their town so a city reads as a cluster.
- **Bars** draw from the left when they come into view (`.hb-t>i`, `.bt>i`, `.hv-t>i`, `.t>i`). A bar already on screen draws at once; print and reduced-motion settings show them complete.
- **Dish names** on the home page's menu card and course cards open that dish's page (matched by name against the dish list in `nav-data.js`).
- **Motion** is off for anyone whose device asks for reduced motion.

Fixed in the same release:
- `/trends/soup` was sent to `/trends` by an old redirect in `vercel.json`, so the soup page (linked from the home page's first finding and 15 other pages) could not be opened. The redirect is removed.
- Signed-out city pages hid the city's line sketch as if it were a chart, and showed an oversized padlock in its place. `build_gate.py` now leaves `figure.ct-sky` alone: it is a drawing, with no figures.
- Signed-out `/rankings` raised a script error because the ranking data is not sent; the script now stops quietly.

## Added 18 December 2026, late: "From the venue" on venue pages (v134, stamp `20261218f`)

Gordon: "include a link to venue websites and unpack a description from their site for each venue's page, link menus and anything else which can be provided and attached per venue".

- `tools/build_venue_links.py` (in `refresh_all.py` straight after `build_venue_pages`) puts a "From the venue" block under the masthead of each venue page: a Website button, a Menu button, and where known a description, Book a table, Instagram and extra links (dessert or drinks menu).
- **Website and menu** come from `tools/data/menu-audit.json`, the menus already read for `/analysis/menus`: 194 venue pages get the menu link and 187 the website (a menu held on a file store gives no website link). The block says when the menu was read.
- **Description, booking, Instagram** come from `tools/data/venue-about.json`, read from the venue's own website and written in our words, never copied, with the date read. 39 venues so far (33 live since 18 Dec; six more on the v135 branch). Reading moved from the cloud browser to page fetches and domain-limited searches. A page fetch often needs Gordon's approval on screen and blocks every other fetch while it waits (one wait ran 13 minutes), and a domain-limited search costs about as much as a browser read, so the remaining 155 venues with a menu on file are best done with Gordon present to approve the prompts. Chains link to their own city page where one exists. Left alone because the site showed a bot check or refused the browser: Noto, Five March, Santa Lucia, Grosso, El Jefe's. The working list, ranked by guest mentions, is rebuilt from menu-audit.json minus venue-about.json.
- Every outside link opens in a new tab with `rel="noopener nofollow"`.
- **To add a venue:** read its site, add an entry keyed by venue id to `venue-about.json` (`about`, `book`, `instagram`, `more`, `checked`), run `python3 tools/build_venue_links.py`. A venue with no menu on file can carry `site` there too.
- Reading sites: the plain page fetch asks Gordon to approve each address, so the cloud browser was used. Seen on the first twelve: one site timed out (Sugo Pasta), two put up a bot check (Noto, Five March) and were left alone. A full homepage read can run to several thousand words, so about five sites fit in one browser call.

## Added 18 December 2026, night: infographic blocks, swipe decks and motion on every phone (v133)

Gordon: "more impressive page elements and transitions as the user scrolls", "heatmaps, charts, graphs more visually striking", "I prefer infographic style visuals to long text and paragraph sections", and "update all the data". Everything below is in `dm-next.css` and `dm-next.js` (stamp `20261218d`) unless it names another file. It changes how things are shown, never a figure.

- **Scroll motion that works on every phone.** v131 tied motion to the scroll with CSS that older iPhones do not have. `reveal()` now uses IntersectionObserver: a block below the first screen is marked `nx-pre`, then `nx-in` as it comes into view; groups of cards arrive one after another. Rules that keep it safe: nothing above the fold is touched, a block with no height is never hidden (it would never report in; the v130 bar lesson), sticky and fixed blocks are skipped, focus inside a waiting block shows it, print and reduced motion skip it all. Numbers in fact tiles count up once (`countUp()`), then show exactly the text that was written; masked figures are left alone.
- **Swipe decks (phones, 760px and under).** `deck()` turns a row of cards into a sideways deck with a place marker: the home findings, the four steps, the quotes; on city and area guides the case studies, lists of findings (`.nx-points`), guest quotes and the stacked reference tables. Desktop keeps its grids.
- **Tabs (phones).** `tabset()` shows one block at a time: the five courses, and the two ways in.
- **Less to read.** `tuck()` puts the long paragraph of each home finding behind "The detail behind this" (all widths), so the chart and the action lead. `fold()` shows the first lines of long paragraphs on chart pages (home, analysis, dish, city, area, venue, quarterly) with "Read more". The playbook note under a chart shows two lines until tapped. Print opens everything.
- **Heat maps.** New scale through the `--v-d*` and `--v-r*` variables (rose for a smaller share, navy at par, blue then gold for a bigger share), rounded cells, a glow on the strongest, and cells that arrive as a wave each time the chart is drawn (`heat()` sets the order). The legend follows the same variables.
- **Straight to the right part of a page (Gordon, same evening: "users shouldn't have to scroll to find them").** `jump()` turns the label of the site's own "On this page" strip (built by `nav.js`) into a gold button showing how many parts the page has. It opens the full list of the page, built from every heading and chart title: numbered, with where you are marked, and a "Find a section" box past eight entries. On phones it rises as a sheet; on wider screens it drops down from the button. Pages without the strip (rankings, cities, State of the Menu, case studies, partner tools) are unchanged.
- **Corrected 18 December, 20:00 (stamp `20261218e`).** v133 first shipped that list behind a floating "Jump to" pill, plus a rail of dots on wide screens. Gordon: "the index and navigation looks off". They doubled the existing strip, covered content at the bottom of the screen and crowded the "Insights & actions" button on reports. Both were removed; the one button in the strip replaced them. Lesson: before adding a navigation control, list the sticky and fixed bars a page already has.
- **Fixed with it:** the ticks beside links on the site index and other tick lists were navy on the night background, so they had shown as empty circles since v131; they are gold in the night theme now. Gold figures on the private overview and on finding cards were too faint in the light theme; they are navy there.
- **Long lists of text.** `tame()` shows the first 8 rows (10 for bars) of any list of 14 or more that runs over about 520px, with "Show all N"; lists of 24 or more also get a "Find in these N" box that filters as you type. Print shows everything.
- **Home on a phone** went from 16,500px tall to 10,060px; the Glasgow guide from 15,880px to 12,770px, and every section of both is now one tap away.
- **Private overview for investors:** `tools/build_investor.py` writes `/investor-brief-2026` (in `refresh_all.py` before `build_next`). Shared by link only: `noindex,nofollow`, listed in `NOT_PAGES` in `build_nav.py` so it stays out of the menus, search, site index and sitemap. It shows the scale of the data (counts read live from `dm-data.js` and `partner-data.js`) and the audience; the reach line ("Nearly 8,000 followers across platforms") is a constant Gordon gave on 18 Dec 2026. It names no partner and no price and carries no finding. It is not behind the partner sign-in (middleware.js was not changed), so it must never hold a finding.
- **Fixed:** the footer's "Data to ..." date was stale on about 1,040 pages built from `tools/data/page-shell.html` (venues, cities, areas, dishes showed 6 December). `refresh_static.py` now updates the shell and `build_nav.py` copies the home page's date onto every page it stamps.
- **Removed:** three orphaned signed-out copies (`open/city/modena-italy`, `bangkok-thailand`, `orlando-united-states`) whose pages no longer exist.
- **Data refresh, same day:** interviews 1372 to 1377 (sheet rows 1313 to 1318, 12 to 17 December), 13 new venues, 28 venue mentions; Cuba added to `CC` in `add_venues.py`. Batch files `tools/data/new-interviews-2026-12-18.json` and `new-venues-2026-12-18.json`. Rows 1314 to 1318 were coded by hand before the Monday categorising task ran.
- **Checked:** `sweep.py` (88 pages at 390px and 1360px signed in, 390px signed out), a below-the-fold block arriving after a scroll, decks and tabs by touch, print, light theme. Not checked on a real phone, Safari or Firefox.

## Added 18 December 2026, evening: names on the maps and charts that read at a glance (v132)

Built for phones first; desktop keeps the same designs with more room.

- **Names on the local maps.** Venue pages number the eight nearest named places on the map (numbers fan out where neighbours share a street) and list them beside it with their distance, each a link. City and neighbourhood pages label up to ten places. On a touch screen a tap names a light and a second tap opens it. `nx-atlas.js` now also says which venues have a page of their own.
- **Ranked bars** (`.pg-bars`, the home course cards, the demand chart's `.dx-row`): the name and its figure on one line, a full-width bar beneath, the leader in gold. In `dm-next.css`.
- **Dials** on percentage tiles (`.pg-facts`): a ring filled to the percentage. Masked figures get none.
- **Course mix** on venue pages: "For which course" gains one bar split by course, and each row takes its course's colour. Only drawn when the rows add up to the whole.
- **The quarter-by-quarter chart on dish pages** (`dish-move.js`, `spark()`): a scale, the quarters named, every point labelled with its share, the newest in gold, a soft fill and the trend line.
- **Fixed:** v131's night theme had flattened the three colours of the small charts on the home findings (earlier figure, the finding, outside source). They are distinct again: grey-blue, gold, striped.

## Added 18 December 2026, later: the night theme, local maps and motion (v131)

- **Night theme, shown first.** A small script stamped in `<head>` by `tools/build_nav.py` (`THEME_TAG`) sets `data-theme="dark"` unless the visitor has chosen light; their choice is kept in their browser as `dm-theme`. The header carries the switch (sun or moon); on phones it sits in the footer as words. The night palette is the `:root[data-theme="dark"]` block in `dm-next.css`, which also restyles the blocks that were black on white (table headers, fact tiles, buttons, cards, form fields). Printing and Save as PDF switch to the light version and back.
- **Local maps.** Venue pages show the other places guests named nearby, with the venue at the centre; city and neighbourhood pages show where their places are, with the most-named ones labelled. Hover names a place, a click opens its page or the map. `nx-atlas.js` now holds every named venue worldwide (`tools/build_next.py`). Only venues with an exact address are drawn in these close views, and no counts are shown.
- **Motion.** Chart lines, the city sketches and the small drawings draw themselves as they come into view; blocks rise into place as the page scrolls (movement only, nothing is hidden, so a page captured whole is complete); cards catch the light of the pointer at night; mastheads drift slightly slower than the page. All of it is off for reduced-motion visitors.
- **Fixed:** bars below the first screen did not draw in v130 (the page watched a bar squeezed to zero width, which the browser never reports as arriving). It now watches the bar's track. This fix went live on its own on 18 December (commit 024f17b).

## Added 11 November 2026: shares, not volumes

Markets have very different numbers of answers (Glasgow holds most venue mentions), so comparisons between places are shown as percentages, not counts: the home market tabs (dish chips "vs x%" and "Most-named venues" as a share of that market's mentions), the /analysis city chart (cells show the share of the market's mentions, coloured against the share everywhere), dish pages ("By market": share here vs all markets) and the press kit facts. Raw counts stay in tooltips and CSV downloads. Keep new comparisons in the same form.

## Added 11 November 2026: the menu over time

`tools/build_trends.py` (run after `build_intel.py`, before `build_pages.py`) writes `trend-public.js` (course level only) and `partner/trend-data.js` (behind sign-in); `trend-charts.js` draws both. Public /analysis gains sections D to F (how much each course changed against chance, whether guests converge on favourites, life-cycle mix and steady staples). Partner /intelligence gains sections 9 to 13 (written findings, churn and where the share went, life-cycle board and then-vs-now, menu shape by quarter, projections for clear movers, staples). Food courses only, as the drink questions changed on 23 August 2026. Chance baselines use a fixed random seed, so reruns give the same numbers. Palette slots 4 and 5 (`--v-s4`, `--v-s5`) were added to `dmviz.css` and validated in light and dark.

## Added 11 November 2026, later: one analysis page and outside benchmarks

- **One page.** `/analysis` now holds every analysis. Chapters 1 to 8 are open to all; chapters 9 to 16 (momentum, confidence ranges, trend wall, dish heat, projections, segments, opportunity score, operator pulse) show a short preview until partner sign-in, then draw in place. Partner data still comes only from `/partner/*.js`, which `middleware.js` refuses without the sign-in cookie, so nothing partner-only reaches a signed-out browser. `/intelligence` redirects to `/analysis` (vercel.json) and `intelligence.html` is a redirect stub. The page is written by `tools/build_pages.py`; the method text is `tools/data/analysis-method.html`.
- **How we compare** (chapter 8): `tools/build_benchmarks.py` keeps each outside figure with its publisher, date, link and what it measures, reads the matching Dream Menu figure live, and writes `bench-public.js` (comparisons using figures already public) and `partner/bench-data.js` (all, including dish and drink movement). Verdicts are agrees, challenges or context. Outside figures are never merged into Dream Menu data. Refresh the outside figures by editing the BENCH entries when a new edition is published (YouGov, Food Standards Scotland, NIQ Hospitality Market Monitor and Business Confidence Survey, ONS CPI, Tastewise, Lumina, Diageo and AG Barr results).

## Added 11 November 2026, afternoon: simpler navigation, drinks restart, who answers

- **Navigation.** Five short header menus (Trends, Places, Analysis & reports, For venues, Partners) listing 17 pages in all, with no sub-lists; the "I'm a..." menu left the header (the home page "Where do you want to start?" band and /explore still do that job). Groups, placement and the menu list are GROUPS, PLACE and MENU in `tools/build_nav.py`. Every other page stays on /explore, in the footer and in search.
- **Drinks, restarted** (analysis chapter 8): `tools/build_drinks.py` builds `drinks-new.js` from the soft and alcoholic drink questions asked since 23 Aug 2026 (`tools/data/drinks-new-series.json` plus later `new-interviews-*.json` batches). Baseline shares with 95% ranges; movement is tested once two quarters each hold 100 answers.
- **Who answers** panel in the analysis method section (respondent groups, UK mentions by nation), written by `build_pages.py`.
- The analysis now has 17 chapters: 1 to 9 open, 10 to 17 for partners.

## Added 12 November 2026: partner area and Work with us

- `/partner` is written by `tools/build_partner.py` (run after `build_intel.py`): this quarter's clear movers, top opportunity scores and operator mood from the data; tools sorted by job (sales, buying and range, marketing, strategy); the partnership term as a timeline worked out from today's date; data downloads; terms and sponsorship folded away. The table markup is kept so `partner/downloads.js` still binds to it. `refresh_static.py` no longer edits partner.html.
- The same script writes the "Ways to work with us" block on `/for-business`: one route each for suppliers and brands, investors and consultants, venues, and press.
- Header menu "Partners" is now "Work with us" (Ways to work with us, Press kit, Partner area). The footer mirrors the header menus; the full page list stays on /explore.

## 12 November 2026: home page and direct recommendations

* `tools/build_home.py` (run after refresh_static, build_trends, build_drinks and build_benchmarks; before build_nav) writes the home "This quarter" band: three findings from Dream Menu data with a "What to do" line each, plus one outside check kept visibly separate. It also fixes the home section order (hero, numbers, this quarter, start here, courses, places, debates, comfort and fatigue, map, coverage, partners, sign-up) and carries the source note.
* Guilty pleasures and Bin it now show shares of all interviews, not counts. Benchmark texts for matcha, Dubai chocolate and loaded food are shares too.
* Every analysis chapter has a "Use it to" line saying what decision it supports (`DO` in build_pages.py; chapter 5's line follows the data).
* Header groups renamed: Food trends, Where to eat, Analysis & reports, For venues, Work with us.

## 12 November 2026: "How to read this" notes on every chart

* Each chart has a small, closed-by-default "How to read this" note under its title: what it shows, how to read it, one caution. One shared component (`.vinfo` in brand.css).
* Where the notes live: analysis charts in `INFO` in dmviz.js (keyed by card id; a new card without an entry simply shows no note); case-study exhibits in `KIND_INFO` in tools/cs_kit.py (picked by chart type, override with `info=`); the Who answers panels in build_pages.py; the dish page partner chart in dish-move.js; the map place panel in map.html; everything else (home, insights, briefing, operator pulse, one-pager, venue pages) in `RULES` in tools/build_info.py.
* Run tools/build_info.py after build_home.py and before build_nav.py. refresh_static.py strips the notes from the files it edits so its patterns still match; build_info.py puts them back.

## 12 November 2026: the analysis as a story, editorial charts, wayfinding, partner passwords

* /analysis is now seven parts in order: the short version, what guests want, what is changing, where it differs, the reality check, what to do (four readers), the partner briefing, then folded reference charts. Section order and wording live in tools/build_pages.py (PARTS, DO, _ROLES, the chap() calls). Old anchors still work.
* Charts kept in the main flow carry a finding as the headline (`claim:` on each V.card call), what is measured beneath, and reading notes folded away. Charts moved to Reference: top-five share, mentions concentration, life-cycle board, then-and-now, trend wall, dish heat, course mix. A page can place any chart with `<div data-card="chart-id">`.
* One chart style everywhere (rule and gold tab above, source and tools at the foot): the "editorial" block in dmviz.css and "editorial-ex" in case.css.
* nav.js adds, on every page: a header that hides on the way down and returns on the way up, an "On this page" bar that follows the reader and marks the current section, breadcrumbs taken from the menu, one next step above the footer, and a back-to-top button. Styles: "wayfind" block in brand.css.
* Individual partner passwords: `python3 tools/partner_passwords.py add "Name"` prints a new password once; `revoke "Name"` stops it; `list` shows who has one. Only slow hashes are stored (tools/data/partner-keys.json and the marked block in middleware.js). The main password (DM_PASSWORD in Vercel) is untouched and keeps working. Commit and push after any change.

## 13 November 2026: city guides

* tools/build_venue_pages.py now also writes /cities and one /city/<name> page for every city where guests have named at least 5 venues (15 today). Cities with 30 or more guests get the full guide (dream menu by course, most named, hidden gems, what the city names more than elsewhere, award holders, quotes); smaller ones are marked "Early signal". All figures are shares of the city's own mentions. Pages are added to sitemap.xml and the Where to eat menu.

## 13 November 2026: tools, neighbourhoods, digest, partner visits, faster map

* /menu-check and /my-dream-menu: written by tools/build_venue_pages.py, driven by tools.js and pick-data.js (public shares, staples and the city index only). Choices live in the page link, nothing is stored. Signed-in partners also see clear movement on food courses in the menu check.
* /area/<city>-<area>: neighbourhood guides for Glasgow and Edinburgh. Areas are groups of postcode districts (`AREAS` in build_venue_pages.py); only venues with a confirmed address count, and an area needs 8 venues to get a page.
* tools/build_digest.py (after build_home.py) writes the public email digest to tools/data/digest/. The weekly task drafts it in Gmail with no recipients.
* Partner visits: sign-in sets a plain `dm_who` label cookie (main, partner-02, ...), and nav.js sends one extra page view to Vercel Web Analytics under /_partner/<label>/<page> on partner pages. The weekly task reads those counts. `partner_passwords.py list` rewrites the middleware block.
* map.html loads awards.js after the map is usable (awInit / setFoot / the loader at the end of the boot block).
* The home page has a "Try it yourself" band (tools/build_home.py, section id "try").

## 13 November 2026 (later): analysis rebuilt around five questions; site trimmed

* /analysis answers five questions in order (what do guests want, what is changing, where does it differ, can we trust it, what should I do), then a four-section partner briefing and folded reference charts. 12 sections, down from 15; about a quarter shorter.
* New exhibits, modelled on trade practice: a demand mix per course (public; mix-public.js) in the manner of menu-tracker course analysis, and a category scorecard for buyers (partners; partner/category-data.js) that gives every food group a call: Grow, Defend, Trim, Core or Niche. Both are written by tools/build_pages.py (`MIX`, `CATS`, `_call`) and drawn in trend-charts.js (`demandMix`, `scorecard`). The life-cycle section is framed the way menu analysts frame adoption: emerging, growing, established, fading.
* Benchmarks show the agree / challenge / context board; the 18 detail cards are folded under "Every comparison, with sources".
* Retired or trimmed: /insights now redirects to /analysis (the file stays as the page template for build_pages.py); the home page lost the audience band, the coverage tiles and the map teaser (tools/build_home.py pops them); "From the kitchen" left the header menu (still on /explore and in search).
* Vercel Web Analytics is NOT enabled on the project (checked 13 Nov). Until it is switched on in the Vercel dashboard, the per-partner visit counts cannot be collected.

## 13 November 2026: one card style site-wide; menu audit pipeline

* brand.css "house" block gives every card and tile on the site the same look as the charts (rule and gold tab, no boxes). Venue pages link to their city guide.
* Menu audit: tools/data/menu-audit.json (venues' own published menus, each dish mapped to a tracked dish label and a food group) feeds tools/build_menu_audit.py, which build_venue_pages.py runs last. It writes menu-audit-public.js; the analysis page then shows "what guests ask for against what venues list" (Gap, Table stakes, Over-supplied, Niche) and median prices by course under "What do guests want?". Nothing shows until at least 10 venues are audited. The format is documented at the top of the script.

## 13 November 2026 (evening): first menu audit

* tools/data/menu-audit.json holds the published menus of 45 of the most-named UK venues, read on 13 November 2026 from each venue's own site or PDF (dish names and prices only). tools/data/menu-audit-notes.md lists the 104 venues tried and skipped, with reasons, and the mapping decisions. Most skips are menus published only as images, venues with no site of their own, or PDFs the fetch tool could not follow; the last few were not attempted because the search allowance ran out, and are the first to retry.
* tools/build_menu_audit.py changed after the first run: each share is now of the menus that print that course (15 of the 45 menus print no desserts); a Gap needs demand in the top quarter of its course, not just above the median (the first rule called 20 of 56 dishes gaps); a guest who says "steak" counts as served by any steak; "Other pasta" is marked Not comparable. The thresholds are named constants at the top of the script.
* The audit feeds the wording of section 2 on /analysis, one line for each reader under "What should I do?" (build_pages.py, the `AU_` strings) and the second home card, which replaced the staples card (build_home.py; it falls back to staples if there is no audit). On a phone the audit table drops the course and price columns (dmviz.css).

## 13 November 2026 (afternoon): leaner structure, analysis and reports separated

* **Header: five items.** Analysis and Reports are plain links; Where to eat (map, city guides, rankings), For venues (Check my menu, toolkit, Restaurant MOT) and Work with us (ways to work with us, press kit, partner area) have three entries each. Set in `HMENU` in tools/build_nav.py. Food trends (the home page) is reached from the logo; it and About sit in the footer. Dish trends now sits under Analysis.
* **Analysis = live data, Reports = dated publications.** `/reports` (tools/build_reports.py, run after build_case_studies.py and build_quarterly.py, before build_nav.py) lists the 2026 report and its chapters, State of the Menu editions and the Insight Series, each with its data date read from the pages.
* **/analysis is public-only for signed-out readers.** The partner briefing (scorecard, what to back, how sure, who buys, partner reference) sits in `.iv-pzone`, hidden until partner data loads; signed-out readers see one line with a sign-in link instead of five locked previews. The three public supporting charts moved into the Method section.
* **Home page: eight sections.** The market tabs left the home page (the city guides and the analysis carry that view). refresh_static.py treats those patterns as optional (`OPTIONAL`).
* Breadcrumbs come from the page list for pages not in the header (nav.js).

## 13 November 2026 (later): the partner area is the analysis

* There is no separate partner area. `/partner` redirects to `/analysis#partner` (partner.html is a stub written by build_partner.py). Sign-in sends partners to the analysis (middleware default and every "Partner sign-in" link).
* On `/analysis`, signed-out readers see the five questions, what to do and the method, then one line inviting partners to sign in. Signed-in partners see, on the same page: This quarter (clear movers, scores to back, operator mood), the category scorecard, what to back, how sure, who buys, data downloads, the partnership this term, terms, and the partner reference charts.
* `tools/build_partner.py` writes `partner/hub.js` (behind sign-in), which fills the `#p-hub-top` and `#p-hub-bottom` slots. Its source blocks (download table, terms, confidential line) are in `tools/data/partner-static.html`. "Pick the tool for the job" was dropped: the page itself is the toolbox.
* Header: Analysis, Reports, Where to eat, For venues, Work with us, plus a "Partner sign-in" link (hidden below 1100px wide; on phones it is in Work with us and the footer).

## 13 November 2026 (later still): no duplicates, and an interest filter

* **Retired, each now a redirect (vercel.json plus a stub page):** /explore (replaced by the interest filter on the home page), /awards (award winners are a layer on /map), /briefing (its two unique sections, "What changed since the last update" and "By Dunns range", now sit in the partner view of /analysis; the one-pager stays as the printable). Stubs are written by tools/build_partner.py; refresh_static.py and build_info.py no longer edit those pages.
* **Reports** no longer repeats the Insight Series list: it links to /case-studies (the library) and the free sample, and to the latest State of the Menu.
* **Interest filter** (`interest.js`, styles in brand.css): six interests (Food, Drinks, Growing sales, Cutting costs, Planning a menu or range, Places and locations), set in `INTERESTS` in tools/build_nav.py with their best pages in order and carried in nav-data.js. On the home page (section `pick`, after the numbers) it lists where to start; on /analysis (chips in the hero) it shows only the sections tagged for that interest (`SECI` in build_pages.py, written as `data-i`) and lists the related pages elsewhere. The choice is kept in the link (`?for=costs`) and in the browser.

## 13 November 2026 (evening): the filter reaches every page

* Every page and section in ITEMS carries at least one interest (`ITAGS` in tools/build_nav.py). A seventh interest, "Working with Dream Menu", covers partnerships, reports, press, how it works, take part and privacy.
* `build_nav.py` now refuses to run (`check_coverage`) if an item has no interest, or if a page on disk is not in ITEMS (sign-in, errors, internal tools and redirect stubs are listed in `NOT_PAGES`). Add new pages to ITEMS and ITAGS, or the build stops.
* The filter (interest.js) shows "Start here" (the hand-picked list in INTERESTS), then "Everything on <interest>" (all other tagged pages and sections, by site section, folded), and an "Every page" chip lists the whole site by section. The header drawer and the footer link to it ("Find what matters to you", "Find anything").
* Duplicate entries removed from the page list: a second "Partner briefing", a second "Every city's appetite", "Award winners on the map" and the "Work with us" sub-entry.

## 13 November 2026: "Can we trust it?" widened to 33 comparisons

* tools/build_benchmarks.py now holds 33 comparisons (21 public): new ones test Italian food (YouGov), sticky toffee pudding (YouGov), takeaway pizza (YouGov), zero-sugar cola (BSDA), margaritas and martinis (Bacardi Cocktail Trends), alcohol-free (Drinkaware), word of mouth (YouGov), small plates (OpenTable), Scottish scallops (Seafood Scotland), steak against chicken (AHDB/Worldpanel); for partners, fish mains (Seafish), beer and lager (HEINEKEN/CGA), lighter plates (Bidfood/CGA) and Scottish trading conditions (SLTA).
* Verdict labels: "Agrees", "Local insight" (stored as `differs`: the two disagree and the card explains the local reason) and "Context". Verdicts are set honestly per comparison; do not relabel a disagreement as agreement.

## 13 November 2026: benchmarks on every relevant page, one set of counts

* `tools/benchlib.py` reads bench-public.js and supplies the same wording and counts everywhere: a "How it compares" card on the dish pages it covers (`DISH` map), a line under This quarter on the home page, "Checked against outside research" on /press, and "Checked against the wider market" on /for-business (between `<!--fb-bench-->` markers, written by build_partner.py). Public comparisons only.
* On /analysis the counts in the "Can we trust it?" title and intro are `data-bn` spans that trend-charts.js rewrites from the comparisons the reader sees: 21 signed out, all of them for partners. Run order: build_benchmarks.py before build_partner, build_pages, build_home, build_press and build_venue_pages.
* Rank and share claims in benchmark text (number 2 dessert, number 3 cocktail, menus listing sticky toffee pudding, one guest in N picking alcohol-free) are computed from the data, not typed in.
* refresh_static.py no longer edits the retired awards entry in build_nav.py (that step would have stopped the Monday refresh).

## 13 November 2026: Gordon's Google Maps list on the map

* `tools/add_list_venues.py` reads the list as copied from Google Maps (`tools/data/gmaps/dream-menu-2025-26-list.txt`, 1,217 places) and `tools/data/gmaps/placements.py`, then calls add_venues.py. Result: 788 were already on the map, 30 are closed or gone (left off), 399 added: 300 placed from their name or list cluster, and 99 best guesses (Gordon: "place them anyway"; `GUESS` in placements.py, mostly Glasgow by default, labelled "Best guess ... to be confirmed" on the map). To place more, add a list number to PLACE (or SAME, for a venue already on the map under another name) and rerun.
* The list carries names only, so new pins are placed at neighbourhood or city level from the branch name or the list cluster, marked approximate, with a note. Five stated addresses are placed on their street.
* Totals now separate guests from the list: `meta.venues`, `pinned`, `countries` and `cities` count venues guests have named (1,695 venues, 30 countries, 122 cities); `meta.listed` (540) and `meta.on_map` / `on_map_pinned` (2,235 / 2,022) include list places. Before this, list-only places were counted as "venues named" (the old 1,935, 33 countries, 140 cities).
* On /map a list place says "On the Dream Menu list" instead of showing zero mentions.
* add_venues.py: new venues now create their city and country markets; runs with no interviews; more country codes.
* Site copy after the list import: city guides add "Also on Dream Menu's list" (list places in that city, not counted); /how-it-works explains list places (sentence kept current by refresh_static.py); the map intro and the Venue map entry mention the list; the partner venue extract counts every place on the map and says so. Venue pages use singular wording for one guest or one venue.

## Added 14 November 2026: seafood sub layers

Seafood sub layers come from one source, `tools/sublayers.py`, and appear the same way everywhere Seafood is shown as a food group:

- /analysis "What do guests want?": a ranking, not a breakdown. Seafood is listed dish by dish (scallops, prawns, oysters, white fish...) among the other food groups, top eight per course, with a note giving seafood's combined share. Built in `build_pages.py` (MIX courses) and drawn by `demandMix` in `trend-charts.js`.
- Partner category scorecard (/analysis chapter 6): each Seafood row (starter, main, side) has an "Inside" list.
- Partner "By Dunns range": the Fish and seafood cells name the leading sub layers.
- Partner course CSV download: one "sub layer" row per seafood dish and course.
- Seafood case study (`/case-studies/seafood`): full starter and main breakdowns.

Counts for dishes the site tracks come from `partner-data.js`, so they match the dish pages exactly; the rest come from `tools/data/seafood-sub-layers.json` (the Charting pivot of the Responses sheet). Any gap to the group total shows as "Other seafood". Sub layers link to a dish page where one exists. In the browser, `sublayers.js` reads `DM_MIX.sub` from `mix-public.js`. After a refresh, update the JSON from the pivot, then run `build_pages.py` and `build_case_studies.py`. To give another group sub layers, add its JSON to `FILES` in `tools/sublayers.py`.

## 16 November 2026: home page audit fixes

* **One base for course shares.** The hero card, the course cards (refresh_static.py) and the press kit now use shares of answers coded to a dish, the same base as /analysis and the home findings. Before, they divided by every answer, so tiramisu read 11.8% on one card and 12.2% on the next.
* **One scale and one decimal.** All five course cards share one bar scale (`hb_scale()`), so bar lengths compare across courses. Every share on the home page has one decimal place (`pc1`).
* **Plain names on the home page** (`HOME_NAME` in refresh_static.py): Steak (cut not named) shows as Steak, with a line in the chart notes; Irn-Bru and Coca-Cola are spelled the same in every debate label. A debate whose top two answers are under 3 points apart reads "Too close to call". Debates asked in fewer interviews say so.
* **build_home.py** now rewrites the source note on every run (before this it was added once and went stale), titles the band "Three findings and an outside check", words finding 1 in plain terms (`times()`), adds the "In their own words" section (anonymous guest answers chosen in `tools/data/home-quotes.json`, text read live from dm-data.js), puts the venue map with a picture (`map-card.webp`) in the Try it yourself band, adds a "The top five in every course" link to the hero card and the Report 2026 sponsor line under the hero buttons.
* **Data stamps**: the home page shows one date under the hero and the footer status panel, not a stamp under every section (`'/'` in dm-fresh.js).
* **Phones** (home.css, "audit fixes" block): shorter hero, the five numbers on one line, interest chips in one scrolling row, top three dishes per course, debates two to a row.
* **Footer** (build_nav.py): Partner sign-in left the About column (it is in the header and under Work with us); the bottom line keeps only the email address and Instagram, as the columns already link to privacy and how it works; the footer logo is decorative.

## 17 November 2026: site-wide audit fixes

* **Duplicate venues** (`tools/clean_venues.py`, rules in `tools/data/venue-cleanup.json`): 33 pairs that were the same place (same address, or a typo such as "Himalayan fine") are folded into one venue: mentions, guests, courses, dishes, quotes, best location and award links move to the kept venue; dm-cat.js is re-keyed (it is indexed by list position); the partner venue extract drops the duplicate rows; each old venue page redirects (vercel.json). Venues named went from 1,721 to 1,712; Ottoman Coffeehouse now has 7 mentions, Gleneagles 10, Ting Thai Caravan 7. Left apart on purpose, and listed in the JSON note: Cafe Andaluz (two branches, now named by street), Cardosi's, Murphy's Pakora / The Pakora Bar and Trust by Modou / 111 by Modou (different places, confirmed by Gordon).
* **Venue names**: 70 names that came in as full Google listings ("Masala Twist - Best Indian Restaurant In City Centre") have a plain display name, also in venue-cleanup.json. Branch names stay where a chain has more than one ("Nando's West End").
* **Analysis summary** (build_trends.py): the sides point is made once, in plain words; the top-five line no longer reads as if no dish moved. The chapter 3 intro (build_pages.py) uses the same wording.
* **Shorter analysis page** (`fold.js`, loaded by build_pages.py): secondary charts and long lists show at a set height with a "Show all" button (`FOLD` everywhere, `PHONE` under 720px). Links into a folded block open it. Phone height went from about 53,000px to 25,000px.
* **Map download halved** (`tools/build_map_awards.py`): map.html loads `awards-map.js` (no street addresses or source links, about 0.7 MB compressed instead of 1.4 MB); `awards-detail.js` loads the first time someone opens an award place. awards.js stays the source file for every build script.
* **Share images** (`tools/build_og.py`): og.png is redrawn with the current headline and totals, and every venue, city, neighbourhood and dish trend page gets its own card under og/ (no percentages, so a card is redrawn only when its text changes; tools/data/og-manifest.json). Fonts for the cards are in tools/fonts (TTF copies of the site fonts).
* Smaller: the home finding on menus links to /analysis#th-audit (the old #menu-gap anchor did not exist); rankings say "worldwide" instead of "in World"; the two operator-survey figures in the partner analysis say they are from the May 2026 survey.

## 18 November 2026: where to sell it, cost watch and market watch (partners)

* **Where to sell it** (`tools/build_accounts.py`, run automatically at the end of `build_venue_pages.py`, which now also runs `build_og.py` so a venue rebuild never drops the share images): every Scottish venue guests have named at least twice, scored for each supplier range by the dishes guests name there and their call (Back counts in full and Watch half, scaled by the trend score from `partner/dish-moves.js`; a dish in a food group with a Grow call counts a fifth). Each row gives the dish to open with, the next two, and anything clearly falling at the venue ("Watch out"). Writes `partner/sell-data.js` (behind sign-in). `partner/sell.js` draws it as chapter 7 on /analysis (top 12 per range and market) and as the full rep sheet at `/partner/accounts` (search, "Ours" ticks kept in the browser's localStorage only, print, CSV). The partner chapters after it are now 8 to 10.
* **Ranges** live in one place, `tools/ranges.py`, shared by "By Dunns range" and the rep sheet. Swap in Dunns' own category list there when Dunns shares it.
* **Cost watch**: `tools/data/market-watch.json` (`cost`) flags food groups with rising input costs (seafood, dairy and sugar desserts, cheese, potatoes, chicken; NIQ/Prestige Foodservice Price Index and the Brakes Summer 2026 report). `build_pages.py` adds the flag to the category scorecard rows and CSV; the rep sheet shows it above each range.
* **Market watch**: the same file (`watch`) holds six outside findings from 2026 trade research (venue churn, cities against towns, costs, price lines, smaller appetites, drinking less). `build_accounts.py` pairs each with a live Dream Menu figure and a "what to do" line; it shows in the partner briefing under This quarter (`#market-watch`, slot `#p-watch` written by build_partner.py). Outside figures are as reported in the 18 Nov research brief: check an original before Dunns quotes one externally, and update the file when a new edition is out.
* **Four new comparisons** in `build_benchmarks.py` (partner tier): Mediterranean food (OpenTable), Asian flavours and Latin American food (Bidfood 2026 trends, the Latin one a local insight: falling here), meat back with vegetables beside it (Datassential 2026). 37 comparisons in all, 21 public.

## 18 November 2026 (later): venue status and award coverage

* **Venue status** (`tools/build_status.py`, run inside `build_venue_pages.py` before `build_accounts.py`): downloads the Food Standards Agency hygiene register for all 32 Scottish councils (Open Government Licence, no key) and Glasgow City Council's licensed premises open data, then matches each Scottish venue guests name by postcode, distance and name. Matching is word by word and conservative (all distinctive words must match; a one-word name must be the first word of the other and not a common food word; partial matches must be a food business; a shared registration such as "Margo and Sebb's" counts for both). Writes `tools/data/venue-status.json` (not deployed): status listed / new (registered or licensed in the last 12 months) / check (full address known, not found), hygiene result and date, Glasgow licence number, capacity and grant date, and a hash of the licence holder so a change of holder is flagged on the next run (holder names are never stored). Also lists new leads: restaurants, cafés and bars in Glasgow and Edinburgh registered in the last 12 months and not yet inspected, plus Glasgow on-sales licences granted in that time, excluding venues guests already name. If the downloads fail it keeps the last file. Allowed domains needed: api.ratings.food.gov.uk, ratings.food.gov.uk, hub.arcgis.com.
* **Rep sheet** (`/partner/accounts`): a status line under each venue (hygiene result, new, licence changed hands, not found, licensed capacity), status and capacity in the CSV, and a "New openings to call" table with its own CSV. The market watch "churn" tile quotes the status counts.
* **Award coverage**: the rep sheet shows a guide award or, failing that, the venue's first trade award or listing. `tools/data/other-recognition.json` gains hand-checked recognition for Crabshakk Finnieston (Harden's, SquareMeal Silver Award), Celino's Partick (Scottish Italian Awards 2022) and Suissi Vegan Kitchen (HappyCow top 10, Good Food Guide); searches found none for Sugo Pasta, Malocchio or Royâ. The "guests and critics" finding now gives both measures: current guide awards, and guide awards plus trade awards and other lists (analysis.js `tb` line and the Marketing line in build_pages.py `_ROLES`).

## Open text, partner-only charts (24 Nov 2026)
- Report chapters (/report/*), the operator toolkit, tested ideas and the Insight Series are free to read. Their charts, exhibits and numeric data tables are for partners.
- `tools/build_gate.py` writes a public copy of each page to `/open/`, with every chart and numeric table swapped for a grey placeholder carrying a "Sign in to see it" link. Run it last, after `build_nav.py`.
- `middleware.js` (OPENTEXT) serves the `/open/` copy to signed-out visitors and the full page to partners, at the same address. `/open/` is noindex and disallowed in robots; the real addresses are in the sitemap.
- On /analysis, `nav.js` greys out the public charts for signed-out visitors (GATE list), except the samples in OPEN. The partner briefing stays fully locked.
- `/case-studies/guests-and-critics` stays fully open, charts included.

## Navigation (24 Nov 2026)
- Five sections, one list (SEC in tools/build_nav.py): Analysis, Reports, For foodies, For venues, About. The header dropdowns, the footer columns and the tab bar on short pages list the same pages, with the same names, in the same order. The Analysis dropdown lists the page's parts, then Dish trends.
- One bar under the header per page: long pages (3+ titled sections, or their own contents list) get only the "On this page" bar; short pages get only the section tab bar (is_long in build_nav.py, the same test nav.js uses). Breadcrumbs only on deep pages (venue, city, area, dish, report chapter, Insight Series report).
- Header right side: Search and Partner sign-in only (sign-in is also at the foot of the phone menu). Take part sits under For foodies.
- /reports is merged into /report: tools/build_reports.py writes the library (Report 2026 chapters, State of the Menu, Insight Series) into report.html under its hero, id="library"; /reports redirects there.
- The analysis hero no longer repeats its parts as a numbered list; the "On this page" bar does that.

## Audit rework (24 Nov 2026)
- Header grouped by reader: Findings (analysis, dish trends, Report 2026, State of the Menu, Insight Series, all reports), For partners (briefing, venues to call, data downloads, ways to work with us, press kit), For venues, For foodies, About. SEC in build_nav.py.
- Partner briefing on /analysis is visible to everyone: its sections and words show, and each chart slot is a greyed placeholder with "Sign in to see it" (nav.js SLOTS). Headlines that carry partner figures fall back to their data-short label when signed out.
- Partner sign-in returns to the page you were on (nav.js).
- Home: hero, numbers, findings, three doors (partners, venues, foodies), the dishes, guest voices, the debates. The interest filter, tools band, crave/over lists and risers left the home page (build_home.py).
- Headline interview count = latest interview number; % of interviews uses n_sheet (add_interviews.py).

## The analysis, split (24 Nov 2026)
- /analysis is an overview (the short version, a door to each part, what to do). Each part has its own page, written by tools/build_pages.py (PARTS): /analysis/demand, /analysis/change, /analysis/cities, /analysis/trust (with the method) and /analysis/partner (the briefing, greyed charts signed out).
- One tab bar (class anav) links the parts; no "On this page" bar on these pages. Old /analysis#<id> links are forwarded to the right page by a small script on the overview.
- No data downloads anywhere: no CSV buttons, no downloads section; /partner/data/ and *.csv are never served (middleware) or deployed (.vercelignore).

## The analysis, spread across the site (24 Nov 2026, replaces the split above)
- No analysis hub. Findings: /analysis/demand, /analysis/change, /analysis/cities. For partners: /analysis/partner. About: /analysis/trust (with the method). Written by build_pages.py (PARTS); each sits in its section's tab bar.
- "What should I do?" is split by reader: venues on /operators, opening or investing on /analysis/cities, suppliers on /analysis/partner, press on /press. The text is rewritten from the numbers each build (tools/data/evidence-roles.json); tools/build_evidence.py places the /operators and /press boxes. Run it after build_press.py and before build_nav.py.
- /analysis is a stub that forwards old /analysis#<id> links; with no hash it goes to /analysis/demand. The short version now lives on the home page findings.

## Four sections (24 Nov 2026)
- Header: Findings, For venues, For foodies, About, then Search and Partner sign-in. No partner menu.
- Findings: What guests want, What is changing, Where it differs, Partner briefing, Dish trends, Report 2026, State of the Menu, Insight Series. About: About Dream Menu, How it works, Can we trust it?, Ways to work with us, Press kit, Privacy.
- The rep sheet (/partner/accounts) is linked from the briefing's "Where to sell it" section, not the menu.

## Dish search (24 Nov 2026)
- build_nav.py adds every dish page (trends/*.html) to nav-data.js as `dishes` (name, course, one line). nav.js searches them with the pages; a dish whose name matches ranks first, with everyday aliases (ALIAS: dram, chips/fries, stp and so on).
- The home hero has a "Look up any dish" box (data-search-input); typing or tapping opens the site search with the text in it. Enter opens the top result.

## Grouped menus (25 Nov 2026)
- SUB in build_nav.py splits each section into two short titled groups. The dropdowns show them as titled columns (stacked on phones), the footer uses the same titles, and a short page's tab bar shows only its own group.
  Findings: The findings (What guests want, What is changing, Where it differs, Dish trends) | Reports and briefings (Partner briefing, Report 2026, State of the Menu, Insight Series).
  For venues: Tools for your venue | Get a review or a badge. For foodies: Where to eat | Join in. About: About Dream Menu | Work with us.
- The home page highlights no section. Old addresses (/insights, /intelligence, /explore) redirect straight to their pages.
- Link audit (25 Nov): 641 pages, no broken links. Unlinked by design: /review and /geocoder (admin), /login, /404, redirect stubs; the one-pager is linked from the signed-in briefing.

## 26 November 2026: category audit and a page for every dish

* Every food answer was checked against its category; 329 were recoded and overlapping categories merged or renamed (tools/data/category-audit-2026-11-26.json, and the CSV sent to Gordon to apply to the Responses sheet, which still holds the old codes).
* The four food courses in partner-data.js were rebuilt from the recoded answers by tools/rebuild_food_trends.py. Each course keeps its published top 14 dishes (`cats`) and top 10 groups, and adds `all`: every dish with 10 or more answers. tools/build_venue_pages.py gives each of those a dish page, lists them on /trends and in the menu check; charts and briefings still read the top 14. add_interviews.py keeps `all` in step; a dish that crosses 10 answers joins at the next rebuild from the sheet.
* Second audit (26 Nov 2026, later): variants of one dish are one dish, with the split kept as `parts` on the trend and shown as a "Which kind" card on the dish page: steak (every cut), chips and fries (every kind, from skinny fries to truffle and sweet potato), curry, pizza, burger, lamb, duck, cheesecake, ice cream, gelato and sorbet, pavlova and meringue, pâté and parfait; for drinks, margarita, Coke and Diet Coke, coffee, lager and beer (tools/merge_drink_families.py, run after rebuild_food_trends.py). Leftover catch-alls ("other pasta", "other fish"...) and non-dishes (drink instead of dessert, tasting menu, tapas) still count in course totals and groups but are not ranked and have no page. One name per dish across courses; plain labels; tapas and tasting menus are Other answers; pâté and charcuterie have their own group.
* Third audit (4 Dec 2026): two rules, applied across every course. (1) One dish in different versions is one dish: pasta (every shape and sauce, seafood pasta included), noodles and ramen (ramen, pho, pad thai, laksa, chow mein, dan dan and other noodles) and soup (French onion, lentil and veg, tomato, Cullen skink, chowder and Asian noodle soups); for drinks, Tommy's margarita joins Margarita, Hugo and other spritzes join Aperol as Spritz, and prosecco, cava and sparkling join Champagne as Champagne and fizz. (2) Guests who answer at the ingredient level get their own row instead of being dropped: Potatoes, any style (sides) and Chocolate, any style (desserts). The other catch-alls (other pork, fish, chicken, beef, Chinese, cheese, tart) mix different dishes and stay unranked. 28 answers were recoded by hand (noodle and pasta dishes coded to their meat or to Japanese, and three named potato dishes). Rules live in tools/data/category_recodes_2026_11_26.py (third-audit block); the drink members came from a recount of the sheet (tools/data/drink-members-2026-12-04.json, folded in by tools/fold_drink_members_2026_12_04.py). Dish pages for folded dishes redirect to their family (vercel.json). Dish venue lists now count venues named for every version of a family dish (build_venue_pages.py, FAM_MEMBERS), so steak, chips, pizza and the new families list all their venues. Dishes under 10 answers are kept as `few` on each trend so reports can still quote them.
* Venue mention fixes (4 Dec 2026): in sheet rows 1120-1188 (and a few earlier) the venue columns had slipped one course to the right, so venues were credited for the next course's dish (Cafe Canna for crispy potatoes instead of ramen, Nami for sponge cake instead of tater tots, Maki & Ramen for sponge cake instead of a side salad) and drinks picked up dish words ('Eton mess', 'Coffee (non-cocktail)', 'wings)'). 45 checked corrections (moves, removals, missed venues added) live in tools/data/venue-mention-fixes-2026-12-04.json and are applied by tools/fix_venue_mentions.py (run after clean_venues.py, before the page builds; safe to rerun). The same file lists records that are not venues (dish words, a brand, a person, whole regions such as 'Spain Tapas Joints'): their mentions are cleared and pins removed, so they leave the map, rankings, dish venue lists and totals (1,740 to 1,711 venues named, 3,666 to 3,636 mentions). Hidden-gem quotes that named another place are swapped for the guest's answer that names the venue. Dish rankings are unchanged: the sheet's category columns were not shifted.
* Venue-to-dish audit (11 Dec 2026, Gordon: "I find it hard to believe Maki and Ramen is one of the most popular martinis"). Every venue mention was rebuilt from the answer text, not only the venue column, and checked against the site's links (dm-cat.js). Fixes live in tools/data/venue-mention-fixes-2026-12-11.json, applied by tools/fix_venue_mentions.py, which gained two ops: `link` (the mention was counted but its dish was never linked to the venue: Five March had 16 mentions and 3 dish links, Celino's had no tiramisu) and `unlink` (the mention stands but the dish was miscoded). Miscoded dishes: Ka Pao's oyster mushrooms (oysters), Ka Pao's shrimp corn ribs (prawns), Panang curry (pad thai), mozzarella sticks (loaded fries), a lychee martini (classic martini; now a house cocktail, and Singh Street, named in the same answer, is credited). Wrong places: Scott's in Largs and a venue-less truffle fries answer were credited to Bonnar's at The Scott; the Edinburgh Pakora Bar to the Glasgow one; Henry's in Shawlands to Henry Healy; 'chipsticks at Margot' to Ox and Finch. 'A or B' answers now credit both venues (checked by hand). Answers that name a venue whose venue cell is blank are added when exactly one known venue is named and the name is not a common word (Noto's crab, La Gelatessa, McDonald's fries). Duplicate submissions (sheet rows 70 and 971 repeat 69 and 970) are removed from the venue data and, by tools/fix_responses_2026_12_11.py (run once before build_weights.py), from the respondent rows and interview counts; that script also recodes the miscoded food answers in the respondent rows. The headline total stays 1,365 (the interview number series); the coded sheet count is 1,303. Mentions 3,671 to 3,766. Four venue pages fell below two mentions and redirect to /map.
* Checked venue ledger (12 Dec 2026, Gordon: "I need this dataset to be robust"). Every answer in MENU RESPONSES (H:Y) that names a place was resolved: 1,167 straightforward ones (the venue cell is the only place named, in the same clause as the dish) accepted after a spot check, 1,943 read one by one, plus answers that name a venue in lower case or by Instagram handle ("@cuveeglasgow", "from lannan"). The result is `tools/data/venue-ledger.json`: one record per answer and venue, with the answer as evidence; `new_place` holds places a guest named that are not on the map yet (218). `tools/data/venue-mention-fixes-2026-12-12.json` brings the site into line with it (applied by fix_venue_mentions.py, which gained `quote_drops` for venue-page quotes taken from answers that do not credit the venue). Typical fixes: 'A or B' and three-venue answers now credit every venue; 'Casa' cells no longer all go to Casa Italian Kitchen; places named after a town, island or region (North Yorkshire, Lossiemouth, Achill Island) lose their credit or pass it to the venue the answer names (The Hollow Bottom, not Guiting Power); the branch an answer names wins (Boathouse on Gigha, Okome Bearsden, Scott's Mount Street); dish words are no longer venues ("Amalfi lemons", "choux pastry", "Cuvée" in a champagne name). Hidden-gem mentions are untouched. Mentions 3,766 to 4,133; venues named 1,711 to 1,678. Eight venue pages fell below two mentions and redirect to /map. To recheck after a new batch: rebuild the ledger for the new rows, then run the diff, which must show no course or dish differences.
* Final data audit (13 Dec 2026, Gordon: "Do a full audit and check data accuracy for a final time"). Hidden gems and next stops (columns AM:AO), never checked before, were read the same way: 633 answers whose venue cell is the only place named were accepted after a spot check and 653 were read one by one. `tools/data/gem-ledger.json` holds one record per answer and place (`new_place` for places not on the map, 214), and `tools/data/venue-mention-fixes-2026-12-13.json` brings the site into line with it. Every venue an answer names is now credited (Gloriosa, Margo, Little Capo and others were often second in an answer and missed); cells credited to the wrong venue are fixed (Angry Crab Shack was on Crabshakk, Nok's on The Nook in Abernethy, Anchor at the Abbey on The Anchor Line, Pica Luna on a Crieff pizzeria, an empty answer on The Noble); duplicate submissions (rows 70, 971) are left out, as in the dish ledger. The fix file also sets each venue's guest count to the number of distinct guests who name it across both ledgers (`set_guests`, new in fix_venue_mentions.py): earlier adds counted a guest twice when they named the venue for two courses. 44 venues filed under the wrong city or country were moved to the city of their address (`tools/data/venue-city-fixes-2026-12-13.json`; fix_venue_city.py now also sets the country): St Andrews places filed under Dundee, and Barcelona, Paris, Tokyo, Reykjavik and Las Vegas venues filed under Glasgow or Edinburgh. The two Pier House Hotel records (Port Appin) were merged. Checks after the rebuild: every venue's course split matches the two ledgers, mentions equal the course split, guests equal distinct guests, dish links equal non-hidden-gem mentions, market and headline totals add up, no dead venue links. Mentions 4,133 to 4,425; venues named 1,678 to 1,693; hidden-gem mentions 1,111 to 1,403. Six venue pages fell below two mentions and redirect to /map. Dish rankings, and so the Canva "2026 dream menus" post, are unchanged.
* Audit follow-up (13 Dec 2026, Gordon: "Update as required"). Open questions resolved: SALT is SALT in Hamilton (blossom roll, katsu curry and dirty fries are on its menu), so rows 111 and 409 now credit it; "Luna" for cocktails (row 62) is a Glasgow cocktail bar, not Luna Pizza in Crieff, so that credit is gone; "Casa" for brunch is Casa on Great Western Road (not on the map yet); Dough Man's Land was pinned in London and is now on Derby Street, Glasgow (`venue-city-fixes-2026-12-13b.json`; fix_venue_city.py can now re-pin). A completeness check (every venue an answer names, not only every record) found 23 dish credits the first read missed, for example Gloriosa's focaccia, Sebb's tiramisu, Malmaison's crème brûlée, Lagom's tart and Mother India (`venue-mention-fixes-2026-12-13b.json`, source `audit` in the ledger; `-13c` adds Dough Man's Land as a hidden gem). Interviews 1366 to 1371 (sheet rows 1307 to 1312), already in the venue data, were coded by hand into the food data (`new-interviews-2026-12-13.json`), so every figure now rests on the same 1,371 interviews. Mentions 4,425 to 4,448; venues named 1,693 to 1,697. In the Canva post, steak pie moves above BBQ in the mains and the footer reads 1,371.
* Venues that took part (13 Dec 2026, Gordon: "include venues that have participated in Dream Menu in the map ... it may be a person from the venue, so find the name in the description too", then "Ensure all are added"). Every row of MENU RESPONSES was read for column F (username) and column G (introduction): 177 interviews came from a venue's own account, owner, operator or manager, or from a chef, bartender or other team member who names where they work. `tools/data/took-part-venues.json` lists the 178 venues with their sheet rows (no names) and a role, `o` (venue account, owner, operator, manager) or `t` (team member). 95 were already on the map; 83 are added as places with no guest mentions (pinned on the street, area or town; most addresses not checked door by door), so no mention, share or 'venues named' figure changes. Includes producers people can visit (Jackton and North Uist distilleries, Edinburgh Gin, Origins Brewing, Dookit Brewing), Osteria Finestra (pop-up), and Luna Pizza in Perth (opening soon, placed in the town). Manda Huevos, a best guess in Madrid from the Google Maps list, is moved to the Midlothian Innovation Centre by Roslin (`venue-city-fixes-2026-12-13c.json`; fix_venue_city.py now also sets the country code and can set the note). `python3 tools/add_took_part.py` adds the venues through add_venues.py and writes `tp` on each venue and `meta.took_part`; it is safe to rerun and should be rerun after any full rebuild of dm-data.js. /map shows a green ring on their pins, a "Took part in Dream Menu only" filter in the legend, a Took part badge and a note in the venue panel. Not mapped, because they have no place to visit: brands and producers without a visitor site, caterers, private chefs, home bakers, street-food trucks with no fixed pitch, agencies and non-food businesses; Lobo (row 548, a former owner). Side effect: Tobermory and Margate became city markets, because a venue there already had a guest mention but no market (cities 156 to 158 in meta; static page figures move at the next refresh_static.py).
* Google ratings (13 Dec 2026, Gordon: "for every venue, also bring in the google maps review score ... or click to get to the google maps page"). Every venue on /map (panel) and every venue page now shows a Google Maps link (a search for its name and address or town). `api/place.js` (a Vercel function) looks the venue up live with the Google Places API (Text Search, New) and `gplace.js` swaps the link for the rating and review count, linking to the place's own Google Maps page. A rating only shows when Google's top results include a place with a matching name within range of our pin (1.5 km for exact pins up to 40 km for region pins); otherwise the plain link stays. Nothing from Google is stored, because Google's terms do not allow keeping ratings, so each look-up is live and billed to the key. Switch it on by adding GOOGLE_PLACES_API_KEY (Places API (New) enabled; restrict the key to the Places API) in Vercel > Project > Settings > Environment Variables, Production, then redeploy. Without the key the function answers 204 and only the link shows. The function only answers pages on dream-menu.com, *.vercel.app and localhost. build_venue_pages.py writes the same slot (gplace_span).
* Corner Shop and the rankings dish chips (11 Dec 2026, Gordon: Corner Shop has dishes recorded). /rankings read only the old hand-made `d` list, which 1,795 named venues never had, so Corner Shop, McDonald's, L'Escargot Bleu and others showed "No dish recorded". build_venue_pages.py now writes each venue's top five coded dishes (the ones its venue page shows, "Other" left out) into rank-data.js, and a venue with none says why: "Named as a place to try" (351, hidden gems only) or "Named for a dessert" and so on (24, dish not in a tracked group). `venue-mention-fixes-2026-12-13d.json`: row 1067 (Barr cream soda 'from your local Scottish corner shop') named no venue and no longer credits Corner Shop; its two chorizo toast answers (rows 345, 623) move from Other to Chorizo, as row 1005 already was. Ledger updated to match. Mentions 4,448 to 4,447.
* Coding audit and permanent checks (11 Dec 2026, Gordon: "I need consistency at all levels of grouping and categorising"). Every food and drink answer was checked against its code by keyword (`tools/dish_keywords.py`), by family, and against identical answers coded differently. Rules: an answer takes the dish the guest chose (the first named unless they say otherwise); a pasta, noodle or soup dish takes its family; the most precise code that fits; a venue named alone in an answer carries the answer's code unless it is named for a different dish (the KEEP and SET lists in `fix_coding_2026_12_14.py`); every venue credit uses a code from its own course. Fixes, in order and before build_weights.py: `fix_coding_2026_12_14.py` (155 food and 34 drink recodes, drink trends and the drink series patched, 273 venue credits moved, `venue-mention-fixes-2026-12-13e.json`, nine duplicate links undone in `13f`), `fix_coding_2026_12_14b.py` (venue names used as ordinary words: Table, The Pastry Section, Medium Rare, row 996 at Edinburgh Street Food; `13g`), `fix_coding_2026_12_14c.py` (row 181 Teglia porchetta pizza is "Savoury instead of dessert"; rows 448, 1288 and 1149 credited with codes from their own course; `13h`). One list of dishes per venue everywhere: build_venue_pages.py writes `venue-dishes.js` (audited dishes, published labels, "Other" out), read by /map (replacing the pre-audit `k` categories and showing the hand-made `d` list only for venues no guest has named), the rep sheet (`cu`) and the venue share images; venue pages and /rankings no longer show the hand-made list and say why when a venue has no coded dish. Checks: run `python3 tools/check_data.py` after every build (map, venue pages, rankings and both ledgers agree at the published level; every credit uses a code from its course; single-venue credits match the answer; no answer uncoded; exits 1 on any failure) and `python3 tools/check_coding.py <sheet export>` when new answers arrive (lists only answers not yet read; `--accept` records them in `tools/data/coding-reviewed.json`). The master sheet's category columns still hold the old codes; `tools/data/respondent-rows.json` is the coded record.
* Master sheet aligned (11 Dec 2026, Gordon: "Update the sheet and ensure alignment and accuracy across all"). 666 cells in "Dream Menu (Responses)", MENU RESPONSES, now match the site: 543 food category cells (J, M, P, S) hold the audited codes from respondent-rows.json, 34 drink cells (V, Y) the audited drink codes, and 89 venue-name cells (I, L, O, R, U) were cleaned (non-places such as "None", "Bread & Butter", "Cosmo" and "Matilda" cleared; "Portugal I" and similar trimmed to the place; Table 2 is Bearsden Athletic Club; missed places filled: Spoon Me row 280, Trees Restaurant row 367, Giovanni's row 943, which the venue ledger now records as new places). Seven codes the site uses were added to the Category list tab. Every cell, old and new value, is in `tools/data/sheet-corrections-2026-12-11.json`; a full read-back matched every written cell and showed no other change. `python3 tools/check_sheet.py <export of H1:Y>` reports any sheet category that drifts from the coded record (exits 1), so run it after the Monday category task or any hand edit.
* Map and /rankings filters: dish-groups.js now also maps every audited category to its filter group (written by build_venue_pages.py from dm-labels.js), and /rankings and the city "Best for" panels read the audited categories. Before this the map's filter matched about 12% of dish mentions; it now matches 98%.
* Sub layers (26 Nov 2026, Gordon: group, don't split): tools/sublayers.py builds three levels for every food group, each answer counted once: the group, its dishes (10+ answers; the rest in one Other line) and, for family dishes, the kinds inside. The /analysis demand chart shows food groups that open into their dishes and kinds (sublayers.js); the /trends index opens family dishes into their kinds; the partner briefing tables do the same, with each kind's own trend. The old seafood split in the demand ranking is gone: seafood is one group that opens.

## Added 28 November 2026: the app, and every chart for partners

- **Installable app**: `manifest.webmanifest`, `sw.js` (offline copies of public pages; anything sent with `no-store` is never kept), `app.js` and `app.css` (tab bar when opened from the home screen, install banner, offline note), `/app` and `/offline`. `tools/build_nav.py` adds the head tags (`APP_TAGS`). Bump `VERSION` in `sw.js` when its rules change.
- **Every chart is for partners.** Signed-out visitors read the words; every chart and data table is a grey placeholder with a sign-in link.
  - Analysis pages (`/analysis/...`): `nav.js` removes every chart card's plot, table and controls before they show and puts the placeholder in (no open samples).
  - Home, dish pages (`/trends/<dish>`), State of the Menu and Specials: `tools/build_gate.py` writes their /open/ copies too (`chart_pages()`), and `middleware.js` (`CHARTPAGE`) serves those copies to signed-out visitors, so the figures never reach their browser. Rerun `build_gate.py` after any rebuild of those pages (it is already last in the pipeline).
  - Left open on purpose, as foodie tools rather than analysis: the venue map, rankings, city, area and venue pages, Build your dream menu, Check my menu, and the dream menu card at the top of the home page.
- **Icons and figures**: `dm-visual.js` / `dm-visual.css` (added to every page by `tools/build_nav.py`, `VIS_TAGS`) put one set of Dream Menu line icons on the figures band, the dream menu card, course cards, finding cards, fact tiles and "Use it to" boxes, count figures up as they come into view, and style the partner placeholders. Icons are matched by the words on the page, so new cards pick them up without a rebuild.

## Added 28 November 2026: dietary toggles on the map

- The map filter row has a Dietary dropdown with tickboxes (Vegetarian, Vegan, Gluten free, Halal, "Dedicated only") beside Dish, Course and Location, and each venue panel shows its dietary labels with sources. Search results carry small VG / V / GF / H tags.
- Data: `tools/data/diet/*.json`, compiled by `tools/build_diet.py` into `diet.js`. Scores per diet: 2 dedicated (fully vegan or vegetarian, 100% gluten free or Coeliac UK accredited, fully halal), 1 good options, 0 no clear evidence. The method is in `tools/data/diet/RULES.md`; every score needs a source URL. `own.json` holds Dream Menu interview evidence and curated lists; `b###.json` are the venue-by-venue web checks.
- Venues are checked most-named first; `tools/data/diet/todo.txt` lists those not yet checked (written by build_diet.py). Web checks are capped at about 200 searches per working session.

## 2 December 2026: two pillars and a clearer story

Gordon found the site hard to navigate, with some content hard to find. The structure now follows two pillars, the trade first, then foodies:

* **Header:** Trends & insights, Where to eat, For venues, About, plus a gold **Take part** button and Partner sign-in. Each pillar's dropdown opens with an **Overview** hub. "Can we trust it?" moved from About to Trends & insights. Set in `GROUPS`, `SEC` and `SUB` in `tools/build_nav.py`.
* **Hub pages** (`tools/build_hubs.py`, run after `build_home.py` and before `build_info.py` and `build_nav.py`):
  * `/findings`, Trends and insights: this quarter in brief (read from the home page cards), the five questions in order, dish trends with a dish search, reports and briefings, the interest filter, tools and ways to work with us.
  * `/eat`, Where to eat: the map, the dietary filter as one-tap links (`/map?diet=...`), the ten most-named venues, every city guide and the neighbourhood guides (which no menu used to reach), the great debates, guilty pleasures and bin it (back on the site after leaving the home page), and ways to join in.
  * `/explore`, a site index of every page, grouped like the menus (the `/explore` redirect is gone; `build_partner.py` no longer writes a stub there).
* **Home page** (`tools/build_home.py`): hero with two doors (Trends & insights, Where to eat), the numbers, **How Dream Menu works** (we ask, we map, we read, you act), **Two ways in** (the trade and foodies side by side), this quarter's findings, the dishes people choose, and the guests' own words. The debates moved to `/eat#fun`; the debate note in `build_info.py` follows them.
* Run order after a data refresh: `... build_home.py && build_hubs.py && build_info.py && build_nav.py && build_gate.py`.

## 2 December 2026 (later): forecasts in one place, and names that say what you are looking at

* **/forecasts** (`tools/build_hubs.py`): every forward look on one page. Dish projections (partner chart on /analysis/partner), the dish life cycle, dish pages, Glasgow and Edinburgh to 2030, Ten forces to 2031, The edge of the menu (each with its one-sentence answer and three headline numbers read live from the report), the Report 2026 forecast lists, and how the forecasts are made. In the Trends & insights menu as "Forecasts to 2031", and a Forecasts band on /findings.
* **Menu names say what the page is** (`RETITLE` in build_nav.py): Demand by course, Rising and falling dishes, City by city differences, Benchmarks: can we trust it?, Dish-by-dish trends, Forecasts to 2031, State of the Menu (quarterly), Report 2026 (annual), Insight Series (15 reports), and so on.
* **Findings page kickers** (`PARTS` in build_pages.py): "Question 1 of 5 · Demand by course" and so on above each question.
* **Every chart is named** (`LABEL` in dmviz.js, style `.dmv-kind` in dmviz.css): a small label above the headline finding says what the chart is, for example "Menu gap: guest demand against what menus list" or "Forecast: dish projections three quarters ahead". A new chart id with no entry simply shows no label; pass `label:` on V.card to override.

## Where are the openings? and menu pairings (6 Dec 2026)
* `/analysis/openings` (Question 4 of 6) is built by `tools/openings.py`, imported by `build_pages.py`, which also writes `tools/data/openings.json` for the home, /findings, /eat and the press kit.
* Pairings, the trade split by dish and the per-answer "names a venue" rates come from `tools/data/menu-pairs.json`, made by `python3 tools/build_menu_pairs.py` from a Responses sheet export in `/tmp/audit` (rows.json from J, M, P, S; groups.json from AU; venues.json from I, L, O, R; drinks.json from V and Y; catlist.json from the Category list tab). It holds aggregate counts only. Rerun it after a sheet export, then `build_venue_pages.py` (the "Goes with" card on dish pages) and `build_pages.py`. Without it the page falls back to the venue file and drops the two respondent-level findings.
* `python3 tools/check_consistency.py` lists every repeated headline figure with the values found across all pages; run it after a rebuild. Pairing figures name their base ("of all guests who named both courses") because it differs slightly from a dish's headline share.

## The hospitality playbooks lens (6 Dec 2026)

`/case-studies/playbooks` (Insight Series No. 17) sets ten hospitality books (Meyer, Guidara, Schulze, Sharp, Conley,
the Marriotts, the Disney Institute, Kroc, Reichheld, Pine and Gilmore) against Dream Menu data in eight lessons and a
scorecard. `tools/build_case_studies.py` also writes `tools/data/playbooks.json` (lessons, verdicts, anchors, and the
lesson each openings finding reads through). `tools/pb_lens.py` turns a lesson into a "Playbook lens" note used on
`/analysis/openings` (each finding), `/quarterly` (the recommendations), `/operators` (a four-lesson card, via
`build_evidence.py`), `/findings`, `/press` (two facts), the account playbook (each play) and the rep sheet drawer
(`partner/play-data.js` carries a `lens` per range). Notes are text only, so they are safe on public pages.
build_pages.py runs before build_case_studies.py, so the openings page reads the playbooks file from the previous build.

## Exhibit insights and the interactive toolkit (7 Dec 2026)

Every Insight Series and State of the Menu exhibit (`tools/cs_kit.Ex`, 142 across 18 reports) now carries an insight
block built by `tools/ex_insight.py` from the exhibit's own data table: **Key reads** (leader and margin, concentration,
range, biggest gain and fall, demand against menu listing, which side of a comparison each item leans to) and
**Recommendations** tagged Operators, Dunns sales, Dunns category, Marketing or Everyone, linked to the Dunns range on the
rep sheet (`/partner/accounts?range=`), the account playbook and the playbook lesson. Rules only; values are quoted as the
table prints them. The block sits inside the figure, so build_gate.py hides it on the open copies (partner-only).
`Ex(..., recs=[(audience, text)])` adds hand-written recommendations first; `act=False` leaves the block out.

`case.js` adds, per exhibit: Table view (sortable, filterable, in-cell bars), Sort and Average on bar charts, click a bar
for a pinned readout (rank, multiple of average, gap to the leader), Focus (full-screen modal), Copy insight (text) and
Link. A floating "Insights & actions" navigator lists every exhibit (search, filter by chart type), every recommendation
on the page (filter by audience), and "My list": recommendations saved with Save, kept in localStorage across reports,
copyable as text. No data downloads.

## Added 8 December 2026: seafood split, visibility pass, leaner Restaurant MOT

- **Seafood is three food groups**: Shellfish and squid, Fish, and Seafood platters and mixed (`SEAFOOD_SPLIT` in `tools/data/category_recodes_2026_11_26.py`, so a full rebuild keeps it). `tools/split_seafood_2026_12_08.py` applied it to `dm-labels.js`, `partner-data.js` (groups rebuilt from the dish series; all three kept under `trends[k].seafood` even when one falls outside the top ten) and the menu audit. Segment and course-pairing figures need respondent rows, so until the next sheet export they keep one combined line, "Fish and shellfish (all)". The venue-level map filter and venue cuisine labels still say seafood, as a diner would search.
- **Visibility pass**: every text colour on the main pages clears WCAG AA in light and dark (fixes at the end of `dmviz.css`, `dm-visual.css` and `case.css`). The "Try this" line under each chart had been invisible (it shared the tooltip class). Chart titles are 21px (19px on phones) so they stand clear of body copy.
- **Restaurant MOT** is now a data check only: four scores (guest pull, menu fit, trend exposure, price position) and up to ten ranked changes, from the venue's menu and Dream Menu data. No visits or extra interviews.

## 8 December 2026
- **Weighting**: `build_weights.py` runs first; see the weighting chart on /analysis/trust.
- **One quarterly product**: the partner briefing now lives in /quarterly (State of the Menu) as its partner part; `build_pages.py` saves the live sections to `tools/data/partner-block.json` and `build_quarterly.py` carries them with their scripts. /analysis/partner forwards there.
- **Teaser copies site-wide**: `build_gate.py` also writes open copies of the analysis pages, cities, eat, findings, rankings, trends, forecasts, press, and every city and area guide. Open copies keep words and counts, grey every share, point move, multiple, price and bar length, and load no data files; `middleware.js` serves them to signed-out visitors and refuses the data files (`LOCKJS`). The map and the home overview stay open.
- **Report 2026 retired**: its chapters forward to the live sections (`build_reports.py`, `MOVED`); concept gaps are rebuilt and scored at every build in `tools/openings.py` (`concepts()`), with `tools/data/next-stop-categories.json` from the Responses sheet.

### Off Menu removed (9 December 2026)
- Gordon: no Off Menu data on the site; keep it to Dream Menu's own dataset. The Off Menu podcast layer, its 716 venues, the `om` tags on 52 Dream Menu venues, the "Off Menu guests" ranking, the city guide cards, the source column in the partner venue extract and the 43 Off Menu menus in `tools/data/menu-audit.json` are gone, with `off-menu.js`, `tools/build_offmenu.py`, `tools/add_offmenu_venues.py`, `tools/offmenu_places.py` and the two source JSON files.
- Early city guides now need at least 3 open places named by Dream Menu guests (14 guides). The 30 that only existed because of the Off Menu list redirect to /cities (`vercel.json`).
- Do not add outside venue lists to the venue data, map, rankings or guides.

### Unpinned venues and Off Menu in the datasets (8 December 2026)
- `tools/place_unpinned.py tools/data/unpinned-placements-2026-12-08.json`, then `tools/clean_venues.py`:
  - 80 venues that had no pin now have approximate pins, at the level the guest's words support.
  - 32 misspellings and fragments are folded into venues already on the map (for example Crab Shak, Crabshaak and Crabskak into Crabshakk).
  - The 100 left unpinned are not places (a drink, a brand, a person, a film, a home kitchen, a whole country), so they stay counted but unpinned.
- `tools/add_offmenu_venues.py`, run after `build_offmenu.py` and before `clean_venues.py`:
  - Off Menu podcast venues in cities that are not deep Dream Menu markets are added to dm-data.js with `os:'om'`, `m:0` and an `om` field holding the guests and the dishes picked on air.
  - Dream Menu venues the show also recommends get the same `om` field.
  - partner/data/venues-base.csv gains a `source` column.
  - City guides for thinly covered cities get a credited Off Menu card.
  - On the map these are teal-ringed pins with their own legend switch, and dish, course and diet filters hide them.
  - They are never counted in mentions, shares or `meta.listed`; `meta.offmenu` holds their count.
- Later the same day:
  - **Sheet misalignment** (`tools/data/venue-mention-fixes-2026-12-08.json`, `unpinned-placements-2026-12-08b.json`): in MENU RESPONSES rows 1120-1196, the hidden-gem venue cell (AO) and the drink venue cells (U, X) often hold values from other columns. The fixes are:
    - 68 records created from those cells are marked not-venue, which clears 70 mentions.
    - 3 are renamed to the venue the guest actually named (Señor Ceviche, Maison François, Shack a Patates).
    - 2 are merged (Number 16, Bertie's).
    - 11 hidden-gem mentions are corrected (1 removed, 10 added, 5 of them new venues).
    - Records marked not-venue are no longer counted anywhere: not as places on Dream Menu's own list, not as unpinned venues, not in market counts, and not on the map.
  - **Off Menu venues for every city**, not only thin ones (719 added).
  - **Rankings**: a third "Rank by" option, "Off Menu guests" (`rank-data.js` gains `om`).
  - **City guides**: every guide gets the Off Menu card.
  - **Map**: the Off Menu bar now switches and filters these pins in the main layer.
  - The "Award" tag after venue names in the "Most named" lists is removed.
- **Master sheet:** 127 venue cells in MENU RESPONSES rows 1120-1191 corrected in the Google Sheet itself (`tools/data/sheet-corrections-2026-12-08.json` lists every cell).
- **Early city guides:** 43 placeholder guides (`early_page` in build_venue_pages.py) for cities with at least 3 places between Dream Menu guests and the Off Menu list. They list venues with counts, not shares, carry the credited Off Menu card, and sit in their own section on /cities.

### Sketches and fun facts (8 December 2026)
- `tools/sketch.py` draws original hand-drawn style line sketches as inline SVG. They use `currentColor`, so they follow the light and dark themes, and the same city always draws the same way.
  - Skylines are built from a library of about 40 landmark shapes, with a faint back row of rooftops for depth.
  - It also draws food doodles.
- Every city guide (all 63, full and early) has a "Did you know?" fact and a skyline sketch along the bottom of its header. The landmark recipes and facts are in `tools/data/city-sketches.json`.
- `tools/build_doodles.py` writes `/doodles.js`, which nav.js loads on wide screens.
  - It places one faint food doodle in a page's header, but only where there is clear space to the right of the text.
  - It adds another doodle beside the footer logo.
  - City guides are skipped, because they have their skyline.
- City guides, later the same day:
  - The Off Menu card now sits straight after "Most named". For each venue it shows the cuisine, the guests who recommended it, the episodes and up to three different dishes picked on air.
  - The header shows an Off Menu count.
  - 20 venues filed under the wrong city were moved to the city in their confirmed address (`tools/fix_venue_city.py`, `tools/data/venue-city-fixes-2026-12-08.json`).
- More doodles:
  - The library grows to 16: pint, croissant, pizza, chilli, oyster, cherries and teapot are added.
  - `doodles.js` now also places doodle dividers (a sketch between two fine rules) at the top of major sections, report chapters or main headings. They are at least ~1,000px apart, at most six per page, and never inside cards, grids, tables or charts. They run on every screen size and are smaller on phones.
  - Each page gets its own order of doodles.
- Doodles in blank space (`doodles.js`). Every spot is measured first, so nothing overlaps content.
  - Cards with empty lower corners, up to 10 per page.
  - Section introductions with empty space to their right (900px and wider), up to 5 per page.
  - The page margins on wide screens (when there are 96px or more each side), alternating sides every ~760px and re-placed when the window is resized.
  - A closing flourish of three doodles above the footer, on every page except the map and the app.

## 16 December 2026: insights generator

* `/generator`: pick a role, a reason and a subject (dish, drink, ingredient, area, kind of venue, what people praise, food trend, trading conditions) and get findings, recommendations and evidence. The page and form are open; results need a sign-in, because the figures are in `partner/generator-data.js`.
* `tools/build_generator.py` writes the data file and the page; the wording is in `generator.js`, styles in `generator.css`. Run it after `build_venue_pages.py` and before `build_nav.py`. It stops if a dish share or the operator survey differs from `partner-data.js`.
* `generator-charts.js` draws the verdict, the signal strip and the charts. `ORDER` sets which chart leads for each reason; `cards()` holds each chart's headline rule. Claims need enough answers behind them (a venue "owns" a dish only with 5 or more people and 20% of those naming a venue).
* `generator-plays.js` writes the recommendations and the three next steps. `DISH`, `DRINK`, `EL`, `STOP`, `MORE` and `VT` hold hand-written ideas per item, shown as "Idea to test"; everything marked "Why" is built from the figures. It is served to everyone, so never type a partner figure into it. A new dish, drink or trend needs an entry.
* The results update live: role, reason, whose views, and a second item to compare (`&c=` in the address). Chart points open the item they stand for, and "Back to" returns. Ticked steps are kept in the visitor's own browser (`dm-plan:role:focus:item`), nowhere else.
* `tools/make_generator_rows.py` writes `tools/data/generator-rows.json` (ingredient and praise words, kinds of venue, trends, drinks) from a sheet export. New interviews need this rerun; until then they count in dishes but not in those subjects.
* Areas show no change over time (it would track where guests live), and ingredient trends use food answers only (the drink question became two in August 2026).

## 16 December 2026: visual fixes
* `sw.js` now fetches scripts and styles from the network first (the saved copy is only for offline), so a new page never runs with old chart code. Images and fonts are still served from the saved copy.
* Scatter charts in `build_menus.py` and `quarterly_report.py` are drawn twice: `.sv-wide` and, for phones, `.sv-phone` with full-size type. Other wide drawings on report pages scroll inside their own frame (`case.js`).

## 16 December 2026: sales role in the insights generator
* Role "Sales rep or sales team" (`sales`) and goal "Prepare a sales call or visit" (`sell`). `sales()` in `generator-plays.js` writes the recommendations, the script ("What to say", "If they push back", "For the team") and the steps.
* Accounts (`ac` in `partner/generator-data.js`) come from the rep sheet (`partner/sell-data.js`), so `build_playbook.py` must run before `build_generator.py`. "Protect" = guests already name the venue for it; "Pitch" = named for something similar in the range and never for it, checked against every mention.

## v135 (18 Dec 2026): price, ingredient and dashboard layers, State of the Menu in chapters

Branch `feature/insight-layers`. Gordon: "Yes and do all of this" to a six-item list. NOT live until he approves.

- **/analysis/prices** (`tools/build_prices.py`, nav id f36). 6,101 printed prices on 190 Scottish menus: price band per dish (93 dishes with 8 prices from 5 menus), demand against price, Glasgow against Edinburgh (40 dishes; shown in per cent), spread, price endings, and a price check. Data for the check is `partner/price-data.js`; script `partner/price-check.js`. Writes `tools/data/prices-summary.json`. /analysis/menus already had a one-median-per-dish price section; this page goes further and is linked from it.
- **/analysis/ingredients** (`tools/build_components.py`, was `explore_components.py`, then `tools/build_ingredients.py`, nav id f37). The 124-dish typical-recipe layer: ingredients, cooking methods, wholesale ranges, allergens (range planning only, stated on the page), movers and a dish look-up (`partner/ingredient-data.js`, `partner/ingredient-lookup.js`). A move is called clear only at one in a hundred, because dozens of ingredients are tested at once.
- **/partner/dashboard** (`tools/build_dashboard.py`, nav id b27). Three roles, three moves each, every figure read from another builder's summary, plus a grid of every tool. Remembers the role on the device.
- **State of the Menu in chapters** (`chapters()` in `dm-next.js`, runs on /quarterly). Each chapter keeps its headline, lede and first chart; the rest opens in place. Collapsed parts use height 0, not display none, so script-drawn charts keep their width. A link into a closed chapter opens it; print opens all. Phone length went from about 79,000px to about 30,000px. This is not the pinned, scroll-driven chart story first described: that needs purpose-built charts per chapter.
- **Venue pages**: "Guests name it, the menu lists it" inside the From the venue block (102 venues): a dish guests credit to the venue beside the line and printed price on its own menu. No comparison with other venues, so no finding is added to these open pages. A nearby-venues block was built and removed: the pages already had one.
- **Gating**: the three new pages sit under /analysis/ and /partner/, which `middleware.js` already protects (untouched). Checked on the Vercel preview signed out: all three return the sign-in page and `partner/price-data.js` returns 401. The local "open" server does not copy that rule, so always check on a preview.
- **Browser testing**: Chrome as before, plus the WebKit engine (WebKitGTK 2.52, `/home/claude/work/webkit_test.py` under `xvfb-run`): 11 page types, no script errors, no overflow at 520px and 1280px. Its window cannot go below about 447px wide, so true phone width in WebKit is untested. Firefox could not be installed here. No real phone.
- Stamp `20261218g`.

## v136 (18 Dec 2026): ingredients and prices in the generator, clearer labels, one design material

Branch `design/v136`. Gordon: the ingredient items "should all feature in the insights generator and be clearer", and "go further with the visuals across every page".

- **Generator**: a dish result now has a panel "What is in it, and what it costs" (typical recipe, served with, method, ranges, allergens, typical price with its middle half, Glasgow to Edinburgh gap) and three more lines under "What the data says". `build_generator.py` reads `dish-components.json` and `prices-summary.json` (both built earlier in the order) into `tr` and `cg` on each dish; `generator.js` has `made()`. 114 of 194 dishes have a recipe, 40 a city gap. The data stays in `partner/generator-data.js`.
- **Labels**: the menu entries are now "Prices" and "Ingredients", and both (with "What is on the menu?") carry the sign-in lock mark.
- **Design layer** (`dm-next.css`, section v136): every card is one rounded panel with a hairline (was a square ruled box beside rounded tiles); one frame for every chart; gold-edged notes; pill buttons with one hover; row hover on tables; balanced headings and tidier paragraphs; readable text inside panels; selection, scroll bar and focus colours. Structure only, no figures changed. It is a polish pass on shared parts, not a page-by-page redesign.
- Stamp `20261218h`.

## v137 (18 Dec 2026): template rebuild, first family (venue, dish, city and neighbourhood pages)

Branch `design/v137`. Gordon: "do a full rebuild of all pages and make them beautiful". About 1,000 pages share this template, so it went first. All in `dm-next.css`, section v137; no builder or data change.

- **No half-empty boxes.** Where a page has four or more cards, `.pg-grid` packs them in columns (CSS columns, `break-inside:avoid`), each card as tall as its content; full-width cards (`.mv`, `.ct-wide`) still span. Two or three cards share a row but stop at their own height. Before, every card in a row stretched to the tallest, so short cards were mostly empty.
- **The name carries the page.** The page title on these templates runs up to 84px on wide screens (was 58px).
- **Venue block in two columns** on desktop: what the venue says and its links on the left, its priced dishes on the right.
- Stamp `20261218i`.
- Still on the old layout: the analysis, report and case-study pages, the home page, the hubs (trends, cities, rankings, site index), the generator and the map.

## v138 (19 Dec 2026): template rebuild, second family (analysis, report and case-study pages)

Branch `design/v138`. v137 went live first (Gordon: "Yes go"). CSS in `dm-next.css` section v138, plus `tocSpy()` in `dm-next.js`.

- **One title scale on every page**: `main h1` runs up to 84px on wide screens and never below 38px (was 58px and 32px), so report, analysis, hub and tool pages match the venue, dish and city pages.
- **Chapters read as chapters** on report pages: gold chapter label with a rule, larger chapter headings (up to 44px), more room between chapters, larger ledes.
- **The contents list follows the reader**: the chapter on screen is marked in the side list.
- Stamp `20261219a`.
- Not rebuilt: the home page, the hubs' own layouts (trends, cities, rankings, site index), the generator and the map. They take the new title scale and the v136 panels but keep their layouts.

## v139 (19 Dec 2026): a new look, "Night service" (preview branch design/v139)

Gordon's note on v136 to v138: "These still look like the original version". Those passes kept the original voice
(heavy capitals in League Spartan on ruled navy). v139 changes the voice, in `dm-next.css` section v139 only:

- Headings and figures are set in Fraunces (open licence, self-hosted: `fonts/fraunces-latin-opsz-*.woff2`,
  licence in `fonts/fraunces-OFL.txt`), in sentence case. The gold phrase in a title is italic. League Spartan
  stays for the wordmark, labels and buttons. `build_nav.py` preloads the upright file (`FONT_TAG`).
- Hero figures and report KPIs are a ledger (hairline above, large figure, label beneath), not boxed tiles.
- Deeper night background with a faint grain; panels have softer corners and a light from above.
- Chapter standfirsts in the serif; finer round-ended bars.
- No page content, data or markup changed. NEXT_V is 20261219f.

Checked: 38 page types at 390, 820 (day), 1440 and 1920: no sideways scroll, no title or figure leaving its
column, no script errors (152 views); sweep 90 pages x3 clean. Not checked: real phone, Firefox, Safari.
Note for later: do not colour hero text with `color-mix()`; the sweep's contrast check cannot read that format.

## v140 (19 Dec 2026): price and recipe on dish pages (preview branch design/v139)

- `tools/build_dish_layers.py` (new step in `refresh_all.py`, after `build_generator`): adds a card, "What it costs, and
  what is in it", to each `/trends/<slug>` page with a price band or a typical recipe (110 of the dish pages).
- The card in the page HTML is a locked teaser with no figure and no ingredient. Figures are in
  `partner/dish-layers.js` (served only after sign-in); `/dish-layers.js` fills the card. Same pattern as "Is it rising?".
- Shows: typical printed price, the middle half on a strip, where the dish sits against its course (a percentage),
  how wide the spread is, the Glasgow to Edinburgh gap (a percentage), the typical recipe, cooking method, ranges and
  allergens. Allergens carry the line "for range planning only, never for labelling a menu".
- `build_generator.py` writes `tools/data/dish-layers.json`. A dish named on two courses (scallops, crab and others)
  takes the course most guests name it on, so the card matches the page.
- The closing "Also in ..." heading on dish pages is smaller. NEXT_V is 20261219g; `dish-layers.js` stamp 20261219a.

## v141 (19 Dec 2026): the ingredients page rebuilt for clarity (preview branch design/v141)

Gordon: "The ingredients page seems wrong and confusing", then "It's all very confusing and unclear".
What was wrong: every ingredient was added together, so butter, sugar and eggs led every chart; three ways of counting;
nine chapters; "frying oil" shown as something a dish is served with; an "ingredients on the move" chart built on assumed recipes.

- `tools/build_components.py`: each recipe is read in two parts. `BASIC` is the set of kitchen basics (butter, sugar, eggs,
  flour, garlic, oils, lemon, stock, herbs and the like); `main_of()` gives what a dish is BUILT ON (everything else, with
  `MAIN_OVERRIDE` for dishes whose point is a basic, such as lemon in a lemon tart). The roll-up gains `main` and `basics`
  for each course and for the whole menu. Nothing else in the roll-up changed.
- `/analysis/ingredients`: six parts instead of nine. Leads with what the menu is built on (potato 35.2%, beef 34.5%,
  tomato 28.6%, chocolate 24.6%), one chart with tabs for the whole menu and each course; the basics sit apart, labelled
  as a guide to scale. Removed: "ingredients on the move", "the workhorses", allergens course by course.
- Dish look-up, the dish-page card and the generator panel: "Built on", "Kitchen basics it needs", "Often served with"
  (basics such as frying oil no longer listed as served with).
- Partner dashboard, supplier cards 2 and 3: now "Lead with potato, beef and tomato" and "Back the fryer lines for sides".
- Stamps: NEXT_V 20261219h, generator.js 20261219a, dish-layers.js 20261219b, ingredient look-up 20261219a.

## v142 (19 Dec 2026): home page and city hub (same preview branch, design/v141)

- Home: sections sit closer (about 150px less between each); "Two ways in" lists are grids of small tiles from 720px up.
- City hub (/cities): each city is a card with its name in the serif, not a line in a ruled list.
- CSS only (`dm-next.css`, section v142). NEXT_V 20261219k.
- Still on their old layouts: /trends, /rankings, /site-index, the generator, the map.

## v143 (19 Dec 2026): trends hub, rankings, generator, map, form controls (preview branch design/v143)

- Trends hub (/trends): every row of a ranked list carries a bar sized by its own share (`idxBars()` in `dm-next.js`).
  The width is read from the percentage printed in the row, so signed-out pages, where figures are masked, show no bars.
- Rankings: the three headline figures use the serif. Generator: shorter opening so the form is on the first screen.
- Map: the title uses the serif in sentence case, like every other page.
- Drop-down lists on the generator, rankings and price check share one shape (rounded, gold on focus).
- NEXT_V 20261219m. Checked: sweep 90 pages x3 clean; 38 page types at four widths clean; /trends signed in shows 154 bars,
  signed out shows none.

## v144 (19 Dec 2026): home map without venue-name pop-ups (same preview branch, design/v143)

Gordon: "I don't like the venue titles popping up randomly on the home page visual, remove that popping up element but
retain the light map". Removed from `atlas()` in `dm-next.js`: the timer that called out a venue every 2.6 seconds, and
the name shown under the pointer or a tap (with its click-through). Kept: the lights, the city names, the "Open the map"
link. Checked on desktop and phone for 14 seconds, with and without the pointer over the map: no label appears.
NEXT_V 20261219n.

## v145 (19 Dec 2026): scroll story on the home page, 29 more venue descriptions (preview branch design/v145)

- Home, "The dishes people choose": the five course cards become one pinned chart (`story()` in `dm-next.js`, styles in
  `dm-next.css` section v145). As the page scrolls the chart moves from starter to drink and the dream menu fills in
  beside it; the course buttons jump to a course. It reads the labels, bar widths and figures already printed in the
  cards, so it shows nothing new. Reduced motion or no sticky support keeps the cards; the cards stay in the page for
  screen readers and print. It is on the home page, not /quarterly, because /quarterly has no public figures to draw.
- Venue descriptions: 68 of 194 venues with a menu on file now have one (29 added today, read from each venue's own
  site and written in our own words). Not read: The Kinneuchar Inn (site needs scripts), Vinette (site does not say what
  it serves). 126 left.
- Drinks: the 254 menus on file are food menus (no drinks lists), so a drinks price band needs a new read of each
  venue's drinks list. Not started.
- NEXT_V 20261219p. Checked: full build "All built and checked."; sweep 90 pages x3 clean; 38 page types at four widths
  clean; story checked at five scroll positions on desktop and phone.

## v146 (19 Dec 2026): phone home title readable over the light map; 36 more venue descriptions (preview branch design/v146)

- Gordon: "I can't see the word themselves on the homepage on mobile due to the light map". Up to 900px wide the hero
  copy now sits above the map canvas, the title has a soft dark pad behind it, and the canvas is at 62% opacity.
  Desktop is unchanged. CSS only (`dm-next.css`, section v146). NEXT_V 20261219q.
- Venue descriptions: 104 of 194 (36 added). Skipped because the site gave nothing usable: tipo, Alby's, Pablo Eggs Go Bao
  (address redirects), Duck & Waffle (not clear which venue). 90 left.

## v147 (19 Dec 2026): drinks, generator results, map panel, site index (preview branch design/v147)

Gordon, 12:31: "Skip the venue descriptions and focus on the others" (104 of 194 descriptions done; 90 parked).

- Drinks: `tools/drink_recipes.py` holds a typical make-up for each of the 23 drink pages (what it is built on, what else
  is in it, how it is made, the ranges it draws on, allergens for range planning only). `build_generator.py` attaches it
  to each drink, so the generator panel and the dish-page card ("What is in it", partners only) show it. 133 dish and
  drink pages now carry the card (was 110). No price: the menus on file are food menus, so no drink prices have been read.
- Generator results: the answer sentence uses the serif; the share is the lead figure; panels share one corner radius.
- Map: the side panel's figures use the serif. The map tool's layout and behaviour are unchanged.
- Site index (/explore): every list of pages is a two-column grid of tiles from 720px up.
- NEXT_V 20261219r, generator.js 20261219c, dish-layers.js 20261219d.

## v148 (19 Dec 2026): audit of the ingredient conclusions (preview branch audit/v148)

Gordon: "audit and self test the conclusions, for example why is chicken not a popular ingredient".

The test (now part of every build, `res['audit']` in `tools/data/components-rollup.json`): count each ingredient a second
way, using only the words in the guest's answer, and set it beside the recipe count.

Faults found and fixed in `tools/build_components.py`:
1. "Built on" was every ingredient that is not a basic. A burger counted as built on tomato; tiramisu as built on
   chocolate. Tomato ranked third (28.6%) while 5.9% of guests name a tomato dish. Now: the non-basic ingredients among
   the first three of a recipe, and tomato is a basic except where it is the point (tomato salad, bruschetta, pizza).
2. Chicken was undercounted (11.3% counted, 13.4% named): an ingredient named in the answer was not counted when the
   dish's recipe did not carry it. `NAMED` / `named_in()` now credit it, including on dishes too rare to have a recipe.
3. A roast dinner was assumed to be beef. It is now "roast meat".
After the fixes: potato 36.1%, beef 31.9% (was 34.5%), cheese 20.7%, bread 16.1%, pasta 15.5%, chicken 13.4% (was 11.3%).
Still loose, and said so on the page: cheese (+9.9 points over named) and pork (+6.6) partly rest on our recipes.
23% of mains do not state the meat (pasta, pizza, roast dinner, curry, noodles, tacos), so beef and chicken are floors.

Page: a "Read the meats with care" note under the main chart; "The test" with an exhibit in the method part. The rest of
each recipe is labelled "Also in it" everywhere (look-up, dish card, generator), not "Kitchen basics it needs".
Stamps: NEXT_V 20261219t, generator.js 20261219e, dish-layers.js 20261219e, ingredient look-up 20261219b.
