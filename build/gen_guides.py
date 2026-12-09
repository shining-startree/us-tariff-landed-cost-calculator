"""Four guides and the guides index."""
from tshell import page, link, url, BASE, DATA_DATE

ARTICLE = """<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": "%s",
  "description": "%s",
  "datePublished": "2026-12-10",
  "dateModified": "2026-12-10",
  "inLanguage": "en",
  "author": { "@type": "Organization", "name": "Tariff Desk", "url": "%s/about.html" },
  "publisher": { "@type": "Organization", "name": "Tariff Desk", "url": "%s/" },
  "mainEntityOfPage": "%s"
}
</script>
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  "itemListElement": [
    { "@type": "ListItem", "position": 1, "name": "Landed Cost Calculator", "item": "%s/" },
    { "@type": "ListItem", "position": 2, "name": "Guides", "item": "%s/guides/" },
    { "@type": "ListItem", "position": 3, "name": "%s", "item": "%s" }
  ]
}
</script>"""

INDEX_BODY = f"""<section class="page-head">
  <div class="wrap">
    <p class="crumbs"><a href="{link()}">Calculator</a><span>/</span>Guides</p>
    <h1>Guides to the 2026 US duty stack</h1>
    <p class="lede">Four pieces that explain what the calculator is doing and why the number moved. Written
    from the primary sources, dated, and short enough to read before a supplier call.</p>
  </div>
</section>

<section class="section" style="padding-top:16px">
  <div class="wrap">
    <div class="hub-grid">
      <a class="card hub-card" href="{link('guides/2026-duty-stack.html')}">
        <span class="kicker">duty stack · 6 min</span>
        <h3>The 2026 duty stack, line by line</h3>
        <p>MFN, Section 301, Section 232 and the forced-labor action: which ones stack, which one replaces another, and the headings to cite.</p>
        <span class="go">Read →</span>
      </a>
      <a class="card hub-card" href="{link('guides/de-minimis-2026.html')}">
        <span class="kicker">low-value · 5 min</span>
        <h3>De minimis is gone</h3>
        <p>The $800 exemption has been suspended for every mode since 24 June 2026. What that means for samples, spare parts and DTC parcels.</p>
        <span class="go">Read →</span>
      </a>
      <a class="card hub-card" href="{link('guides/mpf-hmf-explained.html')}">
        <span class="kicker">fees · 4 min</span>
        <h3>MPF &amp; HMF explained</h3>
        <p>Two fees that are not duties: the 0.3464% with a floor and ceiling, the flat informal fee, and the 0.125% that only applies at sea.</p>
        <span class="go">Read →</span>
      </a>
      <a class="card hub-card" href="{link('guides/section-301-lists.html')}">
        <span class="kicker">section 301 · 6 min</span>
        <h3>Which Section 301 list is my product on?</h3>
        <p>Lists 1 to 4A, the 2024-review increases, the exclusions that run to January 2027, and the forced-labor overlay on top.</p>
        <span class="go">Read →</span>
      </a>
    </div>
  </div>
</section>

<section class="section" style="padding-top:0">
  <div class="wrap">
    <div class="banner">
      <div>
        <h3>Numbers first, reading second</h3>
        <p>The calculator applies everything in these guides to your own shipment, with the headings shown on each line.</p>
      </div>
      <div class="banner-links"><a class="btn btn-primary" href="{link()}">Open the calculator</a></div>
    </div>
  </div>
</section>"""

