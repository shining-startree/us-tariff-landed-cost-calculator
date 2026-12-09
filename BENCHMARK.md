# BENCHMARK — US import duty & landed cost calculators

Researched 2026-12-10. Question: what do the top-ranking US duty/landed-cost calculators give an
e-commerce seller, and where is the gap a free, no-login tool can own?

Sites reviewed: SimplyDuty, Freightos, Stable Software's free tariff calculator, Argents' import
duty calculator, Flexport's Tariff Simulator, Borderless, Allied CHB, LandedFees (and its 2026
comparison table of nine tools). Rates below are as published on those pages on the review date.

---

## 1. What each one does

### SimplyDuty — import duty calculator
- Flow: pick import/export country → type a product → pick from an HS list → weight → duty.
- Free tier is capped at **5 calculations per day**; more needs a paid plan.
- Shows duty only; no MPF/HMF line, no per-unit landed cost, no margin.
- 2025–26 tariff overlay is handled through a separate "reciprocal tariff updates" page, not in
  the calculator flow.

### Freightos — import duty calculator + landed cost
- Freight marketplace first: freight rate calculator, container tab, carrier tenders.
- Duty calculator is a second step; its own page still says the estimate **does not include the
  2025 tariffs** (updated 2026-11-30), which tells you how far behind a marketplace calculator
  can be on Chapter 99.
- Value: combines a real freight number with a duty number. Weakness: two tools, no per-unit
  unit-economics view, capped lookups.

### Stable Software — free tariff & landed cost calculator
- Enter HTS code + origin + customs value → Column 1, Section 301 list, Section 301 forced
  labor (12.5% example), MPF 0.3464%, HMF 0.125%, total and "duty rate % of customs value".
- Free, no login, unlimited. Explicit that landed cost here excludes freight and insurance.
- Closest on **accuracy of the 2026 stack**; but it is a broker-style duty estimator: no units,
  no per-unit cost, no retail price, no margin, no comparison. Requires the user to know a
  10-digit HTS code — the hardest part for a seller.

### Argents — import duty calculator (licensed broker)
- HTS or product search, origin, units, cost per unit, **sale price**, freight → duty stack
  (MFN, 301, 232, MPF, HMF) and **margin per unit**, plus a 3-origin side-by-side.
- Closest on e-commerce unit economics. Gated: "after a few calculations it asks for an email so
  a broker can follow up". Lead generation for the brokerage.

### Flexport — Tariff Simulator
- Product/HTS search, value, origin, mode → duty broken down by tariff type.
- 10 HTS lookups without an account; Pro on sign-in. Updates within 48h with a public changelog.

### Borderless — tariff simulator
- 10-digit line, 301/232/122 stacked "the way CBP calculates them", AD/CVD flags, 5 free
  lookups then a verified email. Says out loud when it cannot compute a number.

### Allied CHB — tariff calculator
- Base + 301 + 232 + 122 + Chapter 99, MPF, HMF, landed cost; 20 calculations/day anonymous,
  50 with email; entry dates from 2026-06-08 only.

### LandedFees — calculator + tracker (paid)
- The most complete: 8-lane duty stack, per-line primary-source citations, compare 3–6 origins,
  AD/CVD lookup, bulk CSV on the paid plan ($149/mo or $1,200 lifetime). Free calculator is
  unlimited and anonymous; the tracker pages are the SEO surface.

---

## 2. Feature matrix (what the leaders actually ship)

