/**
 * 2.5D Film Virtual Camera, Z-Depth Optical DOF & Parallax Engine (v5.1.0)
 * Zero external dependencies — 100% deterministic under headless Chrome frame-stepping!
 *
 * Brings true cinema camera grammar to 2D / 2.5D editorial HTML stages (solving flat PPT slide-swaps):
 *   1. ONE-TAKE INFINITE 2.5D SPACE: Place an entire act's stations across (x, y, z) and glide
 *      continuously via exact Cubic-Bezier speed graphs matching 3D CinemaDirectorRig:
 *        - snappy_station_whip, comma_push, ease_in_out_cinema, slow_in_fast_out,
 *          fast_in_slow_out, dramatic_s_surge, weighted_steadicam, overshoot_settle
 *   2. REAL 3-LAYER Z-AXIS PARALLAX SHEAR:
 *        - Foreground (z > 0, e.g. +140..+260): shears briskly past lens
 *        - Midground  (z = 0): anchored hero subject (e.g. enlarged IP or headline)
 *        - Background (z < 0, e.g. -120..-320): drifts with deep atmospheric parallax
 *   3. LIVE OPTICAL DEPTH-OF-FIELD & 2.5D RACK FOCUS (`focusZ`, `aperture`):
 *        - Automatically computes per-layer blur(|z - focusZ|) and natural z-index ordering so
 *          any element (including the IP!) can sit at ANY depth — e.g. giant headline behind IP,
 *          blurred foreground typography sweeping in front of IP, or racking focus from fg -> IP -> bg!
 */
