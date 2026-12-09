"""Generates index.html, the two secondary tools, about/privacy/contact/404."""
import json
from tshell import page, link, url, BASE, DATA_DATE, JS_VERSION

# ---------------------------------------------------------------- index

INDEX_JSONLD = """<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "SoftwareApplication",
  "name": "Tariff Desk — US Import Tariff & Landed Cost Calculator",
  "url": "__B__/",
  "description": "A free calculator that turns a supplier price, a country of origin and a Section 301 or 232 category into per-unit landed cost, the full duty stack, and the retail price you need for a given margin.",
  "applicationCategory": "BusinessApplication",
  "applicationSubCategory": "Import duty and landed cost calculator",
  "operatingSystem": "Any (runs in a web browser)",
  "browserRequirements": "Requires JavaScript",
  "isAccessibleForFree": true,
  "inLanguage": "en",
  "offers": { "@type": "Offer", "price": "0", "priceCurrency": "USD" },
  "featureList": [
    "Landed cost per unit from supplier cost, freight, insurance and brokerage",
    "MFN duty plus Section 301 China lists, the 2024 review rates, the Section 301 forced-labor duty and Section 232",
    "Merchandise Processing Fee at the FY2027 minimum of $34.58 and maximum of $670.86",
    "Harbor Maintenance Fee on ocean cargo only",
    "Margin and break-even retail price at any retail price",
    "Stacked duty chart, cost per $100 of goods, printable one-page summary",
    "15 product presets with verified HTSUS rates; no account and no upload"
  ],
  "publisher": { "@type": "Organization", "name": "Tariff Desk", "url": "__B__/about.html" }
}
</script>
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [
    {
      "@type": "Question",
      "name": "What is landed cost per unit?",
      "acceptedAnswer": { "@type": "Answer", "text": "Everything you pay to get one sellable unit into your hands, divided by the number of units: the supplier price, freight, insurance, every duty and trade-remedy tariff, the CBP user fees, brokerage and any other entry cost. It is the number you price against, not the supplier invoice." }
    },
    {
      "@type": "Question",
      "name": "Does this calculator replace a customs broker?",
      "acceptedAnswer": { "@type": "Answer", "text": "No. It estimates the duty stack and the fees from published rates so you can price a purchase order before you commit. Classification, valuation, admissibility and any anti-dumping or countervailing deposit are decided by CBP on entry, and a licensed broker should confirm the line you file." }
    },
    {
      "@type": "Question",
      "name": "Why is Section 301 charged on my product when my supplier says there is no tariff?",
      "acceptedAnswer": { "@type": "Answer", "text": "Suppliers usually quote the Column 1 MFN rate, which is often low or zero, and leave out the Chapter 99 duties. Goods of China on Lists 1 to 3 pay an additional 25% and List 4A an additional 7.5%, stacked on top of the MFN rate. Since 24 July 2026, 60 economies also pay a Section 301 forced-labor duty of 10% or 12.5%, China included. A 0% MFN rate can therefore land at 37.5% or more." }
    },
    {
      "@type": "Question",
      "name": "Can I still ship under $800 duty free?",
      "acceptedAnswer": { "@type": "Answer", "text": "No. CBP indefinitely suspended the Section 321 de minimis exemption for shipments of $800 or less arriving by every mode, effective 24 June 2026. Low-value shipments now need formal or informal entry and pay the same duties as any other import, plus the entry fee: $2.77 for an automated informal entry or the $34.58 MPF minimum for a formal one." }
    },
    {
      "@type": "Question",
      "name": "Why is my MPF $34.58 and not 0.3464% of the value?",
      "acceptedAnswer": { "@type": "Answer", "text": "The Merchandise Processing Fee is 0.3464% of the customs value with a floor and a ceiling that CBP adjusts every October. For fiscal year 2027 the floor is $34.58, which applies to any formal entry valued at $9,984 or less, and the ceiling is $670.86, which applies at $193,665 and above. Between those two points the fee is the straight percentage." }
    },
    {
      "@type": "Question",
      "name": "Do I pay HMF on air freight?",
      "acceptedAnswer": { "@type": "Answer", "text": "No. The Harbor Maintenance Fee of 0.125% applies to commercial cargo arriving at a US seaport. Air and express courier shipments do not pay it, which is one of the few real cost differences between the modes at the entry level." }
    },
    {
      "@type": "Question",
      "name": "Do Section 232 and Section 301 stack?",
      "acceptedAnswer": { "@type": "Answer", "text": "Section 232 stacks on the MFN rate and on the Section 301 China list duty, but goods under the Section 232 headings are exempt from the Section 301 forced-labor duty (heading 9903.05.90). So a Chinese steel article pays MFN plus any China list duty plus 50%, and no forced-labor 12.5%." }
    },
    {
      "@type": "Question",
      "name": "Is it cheaper to move my sourcing to Vietnam?",
      "acceptedAnswer": { "@type": "Answer", "text": "Often, but not by as much as the headline suggests. Vietnam pays no Section 301 China list duty, yet it does pay the 12.5% forced-labor duty, and its MFN rates are the same as China's. Run both origins through the calculator with your real unit cost, freight and MOQ before you move a purchase order." }
    }
  ]
}
</script>
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  "itemListElement": [
    { "@type": "ListItem", "position": 1, "name": "Landed Cost Calculator", "item": "__B__/" }
  ]
}
</script>""".replace("__B__", BASE)


