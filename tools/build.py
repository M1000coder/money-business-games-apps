#!/usr/bin/env python3
"""Build Wave 4: 40 standalone offline HTML apps (money / business+dev / games)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from framework import render_app
import apps_money, apps_business, apps_games

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALL = apps_money.APPS + apps_business.APPS + apps_games.APPS
assert len(ALL) == 40, len(ALL)
slugs = [a["slug"] for a in ALL]
assert len(set(slugs)) == 40, "duplicate slugs"

manifest_apps = []
for i, app in enumerate(ALL, 1):
    app = dict(app)
    app["storage_key"] = f"wave4-{app['slug']}-v1"
    fname = f"{i:02d}-{app['slug']}.html"
    html = render_app(app)
    with open(os.path.join(ROOT, "apps", fname), "w", encoding="utf-8") as f:
        f.write(html)
    manifest_apps.append({
        "n": i, "slug": app["slug"], "title": app["title"], "family": app["family"],
        "tagline": app["tagline"], "file": f"apps/{fname}",
        "storage_key": app["storage_key"], "icon": app["icon"], "hue": app["hue"],
        "optional_api": app.get("optional_api"), "bytes": len(html.encode()),
    })

manifest = {
    "name": "Wave 4 — Money, Business & Games (40 free offline apps)",
    "version": "1.0.0", "licence": "MIT", "count": 40,
    "families": {"Money & shopping": 12, "Business & dev": 13, "Games & leisure": 15},
    "principles": ["100% free, no account, no ads", "offline, local-first (localStorage)",
                   "import/export JSON + CSV", "no real money moves, no gambling, no scraping",
                   "financial tools are educational estimates with visible hypotheses"],
    "apps": manifest_apps,
}
with open(os.path.join(ROOT, "manifest.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)

cards = "\n".join(
    f'<a class="card" href="{a["file"]}" data-search="{a["title"].lower()} {a["family"].lower()} {a["tagline"].lower()}">'
    f'<span class="ico" style="background:hsl({a["hue"]} 75% 45%)">{a["icon"]}</span>'
    f'<strong>{a["n"]:02d}. {a["title"]}</strong><small>{a["family"]}</small><p>{a["tagline"]}</p></a>'
    for a in manifest_apps)
index = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Wave 4 — 40 free offline apps: money, business &amp; games</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;font:16px/1.55 system-ui,sans-serif;background:#f4f6fb;color:#17203a}}
.wrap{{max-width:1100px;margin:auto;padding:1rem}}
header{{background:linear-gradient(120deg,#1d4ed8,#9333ea);color:#fff;padding:2rem 1rem}}
input[type=search]{{width:100%;padding:.8rem 1rem;border-radius:12px;border:1px solid #dbe2f0;font:inherit;margin:1rem 0}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:1rem}}
.card{{background:#fff;border:1px solid #dbe2f0;border-radius:16px;padding:1rem;text-decoration:none;color:inherit;display:block}}
.card:hover{{box-shadow:0 6px 20px #0002}}.card small{{display:block;color:#5a6a8a}}
.ico{{display:inline-flex;width:44px;height:44px;border-radius:12px;align-items:center;justify-content:center;font-size:1.4rem;margin-bottom:.5rem}}
:focus-visible{{outline:3px solid #9333ea;outline-offset:2px}}
@media(max-width:820px){{.grid{{grid-template-columns:1fr}}}}
@media(prefers-reduced-motion:reduce){{*{{transition:none!important}}}}
</style></head><body>
<header><div class="wrap"><h1>Wave 4 — Money, Business &amp; Games</h1>
<p>40 free, offline, standalone apps. No account, no ads, no real money, no gambling.
Open any file directly in a browser; data stays on your device, exportable as JSON/CSV.</p></div></header>
<main class="wrap">
<label for="q">Search the catalogue</label>
<input type="search" id="q" placeholder="e.g. loan, sudoku, margin, rota…">
<div class="grid" id="grid">
{cards}
</div>
<p id="empty" hidden>No app matches your search.</p>
</main>
<footer class="wrap"><p>MIT licence. Financial tools are educational estimates with visible hypotheses — not financial advice.
Optional free APIs (Frankfurter, Open Library) only run on button press, with manual offline fallback.</p></footer>
<script>
const q=document.getElementById("q"),cards=[...document.querySelectorAll(".card")];
q.addEventListener("input",()=>{{const v=q.value.toLowerCase();let shown=0;
 cards.forEach(c=>{{const ok=c.dataset.search.includes(v);c.style.display=ok?"":"none";if(ok)shown++;}});
 document.getElementById("empty").hidden=shown>0;}});
</script></body></html>
"""
with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
    f.write(index)

rows = "\n".join(
    f'| {a["n"]} | [{a["title"]}]({a["file"]}) | {a["family"]} | {a["tagline"]} |'
    for a in manifest_apps)
readme = f"""# Wave 4 — Money, Business & Games (40 free offline apps)

Forty standalone HTML apps. Each file works on its own: open it in any modern
browser, online or offline. No account, no ads, no tracking, no build step.

## Principles

- **100% free, MIT licence.** Copy, adapt, redistribute.
- **Local-first:** data lives in your browser (`localStorage`), exportable and
  re-importable as JSON; results export as CSV. Print-friendly.
- **No real money, no gambling, no scraping.** Financial tools are educational
  estimators with every hypothesis visible and editable — not financial,
  tax or legal advice, and they recommend no product.
- **Optional free APIs only on button press**, with manual offline fallback:
  Frankfurter (daily reference exchange rates, MIT, no key) in Currency Fee
  Lab; Open Library (no key) ISBN lookup in Collection Catalog.
- **Accessible & responsive:** skip link, visible focus, aria-live results,
  reduced-motion support, dark/light theme, works on phones.

## Catalogue

| # | App | Family | What it does |
|---|-----|--------|--------------|
{rows}

## Run

Open `index.html` for the searchable catalogue, or any file in `apps/`
directly. To rebuild from source: `python3 tools/build.py`.
Tests: `node tools/test.mjs` (structure, accessibility markers, offline
purity, anonymisation, and each app's real engine test).

## Honest limits

- A single HTML file cannot move real money, send email, sync between users
  or provide live market data — and none of these apps pretends to.
- Tax/salary/retirement figures depend entirely on the hypotheses entered;
  official simulators and professionals remain the reference.
- Chess Puzzles is a mate-in-one teaching set, not a chess engine.
- Sudoku generation guarantees a unique solution; hard grids may take a
  moment to generate on slow phones.
"""
with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as f:
    f.write(readme)

licence = """MIT License

Copyright (c) 2026 Wave 4 contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
with open(os.path.join(ROOT, "LICENSE"), "w", encoding="utf-8") as f:
    f.write(licence)
print(f"Built 40 apps, index, manifest, README, LICENSE in {ROOT}")
