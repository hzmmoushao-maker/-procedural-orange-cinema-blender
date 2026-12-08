/**
 * 2.5D Film Virtual Camera, Z-Corridor Fly-Through, Physical Occlusion Wipe, Shot-Size Framing,
 * Velocity Motion Blur, Z-Depth Optical DOF & Audit Telemetry Engine (v7.0.0)
 *
 * Zero external dependencies — 100% deterministic under headless Chrome frame-stepping!
 *
 * SOLVES "FLAT 1D HORIZONTAL CONVEYOR SLIDES & DEAD STAGES" AT THE ENGINE ROOT:
 *   1. TRUE 3D Z-CORRIDOR FLY-THROUGH (`addZCorridorDive`):
 *        Flies camera forward along +Z past foreground planes (which gracefully pass behind the lens!)
 *        while racking optical focus onto deeper worlds — killing flat X-only PPT sliding!
 *   2. PHYSICAL FOREGROUND OCCLUSION WIPE (`addOcclusionWipe`):
 *        Sweeps an oversized blurred foreground prop/word (`z = +320`) across the lens to transition
 *        between spatial planes without hard cuts!
 *   3. TRUE SHOT-SIZE CONTRAST (`SHOT_SIZES` + `addShotSizePunch` + `addFocusZoom`):
 *        WIDE (0.80x) <-> MEDIUM (1.00x) <-> MEDIUM_CLOSE (1.30x) <-> CLOSEUP (1.65x) <-> EXTREME_CLOSE (2.00x).
 *   4. NON-CONVEYOR MULTI-AXIS CHOREOGRAPHY (`addCraneVertical`, `addDiagonalArc`, `addRackFocusBeat`):
 *        Vertical jib rises/drops, curved diagonal arcs, and real |ΔfocusZ| >= 120 optical rack focuses!
 *   5. BUILT-IN PRE-RENDER AUDIT TELEMETRY (`getTelemetry`, `setAuditMask`):
 *        Exposes exact zoom/focusZ/Z-travel/horizontal-ratio diagnostics AND IP-free stage masking
 *        directly to `scripts/audit_stage_25d.py`!
 */