def index_body():
    return f"""<section class="hero">
  <div class="wrap">
    <p class="eyebrow">US import duty · Section 301 · 232 · MPF · HMF</p>
    <h1>What does one unit actually <em>land</em> at?</h1>
    <p class="lede">
      Enter the supplier price, the country of origin and the trade-remedy category. Tariff Desk stacks
      the <strong>MFN rate, Section 301, Section 232 and the CBP fees</strong> the way an entry is
      liquidated, then gives you the landed cost of a single unit and the retail price you need to keep
      your margin. Built on HTSUS 2026 Revision 23 — no account, no upload, no cap.
    </p>
    <ul class="chips" role="list">
      <li>15 verified product presets</li>
      <li>2026 duty stack</li>
      <li>Per-unit landed cost</li>
      <li>Margin &amp; break-even</li>
      <li>One-page print sheet</li>
    </ul>
  </div>
</section>

<section class="tool" id="tool">
  <div class="wrap">
    <div class="card preset-card">
      <div class="preset-head">
        <h2>Start from a product</h2>
        <span>rates verified · HTSUS 2026 Rev 23</span>
      </div>
      <div class="presets" id="presets" role="group" aria-label="Product presets"></div>
      <p class="preset-meta" id="preset-meta" aria-live="polite">
        Pick a product to fill in its HTS line, MFN rate and Section 301 category — or set every field yourself below.
      </p>
    </div>

    <div class="tool-layout">
      <form class="card calc-form" id="calc-form" novalidate autocomplete="off">
        <fieldset class="form-group">
          <legend><span class="n">1</span> The shipment</legend>
          <div class="grid-2">
            <div class="field">
              <label for="unit-cost">Supplier price per unit</label>
              <div class="input-wrap has-prefix"><span class="prefix">$</span>
                <input id="unit-cost" type="number" min="0" step="0.01" value="4" inputmode="decimal">
              </div>
              <span class="field-hint">What you pay the factory, FOB.</span>
            </div>
            <div class="field">
              <label for="qty">Units in the shipment</label>
              <div class="input-wrap"><input id="qty" type="number" min="0" step="1" value="500" inputmode="numeric"><span class="unit">pcs</span></div>
              <span class="field-hint">One purchase order, one entry.</span>
            </div>
            <div class="field">
              <label for="freight">Freight to the US</label>
              <div class="input-wrap has-prefix"><span class="prefix">$</span><input id="freight" type="number" min="0" step="1" value="600" inputmode="decimal"></div>
              <span class="field-hint">Whole shipment. Not dutiable in the US.</span>
            </div>
            <div class="field">
              <label for="insurance">Cargo insurance</label>
              <div class="input-wrap has-prefix"><span class="prefix">$</span><input id="insurance" type="number" min="0" step="1" value="50" inputmode="decimal"></div>
              <span class="field-hint">Usually 0.3–0.6% of the goods value.</span>
            </div>
            <div class="field span-2">
              <span class="field-label" id="mode-label">Mode of transport</span>
              <div class="seg" role="group" aria-labelledby="mode-label" data-seg="mode">
                <button type="button" data-mode="ocean" aria-pressed="true">Ocean</button>
                <button type="button" data-mode="air" aria-pressed="false">Air</button>
                <button type="button" data-mode="courier" aria-pressed="false">Courier</button>
              </div>
              <span class="field-hint">Only ocean cargo pays the 0.125% Harbor Maintenance Fee.</span>
            </div>
          </div>
        </fieldset>

        <fieldset class="form-group">
          <legend><span class="n">2</span> Duties</legend>
          <div class="grid-2">
            <div class="field span-2">
              <label for="origin">Country of origin</label>
              <select id="origin"></select>
              <span class="field-hint">Where the goods were made, not where they shipped from. Sets the Section 301 forced-labor rate.</span>
            </div>
            <div class="field span-2 slider-field">
              <div class="slider-top">
                <label for="mfn">MFN (Column 1) duty rate</label>
                <span class="slider-value"><span id="mfn-out">16.5</span>%</span>
              </div>
              <input id="mfn-range" type="range" min="0" max="40" step="0.1" value="16.5" aria-label="MFN duty rate percent">
              <div class="input-wrap"><input id="mfn" type="number" min="0" max="1000" step="0.1" value="16.5" inputmode="decimal"><span class="unit">%</span></div>
            </div>
            <div class="field span-2">
              <label for="s301">Section 301 China list</label>
              <select id="s301"></select>
              <span class="field-hint">Applies to goods of China only. The 2024-review rates replace the list rate for covered products.</span>
            </div>
            <div class="field span-2" id="s301-custom-wrap" hidden>
              <label for="s301-custom">Section 301 rate you were given</label>
              <div class="input-wrap"><input id="s301-custom" type="number" min="0" max="1000" step="0.1" value="0" inputmode="decimal"><span class="unit">%</span></div>
            </div>
            <div class="field span-2">
              <label for="s232">Section 232 (national security) tariff</label>
              <select id="s232"></select>
              <span class="field-hint">Charged on the full customs value of the article. Replaces the forced-labor duty; stacks on MFN and 301.</span>
            </div>
            <div class="field span-2" id="s232-custom-wrap" hidden>
              <label for="s232-custom">Section 232 rate you were given</label>
              <div class="input-wrap"><input id="s232-custom" type="number" min="0" max="1000" step="0.1" value="0" inputmode="decimal"><span class="unit">%</span></div>
            </div>
          </div>
        </fieldset>

        <fieldset class="form-group">
          <legend><span class="n">3</span> Entry fees</legend>
          <div class="grid-2">
            <div class="field span-2">
              <span class="field-label" id="entry-label">Entry type</span>
              <div class="seg" role="group" aria-labelledby="entry-label" data-seg="entry">
                <button type="button" data-entry="auto" aria-pressed="true">Auto</button>
                <button type="button" data-entry="formal" aria-pressed="false">Formal</button>
                <button type="button" data-entry="informal" aria-pressed="false">Informal</button>
              </div>
              <span class="field-hint">Auto uses informal entry at $2,500 or less and formal above it.</span>
            </div>
            <div class="field">
              <label for="broker">Customs brokerage</label>
              <div class="input-wrap has-prefix"><span class="prefix">$</span><input id="broker" type="number" min="0" step="1" value="150" inputmode="decimal"></div>
              <span class="field-hint">Per entry. A typical US broker charges $125–$200.</span>
            </div>
            <div class="field">
              <label for="other">Bond, ISF &amp; other</label>
              <div class="input-wrap has-prefix"><span class="prefix">$</span><input id="other" type="number" min="0" step="1" value="0" inputmode="decimal"></div>
              <span class="field-hint">ISF filing, single-entry bond, delivery order.</span>
            </div>
          </div>
        </fieldset>

        <div class="form-actions no-print" style="display:flex;gap:8px;flex-wrap:wrap">
          <button type="button" class="btn btn-ghost btn-sm" id="example-btn">Load a full example</button>
          <button type="button" class="btn btn-ghost btn-sm" id="reset-btn">Reset</button>
          <button type="button" class="btn btn-ghost btn-sm" id="share-btn">Copy a link to these numbers</button>
        </div>
      </form>

      <aside class="result" id="result" aria-label="Landed cost result">
        <div class="result-inner">
          <div class="result-head">
            <span class="label">Landed cost / unit</span>
            <span class="stamp">Estimate</span>
          </div>
          <div class="landed-big" id="res-per-unit"><span class="cur">$</span>—<span class="per">/unit</span></div>
          <div class="result-sub" id="res-sub"></div>

          <div class="stack-wrap">
            <div class="stack" id="stack" role="img" aria-label="Duty stack"></div>
            <div class="stack-note"><span>$0</span><span id="stack-mid">cost per unit</span><span id="stack-max">$0</span></div>
          </div>

          <div class="stack-legend" id="legend"></div>

          <div class="result-total">
            <span class="k">Total to land <span id="res-qty-label">the shipment</span></span>
            <span class="v" id="res-total">—</span>
          </div>

          <div class="per100" id="per100">
            <div class="hd">Where every $100 of goods goes</div>
            <div class="per100-bar" id="per100-bar"></div>
            <div class="per100-foot"><span>Duty, fees &amp; brokerage</span><b id="per100-total">—</b></div>
          </div>

          <div class="compare" id="compare">
            <div class="compare-cell">
              <span class="k">MFN only</span>
              <b id="cmp-base">—</b>
              <small>if no trade-remedy duty applied</small>
            </div>
            <div class="compare-arrow" aria-hidden="true">→</div>
            <div class="compare-cell is-now">
              <span class="k">Your entry</span>
              <b id="cmp-now">—</b>
              <small id="cmp-delta">—</small>
            </div>
          </div>

          <div class="margin-block">
            <div class="hd"><span>Retail price / unit</span><b id="retail-out">$24.00</b></div>
            <div class="margin-row">
              <input id="retail-range" type="range" min="0" max="100" step="0.5" value="24" aria-label="Retail price per unit">
              <input id="retail" type="number" min="0" step="0.5" value="24" inputmode="decimal" aria-label="Retail price per unit in dollars">
            </div>
            <p class="margin-verdict" id="margin-verdict" aria-live="polite"></p>
          </div>

          <ul class="notes" id="notes" aria-live="polite"></ul>

          <div class="result-actions no-print">
            <button type="button" class="btn btn-primary" id="print-btn">Print summary</button>
            <button type="button" class="btn btn-ghost" id="copy-btn">Copy</button>
          </div>
          <p class="status" id="status" role="status" aria-live="polite"></p>
          <p class="disclaimer" id="disclaimer"></p>
        </div>
      </aside>
    </div>

    <section id="print-sheet" aria-hidden="true"></section>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head">
      <span class="num">01 — the rules changed</span>
      <h2>Eight years of tariff layers, and where your product sits</h2>
      <p>Each layer below is still in force unless noted. The calculator applies them in this order, because
      that is the order an entry is liquidated in.</p>
    </div>
    <div class="timeline">
      <div class="tl-item is-red"><span class="yr">2018</span><span class="tx"><b>Section 301 China</b>Lists 1–3: +25% on $250bn of goods.</span></div>
      <div class="tl-item is-red"><span class="yr">2019–20</span><span class="tx"><b>List 4A</b>+7.5% on $120bn, mostly consumer goods. List 4B suspended.</span></div>
      <div class="tl-item is-red"><span class="yr">2024–26</span><span class="tx"><b>Four-year review</b>EVs 100%, batteries and magnets 25%, from 1 Jan 2026.</span></div>
      <div class="tl-item is-red"><span class="yr">2026 · Feb</span><span class="tx"><b>IEEPA tariffs struck down</b>Reciprocal duties ended on 24 Feb. Refunds via CAPE.</span></div>
      <div class="tl-item is-red"><span class="yr">2026 · Jun</span><span class="tx"><b>De minimis suspended</b>No more $800 free entry, every mode.</span></div>
      <div class="tl-item is-red"><span class="yr">2026 · Jul</span><span class="tx"><b>Forced-labor 301</b>+10% or 12.5% on 60 economies, from 24 Jul.</span></div>
    </div>
  </div>
</section>

<section class="section" style="padding-top:0">
  <div class="wrap">
    <div class="section-head">
      <span class="num">02 — how the number is built</span>
      <h2>Three lines decide the number</h2>
      <p>Duty is charged on the customs value of the goods — what you paid the factory — not on freight, and not
      on your retail price. That single fact is where most spreadsheets go wrong.</p>
    </div>
    <div class="feature-grid">
      <div class="card feature">
        <span class="k">line 1 · base</span>
        <div class="big" id="k-mfn">16.5%</div>
        <h3>MFN duty</h3>
        <p>The Column 1 general rate for your HTS line. Often Free, sometimes 17.6%. It never disappears just because the goods are cheap.</p>
      </div>
      <div class="card feature">
        <span class="k">line 2 · trade remedy</span>
        <div class="big" id="k-trade">+20%</div>
        <h3>Section 301 &amp; 232</h3>
        <p>Chapter 99 duties that stack on the MFN rate. China lists add 7.5–25%, the forced-labor action adds 10–12.5%, and 232 replaces that last one.</p>
      </div>
      <div class="card feature">
        <span class="k">line 3 · user fees</span>
        <div class="big">0.3464%</div>
        <h3>MPF &amp; HMF</h3>
        <p>MPF rides on the customs value with a floor of $34.58 and a ceiling of $670.86; HMF is 0.125% and only on ocean cargo. Neither is a duty.</p>
      </div>
    </div>
  </div>
</section>

<section class="section" style="padding-top:0">
  <div class="wrap">
    <div class="section-head">
      <span class="num">03 — questions</span>
      <h2>What importers ask before they sign the PO</h2>
    </div>
    <div class="faq">
      <details open>
        <summary>What is landed cost per unit?</summary>
        <div class="ans"><p>Everything you pay to get one sellable unit into your hands, divided by the number of units: supplier price, freight, insurance, every duty and trade-remedy tariff, the CBP user fees, brokerage and any other entry cost. It is the number you price against — not the supplier invoice.</p></div>
      </details>
      <details>
        <summary>Does this calculator replace a customs broker?</summary>
        <div class="ans"><p>No. It estimates the stack from published rates so you can price a purchase order before you commit. Classification, valuation, admissibility and any AD/CVD deposit are decided by CBP on entry, and a licensed broker should confirm the line you file.</p></div>
      </details>
      <details>
        <summary>Why is Section 301 charged when my supplier says there is no tariff?</summary>
        <div class="ans"><p>Suppliers usually quote the Column 1 MFN rate, which is often low or zero, and leave out the Chapter 99 duties. Goods of China on Lists 1–3 pay an additional 25%, List 4A an additional 7.5%, and since 24 July 2026 most origins pay a 12.5% forced-labor duty. A 0% MFN rate can land at 37.5% or more.</p></div>
      </details>
      <details>
        <summary>Can I still ship under $800 duty free?</summary>
        <div class="ans"><p>No. CBP indefinitely suspended the Section 321 de minimis exemption for shipments of $800 or less by every mode, effective 24 June 2026. Low-value shipments need formal or informal entry and pay the same duties, plus the entry fee.</p></div>
      </details>
      <details>
        <summary>Why is my MPF $34.58 instead of 0.3464%?</summary>
        <div class="ans"><p>Because 0.3464% of your value is below the fiscal-year 2027 floor of $34.58, which applies to formal entries valued at $9,984 or less. At $193,665 and above the fee is capped at $670.86. Between the two it is the straight percentage.</p></div>
      </details>
      <details>
        <summary>Do I pay HMF on air freight?</summary>
        <div class="ans"><p>No. The Harbor Maintenance Fee of 0.125% applies to commercial cargo arriving at a US seaport. Air and courier shipments do not pay it.</p></div>
      </details>
      <details>
        <summary>Do Section 232 and Section 301 stack?</summary>
        <div class="ans"><p>Section 232 stacks on MFN and on the Section 301 China list duty, but 232 goods are exempt from the forced-labor duty under heading <code>9903.05.90</code>. A Chinese steel article pays MFN plus any China list duty plus 50%, and no forced-labor 12.5%.</p></div>
      </details>
      <details>
        <summary>Should I move sourcing to Vietnam?</summary>
        <div class="ans"><p>Often, but not by the headline. Vietnam pays no China list duty, yet pays the 12.5% forced-labor duty, and its MFN rates are the same. Run both origins with your real unit cost, freight and MOQ before moving a PO.</p></div>
      </details>
    </div>
  </div>
</section>

<section class="section" style="padding-top:0">
  <div class="wrap">
    <div class="section-head">
      <span class="num">04 — keep going</span>
      <h2>The rest of the desk</h2>
    </div>
    <div class="hub-grid">
      <a class="card hub-card" href="{link('air-vs-ocean/')}">
        <span class="kicker">tool</span>
        <h3>Air vs ocean break-even</h3>
        <p>When does faster freight pay for itself? Compare cost per unit including the carrying cost of the extra days at sea.</p>
        <span class="go">Open the calculator →</span>
      </a>
      <a class="card hub-card" href="{link('mpf-hmf/')}">
        <span class="kicker">tool</span>
        <h3>MPF &amp; HMF calculator</h3>
        <p>The two CBP user fees on their own, with the fiscal-year limits, the informal-entry branch and a fee curve.</p>
        <span class="go">Open the calculator →</span>
      </a>
      <a class="card hub-card" href="{link('guides/2026-duty-stack.html')}">
        <span class="kicker">guide</span>
        <h3>The 2026 duty stack</h3>
        <p>MFN, 301, 232 and the forced-labor action in one diagram — with the stacking rules and the headings to cite.</p>
        <span class="go">Read the guide →</span>
      </a>
      <a class="card hub-card" href="{link('guides/de-minimis-2026.html')}">
        <span class="kicker">guide</span>
        <h3>De minimis is gone</h3>
        <p>What the June 2026 suspension changed for samples, replacement parts and DTC parcels.</p>
        <span class="go">Read the guide →</span>
      </a>
      <a class="card hub-card" href="{link('guides/mpf-hmf-explained.html')}">
        <span class="kicker">guide</span>
        <h3>MPF &amp; HMF explained</h3>
        <p>Why the floor and ceiling matter, when informal entry is cheaper, and where the 0.125% hits.</p>
        <span class="go">Read the guide →</span>
      </a>
      <a class="card hub-card" href="{link('guides/section-301-lists.html')}">
        <span class="kicker">guide</span>
        <h3>Which Section 301 list?</h3>
        <p>Lists 1 to 4A, the 2024-review increases and the 2026 forced-labor overlay, by heading.</p>
        <span class="go">Read the guide →</span>
      </a>
    </div>
  </div>
</section>

<section class="section" style="padding-top:0">
  <div class="wrap">
    <div class="banner">
      <div>
        <h3>Pricing a whole catalogue, not one SKU?</h3>
        <p>The Shopify AI Search Pack collects the schema, feed and copy patterns we use to make product pages legible to AI search — the other half of making an imported product sell after it lands.</p>
      </div>
      <div class="banner-links">
        <a class="btn btn-primary" href="https://starlightseolab.gumroad.com/l/shopify-ai-search-pack" rel="noopener">Get the pack</a>
        <a class="btn btn-ghost" href="https://shining-startree.github.io/ltl-freight-class-calculator/" rel="noopener">LTL freight class calculator</a>
      </div>
    </div>
  </div>
</section>
"""