DUTY_STACK = f"""<section class="page-head">
  <div class="wrap prose" style="max-width:74ch">
    <p class="crumbs"><a href="{link()}">Calculator</a><span>/</span><a href="{link('guides/')}">Guides</a><span>/</span>The 2026 duty stack</p>
    <h1>The 2026 duty stack, line by line</h1>
    <p class="lede">A Chinese Bluetooth speaker with a 0% MFN rate can land at 20%. A cotton T-shirt at 16.5%
    can land at 36.5%. The difference between the two numbers is not the product — it is the order in which
    four separate laws apply.</p>
    <p style="font-family:var(--font-mono);font-size:.72rem;color:var(--color-text-muted);letter-spacing:.06em;margin-top:14px">
      UPDATED {DATA_DATE} · 6 MIN READ · SOURCES AT THE END</p>
  </div>
</section>

<section class="section" style="padding-top:20px">
  <div class="wrap prose" style="max-width:74ch">
    <h2>1. MFN is the base rate, and it is rarely the story</h2>
    <p>The Column 1 "general" rate in the Harmonized Tariff Schedule is what most suppliers mean when they say
    "there is no tariff". For consumer goods it runs from Free (Bluetooth speakers, notebooks, electric
    scooters) to 17.6% (man-made-fibre backpacks) and 16.5% on cotton T-shirts. It is charged on the customs
    value — the price you paid the factory — and it applies to every origin that has normal trade relations
    with the US.</p>
    <p>Nothing about Section 301 or 232 reduces this line. They add to it.</p>

    <h2>2. Section 301 China: the list rate</h2>
    <p>Four rounds of tariffs on Chinese goods, each with its own Chapter 99 heading:</p>
    <table>
      <thead><tr><th>List</th><th>Heading</th><th class="n">Rate</th><th>From</th></tr></thead>
      <tbody>
        <tr><td>List 1</td><td><code>9903.88.01</code></td><td class="n">25%</td><td>July 2018</td></tr>
        <tr><td>List 2</td><td><code>9903.88.02</code></td><td class="n">25%</td><td>August 2018</td></tr>
        <tr><td>List 3</td><td><code>9903.88.03</code></td><td class="n">25%</td><td>September 2018 (10%, raised May 2019)</td></tr>
        <tr><td>List 4A</td><td><code>9903.88.15</code></td><td class="n">7.5%</td><td>September 2019 (15%, cut February 2020)</td></tr>
        <tr><td>List 4B</td><td><code>9903.88.16</code></td><td class="n">—</td><td>Announced, never collected</td></tr>
      </tbody>
    </table>
    <p>A product sits on exactly one list. USTR formally continued the action in October 2026 while a second
    four-year review runs, so the lists have no end date today. The 178 product exclusions in U.S. note 20 run
    through 11:59 p.m. ET on 9 January 2027.</p>

    <h2>3. The 2024 review replaced some list rates with higher ones</h2>
    <p>The first four-year review raised rates on strategic sectors under the <code>9903.91</code> headings.
    Where it applies, the new rate <em>replaces</em> the list rate rather than adding to it:</p>
    <table>
      <thead><tr><th>Product</th><th class="n">301 rate</th><th>Effective</th></tr></thead>
      <tbody>
        <tr><td>Electric vehicles</td><td class="n">100%</td><td>27 Sep 2024</td></tr>
        <tr><td>Syringes and needles</td><td class="n">100%</td><td>27 Sep 2024</td></tr>
        <tr><td>Solar cells and modules</td><td class="n">50%</td><td>27 Sep 2024</td></tr>
        <tr><td>Semiconductors</td><td class="n">50%</td><td>1 Jan 2025</td></tr>
        <tr><td>EV lithium-ion batteries</td><td class="n">25%</td><td>27 Sep 2024</td></tr>
        <tr><td>Non-EV lithium-ion batteries</td><td class="n">25%</td><td>1 Jan 2026</td></tr>
        <tr><td>Natural graphite, permanent magnets</td><td class="n">25%</td><td>1 Jan 2026</td></tr>
        <tr><td>Medical gloves</td><td class="n">100%</td><td>1 Jan 2026</td></tr>
        <tr><td>Face masks and respirators</td><td class="n">50%</td><td>1 Jan 2026</td></tr>
      </tbody>
    </table>
    <p>This is why a lithium-ion power bank changed price on 1 January 2026 without any new announcement: the
    <code>9903.91.06</code> rate had been scheduled two years earlier.</p>

    <h2>4. The forced-labor action of 24 July 2026</h2>
    <p>A separate Section 301 action, not a China list. USTR found that 60 economies (86 countries, counting the
    27 EU member states) fail to ban or enforce a ban on imports made with forced labour, and imposed an
    additional duty of <strong>10% or 12.5%</strong> on their goods under headings
    <code>9903.05.20</code>–<code>9903.05.84</code>.</p>
    <ul>
      <li><strong>12.5%</strong> — China, Vietnam, Thailand, Philippines, Taiwan (capped), Japan (capped),
      Korea (capped), Switzerland (capped), Brazil, Türkiye, Singapore, Australia, Hong Kong and others.</li>
      <li><strong>10%</strong> — India, Indonesia, Bangladesh, Cambodia, Malaysia, Pakistan, Sri Lanka, Mexico,
      Canada, the UK, the EU (capped) and others.</li>
      <li><strong>Capped economies</strong> — for the EU (10%), Taiwan (10%), Japan, Korea and Switzerland
      (12.5%), the figure is a <em>total</em> that includes the MFN rate. A 4% MFN good from Japan pays 8.5%,
      not 12.5%. A good whose MFN rate is already at or above the cap pays nothing.</li>
      <li><strong>Exemptions</strong> — Section 232 goods do not pay it (<code>9903.05.90</code>); neither do
      goods on the note 52(b) list (computers, many chemicals, precious metals, artwork), USMCA-free Canadian
      and Mexican goods, CAFTA-DR textiles, donations and informational materials.</li>
    </ul>

    <h2>5. Section 232: 50% on metal, 25% on vehicles, 100% on patented drugs</h2>
    <p>National-security tariffs, charged on the <strong>full customs value</strong> of the article since
    6 April 2026 — not on its metal content, which was the rule before.</p>
    <table>
      <thead><tr><th>Category</th><th>Heading</th><th class="n">Rate</th></tr></thead>
      <tbody>
        <tr><td>Steel, aluminium and copper articles</td><td><code>9903.82.02</code></td><td class="n">50%</td></tr>
        <tr><td>Annex I-B derivatives</td><td><code>9903.82.09</code></td><td class="n">25%</td></tr>
        <tr><td>Annex III industrial goods</td><td><code>9903.82.10</code></td><td class="n">15% combined cap</td></tr>
        <tr><td>Passenger vehicles and parts</td><td><code>9903.94.01</code></td><td class="n">25%</td></tr>
        <tr><td>Semiconductors (listed parameters)</td><td><code>9903.79.01</code></td><td class="n">25%</td></tr>
        <tr><td>Patented pharmaceuticals</td><td><code>9903.04.60</code></td><td class="n">100%</td></tr>
        <tr><td>Softwood lumber</td><td><code>9903.76.01</code></td><td class="n">10%</td></tr>
        <tr><td>Upholstered furniture, cabinets</td><td><code>9903.76.02/.03</code></td><td class="n">25%</td></tr>
      </tbody>
    </table>
    <p>"15% combined cap" means MFN plus 232 together cannot exceed 15%: a 5% MFN good pays 10% under 232, and
    a good already at 15% pays nothing extra.</p>

    <h2>6. The stacking rules, in one place</h2>
    <ul>
      <li>MFN is always first, and always applies.</li>
      <li>Section 301 China list duty <strong>stacks</strong> on MFN.</li>
      <li>Section 232 <strong>stacks</strong> on MFN and on the China list duty.</li>
      <li>Section 232 <strong>replaces</strong> the forced-labor duty: they never both apply.</li>
      <li>The forced-labor duty <strong>stacks</strong> on the China list duty and on MFN.</li>
      <li>MPF and HMF are fees on value, added after duties, and are not part of the duty rate.</li>
    </ul>
    <blockquote>China, cotton T-shirt: 16.5% MFN + 7.5% List 4A + 12.5% forced labour = <strong>36.5%</strong> of
    the customs value, before MPF and HMF.</blockquote>
    <blockquote>China, steel bracket: 3% MFN + 25% List 3 + 50% Section 232 = <strong>78%</strong>, and no
    forced-labor duty.</blockquote>

    <h2>7. What happened to the IEEPA tariffs</h2>
    <p>The reciprocal and trafficking tariffs imposed under the International Emergency Economic Powers Act were
    struck down by the Supreme Court on 20 February 2026 (<em>Learning Resources, Inc. v. Trump</em> and
    <em>Trump v. V.O.S. Selections</em>). Executive Order 14389 ended collection for entries from 24 February
    2026, and refunds run through CBP's CAPE process. A Section 122 surcharge of 10% that briefly replaced them
    expired on 24 July 2026. Any calculator still adding "reciprocal" tariffs is quoting a rule that no longer
    exists.</p>

    <div class="callout">
      <span class="t">Check it yourself</span>
      The USITC publishes the China Tariffs file and the full Chapter 99 text. Search your 8-digit subheading in
      the file: if it appears, the heading beside it is the one your broker will report.
    </div>

    <h2>Sources</h2>
    <ul class="source-list">
      <li>HTSUS 2026 Revision 23, Chapter 99, subchapter III (headings 9903.88–9903.91, 9903.79, 9903.82, 9903.94, 9903.04, 9903.76, 9903.05).</li>
      <li>USITC, <em>China Tariffs</em> reference list, last updated 28 July 2026.</li>
      <li>USTR, Notice of Actions in Section 301 Investigations (forced labour), 91 FR 47318 (FR Doc. 2026-15181).</li>
      <li>USTR, Continuation of Actions: China technology transfer, 91 FR 64212; Initiation of second four-year review, 91 FR 24636.</li>
      <li>Supreme Court, <em>Learning Resources, Inc. v. Trump</em>, No. 24-1287, decided 20 February 2026; Executive Order 14389, 91 FR 9437.</li>
    </ul>

    <p style="margin-top:24px"><a class="btn btn-primary" href="{link()}">Run your own numbers →</a></p>
  </div>
</section>"""

