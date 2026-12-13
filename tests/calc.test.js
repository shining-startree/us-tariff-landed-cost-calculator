/* Hand-checked tests for core.js. Run: node tests/calc.test.js */
const TD = (typeof require === 'function' && typeof module === 'object' && module.exports) ? require('../core.js') : window.TD;
let pass = 0, fail = 0;

function near(a, b, tol = 0.005) { return Math.abs(a - b) <= tol; }
function eq(name, actual, expected, tol) {
  const ok = typeof expected === 'number' ? near(actual, expected, tol || 0.005) : actual === expected;
  if (ok) { pass++; }
  else { fail++; console.log(`FAIL ${name}: got ${actual}, expected ${expected}`); }
}

/* 1. T-shirt, 500 units at $4, China, ocean, informal entry.
   value 2,000 · MFN 16.5% = 330 · 301 4A 7.5% = 150 · FL 12.5% = 250
   MPF informal 2.77 · HMF 2.50 · broker 150 · freight 600 · insurance 50 */
const a = TD.compute({
  unitCost: 4, qty: 500, origin: 'CN', mode: 'ocean', mfn: 16.5, s301: 'l4a',
  freight: 600, insurance: 50, broker: 150, other: 0, retail: 24
});
eq('1 value', a.value, 2000);
eq('1 mfn', a.lines[0].amount, 330);
eq('1 s301', a.lines[1].amount, 150);
eq('1 fl', a.lines[3].amount, 250);
eq('1 entry', a.entry, 'informal');
eq('1 mpf', a.mpf.amount, 2.77);
eq('1 hmf', a.hmf, 2.5);
eq('1 duty total', a.dutyTotal, 730);
eq('1 landed', a.landedTotal, 3535.27, 0.01);
eq('1 per unit', a.perUnit, 7.07054, 0.0001);
eq('1 effective', a.effectivePct, 36.5);
eq('1 mfn only', a.mfnOnly.total, 3135.27, 0.01);
eq('1 added', a.added.total, 400);
eq('1 margin', a.margin.marginPct, (12000 - 3535.27) / 12000 * 100, 0.0001);

/* 2. Power bank, 100 at $50, China, air, 2024-review 25%.
   value 5,000 · MFN 3.4% = 170 · 301 25% = 1,250 · FL 12.5% = 625
   formal entry, MPF min 34.58 · no HMF */
const b = TD.compute({
  unitCost: 50, qty: 100, origin: 'CN', mode: 'air', mfn: 3.4, s301: 'r25',
  freight: 400, insurance: 0, broker: 120, other: 0
});
eq('2 entry', b.entry, 'formal');
eq('2 duty', b.dutyTotal, 2045);
eq('2 mpf min', b.mpf.amount, 34.58);
eq('2 mpf bound', b.mpf.bound, 'min');
eq('2 hmf', b.hmf, 0);
eq('2 landed', b.landedTotal, 5000 + 400 + 2045 + 34.58 + 120);

/* 3. MPF maximum binds above $193,665 */
const c = TD.compute({ unitCost: 200, qty: 1000, origin: 'US', mode: 'air', mfn: 0, s301: 'none', broker: 0 });
eq('3 value', c.value, 200000);
eq('3 mpf max', c.mpf.amount, 670.86);
eq('3 mpf bound', c.mpf.bound, 'max');
eq('3 no duties', c.dutyTotal, 0);

/* 4. Section 232 replaces the forced-labor duty (China, metals 50%) */
const d = TD.compute({ unitCost: 10, qty: 100, origin: 'CN', mode: 'ocean', mfn: 2, s232: 'metals' });
eq('4 s232', d.lines[2].amount, 500);
eq('4 fl zero', d.lines[3].amount, 0);
eq('4 duty', d.dutyTotal, 20 + 500);

/* 5. Annex III cap covers MFN: 15% total on a 5% MFN good */
const e = TD.compute({ unitCost: 10, qty: 1000, origin: 'CN', mode: 'ocean', mfn: 5, s232: 'ind' });
eq('5 s232 applied', e.rates.s232, 10);
eq('5 duty', e.dutyTotal, 500 + 1000);