# ------------------------------------------------------------ air vs ocean

AIR_BODY = """<section class="page-head">
  <div class="wrap">
    <p class="crumbs"><a href="__ROOT__">Calculator</a><span>/</span>Air vs ocean</p>
    <h1>Air vs ocean, priced per unit</h1>
    <p class="lede">Air freight costs more on the invoice and less in inventory. This breaks the decision into
    cost per unit for each mode plus the carrying cost of the days you wait, and shows the value per kilogram
    at which the two cross over.</p>
  </div>
</section>

<section class="tool">
  <div class="wrap">
    <div class="tool-layout">
      <form class="card calc-form" id="air-form" novalidate autocomplete="off">
        <fieldset class="form-group">
          <legend><span class="n">1</span> The product</legend>
          <div class="grid-2">
            <div class="field">
              <label for="a-unit">Unit cost</label>
              <div class="input-wrap has-prefix"><span class="prefix">$</span><input id="a-unit" type="number" min="0" step="0.01" value="45" inputmode="decimal"></div>
            </div>
            <div class="field">
              <label for="a-kg">Weight per unit</label>
              <div class="input-wrap"><input id="a-kg" type="number" min="0" step="0.01" value="1.2" inputmode="decimal"><span class="unit">kg</span></div>
              <span class="field-hint">Chargeable weight, not net weight.</span>
            </div>
            <div class="field">
              <label for="a-cbm">Units per cubic metre</label>
              <div class="input-wrap"><input id="a-cbm" type="number" min="0.01" step="0.01" value="24" inputmode="decimal"><span class="unit">/m³</span></div>
              <span class="field-hint">Cartons per CBM × units per carton.</span>
            </div>
            <div class="field">
              <label for="a-qty">Units in the shipment</label>
              <div class="input-wrap"><input id="a-qty" type="number" min="1" step="1" value="500" inputmode="numeric"><span class="unit">pcs</span></div>
            </div>
          </div>
        </fieldset>
        <fieldset class="form-group">
          <legend><span class="n">2</span> The freight quotes</legend>
          <div class="grid-2">
            <div class="field">
              <label for="a-ocean">Ocean, per CBM</label>
              <div class="input-wrap has-prefix"><span class="prefix">$</span><input id="a-ocean" type="number" min="0" step="1" value="120" inputmode="decimal"></div>
              <span class="field-hint">All-in LCL rate, origin to door.</span>
            </div>
            <div class="field">
              <label for="a-air">Air, per kg</label>
              <div class="input-wrap has-prefix"><span class="prefix">$</span><input id="a-air" type="number" min="0" step="0.01" value="5.4" inputmode="decimal"></div>
              <span class="field-hint">Chargeable kg, including fuel and security.</span>
            </div>
            <div class="field">
              <label for="a-days">Days saved by air</label>
              <div class="input-wrap"><input id="a-days" type="number" min="0" step="1" value="30" inputmode="numeric"><span class="unit">days</span></div>
              <span class="field-hint">Ocean door-to-door minus air door-to-door.</span>
            </div>
            <div class="field">
              <label for="a-carry">Carrying cost per year</label>
              <div class="input-wrap"><input id="a-carry" type="number" min="0" step="0.5" value="14" inputmode="decimal"><span class="unit">%</span></div>
              <span class="field-hint">Capital, storage and obsolescence.</span>
            </div>
          </div>
        </fieldset>
      </form>

      <aside class="result" aria-label="Air versus ocean result">
        <div class="result-inner">
          <div class="result-head"><span class="label">Cheaper per unit</span><span class="stamp">Estimate</span></div>
          <div class="landed-big" id="air-winner">—</div>
          <div class="result-sub" id="air-sub"></div>
          <div class="stack-legend" id="air-legend"></div>
          <div class="lambda" id="air-bars"></div>
          <div class="per100" id="air-cross">
            <div class="hd">Where the two cross</div>
            <p class="result-empty" id="air-cross-text"></p>
          </div>
          <ul class="notes" id="air-notes"></ul>
          <p class="disclaimer">Freight rates move weekly and exclude duties; run the landed cost calculator for the duty side. Carrying cost is an assumption, not a rate.</p>
        </div>
      </aside>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap prose" style="max-width:78ch">
    <h2>The rule of thumb, made arithmetic</h2>
    <p>The old shortcut says: ship by air when the product is worth more than about $10 per kilogram. That number
    comes from a 1990s ratio of air to ocean rates and it is wrong in both directions today. The honest version is
    a break-even between two per-unit costs:</p>
    <blockquote>Ocean per unit + (value × carrying rate × days saved ÷ 365) = Air per unit</blockquote>
    <p>Everything on the left except the carrying cost is invoiceable. The carrying cost is the part sellers
    forget: money tied up in goods on the water, warehouse space while you wait, and the markdowns when a
    container arrives after the season. For fast-moving electronics or fashion it is easily 20–30% a year; for
    hardware with a two-year shelf life it may be 8%.</p>
    <h3>What usually decides it</h3>
    <ul>
      <li><strong>Value density.</strong> Above roughly $80–120 of goods per chargeable kilogram, air wins on the total cost of ownership more often than not.</li>
      <li><strong>Season and cash.</strong> A 30-day difference at 14% carrying cost is 1.15% of the goods value — small until your margin is 8%.</li>
      <li><strong>Duty is per dollar, not per kilogram.</strong> Moving to air does not change the duty stack; it only changes freight and the HMF line (air pays none).</li>
      <li><strong>Replenishment cadence.</strong> Two air shipments a month can replace one ocean cycle and cut safety stock, which is a balance-sheet win the freight quote never shows.</li>
    </ul>
  </div>
</section>

<script src="__ROOT__air.js?v=__V__" defer></script>"""


