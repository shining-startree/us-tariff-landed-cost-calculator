# DESIGN.md — Tariff Desk

The design system behind [Tariff Desk](https://tariff.starlightweblab.com/),
a landed-cost calculator for importers who buy by the unit.

**Tone.** A customs desk, not a SaaS dashboard. Ledger paper, ink, a stamp. The number is the product:
landed cost per unit, the duty stack behind it, and the price you need to keep a margin. Decoration
exists to make a figure easier to trust, never to replace it.

`styles.css` holds the system, `tariff.css` holds the tool components, `site.js` the page behaviour and
`app.js` the calculator. Everything below is implemented; if a rule here is not in the CSS, the CSS is
wrong.

---

## 1. Tokens — four layers

Components read the semantic layer only, so the palette can change without touching a component rule.

### L0 · Raw palette

| Token | Value | Use |
| --- | --- | --- |
| `--paper-50` | `#FCF9F2` | card surface |
| `--paper-100` | `#F6F1E6` | canvas |
| `--paper-200` | `#EDE5D5` | canvas deep, footer |
| `--paper-300` | `#E2D7C2` | sunken fills |
| `--paper-400` | `#D3C5AB` | base bar, hairline rulers |
| `--ink-950` | `#17130F` | result panel |
| `--ink-900` | `#221C16` | body text, brand tile |
| `--ink-600` | `#564A3C` | secondary text |
| `--ink-500` | `#6E6152` | muted text, MFN segment |
| `--ink-300` | `#A79A87` | disabled, fee segment |
| `--red-700` | `#7E1F17` | Section 232 segment, pressed |
| `--red-500` | `#B23327` | the only accent: stamps, links, active states |
| `--red-100` | `#F4DCD6` | accent soft fill |
| `--green-600` | `#2C6A4E` | healthy margin |
| `--amber-600` | `#A9721A` | caution (reserved) |

One accent (stamp red), one good, one warning. Red is not decoration: in the stack bar it means
"a tariff", which is exactly what the reader must notice.

### L1 · Semantic roles

`--color-canvas`, `--color-surface`, `--color-surface-sunken`, `--color-surface-dark`,
`--color-text`, `--color-text-secondary`, `--color-text-muted`, `--color-text-inverse`,
`--color-accent`, `--color-accent-soft`, `--color-accent-line`, `--color-border`,
`--color-border-strong`, `--color-rule`, `--color-good`, `--color-warn`, `--color-on-accent`.

### L2 · Type scale — six steps, three system families

| Token | Value | Use |
| --- | --- | --- |
| `--type-xs` | `0.74rem` | source lines, captions |
| `--type-sm` | `0.85rem` | helper text, nav |
| `--type-md` | `1rem` | body |
| `--type-lg` | `1.15rem` | card headings |
| `--type-xl` | `clamp(1.34rem, 2.3vw, 1.75rem)` | section headings |
| `--type-2xl` | `clamp(2.05rem, 4.6vw, 3.3rem)` | page title, one per page |

- **Serif** (`Iowan Old Style`, Palatino, Georgia) for display and headings — the ledger voice.
- **Sans** (system UI) for controls and body microcopy — the desk clerk's voice.
- **Mono** (ui-monospace, SF Mono, Menlo, Consolas) for every rate, heading, code and figure that is
  compared column to column. `font-variant-numeric: tabular-nums` everywhere a number changes.

No web fonts. Zero requests to a font CDN.

### L3 · Shape scale — six steps

`--rad-xs: 3px` (swatches, stamps) · `--rad-sm: 5px` · `--rad-md: 7px` (inputs) · `--rad-lg: 10px`
(inner panels) · `--rad-xl: 14px` (cards, result panel) · `--rad-pill: 999px` (buttons, presets, pills).

Money-adjacent things are pills; data surfaces are 7–14px.

### L4 · Elevation — five steps

`--elev-1` inputs and cards · `--elev-2` hovered card · `--elev-3` the result panel · `--elev-4`
reserved for dialogs (unused). Depth comes from a shadow plus a 1px top-light gradient on cards,
not from heavier borders.

---

## 2. Surface

Three fixed layers behind every page, all `pointer-events: none`, `z-index: -1`:

1. **Wash** — two large radial fields (stamp red top-right at 10%, ink blue top-left at 7%).
2. **Ledger rules** — a 30px horizontal rule pattern, masked to fade out by 62% of the viewport, so
   the hero sits on ruled paper and the reading area stays clean.
3. **Grain** — an SVG `feTurbulence` tile at 50% opacity multiplying over the paper, which stops the
   warm gradient from banding.

The header is glass (`rgba(246,241,230,.88)` + blur) and gains a shadow after 6px of scroll.

The result panel is the one dark surface: `#17130F` with a screen-blend grain at 40%, so it reads as
carbon paper under the sheet.

---

## 3. Components

### Buttons
Pills, 11×18px, 0.9rem, 600 weight. Primary is a two-stop red gradient with an inset top highlight;
ghost is transparent with a strong border that darkens on hover; press drops 1px. Focus is a 2px
`--color-accent` ring at 2px offset, never removed.

### Cards
`--rad-xl`, paper surface, 1px border, `--elev-1`, and a 1px top hairline gradient. Hover raises the
shadow one step; nothing translates, because a card that moves under the cursor in a dense tool
feels unstable.

### Inputs
Paper surface, 1px strong border, `--rad-md`, mono figures. Focus swaps the border to the accent and
adds a 3px 13%-alpha halo. Invalid sets `aria-invalid` and a soft red fill; the value is never cleared.
Range inputs are a 4px track filled to the thumb in the accent colour, with an 18px paper thumb.

### Preset chips
A wrap of pills, one per product. Pressed state inverts to ink-on-paper. Selecting one fills the HTS
line, MFN rate and Section 301 category, and the meta row under the strip prints the code, the rate
and the Chapter 99 heading it came from — so the user can check the machine's work.

### Result panel
The loudest object on the page, and it earns it:

- **`$7.07 /unit`** in the sans at 3.5rem / 700 — proportional figures, not a mono grid, because a
  monospace period at display size reads as a space.
- **Composition bar** from goods to landed: goods in ink, freight in paper, tariffs in three reds,
  fees in greys. Every segment carries a tooltip and an `aria-label` sentence on the bar.
- **Ledger rows** — one per line, with the Chapter 99 heading underneath in 0.62rem mono, the rate,
  and the amount right-aligned in tabular figures. Zero lines stay visible but recede.
- **Per $100 of goods** — the same stack normalised to 100, which is the number sellers compare
  across suppliers and origins.
- **Margin block** — retail slider, verdict sentence with margin, markup and break-even.
- **Notes** — generated, not canned: which limit bound the MPF, whether HMF applies, whether the
  second programme replaced the first.

### Print sheet
`@page letter portrait`, 14mm margins, Arial 10.5pt, black on paper. Only `#print-sheet` survives
`@media print`; the calculator, the hero and every section are hidden. The sheet carries the date,
origin, mode, entry type, every line with its heading, the per-unit figure, the margin and the
disclaimer.

### Next-step block (`.next-step`)
The first thing under the calculator, after the form and the result panel. One red-accent-left
block on paper: a mono pill, one bold sentence that says what the number is not (the duty is
charged on the goods value, not on freight), then the two free tools that answer the rest —
freight class and whether the product page is quotable. Buttons are primary + ghost, the fine
print repeats the "not a ruling" caveat, and `.ns-lab` carries the secondary links. No price, no
badge, no urgency.

### 404
A stamp mascot drawn in line art, a gradient "404", six direct links, `noindex,follow`.

---

## 4. Motion

| Effect | Duration | Property |
| --- | --- | --- |
| Hero entrance (eyebrow → h1 → lede → chips) | 0.6s, 70ms stagger | opacity, translateY(14px) |
| Scroll reveal (sections, cards) | 0.55s | opacity, translateY(14px) |
| Stack segment widths | 0.45s | flex-grow |
| Header shadow | 0.25s | box-shadow |
| Card hover | 0.2s | box-shadow |

Only `transform`, `opacity`, `box-shadow` and flex widths animate; the working area of the calculator
never moves. `prefers-reduced-motion: reduce` disables the entrance, the reveal and every transition,
so the page renders in its final state on first paint.

---

## 5. Data honesty — design constraints, not copy notes

1. **Every rate shows its heading.** MFN prints "HTSUS General column"; Section 301 prints
   `9903.88.15`; the forced-labor line prints the origin's own heading (`9903.05.31` for China).
2. **The binding limit is named.** When MPF sits at $34.58 the note says the floor binds and gives
   the value at which it stops binding.
3. **Replacement is not stacking.** A Section 232 good shows 0% forced labor and a note saying why.
   A capped origin (Japan) shows 9.1%, not 12.5%, with the arithmetic in the note.
4. **No zero is silent.** Lines that do not apply are visible and muted, never hidden.
5. **The estimate is said out loud** above the result actions, and again on the print sheet.
6. **Presets are dated.** The strip says "rates verified · HTSUS 2026 Rev 23" and every preset names
   a statistical line a reader can look up.

---

## 6. Accessibility

- Body text `#221C16` on `#F6F1E6` ≈ 14:1; muted `#6E6152` ≈ 5.6:1; the accent is used for large
  text, borders and fills, never 12px body copy on paper.
- Focus is always visible, on every control including the ranges and `<summary>` rows.
- The stack bar is `role="img"` with a full sentence in `aria-label`; the same information exists as
  text in the ledger rows.
- Result changes are announced: `#notes`, `#margin-verdict` and `#status` are live regions.
- Keyboard order follows visual order: presets → shipment → duties → fees → result → actions.
- Colour never carries meaning alone: the legend prints names, rates and headings.

---

## 7. Performance budget

| Item | Limit | Current |
| --- | --- | --- |
| JavaScript, all files, unminified | ≤ 70 KB | core 19.7 + app 18.8 + site 1.3 ≈ 40 KB (index page) |
| CSS | ≤ 50 KB | styles 19 + tariff 21 ≈ 40 KB |
| External requests | 0 | 0 (no fonts, no analytics, no CDN) |
| Images in the layout | 0 | 0 (SVG mark inline) |
| LCP | ≤ 2.5s on mobile 4G | static HTML, two CSS files, deferred JS |

---

## 8. Do and don't

**Do**
- Show the heading next to the rate. A rate without its Chapter 99 line is a rumour.
- Put the per-unit figure first, the shipment total second.
- Let the stack bar carry the "why is it so much" question — a bar answers it faster than a table.
- Bump `?v=` on CSS/JS when they change (GitHub Pages caches for 10 minutes).

**Don't**
- Don't add a second accent colour, gradient text in body copy, or a dark-mode toggle.
- Don't animate layout, tables or the ledger rows.
- Don't hide a zero line; mute it.
- Don't claim a binding rate, a classification or an AD/CVD amount.
- Don't use brand marks or logos from the design references this system learned from.

---

## 9. Lineage

The token architecture follows the public design-system write-ups collected in
`VoltAgent/awesome-design-md` (MIT): the four-layer token stack, the six-step type and radius scales,
and the rule that components read semantics rather than raw values. No code, brand name, logo or asset
from those companies is used or reproduced. The customs-desk language — ledger rules, stamp, carbon
panel, mono figures — is original to this site.

---

*Last revised 2026-12-10 — design system v1.*
