/* Tariff Desk — air vs ocean break-even UI. */
(function () {
  'use strict';
  if (!window.TD) return;
  var $ = function (id) { return document.getElementById(id); };

  function money(n, d) {
    return '$' + (isFinite(n) ? n : 0).toLocaleString('en-US', { minimumFractionDigits: d == null ? 2 : d, maximumFractionDigits: d == null ? 2 : d });
  }
  function num(id, fallback) {
    var v = parseFloat($(id).value);
    return isFinite(v) ? v : fallback;
  }

  function render() {
    var opt = {
      unitCost: num('a-unit', 0), kgPerUnit: num('a-kg', 0), unitsPerCbm: num('a-cbm', 1),
      oceanPerCbm: num('a-ocean', 0), airPerKg: num('a-air', 0), transitDays: num('a-days', 0),
      carryPctYear: num('a-carry', 0), qty: num('a-qty', 1)
    };
    var r = TD.breakEven(opt);
    var air = r.cheaper === 'air';

    $('air-winner').innerHTML = (air ? 'Air' : 'Ocean') +
      ' <span style="font-size:.34em;letter-spacing:0;font-family:var(--font-sans);color:rgba(252,249,242,.6)">' +
      money(r.deltaPerUnit) + ' cheaper per unit</span>';
    $('air-sub').innerHTML =
      '<span>ocean <b>' + money(r.oceanAllIn) + '</b>/unit</span>' +
      '<span>air <b>' + money(r.airAllIn) + '</b>/unit</span>' +
      '<span><b>' + money(r.deltaTotal, 0) + '</b> on ' + opt.qty + ' units</span>';

    $('air-legend').innerHTML =
      row('#8B7D6B', 'Ocean per unit', money(opt.oceanPerCbm) + '/m³ ÷ ' + opt.unitsPerCbm + '/m³', r.oceanPerUnit) +
      row('#A79A87', 'Carrying cost of the extra days', opt.carryPctYear + '%/yr × ' + opt.transitDays + ' days', r.carryPerUnit) +
      row('#B23327', 'Air per unit', money(opt.airPerKg) + '/kg × ' + opt.kgPerUnit + ' kg', r.airPerUnit);

    var max = Math.max(r.oceanAllIn, r.airAllIn) || 1;
    $('air-bars').innerHTML =
      bar('Ocean, all in', r.oceanAllIn, max, '#8B7D6B') +
      bar('Air, all in', r.airAllIn, max, '#B23327');

    if (r.crossoverPerUnit != null && r.crossoverPerUnit <= 0) {
      $('air-cross-text').innerHTML = 'Air is cheaper per unit before any carrying cost at these rates, so there is no crossover to find. Raise the air rate or the weight per unit to get one.';
    } else if (r.crossoverPerUnit != null) {
      $('air-cross-text').innerHTML =
        'With ' + opt.carryPctYear + '% a year and ' + opt.transitDays + ' days saved, the two modes cost the same when ' +
        'a unit is worth <b>' + money(r.crossoverPerUnit) + '</b> (' +
        money(r.crossoverValuePerKg) + ' per kg). Above that, air is cheaper. Your unit is ' +
        money(opt.unitCost) + '.';
    } else {
      $('air-cross-text').textContent = 'Set a carrying cost and a transit difference to see the crossover.';
    }

    var notes = [];
    notes.push('Air pays no Harbor Maintenance Fee; ocean pays 0.125% of the goods value. That is ' +
      (opt.unitCost * opt.qty > 0 ? money(opt.unitCost * opt.qty * 0.00125) + ' on this shipment' : 'small') + ', and it is not in these numbers.');
    if (r.deltaPerUnit < 0.5) notes.push('The two are within ' + money(r.deltaPerUnit) + ' a unit — at this point reliability and cash flow should decide, not freight.');
    if (opt.transitDays >= 30) notes.push('Thirty days at ' + opt.carryPctYear + '% is ' + money(r.carryPerUnit) + ' a unit tied up in inventory. That is the number that makes air win on cheap freight.');
    $('air-notes').innerHTML = notes.map(function (n) { return '<li>' + n + '</li>'; }).join('');
  }

  function row(color, label, detail, value) {
    return '<div class="legend-row"><span class="swatch" style="background:' + color + '"></span>' +
      '<span class="nm">' + label + '<small>' + detail + '</small></span>' +
      '<span class="rate"></span><span class="amt">' + money(value) + '</span></div>';
  }

  function bar(label, value, max, color) {
    var w = Math.max(2, value / max * 100);
    return '<div style="margin-top:14px">' +
      '<div style="display:flex;justify-content:space-between;font-size:.74rem;color:rgba(252,249,242,.7);margin-bottom:5px">' +
      '<span>' + label + '</span><span style="font-family:var(--font-mono)">' + money(value) + '</span></div>' +
      '<div style="height:10px;border-radius:3px;background:rgba(252,249,242,.08)">' +
      '<div style="height:100%;width:' + w + '%;border-radius:3px;background:' + color + ';transition:width .4s ease"></div>' +
      '</div></div>';
  }

  function init() {
    render();
    $('air-form').addEventListener('input', render);
    $('air-form').addEventListener('change', render);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
