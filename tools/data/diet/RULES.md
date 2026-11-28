# Dietary check rules (Dream Menu)

For each venue in your batch, find its reputation for four diets: vegan (vg), vegetarian (v), gluten free (gf), halal (h).
Score each 0, 1 or 2:
- 2 = DEDICATED: fully vegan / fully vegetarian (meat-free) / 100% gluten-free kitchen or Coeliac UK GF-accredited / fully halal (all meat halal, or halal-certified).
- 1 = GOOD OPTIONS: a clear, well-reviewed reputation for that diet: separate menu or clearly labelled range praised in reviews, listed in a reputable guide for that diet (HappyCow, Coeliac UK venue guide, Atly/Find Me Gluten Free with good ratings, Zabihah verified, a newspaper/guide "best vegan/GF/halal" list), or the venue's own site says it caters properly (e.g. dedicated GF fryer, separate vegan menu, "halal chicken").
- 0 = no clear evidence, or only one token dish. Do NOT infer from cuisine alone (an Indian restaurant is not automatically halal; a salad bar is not automatically vegan).
Rules:
- vegan 2 implies vegetarian 2. A vegan score of 1 usually means vegetarian at least 1.
- Every non-zero score needs at least one source URL you actually saw in a search result or fetched page.
- Be conservative. Wrong "gluten free" labels can make coeliacs ill: give gf=2 only for 100% GF or Coeliac UK accredited, gf=1 only with clear coeliac-aware evidence.
- If the venue is permanently closed, set "closed": true.
- Bars, shops and bakeries count too; score what they serve.
- One search per venue is usually enough, e.g.  "<name>" <town> vegan gluten free halal . Add a second search only for well-known venues where the first is unclear. Use WebSearch (mode "standard"); WebFetch only if really needed. Do not use the shell to reach websites.

Write ONE JSON file, a list with one object per venue in your batch, in the same order:
{"i": "<venue id>", "vg": 0, "v": 0, "gf": 0, "h": 0, "src": [{"d": "vg|v|gf|h", "t": "short source label", "u": "https://..."}], "note": "max 15 words, plain English, no em dashes", "closed": false}
Return only a one-line summary in your final message (how many venues scored above 0 for each diet).