# ---------------------------------------------------------------- MPF / HMF

MPF_BODY = """<section class="page-head">
  <div class="wrap">
    <p class="crumbs"><a href="__ROOT__">Calculator</a><span>/</span>MPF &amp; HMF</p>
    <h1>MPF &amp; HMF, without the guesswork</h1>
    <p class="lede">Two CBP user fees, two very different shapes. One has a floor and a ceiling that CBP resets
    every October; the other only exists if your cargo arrived by sea. Here is the arithmetic, the fiscal-year
    2027 limits, and the curve they create.</p>
  </div>
</section>

<section class="tool">
  <div class="wrap">
    <div class="tool-layout">
      <form class="card calc-form" id="fee-form" novalidate autocomplete="off">
        <fieldset class="form-group">
          <legend><span class="n">1</span> The entry</legend>
          <div class="grid-2">
            <div class="field span-2">
              <label for="f-value">Customs value of the entry</label>
              <div class="input-wrap has-prefix"><span class="prefix">$</span><input id="f-value" type="number" min="0" step="1" value="42000" inputmode="decimal"></div>
              <span class="field-hint">Goods value only. Freight and insurance are not part of it.</span>
            </div>
            <div class="field span-2">
              <span class="field-label" id="f-entry-label">Entry type</span>
              <div class="seg" role="group" aria-labelledby="f-entry-label" data-seg="fentry">
                <button type="button" data-fentry="auto" aria-pressed="true">Auto</button>
                <button type="button" data-fentry="formal" aria-pressed="false">Formal</button>
                <button type="button" data-fentry="informal" aria-pressed="false">Informal</button>
              </div>
              <span class="field-hint">Formal entry above $2,500. Informal is a flat fee, not a percentage.</span>
            </div>
            <div class="field span-2">
              <span class="field-label" id="f-mode-label">How it arrives</span>
              <div class="seg" role="group" aria-labelledby="f-mode-label" data-seg="fmode">
                <button type="button" data-fmode="ocean" aria-pressed="true">Ocean</button>
                <button type="button" data-fmode="air" aria-pressed="false">Air / courier</button>
              </div>
            </div>
          </div>
        </fieldset>
        <fieldset class="form-group" style="margin-bottom:0">
          <legend><span class="n">2</span> Fiscal year</legend>
          <div class="field">
            <label for="f-fy">Limits in force</label>
            <select id="f-fy">
              <option value="2027" selected>FY2027 — from 1 Oct 2026</option>
              <option value="2026">FY2026 — 1 Oct 2025 to 30 Sep 2026</option>
            </select>
            <span class="field-hint">CBP resets the floor and ceiling every 1 October under the FAST Act.</span>
          </div>
        </fieldset>
      </form>

      <aside class="result" aria-label="Fee result">
        <div class="result-inner">
          <div class="result-head"><span class="label">Fees on this entry</span><span class="stamp" id="fee-stamp">FY2027</span></div>
          <div class="landed-big" id="fee-total"><span class="cur">$</span>—</div>
          <div class="result-sub" id="fee-sub"></div>
          <div class="stack-legend" id="fee-legend"></div>
          <div class="per100">
            <div class="hd">Effective fee rate</div>
            <div class="per100-foot" style="margin-top:0"><span id="fee-eff-label">of customs value</span><b id="fee-eff">—</b></div>
          </div>
          <div id="fee-chart" style="margin-top:16px;position:relative;z-index:1"></div>
          <ul class="notes" id="fee-notes"></ul>
          <p class="disclaimer">Fees only. Duties, brokerage and AD/CVD are not included; see the landed cost calculator for the full stack.</p>
        </div>
      </aside>
    </div>

    <div class="card card-pad" style="margin-top:20px">
      <h2 style="font-size:1.06rem;margin-bottom:10px">The same entry at different values</h2>
      <div class="table-wrap">
        <table class="mini-table" id="fee-table" style="width:100%;border-collapse:collapse;font-size:.86rem">
          <thead>
            <tr><th style="text-align:left;padding:8px 10px;border-bottom:1px solid var(--color-border)">Customs value</th>
            <th style="text-align:right;padding:8px 10px;border-bottom:1px solid var(--color-border)">MPF</th>
            <th style="text-align:right;padding:8px 10px;border-bottom:1px solid var(--color-border)">MPF as % of value</th>
            <th style="text-align:right;padding:8px 10px;border-bottom:1px solid var(--color-border)">HMF (ocean)</th>
            <th style="text-align:right;padding:8px 10px;border-bottom:1px solid var(--color-border)">Fees total</th></tr>
          </thead>
          <tbody id="fee-table-body"></tbody>
        </table>
      </div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap prose" style="max-width:78ch">
    <h2>Why the floor and the ceiling exist</h2>
    <p>MPF pays for CBP's processing of a formal entry. Congress set it as a percentage of value so that big
    entries carry more of the cost, then added a floor and a ceiling so that tiny entries are still worth
    processing and very large entries are not penalised without limit. The FAST Act ties both limits to the
    CPI, so they rise every October while the 0.3464% rate itself has not moved since 2017.</p>
    <table>
      <thead><tr><th>Limit</th><th class="n">FY2026</th><th class="n">FY2027</th></tr></thead>
      <tbody>
        <tr><td>MPF ad valorem rate</td><td class="n">0.3464%</td><td class="n">0.3464%</td></tr>
        <tr><td>Minimum (formal entry)</td><td class="n">$33.58</td><td class="n">$34.58</td></tr>
        <tr><td>Value at which the minimum applies</td><td class="n">≤ $9,694</td><td class="n">≤ $9,984</td></tr>
        <tr><td>Maximum (formal entry)</td><td class="n">$651.50</td><td class="n">$670.86</td></tr>
        <tr><td>Value at which the maximum applies</td><td class="n">≥ $188,077</td><td class="n">≥ $193,665</td></tr>
        <tr><td>Informal entry, automated</td><td class="n">$2.69</td><td class="n">$2.77</td></tr>
        <tr><td>HMF rate (ocean cargo)</td><td class="n">0.125%</td><td class="n">0.125%</td></tr>
      </tbody>
    </table>
    <p>Sources: CBP Dec. 25-10 (90 FR 34665) and CBP Dec. 26-14 (91 FR 48398); 19 CFR 24.23 and 24.24.</p>
    <h3>The one tactic worth knowing</h3>
    <p>An entry valued at or under $2,500 can be filed as an informal entry, which pays the flat $2.77 instead
    of 0.3464%. On a $2,000 entry that is a saving of $27.35, and it comes with lighter paperwork. Splitting
    one shipment into several entries purely to get under $2,500 is a different matter: CBP can treat it as an
    attempt to avoid the fee, and the goods are one entry when they arrive on one carrier's manifest.</p>
  </div>
</section>

<script src="__ROOT__fees.js?v=__V__" defer></script>"""