(function (root) {
  'use strict';

  function clamp01(x) { return x <= 0 ? 0 : x >= 1 ? 1 : x; }
  function lerp(a, b, t) { return a + (b - a) * t; }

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
    var focalDepth = opts.focalDepth || 900;     // perspective strength for true parallax shear
    var defaultAperture = opts.aperture != null ? opts.aperture : 0.036;
    var maxBlurPx = opts.maxBlurPx != null ? opts.maxBlurPx : 14.0;
    var dofDeadzone = opts.dofDeadzone != null ? opts.dofDeadzone : 24.0;
    var breathPx = opts.breathPx != null ? opts.breathPx : 2.6;

    if (viewportEl) {
      if (!viewportEl.style.position) viewportEl.style.position = 'relative';
      viewportEl.style.overflow = 'hidden';
    }

    var shots = [];
    var impacts = [];
    var layers = [];
    var lastState = {
      x: opts.startX != null ? opts.startX : width * 0.5,
      y: opts.startY != null ? opts.startY : height * 0.5,
      z: opts.startZ != null ? opts.startZ : 0,
      zoom: opts.startZoom != null ? opts.startZoom : 1.0,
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
        zoom: cfg.zoom0 != null ? cfg.zoom0 : lastState.zoom,
        roll: cfg.roll0 != null ? cfg.roll0 : lastState.roll,
        focusZ: cfg.focusZ0 != null ? cfg.focusZ0 : lastState.focusZ,
        aperture: cfg.aperture0 != null ? cfg.aperture0 : lastState.aperture,
      };
      var tx = cfg.x != null ? cfg.x : s0.x;
      var ty = cfg.y != null ? cfg.y : s0.y;
      var tz = cfg.z != null ? cfg.z : s0.z;
      var tZoom = cfg.zoom != null ? cfg.zoom : 1.0;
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
          x: pt.x,
          y: pt.y,
          z: lerp(s0.z, tz, e),
          zoom: lerp(s0.zoom, tZoom, e),
          roll: lerp(s0.roll, rollEnd, e) + bankDeg * Math.sin(e * Math.PI),
          focusZ: lerp(s0.focusZ, tFocus, e),
          aperture: lerp(s0.aperture, tAp, e),
        };
      });

      if (tHoldEnd > tMove1 + 0.02) {
        var dx = cfg.driftX != null ? cfg.driftX : 18;
        var dy = cfg.driftY != null ? cfg.driftY : 0;
        var dZoom = cfg.driftZoom != null ? cfg.driftZoom : 0.045;
        var holdFocusEnd = cfg.focusZEnd != null ? cfg.focusZEnd : tFocus;
        registerShot('station_hop_hold', tMove1, tHoldEnd, holdCurve, function (u) {
          var e = evalCurve(holdCurve, u);
          var ef = evalCurve('ease_in_out_cinema', clamp01((u - 0.08) / 0.80));
          return {
            x: tx + dx * e,
            y: ty + dy * e,
            z: tz,
            zoom: tZoom + dZoom * e,
            roll: rollEnd,
            focusZ: lerp(tFocus, holdFocusEnd, ef),
            aperture: tAp,
          };
        });
      }
      return api;
    }

    function addRackFocus(t0, t1, cfg) {
      cfg = cfg || {};
      var s0 = Object.assign({}, lastState, cfg.from || {});
      var x1 = cfg.x1 != null ? cfg.x1 : s0.x + (cfg.dx != null ? cfg.dx : 36);
      var y1 = cfg.y1 != null ? cfg.y1 : s0.y + (cfg.dy != null ? cfg.dy : -10);
      var zoom1 = cfg.zoom1 != null ? cfg.zoom1 : s0.zoom + 0.06;
      var f0 = cfg.focusZ0 != null ? cfg.focusZ0 : s0.focusZ;
      var f1 = cfg.focusZ1 != null ? cfg.focusZ1 : 0;
      var ap = cfg.aperture != null ? cfg.aperture : defaultAperture;
      var curve = cfg.curve || 'ease_in_out_cinema';
      return registerShot('rack_focus_25d', t0, t1, curve, function (u) {
        var e = evalCurve(curve, u);
        var ef = evalCurve('ease_in_out_cinema', clamp01((u - 0.10) / 0.78));
        return {
          x: lerp(s0.x, x1, e),
          y: lerp(s0.y, y1, e),
          z: s0.z,
          zoom: lerp(s0.zoom, zoom1, e),
          roll: lerp(s0.roll, cfg.roll1 != null ? cfg.roll1 : 0, e),
          focusZ: lerp(f0, f1, ef),
          aperture: ap,
        };
      });
    }

    function addParallaxGlide(t0, t1, cfg) {
      cfg = cfg || {};
      var s0 = Object.assign({}, lastState, cfg.from || {});
      var x1 = cfg.x1 != null ? cfg.x1 : s0.x + 280;
      var y1 = cfg.y1 != null ? cfg.y1 : s0.y;
      var zoom1 = cfg.zoom1 != null ? cfg.zoom1 : s0.zoom + 0.08;
      var f1 = cfg.focusZ1 != null ? cfg.focusZ1 : (cfg.focusZ != null ? cfg.focusZ : s0.focusZ);
      var ap = cfg.aperture != null ? cfg.aperture : defaultAperture;
      var bankDeg = cfg.bankDeg != null ? cfg.bankDeg : -2.0;
      var curve = cfg.curve || 'weighted_steadicam';
      return registerShot('parallax_glide_25d', t0, t1, curve, function (u) {
        var e = evalCurve(curve, u);
        return {
          x: lerp(s0.x, x1, e),
          y: lerp(s0.y, y1, e),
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
      var zoom1 = cfg.zoom1 != null ? cfg.zoom1 : s0.zoom * 1.85;
      var f1 = cfg.focusZ1 != null ? cfg.focusZ1 : -120;
      var curve = cfg.curve || 'slow_in_fast_out';
      return registerShot('zoom_through_25d', t0, t1, curve, function (u) {
        var e = evalCurve(curve, u);
        return {
          x: lerp(s0.x, x1, e),
          y: lerp(s0.y, y1, e),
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
      var layer = {
        el: el,
        x: cfg.x != null ? Number(cfg.x) : width * 0.5,
        y: cfg.y != null ? Number(cfg.y) : height * 0.5,
        z: zInit,
        scale: cfg.scale != null ? Number(cfg.scale) : 1.0,
        rot: cfg.rot != null ? Number(cfg.rot) : 0.0,
        opacity: cfg.opacity != null ? Number(cfg.opacity) : 1.0,
        anchor: cfg.anchor || 'center',  // 'center' | 'bottom-center' | 'top-left'
        dofScale: cfg.dofScale != null ? Number(cfg.dofScale) : 1.0,
        depthDim: cfg.depthDim !== false,
        extraFilter: cfg.extraFilter || '',
        visible: cfg.visible !== false,
      };
      el.style.position = 'absolute';
      el.style.left = '0px';
      el.style.top = '0px';
      el.style.willChange = 'transform, filter, opacity';
      layers.push(layer);
      return layer;
    }

    function evalCameraAt(t) {
      var st;
      if (!shots.length) {
        st = Object.assign({}, lastState);
      } else {
        shots.sort(function (a, b) { return a.t0 - b.t0; });
        var active = shots[0];
        for (var i = 0; i < shots.length; i++) {
          if (t >= shots[i].t0) active = shots[i];
        }
        var span = Math.max(1e-4, active.t1 - active.t0);
        var u = clamp01((t - active.t0) / span);
        st = Object.assign({}, active.eval(u));
      }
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
      var rollRad = (cam.roll || 0) * Math.PI / 180;
      var cr = Math.cos(rollRad);
      var sr = Math.sin(rollRad);

      for (var i = 0; i < layers.length; i++) {
        var L = layers[i];
        if (!L.el) continue;
        if (!L.visible || L.opacity <= 0.002) {
          L.el.style.opacity = '0';
          continue;
        }
        var zRel = L.z - (cam.z || 0);
        // True pinhole perspective parallax factor: fg (z>0) moves faster & scales larger; bg (z<0) slower & deeper
        var denom = Math.max(180, focalDepth - zRel);
        var pFactor = focalDepth / denom;
        var dx = (L.x - cam.x) * pFactor * cam.zoom;
        var dy = (L.y - cam.y) * pFactor * cam.zoom;
        // Apply camera banking roll around viewport center
        var rx = dx * cr - dy * sr;
        var ry = dx * sr + dy * cr;
        var sx = width * 0.5 + rx;
        var sy = height * 0.5 + ry;
        var sc = L.scale * pFactor * cam.zoom;
        var totRot = (L.rot || 0) + (cam.roll || 0);

        var ancShift = L.anchor === 'bottom-center'
          ? 'translate(-50%, -100%)'
          : (L.anchor === 'top-left' ? '' : 'translate(-50%, -50%)');

        // Natural Z-index ordering: higher z ALWAYS renders in front of lower z (zero hardcoded IP-always-on-top!)
        L.el.style.zIndex = String(Math.round(1000 + L.z));
        L.el.style.transformOrigin = L.anchor === 'bottom-center' ? 'center bottom' : (L.anchor === 'top-left' ? 'top left' : 'center center');
        L.el.style.transform =
          'translate3d(' + sx.toFixed(2) + 'px, ' + sy.toFixed(2) + 'px, 0) ' +
          ancShift + ' ' +
          'scale(' + sc.toFixed(4) + ') rotate(' + totRot.toFixed(2) + 'deg)';

        // Optical DOF blur based on distance from live camera focusZ
        var zDist = Math.abs(L.z - cam.focusZ);
        var blurPx = Math.min(maxBlurPx, Math.max(0, (zDist - dofDeadzone) * cam.aperture * L.dofScale));
        var filters = [];
        if (blurPx > 0.25) filters.push('blur(' + blurPx.toFixed(2) + 'px)');
        if (L.depthDim && zDist > dofDeadzone + 60 && L.z < cam.focusZ) {
          var dimK = clamp01((zDist - dofDeadzone - 60) / 360);
          filters.push('brightness(' + (1 - 0.18 * dimK).toFixed(3) + ')');
        }
        if (L.extraFilter) filters.push(L.extraFilter);
        L.el.style.filter = filters.length ? filters.join(' ') : 'none';
        L.el.style.opacity = String(clamp01(L.opacity));
      }
      return cam;
    }

    var api = {
      shots: shots,
      layers: layers,
      addStationHop: addStationHop,
      addRackFocus: addRackFocus,
      addParallaxGlide: addParallaxGlide,
      addZoomThrough: addZoomThrough,
      addImpactPunch: addImpactPunch,
      registerLayer: registerLayer,
      evalCameraAt: evalCameraAt,
      applyFrame: applyFrame,
    };
    return api;
  }

  root.CinemaCamera25D = {
    SPEED_CURVES: SPEED_CURVES,
    cubicBezier: cubicBezier,
    evalCurve: evalCurve,
    create: create,
  };
})(typeof window !== 'undefined' ? window : globalThis);
