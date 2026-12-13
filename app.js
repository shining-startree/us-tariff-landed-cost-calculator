/* Tariff Desk — the landed cost calculator UI.
   All arithmetic comes from core.js (TD.compute). This file only reads
   inputs, writes the result panel and builds the print sheet. */
(function () {
  'use strict';
  if (!window.TD) return;

  var $ = function (id) { return document.getElementById(id); };
  var state = { mode: 'ocean', entry: 'auto', preset: null, hts: null };

  var COLORS = {
    goods: '#8B7D6B',
    freight: '#C9BEA9',
    mfn: '#6E6152',
    s301: '#B23327',
    s232: '#7E1F17',
    fl: '#C9553F',
    mpf: '#A79A87',
    hmf: '#BDB2A0',
    broker: '#D3C5AB'
  };

  /* ---------- formatting ------------------------------------------- */
  function money(n, decimals) {
    var d = decimals == null ? 2 : decimals;
    if (!isFinite(n)) n = 0;
    return '$' + n.toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d });
  }
  function pct(n, d) {
    if (!isFinite(n)) n = 0;
    return n.toLocaleString('en-US', { minimumFractionDigits: d == null ? 2 : d, maximumFractionDigits: d == null ? 2 : d }) + '%';
  }
  function compact(n) {
    if (n >= 1e6) return '$' + (n / 1e6).toFixed(2) + 'M';
    if (n >= 1e3) return '$' + (n / 1e3).toFixed(n >= 1e5 ? 0 : 1) + 'k';
    return money(n, 0);
  }

  /* ---------- build the controls from core data -------------------- */
  function fillSelects() {
    var origin = $('origin');
    if (origin && !origin.options.length) {
      TD.ORIGINS.forEach(function (o) {
        var opt = document.createElement('option');
        opt.value = o.code;
        if (o.code === 'XX') {
          opt.textContent = 'Other — 0% forced-labor duty (check the notice)';
        } else {
          opt.textContent = o.fl ? o.name + ' — forced-labor ' + o.fl + '%' : o.name;
        }
        origin.appendChild(opt);
      });
      origin.value = 'CN';
    }
    var s301 = $('s301');
    if (s301 && !s301.options.length) {
      TD.S301.forEach(function (s) {
        var opt = document.createElement('option');
        opt.value = s.id;
        opt.textContent = s.label + (s.hts ? '  ·  ' + s.hts : '');
        s301.appendChild(opt);
      });
    }
    var s232 = $('s232');
    if (s232 && !s232.options.length) {
      TD.S232.forEach(function (s) {
        var opt = document.createElement('option');
        opt.value = s.id;
        opt.textContent = s.label + (s.hts ? '  ·  ' + s.hts : '');
        s232.appendChild(opt);
      });
    }
    var presets = $('presets');
    if (presets && !presets.children.length) {
      TD.PRESETS.forEach(function (p) {
        var b = document.createElement('button');
        b.type = 'button';
        b.className = 'preset';
        b.setAttribute('aria-pressed', 'false');
        b.dataset.preset = p.id;
        b.textContent = p.name;
        presets.appendChild(b);
      });
    }
  }

  /* ---------- read the form ---------------------------------------- */
  function val(id, fallback) {
    var el = $(id);
    if (!el) return fallback || 0;
    var n = parseFloat(el.value);
    return isFinite(n) ? n : (fallback || 0);
  }

  function read() {
    return {
      unitCost: val('unit-cost', 0),
      qty: val('qty', 0),
      freight: val('freight', 0),
      insurance: val('insurance', 0),
      broker: val('broker', 0),
      other: val('other', 0),
      retail: val('retail', 0),
      origin: $('origin') ? $('origin').value : 'CN',
      mode: state.mode,
      entry: state.entry,
      mfn: val('mfn', 0),
      s301: $('s301') ? $('s301').value : 'none',
      s301Custom: val('s301-custom', 0),
      s232: $('s232') ? $('s232').value : 'none',
      s232Custom: val('s232-custom', 0)
    };
  }

  /* ---------- render ----------------------------------------------- */
  function render() {
    var i = read();
    var r = TD.compute(i);

    // headline
    $('res-per-unit').innerHTML = '<span class="cur">$</span>' +
      r.perUnit.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) +
      '<span class="per">/unit</span>';
    $('res-sub').innerHTML =
      '<span><b>' + money(r.landedTotal) + '</b> to land</span>' +
      '<span><b>' + r.qty.toLocaleString('en-US') + '</b> units</span>' +
      '<span>duty <b>' + pct(r.effectivePct, 1) + '</b> of goods value</span>';
    $('res-total').textContent = money(r.landedTotal);
    $('res-qty-label').textContent = r.qty.toLocaleString('en-US') + ' units';

    // composition bar: goods → landed
    var parts = [
      { k: 'goods', v: r.value },
      { k: 'freight', v: r.freight + r.insurance },
      { k: 'mfn', v: r.lines[0].amount },
      { k: 's301', v: r.lines[1].amount },
      { k: 's232', v: r.lines[2].amount },
      { k: 'fl', v: r.lines[3].amount },
      { k: 'mpf', v: r.lines[4].amount },
      { k: 'hmf', v: r.lines[5].amount },
      { k: 'broker', v: r.lines[6].amount }
    ].filter(function (p) { return p.v > 0.0001; });

    var stack = $('stack');
    stack.innerHTML = parts.map(function (p) {
      var el = document.createElement('div');
      el.className = 'seg-part';
      el.dataset.k = p.k;
      el.style.flexGrow = String(p.v);
      el.style.flexBasis = '0';
      el.style.background = COLORS[p.k];
      el.title = p.k + ': ' + money(p.v);
      return el.outerHTML;
    }).join('');
    stack.setAttribute('aria-label',
      'Landed cost of ' + money(r.perUnit) + ' per unit: goods ' + money(r.unitCost) +
      ', freight ' + money(r.qty ? (r.freight + r.insurance) / r.qty : 0) +
      ', duties ' + money(r.qty ? r.dutyTotal / r.qty : 0) +
      ', fees ' + money(r.qty ? r.feeTotal / r.qty : 0));
    $('stack-max').textContent = money(r.perUnit) + ' / unit';
    $('stack-mid').textContent = 'goods ' + money(r.unitCost) + ' → landed';

    // legend
    var legend = r.lines.map(function (l) {
      var zero = l.amount <= 0.0001;
      var rateLabel = (l.key === 'mpf')
        ? (r.entry === 'informal' ? 'flat fee' : pct(l.rate, 4))
        : (l.key === 'broker' ? 'your invoice' : pct(l.rate, 2));
      return '<div class="legend-row' + (zero ? ' is-zero' : '') + '">' +
        '<span class="swatch" style="background:' + COLORS[l.key] + '"></span>' +
        '<span class="nm">' + l.label + '<small>' + (l.hts || '—') + '</small></span>' +
        '<span class="rate">' + rateLabel + '</span>' +
        '<span class="amt">' + money(l.amount) + '</span>' +
        '</div>';
    }).join('');
    $('legend').innerHTML = legend;

    // per $100 of goods
    var extra = r.per100.total;
    var segs = [
      { k: 'b-base', label: 'goods', v: 100 },
      { k: 'b-mfn', label: 'MFN', v: r.per100.mfn },
      { k: 'b-s301', label: '301', v: r.per100.s301 },
      { k: 'b-s232', label: '232', v: r.per100.s232 },
      { k: 'b-fl', label: 'FL', v: r.per100.fl },
      { k: 'b-fee', label: 'fees', v: r.per100.fees },
      { k: 'b-brk', label: 'broker', v: r.per100.brokerage }
    ].filter(function (s) { return s.v > 0.05; });
    $('per100-bar').innerHTML = segs.map(function (s) {
      return '<span class="' + s.k + '" style="flex-grow:' + s.v + ';flex-basis:0">' +
        (s.v >= 9 ? s.label : '') + '</span>';
    }).join('');
    $('per100-total').textContent = money(extra) + ' per $100';

    // before / after
    $('cmp-base').textContent = money(r.mfnOnly.perUnit);
    $('cmp-now').textContent = money(r.perUnit);
    if (r.added.perUnit > 0.004) {
      $('cmp-delta').textContent = '+' + money(r.added.perUnit) + '/unit · +' +
        ((r.added.perUnit / (r.mfnOnly.perUnit || 1)) * 100).toFixed(0) + '%';
    } else {
      $('cmp-delta').textContent = 'no trade-remedy duty on this entry';
    }

    // margin verdict
    var m = r.margin;
    var verdict = $('margin-verdict');
    var retailLabel = money(i.retail);
    if (i.retail <= 0) {
      verdict.className = 'margin-verdict';
      verdict.innerHTML = 'Set a retail price to see margin. Break-even is <b>' + money(r.perUnit) + '</b> per unit.';
    } else if (m.profit < 0) {
      verdict.className = 'margin-verdict is-bad';
      verdict.innerHTML = 'At <b>' + retailLabel + '</b> you lose <b>' + money(Math.abs(m.perUnitProfit)) +
        '</b> a unit. Break-even is <b>' + money(r.perUnit) + '</b>; a 30% margin needs <b>' + money(m.priceFor30) + '</b>.';
    } else {
      var tag = m.marginPct >= 40 ? 'Healthy.' : (m.marginPct >= 20 ? 'Workable.' : 'Thin.');
      verdict.className = 'margin-verdict is-good';
      verdict.innerHTML = tag + ' At <b>' + retailLabel + '</b> you keep <b>' + money(m.perUnitProfit) +
        '</b> a unit — <b>' + pct(m.marginPct, 1) + '</b> margin, <b>' + pct(m.markupPct, 0) +
        '</b> markup. Break-even <b>' + money(r.perUnit) + '</b>.';
    }
    $('retail-out').textContent = retailLabel;

    // notes
    $('notes').innerHTML = r.notes.map(function (n) { return '<li>' + n + '</li>'; }).join('');
    $('disclaimer').textContent = r.disclaimer;

    // live figures in the explainer cards
    if ($('k-mfn')) $('k-mfn').textContent = pct(r.rates.mfn, r.rates.mfn % 1 ? 1 : 0);
    if ($('k-trade')) {
      var t = r.rates.s301 + r.rates.s232 + r.rates.fl;
      $('k-trade').textContent = (t > 0 ? '+' : '') + pct(t, t % 1 ? 1 : 0);
    }

    // sync retail slider ceiling to something sensible
    var range = $('retail-range');
    if (range) {
      var ceiling = Math.max(20, Math.ceil(r.perUnit * 3 / 5) * 5);
      if (+range.max !== ceiling) range.max = String(ceiling);
      if (+range.value !== i.retail) range.value = String(i.retail);
      range.style.setProperty('--fill', (i.retail / ceiling * 100) + '%');
    }
    var mfnRange = $('mfn-range');
    if (mfnRange) {
      if (+mfnRange.value !== i.mfn && i.mfn <= +mfnRange.max) mfnRange.value = String(i.mfn);
      mfnRange.style.setProperty('--fill', (i.mfn / +mfnRange.max * 100) + '%');
    }
    $('mfn-out').textContent = String(i.mfn);

    buildPrint(r, i);
    return r;
  }

  /* ---------- HTSUS search ------------------------------------------ */
  /* Loaded lazily: the 4 MB index is only fetched the first time someone
     searches, so the calculator still paints instantly. */
  var HTS = { loaded: false, loading: null, last: [] };

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (ch) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch];
    });
  }

  function htsHint(text) {
    var el = $('hts-hint');
    if (el) el.textContent = text;
  }

  function ensureHtsIndex() {
    if (HTS.loaded) return Promise.resolve();
    if (HTS.loading) return HTS.loading;
    htsHint('loading the schedule…');
    HTS.loading = TD.hts.load().then(function () {
      HTS.loaded = true;
      var m = TD.hts.meta();
      htsHint(
        m.count.toLocaleString('en-US') + ' lines \u00b7 ' + m.revision + ' \u00b7 index built ' + m.dataDate +
        ' by GitHub Actions \u00b7 nothing you type leaves this page'
      );
      if ($('hts-stamp')) $('hts-stamp').textContent = m.revision;
    }).catch(function () {
      HTS.loading = null;
      htsHint('The HTS index could not be loaded. Reload the page, or search the code on hts.usitc.gov.');
    });
    return HTS.loading;
  }

  function renderHtsResults(rows, query) {
    var ul = $('hts-results');
    if (!ul) return;
    HTS.last = rows;
    if (!rows.length) {
      ul.innerHTML = '<li class="hts-empty">No line matched <b>' + esc(query) +
        '</b>. Try a plainer word ("speaker", "cotton", "steel") or a code prefix such as 8518.</li>';
      return;
    }
    ul.innerHTML = rows.map(function (r) {
      var parsed = TD.hts.parseRate(r.general);
      var cls = parsed.pct === 0 ? 'is-free' : parsed.pct === null ? 'is-specific' : '';
      return '<li class="hts-result">' +
        '<div>' +
          '<span class="hts-code">' + esc(r.code) + '</span>' +
          '<span class="hts-rate ' + cls + '">' + esc(r.general || 'no general rate') + '</span>' +
          '<p class="hts-path">' + esc(r.path) + '</p>' +
          '<p class="hts-more">Special: ' + esc(r.special || '—') + ' \u00b7 Other: ' + esc(r.other || '—') +
            (r.units ? ' \u00b7 Unit: ' + esc(r.units) : '') + '</p>' +
        '</div>' +
        '<button type="button" class="btn btn-ghost btn-sm hts-use" data-code="' + esc(r.code) + '">Use this line</button>' +
        '</li>';
    }).join('');
  }

  function runHtsSearch() {
    var q = ($('hts-q').value || '').trim();
    if (!q) {
      $('hts-results').innerHTML = '';
      return;
    }
    ensureHtsIndex().then(function () {
      if (!HTS.loaded) return;
      renderHtsResults(TD.hts.search(q, { limit: 24, includeCh99: $('hts-ch99').checked }), q);
    });
  }

  function useHts(code) {
    var row = null;
    for (var i = 0; i < HTS.last.length; i++) if (HTS.last[i].code === code) row = HTS.last[i];
    if (!row) return;
    var parsed = TD.hts.parseRate(row.general);
    state.hts = { code: row.code, path: row.path, general: row.general, pct: parsed.pct, kind: parsed.kind };
    state.preset = null;
    document.querySelectorAll('#presets .preset').forEach(function (b) {
      b.setAttribute('aria-pressed', 'false');
    });
    if (parsed.pct !== null) {
      $('mfn').value = String(parsed.pct);
      $('mfn-range').value = String(Math.min(parsed.pct, +$('mfn-range').max));
    }
    $('preset-meta').innerHTML = '<span>HTS <code>' + esc(row.code) + '</code></span>' +
      '<span>General rate <b>' + esc(row.general || '—') + '</b></span>' +
      '<span>read from the USITC schedule</span>';
    var note = $('preset-hts');
    note.hidden = false;
    note.innerHTML = '<b>' + esc(row.path) + '</b><br>' +
      (parsed.pct === null
        ? 'This line is not a plain percentage (' + esc(row.general) +
          ') — a specific or compound duty needs the weight or quantity, so the MFN field was left alone. Enter the ad valorem equivalent your broker uses.'
        : 'The ' + esc(row.general) + ' general rate is now in the MFN field.') +
      ' Section 301 and Section 232 are separate headings: pick them below.';
    render();
    $('status').textContent = 'HTS ' + row.code + ' loaded into the calculator.';
  }

  /* ---------- print sheet ------------------------------------------ */
  function rateText(l, entry) {
    if (l.key === 'broker') return '—';
    if (l.key === 'mpf' && entry === 'informal') return 'flat fee';
    if (l.rate === 0) return '0%';
    if (l.rate < 1) return l.rate.toFixed(3) + '%';
    return (l.rate % 1 ? l.rate.toFixed(2) : l.rate.toFixed(0)) + '%';
  }

  function buildPrint(r, i) {
    var rows = r.lines.filter(function (l) { return l.amount > 0.0001 || l.key === 'mpf'; }).map(function (l) {
      return '<tr><td>' + l.label + '<br><span style="font-size:8pt;color:#555">' + (l.hts || '') + '</span></td>' +
        '<td class="n">' + rateText(l, r.entry) + '</td>' +
        '<td class="n">' + money(l.amount) + '</td></tr>';
    }).join('');
    var d = new Date();
    var today = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
    var preset = state.preset ? TD.presetById(state.preset) : null;
    var htsTag = preset ? preset.name + ' (' + preset.hts + ') · ' : state.hts ? 'HTS ' + state.hts.code + ' · ' : '';
    $('print-sheet').innerHTML =
      '<h1>Landed cost worksheet</h1>' +
      '<p class="ps-meta">' + today + ' · ' + htsTag +
      r.origin.name + ' → US · ' + r.mode.label.toLowerCase() +
      ' · ' + r.entry + ' entry · Tariff Desk estimate (rates checked ' + TD.DATA_DATE + ')</p>' +
      '<table><tbody>' +
      '<tr><td>Goods (customs value)</td><td class="n">' + r.qty + ' units × ' + money(r.unitCost) + '</td><td class="n">' + money(r.value) + '</td></tr>' +
      '<tr><td>Freight and insurance</td><td class="n"></td><td class="n">' + money(r.freight + r.insurance) + '</td></tr>' +
      rows +
      '<tr class="total"><td>Landed cost</td><td class="n">' + r.qty + ' units</td><td class="n">' + money(r.landedTotal) + '</td></tr>' +
      '</tbody></table>' +
      '<table><tbody>' +
      '<tr><td><strong>Landed cost per unit</strong></td><td class="n"></td><td class="n"><strong>' + money(r.perUnit) + '</strong></td></tr>' +
      '<tr><td>Duty as % of goods value</td><td class="n"></td><td class="n">' + pct(r.effectivePct, 2) + '</td></tr>' +
      '<tr><td>Retail price / unit</td><td class="n"></td><td class="n">' + money(i.retail) + '</td></tr>' +
      '<tr><td>Profit / unit · margin</td><td class="n"></td><td class="n">' + money(r.margin.perUnitProfit) + ' · ' + pct(r.margin.marginPct, 1) + '</td></tr>' +
      '<tr><td>Break-even price / unit</td><td class="n"></td><td class="n">' + money(r.perUnit) + '</td></tr>' +
      '</tbody></table>' +
      '<p class="ps-note">' + r.disclaimer + '</p>';
  }

  /* ---------- wiring ----------------------------------------------- */
  function setSeg(group, value) {
    document.querySelectorAll('[data-seg="' + group + '"] button').forEach(function (b) {
      var key = group === 'mode' ? 'mode' : 'entry';
      b.setAttribute('aria-pressed', b.dataset[key] === value ? 'true' : 'false');
    });
  }

  function applyPreset(id) {
    var p = TD.presetById(id);
    if (!p) return;
    state.preset = id;
    state.hts = { code: p.hts, path: p.name, general: p.mfn === 0 ? 'Free' : p.mfn + '%', pct: p.mfn, kind: 'advalorem' };
    if ($('preset-hts')) $('preset-hts').hidden = true;
    $('unit-cost').value = p.unit;
    $('mfn').value = p.mfn;
    $('mfn-range').value = String(Math.min(p.mfn, 40));
    $('s301').value = p.list;
    document.querySelectorAll('#presets .preset').forEach(function (b) {
      b.setAttribute('aria-pressed', b.dataset.preset === id ? 'true' : 'false');
    });
    var list = TD.s301ById(p.list);
    $('preset-meta').innerHTML = '<span>HTS <code>' + p.hts + '</code></span>' +
      '<span>MFN <b>' + (p.mfn === 0 ? 'Free' : p.mfn + '%') + '</b></span>' +
      '<span>301 China <b>' + (list.rate ? list.rate + '% · ' + list.hts : 'no list duty') + '</b></span>' +
      '<span>Checked against HTSUS 2026 Rev 23</span>';
    syncConditionals();
    render();
  }

  function syncConditionals() {
    $('s301-custom-wrap').hidden = $('s301').value !== 'custom';
    $('s232-custom-wrap').hidden = $('s232').value !== 'custom';
  }

  function encodeState() {
    var i = read();
    var p = new URLSearchParams();
    p.set('c', i.unitCost); p.set('q', i.qty); p.set('f', i.freight); p.set('i', i.insurance);
    p.set('b', i.broker); p.set('o', i.origin); p.set('m', i.mode); p.set('e', i.entry);
    p.set('r', i.mfn); p.set('l', i.s301); p.set('k', i.s232); p.set('p', i.retail);
    if (i.s301 === 'custom') p.set('lc', i.s301Custom);
    if (i.s232 === 'custom') p.set('kc', i.s232Custom);
    if (state.hts && state.hts.code) p.set('h', state.hts.code);
    return p.toString();
  }

  function decodeState() {
    if (!location.hash || location.hash.length < 3) return false;
    var p = new URLSearchParams(location.hash.slice(1));
    var map = { c: 'unit-cost', q: 'qty', f: 'freight', i: 'insurance', b: 'broker', p: 'retail', r: 'mfn', lc: 's301-custom', kc: 's232-custom' };
    Object.keys(map).forEach(function (k) {
      if (p.has(k) && $(map[k])) $(map[k]).value = p.get(k);
    });
    if (p.has('o') && $('origin')) $('origin').value = p.get('o');
    if (p.has('m')) { state.mode = p.get('m'); setSeg('mode', state.mode); }
    if (p.has('e')) { state.entry = p.get('e'); setSeg('entry', state.entry); }
    if (p.has('l') && $('s301')) $('s301').value = p.get('l');
    if (p.has('k') && $('s232')) $('s232').value = p.get('k');
    if (p.has('h')) {
      state.hts = { code: p.get('h'), path: '', general: '', pct: null, kind: 'link' };
      if ($('preset-hts')) {
        $('preset-hts').hidden = false;
        $('preset-hts').innerHTML = 'HTS <b>' + esc(p.get('h')) + '</b> came with this link. Search the schedule above to load its General rate.';
      }
    }
    syncConditionals();
    return true;
  }

  function init() {
    fillSelects();
    var fromLink = decodeState();
    if (!fromLink) applyPreset('tee');
    else render();

    var form = $('calc-form');
    form.addEventListener('input', function (e) {
      if (e.target.id === 'mfn-range') $('mfn').value = e.target.value;
      else if (e.target.id === 'mfn') $('mfn-range').value = String(Math.min(+e.target.value || 0, 40));
      else if (e.target.id === 'retail-range') $('retail').value = e.target.value;
      else if (e.target.id === 'retail') $('retail-range').value = String(+e.target.value || 0);
      else if (e.target.id === 'unit-cost' || e.target.id === 'mfn') {
        document.querySelectorAll('#presets .preset').forEach(function (b) { b.setAttribute('aria-pressed', 'false'); });
      }
      syncConditionals();
      render();
    });
    form.addEventListener('change', function (e) {
      if (e.target.id === 's301' || e.target.id === 's232') syncConditionals();
      render();
    });

    document.querySelectorAll('[data-seg="mode"] button').forEach(function (b) {
      b.addEventListener('click', function () { state.mode = b.dataset.mode; setSeg('mode', state.mode); render(); });
    });
    document.querySelectorAll('[data-seg="entry"] button').forEach(function (b) {
      b.addEventListener('click', function () { state.entry = b.dataset.entry; setSeg('entry', state.entry); render(); });
    });
    document.querySelectorAll('#presets .preset').forEach(function (b) {
      b.addEventListener('click', function () { applyPreset(b.dataset.preset); });
    });

    $('example-btn').addEventListener('click', function () {
      $('unit-cost').value = 4; $('qty').value = 500; $('freight').value = 600; $('insurance').value = 50;
      $('broker').value = 150; $('other').value = 25; $('retail').value = 24;
      $('origin').value = 'CN'; $('s301').value = 'l4a'; $('s232').value = 'none';
      state.mode = 'ocean'; state.entry = 'auto'; setSeg('mode', 'ocean'); setSeg('entry', 'auto');
      $('s301-custom-wrap').hidden = true; $('s232-custom-wrap').hidden = true;
      document.querySelectorAll('#presets .preset').forEach(function (b) {
        b.setAttribute('aria-pressed', b.dataset.preset === 'tee' ? 'true' : 'false');
      });
      $('preset-meta').innerHTML = '<span>Cotton T-shirt · HTS <code>6109.10.00</code> · MFN <b>16.5%</b> · 301 List 4A <b>7.5%</b> + forced labour <b>12.5%</b></span>';
      state.preset = 'tee';
      state.hts = { code: '6109.10.00', path: 'Cotton T-shirt', general: '16.5%', pct: 16.5, kind: 'advalorem' };
      if ($('preset-hts')) $('preset-hts').hidden = true;
      $('mfn').value = 16.5; $('mfn-range').value = '16.5';
      render();
      $('status').textContent = 'Example loaded: 500 cotton T-shirts from China by ocean.';
    });

    $('reset-btn').addEventListener('click', function () {
      $('unit-cost').value = 4; $('qty').value = 500; $('freight').value = 600; $('insurance').value = 50;
      $('broker').value = 150; $('other').value = 0; $('retail').value = 24; $('mfn').value = 16.5;
      $('mfn-range').value = '16.5'; $('origin').value = 'CN'; $('s301').value = 'l4a'; $('s232').value = 'none';
      state.mode = 'ocean'; state.entry = 'auto'; setSeg('mode', 'ocean'); setSeg('entry', 'auto');
      $('preset-meta').textContent = 'Pick a product to fill in its HTS line, MFN rate and Section 301 category — or set every field yourself below.';
      state.preset = null;
      state.hts = null;
      if ($('preset-hts')) { $('preset-hts').hidden = true; $('preset-hts').innerHTML = ''; }
      document.querySelectorAll('#presets .preset').forEach(function (b) { b.setAttribute('aria-pressed', 'false'); });
      syncConditionals();
      render();
      $('status').textContent = 'Reset.';
    });

    $('share-btn').addEventListener('click', function () {
      var link = location.origin + location.pathname + '#' + encodeState();
      copy(link, 'Link copied — it carries these numbers.');
    });

    $('copy-btn').addEventListener('click', function () {
      var r = read();
      var x = TD.compute(r);
      var text = 'Landed cost ' + money(x.perUnit) + '/unit (' + x.qty + ' units, ' + x.origin.name + ', ' + x.mode.label.toLowerCase() + ')\n' +
        'Duty ' + pct(x.effectivePct, 1) + ': MFN ' + pct(x.rates.mfn, 1) + ', 301 ' + pct(x.rates.s301, 1) +
        ', 232 ' + pct(x.rates.s232, 1) + ', forced labor ' + pct(x.rates.fl, 1) + '\n' +
        'Total to land ' + money(x.landedTotal) + ' · break-even ' + money(x.margin.breakEven) +
        ' · margin at ' + money(r.retail) + ' is ' + pct(x.margin.marginPct, 1) + '\n' +
        'Estimate — tariffdesk, rates checked ' + TD.DATA_DATE;
      copy(text, 'Summary copied.');
    });

    $('print-btn').addEventListener('click', function () { window.print(); });

    var htsForm = $('hts-form');
    if (htsForm) {
      htsForm.addEventListener('submit', function (ev) {
        ev.preventDefault();
        runHtsSearch();
      });
      $('hts-q').addEventListener('focus', function () {
        ensureHtsIndex();
      }, { once: false });
      $('hts-ch99').addEventListener('change', function () {
        if (($('hts-q').value || '').trim()) runHtsSearch();
      });
      $('hts-results').addEventListener('click', function (ev) {
        var btn = ev.target.closest('.hts-use');
        if (btn) useHts(btn.dataset.code);
      });
    }

    function copy(text, ok) {
      var done = function () { $('status').textContent = ok; };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, function () { $('status').textContent = 'Copy blocked by the browser.'; });
      } else {
        var ta = document.createElement('textarea');
        ta.value = text; document.body.appendChild(ta); ta.select();
        try { document.execCommand('copy'); done(); } catch (e) { $('status').textContent = 'Copy blocked by the browser.'; }
        document.body.removeChild(ta);
      }
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