DE_MINIMIS = f"""<section class="page-head">
  <div class="wrap prose" style="max-width:74ch">
    <p class="crumbs"><a href="{link()}">Calculator</a><span>/</span><a href="{link('guides/')}">Guides</a><span>/</span>De minimis</p>
    <h1>De minimis is gone</h1>
    <p class="lede">Since 24 June 2026 there is no $800 duty-free parcel into the United States — by air, by
    courier, by post, by any mode. This is what replaced it, and what it costs per shipment.</p>
    <p style="font-family:var(--font-mono);font-size:.72rem;color:var(--color-text-muted);letter-spacing:.06em;margin-top:14px">
      UPDATED {DATA_DATE} · 5 MIN READ</p>
  </div>
</section>

<section class="section" style="padding-top:20px">
  <div class="wrap prose" style="max-width:74ch">
    <h2>What the exemption used to do</h2>
    <p>Section 321 of the Tariff Act let CBP admit goods valued at $800 or less per person per day free of duty
    and tax, as an administrative convenience. It was the legal basis for the entire direct-to-consumer parcel
    economy: samples, Shopify orders, replacement parts, influencer seeding, Kickstarter rewards.</p>
    <p>It was suspended for China and Hong Kong in 2025, then <strong>indefinitely for every country and every
    mode</strong> in the interim final rule published on 24 June 2026 (19 CFR 10.151 and 145.31). Bona fide
    gifts of $100 or less and personal articles accompanying a traveller remain exempt; nothing else does.</p>

    <h2>What happens to a small shipment now</h2>
    <table>
      <thead><tr><th>Value</th><th>Entry route</th><th class="n">Fee</th></tr></thead>
      <tbody>
        <tr><td>$2,500 or less, automated</td><td>Informal entry (or mail informal entry)</td><td class="n">$2.77 MPF</td></tr>
        <tr><td>Over $2,500</td><td>Formal entry</td><td class="n">$34.58 – $670.86 MPF</td></tr>
        <tr><td>Quota, AD/CVD or PGA goods</td><td>Formal entry regardless of value</td><td class="n">as above</td></tr>
        <tr><td>Any value</td><td>Duty at the full stack, plus HMF if ocean</td><td class="n">rate × value</td></tr>
      </tbody>
    </table>
    <p>The duty itself is the same stack as a container: MFN plus Section 301 and 232 where they apply. A $600
    parcel of Chinese cotton T-shirts now pays 36.5% of its value plus $2.77, not zero.</p>

    <h2>Why this matters more than it looks</h2>
    <ul>
      <li><strong>Samples are not free anymore.</strong> A supplier sending three units for approval now creates
      a dutiable entry and a broker fee. Budget $150–$250 per sample shipment in brokerage alone if you use a
      broker, or route it through a courier that files an informal entry for you.</li>
      <li><strong>The parcel carriers pass the cost through.</strong> Expect a "duty and tax handling" line on
      the invoice that is separate from the duty itself — typically $8–$20 per parcel.</li>
      <li><strong>Returns and repairs.</strong> Goods returned to the US for repair and re-export may still enter
      under Chapter 98 provisions, but the exemption is not self-executing: the entry has to claim it.</li>
      <li><strong>DTC pricing.</strong> A brand shipping 200 parcels a month from overseas now pays duty on
      each. That is the single biggest reason "ship direct from the factory" stopped being cheaper than a 3PL.</li>
    </ul>

    <div class="callout">
      <span class="t">The old advice</span>
      "Keep shipments under $800 to avoid duty" is the most common piece of stale advice in e-commerce sourcing.
      It has been wrong since 29 August 2025 for China and Hong Kong, and since 24 June 2026 for everyone.
    </div>

    <h2>What to do instead</h2>
    <ol>
      <li><strong>Consolidate.</strong> One 900-unit entry pays one MPF and one brokerage, not 90 parcel fees.</li>
      <li><strong>Check whether you can file informally.</strong> At $2,500 or less the fee is $2.77 instead of
      $34.58, and the paperwork is lighter.</li>
      <li><strong>Price duty into the unit cost before you set retail.</strong> The calculator does this at the
      top of the page; the per-unit number is what matters, not the shipment total.</li>
      <li><strong>Do not split one shipment to stay under a threshold.</strong> CBP can treat that as an attempt
      to avoid the fee, and goods arriving on one manifest are one entry.</li>
    </ol>

    <h2>Sources</h2>
    <ul class="source-list">
      <li>CBP, <em>Indefinite Suspension of the De Minimis Exemption for Merchandise Arriving Through All Modes
      Other Than the International Postal Network</em>, interim final rule, 24 June 2026; 19 CFR 10.151.</li>
      <li>CBP, E-Commerce FAQs (entry types, the $2,500 informal threshold, mail informal entry from 24 July 2026).</li>
      <li>19 U.S.C. 1321(a)(2)(A)–(C) and 1321(b).</li>
    </ul>

    <p style="margin-top:24px"><a class="btn btn-primary" href="{link()}">Price a small shipment →</a></p>
  </div>
</section>"""

