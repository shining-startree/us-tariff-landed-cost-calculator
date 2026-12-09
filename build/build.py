"""Build every file of the Tariff Desk site.

    python3 build/build.py

Writes the HTML pages next to the assets, plus sitemap.xml, robots.txt,
llms.txt and llms-full.txt. No templating engine, no build cache: run it
twice and nothing changes.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import tshell
import gen_main
import gen_guides

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = tshell.BASE
DATE = tshell.DATA_DATE

PAGES = [
    ("", "1.0", "hourly"),
    ("air-vs-ocean/", "0.9", "monthly"),
    ("mpf-hmf/", "0.9", "monthly"),
    ("guides/", "0.8", "monthly"),
    ("guides/2026-duty-stack.html", "0.8", "monthly"),
    ("guides/de-minimis-2026.html", "0.8", "monthly"),
    ("guides/mpf-hmf-explained.html", "0.8", "monthly"),
    ("guides/section-301-lists.html", "0.8", "monthly"),
    ("about.html", "0.5", "yearly"),
    ("contact.html", "0.4", "yearly"),
    ("privacy.html", "0.3", "yearly"),
]

SITEMAP = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
    f'  <url>\n    <loc>{BASE}/{p}</loc>\n    <lastmod>{DATE}</lastmod>\n'
    f'    <changefreq>{freq}</changefreq>\n    <priority>{prio}</priority>\n  </url>\n'
    for p, prio, freq in PAGES
) + "</urlset>\n"

ROBOTS = f"""User-agent: *
Allow: /

# AI and answer-engine crawlers are welcome: the whole point is that the
# numbers can be read, cited and checked.
User-agent: GPTBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: CCBot
Allow: /

Sitemap: {BASE}/sitemap.xml
"""

LLMS = f"""# Tariff Desk

> A free US import tariff and landed-cost calculator for e-commerce sellers, built on HTSUS
> 2026 Revision 23 and the Chapter 99 notices in force on {DATE}. No account, no upload, no cap.

Tariff Desk turns a supplier price, a country of origin and a product category into the landed cost
of one unit: MFN duty, Section 301 China list duty, Section 301 forced-labor duty, Section 232, the
Merchandise Processing Fee, the Harbor Maintenance Fee, brokerage — then the retail price needed for
a given margin. All arithmetic runs in the browser.

## Tools

- [{BASE}/]({BASE}/): landed cost calculator, per unit, with the full 2026 duty stack and a margin simulator.
- [{BASE}/air-vs-ocean/]({BASE}/air-vs-ocean/): air versus ocean break-even per unit, including carrying cost.
- [{BASE}/mpf-hmf/]({BASE}/mpf-hmf/): MPF and HMF with the FY2026 and FY2027 limits and a fee curve.

## Guides

- [{BASE}/guides/2026-duty-stack.html]({BASE}/guides/2026-duty-stack.html): how MFN, 301, 232 and the forced-labor duty stack or replace each other.
- [{BASE}/guides/de-minimis-2026.html]({BASE}/guides/de-minimis-2026.html): the end of the $800 exemption on 24 June 2026 and what replaced it.
- [{BASE}/guides/mpf-hmf-explained.html]({BASE}/guides/mpf-hmf-explained.html): 0.3464% with a floor and a ceiling, and the 0.125% that only applies at sea.
- [{BASE}/guides/section-301-lists.html]({BASE}/guides/section-301-lists.html): finding an 8-digit subheading in the USITC China Tariffs list.

## Rates in force (checked {DATE})

- MPF 0.3464% of customs value; FY2027 formal-entry floor $34.58 (≤ $9,984) and ceiling $670.86 (≥ $193,665); informal entry, automated: $2.77.
- HMF 0.125% of cargo value, ocean arrivals only.
- Section 301 China: List 1/2/3 +25%, List 4A +7.5%; 2024 review +25% to +100% on listed strategic products (batteries, magnets 25% from 1 Jan 2026).
- Section 301 forced labor (from 24 July 2026): +10% or +12.5% on 60 economies; China 12.5% (9903.05.31); capped for the EU, Taiwan, Japan, Korea and Switzerland; Section 232 goods exempt.
- Section 232: metals 50% of full customs value, Annex I-B derivatives 25%, Annex III 15% combined cap, vehicles 25%, semiconductors 25%, patented pharmaceuticals 100%, lumber 10%, furniture 25%.
- De minimis: the $800 Section 321 exemption is suspended for all modes since 24 June 2026.
- IEEPA reciprocal and trafficking tariffs: struck down 20 February 2026, collection ended 24 February 2026.

## About

- [{BASE}/about.html]({BASE}/about.html): sources for every rate, and what the site does not do.
- [{BASE}/contact.html]({BASE}/contact.html): rate corrections.
- Publisher: Tariff Desk, an independent free-tools project.
"""

LLMS_FULL = LLMS + """
## How each line is calculated

customs value = supplier price per unit x units
MFN duty = customs value x MFN rate
Section 301 China = customs value x list rate (goods of China only)
Section 232 = customs value x 232 rate (full customs value since 6 April 2026; 15% Annex III rate caps MFN + 232 together)
Section 301 forced labor = customs value x rate, except: zero when a Section 232 duty applies, and capped economies get max(0, cap - MFN)
MPF = 0.3464% of customs value, clamped to the fiscal-year floor and ceiling on a formal entry; flat $2.77 on an automated informal entry
HMF = 0.125% of customs value when the cargo arrives by sea
landed cost = customs value + freight + insurance + all duties + MPF + HMF + brokerage + other fees
landed cost per unit = landed cost / units
break-even retail price = landed cost per unit
margin = (retail x units - landed cost) / (retail x units)

## Limits

Estimates only. Classification, valuation and admissibility are determined by CBP on entry. AD/CVD,
partner-agency fees, exams, bonds and demurrage are excluded. Freight rates are inputs, not quotes.
"""

README = """# Tariff Desk — US import tariff & landed cost calculator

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
"""


def main():
    written = []

    def write(rel, content):
        path = ROOT / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        written.append(rel)

    gen_main.build(write)
    gen_guides.build(write)

    write("sitemap.xml", SITEMAP)
    write("robots.txt", ROBOTS)
    write("llms.txt", LLMS)
    write("llms-full.txt", LLMS_FULL)
    write("README.md", README)
    write(".nojekyll", "")

    print(f"wrote {len(written)} files")
    for w in written:
        print("  ", w)


if __name__ == "__main__":
    main()