# ---------------------------------------------------------------- static pages

ABOUT_BODY = f"""<section class="page-head">
  <div class="wrap prose" style="max-width:74ch">
    <p class="crumbs"><a href="{link()}">Calculator</a><span>/</span>About</p>
    <h1>About Tariff Desk</h1>
    <p class="lede">A free landed-cost calculator for people who buy by the unit — and a record of where every
    rate in it comes from.</p>
  </div>
</section>

<section class="section" style="padding-top:14px">
  <div class="wrap prose" style="max-width:74ch">
    <h2>What this is</h2>
    <p>Tariff Desk turns three inputs a seller actually has — what the factory charges, where the goods were
    made, and what the product is — into the one number a seller actually needs: the landed cost of a single
    unit, and the retail price that keeps a given margin.</p>
    <p>It exists because the calculators that rank for "US import duty calculator" are built for brokers and
    forwarders. They start with a 10-digit HTS code, report the duty on a whole entry, and stop. That is the
    wrong end of the question for someone deciding whether to place a 500-unit order, and most of them either
    charge per lookup or ask for an email before they show a margin.</p>

    <h2>Where the numbers come from</h2>
    <p>Every rate is read from a primary source and dated. When one changes, the change is made in
    <code>core.js</code>, the tests are updated, and the date below moves.</p>
    <ul class="source-list">
      <li><strong>MFN rates</strong> — HTSUS 2026 Revision 23, General (Column 1) rate, read from the USITC HTS search on {DATA_DATE}. Each product preset names its statistical line so it can be checked in one click.</li>
      <li><strong>Section 301 China lists</strong> — USITC "China Tariffs" reference file, last updated 2026-07-28; headings 9903.88.01–9903.88.15 and the 2024-review headings 9903.91.01–9903.91.14.</li>
      <li><strong>Section 301 forced labor</strong> — USTR notice 91 FR 47318 (FR Doc. 2026-15181); HTSUS chapter 99, subchapter III, U.S. note 52, headings 9903.05.20–9903.05.84; in force 2026-07-24.</li>
      <li><strong>Section 232</strong> — Proclamations 10908 and 11021 and the HTSUS headings they create: 9903.82.02, 9903.82.09, 9903.82.10, 9903.94.01, 9903.79.01, 9903.04.60, 9903.76.01–03.</li>
      <li><strong>MPF and HMF</strong> — 19 CFR 24.23 and 24.24; FY2027 limits from CBP Dec. 26-14 (91 FR 48398), effective 2026-10-01.</li>
      <li><strong>De minimis</strong> — 19 CFR 10.151 as amended by the interim final rule published 2026-06-24.</li>
      <li><strong>IEEPA tariffs</strong> — <em>Learning Resources, Inc. v. Trump</em> and <em>Trump v. V.O.S. Selections</em>, decided 2026-02-20; duties ended by Executive Order 14389 for entries from 2026-02-24.</li>
    </ul>

    <h2>What it does not do</h2>
    <p>It does not classify your product, value your entry, or file anything. It does not quote anti-dumping
    or countervailing duty, partner-agency fees, exams, bonds or demurrage. It is an estimate to price a
    purchase order with, and the page says so above every result. Classification is a legal determination
    that CBP makes; two similar products can sit in lines with rates 15 points apart, and the rate follows the
    line, not the description.</p>

    <h2>Privacy</h2>
    <p>All arithmetic happens in your browser. There is no account, no analytics script, no third-party
    request, and no upload — the only thing that leaves the page is a link you copy yourself, which encodes
    your inputs in the URL fragment. See <a href="{link('privacy.html')}">Privacy</a>.</p>

    <h2>Who made it</h2>
    <p>Tariff Desk is one of a small set of free trade tools built by an independent operator, alongside the
    <a href="https://shining-startree.github.io/ltl-freight-class-calculator/" rel="noopener">LTL freight class
    calculator</a>. It is funded by a paid Shopify search pack sold separately; nothing on this page is an ad,
    and the calculator has no sponsored results.</p>
    <p>Corrections are welcome and are the most useful thing you can send: <a href="{link('contact.html')}">contact</a>.</p>

    <p style="margin-top:2em;font-family:var(--font-mono);font-size:.76rem;color:var(--color-text-muted)">
      Rates checked {DATA_DATE} · site version 2026.12 · core.js v{JS_VERSION}
    </p>
  </div>
</section>"""