/* 6. Japan cap: 12.5% total includes MFN 3.4% → added 9.1% */
const f = TD.compute({ unitCost: 100, qty: 10, origin: 'JP', mode: 'ocean', mfn: 3.4, s301: 'l3' });
eq('6 fl', f.rates.fl, 9.1);
eq('6 s301 ignored', f.lines[1].amount, 0);
eq('6 duty', f.dutyTotal, 34 + 91);

/* 7. Japan cap that MFN already exceeds → no added duty */
const g = TD.compute({ unitCost: 10, qty: 10, origin: 'JP', mfn: 15 });
eq('7 fl zero', g.rates.fl, 0);

/* 8. Vietnam 12.5% stacks with no China list duty */
const h = TD.compute({ unitCost: 10, qty: 100, origin: 'VN', mode: 'air', mfn: 10, s301: 'l3' });
eq('8 s301 zero', h.lines[1].amount, 0);
eq('8 fl', h.lines[3].amount, 125);

/* 9. Presets carry real HTS rates */
const tshirt = TD.presetById('tee');
eq('9 tee hts', tshirt.hts, '6109.10.00');
eq('9 tee mfn', tshirt.mfn, 16.5);
eq('9 tee list', tshirt.list, 'l4a');
eq('9 powerbank review', TD.presetById('powerbank').list, 'r25');

/* 10. Air vs ocean break-even: 2 units per cbm, $120/cbm ocean, 0.4 kg/unit,
       $5.5/kg air, 30 days difference, 12%/yr carrying cost, $20 unit cost.
       ocean/unit 60 · air/unit 2.2 · carry 20*0.12*30/365 = 0.197 */
const be = TD.breakEven({ unitCost: 20, unitsPerCbm: 2, kgPerUnit: 0.4, oceanPerCbm: 120, airPerKg: 5.5, transitDays: 30, carryPctYear: 12, qty: 500 });
eq('10 ocean/unit', be.oceanPerUnit, 60);
eq('10 air/unit', be.airPerUnit, 2.2);
eq('10 carry', be.carryPerUnit, 20 * 0.12 * 30 / 365, 0.0001);
eq('10 cheaper', be.cheaper, 'air');
eq('10 delta', be.deltaPerUnit, 60 + 20 * 0.12 * 30 / 365 - 2.2, 0.0001);

/* 11. Guardrails: zero quantity does not produce NaN */
const z = TD.compute({ unitCost: 0, qty: 0, origin: 'CN', mfn: 10, s301: 'l3' });
eq('11 per unit', z.perUnit, 0);
eq('11 effective', z.effectivePct, 0);
eq('11 margin finite', isFinite(z.margin.marginPct), true);

/* 12. Notes fire for the de minimis and MPF limits */
const n = TD.compute({ unitCost: 3, qty: 100, origin: 'CN', mfn: 5, s301: 'l4a' });
eq('12 de minimis note', n.notes.some(s => /de minimis/.test(s)), true);
eq('12 informal note', n.notes.some(s => /Informal entry/.test(s)), true);

/* 13. An origin outside the 26-country list is never silently 0% */
const other = TD.compute({ unitCost: 20, qty: 100, origin: 'XX', mfn: 5 });
eq('13 other origin zero duty', other.rates.fl, 0);
eq('13 other origin warns', other.notes.some(s => /Warning/.test(s) && /0%/.test(s)), true);
eq('13 other origin names the notice', other.notes.some(s => /91 FR 47318/.test(s)), true);
const listed = TD.compute({ unitCost: 20, qty: 100, origin: 'VN', mfn: 5 });
eq('13 listed origin does not warn', listed.notes.some(s => /Warning/.test(s)), false);

console.log(`${pass} passed, ${fail} failed`);
if (typeof process !== 'undefined' && process.exit) process.exit(fail ? 1 : 0);
window.__TD_TEST = { pass, fail };