MPF_HMF = f"""<section class="page-head">
  <div class="wrap prose" style="max-width:74ch">
    <p class="crumbs"><a href="{link()}">Calculator</a><span>/</span><a href="{link('guides/')}">Guides</a><span>/</span>MPF &amp; HMF</p>
    <h1>MPF &amp; HMF explained</h1>
    <p class="lede">Two fees that are not duties, that every importer pays, and that almost every supplier quote
    leaves out. One has a floor and a ceiling; the other only exists if your cargo came by sea.</p>
    <p style="font-family:var(--font-mono);font-size:.72rem;color:var(--color-text-muted);letter-spacing:.06em;margin-top:14px">
      UPDATED {DATA_DATE} · 4 MIN READ</p>
  </div>
</section>

<section class="section" style="padding-top:20px">
  <div class="wrap prose" style="max-width:74ch">
    <h2>MPF: 0.3464%, with a floor and a ceiling</h2>
    <p>The Merchandise Processing Fee pays for CBP processing a formal entry. It is charged on the customs
    value, not on freight, and it has two limits that CBP adjusts every 1 October under the FAST Act:</p>
    <table>
      <thead><tr><th>Limit</th><th class="n">FY2026</th><th class="n">FY2027 (now)</th></tr></thead>
      <tbody>
        <tr><td>Ad valorem rate</td><td class="n">0.3464%</td><td class="n">0.3464%</td></tr>
        <tr><td>Minimum, formal entry</td><td class="n">$33.58</td><td class="n">$34.58</td></tr>
        <tr><td>Applies at or below</td><td class="n">$9,694</td><td class="n">$9,984</td></tr>
        <tr><td>Maximum, formal entry</td><td class="n">$651.50</td><td class="n">$670.86</td></tr>
        <tr><td>Applies at or above</td><td class="n">$188,077</td><td class="n">$193,665</td></tr>
      </tbody>
    </table>
    <p>The shape that creates is worth seeing once: a flat $34.58 for every small entry, a straight 0.3464%
    line through the middle, then a flat ceiling. On a $5,000 entry the fee is 0.69% of value; on a $50,000
    entry it is 0.35%; on a $500,000 entry it is 0.13%. The <a href="{link('mpf-hmf/')}">fee calculator</a>
    draws it.</p>

    <h3>When it is not 0.3464% at all</h3>
    <ul>
      <li><strong>Informal entry</strong> — at $2,500 or less you can file informally and pay a flat
      <strong>$2.77</strong> (automated, not prepared by CBP personnel). On a $2,000 entry that is $27 cheaper
      than the formal floor.</li>
      <li><strong>Exempt goods</strong> — 19 CFR 24.23(c) exempts, among others, goods entered free under most
      preferential trade agreements (USMCA included), Chapter 98 special classifications and products of US
      insular possessions.</li>
      <li><strong>Informal by mail</strong> — the mail entry process introduced on 24 July 2026 has its own fee
      schedule.</li>
    </ul>

    <h2>HMF: 0.125%, and only at sea</h2>
    <p>The Harbor Maintenance Fee funds dredging and maintenance of US ports. It is 0.125% of the cargo value
    on commercial cargo <strong>unloaded at a US seaport</strong>. Air freight, express courier and land
    border crossings do not pay it — one of the few places where the mode of transport changes the landed cost
    directly.</p>
    <p>On a $42,000 ocean entry the HMF is $52.50. It is small, but it is not zero, and it disappears entirely
    if the same goods fly.</p>

    <h2>Fees are not duties, and the difference matters</h2>
    <ul>
      <li>Duty is ad valorem on classification, and can be avoided by origin, FTA or a different product.</li>
      <li>Fees are ad valorem on value, and cannot — except by the entry type and the exemptions above.</li>
      <li>Neither is included in the "duty rate" your broker reports, which is why a 36.5% duty rate can become
      a 37.0% cost of importing once the fees land.</li>
    </ul>

    <h2>Sources</h2>
    <ul class="source-list">
      <li>CBP Dec. 26-14, <em>Customs User Fees To Be Adjusted for Inflation in Fiscal Year 2027</em>, 91 FR 48398, effective 1 October 2026.</li>
      <li>CBP Dec. 25-10, 90 FR 34665 (fiscal year 2026 limits).</li>
      <li>19 CFR 24.22, 24.23 and 24.24.</li>
    </ul>

    <p style="margin-top:24px"><a class="btn btn-primary" href="{link('mpf-hmf/')}">Calculate MPF &amp; HMF →</a></p>
  </div>
</section>"""

