/**
 * 2.5D Film Virtual Camera, Monotone PCHIP Continuous Flight, Log-Zoom + Straight-Chord
 * Center Coupling, Zero-Drunk Locked Holds, Velocity Motion Blur, Optical DOF & Telemetry Engine (v8.0.0)
 *
 * Zero external dependencies — 100% deterministic under headless Chrome frame-stepping!
 *
 * v8.0.0 CINEMATIC PRECISION ARCHITECTURE:
 *   1. EXACT FRITSCH-CARLSON PCHIP (`fritschCarlsonTangents`, `evalPchip`, `addContinuousFlight`):
 *        C1-smooth monotonic piecewise cubic Hermite splines with zero overshoot, zero ringing,
 *        and exact zero-slope `holdUntil` flat knots for steady explanatory holds.
 *   2. LOGARITHMIC ZOOM + VAN WIJK-NUIJ STRAIGHT-CHORD CENTER COUPLING (`logZoomLerp`, `zoomCompensatedWeight`):
 *        Exponential zoom interpolation coupled with `1/z`-normalized center weighting so every
 *        zoom+pan chord tracks a straight visual path with constant apparent screen velocity.
 *   3. PURE-MATH ONE-TAKE CAMERA PRIMITIVES:
 *        `addPathFollow` (arc-length polyline trace ride), `addApertureDive` (monotonic center dive +
 *        optional axial rotation & focus pull), `addColorFillZoom` (exponential frame-fill transition),
 *        and `addHiddenCutBridge` (`white_flash` | `black_dip` | `occlusion_wipe`).
 *   4. ZERO-DRUNK LOCKED-HOLD DEFAULTS:
 *        `breathPx = 0.0` default, zero forced bank/bow/dip/drift, and `sanitizeCameraCurve()`
 *        enforcing monotonic `ease_in_out_quint` (`cubicBezier(u, 0.83, 0.0, 0.17, 1.0)`) on all
 *        camera moves while preserving `anticipationEase` & `anticipation_burst` for `KineticType` props.
 *   5. DRUNK-CAMERA AUDIT TELEMETRY (`getTelemetry`):
 *        Reports `drunkReversalCount`, `maxUnmotivatedRollDeg`, `teleportCount`, `lockedHoldRatio`,
 *        `breathPx`, and `cutTimes` alongside v7 depth/zoom/conveyor metrics.
 */
