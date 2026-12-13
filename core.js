/* ============================================================
   Tariff Desk — calculation core
   Pure functions, no DOM. Runs in the browser (window.TD) and in
   Node (module.exports) so the published numbers can be tested.

   Every rate below is taken from a primary source and carries the
   date it was read. If a rate changes, change it here and bump
   TD.VERSION — app.js, the guide pages and the print sheet all read
   from this file, never from their own copy.
   ============================================================ */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.TD = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  /* ---------- federal user fees -------------------------------------
     MPF 0.3464% ad valorem (19 CFR 24.23), limits adjusted each
     fiscal year under the FAST Act.
     FY2027 (CBP Dec. 26-14, 91 FR 48398, effective 2026-10-01):
       formal entry min $34.58 (value <= $9,984), max $670.86 (value >= $193,665)
       informal entry, automated, not prepared by CBP: $2.77 flat
     HMF 0.125% of cargo value, ocean arrivals only (19 CFR 24.24).
     ---------------------------------------------------------------- */
  var FEES = {
    mpfRate: 0.003464,
    mpfMin: 34.58,
    mpfMax: 670.86,
    mpfMinThreshold: 9984,
    mpfMaxThreshold: 193665,
    informal: 2.77,
    hmfRate: 0.00125,
    fiscalYear: 'FY2027',
    effective: '2026-10-01',
    informalCeiling: 2500
  };

  /* The same limits for the two fiscal years a 2026 shipment can fall into.
     FY2026: CBP Dec. 25-10, 90 FR 34665. FY2027: CBP Dec. 26-14, 91 FR 48398. */
  var FEE_YEARS = {
    '2026': { fiscalYear: 'FY2026', effective: '2025-10-01', min: 33.58, max: 651.5, minThreshold: 9694, maxThreshold: 188077, informal: 2.69 },
    '2027': { fiscalYear: 'FY2027', effective: '2026-10-01', min: 34.58, max: 670.86, minThreshold: 9984, maxThreshold: 193665, informal: 2.77 }
  };

  /* ---------- Section 301 forced-labor duty -------------------------
     USTR notice 91 FR 47318 (2026-07-28); HTSUS ch.99 subch.III
     U.S. note 52, headings 9903.05.20-9903.05.84. In force 2026-07-24.
     `cap: true` = the rate is a total that includes the Column 1 rate
     (EU, Japan, Korea, Switzerland, Taiwan), so the added duty is
     max(0, rate - MFN). Section 232 goods are exempt (9903.05.90).
     ---------------------------------------------------------------- */
  var ORIGINS = [
    { code: 'CN', name: 'China', fl: 12.5, flHts: '9903.05.31' },
    { code: 'VN', name: 'Vietnam', fl: 12.5, flHts: '9903.05.84' },
    { code: 'IN', name: 'India', fl: 10, flHts: '9903.05.44' },
    { code: 'ID', name: 'Indonesia', fl: 10, flHts: '9903.05.45' },
    { code: 'BD', name: 'Bangladesh', fl: 10, flHts: '9903.05.26' },
    { code: 'KH', name: 'Cambodia', fl: 10, flHts: '9903.05.28' },
    { code: 'TH', name: 'Thailand', fl: 12.5, flHts: '9903.05.77' },
    { code: 'MY', name: 'Malaysia', fl: 10, flHts: '9903.05.54' },
    { code: 'PK', name: 'Pakistan', fl: 10, flHts: '9903.05.62' },
    { code: 'PH', name: 'Philippines', fl: 12.5, flHts: '9903.05.64' },
    { code: 'LK', name: 'Sri Lanka', fl: 10, flHts: '9903.05.72' },
    { code: 'TW', name: 'Taiwan', fl: 10, flHts: '9903.05.75', cap: true },
    { code: 'KR', name: 'South Korea', fl: 12.5, flHts: '9903.05.70', cap: true },
    { code: 'JP', name: 'Japan', fl: 12.5, flHts: '9903.05.48', cap: true },
    { code: 'TR', name: 'Turkiye', fl: 12.5, flHts: '9903.05.79' },
    { code: 'GB', name: 'United Kingdom', fl: 10, flHts: '9903.05.81' },
    { code: 'EU', name: 'European Union (27)', fl: 10, flHts: '9903.05.38', cap: true },
    { code: 'CH', name: 'Switzerland', fl: 12.5, flHts: '9903.05.73', cap: true },
    { code: 'MX', name: 'Mexico', fl: 10, flHts: '9903.05.55' },
    { code: 'CA', name: 'Canada', fl: 10, flHts: '9903.05.29' },
    { code: 'BR', name: 'Brazil', fl: 12.5, flHts: '9903.05.27' },
    { code: 'SG', name: 'Singapore', fl: 12.5, flHts: '9903.05.68' },
    { code: 'AU', name: 'Australia', fl: 12.5, flHts: '9903.05.23' },
    { code: 'HK', name: 'Hong Kong', fl: 12.5, flHts: '9903.05.43' },
    { code: 'US', name: 'United States (domestic)', fl: 0, flHts: '' },
    { code: 'XX', name: 'Other — not on the USTR list', fl: 0, flHts: '' }
  ];

  /* ---------- Section 301 China -------------------------------------
     Lists 1-4A as published in HTSUS ch.99 subch.III (2026 Rev 23).
     The 2024 four-year review headings (9903.91.xx) replace the list
     rate for covered products; they do not add to it.
     ---------------------------------------------------------------- */
  var S301 = [
    { id: 'none', label: 'No Section 301 list duty', rate: 0, hts: '' },
    { id: 'l1', label: 'List 1 — 25%', rate: 25, hts: '9903.88.01' },
    { id: 'l2', label: 'List 2 — 25%', rate: 25, hts: '9903.88.02' },
    { id: 'l3', label: 'List 3 — 25%', rate: 25, hts: '9903.88.03' },
    { id: 'l4a', label: 'List 4A — 7.5%', rate: 7.5, hts: '9903.88.15' },
    { id: 'r25', label: '2024 review — 25%', rate: 25, hts: '9903.91.01 / .06' },
    { id: 'r50', label: '2024 review — 50%', rate: 50, hts: '9903.91.02 / .05' },
    { id: 'r100', label: '2024 review — 100%', rate: 100, hts: '9903.91.03' },
    { id: 'custom', label: 'Custom rate', rate: null, hts: 'as entered' }
  ];

  /* ---------- Section 232 -------------------------------------------
     Proclamation 11021 (metals, from 2026-04-06: 50% on the full
     customs value for Annex I-A, 25% for Annex I-B derivatives, 15%
     combined cap for Annex III industrial goods), Proclamation 10908
     (autos/parts 25%), semiconductors 25% (9903.79.01), patented
     pharmaceuticals 100% (9903.04.60), timber 10% and furniture 25%.
     Where `capAt` is set the rate is a ceiling on MFN + 232 combined.
     ---------------------------------------------------------------- */
  var S232 = [
    { id: 'none', label: 'Not a Section 232 product', rate: 0, hts: '' },
    { id: 'metals', label: 'Steel / aluminium / copper article — 50%', rate: 50, hts: '9903.82.02' },
    { id: 'deriv', label: 'Metal derivative (Annex I-B) — 25%', rate: 25, hts: '9903.82.09' },
    { id: 'ind', label: 'Annex III industrial goods — 15% combined cap', rate: 15, capAt: 15, hts: '9903.82.10' },
    { id: 'auto', label: 'Passenger vehicle or part — 25%', rate: 25, hts: '9903.94.01' },
    { id: 'semi', label: 'Semiconductor — 25%', rate: 25, hts: '9903.79.01' },
    { id: 'pharma', label: 'Patented pharmaceutical — 100%', rate: 100, hts: '9903.04.60' },
    { id: 'wood', label: 'Softwood lumber — 10%', rate: 10, hts: '9903.76.01' },
    { id: 'furn', label: 'Upholstered furniture / cabinets — 25%', rate: 25, hts: '9903.76.02 / .03' }
  ];

  /* ---------- product presets ---------------------------------------
     MFN rate = HTSUS 2026 Rev 23 "General" column, read from the USITC
     HTS search on 2026-12-10. `list` = the Section 301 China heading
     the subheading appears under in the USITC China Tariffs list
     (last updated 2026-07-28); '' means no list duty.
     ---------------------------------------------------------------- */
  var PRESETS = [
    { id: 'speaker', name: 'Bluetooth speaker', hts: '8518.22.00', mfn: 0, list: 'l4a', unit: 18 },
    { id: 'cable', name: 'USB-C cable', hts: '8544.42.90', mfn: 2.6, list: 'l3', unit: 1.2 },
    { id: 'powerbank', name: 'Power bank (lithium-ion)', hts: '8507.60.00', mfn: 3.4, list: 'r25', unit: 12 },
    { id: 'lamp', name: 'LED desk lamp', hts: '9405.21.60', mfn: 6, list: 'l3', unit: 9 },
    { id: 'tee', name: 'Cotton T-shirt', hts: '6109.10.00', mfn: 16.5, list: 'l4a', unit: 4 },
    { id: 'backpack', name: 'Backpack, man-made fibre', hts: '4202.92.31', mfn: 17.6, list: 'l3', unit: 11 },
    { id: 'yogamat', name: 'Yoga mat', hts: '9506.91.00', mfn: 4.6, list: 'l4a', unit: 6 },
    { id: 'case', name: 'Phone case, plastic', hts: '3926.90.99', mfn: 5.3, list: 'l4a', unit: 0.9 },
    { id: 'notebook', name: 'Notebook / journal', hts: '4820.10.20', mfn: 0, list: 'l3', unit: 2.4 },
    { id: 'shades', name: 'Sunglasses', hts: '9004.10.00', mfn: 2, list: 'l4a', unit: 5 },
    { id: 'scooter', name: 'Electric scooter', hts: '8711.60.00', mfn: 0, list: 'l2', unit: 180 },
    { id: 'sneaker', name: 'Leather sneakers', hts: '6403.99.90', mfn: 10, list: 'l4a', unit: 22 },
    { id: 'pan', name: 'Stainless steel pan', hts: '7323.93.00', mfn: 2, list: 'none', unit: 8 },
    { id: 'mug', name: 'Ceramic mug', hts: '6912.00.48', mfn: 9.8, list: 'none', unit: 3.2 },
    { id: 'desk', name: 'Wooden desk', hts: '9403.60.80', mfn: 0, list: 'l3', unit: 60 }
  ];

  var MODES = {
    ocean: { id: 'ocean', label: 'Ocean freight', hmf: true },
    air: { id: 'air', label: 'Air freight', hmf: false },
    courier: { id: 'courier', label: 'Express courier', hmf: false }
  };

  var DISCLAIMER =
    'Estimate only. Classification, valuation and admissibility are decided by CBP on entry; ' +
    'AD/CVD, PGA fees, bonds and exams are not included. Confirm with a licensed customs broker before you commit a PO.';

  function num(v, fallback) {
    var n = typeof v === 'string' ? parseFloat(v.replace(/[^0-9.\-]/g, '')) : v;
    return isFinite(n) ? n : (fallback || 0);
  }

  function clamp(v, lo, hi) { return Math.min(hi, Math.max(lo, v)); }

  function originByCode(code) {
    for (var i = 0; i < ORIGINS.length; i++) if (ORIGINS[i].code === code) return ORIGINS[i];
    return ORIGINS[ORIGINS.length - 1];
  }

  function s301ById(id) {
    for (var i = 0; i < S301.length; i++) if (S301[i].id === id) return S301[i];
    return S301[0];
  }

  function s232ById(id) {
    for (var i = 0; i < S232.length; i++) if (S232[i].id === id) return S232[i];
    return S232[0];
  }

  function presetById(id) {
    for (var i = 0; i < PRESETS.length; i++) if (PRESETS[i].id === id) return PRESETS[i];
    return null;
  }

  /* MPF for a formal entry at a given customs value, with the binding limit named. */
  function mpfFor(value, year) {
    var y = FEE_YEARS[String(year || '2027')] || FEE_YEARS['2027'];
    var raw = value * FEES.mpfRate;
    if (value >= y.maxThreshold || raw >= y.max) return { amount: y.max, bound: 'max', raw: raw, year: y };
    if (value <= y.minThreshold || raw <= y.min) return { amount: y.min, bound: 'min', raw: raw, year: y };
    return { amount: raw, bound: 'rate', raw: raw, year: y };
  }

  /* ---------- the calculation -------------------------------------- */
  function compute(input) {
    var i = input || {};
    var origin = originByCode(i.origin || 'CN');
    var mode = MODES[i.mode] || MODES.ocean;
    var s301 = s301ById(i.s301 || 'none');
    var s232 = s232ById(i.s232 || 'none');

    var qty = Math.max(0, Math.round(num(i.qty, 0)));
    var unitCost = Math.max(0, num(i.unitCost, 0));
    var value = unitCost * qty;
    var freight = Math.max(0, num(i.freight, 0));
    var insurance = Math.max(0, num(i.insurance, 0));
    var broker = Math.max(0, num(i.broker, 0));
    var other = Math.max(0, num(i.other, 0));

    var mfnPct = clamp(num(i.mfn, 0), 0, 1000);
    var s301Pct = s301.id === 'custom' ? clamp(num(i.s301Custom, 0), 0, 1000) : s301.rate;
    var s232Pct = s232.id === 'custom' ? clamp(num(i.s232Custom, 0), 0, 1000) : s232.rate;

    /* Section 232 with a combined cap: the cap covers MFN + 232. */
    var s232Applied = s232Pct;
    if (s232.capAt != null) s232Applied = Math.max(0, s232.capAt - mfnPct);

    /* Section 301 China applies to products of China only. */
    var china = origin.code === 'CN';
    var s301Applied = china ? s301Pct : 0;

    /* Forced-labor 301: exempt on 232 goods (9903.05.90); capped economies
       count the MFN rate inside their total. */
    var flRate = origin.fl || 0;
    var flApplied = 0;
    var flExempt232 = false;
    if (flRate > 0) {
      if (s232Pct > 0) flExempt232 = true;
      else if (origin.cap) flApplied = Math.max(0, flRate - mfnPct);
      else flApplied = flRate;
    }

    var mfnDuty = value * mfnPct / 100;
    var s301Duty = value * s301Applied / 100;
    var s232Duty = value * s232Applied / 100;
    var flDuty = value * flApplied / 100;
    var dutyTotal = mfnDuty + s301Duty + s232Duty + flDuty;

    /* Entry type: informal at or below $2,500 unless the user forces formal. */
    var entry;
    if (i.entry === 'formal') entry = 'formal';
    else if (i.entry === 'informal') entry = 'informal';
    else entry = value <= FEES.informalCeiling ? 'informal' : 'formal';

    var mpf = entry === 'formal' ? mpfFor(value) : { amount: FEES.informal, bound: 'informal', raw: FEES.informal };
    var hmf = mode.hmf ? value * FEES.hmfRate : 0;

    var feeTotal = mpf.amount + hmf;
    var landedTotal = value + freight + insurance + dutyTotal + feeTotal + broker + other;
    var perUnit = qty > 0 ? landedTotal / qty : 0;
    var dutyPerUnit = qty > 0 ? dutyTotal / qty : 0;
    var effectivePct = value > 0 ? (dutyTotal / value) * 100 : 0;
    var landedMultiple = value > 0 ? landedTotal / value : 0;

    /* Baseline: the same shipment with no trade-remedy duty at all. */
    var mfnOnlyTotal = value + freight + insurance + mfnDuty + feeTotal + broker + other;
    var mfnOnlyPerUnit = qty > 0 ? mfnOnlyTotal / qty : 0;
    var addedTotal = landedTotal - mfnOnlyTotal;
    var addedPerUnit = qty > 0 ? addedTotal / qty : 0;

    /* Margin at a chosen retail price. */
    var retail = num(i.retail, 0);
    var revenue = retail * qty;
    var profit = revenue - landedTotal;
    var marginPct = revenue > 0 ? (profit / revenue) * 100 : 0;
    var markupPct = landedTotal > 0 ? (profit / landedTotal) * 100 : 0;
    var breakEven = perUnit;

    /* Cost per $100 of goods, the number sellers compare across suppliers. */
    var per100 = {
      mfn: mfnPct,
      s301: s301Applied,
      s232: s232Applied,
      fl: flApplied,
      fees: value > 0 ? (feeTotal / value) * 100 : 0,
      brokerage: value > 0 ? ((broker + other) / value) * 100 : 0,
      total: value > 0 ? ((landedTotal - value - freight - insurance) / value) * 100 : 0
    };

    var notes = [];
    if (value > 0 && value <= 800) {
      notes.push('The $800 de minimis exemption is suspended for every mode. This shipment still pays duty and an entry fee.');
    }
    if (entry === 'informal') {
      notes.push('Informal entry: the MPF is the flat $' + FEES.informal.toFixed(2) + ' automated fee, not 0.3464% of value.');
    } else if (mpf.bound === 'min') {
      notes.push('MPF is at the ' + FEES.fiscalYear + ' minimum of $' + FEES.mpfMin.toFixed(2) + ' — 0.3464% of this value is less than the floor ($9,984 and under).');
    } else if (mpf.bound === 'max') {
      notes.push('MPF is capped at the ' + FEES.fiscalYear + ' maximum of $' + FEES.mpfMax.toFixed(2) + ' ($193,665 and over). At this size the fee costs you ' + ((FEES.mpfMax / value) * 100).toFixed(3) + '% of value.');
    }
    if (mode.hmf) notes.push('HMF of 0.125% applies because the cargo arrives by sea. Air and courier shipments do not pay it.');
    if (china && s301Applied > 0) notes.push('Section 301 China list duty stacks on the MFN rate and on the 12.5% forced-labor duty.');
    if (flExempt232) notes.push('Section 232 goods pay the 232 duty instead of the Section 301 forced-labor duty — the two do not stack.');
    if (origin.code === 'XX') notes.push('Warning: this origin is not one of the 26 countries built into this estimate, so no Section 301 forced-labor duty is added (0%). The notice covers 60 U.S. trading partners — if this shipment is covered, add its rate from 91 FR 47318 before quoting a landed cost.');
    if (origin.cap && flRate > 0) notes.push(origin.name + ' — the forced-labor rate is a total that includes the MFN rate, so the added duty is ' + flApplied.toFixed(1) + '% here.');
    if (!china && (i.s301 && i.s301 !== 'none')) notes.push('Section 301 China list duty does not apply: the country of origin is ' + origin.name + '.');
    if (s232Pct > 0) notes.push('Section 232 is charged on the full customs value of the article, not on its metal content, for entries from 2026-04-06.');

    return {
      qty: qty,
      unitCost: unitCost,
      value: value,
      freight: freight,
      insurance: insurance,
      broker: broker,
      other: other,
      origin: origin,
      mode: mode,
      entry: entry,
      rates: { mfn: mfnPct, s301: s301Applied, s232: s232Applied, fl: flApplied, flNominal: flRate },
      lines: [
        { key: 'mfn', label: 'MFN duty', rate: mfnPct, amount: mfnDuty, hts: 'HTSUS General column', kind: 'duty' },
        { key: 's301', label: 'Section 301 China', rate: s301Applied, amount: s301Duty, hts: s301.hts, kind: 'duty' },
        { key: 's232', label: 'Section 232', rate: s232Applied, amount: s232Duty, hts: s232.hts, kind: 'duty' },
        { key: 'fl', label: 'Section 301 forced labor', rate: flApplied, amount: flDuty, hts: origin.flHts, kind: 'duty' },
        { key: 'mpf', label: 'Merchandise Processing Fee', rate: entry === 'formal' ? FEES.mpfRate * 100 : 0, amount: mpf.amount, hts: '19 CFR 24.23', kind: 'fee' },
        { key: 'hmf', label: 'Harbor Maintenance Fee', rate: mode.hmf ? FEES.hmfRate * 100 : 0, amount: hmf, hts: '19 CFR 24.24', kind: 'fee' },
        { key: 'broker', label: 'Brokerage & other', rate: 0, amount: broker + other, hts: 'your invoice', kind: 'fee' }
      ],
      mpf: mpf,
      hmf: hmf,
      dutyTotal: dutyTotal,
      feeTotal: feeTotal,
      landedTotal: landedTotal,
      perUnit: perUnit,
      dutyPerUnit: dutyPerUnit,
      effectivePct: effectivePct,
      landedMultiple: landedMultiple,
      mfnOnly: { total: mfnOnlyTotal, perUnit: mfnOnlyPerUnit },
      added: { total: addedTotal, perUnit: addedPerUnit },
      margin: {
        retail: retail,
        revenue: revenue,
        profit: profit,
        perUnitProfit: qty > 0 ? profit / qty : 0,
        marginPct: marginPct,
        markupPct: markupPct,
        breakEven: breakEven,
        priceFor30: perUnit / 0.7,
        priceFor40: perUnit / 0.6,
        priceFor50: perUnit / 0.5
      },
      per100: per100,
      notes: notes,
      disclaimer: DISCLAIMER
    };
  }

  /* ---------- air vs ocean break-even ------------------------------- */
  function breakEven(opt) {
    var o = opt || {};
    var unitCost = Math.max(0, num(o.unitCost, 0));
    var unitsPerCbm = Math.max(0.01, num(o.unitsPerCbm, 1));
    var kgPerUnit = Math.max(0, num(o.kgPerUnit, 0));
    var oceanPerCbm = Math.max(0, num(o.oceanPerCbm, 0));
    var airPerKg = Math.max(0, num(o.airPerKg, 0));
    var transitDiff = Math.max(0, num(o.transitDays, 0));   // ocean days minus air days
    var carryPctYear = Math.max(0, num(o.carryPctYear, 0)); // cost of capital + storage, % a year
    var qty = Math.max(1, Math.round(num(o.qty, 1)));

    var oceanPerUnit = oceanPerCbm / unitsPerCbm;
    var airPerUnit = airPerKg * kgPerUnit;
    var carryPerUnit = unitCost * (carryPctYear / 100) * (transitDiff / 365);
    var oceanAllIn = oceanPerUnit + carryPerUnit; // per unit
    var saving = oceanAllIn - airPerUnit; // >0 means air is cheaper

    /* Value per kg where air freight costs the same as ocean + carrying cost
       (the classic rule-of-thumb crossover, expressed as value density). */
    var oceanPerKg = kgPerUnit > 0 ? oceanPerUnit / kgPerUnit : 0;
    var crossoverValuePerKg = carryPctYear > 0 && transitDiff > 0
      ? (airPerKg - oceanPerKg) / ((carryPctYear / 100) * (transitDiff / 365))
      : null;

    return {
      qty: qty,
      oceanPerUnit: oceanPerUnit,
      airPerUnit: airPerUnit,
      carryPerUnit: carryPerUnit,
      oceanAllIn: oceanAllIn + 0,
      airAllIn: airPerUnit,
      cheaper: saving > 0 ? 'air' : 'ocean',
      deltaPerUnit: Math.abs(saving),
      deltaTotal: Math.abs(saving) * qty,
      crossoverValuePerKg: crossoverValuePerKg,
      crossoverPerUnit: crossoverValuePerKg != null ? crossoverValuePerKg * kgPerUnit : null
    };
  }

  return {
    VERSION: '2026.12',
    DATA_DATE: '2026-12-10',
    FEES: FEES,
    FEE_YEARS: FEE_YEARS,
    ORIGINS: ORIGINS,
    S301: S301,
    S232: S232,
    PRESETS: PRESETS,
    MODES: MODES,
    DISCLAIMER: DISCLAIMER,
    compute: compute,
    mpfFor: mpfFor,
    breakEven: breakEven,
    originByCode: originByCode,
    presetById: presetById,
    s301ById: s301ById,
    s232ById: s232ById
  };
});