(function (root) {
  'use strict';

  function clamp01(x) { return x <= 0 ? 0 : x >= 1 ? 1 : x; }
  function lerp(a, b, t) { return a + (b - a) * t; }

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

  // Disney Principle #2 (Anticipation) + #5 (Follow-Through / Overshoot) curve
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
  };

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
    var breathPx = opts.breathPx != null ? opts.breathPx : 2.6;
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
    var auditMask = { hideIP: false };
    var lastState = {
      x: opts.startX != null ? opts.startX : width * 0.5,
      y: opts.startY != null ? opts.startY : height * 0.5,
      z: opts.startZ != null ? opts.startZ : 0,
      zoom: resolveZoom({ zoom: opts.startZoom, shotSize: opts.startShotSize }, 1.0),
      roll: opts.startRoll != null ? opts.startRoll : 0.0,
      focusZ: opts.startFocusZ != null ? opts.startFocusZ : 0.0,
      aperture: defaultAperture,
    };

    function registerShot(kind, t0, t1, curve, evalFn) {
      shots.push({ kind: kind, t0: Number(t0), t1: Number(t1), curve: curve, eval: evalFn });
      lastState = evalFn(1.0);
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
      var bankDeg = cfg.bankDeg != null ? cfg.bankDeg : -3.2;
      var rollEnd = cfg.rollEnd != null ? cfg.rollEnd : 0.0;
      var arcX = cfg.arcX != null ? cfg.arcX : (s0.x + tx) * 0.5;
      var arcY = cfg.arcY != null ? cfg.arcY : (s0.y + ty) * 0.5 - 38;
      var moveCurve = cfg.moveCurve || 'snappy_station_whip';
      var holdCurve = cfg.holdCurve || 'comma_push';

      registerShot('station_hop_move', tMove0, tMove1, moveCurve, function (u) {
        var e = evalCurve(moveCurve, u);
        var pt = quadBezier2D(s0, { x: arcX, y: arcY }, { x: tx, y: ty }, e);
        return {
          x: pt.x, y: pt.y, z: lerp(s0.z, tz, e),
          zoom: lerp(s0.zoom, tZoom, e),
          roll: lerp(s0.roll, rollEnd, e) + bankDeg * Math.sin(e * Math.PI),
          focusZ: lerp(s0.focusZ, tFocus, e),
          aperture: lerp(s0.aperture, tAp, e),
        };
      });

      if (tHoldEnd > tMove1 + 0.02) {
        var dx = cfg.driftX != null ? cfg.driftX : 18;
        var dy = cfg.driftY != null ? cfg.driftY : 0;
        var dZoom = cfg.driftZoom != null ? cfg.driftZoom : 0.06;
        var holdFocusEnd = cfg.focusZEnd != null ? cfg.focusZEnd : tFocus;
        registerShot('station_hop_hold', tMove1, tHoldEnd, holdCurve, function (u) {
          var e = evalCurve(holdCurve, u);
          var ef = evalCurve('ease_in_out_cinema', clamp01((u - 0.08) / 0.80));
          return {
            x: tx + dx * e, y: ty + dy * e, z: tz,
            zoom: tZoom + dZoom * e,
            roll: rollEnd,
            focusZ: lerp(tFocus, holdFocusEnd, ef),
            aperture: tAp,
          };
        });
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
      var curve = cfg.curve || 'comma_push';
      var bankDeg = cfg.bankDeg != null ? cfg.bankDeg : -1.8;
      var rollEnd = cfg.rollEnd != null ? cfg.rollEnd : 0.0;

      registerShot('focus_zoom_25d', t0, t1, curve, function (u) {
        var e = evalCurve(curve, u);
        return {
          x: lerp(s0.x, tx, e),
          y: lerp(s0.y, ty, e),
          z: s0.z,
          zoom: lerp(s0.zoom, targetZoom, e),
          roll: lerp(s0.roll, rollEnd, e) + bankDeg * Math.sin(e * Math.PI),
          focusZ: lerp(s0.focusZ, focusEnd, e),
          aperture: cfg.aperture != null ? cfg.aperture : s0.aperture,
        };
      });

      if (cfg.holdUntil != null && Number(cfg.holdUntil) > t1 + 0.02) {
        var dZoom = cfg.driftZoom != null ? cfg.driftZoom : 0.07;
        var dx = cfg.driftX != null ? cfg.driftX : 14;
        var dy = cfg.driftY != null ? cfg.driftY : -8;
        registerShot('focus_zoom_hold', t1, Number(cfg.holdUntil), 'weighted_steadicam', function (u) {
          var e = evalCurve('weighted_steadicam', u);
          return {
            x: tx + dx * e,
            y: ty + dy * e,
            z: s0.z,
            zoom: targetZoom + dZoom * e,
            roll: rollEnd,
            focusZ: focusEnd,
            aperture: cfg.aperture != null ? cfg.aperture : s0.aperture,
          };
        });
      }
      return api;
    }

    /**
     * NEW v7.0.0 — SHOT-SIZE PUNCH (`addShotSizePunch`):
     * Enforces REAL cinema shot-size drama (WIDE 0.80x <-> MEDIUM_CLOSE 1.30x <-> CLOSEUP 1.65x <-> EXTREME_CLOSE 2.02x)
     * with optional anticipation pullback & living hold drift!
     */
    function addShotSizePunch(t0, t1, target, cfg) {
      cfg = cfg || {};
      var desired = Object.assign({ shotSize: 'CLOSEUP', curve: 'anticipation_burst', bankDeg: -2.4 }, cfg);
      return addFocusZoom(t0, t1, target, desired);
    }

    /**
     * NEW v7.0.0 — TRUE Z-CORRIDOR FLY-THROUGH (`addZCorridorDive`):
     * Moves the virtual camera forward/backward through 3D Z-space (`z0 -> z1`, default `dz = -320` diving
     * deeper toward negative-Z stations while foreground planes rush past & exit behind the camera!)
     * and smoothly racks optical focus (`focusZ0 -> focusZ1`) onto the arriving world!
     */
    function addZCorridorDive(t0, t1, cfg) {
      cfg = cfg || {};
      var s0 = Object.assign({}, lastState, cfg.from || {});
      var x1 = cfg.x1 != null ? Number(cfg.x1) : s0.x;
      var y1 = cfg.y1 != null ? Number(cfg.y1) : s0.y;
      var z1 = cfg.z1 != null ? Number(cfg.z1) : (s0.z + (cfg.dz != null ? Number(cfg.dz) : -320));
      var zoom1 = resolveZoom({ zoom: cfg.zoom1, shotSize: cfg.shotSize }, s0.zoom);
      var f1 = cfg.focusZ1 != null ? Number(cfg.focusZ1) : (cfg.focusZ != null ? Number(cfg.focusZ) : z1);
      var bankDeg = cfg.bankDeg != null ? cfg.bankDeg : -3.4;
      var rollEnd = cfg.roll1 != null ? cfg.roll1 : 0.0;
      var curve = cfg.curve || 'dramatic_s_surge';
      var arcX = cfg.arcX != null ? cfg.arcX : (s0.x + x1) * 0.5 + (cfg.bowX != null ? cfg.bowX : 55);
      var arcY = cfg.arcY != null ? cfg.arcY : (s0.y + y1) * 0.5 + (cfg.bowY != null ? cfg.bowY : -40);
      return registerShot('z_corridor_dive', t0, t1, curve, function (u) {
        var e = evalCurve(curve, u);
        var pt = quadBezier2D(s0, { x: arcX, y: arcY }, { x: x1, y: y1 }, e);
        var ef = evalCurve('ease_in_out_cinema', clamp01((u - 0.12) / 0.80));
        return {
          x: pt.x,
          y: pt.y,
          z: lerp(s0.z, z1, e),
          zoom: lerp(s0.zoom, zoom1, e),
          roll: lerp(s0.roll, rollEnd, e) + bankDeg * Math.sin(e * Math.PI),
          focusZ: lerp(s0.focusZ, f1, ef),
          aperture: cfg.aperture != null ? cfg.aperture : s0.aperture,
        };
      });
    }

    /**
     * NEW v7.0.0 — VERTICAL CRANE JIB (`addCraneVertical`):
     * True vertical camera sweep (`|Δy| >= 500px`) with subtle curved arc & crane banking — breaking 1D X-pans!
     */
    function addCraneVertical(t0, t1, cfg) {
      cfg = cfg || {};
      var s0 = Object.assign({}, lastState, cfg.from || {});
      var y1 = cfg.y1 != null ? Number(cfg.y1) : (s0.y + (cfg.dy != null ? Number(cfg.dy) : -760));
      var x1 = cfg.x1 != null ? Number(cfg.x1) : s0.x;
      var zoom1 = resolveZoom({ zoom: cfg.zoom1, shotSize: cfg.shotSize }, s0.zoom);
      var f1 = cfg.focusZ1 != null ? Number(cfg.focusZ1) : (cfg.focusZ != null ? Number(cfg.focusZ) : s0.focusZ);
      var bankDeg = cfg.bankDeg != null ? cfg.bankDeg : -2.2;
      var curve = cfg.curve || 'dramatic_s_surge';
      var arcX = (s0.x + x1) * 0.5 + (cfg.bowX != null ? cfg.bowX : 70);
      var arcY = (s0.y + y1) * 0.5;
      return registerShot('crane_vertical_25d', t0, t1, curve, function (u) {
        var e = evalCurve(curve, u);
        var pt = quadBezier2D(s0, { x: arcX, y: arcY }, { x: x1, y: y1 }, e);
        return {
          x: pt.x, y: pt.y, z: lerp(s0.z, cfg.z1 != null ? Number(cfg.z1) : s0.z, e),
          zoom: lerp(s0.zoom, zoom1, e),
          roll: lerp(s0.roll, cfg.roll1 != null ? cfg.roll1 : 0.0, e) + bankDeg * Math.sin(e * Math.PI),
          focusZ: lerp(s0.focusZ, f1, e),
          aperture: cfg.aperture != null ? cfg.aperture : s0.aperture,
        };
      });
    }

    /**
     * NEW v7.0.0 — DIAGONAL CINEMA ARC (`addDiagonalArc`):
     * Simultaneous X + Y + Zoom + FocusZ curved swoop with physical crane roll!
     */
    function addDiagonalArc(t0, t1, cfg) {
      cfg = cfg || {};
      var s0 = Object.assign({}, lastState, cfg.from || {});
      var x1 = cfg.x1 != null ? Number(cfg.x1) : (s0.x + (cfg.dx != null ? Number(cfg.dx) : 640));
      var y1 = cfg.y1 != null ? Number(cfg.y1) : (s0.y + (cfg.dy != null ? Number(cfg.dy) : -460));
      var z1 = cfg.z1 != null ? Number(cfg.z1) : s0.z;
      var zoom1 = resolveZoom({ zoom: cfg.zoom1, shotSize: cfg.shotSize }, s0.zoom * 1.25);
      var f1 = cfg.focusZ1 != null ? Number(cfg.focusZ1) : (cfg.focusZ != null ? Number(cfg.focusZ) : s0.focusZ);
      var bankDeg = cfg.bankDeg != null ? cfg.bankDeg : -3.8;
      var curve = cfg.curve || 'snappy_station_whip';
      var arcX = cfg.arcX != null ? cfg.arcX : (s0.x + x1) * 0.5;
      var arcY = cfg.arcY != null ? cfg.arcY : (s0.y + y1) * 0.5 - 120;
      return registerShot('diagonal_arc_25d', t0, t1, curve, function (u) {
        var e = evalCurve(curve, u);
        var pt = quadBezier2D(s0, { x: arcX, y: arcY }, { x: x1, y: y1 }, e);
        return {
          x: pt.x, y: pt.y, z: lerp(s0.z, z1, e),
          zoom: lerp(s0.zoom, zoom1, e),
          roll: lerp(s0.roll, cfg.roll1 != null ? cfg.roll1 : 0.0, e) + bankDeg * Math.sin(e * Math.PI),
          focusZ: lerp(s0.focusZ, f1, e),
          aperture: cfg.aperture != null ? cfg.aperture : s0.aperture,
        };
      });
    }

    /**
     * NEW v7.0.0 — PHYSICAL FOREGROUND OCCLUSION PASS-THROUGH WIPE (`addOcclusionWipe`):
     * Sweeps an oversized foreground element (prop silhouette, dark architectural pillar, giant word)
     * across the lens (`z = +320`) with heavy shutter motion blur so the camera physically wipes
     * behind foreground geometry into the next spatial plane!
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
        curve: cfg.curve || 'snappy_station_whip',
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
      var curve = cfg.curve || 'ease_in_out_cinema';
      return registerShot('rack_focus_25d', t0, t1, curve, function (u) {
        var e = evalCurve(curve, u);
        var ef = evalCurve('ease_in_out_cinema', clamp01((u - 0.10) / 0.78));
        return {
          x: lerp(s0.x, x1, e), y: lerp(s0.y, y1, e), z: s0.z,
          zoom: lerp(s0.zoom, zoom1, e),
          roll: lerp(s0.roll, cfg.roll1 != null ? cfg.roll1 : 0, e),
          focusZ: lerp(f0, f1, ef),
          aperture: ap,
        };
      });
    }

    // Alias emphasizing v7.0.0 optical focus shift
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
      var bankDeg = cfg.bankDeg != null ? cfg.bankDeg : -2.0;
      var curve = cfg.curve || 'weighted_steadicam';
      return registerShot('parallax_glide_25d', t0, t1, curve, function (u) {
        var e = evalCurve(curve, u);
        return {
          x: lerp(s0.x, x1, e), y: lerp(s0.y, y1, e),
          z: lerp(s0.z, cfg.z1 != null ? cfg.z1 : s0.z, e),
          zoom: lerp(s0.zoom, zoom1, e),
          roll: lerp(s0.roll, cfg.roll1 != null ? cfg.roll1 : 0, e) + bankDeg * Math.sin(e * Math.PI),
          focusZ: lerp(s0.focusZ, f1, e),
          aperture: ap,
        };
      });
    }

    function addZoomThrough(t0, t1, cfg) {
      cfg = cfg || {};
      var s0 = Object.assign({}, lastState, cfg.from || {});
      var x1 = cfg.x1 != null ? cfg.x1 : s0.x;
      var y1 = cfg.y1 != null ? cfg.y1 : s0.y;
      var z1 = cfg.z1 != null ? cfg.z1 : s0.z + 240;
      var zoom1 = resolveZoom({ zoom: cfg.zoom1, shotSize: cfg.shotSize }, s0.zoom * 1.85);
      var f1 = cfg.focusZ1 != null ? cfg.focusZ1 : -120;
      var curve = cfg.curve || 'slow_in_fast_out';
      return registerShot('zoom_through_25d', t0, t1, curve, function (u) {
        var e = evalCurve(curve, u);
        return {
          x: lerp(s0.x, x1, e), y: lerp(s0.y, y1, e),
          z: lerp(s0.z, z1, e),
          zoom: lerp(s0.zoom, zoom1, e),
          roll: lerp(s0.roll, cfg.roll1 != null ? cfg.roll1 : 0, e),
          focusZ: lerp(s0.focusZ, f1, e),
          aperture: cfg.aperture != null ? cfg.aperture : defaultAperture,
        };
      });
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
      shots.sort(function (a, b) { return a.t0 - b.t0; });
      var active = shots[0];
      for (var i = 0; i < shots.length; i++) {
        if (t >= shots[i].t0) active = shots[i];
      }
      var span = Math.max(1e-4, active.t1 - active.t0);
      var u = clamp01((t - active.t0) / span);
      return Object.assign({}, active.eval(u));
    }

    function evalCameraAt(t) {
      var st = evalCameraRawAt(t);
      if (breathPx > 0) {
        st.y += Math.sin(t * 2.5) * breathPx;
        st.x += Math.cos(t * 1.8) * (breathPx * 0.45);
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
        var vZoom = (cNext.zoom - cPrev.zoom) / dt * 620;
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
      cam.speedMag = speedMag;
      return cam;
    }

    function setAuditMask(cfg) {
      cfg = cfg || {};
      if (cfg.hideIP != null) auditMask.hideIP = !!cfg.hideIP;
      return api;
    }

    /**
     * Exact pre-render telemetry used by `scripts/audit_stage_25d.py` to block flat conveyor pans,
     * fake zoom=1.05 pushes, zero focusZ shifts, and unfulfilled storyboard promises!
     */
    function getTelemetry(tStart, tEnd, stepS) {
      var sorted = shots.slice().sort(function (a, b) { return a.t0 - b.t0; });
      var s0 = tStart != null ? Number(tStart) : (sorted.length ? sorted[0].t0 : 0);
      var s1 = tEnd != null ? Number(tEnd) : (sorted.length ? sorted[sorted.length - 1].t1 : 1);
      var dt = stepS || 0.1;
      var minZoom = Infinity, maxZoom = -Infinity;
      var minFocusZ = Infinity, maxFocusZ = -Infinity;
      var minZ = Infinity, maxZ = -Infinity;
      var minX = Infinity, maxX = -Infinity;
      var minY = Infinity, maxY = -Infinity;
      for (var t = s0; t <= s1 + 1e-4; t += dt) {
        var c = evalCameraRawAt(Math.min(s1, t));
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
      }

      // Measure how many substantial travel moves are strictly 1D horizontal conveyor slides!
      var travelMoves = 0;
      var horizontalOnlyMoves = 0;
      var shotKinds = {};
      for (var i = 0; i < sorted.length; i++) {
        var sh = sorted[i];
        shotKinds[sh.kind] = (shotKinds[sh.kind] || 0) + 1;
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
      };
    }

    var api = {
      shots: shots,
      layers: layers,
      occlusionWipes: occlusionWipes,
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
    create: create,
  };
})(typeof window !== 'undefined' ? window : globalThis);