PRIVACY_BODY = f"""<section class="page-head">
  <div class="wrap prose" style="max-width:74ch">
    <p class="crumbs"><a href="{link()}">Calculator</a><span>/</span>Privacy</p>
    <h1>Privacy</h1>
    <p class="lede">No account, no analytics, no cookies, no upload. Here is exactly what happens to what you type.</p>
  </div>
</section>

<section class="section" style="padding-top:14px">
  <div class="wrap prose" style="max-width:74ch">
    <h2>What stays in your browser</h2>
    <p>Every number you enter — supplier price, quantities, freight, rates, retail price — is processed by
    JavaScript on your device. Nothing is sent to a server, because there is no server: the site is static
    files served by GitHub Pages.</p>
    <h2>What is stored</h2>
    <p>Nothing is written to cookies or local storage by the calculator. If you press "Copy a link to these
    numbers", the values are encoded in the URL fragment after the <code>#</code>, which browsers do not send
    to the server. That link is only in your clipboard until you share it.</p>
    <h2>Third parties</h2>
    <p>No analytics, advertising, tag manager, font or script is loaded from another domain. The only external
    links are to a USITC HTS lookup, a Gumroad product page and a sister calculator, and none of them load
    anything until you click.</p>
    <h2>Hosting logs</h2>
    <p>The site is served by GitHub Pages. GitHub may record standard request logs (IP address, user agent,
    requested path) under its own privacy statement, as any web host does. We do not have access to those logs
    and do not combine them with anything.</p>
    <h2>Contact</h2>
    <p>Questions about this page: <a href="{link('contact.html')}">contact</a>.</p>
    <p style="font-family:var(--font-mono);font-size:.76rem;color:var(--color-text-muted)">Last updated {DATA_DATE}</p>
  </div>
</section>"""

