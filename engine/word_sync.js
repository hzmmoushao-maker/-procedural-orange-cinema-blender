/**
 * Word-Locked Narration Cue Timing & Zero-Spoiler Gate Engine (v7.0.0)
 * Zero external dependencies — deterministic in headless Chrome & Node!
 *
 * SOLVES "EARLY TEXT SPOILERS BEFORE VOICEOVER SPEAKS IT" AT THE ENGINE ROOT:
 *   1. Loads `window.WORD_TIMELINE` (compiled from Whisper/ASR `transcript_raw.json` by `scripts/build_word_index.py`).
 *   2. `WordSync.at(query, { after, before, occurrence, fallback })` resolves the EXACT spoken start/end timestamp
 *      for any spoken word/phrase — NEVER hand-guess magic timing offsets!
 *   3. `WordSync.gateVisibility(el, t, t0)` & `WordSync.registerCue(el, t0, label)` enforce STRICT zero-spoiler
 *      hiding (`opacity: 0; visibility: hidden;` when `t < t0 - leadS`) and publish `window.__WORD_CUES__`
 *      for automatic pre-render verification by `scripts/audit_stage_25d.py`!
 */
(function (root) {
  'use strict';

  function norm(s) {
    return String(s || '')
      .toLowerCase()
      .replace(/[\s，。！？、；：“”‘’"'.,!?;:\-—–_()（）\[\]【】《》]/g, '');
  }

  function getWords(timeline) {
    var tl = timeline || root.WORD_TIMELINE || null;
    if (!tl) return [];
    return Array.isArray(tl) ? tl : (tl.words || []);
  }

  /**
   * Look up the exact spoken `{ start, end, text, matched }` for a Chinese or English phrase/word.
   */
  function at(query, opts) {
    opts = opts || {};
    var q = norm(query);
    var after = opts.after != null ? Number(opts.after) : -1e9;
    var before = opts.before != null ? Number(opts.before) : 1e9;
    var occurrence = opts.occurrence != null ? Number(opts.occurrence) : 0;
    var words = getWords(opts.timeline);

    if (q && words.length) {
      // Build concatenated normalized index over words inside [after, before]
      var filtered = [];
      for (var i = 0; i < words.length; i++) {
        var w = words[i];
        var ws = Number(w.start != null ? w.start : 0);
        if (ws + 0.05 < after || ws - 0.05 > before) continue;
        var wn = norm(w.word != null ? w.word : w.text);
        if (!wn) continue;
        filtered.push({
          n: wn,
          start: ws,
          end: Number(w.end != null ? w.end : ws + 0.2),
          raw: w.word != null ? w.word : (w.text || ''),
        });
      }

      var joined = '';
      var charToWord = [];
      for (var j = 0; j < filtered.length; j++) {
        for (var k = 0; k < filtered[j].n.length; k++) {
          joined += filtered[j].n[k];
          charToWord.push(j);
        }
      }

      var searchFrom = 0;
      var hits = 0;
      while (searchFrom < joined.length) {
        var pos = joined.indexOf(q, searchFrom);
        if (pos < 0) break;
        var wStart = filtered[charToWord[pos]];
        var wEnd = filtered[charToWord[Math.min(charToWord.length - 1, pos + q.length - 1)]];
        if (hits === occurrence) {
          return {
            start: wStart.start,
            end: wEnd.end,
            text: query,
            matched: true,
          };
        }
        hits++;
        searchFrom = pos + 1;
      }
    }

    var fb = opts.fallback != null ? Number(opts.fallback) : 0;
    return {
      start: fb,
      end: fb + 0.5,
      text: query,
      matched: false,
    };
  }

  function start(query, opts) {
    return at(query, opts).start;
  }

  function end(query, opts) {
    return at(query, opts).end;
  }

  function registerCue(el, t0, label) {
    if (!el || t0 == null || isNaN(Number(t0))) return;
    var cueT = Number(t0);
    if (el.dataset) {
      if (el.dataset.cueT == null || cueT < Number(el.dataset.cueT)) {
        el.dataset.cueT = cueT.toFixed(3);
      }
      if (label && !el.dataset.cueLabel) {
        el.dataset.cueLabel = String(label);
      }
    }
    root.__WORD_CUES__ = root.__WORD_CUES__ || [];
    for (var i = 0; i < root.__WORD_CUES__.length; i++) {
      if (root.__WORD_CUES__[i].el === el) {
        if (cueT < root.__WORD_CUES__[i].t0) root.__WORD_CUES__[i].t0 = cueT;
        if (label) root.__WORD_CUES__[i].label = String(label);
        return;
      }
    }
    root.__WORD_CUES__.push({
      el: el,
      id: el.id || '',
      label: String(label || (el.textContent || '').trim().slice(0, 24)),
      t0: cueT,
    });
  }

  /**
   * Strict Zero-Spoiler visibility gate: hides element completely before `t0 - leadS`!
   * Returns true if element is active (`t >= t0 - leadS`), false if strictly hidden.
   */
  function gateVisibility(el, t, t0, opts) {
    if (!el) return false;
    opts = opts || {};
    var leadS = opts.leadS != null ? Number(opts.leadS) : 0.04;
    registerCue(el, t0, opts.label);
    if (t < Number(t0) - leadS) {
      el.style.opacity = '0';
      el.style.visibility = 'hidden';
      if (el.dataset) el.dataset.cueHidden = '1';
      return false;
    }
    el.style.visibility = 'visible';
    if (el.dataset) el.dataset.cueHidden = '0';
    return true;
  }

  root.WordSync = {
    norm: norm,
    at: at,
    start: start,
    end: end,
    registerCue: registerCue,
    gateVisibility: gateVisibility,
  };
})(typeof window !== 'undefined' ? window : globalThis);
