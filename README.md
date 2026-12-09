# Tariff Desk — US import tariff & landed cost calculator

A free, static calculator for US importers: MFN duty plus Section 301 China lists, the 2024-review
rates, the Section 301 forced-labor duty, Section 232, MPF, HMF and brokerage, expressed as a landed
cost per unit and a break-even retail price.

Live: https://shining-startree.github.io/us-tariff-landed-cost-calculator/

## Structure

    index.html                      landed cost calculator
    air-vs-ocean/index.html         air vs ocean break-even
    mpf-hmf/index.html              MPF & HMF calculator + fee curve
    guides/                         four guides + index
    about.html privacy.html contact.html 404.html
    core.js                         rates and arithmetic (the only source of truth)
    app.js air.js fees.js           UI per tool
    site.js                         header, reveal, year
    styles.css tariff.css           design system + tool components
    build/                          Python generator for every HTML page
    tests/calc.test.js              49 assertions against hand-worked examples

## Editing a rate

1. Change it in `core.js` (rates, limits, presets, origin table).
2. Run `python3 tests/run_tests.py` — every assertion is a hand calculation.
3. Update `DATA_DATE` in `core.js` and `build/site.py`, then `python3 build/build.py`.
4. Bump `?v=` on the CSS/JS links in `build/site.py` (GitHub Pages caches for 10 minutes).

## Sources

HTSUS 2026 Revision 23 (USITC) · USTR notices 91 FR 47318, 91 FR 64212, 91 FR 72610 ·
CBP Dec. 25-10 (90 FR 34665) and Dec. 26-14 (91 FR 48398) · 19 CFR 24.23, 24.24, 10.151 ·
*Learning Resources, Inc. v. Trump* (2026) and Executive Order 14389.

Not legal, classification or brokerage advice.
