/* Tariff Desk — HTSUS search over a static index.
 *
 * The USITC answers 403 to a browser request with an Origin header, so a page
 * cannot search its REST API. The index is therefore built by
 * build/hts_build.py in GitHub Actions every week and served from this site as
 * data/hts-index.json: every 8- and 10-digit line, its duty columns and the
 * description path it sits under. The page loads it once, on the first search.
 *
 * Exposes: TD.hts.load(), TD.hts.search(q, opts), TD.hts.parseRate(text),
 *          TD.hts.meta()
 */
(function () {
  'use strict';
  var TD = (window.TD = window.TD || {});
  var INDEX_URL = 'data/hts-index.json';
  var cache = null;
  var loading = null;

  function prepare(doc) {
    var heads = doc.heads || {};
    var rows = (doc.rows || []).map(function (r) {
      var code = r[0];
      var own = r[1] || '';
      var parts = [];
      [r[6], r[7], r[8]].forEach(function (parentCode) {
        var text = parentCode ? heads[parentCode] : '';
        if (text && parts.indexOf(text) === -1) parts.push(text);
      });
      if (!parts.length || parts[parts.length - 1] !== own) parts.push(own);
      var path = parts.join(' > ');
      var digits = code.replace(/\D/g, '');
      return {
        code: code,
        digits: digits,
        desc: own,
        path: path,
        general: r[2] || '',
        special: r[3] || '',
        other: r[4] || '',
        units: r[5] || '',
        chapter: digits.slice(0, 2),
        search: (code + ' ' + path).toLowerCase()
      };
    });
    return {
      meta: {
        dataDate: doc.dataDate,
        revision: doc.revision,
        count: doc.count,
        source: doc.source
      },
      rows: rows
    };
  }

  function load() {
    if (cache) return Promise.resolve(cache);
    if (loading) return loading;
    loading = fetch(INDEX_URL, { credentials: 'same-origin' })
      .then(function (res) {
        if (!res.ok) throw new Error('hts-index-missing');
        return res.json();
      })
      .then(function (doc) {
        cache = prepare(doc);
        return cache;
      })
      .catch(function (err) {
        loading = null;
        throw err;
      });
    return loading;
  }

  /** '2.6%' → {kind:'advalorem', pct:2.6}; 'Free' → 0; '4.6¢/kg' → specific. */
  function parseRate(text) {
    var raw = String(text == null ? '' : text).trim();
    if (!raw) return { kind: 'none', pct: null, raw: raw };
    if (/^free$/i.test(raw)) return { kind: 'advalorem', pct: 0, raw: raw };
    var pctMatch = raw.match(/(\d+(?:\.\d+)?)\s*%/);
    var specific = /¢|Â¢|cents?|\$|\/kg|\/doz|\/m2|\/m\u00b2|\/liter|\/litre|\/pair|\/unit|\/no\./i.test(raw);
    if (/^no change$/i.test(raw)) return { kind: 'none', pct: null, raw: raw };
    if (pctMatch && specific) return { kind: 'compound', pct: Number(pctMatch[1]), raw: raw };
    if (pctMatch) return { kind: 'advalorem', pct: Number(pctMatch[1]), raw: raw };
    if (specific) return { kind: 'specific', pct: null, raw: raw };
    return { kind: 'other', pct: null, raw: raw };
  }

  function codeScore(row, digitsQuery) {
    if (!digitsQuery) return 0;
    if (row.digits === digitsQuery) return 120;
    if (row.digits.indexOf(digitsQuery) === 0) return 100 - Math.min(30, row.digits.length - digitsQuery.length);
    if (row.digits.indexOf(digitsQuery) > 0) return 40;
    return 0;
  }

  /**
   * search('bluetooth speaker', {limit: 30, includeCh99: false})
   * Ranked by: exact/prefix code match, then how many query words the
   * description path contains, then the 8-digit line over its 10-digit children.
   */
  function search(query, opts) {
    if (!cache) return [];
    var o = opts || {};
    var limit = o.limit || 30;
    var includeCh99 = !!o.includeCh99;
    var q = String(query || '').trim().toLowerCase();
    if (!q) return [];
    var digitsQuery = q.replace(/\D/g, '');
    if (digitsQuery.length < 4) digitsQuery = '';
    var words = q.replace(/[^a-z0-9\s-]/g, ' ').split(/\s+/).filter(function (w) {
      return w.length > 1;
    });
    var hits = [];
    for (var i = 0; i < cache.rows.length; i++) {
      var row = cache.rows[i];
      if (!includeCh99 && row.chapter === '99') continue;
      var score = codeScore(row, digitsQuery);
      if (words.length) {
        var own = row.desc.toLowerCase();
        var matched = 0;
        var ownMatched = 0;
        for (var w = 0; w < words.length; w++) {
          if (row.search.indexOf(words[w]) !== -1) matched++;
          if (own.indexOf(words[w]) !== -1) ownMatched++;
        }
        if (matched === 0) continue;
        /* A word in the line's own description says far more than the same word
           in a chapter heading shared by fifty lines: "speaker" in
           "Multiple loudspeakers, mounted in the same enclosure" beats
           "speaker" in "Microphones and stands therefor; loudspeakers …". */
        score += ownMatched * 16 + (matched - ownMatched) * 6;
        if (matched === words.length) score += 14;
        if (ownMatched === words.length) score += 22;
        if (words.length > 1 && own.indexOf(words.join(' ')) !== -1) score += 20;
        else if (words.length > 1 && row.search.indexOf(words.join(' ')) !== -1) score += 10;
      } else if (!score) {
        continue;
      }
      // prefer the 8-digit line itself over its statistical children
      if (row.digits.length === 8) score += 3;
      hits.push({ row: row, score: score });
    }
    hits.sort(function (a, b) {
      if (b.score !== a.score) return b.score - a.score;
      return a.row.digits.length - b.row.digits.length || a.row.code.localeCompare(b.row.code);
    });
    return hits.slice(0, limit).map(function (h) {
      return h.row;
    });
  }

  function meta() {
    return cache ? cache.meta : null;
  }

  TD.hts = { load: load, search: search, parseRate: parseRate, meta: meta };
})();