CONTACT_BODY = f"""<section class="page-head">
  <div class="wrap prose" style="max-width:74ch">
    <p class="crumbs"><a href="{link()}">Calculator</a><span>/</span>Contact</p>
    <h1>Contact</h1>
    <p class="lede">A wrong rate, a product family that should be in the presets, or a question about the
    arithmetic — send it.</p>
  </div>
</section>

<section class="section" style="padding-top:14px">
  <div class="wrap prose" style="max-width:74ch">
    <p>Email <a href="mailto:starlightseolab@gmail.com">starlightseolab@gmail.com</a>.
    Corrections to a rate are handled first: include the HTS line, the country of origin and the source you are
    reading, and the page is updated with the date.</p>
    <h2>What I can help with</h2>
    <ul>
      <li>How a line in the stack was calculated, and which heading it comes from.</li>
      <li>A product family you want added to the presets.</li>
      <li>A mistake in a rate, a limit or a date.</li>
    </ul>
    <h2>What I cannot do</h2>
    <ul>
      <li>Classify your product or give a binding rate — that is CBP's determination, and a licensed broker
      files it.</li>
      <li>Act as your customs broker or forwarder.</li>
      <li>Advise on a specific entry that is already in the CBP system.</li>
    </ul>
    <div class="callout">
      <span class="t">Before you write</span>
      If the number looks off, check the MFN rate against the HTS line and whether the country of origin is the
      one the goods were <em>made</em> in. Those two account for almost every surprise.
    </div>
  </div>
</section>"""

