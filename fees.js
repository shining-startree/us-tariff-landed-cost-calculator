/* Tariff Desk — MPF & HMF calculator UI. */
(function () {
  'use strict';
  if (!window.TD) return;
  var $ = function (id) { return document.getElementById(id); };
  var state = { entry: 'auto', mode: 'ocean', year: '2027' };

  function money(n, d) {
    return '$' + (isFinite(n) ? n : 0).toLocaleString('en-US', { minimumFractionDigits: d == null ? 2 : d, maximumFractionDigits: d == null ? 2 : d });
  }
  function pct(n) { return (isFinite(n) ? n : 0).toFixed(4) + '%'; }

  function render() {
    var value = Math.max(0, parseFloat($('f-value').value) || 0);
    var y = TD.FEE_YEARS[state.year];
    var entry = state.entry === 'auto' ? (value <= TD.FEES.informalCeiling ? 'informal' : 'formal') : state.entry;
    var mpf = entry === 'formal' ? TD.mpfFor(value, state.year) : { amount: y.informal, bound: 'informal', year: y };
    var hmf = state.mode === 'ocean' ? value * TD.FEES.hmfRate : 0;
    var total = mpf.amount + hmf;
    if ($('fee-stamp')) $('fee-stamp').textContent = y.fiscalYear;

    $('fee-total').innerHTML = '<span class="cur">$</span>' + total.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    $('fee-sub').innerHTML =
      '<span>' + entry + ' entry</span><span>MPF <b>' + money(mpf.amount) + '</b></span>' +
      '<span>HMF <b>' + money(hmf) + '</b></span>';
    $('fee-legend').innerHTML =
      '<div class="legend-row"><span class="swatch" style="background:#B23327"></span>' +
      '<span class="nm">Merchandise Processing Fee<small>' + (entry === 'formal' ? (mpf.bound === 'min' ? 'at the ' + y.fiscalYear + ' minimum' : mpf.bound === 'max' ? 'at the ' + y.fiscalYear + ' maximum' : '0.3464% of value') : 'flat informal fee') + '</small></span>' +
      '<span class="rate">' + (entry === 'formal' ? '0.3464%' : 'flat') + '</span><span class="amt">' + money(mpf.amount) + '</span></div>' +
      '<div class="legend-row' + (hmf ? '' : ' is-zero') + '"><span class="swatch" style="background:#A79A87"></span>' +
      '<span class="nm">Harbor Maintenance Fee<small>' + (state.mode === 'ocean' ? '0.125% · ocean cargo' : 'not charged on air or courier') + '</small></span>' +
      '<span class="rate">' + (state.mode === 'ocean' ? '0.125%' : '—') + '</span><span class="amt">' + money(hmf) + '</span></div>';

    var eff = value > 0 ? total / value * 100 : 0;
    $('fee-eff').textContent = pct(eff);
    $('fee-eff-label').textContent = 'of ' + money(value, 0) + ' customs value';

    chart(value, state.year, entry);
    table(state.year, state.mode);

    var notes = [];
    if (entry === 'informal') notes.push('Informal entry at ' + money(value, 0) + ': the flat ' + money(y.informal) + ' replaces the ad valorem fee. The ceiling on informal entry is $2,500 of customs value, and some goods (quota, AD/CVD, partner-agency) must still be entered formally.');
    else if (mpf.bound === 'min') notes.push('The ' + money(y.min) + ' minimum binds: 0.3464% of this value is ' + money(mpf.raw) + '. The minimum applies at or below ' + money(y.minThreshold, 0) + '.');
    else if (mpf.bound === 'max') notes.push('The ' + money(y.max) + ' maximum binds: 0.3464% would be ' + money(mpf.raw) + '. The cap applies at or above ' + money(y.maxThreshold, 0) + ', so the fee falls to ' + pct(eff) + ' of value.');
    else notes.push('Straight 0.3464%: neither limit is in play. The floor binds below ' + money(y.minThreshold, 0) + ' and the ceiling above ' + money(y.maxThreshold, 0) + '.');
    if (state.mode === 'ocean') notes.push('HMF is 0.125% of cargo value and applies because the goods arrive at a US seaport. It is not a duty and is not capped.');
    else notes.push('Air and courier cargo pay no HMF. The saving on this entry against ocean would be ' + money(value * 0.00125) + '.');
    notes.push('Both limits reset each 1 October under the FAST Act. The 0.3464% rate has not changed since 2017.');
    $('fee-notes').innerHTML = notes.map(function (n) { return '<li>' + n + '</li>'; }).join('');
  }

  /* fee curve: value on a log axis, fee on the vertical */
  function chart(value, year, entry) {
    var W = 320, H = 150, pad = { l: 6, r: 6, t: 10, b: 18 };
    var y = TD.FEE_YEARS[year];
    var lo = 1000, hi = 1000000;
    var maxFee = y.max * 1.15;
    var x = function (v) { return pad.l + (Math.log(v / lo) / Math.log(hi / lo)) * (W - pad.l - pad.r); };
    var yy = function (f) { return H - pad.b - Math.min(f / maxFee, 1) * (H - pad.t - pad.b); };
    var pts = [];
    for (var v = lo; v <= hi; v *= 1.06) {
      var f = entry === 'formal' ? TD.mpfFor(v, year).amount : y.informal;
      pts.push(x(v).toFixed(1) + ',' + yy(f).toFixed(1));
    }
    var dot = entry === 'formal'
      ? '<circle cx="' + x(Math.max(lo, Math.min(hi, value))).toFixed(1) + '" cy="' + yy(TD.mpfFor(value, year).amount).toFixed(1) + '" r="4" fill="#fff" stroke="#B23327" stroke-width="2"/>'
      : '<circle cx="' + x(Math.max(lo, Math.min(hi, value))).toFixed(1) + '" cy="' + yy(y.informal).toFixed(1) + '" r="4" fill="#fff" stroke="#B23327" stroke-width="2"/>';
    $('fee-chart').innerHTML =
      '<svg viewBox="0 0 ' + W + ' ' + H + '" width="100%" height="' + H + '" role="img" aria-label="MPF curve: flat at the minimum, then 0.3464% of value, then flat at the maximum">' +
      '<line x1="' + pad.l + '" y1="' + yy(y.min).toFixed(1) + '" x2="' + (W - pad.r) + '" y2="' + yy(y.min).toFixed(1) + '" stroke="rgba(252,249,242,.16)" stroke-dasharray="3 3"/>' +
      '<line x1="' + pad.l + '" y1="' + yy(y.max).toFixed(1) + '" x2="' + (W - pad.r) + '" y2="' + yy(y.max).toFixed(1) + '" stroke="rgba(252,249,242,.16)" stroke-dasharray="3 3"/>' +
      '<polyline points="' + pts.join(' ') + '" fill="none" stroke="#C9553F" stroke-width="2" stroke-linejoin="round"/>' +
      dot +
      '<text x="' + pad.l + '" y="' + (H - 5) + '" fill="rgba(252,249,242,.45)" font-size="8" font-family="ui-monospace, monospace">$1k</text>' +
      '<text x="' + (W - pad.r) + '" y="' + (H - 5) + '" fill="rgba(252,249,242,.45)" font-size="8" text-anchor="end" font-family="ui-monospace, monospace">$1M</text>' +
      '<text x="' + (pad.l + 2) + '" y="' + (yy(y.max) - 3) + '" fill="rgba(252,249,242,.5)" font-size="8" font-family="ui-monospace, monospace">' + money(y.max) + ' cap</text>' +
      '<text x="' + (pad.l + 2) + '" y="' + (yy(y.min) - 3) + '" fill="rgba(252,249,242,.5)" font-size="8" font-family="ui-monospace, monospace">' + money(y.min) + ' floor</text>' +
      '</svg>';
  }

  function table(year, mode) {
    var y = TD.FEE_YEARS[year];
    var values = [2000, 5000, 10000, 25000, 50000, 100000, 200000, 500000];
    $('fee-table-body').innerHTML = values.map(function (v) {
      var entry = v <= TD.FEES.informalCeiling ? 'informal' : 'formal';
      var mpf = entry === 'formal' ? TD.mpfFor(v, year).amount : y.informal;
      var hmf = mode === 'ocean' ? v * TD.FEES.hmfRate : 0;
      var highlight = v === 10000 ? ' style="background:rgba(178,51,39,.05)"' : '';
      return '<tr' + highlight + '><td style="padding:8px 10px;border-bottom:1px solid var(--color-border)">' + money(v, 0) +
        '<span style="font-size:.72rem;color:var(--color-text-muted)"> · ' + entry + '</span></td>' +
        '<td style="padding:8px 10px;border-bottom:1px solid var(--color-border);text-align:right;font-family:var(--font-mono)">' + money(mpf) + '</td>' +
        '<td style="padding:8px 10px;border-bottom:1px solid var(--color-border);text-align:right;font-family:var(--font-mono)">' + (v ? (mpf / v * 100).toFixed(3) + '%' : '—') + '</td>' +
        '<td style="padding:8px 10px;border-bottom:1px solid var(--color-border);text-align:right;font-family:var(--font-mono)">' + money(hmf) + '</td>' +
        '<td style="padding:8px 10px;border-bottom:1px solid var(--color-border);text-align:right;font-family:var(--font-mono)"><strong>' + money(mpf + hmf) + '</strong></td></tr>';
    }).join('');
  }

  function init() {
    render();
    $('f-value').addEventListener('input', render);
    $('f-fy').addEventListener('change', function () { state.year = this.value; render(); });
    document.querySelectorAll('[data-seg="fentry"] button').forEach(function (b) {
      b.addEventListener('click', function () {
        state.entry = b.dataset.fentry;
        document.querySelectorAll('[data-seg="fentry"] button').forEach(function (x) {
          x.setAttribute('aria-pressed', x.dataset.fentry === state.entry ? 'true' : 'false');
        });
        render();
      });
    });
    document.querySelectorAll('[data-seg="fmode"] button').forEach(function (b) {
      b.addEventListener('click', function () {
        state.mode = b.dataset.fmode === 'air' ? 'air' : 'ocean';
        b.parentNode.querySelectorAll('button').forEach(function (x) {
          x.setAttribute('aria-pressed', x === b ? 'true' : 'false');
        });
        render();
      });
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