(function (root) {
  'use strict';

  function clamp01(x) { return x <= 0 ? 0 : x >= 1 ? 1 : x; }
  function lerp(a, b, t) { return a + (b - a) * t; }

  function logZoomLerp(z0, z1, e) {
    z0 = Math.max(1e-4, Number(z0));
    z1 = Math.max(1e-4, Number(z1));
    if (Math.abs(z1 - z0) < 1e-7) return lerp(z0, z1, e);
    return z0 * Math.pow(z1 / z0, e);
  }

  function zoomCompensatedWeight(z0, z1, zCur, e) {
    z0 = Number(z0);
    z1 = Number(z1);
    zCur = Number(zCur);
    if (!(z0 > 1e-4 && z1 > 1e-4 && zCur > 1e-4) || Math.abs(z1 - z0) < 1e-5) {
      return e;
    }
    var w = ((1 / z0) - (1 / zCur)) / ((1 / z0) - (1 / z1));
    return clamp01(w);
  }

  /**
   * Exact Fritsch-Carlson (1980) Monotone Piecewise Cubic Hermite tangents.
   * Guarantees zero overshoot, zero non-physical extrema, and exact flat `m = 0` on hold spans.
   */
  function fritschCarlsonTangents(ts, ys) {
    var n = ts.length;
    if (n === 0) return [];
    if (n === 1) return [0];

    var d = new Array(n - 1);
    for (var k = 0; k < n - 1; k++) {
      var dt = ts[k + 1] - ts[k];
      d[k] = dt > 1e-9 ? (ys[k + 1] - ys[k]) / dt : 0;
    }
    if (n === 2) return [d[0], d[0]];

    var m = new Array(n);
    // Weighted harmonic mean for interior knots (Brodlie / Fritsch-Carlson)
    for (var i = 1; i < n - 1; i++) {
      if (Math.abs(d[i - 1]) < 1e-12 || Math.abs(d[i]) < 1e-12 || (d[i - 1] > 0) !== (d[i] > 0)) {
        m[i] = 0;
      } else {
        var h0 = ts[i] - ts[i - 1];
        var h1 = ts[i + 1] - ts[i];
        var w1 = 2 * h1 + h0;
        var w2 = h1 + 2 * h0;
        m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i]);
      }
    }

    // One-sided non-centered three-point endpoint derivatives with sign & magnitude clamping
    if (Math.abs(d[0]) < 1e-12) {
      m[0] = 0;
    } else {
      var ha0 = ts[1] - ts[0];
      var ha1 = ts[2] - ts[1];
      var m0 = ((2 * ha0 + ha1) * d[0] - ha0 * d[1]) / Math.max(1e-9, ha0 + ha1);
      if ((m0 > 0) !== (d[0] > 0)) m0 = 0;
      else if ((d[0] > 0) !== (d[1] > 0) && Math.abs(m0) > 3 * Math.abs(d[0])) m0 = 3 * d[0];
      m[0] = m0;
    }

    if (Math.abs(d[n - 2]) < 1e-12) {
      m[n - 1] = 0;
    } else {
      var hb0 = ts[n - 1] - ts[n - 2];
      var hb1 = ts[n - 2] - ts[n - 3];
      var mn = ((2 * hb0 + hb1) * d[n - 2] - hb0 * d[n - 3]) / Math.max(1e-9, hb0 + hb1);
      if ((mn > 0) !== (d[n - 2] > 0)) mn = 0;
      else if ((d[n - 2] > 0) !== (d[n - 3] > 0) && Math.abs(mn) > 3 * Math.abs(d[n - 2])) mn = 3 * d[n - 2];
      m[n - 1] = mn;
    }

    // Fritsch-Carlson sufficiency condition: alpha^2 + beta^2 <= 9 on every interval
    for (var j = 0; j < n - 1; j++) {
      if (Math.abs(d[j]) < 1e-12) {
        m[j] = 0;
        m[j + 1] = 0;
        continue;
      }
      var alpha = m[j] / d[j];
      var beta = m[j + 1] / d[j];
      if (alpha < 0) { alpha = 0; m[j] = 0; }
      if (beta < 0) { beta = 0; m[j + 1] = 0; }
      var r2 = alpha * alpha + beta * beta;
      if (r2 > 9) {
        var tau = 3.0 / Math.sqrt(r2);
        m[j] = tau * alpha * d[j];
        m[j + 1] = tau * beta * d[j];
      }
    }
    return m;
  }

  function evalPchip(ts, ys, ms, t) {
    var n = ts.length;
    if (n === 0) return 0;
    if (n === 1 || t <= ts[0]) return ys[0];
    if (t >= ts[n - 1]) return ys[n - 1];

    // Binary search for segment [lo, lo + 1] containing t
    var lo = 0;
    var hi = n - 2;
    while (lo < hi) {
      var mid = (lo + hi + 1) >> 1;
      if (ts[mid] <= t) lo = mid;
      else hi = mid - 1;
    }
    var h = ts[lo + 1] - ts[lo];
    if (h <= 1e-12) return ys[lo + 1];
    var u = (t - ts[lo]) / h;
    var u2 = u * u;
    var u3 = u2 * u;
    var h00 = 2 * u3 - 3 * u2 + 1;
    var h10 = u3 - 2 * u2 + u;
    var h01 = -2 * u3 + 3 * u2;
    var h11 = u3 - u2;
    return h00 * ys[lo] + h10 * h * ms[lo] + h01 * ys[lo + 1] + h11 * h * ms[lo + 1];
  }

  // Explicit Cinema Shot-Size Presets for 2.5D Framing
  var SHOT_SIZES = {
    WIDE: 0.80,
    MEDIUM: 1.00,
    MEDIUM_CLOSE: 1.30,
    CLOSEUP: 1.65,
    EXTREME_CLOSE: 2.02,
  };

  function resolveZoom(cfg, fallbackZoom) {
    if (cfg && cfg.zoom != null) return Number(cfg.zoom);
    if (cfg && cfg.shotSize && SHOT_SIZES[cfg.shotSize] != null) return SHOT_SIZES[cfg.shotSize];
    return fallbackZoom != null ? Number(fallbackZoom) : 1.0;
  }

  // Exact Newton-Raphson CSS/AE cubic-bezier(x1, y1, x2, y2) solver (parity with cinema_camera.py)
  function cubicBezier(u, x1, y1, x2, y2) {
    u = clamp01(u);
    if (u <= 0) return 0;
    if (u >= 1) return 1;
    var cx = 3 * x1;
    var bx = 3 * (x2 - x1) - cx;
    var ax = 1 - cx - bx;
    var cy = 3 * y1;
    var by = 3 * (y2 - y1) - cy;
    var ay = 1 - cy - by;
    var s = u;
    var ok = false;
    for (var i = 0; i < 8; i++) {
      var x = ((ax * s + bx) * s + cx) * s - u;
      if (Math.abs(x) < 1e-6) { ok = true; break; }
      var dx = (3 * ax * s + 2 * bx) * s + cx;
      if (Math.abs(dx) < 1e-6) break;
      s = clamp01(s - x / dx);
    }
    if (!ok) {
      var lo = 0, hi = 1;
      for (var j = 0; j < 14; j++) {
        var mid = 0.5 * (lo + hi);
        var xm = ((ax * mid + bx) * mid + cx) * mid;
        if (xm < u) lo = mid; else hi = mid;
      }
      s = 0.5 * (lo + hi);
    }
    return ((ay * s + by) * s + cy) * s;
  }

  // Disney Principle #2 (Anticipation) + #5 (Follow-Through / Overshoot) curve (KineticType props ONLY!)
  function anticipationEase(u, pullback) {
    u = clamp01(u);
    if (u <= 0) return 0;
    if (u >= 0.998) return 1;
    var pb = pullback != null ? pullback : 0.14;
    if (u < 0.22) {
      var k = u / 0.22;
      return -pb * Math.sin(k * Math.PI);
    }
    var m = (u - 0.22) / 0.78;
    var base = cubicBezier(m, 0.16, 0.92, 0.26, 1.0);
    var ring = 0.055 * Math.exp(-5.0 * m) * Math.sin(m * Math.PI * 2.0);
    return base + ring;
  }

  // Disney Principle #5 (Overlapping Action): secondary child lags behind parent & settles softly
  function followThroughOffset(u, lag, amp) {
    var lagged = clamp01((u - (lag != null ? lag : 0.10)) / Math.max(0.15, 1 - (lag != null ? lag : 0.10)));
    var e = cubicBezier(lagged, 0.18, 0.88, 0.28, 1.0);
    var settle = 0.06 * Math.exp(-4.8 * lagged) * Math.sin(lagged * Math.PI * 2.1);
    return (e + settle) * (amp != null ? amp : 1.0);
  }

  var SPEED_CURVES = {
    snap_settle:         function (u) { return cubicBezier(u, 0.24, 0.0, 0.14, 1.0); },
    ease_in_out_quint:   function (u) { return cubicBezier(u, 0.83, 0.0, 0.17, 1.0); },
    snappy_station_whip: function (u) { return cubicBezier(u, 0.72, 0.0, 0.20, 1.0); },
    comma_push:          function (u) { return cubicBezier(u, 0.16, 0.88, 0.24, 1.0); },
    ease_in_out_cinema:  function (u) { return cubicBezier(u, 0.44, 0.0, 0.56, 1.0); },
    slow_in_fast_out:    function (u) { return cubicBezier(u, 0.68, 0.0, 0.90, 0.28); },
    fast_in_slow_out:    function (u) { return cubicBezier(u, 0.12, 0.86, 0.22, 1.0); },
    dramatic_s_surge:    function (u) { return cubicBezier(u, 0.80, 0.0, 0.18, 1.0); },
    weighted_steadicam:  function (u) { return cubicBezier(u, 0.26, 0.08, 0.28, 1.0); },
    overshoot_settle:    function (u) {
      u = clamp01(u);
      if (u >= 0.998) return 1;
      return cubicBezier(u, 0.20, 0.90, 0.30, 1.0) + 0.042 * Math.exp(-5.2 * u) * Math.sin(u * Math.PI * 2.2);
    },
    anticipation_burst:  function (u) { return anticipationEase(u, 0.14); },
    linear:              clamp01,
  };

  function sanitizeCameraCurve(name) {
    if (!name || name === 'anticipation_burst' || name === 'overshoot_settle' || !SPEED_CURVES[name]) {
      return 'ease_in_out_quint';
    }
    return name;
  }

  function evalCurve(name, u) {
    var fn = SPEED_CURVES[name] || SPEED_CURVES.ease_in_out_cinema;
    return fn(clamp01(u));
  }

  function quadBezier2D(p0, p1, p2, e) {
    var mt = 1 - e;
    return {
      x: p0.x * mt * mt + 2 * p1.x * mt * e + p2.x * e * e,
      y: p0.y * mt * mt + 2 * p1.y * mt * e + p2.y * e * e,
    };
  }

  function create(viewportEl, opts) {
    opts = opts || {};
    var width = opts.width || 1920;
    var height = opts.height || 1080;
    var focalDepth = opts.focalDepth || 900;
    var defaultAperture = opts.aperture != null ? opts.aperture : 0.036;
    var maxBlurPx = opts.maxBlurPx != null ? opts.maxBlurPx : 14.0;
    var dofDeadzone = opts.dofDeadzone != null ? opts.dofDeadzone : 24.0;
    var breathPx = opts.breathPx != null ? Number(opts.breathPx) : 0.0;
    var motionBlurEnabled = opts.motionBlur !== false;
    var motionBlurGain = opts.motionBlurGain != null ? opts.motionBlurGain : 0.0042;
    var maxMotionBlurPx = opts.maxMotionBlurPx != null ? opts.maxMotionBlurPx : 11.0;

    if (viewportEl) {
      if (!viewportEl.style.position) viewportEl.style.position = 'relative';
      viewportEl.style.overflow = 'hidden';
    }

    var shots = [];
    var impacts = [];
    var layers = [];
    var occlusionWipes = [];
    var cutTimes = [];
    var cutOverlayEl = null;
    var auditMask = { hideIP: false };
    var lastState = {
      x: opts.startX != null ? opts.startX : width * 0.5,
      y: opts.startY != null ? opts.startY : height * 0.5,
      z: opts.startZ != null ? opts.startZ : 0,
      zoom: resolveZoom({ zoom: opts.startZoom, shotSize: opts.startShotSize }, 1.0),
      roll: opts.startRoll != null ? opts.startRoll : 0.0,
      focusZ: opts.startFocusZ != null ? opts.startFocusZ : 0.0,
      aperture: defaultAperture,
      rollMotivated: !!(opts.motivatedRoll),
    };

    function isRollMotivated(cfg, s0, rollEnd, bankDeg) {
      if (cfg && cfg.motivatedRoll) return true;
      if (Math.abs(bankDeg || 0) > 1e-3) return false;
      var hasExplicitRoll = cfg && (cfg.rollEnd != null || cfg.roll1 != null || cfg.rot1 != null);
      if (!hasExplicitRoll && lastState.rollMotivated) return true;
      return false;
    }

    function registerShot(kind, t0, t1, curve, evalFn, meta) {
      var entry = Object.assign({
        kind: kind,
        t0: Number(t0),
        t1: Number(t1),
        curve: curve,
        eval: evalFn,
      }, meta || {});
      shots.push(entry);
      shots.sort(function (a, b) { return a.t0 - b.t0; });
      lastState = evalFn(1.0);
      lastState.rollMotivated = !!(entry.motivatedRoll && Math.abs(lastState.roll || 0) > 1e-3);
      return api;
    }

    function addStationHop(tMove0, tMove1, tHoldEnd, cfg) {
      cfg = cfg || {};
      var s0 = {
        x: cfg.x0 != null ? cfg.x0 : lastState.x,
        y: cfg.y0 != null ? cfg.y0 : lastState.y,
        z: cfg.z0 != null ? cfg.z0 : lastState.z,
        zoom: resolveZoom({ zoom: cfg.zoom0, shotSize: cfg.shotSize0 }, lastState.zoom),
        roll: cfg.roll0 != null ? cfg.roll0 : lastState.roll,
        focusZ: cfg.focusZ0 != null ? cfg.focusZ0 : lastState.focusZ,
        aperture: cfg.aperture0 != null ? cfg.aperture0 : lastState.aperture,
      };
      var tx = cfg.x != null ? cfg.x : s0.x;
      var ty = cfg.y != null ? cfg.y : s0.y;
      var tz = cfg.z != null ? cfg.z : s0.z;
      var tZoom = resolveZoom(cfg, s0.zoom);
      var tFocus = cfg.focusZ != null ? cfg.focusZ : s0.focusZ;
      var tAp = cfg.aperture != null ? cfg.aperture : s0.aperture;
      var bankDeg = cfg.bankDeg != null ? cfg.bankDeg : 0.0;
      var rollEnd = cfg.rollEnd != null ? cfg.rollEnd : 0.0;
      var arcX = cfg.arcX != null ? cfg.arcX : (s0.x + tx) * 0.5;
      var arcY = cfg.arcY != null ? cfg.arcY : (s0.y + ty) * 0.5;
      var moveCurve = sanitizeCameraCurve(cfg.moveCurve || 'snappy_station_whip');
      var holdCurve = sanitizeCameraCurve(cfg.holdCurve || 'comma_push');
      var motivatedRoll = isRollMotivated(cfg, s0, rollEnd, bankDeg);

      registerShot('station_hop_move', tMove0, tMove1, moveCurve, function (u) {
        var e = evalCurve(moveCurve, u);
        var zCur = logZoomLerp(s0.zoom, tZoom, e);
        var wp = zoomCompensatedWeight(s0.zoom, tZoom, zCur, e);
        var pt = quadBezier2D(s0, { x: arcX, y: arcY }, { x: tx, y: ty }, wp);
        return {
          x: pt.x, y: pt.y, z: lerp(s0.z, tz, wp),
          zoom: zCur,
          roll: lerp(s0.roll, rollEnd, e) + bankDeg * Math.sin(e * Math.PI),
          focusZ: lerp(s0.focusZ, tFocus, e),
          aperture: lerp(s0.aperture, tAp, e),
        };
      }, { motivatedRoll: motivatedRoll });

      if (tHoldEnd > tMove1 + 0.02) {
        var dx = cfg.driftX != null ? cfg.driftX : 0;
        var dy = cfg.driftY != null ? cfg.driftY : 0;
        var dZoom = cfg.driftZoom != null ? cfg.driftZoom : 0;
        var tZoomEnd = Math.max(1e-4, tZoom + dZoom);
        var holdFocusEnd = cfg.focusZEnd != null ? cfg.focusZEnd : tFocus;
        registerShot('station_hop_hold', tMove1, tHoldEnd, holdCurve, function (u) {
          var e = evalCurve(holdCurve, u);
          var zHold = logZoomLerp(tZoom, tZoomEnd, e);
          var wh = zoomCompensatedWeight(tZoom, tZoomEnd, zHold, e);
          var ef = evalCurve('ease_in_out_quint', clamp01((u - 0.08) / 0.80));
          return {
            x: tx + dx * wh, y: ty + dy * wh, z: tz,
            zoom: zHold,
            roll: rollEnd,
            focusZ: lerp(tFocus, holdFocusEnd, ef),
            aperture: tAp,
          };
        }, { motivatedRoll: motivatedRoll });
      }
      return api;
    }

    function addFocusZoom(t0, t1, target, cfg) {
      cfg = cfg || {};
      var tx = target && target.x != null ? Number(target.x) : lastState.x;
      var ty = target && target.y != null ? Number(target.y) : lastState.y;
      var tz = target && target.z != null ? Number(target.z) : lastState.focusZ;
      var s0 = Object.assign({}, lastState, cfg.from || {});
      var targetZoom = resolveZoom(cfg, SHOT_SIZES.CLOSEUP);
      var focusEnd = cfg.focusZ != null ? Number(cfg.focusZ) : tz;
      var curve = sanitizeCameraCurve(cfg.curve || 'comma_push');
      var bankDeg = cfg.bankDeg != null ? cfg.bankDeg : 0.0;
      var rollEnd = cfg.rollEnd != null ? cfg.rollEnd : 0.0;
      var motivatedRoll = isRollMotivated(cfg, s0, rollEnd, bankDeg);

      registerShot('focus_zoom_25d', t0, t1, curve, function (u) {
        var e = evalCurve(curve, u);
        var zCur = logZoomLerp(s0.zoom, targetZoom, e);
        var wp = zoomCompensatedWeight(s0.zoom, targetZoom, zCur, e);
        return {
          x: lerp(s0.x, tx, wp),
          y: lerp(s0.y, ty, wp),
          z: s0.z,
          zoom: zCur,
          roll: lerp(s0.roll, rollEnd, e) + bankDeg * Math.sin(e * Math.PI),
          focusZ: lerp(s0.focusZ, focusEnd, e),
          aperture: cfg.aperture != null ? cfg.aperture : s0.aperture,
        };
      }, { motivatedRoll: motivatedRoll });

      if (cfg.holdUntil != null && Number(cfg.holdUntil) > t1 + 0.02) {
        var dZoom = cfg.driftZoom != null ? cfg.driftZoom : 0;
        var dx = cfg.driftX != null ? cfg.driftX : 0;
        var dy = cfg.driftY != null ? cfg.driftY : 0;
        var zHoldEnd = Math.max(1e-4, targetZoom + dZoom);
        registerShot('focus_zoom_hold', t1, Number(cfg.holdUntil), 'weighted_steadicam', function (u) {
          var e = evalCurve('weighted_steadicam', u);
          var zHold = logZoomLerp(targetZoom, zHoldEnd, e);
          var wh = zoomCompensatedWeight(targetZoom, zHoldEnd, zHold, e);
          return {
            x: tx + dx * wh,
            y: ty + dy * wh,
            z: s0.z,
            zoom: zHold,
            roll: rollEnd,
            focusZ: focusEnd,
            aperture: cfg.aperture != null ? cfg.aperture : s0.aperture,
          };
        }, { motivatedRoll: motivatedRoll });
      }
      return api;
    }

    /**
     * SHOT-SIZE PUNCH (`addShotSizePunch`):
     * Enforces cinema shot-size drama with monotonic ease_in_out_quint (zero anticipation pullback).
     */
    function addShotSizePunch(t0, t1, target, cfg) {
      cfg = cfg || {};
      var desired = Object.assign({ shotSize: 'CLOSEUP', curve: 'ease_in_out_quint', bankDeg: 0.0 }, cfg);
      return addFocusZoom(t0, t1, target, desired);
    }

    /**
     * TRUE Z-CORRIDOR FLY-THROUGH (`addZCorridorDive`):
     * Moves virtual camera forward/backward through 3D Z-space with log-zoom straight-chord coupling.
     */
    function addZCorridorDive(t0, t1, cfg) {
      cfg = cfg || {};
      var s0 = Object.assign({}, lastState, cfg.from || {});
      var x1 = cfg.x1 != null ? Number(cfg.x1) : s0.x;
      var y1 = cfg.y1 != null ? Number(cfg.y1) : s0.y;
      var z1 = cfg.z1 != null ? Number(cfg.z1) : (s0.z + (cfg.dz != null ? Number(cfg.dz) : -320));
      var zoom1 = resolveZoom({ zoom: cfg.zoom1, shotSize: cfg.shotSize }, s0.zoom);
      var f1 = cfg.focusZ1 != null ? Number(cfg.focusZ1) : (cfg.focusZ != null ? Number(cfg.focusZ) : z1);
      var bankDeg = cfg.bankDeg != null ? cfg.bankDeg : 0.0;
      var rollEnd = cfg.roll1 != null ? cfg.roll1 : 0.0;
      var curve = sanitizeCameraCurve(cfg.curve || 'dramatic_s_surge');
      var bowX = cfg.bowX != null ? Number(cfg.bowX) : 0;
      var bowY = cfg.bowY != null ? Number(cfg.bowY) : 0;
      var arcX = cfg.arcX != null ? cfg.arcX : (s0.x + x1) * 0.5 + bowX;
      var arcY = cfg.arcY != null ? cfg.arcY : (s0.y + y1) * 0.5 + bowY;
      var motivatedRoll = isRollMotivated(cfg, s0, rollEnd, bankDeg);
      return registerShot('z_corridor_dive', t0, t1, curve, function (u) {
        var e = evalCurve(curve, u);
        var zCur = logZoomLerp(s0.zoom, zoom1, e);
        var wp = zoomCompensatedWeight(s0.zoom, zoom1, zCur, e);
        var pt = quadBezier2D(s0, { x: arcX, y: arcY }, { x: x1, y: y1 }, wp);
        var ef = evalCurve('ease_in_out_quint', clamp01((u - 0.12) / 0.80));
        return {
          x: pt.x,
          y: pt.y,
          z: lerp(s0.z, z1, wp),
          zoom: zCur,
          roll: lerp(s0.roll, rollEnd, e) + bankDeg * Math.sin(e * Math.PI),
          focusZ: lerp(s0.focusZ, f1, ef),
          aperture: cfg.aperture != null ? cfg.aperture : s0.aperture,
        };
      }, { motivatedRoll: motivatedRoll });
    }

    /**
     * VERTICAL CRANE JIB (`addCraneVertical`):
     * True vertical camera sweep (`|Δy| >= 500px`) with zero forced bow or tilt.
     */
    function addCraneVertical(t0, t1, cfg) {
      cfg = cfg || {};
      var s0 = Object.assign({}, lastState, cfg.from || {});
      var y1 = cfg.y1 != null ? Number(cfg.y1) : (s0.y + (cfg.dy != null ? Number(cfg.dy) : -760));
      var x1 = cfg.x1 != null ? Number(cfg.x1) : s0.x;
      var zoom1 = resolveZoom({ zoom: cfg.zoom1, shotSize: cfg.shotSize }, s0.zoom);
      var f1 = cfg.focusZ1 != null ? Number(cfg.focusZ1) : (cfg.focusZ != null ? Number(cfg.focusZ) : s0.focusZ);
      var bankDeg = cfg.bankDeg != null ? cfg.bankDeg : 0.0;
      var roll1 = cfg.roll1 != null ? cfg.roll1 : 0.0;
      var curve = sanitizeCameraCurve(cfg.curve || 'dramatic_s_surge');
      var bowX = cfg.bowX != null ? Number(cfg.bowX) : 0;
      var arcX = cfg.arcX != null ? cfg.arcX : (s0.x + x1) * 0.5 + bowX;
      var arcY = cfg.arcY != null ? cfg.arcY : (s0.y + y1) * 0.5;
      var motivatedRoll = isRollMotivated(cfg, s0, roll1, bankDeg);
      return registerShot('crane_vertical_25d', t0, t1, curve, function (u) {
        var e = evalCurve(curve, u);
        var zCur = logZoomLerp(s0.zoom, zoom1, e);
        var wp = zoomCompensatedWeight(s0.zoom, zoom1, zCur, e);
        var pt = quadBezier2D(s0, { x: arcX, y: arcY }, { x: x1, y: y1 }, wp);
        return {
          x: pt.x, y: pt.y, z: lerp(s0.z, cfg.z1 != null ? Number(cfg.z1) : s0.z, wp),
          zoom: zCur,
          roll: lerp(s0.roll, roll1, e) + bankDeg * Math.sin(e * Math.PI),
          focusZ: lerp(s0.focusZ, f1, e),
          aperture: cfg.aperture != null ? cfg.aperture : s0.aperture,
        };
      }, { motivatedRoll: motivatedRoll });
    }

    /**
     * DIAGONAL CINEMA ARC (`addDiagonalArc`):
     * Simultaneous X + Y + Log-Zoom + FocusZ straight-chord swoop with zero forced dip or tilt.
     */
    function addDiagonalArc(t0, t1, cfg) {
      cfg = cfg || {};
      var s0 = Object.assign({}, lastState, cfg.from || {});
      var x1 = cfg.x1 != null ? Number(cfg.x1) : (s0.x + (cfg.dx != null ? Number(cfg.dx) : 640));
      var y1 = cfg.y1 != null ? Number(cfg.y1) : (s0.y + (cfg.dy != null ? Number(cfg.dy) : -460));
      var z1 = cfg.z1 != null ? Number(cfg.z1) : s0.z;
      var zoom1 = resolveZoom({ zoom: cfg.zoom1, shotSize: cfg.shotSize }, s0.zoom * 1.25);
      var f1 = cfg.focusZ1 != null ? Number(cfg.focusZ1) : (cfg.focusZ != null ? Number(cfg.focusZ) : s0.focusZ);
      var bankDeg = cfg.bankDeg != null ? cfg.bankDeg : 0.0;
      var roll1 = cfg.roll1 != null ? cfg.roll1 : 0.0;
      var curve = sanitizeCameraCurve(cfg.curve || 'snappy_station_whip');
      var arcX = cfg.arcX != null ? cfg.arcX : (s0.x + x1) * 0.5;
      var arcY = cfg.arcY != null ? cfg.arcY : (s0.y + y1) * 0.5;
      var motivatedRoll = isRollMotivated(cfg, s0, roll1, bankDeg);
      return registerShot('diagonal_arc_25d', t0, t1, curve, function (u) {
        var e = evalCurve(curve, u);
        var zCur = logZoomLerp(s0.zoom, zoom1, e);
        var wp = zoomCompensatedWeight(s0.zoom, zoom1, zCur, e);
        var pt = quadBezier2D(s0, { x: arcX, y: arcY }, { x: x1, y: y1 }, wp);
        return {
          x: pt.x, y: pt.y, z: lerp(s0.z, z1, wp),
          zoom: zCur,
          roll: lerp(s0.roll, roll1, e) + bankDeg * Math.sin(e * Math.PI),
          focusZ: lerp(s0.focusZ, f1, e),
          aperture: cfg.aperture != null ? cfg.aperture : s0.aperture,
        };
      }, { motivatedRoll: motivatedRoll });
    }

    /**
     * PHYSICAL FOREGROUND OCCLUSION PASS-THROUGH WIPE (`addOcclusionWipe`):
     * Sweeps an oversized foreground element across the lens (`z = +320`) with motion blur.
     */
    function addOcclusionWipe(t0, t1, occluderElOrLayer, cfg) {
      cfg = cfg || {};
      var layer = occluderElOrLayer && occluderElOrLayer.el
        ? occluderElOrLayer
        : registerLayer(occluderElOrLayer, {
            x: lastState.x, y: lastState.y,
            z: cfg.z != null ? Number(cfg.z) : (lastState.z + 320),
            scale: cfg.scale != null ? Number(cfg.scale) : 2.2,
            opacity: 0,
            depthDim: false,
            role: 'occluder',
          });
      layer.role = 'occluder';
      occlusionWipes.push({
        t0: Number(t0),
        t1: Number(t1),
        layer: layer,
        axis: cfg.axis || 'x',
        direction: cfg.direction != null ? Number(cfg.direction) : -1,
        spanPx: cfg.spanPx != null ? Number(cfg.spanPx) : 2100,
        zOffset: cfg.zOffset != null ? Number(cfg.zOffset) : 320,
        blurPx: cfg.blurPx != null ? Number(cfg.blurPx) : 13.0,
        curve: sanitizeCameraCurve(cfg.curve || 'snappy_station_whip'),
      });
      return api;
    }

    function addRackFocus(t0, t1, cfg) {
      cfg = cfg || {};
      var s0 = Object.assign({}, lastState, cfg.from || {});
      var x1 = cfg.x1 != null ? cfg.x1 : s0.x + (cfg.dx != null ? cfg.dx : 36);
      var y1 = cfg.y1 != null ? cfg.y1 : s0.y + (cfg.dy != null ? cfg.dy : -10);
      var zoom1 = resolveZoom({ zoom: cfg.zoom1, shotSize: cfg.shotSize }, s0.zoom + 0.08);
      var f0 = cfg.focusZ0 != null ? cfg.focusZ0 : s0.focusZ;
      var f1 = cfg.focusZ1 != null ? cfg.focusZ1 : 0;
      var ap = cfg.aperture != null ? cfg.aperture : defaultAperture;
      var roll1 = cfg.roll1 != null ? cfg.roll1 : 0;
      var curve = sanitizeCameraCurve(cfg.curve || 'ease_in_out_cinema');
      var motivatedRoll = isRollMotivated(cfg, s0, roll1, 0);
      return registerShot('rack_focus_25d', t0, t1, curve, function (u) {
        var e = evalCurve(curve, u);
        var zCur = logZoomLerp(s0.zoom, zoom1, e);
        var wp = zoomCompensatedWeight(s0.zoom, zoom1, zCur, e);
        var ef = evalCurve('ease_in_out_quint', clamp01((u - 0.10) / 0.78));
        return {
          x: lerp(s0.x, x1, wp), y: lerp(s0.y, y1, wp), z: s0.z,
          zoom: zCur,
          roll: lerp(s0.roll, roll1, e),
          focusZ: lerp(f0, f1, ef),
          aperture: ap,
        };
      }, { motivatedRoll: motivatedRoll });
    }

    function addRackFocusBeat(t0, t1, cfg) {
      return addRackFocus(t0, t1, cfg);
    }

    function addParallaxGlide(t0, t1, cfg) {
      cfg = cfg || {};
      var s0 = Object.assign({}, lastState, cfg.from || {});
      var x1 = cfg.x1 != null ? cfg.x1 : s0.x + 280;
      var y1 = cfg.y1 != null ? cfg.y1 : s0.y;
      var zoom1 = resolveZoom({ zoom: cfg.zoom1, shotSize: cfg.shotSize }, s0.zoom + 0.08);
      var f1 = cfg.focusZ1 != null ? cfg.focusZ1 : (cfg.focusZ != null ? cfg.focusZ : s0.focusZ);
      var ap = cfg.aperture != null ? cfg.aperture : defaultAperture;
      var bankDeg = cfg.bankDeg != null ? cfg.bankDeg : 0.0;
      var roll1 = cfg.roll1 != null ? cfg.roll1 : 0;
      var curve = sanitizeCameraCurve(cfg.curve || 'weighted_steadicam');
      var motivatedRoll = isRollMotivated(cfg, s0, roll1, bankDeg);
      return registerShot('parallax_glide_25d', t0, t1, curve, function (u) {
        var e = evalCurve(curve, u);
        var zCur = logZoomLerp(s0.zoom, zoom1, e);
        var wp = zoomCompensatedWeight(s0.zoom, zoom1, zCur, e);
        return {
          x: lerp(s0.x, x1, wp), y: lerp(s0.y, y1, wp),
          z: lerp(s0.z, cfg.z1 != null ? cfg.z1 : s0.z, wp),
          zoom: zCur,
          roll: lerp(s0.roll, roll1, e) + bankDeg * Math.sin(e * Math.PI),
          focusZ: lerp(s0.focusZ, f1, e),
          aperture: ap,
        };
      }, { motivatedRoll: motivatedRoll });
    }

    function addZoomThrough(t0, t1, cfg) {
      cfg = cfg || {};
      var s0 = Object.assign({}, lastState, cfg.from || {});
      var x1 = cfg.x1 != null ? cfg.x1 : s0.x;
      var y1 = cfg.y1 != null ? cfg.y1 : s0.y;
      var z1 = cfg.z1 != null ? cfg.z1 : s0.z + 240;
      var zoom1 = resolveZoom({ zoom: cfg.zoom1, shotSize: cfg.shotSize }, s0.zoom * 1.85);
      var f1 = cfg.focusZ1 != null ? cfg.focusZ1 : -120;
      var roll1 = cfg.roll1 != null ? cfg.roll1 : 0;
      var curve = sanitizeCameraCurve(cfg.curve || 'slow_in_fast_out');
      var motivatedRoll = isRollMotivated(cfg, s0, roll1, 0);
      return registerShot('zoom_through_25d', t0, t1, curve, function (u) {
        var e = evalCurve(curve, u);
        var zCur = logZoomLerp(s0.zoom, zoom1, e);
        var wp = zoomCompensatedWeight(s0.zoom, zoom1, zCur, e);
        return {
          x: lerp(s0.x, x1, wp), y: lerp(s0.y, y1, wp),
          z: lerp(s0.z, z1, wp),
          zoom: zCur,
          roll: lerp(s0.roll, roll1, e),
          focusZ: lerp(s0.focusZ, f1, e),
          aperture: cfg.aperture != null ? cfg.aperture : defaultAperture,
        };
      }, { motivatedRoll: motivatedRoll });
    }

    /**
     * v8.1.0 CONTINUOUS PCHIP FLIGHT (`addContinuousFlight`):
     * Builds one C1-continuous Fritsch-Carlson spline timeline across waypoints, with exact flat
     * zero-slope knots for `holdUntil`, log-space `zoom`, monotonic `x/y/z/focusZ/roll/aperture`,
     * and crisp `snap_settle` default leg time-warping so moves accelerate cleanly instead of creeping.
     */
    function addContinuousFlight(waypoints, optsFlight) {
      optsFlight = optsFlight || {};
      if (!waypoints || !waypoints.length) return api;
      var defCurveRaw = optsFlight.defaultCurve != null ? optsFlight.defaultCurve : 'snap_settle';
      var defCurve = String(defCurveRaw).toLowerCase() === 'pchip' ? 'pchip' : sanitizeCameraCurve(defCurveRaw);
      var knots = [];
      var cur = Object.assign({}, lastState, optsFlight.from || {});
      var lastT = 0;

      for (var i = 0; i < waypoints.length; i++) {
        var wp = waypoints[i] || {};
        var t = wp.t != null ? Number(wp.t) : (i === 0 ? 0 : lastT + 1.0);
        if (i > 0 && t <= lastT) t = lastT + 1e-3;
        var wpCurveRaw = wp.curve != null ? wp.curve : defCurve;
        var wpCurve = String(wpCurveRaw).toLowerCase() === 'pchip' ? 'pchip' : sanitizeCameraCurve(wpCurveRaw);
        var st = {
          t: t,
          x: wp.x != null ? Number(wp.x) : cur.x,
          y: wp.y != null ? Number(wp.y) : cur.y,
          z: wp.z != null ? Number(wp.z) : cur.z,
          zoom: Math.max(1e-4, resolveZoom(wp, cur.zoom)),
          roll: wp.roll != null ? Number(wp.roll) : cur.roll,
          focusZ: wp.focusZ != null ? Number(wp.focusZ) : cur.focusZ,
          aperture: wp.aperture != null ? Number(wp.aperture) : cur.aperture,
          curve: wpCurve,
          allowSlowReveal: !!(wp.allowSlowReveal || wp.allow_slow_reveal),
          _isHoldEnd: false,
        };
        knots.push(st);
        lastT = t;
        var holdUntil = wp.holdUntil != null ? wp.holdUntil : wp.hold_until;
        if (holdUntil != null && Number(holdUntil) > t + 1e-4) {
          var th = Number(holdUntil);
          knots.push(Object.assign({}, st, { t: th, curve: 'pchip', _isHoldEnd: true }));
          lastT = th;
        }
        cur = st;
      }

      var n = knots.length;
      var ts = new Array(n);
      var xs = new Array(n);
      var ys = new Array(n);
      var zs = new Array(n);
      var lzs = new Array(n);
      var fzs = new Array(n);
      var rs = new Array(n);
      var aps = new Array(n);
      var hasRoll = false;
      for (var k = 0; k < n; k++) {
        ts[k] = knots[k].t;
        xs[k] = knots[k].x;
        ys[k] = knots[k].y;
        zs[k] = knots[k].z;
        lzs[k] = Math.log(knots[k].zoom);
        fzs[k] = knots[k].focusZ;
        rs[k] = knots[k].roll;
        aps[k] = knots[k].aperture;
        if (Math.abs(knots[k].roll) > 1e-4) hasRoll = true;
      }

      var mX = fritschCarlsonTangents(ts, xs);
      var mY = fritschCarlsonTangents(ts, ys);
      var mZ = fritschCarlsonTangents(ts, zs);
      var mLZ = fritschCarlsonTangents(ts, lzs);
      var mFZ = fritschCarlsonTangents(ts, fzs);
      var mR = fritschCarlsonTangents(ts, rs);
      var mAP = fritschCarlsonTangents(ts, aps);

      var tStart = ts[0];
      var tEnd = ts[n - 1];
      var span = Math.max(1e-4, tEnd - tStart);

      var legs = [];
      for (var j = 0; j < n - 1; j++) {
        var ka = knots[j];
        var kb = knots[j + 1];
        var isHold = Math.abs(kb.x - ka.x) < 1e-6 &&
                     Math.abs(kb.y - ka.y) < 1e-6 &&
                     Math.abs(kb.z - ka.z) < 1e-6 &&
                     Math.abs(kb.zoom - ka.zoom) < 1e-6 &&
                     Math.abs(kb.focusZ - ka.focusZ) < 1e-6 &&
                     Math.abs(kb.roll - ka.roll) < 1e-6;
        legs.push({
          index: j,
          t0: ka.t,
          t1: kb.t,
          kind: isHold ? 'hold' : 'move',
          curve: isHold ? 'pchip' : kb.curve,
          allowSlowReveal: !!kb.allowSlowReveal,
          x0: ka.x, y0: ka.y, z0: ka.z, zoom0: ka.zoom, focusZ0: ka.focusZ, roll0: ka.roll,
          x1: kb.x, y1: kb.y, z1: kb.z, zoom1: kb.zoom, focusZ1: kb.focusZ, roll1: kb.roll,
        });
      }

      function warpTimeMonotone(tRaw) {
        if (tRaw <= ts[0]) return ts[0];
        if (tRaw >= ts[n - 1]) return ts[n - 1];
        var lo = 0, hi = n - 1;
        while (hi - lo > 1) {
          var mid = (lo + hi) >> 1;
          if (ts[mid] <= tRaw) lo = mid;
          else hi = mid;
        }
        var ta = ts[lo], tb = ts[lo + 1];
        var dt = tb - ta;
        if (dt <= 1e-6) return tRaw;
        var kb = knots[lo + 1];
        if (kb._isHoldEnd || !kb.curve || kb.curve === 'pchip') return tRaw;
        var uLeg = clamp01((tRaw - ta) / dt);
        return ta + evalCurve(kb.curve, uLeg) * dt;
      }

      return registerShot('continuous_flight', tStart, tEnd, 'pchip_fritsch_carlson', function (u) {
        var tRaw = tStart + clamp01(u) * span;
        var t = warpTimeMonotone(tRaw);
        return {
          x: evalPchip(ts, xs, mX, t),
          y: evalPchip(ts, ys, mY, t),
          z: evalPchip(ts, zs, mZ, t),
          zoom: Math.exp(evalPchip(ts, lzs, mLZ, t)),
          roll: evalPchip(ts, rs, mR, t),
          focusZ: evalPchip(ts, fzs, mFZ, t),
          aperture: Math.max(1e-4, evalPchip(ts, aps, mAP, t)),
        };
      }, {
        legs: legs,
        motivatedRoll: !!(optsFlight.motivatedRoll || hasRoll),
      });
    }

    /**
     * v8.1.0 SNAPPY INFINITE-CANVAS TRANSIT (`addSnapTransit`):
     * Crisp 0.40s-0.85s spatial camera move to a distinct (x, y, z) station with `snap_settle`
     * curve and optional rock-steady `holdUntil` lock (replaces in-place opacity slide swaps!).
     */
    function addSnapTransit(t0, t1, target, cfg) {
      cfg = cfg || {};
      target = target || {};
      var s0 = Object.assign({}, lastState, cfg.from || {});
      var x1 = target.x != null ? Number(target.x) : (cfg.x1 != null ? Number(cfg.x1) : s0.x);
      var y1 = target.y != null ? Number(target.y) : (cfg.y1 != null ? Number(cfg.y1) : s0.y);
      var z1 = target.z != null ? Number(target.z) : (cfg.z1 != null ? Number(cfg.z1) : s0.z);
      var zoom1 = resolveZoom({ zoom: target.zoom != null ? target.zoom : cfg.zoom1, shotSize: target.shotSize || cfg.shotSize }, s0.zoom);
      var f1 = target.focusZ != null ? Number(target.focusZ) : (cfg.focusZ1 != null ? Number(cfg.focusZ1) : z1);
      var roll1 = target.roll != null ? Number(target.roll) : (cfg.roll1 != null ? Number(cfg.roll1) : 0);
      var ap = cfg.aperture != null ? Number(cfg.aperture) : s0.aperture;
      var curve = sanitizeCameraCurve(cfg.curve || 'snap_settle');
      var holdUntil = cfg.holdUntil != null ? cfg.holdUntil : (cfg.hold_until != null ? cfg.hold_until : target.holdUntil);
      return addContinuousFlight([
        { t: Number(t0), x: s0.x, y: s0.y, z: s0.z, zoom: s0.zoom, focusZ: s0.focusZ, roll: s0.roll, aperture: ap },
        {
          t: Number(t1),
          x: x1, y: y1, z: z1, zoom: zoom1, focusZ: f1, roll: roll1, aperture: ap,
          curve: curve,
          holdUntil: holdUntil,
          allowSlowReveal: !!(cfg.allowSlowReveal || cfg.allow_slow_reveal),
        },
      ], { defaultCurve: curve, motivatedRoll: Math.abs(roll1) > 1e-4 });
    }

    /**
     * v8.0.0 ARC-LENGTH POLYLINE PATH FOLLOWER (`addPathFollow`):
     * Smoothly rides along a 2D/3D polyline (`[{x, y, z?, zoom?, focusZ?}, ...]`) by exact
     * cumulative arc length using a monotonic speed curve (signal/trace rides).
     */
    function addPathFollow(t0, t1, points, cfg) {
      cfg = cfg || {};
      var s0 = Object.assign({}, lastState, cfg.from || {});
      var rawPts = (points && points.length) ? points : [s0];
      var pts = [];
      if (rawPts.length === 1) {
        pts.push(Object.assign({}, s0));
      }
      for (var i = 0; i < rawPts.length; i++) {
        var prev = pts.length ? pts[pts.length - 1] : s0;
        var p = rawPts[i] || {};
        pts.push({
          x: p.x != null ? Number(p.x) : prev.x,
          y: p.y != null ? Number(p.y) : prev.y,
          z: p.z != null ? Number(p.z) : prev.z,
          zoom: p.zoom != null ? Math.max(1e-4, Number(p.zoom)) : (p.shotSize ? resolveZoom(p, prev.zoom) : null),
          focusZ: p.focusZ != null ? Number(p.focusZ) : null,
          roll: p.roll != null ? Number(p.roll) : prev.roll,
          aperture: p.aperture != null ? Number(p.aperture) : prev.aperture,
        });
      }

      var m = pts.length;
      var cum = new Array(m);
      cum[0] = 0;
      for (var k = 1; k < m; k++) {
        var seg = Math.hypot(pts[k].x - pts[k - 1].x, pts[k].y - pts[k - 1].y, pts[k].z - pts[k - 1].z);
        cum[k] = cum[k - 1] + seg;
      }
      var totalLen = cum[m - 1];
      var sNorm = new Array(m);
      for (var q = 0; q < m; q++) {
        sNorm[q] = totalLen > 1e-6 ? (cum[q] / totalLen) : (m > 1 ? q / (m - 1) : 0);
      }

      // Fill optional scalar fields (zoom, focusZ) across vertices that omitted them by arc length
      if (pts[0].zoom == null) pts[0].zoom = s0.zoom;
      if (pts[0].focusZ == null) pts[0].focusZ = s0.focusZ;
      if (pts[m - 1].zoom == null) pts[m - 1].zoom = cfg.zoom1 != null ? Number(cfg.zoom1) : pts[0].zoom;
      if (pts[m - 1].focusZ == null) pts[m - 1].focusZ = cfg.focusZ1 != null ? Number(cfg.focusZ1) : pts[0].focusZ;

      function fillScalar(key, isLog) {
        var lastIdx = 0;
        for (var idx = 1; idx < m; idx++) {
          if (pts[idx][key] != null) {
            var spanS = Math.max(1e-9, sNorm[idx] - sNorm[lastIdx]);
            for (var f = lastIdx + 1; f < idx; f++) {
              var frac = (sNorm[f] - sNorm[lastIdx]) / spanS;
              pts[f][key] = isLog
                ? logZoomLerp(pts[lastIdx][key], pts[idx][key], frac)
                : lerp(pts[lastIdx][key], pts[idx][key], frac);
            }
            lastIdx = idx;
          }
        }
      }
      fillScalar('zoom', true);
      fillScalar('focusZ', false);

      var curve = sanitizeCameraCurve(cfg.curve || 'ease_in_out_quint');
      var hasRoll = pts.some(function (pt) { return Math.abs(pt.roll - s0.roll) > 1e-4; });
      return registerShot('path_follow_25d', t0, t1, curve, function (u) {
        var e = evalCurve(curve, u);
        if (m === 1) return Object.assign({}, pts[0]);
        var segIdx = 0;
        while (segIdx < m - 2 && e > sNorm[segIdx + 1]) segIdx++;
        var denom = Math.max(1e-9, sNorm[segIdx + 1] - sNorm[segIdx]);
        var lu = clamp01((e - sNorm[segIdx]) / denom);
        var a = pts[segIdx];
        var b = pts[segIdx + 1];
        return {
          x: lerp(a.x, b.x, lu),
          y: lerp(a.y, b.y, lu),
          z: lerp(a.z, b.z, lu),
          zoom: logZoomLerp(a.zoom, b.zoom, lu),
          roll: lerp(a.roll, b.roll, lu),
          focusZ: lerp(a.focusZ, b.focusZ, lu),
          aperture: lerp(a.aperture, b.aperture, lu),
        };
      }, { motivatedRoll: !!(cfg.motivatedRoll || hasRoll) });
    }

    /**
     * v8.0.0 MONOTONIC APERTURE / PORTAL DIVE (`addApertureDive`):
     * Log-zoom straight into an aperture/ring/window center with optional axial rotation & focus pull.
     */
    function addApertureDive(t0, t1, target, cfg) {
      cfg = cfg || {};
      target = target || {};
      var s0 = Object.assign({}, lastState, cfg.from || {});
      var tx = target.x != null ? Number(target.x) : (cfg.x1 != null ? Number(cfg.x1) : s0.x);
      var ty = target.y != null ? Number(target.y) : (cfg.y1 != null ? Number(cfg.y1) : s0.y);
      var z1 = cfg.z1 != null ? Number(cfg.z1) : (cfg.dz != null ? (s0.z + Number(cfg.dz)) : s0.z);
      var zoom1 = resolveZoom({ zoom: cfg.zoom1 != null ? cfg.zoom1 : cfg.zoom, shotSize: cfg.shotSize }, Math.max(s0.zoom * 2.4, 2.4));
      var f0 = cfg.focusZ0 != null ? Number(cfg.focusZ0) : s0.focusZ;
      var f1 = cfg.focusZ1 != null ? Number(cfg.focusZ1) : (cfg.focusZ != null ? Number(cfg.focusZ) : (target.z != null ? Number(target.z) : z1));
      var rot0 = cfg.rot0 != null ? Number(cfg.rot0) : (cfg.roll0 != null ? Number(cfg.roll0) : s0.roll);
      var rot1 = cfg.rot1 != null ? Number(cfg.rot1) : (cfg.roll1 != null ? Number(cfg.roll1) : rot0);
      var curve = sanitizeCameraCurve(cfg.curve || 'ease_in_out_quint');
      var ap = cfg.aperture != null ? Number(cfg.aperture) : s0.aperture;

      return registerShot('aperture_dive', t0, t1, curve, function (u) {
        var e = evalCurve(curve, u);
        var zCur = logZoomLerp(s0.zoom, zoom1, e);
        var wp = zoomCompensatedWeight(s0.zoom, zoom1, zCur, e);
        var ef = evalCurve('ease_in_out_quint', clamp01((u - 0.08) / 0.84));
        return {
          x: lerp(s0.x, tx, wp),
          y: lerp(s0.y, ty, wp),
          z: lerp(s0.z, z1, wp),
          zoom: zCur,
          roll: lerp(rot0, rot1, e),
          focusZ: lerp(f0, f1, ef),
          aperture: ap,
        };
      }, { motivatedRoll: true });
    }

    /**
     * v8.0.0 COLOR-FILL ZOOM-THROUGH (`addColorFillZoom`):
     * Exponential log-zoom into a color/proxy anchor until it fills the frame (`zoom1` default 3.2),
     * cleanly pairable with `addHiddenCutBridge` when swapping planes.
     */
    function addColorFillZoom(t0, t1, target, cfg) {
      cfg = cfg || {};
      target = target || {};
      var s0 = Object.assign({}, lastState, cfg.from || {});
      var tx = target.x != null ? Number(target.x) : (cfg.x1 != null ? Number(cfg.x1) : s0.x);
      var ty = target.y != null ? Number(target.y) : (cfg.y1 != null ? Number(cfg.y1) : s0.y);
      var z1 = cfg.z1 != null ? Number(cfg.z1) : (cfg.dz != null ? (s0.z + Number(cfg.dz)) : s0.z);
      var zoom1 = resolveZoom({ zoom: cfg.zoom1 != null ? cfg.zoom1 : cfg.zoom, shotSize: cfg.shotSize }, 3.2);
      var f1 = cfg.focusZ1 != null ? Number(cfg.focusZ1) : (cfg.focusZ != null ? Number(cfg.focusZ) : (target.z != null ? Number(target.z) : s0.focusZ));
      var roll1 = cfg.roll1 != null ? Number(cfg.roll1) : s0.roll;
      var curve = sanitizeCameraCurve(cfg.curve || 'ease_in_out_quint');
      var ap = cfg.aperture != null ? Number(cfg.aperture) : s0.aperture;

      registerShot('color_fill_zoom', t0, t1, curve, function (u) {
        var e = evalCurve(curve, u);
        var zCur = logZoomLerp(s0.zoom, zoom1, e);
        var wp = zoomCompensatedWeight(s0.zoom, zoom1, zCur, e);
        return {
          x: lerp(s0.x, tx, wp),
          y: lerp(s0.y, ty, wp),
          z: lerp(s0.z, z1, wp),
          zoom: zCur,
          roll: lerp(s0.roll, roll1, e),
          focusZ: lerp(s0.focusZ, f1, e),
          aperture: ap,
        };
      }, { motivatedRoll: isRollMotivated(cfg, s0, roll1, 0) });

      if (cfg.cutKind) {
        addHiddenCutBridge(cfg.cutTime != null ? cfg.cutTime : t1, cfg.cutKind, cfg.cutCfg || {});
      }
      return api;
    }

    /**
     * v8.0.0 HIDDEN CUT BRIDGE (`addHiddenCutBridge`):
     * Registers authorized cut timestamps (`'white_flash' | 'black_dip' | 'occlusion_wipe'`).
     */
    function addHiddenCutBridge(tCut, kind, cfg) {
      cfg = cfg || {};
      var k = kind || 'white_flash';
      var dur = cfg.dur != null ? Number(cfg.dur) : 0.14;
      cutTimes.push({
        t: Number(tCut),
        kind: String(k),
        dur: dur,
      });
      cutTimes.sort(function (a, b) { return a.t - b.t; });
      return api;
    }

    function addImpactPunch(tHit, ampPx) {
      impacts.push({ t: Number(tHit), amp: ampPx != null ? Number(ampPx) : 14 });
      return api;
    }

    function registerLayer(el, cfg) {
      cfg = cfg || {};
      var zInit = cfg.z != null ? Number(cfg.z) : Number(el.getAttribute('data-z') || 0);
      var isIP = !!(cfg.isIP || (el && el.dataset && el.dataset.stageIp === '1') || (el && el.className && String(el.className).indexOf('stage-ip-host') >= 0));
      var layer = {
        el: el,
        x: cfg.x != null ? Number(cfg.x) : width * 0.5,
        y: cfg.y != null ? Number(cfg.y) : height * 0.5,
        z: zInit,
        scale: cfg.scale != null ? Number(cfg.scale) : 1.0,
        rot: cfg.rot != null ? Number(cfg.rot) : 0.0,
        opacity: cfg.opacity != null ? Number(cfg.opacity) : 1.0,
        anchor: cfg.anchor || 'center',
        dofScale: cfg.dofScale != null ? Number(cfg.dofScale) : 1.0,
        depthDim: cfg.depthDim !== false,
        extraFilter: cfg.extraFilter || '',
        visible: cfg.visible !== false,
        isIP: isIP,
        role: cfg.role || (isIP ? 'ip' : 'layer'),
      };
      el.style.position = 'absolute';
      el.style.left = '0px';
      el.style.top = '0px';
      el.style.willChange = 'transform, filter, opacity';
      layers.push(layer);
      return layer;
    }

    function evalCameraRawAt(t) {
      if (!shots.length) return Object.assign({}, lastState);
      var active = shots[0];
      for (var i = 0; i < shots.length; i++) {
        if (t >= shots[i].t0) active = shots[i];
        else break;
      }
      var span = Math.max(1e-4, active.t1 - active.t0);
      var u = clamp01((t - active.t0) / span);
      return Object.assign({}, active.eval(u));
    }

    function evalCameraAt(t) {
      var st = evalCameraRawAt(t);
      if (breathPx > 0) {
        var zDiv = Math.max(1.0, st.zoom || 1.0);
        var amp = breathPx / zDiv;
        st.y += (Math.sin(t * 1.45) * 0.55 + Math.sin(t * 2.33) * 0.30 + Math.sin(t * 3.71) * 0.15) * amp;
        st.x += (Math.cos(t * 1.45 + 0.7) * 0.40 + Math.cos(t * 2.33 + 1.3) * 0.22 + Math.cos(t * 3.71 + 2.1) * 0.12) * amp;
      }
      for (var k = 0; k < impacts.length; k++) {
        var dt = t - impacts[k].t;
        if (dt >= 0 && dt < 0.26) {
          var dec = Math.exp(-dt * 18.0) * impacts[k].amp;
          st.y += Math.cos(dt * 85.0) * dec;
          st.x += Math.sin(dt * 72.0) * dec * 0.65;
        }
      }
      return st;
    }

    function applyHiddenCutOverlay(t) {
      if (!viewportEl || typeof viewportEl.appendChild !== 'function' || typeof document === 'undefined' || typeof document.createElement !== 'function') {
        return;
      }
      var activeCut = null;
      var activeWeight = 0;
      for (var i = 0; i < cutTimes.length; i++) {
        var c = cutTimes[i];
        if (c.kind === 'occlusion_wipe') continue;
        var half = Math.max(1e-3, c.dur * 0.5);
        var dt = Math.abs(t - c.t);
        if (dt <= half) {
          var w = Math.pow(Math.cos((dt / half) * Math.PI * 0.5), 2);
          if (w > activeWeight) {
            activeWeight = w;
            activeCut = c;
          }
        }
      }
      if (!activeCut || activeWeight <= 0.01) {
        if (cutOverlayEl) cutOverlayEl.style.opacity = '0';
        return;
      }
      if (!cutOverlayEl) {
        cutOverlayEl = document.createElement('div');
        cutOverlayEl.style.position = 'absolute';
        cutOverlayEl.style.inset = '0';
        cutOverlayEl.style.pointerEvents = 'none';
        cutOverlayEl.style.zIndex = '9999';
        viewportEl.appendChild(cutOverlayEl);
      }
      cutOverlayEl.style.background = activeCut.kind === 'black_dip' ? '#08090C' : '#FFFFFF';
      cutOverlayEl.style.opacity = clamp01(activeWeight).toFixed(3);
    }

    function applyFrame(t) {
      var cam = evalCameraAt(t);

      // Update any active physical foreground occlusion wipes
      for (var w = 0; w < occlusionWipes.length; w++) {
        var ow = occlusionWipes[w];
        if (t < ow.t0 || t > ow.t1) {
          ow.layer.visible = false;
          ow.layer.opacity = 0;
          continue;
        }
        var u = clamp01((t - ow.t0) / Math.max(1e-4, ow.t1 - ow.t0));
        var e = evalCurve(ow.curve, u);
        var offset = lerp(-ow.spanPx * 0.5 * ow.direction, ow.spanPx * 0.5 * ow.direction, e);
        ow.layer.visible = true;
        ow.layer.opacity = Math.sin(u * Math.PI) > 0.05 ? 1.0 : clamp01(Math.sin(u * Math.PI) * 18);
        ow.layer.z = (cam.z || 0) + ow.zOffset;
        ow.layer.x = cam.x + (ow.axis === 'x' ? offset : 0);
        ow.layer.y = cam.y + (ow.axis === 'y' ? offset : 0);
        var peakBlur = Math.sin(u * Math.PI) * ow.blurPx;
        ow.layer.extraFilter = peakBlur > 0.4 ? ('blur(' + peakBlur.toFixed(1) + 'px)') : '';
      }

      // Compute instantaneous camera velocity for real 2.5D shutter motion blur!
      var speedMag = 0;
      if (motionBlurEnabled && shots.length) {
        var dt = 1 / 60;
        var cPrev = evalCameraRawAt(Math.max(0, t - dt * 0.5));
        var cNext = evalCameraRawAt(t + dt * 0.5);
        var vx = (cNext.x - cPrev.x) / dt;
        var vy = (cNext.y - cPrev.y) / dt;
        var vZoom = (Math.log(Math.max(1e-4, cNext.zoom)) - Math.log(Math.max(1e-4, cPrev.zoom))) / dt * 620;
        var vz = ((cNext.z || 0) - (cPrev.z || 0)) / dt * 1.4;
        speedMag = Math.hypot(vx, vy, vZoom, vz);
      }

      var rollRad = (cam.roll || 0) * Math.PI / 180;
      var cr = Math.cos(rollRad);
      var sr = Math.sin(rollRad);

      for (var i = 0; i < layers.length; i++) {
        var L = layers[i];
        if (!L.el) continue;
        if ((auditMask.hideIP && L.isIP) || !L.visible || L.opacity <= 0.002 || (L.el.dataset && L.el.dataset.cueHidden === '1')) {
          L.el.style.opacity = '0';
          L.el.style.visibility = 'hidden';
          continue;
        }
        var zRel = L.z - (cam.z || 0);
        // If camera physically flew past this foreground plane in a Z-Corridor Dive, fade it cleanly out behind camera!
        if (zRel >= focalDepth - 110) {
          L.el.style.opacity = '0';
          L.el.style.visibility = 'hidden';
          continue;
        }
        var denom = Math.max(150, focalDepth - zRel);
        var passAlpha = denom < 290 ? clamp01((denom - 150) / 140) : 1.0;
        var pFactor = focalDepth / denom;
        var dx = (L.x - cam.x) * pFactor * cam.zoom;
        var dy = (L.y - cam.y) * pFactor * cam.zoom;
        var rx = dx * cr - dy * sr;
        var ry = dx * sr + dy * cr;
        var sx = width * 0.5 + rx;
        var sy = height * 0.5 + ry;
        var sc = L.scale * pFactor * cam.zoom;
        var totRot = (L.rot || 0) + (cam.roll || 0);

        var ancShift = L.anchor === 'bottom-center'
          ? 'translate(-50%, -100%)'
          : (L.anchor === 'top-left' ? '' : 'translate(-50%, -50%)');

        L.el.style.visibility = 'visible';
        L.el.style.zIndex = String(Math.round(1000 + zRel));
        L.el.style.transformOrigin = L.anchor === 'bottom-center' ? 'center bottom' : (L.anchor === 'top-left' ? 'top left' : 'center center');
        L.el.style.transform =
          'translate3d(' + sx.toFixed(2) + 'px, ' + sy.toFixed(2) + 'px, 0) ' +
          ancShift + ' ' +
          'scale(' + sc.toFixed(4) + ') rotate(' + totRot.toFixed(2) + 'deg)';

        // Optical DOF blur + parallax-scaled velocity shutter motion blur!
        var zDist = Math.abs(L.z - cam.focusZ);
        var dofBlur = Math.min(maxBlurPx, Math.max(0, (zDist - dofDeadzone) * cam.aperture * L.dofScale));
        var mbBlur = speedMag > 260
          ? Math.min(maxMotionBlurPx, (speedMag - 260) * motionBlurGain * pFactor)
          : 0;
        var totalBlur = Math.hypot(dofBlur, mbBlur);

        var filters = [];
        if (totalBlur > 0.25) filters.push('blur(' + totalBlur.toFixed(2) + 'px)');
        if (L.depthDim && zDist > dofDeadzone + 60 && L.z < cam.focusZ) {
          var dimK = clamp01((zDist - dofDeadzone - 60) / 360);
          filters.push('brightness(' + (1 - 0.18 * dimK).toFixed(3) + ')');
        }
        if (L.extraFilter) filters.push(L.extraFilter);
        L.el.style.filter = filters.length ? filters.join(' ') : 'none';
        L.el.style.opacity = String(clamp01(L.opacity * passAlpha));
      }

      applyHiddenCutOverlay(t);
      cam.speedMag = speedMag;
      return cam;
    }

    function setAuditMask(cfg) {
      cfg = cfg || {};
      if (cfg.hideIP != null) auditMask.hideIP = !!cfg.hideIP;
      return api;
    }

    function countSegmentReversals(evalRangeFn, tA, tB, steps) {
      var dirs = { x: 0, y: 0, z: 0, lz: 0 };
      var revs = 0;
      var init = evalRangeFn(tA);
      var ext = {
        x: init.x,
        y: init.y,
        z: init.z || 0,
        lz: Math.log(Math.max(1e-4, init.zoom)),
      };
      var eps = { x: 0.25, y: 0.25, z: 0.25, lz: 0.0005 };
      for (var k = 1; k <= steps; k++) {
        var tk = lerp(tA, tB, k / steps);
        var cur = evalRangeFn(tk);
        var vals = {
          x: cur.x,
          y: cur.y,
          z: cur.z || 0,
          lz: Math.log(Math.max(1e-4, cur.zoom)),
        };
        for (var axis in vals) {
          var v = vals[axis];
          var th = eps[axis];
          if (dirs[axis] === 0) {
            if (v - ext[axis] > th) { dirs[axis] = 1; ext[axis] = v; }
            else if (ext[axis] - v > th) { dirs[axis] = -1; ext[axis] = v; }
          } else if (dirs[axis] === 1) {
            if (v > ext[axis]) ext[axis] = v;
            else if (ext[axis] - v > th) { revs++; dirs[axis] = -1; ext[axis] = v; }
          } else {
            if (v < ext[axis]) ext[axis] = v;
            else if (v - ext[axis] > th) { revs++; dirs[axis] = 1; ext[axis] = v; }
          }
        }
      }
      return revs;
    }

    /**
     * Exact pre-render telemetry used by `scripts/audit_stage_25d.py` & v8.0.0 Drunk-Camera QA.
     */
    function getTelemetry(tStart, tEnd, stepS) {
      var sorted = shots.slice();
      var s0 = tStart != null ? Number(tStart) : (sorted.length ? sorted[0].t0 : 0);
      var s1 = tEnd != null ? Number(tEnd) : (sorted.length ? sorted[sorted.length - 1].t1 : 1);
      var dt = stepS || 0.1;
      var minZoom = Infinity, maxZoom = -Infinity;
      var minFocusZ = Infinity, maxFocusZ = -Infinity;
      var minZ = Infinity, maxZ = -Infinity;
      var minX = Infinity, maxX = -Infinity;
      var minY = Infinity, maxY = -Infinity;
      var maxUnmotivatedRollDeg = 0.0;

      for (var t = s0; t <= s1 + 1e-4; t += dt) {
        var tc = Math.min(s1, t);
        var c = evalCameraRawAt(tc);
        if (c.zoom < minZoom) minZoom = c.zoom;
        if (c.zoom > maxZoom) maxZoom = c.zoom;
        if (c.focusZ < minFocusZ) minFocusZ = c.focusZ;
        if (c.focusZ > maxFocusZ) maxFocusZ = c.focusZ;
        var cz = c.z || 0;
        if (cz < minZ) minZ = cz;
        if (cz > maxZ) maxZ = cz;
        if (c.x < minX) minX = c.x;
        if (c.x > maxX) maxX = c.x;
        if (c.y < minY) minY = c.y;
        if (c.y > maxY) maxY = c.y;

        if (sorted.length) {
          var act = sorted[0];
          for (var si = 0; si < sorted.length; si++) {
            if (tc >= sorted[si].t0) act = sorted[si];
            else break;
          }
          if (!act.motivatedRoll && act.kind !== 'aperture_dive') {
            var absR = Math.abs(c.roll || 0);
            if (absR > maxUnmotivatedRollDeg) maxUnmotivatedRollDeg = absR;
          }
        }
      }

      // Measure travel moves, horizontal-only conveyor ratio, and intra-leg drunk reversals
      var travelMoves = 0;
      var horizontalOnlyMoves = 0;
      var drunkReversalCount = 0;
      var shotKinds = {};

      for (var i = 0; i < sorted.length; i++) {
        var sh = sorted[i];
        shotKinds[sh.kind] = (shotKinds[sh.kind] || 0) + 1;
        if (sh.legs && sh.legs.length) {
          for (var li = 0; li < sh.legs.length; li++) {
            var leg = sh.legs[li];
            var ldx = Math.abs(leg.x1 - leg.x0);
            var ldy = Math.abs(leg.y1 - leg.y0);
            var ldz = Math.abs((leg.z1 || 0) - (leg.z0 || 0));
            var ldZoom = Math.abs(leg.zoom1 - leg.zoom0);
            if (ldx > 280 || ldy > 220 || ldz > 100 || ldZoom > 0.25) {
              travelMoves++;
              if (ldx > 280 && ldy < 95 && ldz < 80 && ldZoom < 0.22) horizontalOnlyMoves++;
            }
            drunkReversalCount += countSegmentReversals(evalCameraAt, leg.t0, leg.t1, 16);
          }
        } else {
          var a = sh.eval(0);
          var b = sh.eval(1);
          var dx = Math.abs(b.x - a.x);
          var dy = Math.abs(b.y - a.y);
          var dz = Math.abs((b.z || 0) - (a.z || 0));
          var dZoom = Math.abs(b.zoom - a.zoom);
          if (dx > 280 || dy > 220 || dz > 100 || dZoom > 0.25) {
            travelMoves++;
            if (dx > 280 && dy < 95 && dz < 80 && dZoom < 0.22) {
              horizontalOnlyMoves++;
            }
          }
          drunkReversalCount += countSegmentReversals(evalCameraAt, sh.t0, sh.t1, 20);
        }
      }

      // Check breath-induced reversals if timeline has no shots yet
      if (!sorted.length && breathPx > 0) {
        drunkReversalCount += countSegmentReversals(evalCameraAt, s0, s1, Math.max(10, Math.round((s1 - s0) / 0.1)));
      }

      // Also detect unpaused cross-shot ping-pong reversals (excluding cutTimes boundaries & path_follow curves)
      var pingStep = 0.05;
      var tSamples = [];
      for (var ts = s0; ts <= s1 + 1e-6; ts += pingStep) {
        var tClamp = Math.min(s1, ts);
        var actShot = null;
        for (var ak = 0; ak < sorted.length; ak++) {
          if (tClamp >= sorted[ak].t0) actShot = sorted[ak];
          else break;
        }
        tSamples.push({ t: tClamp, raw: evalCameraRawAt(tClamp), kind: actShot ? actShot.kind : '' });
      }
      function countPingPongAxis(axisKey, minLegPx, maxGapHoldS) {
        var legsAx = [];
        var curDir = 0, acc = 0, legStartT = tSamples[0].t, lastMoveT = tSamples[0].t, legKind = tSamples[0].kind;
        for (var idx = 1; idx < tSamples.length; idx++) {
          var dv = (tSamples[idx].raw[axisKey] || 0) - (tSamples[idx - 1].raw[axisKey] || 0);
          if (Math.abs(dv) < 0.8) continue;
          var d = dv > 0 ? 1 : -1;
          if (d === curDir) {
            acc += dv;
            lastMoveT = tSamples[idx].t;
          } else {
            if (curDir !== 0 && Math.abs(acc) >= minLegPx) {
              legsAx.push({ dir: curDir, disp: acc, t0: legStartT, t1: lastMoveT, kind: legKind });
            }
            curDir = d;
            acc = dv;
            legStartT = tSamples[idx - 1].t;
            lastMoveT = tSamples[idx].t;
            legKind = tSamples[idx].kind;
          }
        }
        if (curDir !== 0 && Math.abs(acc) >= minLegPx) {
          legsAx.push({ dir: curDir, disp: acc, t0: legStartT, t1: lastMoveT, kind: legKind });
        }
        var rev = 0;
        for (var li = 1; li < legsAx.length; li++) {
          var prevL = legsAx[li - 1], curL = legsAx[li];
          if (prevL.dir === curL.dir) continue;
          if (prevL.kind === 'path_follow_25d' && curL.kind === 'path_follow_25d') continue;
          var bridged = false;
          for (var ci = 0; ci < cutTimes.length; ci++) {
            if (cutTimes[ci].t >= prevL.t1 - 0.15 && cutTimes[ci].t <= curL.t0 + 0.15) {
              bridged = true;
              break;
            }
          }
          if (bridged) continue;
          var pauseS = curL.t0 - prevL.t1;
          if (pauseS < maxGapHoldS && Math.abs(curL.disp) >= minLegPx && Math.abs(prevL.disp) >= minLegPx) {
            rev++;
          }
        }
        return rev;
      }
      if (tSamples.length >= 6) {
        drunkReversalCount += countPingPongAxis('x', 24.0, 0.45) + countPingPongAxis('y', 24.0, 0.45);
      }

      // Check shot-boundary teleports (excluding boundaries covered by addHiddenCutBridge)
      var teleportCount = 0;
      for (var bi = 0; bi < sorted.length - 1; bi++) {
        var sA = sorted[bi];
        var sB = sorted[bi + 1];
        var stA = sA.eval(1.0);
        var stB = sB.eval(0.0);
        var jdx = Math.abs(stB.x - stA.x);
        var jdy = Math.abs(stB.y - stA.y);
        var jdz = Math.abs((stB.z || 0) - (stA.z || 0));
        var jZoomRatio = Math.max(
          stB.zoom / Math.max(1e-4, stA.zoom),
          stA.zoom / Math.max(1e-4, stB.zoom)
        );
        if (jdx > 8.0 || jdy > 8.0 || jdz > 8.0 || jZoomRatio > 1.05) {
          var hasCut = false;
          for (var ci = 0; ci < cutTimes.length; ci++) {
            var cut = cutTimes[ci];
            if (Math.abs(cut.t - sB.t0) <= Math.max(0.15, cut.dur)) {
              hasCut = true;
              break;
            }
          }
          if (!hasCut) teleportCount++;
        }
      }

      // Measure lockedHoldRatio (exact zero-velocity hold fraction over [s0, s1])
      var holdStep = 0.05;
      var totalHoldSpan = 0;
      var totalSpan = Math.max(1e-4, s1 - s0);
      var prevH = evalCameraAt(s0);
      for (var th = s0 + holdStep; th <= s1 + 1e-6; th += holdStep) {
        var tCur = Math.min(s1, th);
        var dtH = tCur - (th - holdStep);
        var curH = evalCameraAt(tCur);
        var hdx = Math.abs(curH.x - prevH.x);
        var hdy = Math.abs(curH.y - prevH.y);
        var hdz = Math.abs((curH.z || 0) - (prevH.z || 0));
        var hdlnZ = Math.abs(Math.log(Math.max(1e-4, curH.zoom)) - Math.log(Math.max(1e-4, prevH.zoom)));
        var hdRoll = Math.abs((curH.roll || 0) - (prevH.roll || 0));
        if (hdx < 0.15 && hdy < 0.15 && hdz < 0.15 && hdlnZ < 0.001 && hdRoll < 0.01) {
          totalHoldSpan += dtH;
        }
        prevH = curH;
      }
      var lockedHoldRatio = Number(clamp01(totalHoldSpan / totalSpan).toFixed(3));

      // v8.1.0 Measure sluggish elevator creeps (moves lasting > 1.8s with slow velocity and flat peak/mean < 1.6)
      var sluggishLegs = [];
      for (var si = 0; si < sorted.length; si++) {
        var sh = sorted[si];
        var checkLegs = [];
        if (sh.legs && sh.legs.length) {
          for (var li2 = 0; li2 < sh.legs.length; li2++) {
            var lg = sh.legs[li2];
            if (lg.kind === 'move' && !lg.allowSlowReveal) checkLegs.push(lg);
          }
        } else if (sh.kind !== 'path_follow_25d') {
          var a0 = sh.eval(0.0), a1 = sh.eval(1.0);
          checkLegs.push({
            t0: sh.t0, t1: sh.t1, kind: 'move', allowSlowReveal: false,
            x0: a0.x, y0: a0.y, z0: a0.z || 0, zoom0: a0.zoom || 1,
            x1: a1.x, y1: a1.y, z1: a1.z || 0, zoom1: a1.zoom || 1,
          });
        }
        for (var cl = 0; cl < checkLegs.length; cl++) {
          var leg = checkLegs[cl];
          var durL = leg.t1 - leg.t0;
          if (durL <= 1.85) continue;
          var distXY = Math.hypot(leg.x1 - leg.x0, leg.y1 - leg.y0);
          var distZ = Math.abs((leg.z1 || 0) - (leg.z0 || 0));
          var zRatio = Math.max(leg.zoom1 / Math.max(1e-4, leg.zoom0), leg.zoom0 / Math.max(1e-4, leg.zoom1));
          // Pure lock hold? Not a creep!
          if (distXY < 8.0 && distZ < 8.0 && zRatio < 1.02) continue;
          var meanPxS = Math.hypot(distXY, distZ) / durL;
          if (meanPxS >= 180.0 || zRatio >= 1.28) continue;
          // Sample peak/mean velocity ratio across this leg
          var nStep = Math.max(12, Math.round(durL * 20));
          var dtS = durL / nStep;
          var prevS = evalCameraAt(leg.t0);
          var peakV = 0, sumV = 0;
          for (var stI = 1; stI <= nStep; stI++) {
            var curS = evalCameraAt(leg.t0 + stI * dtS);
            var vXY = Math.hypot(curS.x - prevS.x, curS.y - prevS.y, (curS.z || 0) - (prevS.z || 0)) / dtS;
            var vZoom = Math.abs(Math.log(Math.max(1e-4, curS.zoom) / Math.max(1e-4, prevS.zoom))) * 900.0 / dtS;
            var vTot = Math.max(vXY, vZoom);
            if (vTot > peakV) peakV = vTot;
            sumV += vTot;
            prevS = curS;
          }
          var avgV = sumV / nStep;
          var pmRatio = peakV / Math.max(1e-4, avgV);
          if (pmRatio < 1.65 || peakV < 240.0) {
            sluggishLegs.push({
              t0: Number(leg.t0.toFixed(2)),
              t1: Number(leg.t1.toFixed(2)),
              dur: Number(durL.toFixed(2)),
              meanPxPerSec: Number(meanPxS.toFixed(1)),
              peakPxPerSec: Number(peakV.toFixed(1)),
              peakMeanRatio: Number(pmRatio.toFixed(2)),
            });
          }
        }
      }

      var minLayerZ = Infinity, maxLayerZ = -Infinity;
      for (var j = 0; j < layers.length; j++) {
        if (layers[j].z < minLayerZ) minLayerZ = layers[j].z;
        if (layers[j].z > maxLayerZ) maxLayerZ = layers[j].z;
      }
      if (!layers.length) { minLayerZ = 0; maxLayerZ = 0; }

      return {
        tStart: s0,
        tEnd: s1,
        shotCount: sorted.length,
        shotKinds: Object.keys(shotKinds),
        minZoom: Number((isFinite(minZoom) ? minZoom : 1).toFixed(3)),
        maxZoom: Number((isFinite(maxZoom) ? maxZoom : 1).toFixed(3)),
        zoomRange: Number((isFinite(maxZoom - minZoom) ? (maxZoom - minZoom) : 0).toFixed(3)),
        minFocusZ: Number((isFinite(minFocusZ) ? minFocusZ : 0).toFixed(1)),
        maxFocusZ: Number((isFinite(maxFocusZ) ? maxFocusZ : 0).toFixed(1)),
        focusZRange: Number((isFinite(maxFocusZ - minFocusZ) ? (maxFocusZ - minFocusZ) : 0).toFixed(1)),
        zTravelRange: Number((isFinite(maxZ - minZ) ? (maxZ - minZ) : 0).toFixed(1)),
        xRange: Number((isFinite(maxX - minX) ? (maxX - minX) : 0).toFixed(1)),
        yRange: Number((isFinite(maxY - minY) ? (maxY - minY) : 0).toFixed(1)),
        zLayerSpan: Number((maxLayerZ - minLayerZ).toFixed(1)),
        travelMoves: travelMoves,
        horizontalOnlyMoves: horizontalOnlyMoves,
        horizontalOnlyRatio: travelMoves > 0 ? Number((horizontalOnlyMoves / travelMoves).toFixed(3)) : 0,
        occlusionWipeCount: occlusionWipes.length,
        layerCount: layers.length,
        drunkReversalCount: drunkReversalCount,
        maxUnmotivatedRollDeg: Number(maxUnmotivatedRollDeg.toFixed(3)),
        teleportCount: teleportCount,
        lockedHoldRatio: lockedHoldRatio,
        breathPx: Number(breathPx.toFixed(3)),
        sluggishCreepCount: sluggishLegs.length,
        sluggishLegs: sluggishLegs,
        cutTimes: cutTimes.slice(),
      };
    }

    var api = {
      shots: shots,
      layers: layers,
      occlusionWipes: occlusionWipes,
      cutTimes: cutTimes,
      addStationHop: addStationHop,
      addFocusZoom: addFocusZoom,
      addShotSizePunch: addShotSizePunch,
      addZCorridorDive: addZCorridorDive,
      addCraneVertical: addCraneVertical,
      addDiagonalArc: addDiagonalArc,
      addOcclusionWipe: addOcclusionWipe,
      addRackFocus: addRackFocus,
      addRackFocusBeat: addRackFocusBeat,
      addParallaxGlide: addParallaxGlide,
      addZoomThrough: addZoomThrough,
      addContinuousFlight: addContinuousFlight,
      addSnapTransit: addSnapTransit,
      addPathFollow: addPathFollow,
      addApertureDive: addApertureDive,
      addColorFillZoom: addColorFillZoom,
      addHiddenCutBridge: addHiddenCutBridge,
      addImpactPunch: addImpactPunch,
      registerLayer: registerLayer,
      evalCameraAt: evalCameraAt,
      applyFrame: applyFrame,
      setAuditMask: setAuditMask,
      getTelemetry: getTelemetry,
    };

    root.__CINEMA_CAM__ = api;
    root.__CINEMA_CAMS__ = root.__CINEMA_CAMS__ || [];
    root.__CINEMA_CAMS__.push(api);
    return api;
  }

  root.CinemaCamera25D = {
    SHOT_SIZES: SHOT_SIZES,
    SPEED_CURVES: SPEED_CURVES,
    cubicBezier: cubicBezier,
    anticipationEase: anticipationEase,
    followThroughOffset: followThroughOffset,
    evalCurve: evalCurve,
    sanitizeCameraCurve: sanitizeCameraCurve,
    logZoomLerp: logZoomLerp,
    zoomCompensatedWeight: zoomCompensatedWeight,
    fritschCarlsonTangents: fritschCarlsonTangents,
    evalPchip: evalPchip,
    create: create,
  };
})(typeof window !== 'undefined' ? window : globalThis);
