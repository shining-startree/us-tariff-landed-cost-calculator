/* Tariff Desk — whole-shipment landed cost quote.
 *
 * Several HTS lines, one entry. Duty is charged per line; MPF and HMF are
 * charged once for the entry and the cargo. Every rate and fee comes from
 * core.js (TD.compute / TD.mpfFor / TD.FEES) so this page can never drift from
 * the single-product calculator. The LTL class comes from the NMFC 13-band
 * density scale, the same table the Freight Class Lab uses.
 */
(function () {
  'use strict';
  if (!window.TD) return;

  var $ = function (id) { return document.getElementById(id); };
  var esc = function (s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  };

  /* NMFC 13-subprovision density scale, effective 2025-07-19 (Docket 2025-1).
     Bands are half-open: 15.00 pcf is Class 70. */
  var SCALE_VERSION = 'NMFC 13-subprovision density scale (Docket 2025-1, effective 2025-07-19)';
  var SCALE = [
    { min: 0, max: 1, cls: '400' }, { min: 1, max: 2, cls: '300' },
    { min: 2, max: 4, cls: '250' }, { min: 4, max: 6, cls: '175' },
    { min: 6, max: 8, cls: '125' }, { min: 8, max: 10, cls: '100' },
    { min: 10, max: 12, cls: '92.5' }, { min: 12, max: 15, cls: '85' },
    { min: 15, max: 22.5, cls: '70' }, { min: 22.5, max: 30, cls: '65' },
    { min: 30, max: 35, cls: '60' }, { min: 35, max: 50, cls: '55' },
    { min: 50, max: Infinity, cls: '50' }
  ];

  function classFor(pcf) {
    if (!(pcf > 0)) return null;
    for (var i = 0; i < SCALE.length; i++) if (pcf >= SCALE[i].min && pcf < SCALE[i].max) return SCALE[i].cls;
    return '50';
  }

  var nextId = 1;
  var state = { mode: 'ocean', entry: 'auto', active: 0, lines: [] };

  function blankLine(over) {
    var line = {
      id: 'l' + nextId++,
      desc: '',
      hts: '',
      qty: 100,
      unitCost: 5,
      origin: 'CN',
      mfn: 0,
      s301: 'none',
      s232: 'none',
      wt: '',
      l: '',
      w: '',
      h: ''
    };
    return Object.assign(line, over || {});
  }

  /* ---------- formatting ---------- */
  function money(n, d) {
    var dec = d == null ? 2 : d;
    if (!isFinite(n)) n = 0;
    return '$' + n.toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec });
  }
  function pct(n, d) {
    if (!isFinite(n)) n = 0;
    return n.toLocaleString('en-US', { minimumFractionDigits: d == null ? 2 : d, maximumFractionDigits: d == null ? 2 : d }) + '%';
  }
  function num(v) {
    var n = parseFloat(String(v).replace(/[^0-9.\-]/g, ''));
    return isFinite(n) ? n : 0;
  }

  /* ---------- line maths ---------- */
  function lineMath(line) {
    var mode = state.mode === 'ltl' ? 'courier' : state.mode;
    var r = TD.compute({
      qty: num(line.qty),
      unitCost: num(line.unitCost),
      origin: line.origin,
      mode: mode,
      entry: 'formal',
      mfn: num(line.mfn),
      s301: line.s301,
      s232: line.s232,
      freight: 0,
      insurance: 0,
      broker: 0,
      other: 0,
      retail: 0
    });
    var cuft = (num(line.l) * num(line.w) * num(line.h)) / 1728 * Math.max(1, num(line.qty));
    var lb = num(line.wt) * Math.max(1, num(line.qty));
    var pcf = cuft > 0 && lb > 0 ? lb / cuft : null;
    return {
      value: r.value,
      qty: r.qty,
      duty: r.dutyTotal,
      rates: r.rates,
      effectivePct: r.effectivePct,
      cuft: cuft,
      lb: lb,
      pcf: pcf,
      cls: classFor(pcf),
      originName: r.origin.name
    };
  }

  function computeAll() {
    var lines = state.lines.map(function (line) {
      return { line: line, math: lineMath(line) };
    });
    var totalValue = 0, totalDuty = 0, totalCuft = 0, totalLb = 0, totalQty = 0;
    var byRate = { mfn: 0, s301: 0, s232: 0, fl: 0 };
    lines.forEach(function (row) {
      totalValue += row.math.value;
      totalDuty += row.math.duty;
      totalQty += row.math.qty;
      totalCuft += row.math.cuft;
      totalLb += row.math.lb;
      byRate.mfn += row.math.rates.mfn * row.math.value / 100;
      byRate.s301 += row.math.rates.s301 * row.math.value / 100;
      byRate.s232 += row.math.rates.s232 * row.math.value / 100;
      byRate.fl += row.math.rates.fl * row.math.value / 100;
    });

    var entry = state.entry;
    if (entry === 'auto') entry = totalValue <= TD.FEES.informalCeiling ? 'informal' : 'formal';
    var mpf = entry === 'formal'
      ? TD.mpfFor(totalValue)
      : { amount: TD.FEES.informal, bound: 'informal' };
    var hmf = state.mode === 'ocean' ? totalValue * TD.FEES.hmfRate : 0;

    var freight = num($('ship-freight').value);
    var insurance = num($('ship-insurance').value);
    var broker = num($('ship-broker').value);
    var other = num($('ship-other').value);
    var accessorials = state.mode === 'ltl' ? num($('ltl-accessorials').value) : 0;

    var extras = mpf.amount + hmf + freight + insurance + broker + other + accessorials;
    var landed = totalValue + totalDuty + extras;
    var shared = totalValue + extras;

    /* each line carries its own duty and a value-weighted share of the freight
       and the entry fees — the way a landed cost sheet allocates them */
    lines.forEach(function (row) {
      var share = totalValue > 0 ? row.math.value / totalValue : 0;
      row.allocated = row.math.value + row.math.duty + shared * share - row.math.value;
      row.landedTotal = row.math.value + row.math.duty + (extras * share);
      row.perUnit = row.math.qty > 0 ? row.landedTotal / row.math.qty : 0;
    });

    return {
      lines: lines,
      totalValue: totalValue,
      totalDuty: totalDuty,
      totalQty: totalQty,
      byRate: byRate,
      entry: entry,
      mpf: mpf,
      hmf: hmf,
      freight: freight,
      insurance: insurance,
      broker: broker,
      other: other,
      accessorials: accessorials,
      extras: extras,
      landed: landed,
      perUnitAll: totalQty > 0 ? landed / totalQty : 0,
      effectivePct: totalValue > 0 ? (totalDuty / totalValue) * 100 : 0,
      density: totalCuft > 0 && totalLb > 0 ? totalLb / totalCuft : null,
      class: totalCuft > 0 && totalLb > 0 ? classFor(totalLb / totalCuft) : null,
      cuft: totalCuft,
      lb: totalLb
    };
  }

  /* ---------- line editor ---------- */
  function originOptions(selected) {
    return TD.ORIGINS.map(function (o) {
      return '<option value="' + o.code + '"' + (o.code === selected ? ' selected' : '') + '>' + esc(o.name) + '</option>';
    }).join('');
  }
  function s301Options(selected) {
    return TD.S301.map(function (s) {
      return '<option value="' + s.id + '"' + (s.id === selected ? ' selected' : '') + '>' + esc(s.label) + '</option>';
    }).join('');
  }
  function s232Options(selected) {
    return TD.S232.map(function (s) {
      return '<option value="' + s.id + '"' + (s.id === selected ? ' selected' : '') + '>' + esc(s.label) + '</option>';
    }).join('');
  }

  function lineHTML(line, i) {
    return '' +
      '<div class="line' + (i === state.active ? ' is-active' : '') + '" data-id="' + line.id + '" data-i="' + i + '">' +
        '<div class="line-head">' +
          '<span class="line-n">Line ' + (i + 1) + '</span>' +
          '<button type="button" class="line-del" data-act="del"' + (state.lines.length > 1 ? '' : ' disabled') + '>Remove</button>' +
        '</div>' +
        '<div class="line-grid">' +
          '<label class="wide"><span>Description</span><input type="text" data-f="desc" value="' + esc(line.desc) + '" placeholder="Bluetooth speaker, black" maxlength="80"></label>' +
          '<label><span>HTS</span><input type="text" data-f="hts" value="' + esc(line.hts) + '" placeholder="8518.22.00" inputmode="decimal"></label>' +
          '<label><span>Qty</span><input type="number" data-f="qty" min="0" step="1" value="' + esc(line.qty) + '"></label>' +
          '<label><span>Unit cost $</span><input type="number" data-f="unitCost" min="0" step="0.01" value="' + esc(line.unitCost) + '"></label>' +
          '<label><span>Origin</span><select data-f="origin">' + originOptions(line.origin) + '</select></label>' +
          '<label><span>MFN %</span><input type="number" data-f="mfn" min="0" max="1000" step="0.1" value="' + esc(line.mfn) + '"></label>' +
          '<label><span>Section 301</span><select data-f="s301">' + s301Options(line.s301) + '</select></label>' +
          '<label><span>Section 232</span><select data-f="s232">' + s232Options(line.s232) + '</select></label>' +
          '<label><span>Weight / unit lb</span><input type="number" data-f="wt" min="0" step="0.01" value="' + esc(line.wt) + '" placeholder="1.2"></label>' +
          '<label class="dim"><span>L in</span><input type="number" data-f="l" min="0" step="0.1" value="' + esc(line.l) + '"></label>' +
          '<label class="dim"><span>W in</span><input type="number" data-f="w" min="0" step="0.1" value="' + esc(line.w) + '"></label>' +
          '<label class="dim"><span>H in</span><input type="number" data-f="h" min="0" step="0.1" value="' + esc(line.h) + '"></label>' +
        '</div>' +
        '<p class="line-out" data-out></p>' +
      '</div>';
  }

  function renderLines() {
    var box = $('lines');
    box.innerHTML = state.lines.map(lineHTML).join('');
    state.lines.forEach(function (line, i) {
      var el = box.querySelector('.line[data-i="' + i + '"]');
      var out = el.querySelector('[data-out]');
      line._out = out;
      line._node = el;
    });
    refreshLineOutputs(computeAllCache || computeAll());
  }

  function refreshLineOutputs(t) {
    t.lines.forEach(function (row, i) {
      var line = state.lines[i];
      if (!line || !line._out) return;
      var bits = [];
      bits.push('<b>' + money(row.math.value) + '</b> value');
      bits.push('duty <b>' + money(row.math.duty) + '</b> (' + pct(row.math.effectivePct, 1) + ')');
      bits.push('landed <b>' + money(row.landedTotal) + '</b>');
      bits.push('<b>' + money(row.perUnit) + '</b>/unit');
      if (row.math.cls) bits.push('density ' + row.math.pcf.toFixed(1) + ' pcf · Class <b>' + row.math.cls + '</b>');
      var warn = [];
      if (!row.line.hts) warn.push('no HTS code yet');
      if (!num(row.line.mfn) && !num(row.line.qty)) warn.push('no value');
      line._out.innerHTML = bits.join(' · ') + (warn.length ? ' <span class="line-warn">' + warn.join(' · ') + '</span>' : '');
    });
  }

  var computeAllCache = null;

  /* ---------- summary, table, fees ---------- */
  function renderSummary(t) {
    computeAllCache = t;

    $('totals').innerHTML = '' +
      '<div class="total-big"><span class="label">Landed cost</span>' +
        '<b class="value">' + money(t.landed) + '</b>' +
        '<span class="sub">' + t.lines.length + ' lines · ' + t.totalQty.toLocaleString('en-US') + ' units · ' + money(t.perUnitAll) + '/unit blended</span></div>' +
      '<div class="total-side">' +
        '<div><span>Goods value</span><b>' + money(t.totalValue) + '</b></div>' +
        '<div><span>Duty</span><b>' + money(t.totalDuty) + ' · ' + pct(t.effectivePct, 1) + '</b></div>' +
        '<div><span>Entry fees</span><b>' + money(t.mpf.amount + t.hmf) + '</b></div>' +
        '<div><span>Freight &amp; extras</span><b>' + money(t.freight + t.insurance + t.broker + t.other + t.accessorials) + '</b></div>' +
      '</div>';

    $('quote-body').innerHTML = t.lines.map(function (row, i) {
      var line = row.line;
      return '<tr>' +
        '<td>' + esc(line.desc || 'Line ' + (i + 1)) + '</td>' +
        '<td class="mono">' + esc(line.hts || '—') + '</td>' +
        '<td class="n">' + row.math.qty.toLocaleString('en-US') + '</td>' +
        '<td class="n">' + money(num(line.unitCost)) + '</td>' +
        '<td class="n">' + money(row.math.value) + '</td>' +
        '<td class="n">' + money(row.math.duty) + '<small>' + pct(row.math.effectivePct, 1) + '</small></td>' +
        '<td class="n">' + money(row.perUnit) + '</td>' +
        '</tr>';
    }).join('');
    $('quote-foot').innerHTML =
      '<tr class="total"><td colspan="2">Whole shipment</td>' +
      '<td class="n">' + t.totalQty.toLocaleString('en-US') + '</td><td class="n"></td>' +
      '<td class="n">' + money(t.totalValue) + '</td>' +
      '<td class="n">' + money(t.totalDuty) + '<small>' + pct(t.effectivePct, 1) + '</small></td>' +
      '<td class="n">' + money(t.perUnitAll) + '</td></tr>';

    var by = t.byRate;
    var feeRows = [
      { label: 'MFN duty', amount: by.mfn, note: 'Column 1 general rate, per line' },
      { label: 'Section 301 China', amount: by.s301, note: 'list rate or 2024-review rate, goods of China only' },
      { label: 'Section 232', amount: by.s232, note: 'national-security duty, per line' },
      { label: 'Section 301 forced labor', amount: by.fl, note: 'by country of origin' },
      { label: 'Merchandise Processing Fee', amount: t.mpf.amount, note: t.entry === 'informal' ? 'informal entry, flat $' + TD.FEES.informal.toFixed(2) : pct(TD.FEES.mpfRate * 100, 4) + ' of total value, ' + t.mpf.bound + ' bound' },
      { label: 'Harbor Maintenance Fee', amount: t.hmf, note: t.hmf > 0 ? '0.125% of ocean cargo value' : 'not charged on air, courier or truck' },
      { label: 'Freight', amount: t.freight, note: 'whole shipment' },
      { label: 'Cargo insurance', amount: t.insurance, note: '' },
      { label: 'LTL accessorials', amount: t.accessorials, note: t.accessorials > 0 ? 'liftgate, residential, inside, appointment' : '' },
      { label: 'Brokerage & other', amount: t.broker + t.other, note: 'per entry' }
    ].filter(function (r) { return r.amount > 0.004 || r.label === 'Merchandise Processing Fee'; });

    $('fees').innerHTML = '<h3>Where the money goes</h3><table class="fee-table"><tbody>' +
      feeRows.map(function (r) {
        return '<tr><td>' + esc(r.label) + '<small>' + esc(r.note) + '</small></td><td class="n">' + money(r.amount) + '</td></tr>';
      }).join('') +
      '<tr class="total"><td>Landed cost</td><td class="n">' + money(t.landed) + '</td></tr>' +
      '</tbody></table>';

    var ltl = $('ltl-out');
    if (state.mode === 'ltl') {
      ltl.hidden = false;
      ltl.innerHTML = t.class
        ? '<h3>LTL class for this shipment</h3>' +
          '<p>Total cube <b>' + t.cuft.toFixed(1) + ' ft³</b>, gross weight <b>' + Math.round(t.lb).toLocaleString('en-US') + ' lb</b>, density <b>' +
          t.density.toFixed(1) + ' pcf</b> → density-suggested class <b>' + t.class + '</b>.</p>' +
          '<p class="fine">' + esc(SCALE_VERSION) + '. A class from density only: the commodity\'s NMFC item still governs, and the carrier may reweigh.</p>'
        : '<h3>LTL class for this shipment</h3><p>Add weight and dimensions to any line and the density class appears here.</p>';
    } else {
      ltl.hidden = true;
    }
    var ltlParams = new URLSearchParams();
    if (t.class) ltlParams.set('class', t.class);
    if (t.freight > 0) ltlParams.set('freight', t.freight.toFixed(2));
    if (t.totalQty > 0) ltlParams.set('units', String(t.totalQty));
    if (t.totalQty > 0 && t.totalValue > 0) ltlParams.set('cost', (t.totalValue / t.totalQty).toFixed(2));
    if (t.lb > 0) ltlParams.set('weight', Math.round(t.lb));
    if (t.cuft > 0) ltlParams.set('cube', t.cuft.toFixed(1));
    $('to-ltl').href = 'https://ltl.starlightweblab.com/landed-cost/?' + ltlParams.toString();

    $('rate-stamp').textContent = 'rates checked ' + TD.DATA_DATE;
    $('disclaimer').textContent = TD.DISCLAIMER;
    buildPrintSheet(t);
  }

  /* ---------- print + CSV ---------- */
  function buildPrintSheet(t) {
    var d = new Date();
    var today = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
    var origins = {};
    state.lines.forEach(function (l) { origins[l.origin] = (origins[l.origin] || 0) + 1; });
    var originText = Object.keys(origins).map(function (code) {
      return (TD.originByCode(code) || { name: code }).name;
    }).join(', ');

    var rows = t.lines.map(function (row, i) {
      var line = row.line;
      return '<tr><td>' + esc(line.desc || 'Line ' + (i + 1)) + '<br><span class="ps-code">' + esc(line.hts || 'no HTS') + '</span></td>' +
        '<td class="n">' + row.math.qty.toLocaleString('en-US') + '</td>' +
        '<td class="n">' + money(num(line.unitCost)) + '</td>' +
        '<td class="n">' + money(row.math.value) + '</td>' +
        '<td class="n">' + pct(row.math.rates.mfn, row.math.rates.mfn % 1 ? 1 : 0) + ' / ' +
          pct(row.math.rates.s301, 0) + ' / ' + pct(row.math.rates.s232, 0) + ' / ' + pct(row.math.rates.fl, 1) + '</td>' +
        '<td class="n">' + money(row.math.duty) + '</td>' +
        '<td class="n">' + money(row.perUnit) + '</td></tr>';
    }).join('');

    $('ship-print').innerHTML =
      '<h1>Landed cost quote</h1>' +
      '<p class="ps-meta">' + today + ' · ' + t.lines.length + ' lines · ' + esc(originText) + ' → US · ' +
        (state.mode === 'ltl' ? 'LTL truck' : state.mode) + ' · ' + t.entry + ' entry · rates checked ' + TD.DATA_DATE + '</p>' +
      '<table><thead><tr><th>Item</th><th class="n">Qty</th><th class="n">Unit</th><th class="n">Value</th>' +
        '<th class="n">MFN / 301 / 232 / FL</th><th class="n">Duty</th><th class="n">Landed / unit</th></tr></thead><tbody>' +
        rows +
        '<tr class="total"><td>Whole shipment</td><td class="n">' + t.totalQty + '</td><td class="n"></td>' +
        '<td class="n">' + money(t.totalValue) + '</td><td class="n"></td><td class="n">' + money(t.totalDuty) +
        '</td><td class="n">' + money(t.perUnitAll) + '</td></tr></tbody></table>' +
      '<table><tbody>' +
        '<tr><td>Freight, insurance, brokerage and other</td><td class="n"></td><td class="n">' +
          money(t.freight + t.insurance + t.broker + t.other + t.accessorials) + '</td></tr>' +
        '<tr><td>Merchandise Processing Fee (' + t.entry + ')</td><td class="n"></td><td class="n">' + money(t.mpf.amount) + '</td></tr>' +
        '<tr><td>Harbor Maintenance Fee</td><td class="n"></td><td class="n">' + money(t.hmf) + '</td></tr>' +
        '<tr class="total"><td>Landed cost</td><td class="n">' + t.totalQty + ' units</td><td class="n">' + money(t.landed) + '</td></tr>' +
      '</tbody></table>' +
      (t.class ? '<table><tbody><tr><td>LTL density class</td><td class="n">' + t.density.toFixed(1) + ' pcf · ' + t.cuft.toFixed(1) + ' ft³ · ' + Math.round(t.lb) + ' lb</td><td class="n">Class ' + t.class + '</td></tr></tbody></table>' : '') +
      '<p class="ps-note">' + esc(TD.DISCLAIMER) + ' Quotes are valid for the date on this sheet; duty rates and CBP fees change by notice. ' +
        'Prepared with Tariff Desk (whole-shipment quote) by Starlight Web Lab — tariff.starlightweblab.com/shipment/.</p>';
  }

  function csvText(t) {
    var head = ['line', 'description', 'hts', 'qty', 'unit_cost_usd', 'goods_value_usd', 'origin', 'mfn_pct', 's301_pct', 's232_pct', 'forced_labor_pct',
      'duty_usd', 'landed_allocated_usd', 'landed_per_unit_usd', 'weight_lb', 'density_pcf', 'ltl_class'];
    function q(v) {
      var s = String(v == null ? '' : v);
      return /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
    }
    var rows = [head.join(',')];
    t.lines.forEach(function (row, i) {
      var l = row.line;
      rows.push([
        i + 1, l.desc || '', l.hts || '', row.math.qty, num(l.unitCost).toFixed(2), row.math.value.toFixed(2),
        (TD.originByCode(l.origin) || { code: l.origin }).code,
        row.math.rates.mfn, row.math.rates.s301, row.math.rates.s232, row.math.rates.fl,
        row.math.duty.toFixed(2), row.landedTotal.toFixed(2), row.perUnit.toFixed(2),
        row.math.lb ? Math.round(row.math.lb) : '', row.math.pcf ? row.math.pcf.toFixed(2) : '', row.math.cls || ''
      ].map(q).join(','));
    });
    rows.push('');
    rows.push(['shipment', 'goods value', '', '', '', t.totalValue.toFixed(2)].join(','));
    rows.push(['shipment', 'duty', '', '', '', t.totalDuty.toFixed(2)].join(','));
    rows.push(['shipment', 'mpf', '', '', '', t.mpf.amount.toFixed(2)].join(','));
    rows.push(['shipment', 'hmf', '', '', '', t.hmf.toFixed(2)].join(','));
    rows.push(['shipment', 'freight+insurance+broker+other+accessorials', '', '', '',
      (t.freight + t.insurance + t.broker + t.other + t.accessorials).toFixed(2)].join(','));
    rows.push(['shipment', 'landed total', '', '', '', t.landed.toFixed(2)].join(','));
    rows.push(['shipment', 'landed per unit (blended)', '', '', '', t.perUnitAll.toFixed(2)].join(','));
    rows.push(['shipment', 'entry type', '', '', '', t.entry].join(','));
    rows.push(['shipment', 'ltl class', '', '', '', t.class || ''].join(','));
    rows.push(['shipment', 'rates checked', '', '', '', TD.DATA_DATE].join(','));
    return rows.join('\r\n');
  }

  function download(name, text, type) {
    var blob = new Blob([text], { type: type || 'text/csv;charset=utf-8' });
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url;
    a.download = name;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 4000);
  }

  /* ---------- events ---------- */
  function setSeg(group, value) {
    document.querySelectorAll('[data-seg="' + group + '"] button').forEach(function (b) {
      var key = group === 'mode' ? 'mode' : 'entry';
      b.setAttribute('aria-pressed', b.dataset[key] === value ? 'true' : 'false');
    });
  }

  function recalc() {
    var t = computeAll();
    refreshLineOutputs(t);
    renderSummary(t);
  }

  function updateLtlVisibility() {
    $('ltl-field').hidden = state.mode !== 'ltl';
  }

  function wire() {
    document.querySelectorAll('[data-seg="mode"] button').forEach(function (b) {
      b.addEventListener('click', function () {
        state.mode = b.dataset.mode;
        setSeg('mode', state.mode);
        updateLtlVisibility();
        recalc();
      });
    });
    document.querySelectorAll('[data-seg="entry"] button').forEach(function (b) {
      b.addEventListener('click', function () {
        state.entry = b.dataset.entry;
        setSeg('entry', state.entry);
        recalc();
      });
    });
    ['ship-freight', 'ship-insurance', 'ship-broker', 'ship-other', 'ltl-accessorials'].forEach(function (id) {
      $(id).addEventListener('input', recalc);
    });

    var lines = $('lines');
    lines.addEventListener('focusin', function (ev) {
      var card = ev.target.closest('.line');
      if (!card) return;
      var i = Number(card.dataset.i);
      if (i !== state.active) {
        state.active = i;
        document.querySelectorAll('.line').forEach(function (n) { n.classList.toggle('is-active', n === card); });
      }
    });
    lines.addEventListener('input', function (ev) {
      var card = ev.target.closest('.line');
      if (!card) return;
      var i = Number(card.dataset.i);
      var field = ev.target.dataset.f;
      if (!field) return;
      state.lines[i][field] = ev.target.value;
      recalc();
    });
    lines.addEventListener('change', function (ev) {
      var card = ev.target.closest('.line');
      if (!card || ev.target.tagName !== 'SELECT') return;
      var i = Number(card.dataset.i);
      state.lines[i][ev.target.dataset.f] = ev.target.value;
      recalc();
    });
    lines.addEventListener('click', function (ev) {
      var del = ev.target.closest('[data-act="del"]');
      if (!del) return;
      var card = ev.target.closest('.line');
      var i = Number(card.dataset.i);
      if (state.lines.length <= 1) return;
      state.lines.splice(i, 1);
      state.active = Math.max(0, Math.min(state.active, state.lines.length - 1));
      renderLines();
      recalc();
    });

    $('add-line').addEventListener('click', function () {
      state.lines.push(blankLine());
      state.active = state.lines.length - 1;
      renderLines();
      recalc();
    });

    $('example-lines').addEventListener('click', function () {
      loadExample();
    });

    $('print-btn').addEventListener('click', function () { window.print(); });

    $('csv-btn').addEventListener('click', function () {
      var t = computeAll();
      var stamp = new Date().toISOString().slice(0, 10);
      download('landed-cost-quote-' + stamp + '.csv', csvText(t));
      $('line-status').textContent = 'CSV downloaded — one row per line, plus the shipment totals.';
    });

    $('copy-btn').addEventListener('click', function () {
      var t = computeAll();
      var text = 'Landed cost ' + money(t.landed) + ' for ' + t.lines.length + ' lines (' + t.totalQty + ' units)\n' +
        'Goods ' + money(t.totalValue) + ' · duty ' + money(t.totalDuty) + ' (' + pct(t.effectivePct, 1) + ') · ' +
        'MPF ' + money(t.mpf.amount) + ' · HMF ' + money(t.hmf) + '\n' +
        'Freight and extras ' + money(t.freight + t.insurance + t.broker + t.other + t.accessorials) + ' · blended ' + money(t.perUnitAll) + '/unit\n' +
        (t.class ? 'LTL class ' + t.class + ' at ' + t.density.toFixed(1) + ' pcf\n' : '') +
        'Estimate — Tariff Desk, rates checked ' + TD.DATA_DATE;
      var done = function () { $('line-status').textContent = 'Summary copied.'; };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, function () { $('line-status').textContent = 'Copy blocked by the browser.'; });
      } else {
        $('line-status').textContent = 'Copy is not available in this browser.';
      }
    });

    /* HTS search fills the active line */
    var htsForm = $('hts-mini-form');
    if (htsForm && window.TD.hts) {
      htsForm.addEventListener('submit', function (ev) {
        ev.preventDefault();
        searchForLine();
      });
      var timer = null;
      $('hts-mini-q').addEventListener('input', function () {
        clearTimeout(timer);
        timer = setTimeout(searchForLine, 350);
      });
      $('hts-mini-results').addEventListener('click', function (ev) {
        var btn = ev.target.closest('.hts-use');
        if (btn) applyHts(btn.dataset.code);
      });
    }
  }

  var lastHts = [];

  function searchForLine() {
    var q = ($('hts-mini-q').value || '').trim();
    if (!q) {
      $('hts-mini-results').innerHTML = '';
      return;
    }
    window.TD.hts.load().then(function () {
      lastHts = window.TD.hts.search(q, { limit: 10, includeCh99: false });
      var ul = $('hts-mini-results');
      if (!lastHts.length) {
        ul.innerHTML = '<li class="hts-empty">No line matched <b>' + esc(q) + '</b>. Try a plainer word or a code prefix.</li>';
        return;
      }
      ul.innerHTML = lastHts.map(function (r) {
        var parsed = window.TD.hts.parseRate(r.general);
        var cls = parsed.pct === 0 ? 'is-free' : parsed.pct === null ? 'is-specific' : '';
        return '<li class="hts-result">' +
          '<div><span class="hts-code">' + esc(r.code) + '</span>' +
          '<span class="hts-rate ' + cls + '">' + esc(r.general || 'no general rate') + '</span>' +
          '<p class="hts-path">' + esc(r.path) + '</p></div>' +
          '<button type="button" class="btn btn-ghost btn-sm hts-use" data-code="' + esc(r.code) + '">Fill line ' + (state.active + 1) + '</button>' +
          '</li>';
      }).join('');
    }).catch(function () {
      $('hts-mini-results').innerHTML = '<li class="hts-empty">The HTS index could not be loaded. Reload, or read the code on hts.usitc.gov.</li>';
    });
  }

  function applyHts(code) {
    var row = null;
    for (var i = 0; i < lastHts.length; i++) if (lastHts[i].code === code) row = lastHts[i];
    if (!row) return;
    var line = state.lines[state.active];
    if (!line) return;
    line.hts = row.code;
    if (!line.desc) line.desc = row.desc || row.path.split(' > ').pop();
    var parsed = window.TD.hts.parseRate(row.general);
    if (parsed.pct !== null) line.mfn = parsed.pct;
    renderLines();
    recalc();
    $('line-status').textContent = 'Line ' + (state.active + 1) + ': HTS ' + row.code +
      (parsed.pct === null ? ' — this line is not a plain percentage (' + row.general + '); enter the ad valorem equivalent.' : ' at ' + row.general + '.');
  }

  function loadExample() {
    state.lines = [
      blankLine({ desc: 'Bluetooth speaker', hts: '8518.22.00', qty: 300, unitCost: 18, origin: 'CN', mfn: 0, s301: 'l4a', wt: 1.4, l: 9, w: 5, h: 4 }),
      blankLine({ desc: 'LED desk lamp', hts: '9405.21.60', qty: 200, unitCost: 9, origin: 'CN', mfn: 6, s301: 'l3', wt: 2.1, l: 18, w: 8, h: 14 }),
      blankLine({ desc: 'Stainless steel pan', hts: '7323.93.00', qty: 120, unitCost: 8, origin: 'VN', mfn: 2, s301: 'none', s232: 'metals', wt: 3.2, l: 20, w: 20, h: 6 })
    ];
    state.active = 0;
    state.mode = 'ocean';
    state.entry = 'auto';
    setSeg('mode', 'ocean');
    setSeg('entry', 'auto');
    updateLtlVisibility();
    $('ship-freight').value = '1450';
    $('ship-insurance').value = '90';
    $('ship-broker').value = '175';
    $('ship-other').value = '45';
    renderLines();
    recalc();
    $('line-status').textContent = 'Example order loaded: 620 units across three HTS lines from China and Vietnam, by ocean.';
  }

  /** Arrive from the LTL tool: #f=<freight per unit>&u=<units>&c=<unit cost>&class=<cls> */
  function fromLink() {
    var raw = location.hash ? location.hash.slice(1) : location.search.replace(/^\?/, '');
    if (!raw) return null;
    var p = new URLSearchParams(raw);
    var out = {};
    ['f', 'u', 'c', 'class', 'freight'].forEach(function (k) {
      if (p.has(k)) out[k] = p.get(k);
    });
    return Object.keys(out).length ? out : null;
  }

  function boot() {
    state.lines = [blankLine({ desc: 'Bluetooth speaker', hts: '8518.22.00', qty: 100, unitCost: 18, origin: 'CN', mfn: 0, s301: 'l4a', wt: 1.4, l: 9, w: 5, h: 4 })];

    var from = fromLink();
    if (from) {
      var units = num(from.u);
      var unitCost = num(from.c);
      var freightPerUnit = num(from.f);
      if (units > 0) state.lines[0].qty = units;
      if (unitCost > 0) state.lines[0].unitCost = unitCost;
      if (units > 0 && freightPerUnit > 0) $('ship-freight').value = String(Math.round(units * freightPerUnit));
      else if (from.freight) $('ship-freight').value = from.freight;
      if (state.mode === 'ocean' && (freightPerUnit > 0 || from.freight)) state.mode = 'ltl';
      setSeg('mode', state.mode);
      updateLtlVisibility();
    }
    renderLines();
    wire();
    updateLtlVisibility();
    recalc();
    if (from) {
      $('line-status').textContent = 'Came from the LTL tool' + (from['class'] ? ' with freight class ' + from['class'] : '') +
        ': its freight per unit and unit count are in line 1. These are your numbers to confirm, not a carrier quote.';
    }
    document.documentElement.dataset.shipmentReady = '1';
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();

  /* exposed for the headless test */
  window.TD_SHIPMENT = {
    state: state,
    compute: computeAll,
    csv: function () { return csvText(computeAll()); },
    addLine: function (over) { state.lines.push(blankLine(over)); renderLines(); recalc(); },
    loadExample: loadExample,
    applyHts: applyHts
  };
})();