NOTFOUND_BODY = f"""<section class="notfound">
  <div class="wrap">
    <svg class="mascot" viewBox="0 0 120 120" aria-hidden="true">
      <g fill="none" stroke="#221C16" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
        <path d="M30 34h60v34H30z" fill="#FCF9F2"/>
        <path d="M44 22h32v12H44z" fill="#221C16" stroke="none"/>
        <path d="M60 22V10"/>
        <circle cx="48" cy="50" r="3" fill="#221C16" stroke="none"/>
        <circle cx="72" cy="50" r="3" fill="#221C16" stroke="none"/>
        <path d="M50 60c3 4 7 4 10 0"/>
        <path d="M34 76v14M86 76v14"/>
      </g>
      <path d="M28 74h64v6H28z" fill="#B23327"/>
      <path d="M92 40l8-8 4 4-8 8z" fill="#B23327"/>
    </svg>
    <div class="nf-code">4<span>0</span>4</div>
    <h1>This page was never stamped</h1>
    <p>No entry, no manifest, no such page. The calculator and the guides are all still here.</p>
    <div class="nf-links">
      <a href="{link()}">Landed cost calculator</a>
      <a href="{link('air-vs-ocean/')}">Air vs ocean</a>
      <a href="{link('mpf-hmf/')}">MPF &amp; HMF</a>
      <a href="{link('guides/')}">Guides</a>
      <a href="{link('about.html')}">About</a>
      <a href="{link('contact.html')}">Contact</a>
    </div>
  </div>
</section>"""

NOTFOUND_HEAD = '<meta name="robots" content="noindex,follow">\n'


def build(write):
    write("index.html", page(
        "US Import Tariff & Landed Cost Calculator (2026) — Tariff Desk",
        "Free US import duty calculator: MFN duty plus Section 301, Section 232, forced-labor tariffs, MPF and HMF, with landed cost per unit, margin and break-even retail price.",
        index_body(), "", "", INDEX_JSONLD,
        og_title="US import tariff & landed cost calculator",
        og_desc="Stack MFN, Section 301, 232 and CBP fees. Get landed cost per unit, margin and the retail price you need.",
        extra_head='<script src="%s?v=%s" defer></script>' % (link('core.js'), JS_VERSION),
        extra_scripts='<script src="%s?v=%s" defer></script>' % (link('app.js'), JS_VERSION),
    ))
    write("air-vs-ocean/index.html", page(
        "Air vs Ocean Freight Break-Even Calculator — Tariff Desk",
        "Compare air and ocean freight per unit, including the carrying cost of the days you wait, and find the value per kilogram where the two break even.",
        AIR_BODY.replace("__ROOT__", link()).replace("__V__", JS_VERSION), "air-vs-ocean/", "air-vs-ocean/",
        og_title="Air vs ocean break-even, per unit",
        og_desc="Cost per unit for each mode plus carrying cost, and the value density where air wins.",
        extra_head='<script src="%s?v=%s" defer></script>' % (link('core.js'), JS_VERSION),
    ))
    write("mpf-hmf/index.html", page(
        "MPF & HMF Calculator (FY2027 limits) — Tariff Desk",
        "Merchandise Processing Fee and Harbor Maintenance Fee calculator with the FY2027 minimum of $34.58 and maximum of $670.86, the informal-entry flat fee and a fee curve.",
        MPF_BODY.replace("__ROOT__", link()).replace("__V__", JS_VERSION), "mpf-hmf/", "mpf-hmf/",
        og_title="MPF & HMF calculator — FY2027 limits",
        og_desc="0.3464% with a $34.58 floor and $670.86 ceiling, HMF on ocean cargo, informal entry at $2.77.",
        extra_head='<script src="%s?v=%s" defer></script>' % (link('core.js'), JS_VERSION),
    ))
    write("about.html", page(
        "About & sources — Tariff Desk",
        "Where every rate in the Tariff Desk calculator comes from: HTSUS 2026 Rev 23, USTR Section 301 notices, CBP user-fee notices and the de minimis rule.",
        ABOUT_BODY, "about.html", "about.html"))
    write("privacy.html", page(
        "Privacy — Tariff Desk",
        "No account, no analytics, no cookies, no upload: what the Tariff Desk calculator does with what you type.",
        PRIVACY_BODY, "privacy.html", "privacy.html"))
    write("contact.html", page(
        "Contact — Tariff Desk",
        "Send a rate correction, a product family for the presets, or a question about how the duty stack is calculated.",
        CONTACT_BODY, "contact.html", "contact.html"))
    write("404.html", page(
        "Page not found — Tariff Desk",
        "That page does not exist. The landed cost calculator, the air vs ocean break-even tool and the guides are here.",
        NOTFOUND_BODY, "404.html", "", extra_head=NOTFOUND_HEAD))
