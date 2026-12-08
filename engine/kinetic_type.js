/**
 * Deterministic Frame-Clock Kinetic Typography Engine (v5.0.0)
 * Zero external dependencies — 100% deterministic under headless Chrome frame-stepping!
 *
 * Eliminates dead snap-on text across all 2D/2.5D HTML stages via 5 AE-grade primitives:
 *   1. applyMaskSlide(el, t, t0, opts)      — Masked bottom-up/sideways staggered word/char slide (in-out circ / out-expo)
 *   2. applyPopStamp(el, t, t0, opts)       — Punchline elastic overshoot pop + optical focus blur 10->0px
 *   3. applyHighlightSweep(el, t, t0, opts) — Accent marker sweep left->right behind/under keywords
 *   4. applyOdometer(el, t, t0, opts)       — Crisp mechanical numeral roll synced to spoken numbers
 *   5. applyTypewriter(el, t, t0, opts)     — Humanist terminal/code reveal with crisp caret
 */
(function (root) {
  'use strict';

  function clamp01(x) {
    return x <= 0 ? 0 : x >= 1 ? 1 : x;
  }

  function easeOutExpo(u) {
    u = clamp01(u);
    return u >= 1 ? 1 : 1 - Math.pow(2, -10 * u);
  }

  function easeInOutCirc(u) {
    u = clamp01(u);
    return u < 0.5
      ? (1 - Math.sqrt(1 - Math.pow(2 * u, 2))) / 2
      : (Math.sqrt(1 - Math.pow(-2 * u + 2, 2)) + 1) / 2;
  }

  function easeOutBack(u, s) {
    u = clamp01(u);
    var c1 = s == null ? 1.55 : s;
    var c3 = c1 + 1;
    return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2);
  }

  function prepareMaskTokens(el, splitMode) {
    if (!el || el.dataset.ktPrepared === '1') return;
    var text = el.textContent || '';
    var tokens = splitMode === 'word'
      ? text.split(/(\s+)/)
      : Array.from(text);
    el.textContent = '';
    tokens.forEach(function (tok) {
      if (tok === '') return;
      if (/^\s+$/.test(tok)) {
        el.appendChild(document.createTextNode(tok));
        return;
      }
      var mask = document.createElement('span');
      mask.className = 'kt-mask';
      mask.style.display = 'inline-block';
      mask.style.overflow = 'hidden';
      mask.style.verticalAlign = 'bottom';
      mask.style.paddingBottom = '0.08em';
      mask.style.marginBottom = '-0.08em';
      var inner = document.createElement('span');
      inner.className = 'kt-tok';
      inner.style.display = 'inline-block';
      inner.style.willChange = 'transform, opacity';
      inner.textContent = tok;
      mask.appendChild(inner);
      el.appendChild(mask);
    });
    el.dataset.ktPrepared = '1';
  }

  function applyMaskSlide(el, t, t0, opts) {
    if (!el) return;
    opts = opts || {};
    var splitMode = opts.split || 'char';
    prepareMaskTokens(el, splitMode);
    var dur = opts.dur || 0.34;
    var stagger = opts.stagger != null ? opts.stagger : (splitMode === 'word' ? 0.055 : 0.028);
    var distPct = opts.distPct != null ? opts.distPct : 118;
    var axis = opts.axis || 'y';
    var easeFn = opts.curve === 'circ' ? easeInOutCirc : easeOutExpo;
    var nodes = el.querySelectorAll('.kt-tok');
    for (var i = 0; i < nodes.length; i++) {
      var u = clamp01((t - (t0 + i * stagger)) / Math.max(0.05, dur));
      var e = easeFn(u);
      var off = (1 - e) * distPct;
      nodes[i].style.transform = axis === 'x'
        ? 'translate3d(' + off.toFixed(2) + '%, 0, 0)'
        : 'translate3d(0, ' + off.toFixed(2) + '%, 0)';
      nodes[i].style.opacity = clamp01(u * 3.5).toFixed(3);
    }
  }

  function applyPopStamp(el, t, t0, opts) {
    if (!el) return;
    opts = opts || {};
    var dur = opts.dur || 0.30;
    var u = clamp01((t - t0) / Math.max(0.05, dur));
    var sc = 0.42 + 0.58 * easeOutBack(u, opts.overshoot || 1.65);
    var blur = (1 - easeOutExpo(u)) * (opts.blurPx != null ? opts.blurPx : 10);
    var rot = (1 - easeOutExpo(u)) * (opts.startRot != null ? opts.startRot : -4);
    el.style.opacity = clamp01(u * 4.5).toFixed(3);
    el.style.transform = 'scale(' + sc.toFixed(4) + ') rotate(' + rot.toFixed(2) + 'deg)';
    el.style.filter = blur > 0.15 ? ('blur(' + blur.toFixed(2) + 'px)') : 'none';
  }

  function applyHighlightSweep(el, t, t0, opts) {
    if (!el) return;
    opts = opts || {};
    var dur = opts.dur || 0.32;
    var u = clamp01((t - t0) / Math.max(0.05, dur));
    var e = easeInOutCirc(u);
    el.style.transformOrigin = 'left center';
    el.style.transform = 'scaleX(' + e.toFixed(4) + ')';
    el.style.opacity = u > 0.005 ? '1' : '0';
  }

  function applyOdometer(el, t, t0, opts) {
    if (!el) return;
    opts = opts || {};
    var dur = opts.dur || 0.75;
    var from = Number(opts.from || 0);
    var to = Number(opts.to || 100);
    var u = clamp01((t - t0) / Math.max(0.05, dur));
    var e = easeOutExpo(u);
    var val = from + (to - from) * e;
    var decimals = opts.decimals || 0;
    var txt = decimals > 0
      ? val.toFixed(decimals)
      : Math.round(val).toLocaleString('en-US');
    el.textContent = (opts.prefix || '') + txt + (opts.suffix || '');
  }

  function applyTypewriter(el, t, t0, opts) {
    if (!el) return;
    opts = opts || {};
    if (el.dataset.ktFullText == null) {
      el.dataset.ktFullText = el.textContent || '';
    }
    var full = el.dataset.ktFullText;
    var cps = opts.cps || 28;
    var elapsed = Math.max(0, t - t0);
    var n = Math.min(full.length, Math.floor(elapsed * cps));
    var showCaret = opts.caret !== false && elapsed > 0 && n < full.length;
    el.textContent = full.slice(0, n) + (showCaret ? '▌' : '');
  }

  root.KineticType = {
    clamp01: clamp01,
    easeOutExpo: easeOutExpo,
    easeInOutCirc: easeInOutCirc,
    easeOutBack: easeOutBack,
    prepareMaskTokens: prepareMaskTokens,
    applyMaskSlide: applyMaskSlide,
    applyPopStamp: applyPopStamp,
    applyHighlightSweep: applyHighlightSweep,
    applyOdometer: applyOdometer,
    applyTypewriter: applyTypewriter,
  };
})(typeof window !== 'undefined' ? window : globalThis);
