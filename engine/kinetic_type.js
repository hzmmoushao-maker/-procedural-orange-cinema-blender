/**
 * Deterministic Frame-Clock Kinetic Typography & Disney-12 Motion Engine (v7.0.0 — Zero-Spoiler Auto-Cue Locked)
 * Zero external dependencies — 100% deterministic under headless Chrome frame-stepping!
 *
 * Eliminates dead snap-on text, premature spoilers, & stiff robotic entrances across all 2D/2.5D HTML stages:
 *   1. STRICT ZERO-SPOILER GATE: Whenever `t < t0 - 0.02`, EVERY primitive enforces `opacity: 0; visibility: hidden`
 *      and auto-registers `(el, t0)` in `window.__WORD_CUES__` for pre-render audit by `scripts/audit_stage_25d.py`!
 *   2. 7 Disney-12 Kinetic Primitives:
 *        applyMaskSlide, applyPopStamp, applyAnticipationPop, applyFollowThroughGroup,
 *        applyHighlightSweep, applyOdometer, applyTypewriter.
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

  function registerCue(el, t0, label) {
    if (!el || t0 == null || isNaN(Number(t0))) return;
    if (root.WordSync && typeof root.WordSync.registerCue === 'function') {
      root.WordSync.registerCue(el, t0, label);
      return;
    }
    var cueT = Number(t0);
    if (el.dataset && (el.dataset.cueT == null || cueT < Number(el.dataset.cueT))) {
      el.dataset.cueT = cueT.toFixed(3);
    }
    root.__WORD_CUES__ = root.__WORD_CUES__ || [];
    for (var i = 0; i < root.__WORD_CUES__.length; i++) {
      if (root.__WORD_CUES__[i].el === el) {
        if (cueT < root.__WORD_CUES__[i].t0) root.__WORD_CUES__[i].t0 = cueT;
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

  function hideBeforeCue(el, t, t0, opts) {
    opts = opts || {};
    if (opts.allowPreShow) return false;
    registerCue(el, t0, opts.label);
    if (t < Number(t0) - 0.02) {
      el.style.opacity = '0';
      el.style.visibility = 'hidden';
      if (el.dataset) el.dataset.cueHidden = '1';
      return true;
    }
    el.style.visibility = 'visible';
    if (el.dataset) el.dataset.cueHidden = '0';
    return false;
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
      inner.style.willChange = 'transform, opacity, filter';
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
    if (hideBeforeCue(el, t, t0, opts)) return;
    el.style.opacity = '1';
    var dur = opts.dur || 0.34;
    var stagger = opts.stagger != null ? opts.stagger : (splitMode === 'word' ? 0.055 : 0.028);
    var distPct = opts.distPct != null ? opts.distPct : 118;
    var axis = opts.axis || 'y';
    var easeFn = opts.curve === 'circ' ? easeInOutCirc : easeOutExpo;
    var useBlur = opts.motionBlur !== false;
    var nodes = el.querySelectorAll('.kt-tok');
    for (var i = 0; i < nodes.length; i++) {
      var u = clamp01((t - (t0 + i * stagger)) / Math.max(0.05, dur));
      var e = easeFn(u);
      var off = (1 - e) * distPct;
      nodes[i].style.transform = axis === 'x'
        ? 'translate3d(' + off.toFixed(2) + '%, 0, 0)'
        : 'translate3d(0, ' + off.toFixed(2) + '%, 0)';
      nodes[i].style.opacity = clamp01(u * 3.5).toFixed(3);
      if (useBlur) {
        var vel = u > 0.01 && u < 0.78 ? Math.sin(clamp01(u / 0.78) * Math.PI) * 3.2 : 0;
        nodes[i].style.filter = vel > 0.2 ? ('blur(' + vel.toFixed(2) + 'px)') : 'none';
      }
    }
  }

  function applyPopStamp(el, t, t0, opts) {
    if (!el) return;
    opts = opts || {};
    if (hideBeforeCue(el, t, t0, opts)) return;
    var dur = opts.dur || 0.30;
    var u = clamp01((t - t0) / Math.max(0.05, dur));
    var sc = 0.42 + 0.58 * easeOutBack(u, opts.overshoot || 1.65);
    var blur = (1 - easeOutExpo(u)) * (opts.blurPx != null ? opts.blurPx : 10);
    var rot = (1 - easeOutExpo(u)) * (opts.startRot != null ? opts.startRot : -4);
    el.style.opacity = clamp01(u * 4.5).toFixed(3);
    el.style.transform = 'scale(' + sc.toFixed(4) + ') rotate(' + rot.toFixed(2) + 'deg)';
    el.style.filter = blur > 0.15 ? ('blur(' + blur.toFixed(2) + 'px)') : 'none';
  }

  function applyAnticipationPop(el, t, t0, opts) {
    if (!el) return;
    opts = opts || {};
    if (hideBeforeCue(el, t, t0, opts)) {
      el.style.transform = 'translate3d(0, 40px, 0) scale(0.65, 0.55)';
      el.style.filter = 'blur(8px)';
      return;
    }
    var dur = opts.dur || 0.44;
    var u = clamp01((t - t0) / Math.max(0.08, dur));
    if (u <= 0.001) {
      el.style.opacity = '0';
      el.style.transform = 'translate3d(0, 40px, 0) scale(0.65, 0.55)';
      el.style.filter = 'blur(8px)';
      return;
    }
    var sx, sy, ty, blur;
    if (u < 0.22) {
      var k = u / 0.22;
      sx = 0.72 + 0.16 * k;
      sy = 0.62 - 0.08 * Math.sin(k * Math.PI);
      ty = 36 + 14 * Math.sin(k * Math.PI);
      blur = 6 * (1 - k * 0.4);
    } else {
      var m = (u - 0.22) / 0.78;
      var ov = easeOutBack(m, opts.overshoot || 1.55);
      var stretch = Math.sin(clamp01(m / 0.45) * Math.PI) * Math.exp(-3.8 * m) * 0.14;
      sx = (0.88 + 0.12 * ov) * (1 - stretch * 0.5);
      sy = (0.62 + 0.38 * ov) * (1 + stretch);
      ty = (1 - easeOutExpo(m)) * 36;
      blur = m < 0.45 ? Math.sin((m / 0.45) * Math.PI) * 4.5 : 0;
    }
    el.style.opacity = clamp01(u * 5.0).toFixed(3);
    el.style.transform =
      'translate3d(0, ' + ty.toFixed(1) + 'px, 0) ' +
      'scale(' + sx.toFixed(4) + ', ' + sy.toFixed(4) + ')';
    el.style.filter = blur > 0.2 ? ('blur(' + blur.toFixed(2) + 'px)') : 'none';
  }

  function applyFollowThroughGroup(parentEl, childSelector, t, t0, opts) {
    if (!parentEl) return;
    opts = opts || {};
    var children = parentEl.querySelectorAll(childSelector || '[data-ft]');
    var lag = opts.lag != null ? opts.lag : 0.065;
    var dur = opts.dur != null ? opts.dur : 0.38;
    var distY = opts.distY != null ? opts.distY : 32;
    for (var i = 0; i < children.length; i++) {
      var ct0 = t0 + i * lag;
      if (hideBeforeCue(children[i], t, ct0, opts)) continue;
      var u = clamp01((t - ct0) / Math.max(0.06, dur));
      var e = easeOutBack(u, opts.overshoot || 1.25);
      var y = (1 - easeOutExpo(u)) * distY;
      var rot = (1 - easeOutExpo(u)) * ((i % 2 === 0 ? -1 : 1) * 3.5);
      children[i].style.opacity = clamp01(u * 3.8).toFixed(3);
      children[i].style.transform =
        'translate3d(0, ' + y.toFixed(1) + 'px, 0) scale(' + (0.86 + 0.14 * e).toFixed(4) + ') rotate(' + rot.toFixed(2) + 'deg)';
    }
  }

  function applyHighlightSweep(el, t, t0, opts) {
    if (!el) return;
    opts = opts || {};
    if (hideBeforeCue(el, t, t0, opts)) return;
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
    if (hideBeforeCue(el, t, t0, opts)) return;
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
    el.style.opacity = clamp01(u * 5.0).toFixed(3);
    el.textContent = (opts.prefix || '') + txt + (opts.suffix || '');
  }

  function applyTypewriter(el, t, t0, opts) {
    if (!el) return;
    opts = opts || {};
    if (el.dataset.ktFullText == null) {
      el.dataset.ktFullText = el.textContent || '';
    }
    if (hideBeforeCue(el, t, t0, opts)) {
      el.textContent = '';
      return;
    }
    el.style.opacity = '1';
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
    applyAnticipationPop: applyAnticipationPop,
    applyFollowThroughGroup: applyFollowThroughGroup,
    applyHighlightSweep: applyHighlightSweep,
    applyOdometer: applyOdometer,
    applyTypewriter: applyTypewriter,
  };
})(typeof window !== 'undefined' ? window : globalThis);