| Capability | SimplyDuty | Freightos | Stable | Argents | Flexport | Borderless | Allied | LandedFees | **Ours** |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No login, no cap | ✗ (5/day) | ✗ | ✓ | ✗ (email) | ✗ (10) | ✗ (5) | ✗ (20/day) | ✓ | **✓** |
| Works without an HTS code | ✗ | ✗ | ✗ | partial | ✗ | ✗ | ✗ | ✗ | **✓ (15 verified product presets)** |
| Section 301 China lists 1–4A | ✗ | partial | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | **✓ + 2024-review rates** |
| Section 301 forced labor (Jul 2026) | ✗ | ? | ✓ | ✗ | ? | ✓ | ? | ✓ | **✓ by origin, 60 economies** |
| Section 232 by product family | ✗ | ✗ | metals only | ✓ | ✓ | ✓ | ✓ | ✓ | **✓ 8 families + custom** |
| MPF min/max with FY2027 thresholds | ✗ | ✗ | ✓ | ✓ | ✓ | ? | ✓ | ✓ | **✓ + informal $2.77 branch** |
| HMF ocean-only toggle | ✗ | ✗ | ✓ | ✓ | ✓ | ? | ✓ | ✓ | **✓** |
| Per-unit landed cost | ✗ | partial | ✗ | ✓ | ✗ | ✗ | ✗ | partial | **✓** |
| Margin / break-even retail price | ✗ | ✗ | ✗ | ✓ (gated) | ✗ | ✗ | ✗ | ✗ | **✓ free** |
| Visual duty stack + before/after | ✗ | ✗ | ✗ | ✗ | partial | ✗ | ✗ | partial | **✓** |
| Air vs ocean break-even tool | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | **✓** |
| Printable one-page summary | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | **✓** |
| Cited primary sources on the page | ✗ | ✗ | partial | partial | ✗ | partial | partial | ✓ | **✓** |

`?` = could not be confirmed from the public page on the review date.

---

## 3. What the top pages do well (worth copying, not inventing)

1. **Stack, don't total.** Every serious calculator now shows each layer on its own line with its
   Chapter 99 heading. A single "duty: 36.5%" number is treated as a toy.
2. **Say the limits out loud.** Flexport/Borderless/Argents all state that classification
   decides, that AD/CVD is excluded, and that the number is an estimate. That honesty is a
   trust feature, not a disclaimer to hide in a footer.
3. **Date the data.** "As of HTSUS 2026 Rev 23", "effective Oct 1, 2026", "entry dates from
   Jun 8, 2026". Users have been burned by silent changes.
4. **Origin comparison wins deals.** Argents' 3-country side-by-side and LandedFees' 3–6 origin
   compare exist because the first question after "how much" is "from where instead".
5. **Free, unlimited, anonymous is the differentiator** against marketplace/lead-gen tools.

## 4. What they all get wrong or skip

- **They start with an HTS code.** A Shopify seller with a supplier invoice does not know their
  10-digit line. Presets that say "Bluetooth speaker → 8518.22.00 → Free + List 4A 7.5%" remove
  the hardest step and are verifiable against USITC in one click.
- **No unit economics.** Landed cost is reported per shipment; sellers price per unit. Only
  Argents converts to margin, and only after an email.
- **The 2026 changes are half-covered.** De minimis is gone (June 24, 2026) and the forced-labor
  Section 301 duty started July 24, 2026 — most calculators either omit both or bury them.
- **No visual.** A table of six lines is not how a person understands that tariffs now equal
  their product cost.
- **Ugly, template-looking pages.** All of them are unstyled Bootstrap or a marketplace widget.

## 5. Our position

> **Tariff Desk** — the 2026 landed-cost calculator for people who buy 500 units, not people who
> file a 7501.

Differentiators, in priority order:
1. **Product-first, code-optional.** 15 presets verified against HTSUS 2026 Rev 23 general rates
   and the USITC China Tariffs list (last updated 2026-07-28). Pick a product; the rate, the
   Section 301 list and the heading are filled in and shown with the code so it can be checked.
2. **Per-unit economics, free.** Landed cost per unit, landed multiple, margin and break-even
   retail price — no email wall.
3. **The full 2026 stack, including what others skip:** the forced-labor 301 duty by origin
   (10%/12.5%, capped for EU/JP/KR/CH/TW), 232 replacing rather than stacking with it, the
   2024-review battery/semiconductor rates, MPF at FY2027 min $34.58 / max $670.86, informal
   entry at $2.77, HMF on ocean only.
4. **Two tools nobody else has:** an air-vs-ocean break-even calculator and an MPF/HMF curve.
5. **Editorial craft.** A customs-desk look — ledger paper, ink, one stamp-red accent — instead
   of a dashboard template. Print sheet for the PO negotiation.

What we deliberately do **not** do: file entries, classify for you, quote AD/CVD, or claim a
binding rate. Every result carries the disclaimer and the source lines, like the leaders do.