SECTION_301 = f"""<section class="page-head">
  <div class="wrap prose" style="max-width:74ch">
    <p class="crumbs"><a href="{link()}">Calculator</a><span>/</span><a href="{link('guides/')}">Guides</a><span>/</span>Section 301 lists</p>
    <h1>Which Section 301 list is my product on?</h1>
    <p class="lede">Lists 1, 2, 3 and 4A are decided by the 8-digit subheading, not by the product description.
    Here is how to find yours in two minutes, and what sits on top of it in 2026.</p>
    <p style="font-family:var(--font-mono);font-size:.72rem;color:var(--color-text-muted);letter-spacing:.06em;margin-top:14px">
      UPDATED {DATA_DATE} · 6 MIN READ</p>
  </div>
</section>

<section class="section" style="padding-top:20px">
  <div class="wrap prose" style="max-width:74ch">
    <h2>Step 1 — get the 8-digit subheading</h2>
    <p>Section 301 lists are written against 8-digit HTS subheadings (for example <code>6109.10.00</code>), while
    your entry uses 10 digits. Two products in the same 10-digit line always share the 8-digit subheading, so
    the list question is answered at 8 digits and the rate question at 10.</p>
    <p>If you do not have a code, start from the product presets in the <a href="{link()}">calculator</a>: each
    one names a real statistical line and its list. It is a starting point, not a classification.</p>

    <h2>Step 2 — look it up in the USITC file</h2>
    <p>USITC publishes a file called <em>China Tariffs</em> (last updated 28 July 2026) that lists every covered
    8-digit subheading beside the Chapter 99 heading the additional duty is reported under. Search the
    subheading. If it is there, the heading beside it is the one your broker files.</p>
    <table>
      <thead><tr><th>You see</th><th>Meaning</th></tr></thead>
      <tbody>
        <tr><td><code>9903.88.01</code></td><td>List 1, +25%</td></tr>
        <tr><td><code>9903.88.02</code></td><td>List 2, +25%</td></tr>
        <tr><td><code>9903.88.03</code></td><td>List 3, +25%</td></tr>
        <tr><td><code>9903.88.15</code></td><td>List 4A, +7.5%</td></tr>
        <tr><td><code>9903.91.xx</code></td><td>2024-review rate, 25% to 100%, replacing the list rate</td></tr>
        <tr><td>Nothing</td><td>No China list duty (4B never took effect)</td></tr>
      </tbody>
    </table>

    <h2>Step 3 — check for an exclusion</h2>
    <p>USTR's 178 product exclusions sit in U.S. note 20 (<code>9903.88.69</code> and <code>9903.88.70</code>)
    and run through 11:59 p.m. ET on <strong>9 January 2027</strong>; USTR extended them on 10 November 2026.
    An exclusion is product-specific and often manufacturer-agnostic, but it must be claimed on the entry — it
    does not apply automatically because the description matches.</p>

    <h2>Step 4 — add the 2026 forced-labor duty</h2>
    <p>This is the layer most list lookups miss. From 24 July 2026, goods of 60 economies pay an additional
    <strong>10% or 12.5%</strong> under <code>9903.05.20</code>–<code>9903.05.84</code>, and China is in the
    12.5% group at <code>9903.05.31</code>. It stacks on the China list duty. Goods under a Section 232 heading
    are exempt (<code>9903.05.90</code>), as are the products listed in note 52(b) — which includes computers
    (<code>8471</code>), many chemicals, precious metals and artwork.</p>
    <blockquote>China, cotton T-shirt <code>6109.10.00</code>: List 4A 7.5% + forced labour 12.5% = 20% on top
    of the 16.5% MFN.</blockquote>

    <h2>Common mistakes</h2>
    <ul>
      <li><strong>"My supplier says no tariff."</strong> They are quoting MFN. The Chapter 99 layers are added
      by the importer of record, not by the factory.</li>
      <li><strong>"It is on List 4B."</strong> 4B was announced and never collected. If the only hit you find is
      a 2019 news article, check the 8-digit code again.</li>
      <li><strong>"The country of shipment is not China."</strong> The duty follows the country of
      <em>origin</em> — where the goods were produced, not where the parcel was posted.</li>
      <li><strong>"The exclusion covers my product."</strong> Exclusions are by HTS line and often by
      description. Claiming one you do not qualify for is a misdeclaration.</li>
      <li><strong>Substantial transformation.</strong> Assembling Chinese components in Vietnam does not
      automatically change origin; the test is whether the good emerges with a new name, character or use.</li>
    </ul>

    <h2>Sources</h2>
    <ul class="source-list">
      <li>USITC, <em>China Tariffs</em>, last updated 28 July 2026; HTSUS chapter 99, subchapter III, U.S. notes 20 and 31.</li>
      <li>USTR, Notice of Product Exclusion Extensions, 91 FR 72610 (10 November 2026).</li>
      <li>USTR, Continuation of Actions: China technology transfer, 91 FR 64212 (7 October 2026).</li>
      <li>USTR, Notice of Actions in Section 301 Investigations (forced labour), 91 FR 47318 (28 July 2026).</li>
    </ul>

    <p style="margin-top:24px"><a class="btn btn-primary" href="{link()}">Stack it in the calculator →</a></p>
  </div>
</section>"""

