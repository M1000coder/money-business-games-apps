# Wave 4 — Test report

Command: `python3 tools/build.py && node tools/test.mjs`

Result: **1004 passed, 0 failed** (40 apps).

Per app the suite checks: doctype/viewport/lang, skip link, aria-live,
visible focus, responsive breakpoint, reduced motion, localStorage key,
JSON/CSV export + JSON import controls, no external scripts/styles/images,
only whitelisted API hosts (Frankfurter, Open Library) and no `fetch` at all
in fully-local apps, anonymisation (no personal identifiers), minimum
substance, script loads headlessly, the app's own engine test (`Core.test`,
with hand-computed expected values), `compute(sample)` smoke test, and a
persistence JSON round-trip.

Extra manual checks:
- No slug overlap with wave 1 / wave 2; catalogue index links: 40/40 resolve.
- Sudoku hard generation (24 clues, unique solution verified): ~190 ms.
- Optional APIs reached server-side on 2026-12-23 (Frankfurter returned a
  dated EUR→USD reference rate; Open Library ISBN endpoint returned 200).
  Browser CORS was not retested live; both integrations are button-triggered
  with manual offline fallback, so failure degrades gracefully.

Not verified: real-browser/iPhone rendering and touch interaction (no live
browser in this environment). Open `index.html` on a phone to confirm.