GUIDES = [
    ("2026-duty-stack.html", "The 2026 duty stack, line by line",
     "MFN, Section 301, Section 232 and the forced-labor action: what stacks, what replaces what, and the Chapter 99 headings to cite.",
     DUTY_STACK, "2026-duty-stack.html"),
    ("de-minimis-2026.html", "De minimis is gone",
     "The $800 Section 321 exemption has been suspended for every mode since 24 June 2026 — what it costs now for samples, parcels and DTC orders.",
     DE_MINIMIS, "de-minimis-2026.html"),
    ("mpf-hmf-explained.html", "MPF & HMF explained",
     "The Merchandise Processing Fee with its fiscal-year floor and ceiling, the flat informal fee, and the Harbor Maintenance Fee that only applies at sea.",
     MPF_HMF, "mpf-hmf-explained.html"),
    ("section-301-lists.html", "Which Section 301 list is my product on?",
     "How to find your 8-digit subheading in the USITC China Tariffs list, read the heading, check exclusions, and add the 2026 forced-labor duty.",
     SECTION_301, "section-301-lists.html"),
]


def build(write):
    write("guides/index.html", page(
        "Guides to the 2026 US duty stack — Tariff Desk",
        "Four short guides: the 2026 duty stack, the end of de minimis, MPF and HMF, and how to find your Section 301 list.",
        INDEX_BODY, "guides/", "guides/"))
    for fname, title, desc, body, path in GUIDES:
        jsonld = ARTICLE % (title, desc, BASE, BASE, url(f"guides/{path}"), BASE, BASE, title, url(f"guides/{path}"))
        write(f"guides/{fname}", page(f"{title} — Tariff Desk", desc, body, f"guides/{fname}", "guides/", jsonld,
                                     og_title=title, og_desc=desc))
