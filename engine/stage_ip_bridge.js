/**
 * Unified 2D/2.5D In-DOM White-Hair IP + Live 4-State Audio Lip-Sync Spatial Element (v5.1.0)
 *
 * ANTI-OVERLAY / FREE Z-LAYER ARCHITECTURE:
 *   The IP is NO LONGER a hardcoded top-layer widget (`zIndex: 40`) trapped in fixed canned moves!
 *   Treat the IP as a first-class spatial element inside `CinemaCamera25D` (or any 2.5D stage):
 *     - Place the IP at ANY `z` depth (`z = 0` midground hero occluding `z = -120` monumental
 *       headline text behind it; or `z = -40` behind blurred `z = +160` foreground kinetic graphics;
 *       or racking optical focus seamlessly between IP and background typography!).
 *     - Automatically merges custom per-script poses & auto-calibrated `mouthAnchor` maps from
 *       `window.IP_CUSTOM_MANIFEST` (emitted by `scripts/key_ip_poses.py --auto-mouth`) so newly
 *       generated topic poses talk with live 4-state lip-sync out of the box!
 */
(function (root) {
  'use strict';

  var MOUTH_STATES = ['closed', 'small', 'open', 'wide_o'];
  var DEFAULT_ANCHORS = {
    front:                { x: 0.440, y: 0.224, widthRatio: 0.165, rotateDeg: -2.0, mouthEnabled: true },
    arms_open_welcome:    { x: 0.506, y: 0.344, widthRatio: 0.168, rotateDeg: -4.0, mouthEnabled: true },
    cross_arms_no:        { x: 0.480, y: 0.335, widthRatio: 0.255, rotateDeg: 0.0,  mouthEnabled: true },
    fist_pump_hype:       { x: 0.455, y: 0.308, widthRatio: 0.255, rotateDeg: -10.0, mouthEnabled: true },
    headscratch_confused: { x: 0.412, y: 0.316, widthRatio: 0.250, rotateDeg: -4.0, mouthEnabled: true },
    jaw_drop_awe:         { x: 0.478, y: 0.318, widthRatio: 0.200, rotateDeg: 0.0,  mouthEnabled: true },
    point_up_eureka:      { x: 0.398, y: 0.318, widthRatio: 0.225, rotateDeg: -4.0, mouthEnabled: true },
    pose_point:           { x: 0.352, y: 0.340, widthRatio: 0.140, rotateDeg: 4.0,  mouthEnabled: true },
    pose_window_peek:     { x: 0.500, y: 0.820, widthRatio: 0.120, rotateDeg: 0.0,  mouthEnabled: false },
    shocked_cheeks:       { x: 0.475, y: 0.396, widthRatio: 0.290, rotateDeg: 0.0,  mouthEnabled: true },
    shrug_both_hands:     { x: 0.472, y: 0.338, widthRatio: 0.148, rotateDeg: -5.0, mouthEnabled: true },
  };

  function clamp01(x) { return x <= 0 ? 0 : x >= 1 ? 1 : x; }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function easeOutExpo(u) { u = clamp01(u); return u >= 1 ? 1 : 1 - Math.pow(2, -10 * u); }
  function easeOutBack(u, s) {
    u = clamp01(u);
    var c1 = s == null ? 1.45 : s;
    var c3 = c1 + 1;
    return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2);
  }
  function springTo(u, from, to, overshoot) {
    return lerp(from, to, overshoot ? easeOutBack(u, overshoot) : easeOutExpo(u));
  }
  function dampedRecoil(u, decay) {
    u = clamp01(u);
    return Math.sin(clamp01(u / 0.22) * Math.PI * 0.5) * Math.exp(-Math.max(0, u - 0.18) * (decay || 5.2));
  }

  function mouthCodeAtTime(lipSync, t, fps) {
    if (!lipSync) return 0;
    var arr = Array.isArray(lipSync) ? lipSync : (lipSync.mouthCodes || lipSync.mouth);
    if (!arr || !arr.length) return 0;
    var rate = (!Array.isArray(lipSync) && lipSync.fps) ? lipSync.fps : (fps || 30);
    var idx = Math.max(0, Math.min(arr.length - 1, Math.round(t * rate)));
    return arr[idx] || 0;
  }

  function mergeManifestAnchors(baseAnchors, manifestObj, customDir, customPosesOut) {
    if (!manifestObj) return baseAnchors;
    var merged = Object.assign({}, baseAnchors);
    var groups = [manifestObj.base_poses, manifestObj.custom_poses];
    groups.forEach(function (grp) {
      if (!grp) return;
      Object.keys(grp).forEach(function (name) {
        var cfg = grp[name];
        if (!cfg) return;
        if (cfg.mouthAnchor) {
          merged[name] = Object.assign({}, cfg.mouthAnchor, {
            mouthEnabled: cfg.mouthEnabled !== false,
          });
        } else if (cfg.mouthEnabled === false) {
          merged[name] = { x: 0.5, y: 0.5, widthRatio: 0.15, rotateDeg: 0, mouthEnabled: false };
        }
        if (customDir && customPosesOut && !customPosesOut[name]) {
          customPosesOut[name] = customDir + '/' + name + '.png';
        }
      });
    });
    return merged;
  }

  function mountStageIP(container, opts) {
    opts = opts || {};
    var ipDir = String(opts.ipDir || '').replace(/\/+$/, '');
    var customDir = opts.customDir ? String(opts.customDir).replace(/\/+$/, '') : '';
    var mouthDir = String(opts.mouthDir || (ipDir + '/mouths')).replace(/\/+$/, '');
    var customPoses = Object.assign({}, opts.customPoses || {});
    var customManifest = opts.customManifest || root.IP_CUSTOM_MANIFEST || null;

    var anchors = mergeManifestAnchors(DEFAULT_ANCHORS, customManifest, customDir, customPoses);
    if (opts.anchors) anchors = Object.assign({}, anchors, opts.anchors);

    var wrap = document.createElement('div');
    wrap.className = 'stage-ip-host';
    if (wrap.dataset) wrap.dataset.stageIp = '1';
    var heightPx = opts.heightPx || 780;
    Object.assign(wrap.style, {
      position: 'absolute',
      left: '0px',
      bottom: opts.camera ? 'auto' : '0px',
      height: heightPx + 'px',
      transformOrigin: 'center bottom',
      pointerEvents: 'none',
      willChange: 'transform, opacity, filter',
    });
    if (!opts.camera && opts.zIndex != null) {
      wrap.style.zIndex = String(opts.zIndex);
    }

    var inner = document.createElement('div');
    Object.assign(inner.style, {
      position: 'relative',
      height: '100%',
      display: 'inline-block',
      transformOrigin: 'center bottom',
    });

    var bodyImg = document.createElement('img');
    Object.assign(bodyImg.style, {
      height: '100%',
      width: 'auto',
      display: 'block',
      userSelect: 'none',
    });
    inner.appendChild(bodyImg);

    var mouthImgs = {};
    MOUTH_STATES.forEach(function (st) {
      var m = document.createElement('img');
      m.src = mouthDir + '/mouth_' + st + '.png';
      Object.assign(m.style, {
        position: 'absolute',
        display: 'none',
        pointerEvents: 'none',
        userSelect: 'none',
        transformOrigin: '50% 31.25%',
      });
      inner.appendChild(m);
      mouthImgs[st] = m;
    });

    wrap.appendChild(inner);
    container.appendChild(wrap);

    // Optional native registration as a free Z-depth spatial layer inside CinemaCamera25D!
    var spatialLayer = null;
    if (opts.camera && typeof opts.camera.registerLayer === 'function') {
      spatialLayer = opts.camera.registerLayer(wrap, {
        x: opts.x != null ? opts.x : 960,
        y: opts.y != null ? opts.y : 1080,
        z: opts.z != null ? opts.z : 0,
        scale: opts.scale != null ? opts.scale : 1.0,
        rot: opts.rot != null ? opts.rot : 0.0,
        anchor: opts.anchor || 'bottom-center',
        dofScale: opts.dofScale != null ? opts.dofScale : 1.0,
        depthDim: opts.depthDim !== false,
        isIP: true,
      });
    }

    var ctrl = {
      wrap: wrap,
      inner: inner,
      bodyImg: bodyImg,
      mouthImgs: mouthImgs,
      ipDir: ipDir,
      customDir: customDir,
      anchors: anchors,
      lipSync: opts.lipSync || root.LIP_SYNC || null,
      fps: opts.fps || 30,
      heightPx: heightPx,
      curPose: '',
      customPoses: customPoses,
      camera: opts.camera || null,
      layer: spatialLayer,
      telemetry: {
        samples: 0,
        visibleSamples: 0,
        minX: Infinity, maxX: -Infinity,
        minY: Infinity, maxY: -Infinity,
        posesSeen: {},
        interactionsUsed: {},
        exitCount: 0,
      },
    };
    root.__STAGE_IPS__ = root.__STAGE_IPS__ || [];
    root.__STAGE_IPS__.push(ctrl);
    return ctrl;
  }

  function _recordIPTelemetry(ctrl, state, interactionTag) {
    if (!ctrl || !ctrl.telemetry) return;
    var tel = ctrl.telemetry;
    tel.samples++;
    var op = state.opacity != null ? Number(state.opacity) : (ctrl.layer ? Number(ctrl.layer.opacity != null ? ctrl.layer.opacity : 1) : 1);
    var vis = state.visible !== false && op > 0.08;
    if (vis) {
      tel.visibleSamples++;
      var cx = state.x != null ? Number(state.x) : (ctrl.layer ? Number(ctrl.layer.x) : 0);
      var cy = state.y != null ? Number(state.y) : (ctrl.layer ? Number(ctrl.layer.y) : 0);
      if (isFinite(cx)) {
        if (cx < tel.minX) tel.minX = cx;
        if (cx > tel.maxX) tel.maxX = cx;
      }
      if (isFinite(cy)) {
        if (cy < tel.minY) tel.minY = cy;
        if (cy > tel.maxY) tel.maxY = cy;
      }
      if (ctrl.curPose) tel.posesSeen[ctrl.curPose] = true;
    }
    if (interactionTag) {
      tel.interactionsUsed[interactionTag] = true;
      if (interactionTag === 'exitClean') tel.exitCount++;
    }
  }

  function getIPTelemetry(ctrl) {
    var list = ctrl ? [ctrl] : (root.__STAGE_IPS__ || []);
    var maxTravelX = 0, maxTravelY = 0, poseSet = {}, interSet = {}, visSamples = 0, totalSamples = 0;
    for (var i = 0; i < list.length; i++) {
      var t = list[i] && list[i].telemetry;
      if (!t) continue;
      totalSamples += t.samples;
      visSamples += t.visibleSamples;
      if (isFinite(t.maxX - t.minX)) maxTravelX = Math.max(maxTravelX, t.maxX - t.minX);
      if (isFinite(t.maxY - t.minY)) maxTravelY = Math.max(maxTravelY, t.maxY - t.minY);
      Object.keys(t.posesSeen).forEach(function (k) { poseSet[k] = true; });
      Object.keys(t.interactionsUsed).forEach(function (k) { interSet[k] = true; });
    }
    return {
      ipCount: list.length,
      totalSamples: totalSamples,
      visibleSamples: visSamples,
      maxTravelX: Number(maxTravelX.toFixed(1)),
      maxTravelY: Number(maxTravelY.toFixed(1)),
      maxTravelPx: Number(Math.hypot(maxTravelX, maxTravelY).toFixed(1)),
      uniquePoses: Object.keys(poseSet),
      interactionsUsed: Object.keys(interSet),
      interactionCount: Object.keys(interSet).length,
    };
  }

  function setIPState(ctrl, t, state) {
    state = state || {};
    var pose = state.pose || 'point_up_eureka';
    if (pose !== ctrl.curPose) {
      var src = ctrl.customPoses[pose] || (ctrl.ipDir + '/' + pose + '.png');
      ctrl.bodyImg.src = src;
      ctrl.curPose = pose;
    }

    var flip = !!state.flip;
    var breath = state.settleStill ? 0 : Math.sin(t * 2.4) * 1.8;
    ctrl.inner.style.transform = flip ? 'scaleX(-1)' : 'none';

    // When mounted inside CinemaCamera25D, update its spatial layer coordinates (x, y, z, scale, rot)!
    if (ctrl.layer) {
      if (state.x != null) ctrl.layer.x = state.x;
      if (state.y != null) ctrl.layer.y = state.y + breath;
      if (state.z != null) ctrl.layer.z = state.z;
      if (state.scale != null) ctrl.layer.scale = state.scale;
      if (state.rot != null) ctrl.layer.rot = state.rot;
      if (state.opacity != null) ctrl.layer.opacity = state.opacity;
      if (state.visible != null) ctrl.layer.visible = state.visible;
    } else {
      var x = state.x != null ? state.x : 80;
      var y = state.y != null ? state.y : 0;
      var sc = state.scale != null ? state.scale : 1.0;
      var rot = state.rot != null ? state.rot : 0.0;
      var opacity = state.opacity != null ? state.opacity : 1.0;
      ctrl.wrap.style.opacity = String(opacity);
      if (state.zIndex != null) {
        ctrl.wrap.style.zIndex = String(state.zIndex);
      } else if (state.z != null) {
        ctrl.wrap.style.zIndex = String(Math.round(1000 + state.z));
      }
      ctrl.wrap.style.transform =
        'translate3d(' + x.toFixed(1) + 'px, ' + (y + breath).toFixed(1) + 'px, 0) ' +
        'scale(' + sc.toFixed(4) + ') rotate(' + rot.toFixed(2) + 'deg)';
    }

    _recordIPTelemetry(ctrl, state, state._interaction || null);

    // Live 4-state audio lip-sync mouth update (works identically on default + custom auto-calibrated poses!)
    var anc = ctrl.anchors[pose];
    var mCode = state.mouthCode != null
      ? state.mouthCode
      : mouthCodeAtTime(ctrl.lipSync, state.globalT != null ? state.globalT : t, ctrl.fps);
    var mName = MOUTH_STATES[Math.max(0, Math.min(3, mCode))] || 'closed';
    var showMouth = anc && anc.mouthEnabled !== false && state.mouthEnabled !== false;

    MOUTH_STATES.forEach(function (st) {
      var el = ctrl.mouthImgs[st];
      if (!showMouth || st !== mName) {
        el.style.display = 'none';
        return;
      }
      el.style.display = 'block';
      el.style.left = (anc.x * 100).toFixed(3) + '%';
      el.style.top = (anc.y * 100).toFixed(3) + '%';
      el.style.width = (anc.widthRatio * 100).toFixed(3) + '%';
      el.style.transform = 'translate(-50%, -31.25%) rotate(' + (anc.rotateDeg || 0) + 'deg)';
    });
  }

  // Optional non-prescriptive physical helpers (use freely or compose custom z-layer scenes!)
  function ipPushElement(ctrl, targetEl, u, opts) {
    opts = opts || {};
    var e = easeOutExpo(u);
    var dir = opts.dir || -1;
    var ipX = lerp(opts.ipX0 != null ? opts.ipX0 : 720, opts.ipX1 != null ? opts.ipX1 : 90, e);
    var ipTilt = Math.sin(clamp01(u) * Math.PI) * (dir * 6.5);
    setIPState(ctrl, opts.t || 0, Object.assign({}, opts.ipState || {}, {
      x: ipX, rot: ipTilt, globalT: opts.globalT,
    }));
    if (targetEl) {
      var pushDist = (opts.distance != null ? opts.distance : 520) * e * dir;
      var cardTilt = Math.sin(clamp01(u) * Math.PI) * (dir * 3.5);
      var dim = opts.dimTarget ? (1 - 0.55 * e) : 1;
      targetEl.style.transform = 'translate3d(' + pushDist.toFixed(1) + 'px, 0, 0) rotate(' + cardTilt.toFixed(2) + 'deg) scale(' + (1 - 0.08 * e).toFixed(4) + ')';
      targetEl.style.opacity = dim.toFixed(3);
      if (opts.dimTarget) targetEl.style.filter = 'blur(' + (5.5 * e).toFixed(2) + 'px) saturate(' + (1 - e).toFixed(2) + ')';
    }
  }

  function ipPullCurtain(ctrl, curtainEl, u, opts) {
    opts = opts || {};
    var edge = opts.edge || 'top';
    var e = easeOutExpo(u);
    var reach = opts.reachPx || 680;
    if (edge === 'top') {
      var cy = lerp(-reach, 0, e);
      if (curtainEl) curtainEl.style.transform = 'translate3d(0, ' + cy.toFixed(1) + 'px, 0)';
      setIPState(ctrl, opts.t || 0, Object.assign({}, opts.ipState || {}, {
        pose: opts.pose || 'pose_window_peek',
        x: opts.x != null ? opts.x : 640,
        y: lerp(-960, opts.endY != null ? opts.endY : -220, e),
        globalT: opts.globalT,
      }));
    } else {
      var by = lerp(reach, 0, e);
      if (curtainEl) curtainEl.style.transform = 'translate3d(0, ' + by.toFixed(1) + 'px, 0)';
      setIPState(ctrl, opts.t || 0, Object.assign({}, opts.ipState || {}, {
        x: opts.x != null ? opts.x : 120,
        y: lerp(420, 0, e),
        globalT: opts.globalT,
      }));
    }
  }

  function ipDealPair(ctrl, leftEl, rightEl, u, opts) {
    opts = opts || {};
    var e = easeOutBack(u, 1.35);
    setIPState(ctrl, opts.t || 0, Object.assign({}, opts.ipState || {}, {
      pose: opts.pose || 'shrug_both_hands',
      x: opts.centerX != null ? opts.centerX : 680,
      scale: lerp(0.88, 1.0, clamp01(u * 2)),
      globalT: opts.globalT,
    }));
    if (leftEl) {
      leftEl.style.opacity = clamp01(u * 3).toFixed(3);
      leftEl.style.transform = 'translate3d(' + lerp(260, 0, e).toFixed(1) + 'px, 0, 0) scale(' + lerp(0.72, 1, e).toFixed(4) + ')';
    }
    if (rightEl) {
      rightEl.style.opacity = clamp01(u * 3).toFixed(3);
      rightEl.style.transform = 'translate3d(' + lerp(-260, 0, e).toFixed(1) + 'px, 0, 0) scale(' + lerp(0.72, 1, e).toFixed(4) + ')';
    }
  }

  function ipPointHighlight(ctrl, targetEl, u, opts) {
    opts = opts || {};
    var e = easeOutExpo(u);
    var lean = (opts.leanPx != null ? opts.leanPx : 48) * e;
    setIPState(ctrl, opts.t || 0, Object.assign({}, opts.ipState || {}, {
      pose: opts.pose || 'pose_point',
      x: (opts.baseX != null ? opts.baseX : 40) + lean,
      scale: lerp(0.98, 1.05, e),
      globalT: opts.globalT,
    }));
    if (targetEl) {
      targetEl.style.transform = 'scale(' + lerp(0.97, 1.03, e).toFixed(4) + ')';
      targetEl.style.filter = 'none';
      targetEl.style.opacity = '1';
    }
  }

  function ipImpactRecoil(ctrl, impactEl, u, opts) {
    opts = opts || {};
    var dir = opts.dir || 1;
    var k = dampedRecoil(u, 5.2);
    setIPState(ctrl, opts.t || 0, Object.assign({}, opts.ipState || {}, {
      pose: opts.pose || 'shocked_cheeks',
      x: (opts.baseX != null ? opts.baseX : 760) + dir * 56 * k,
      rot: dir * 8.5 * k,
      scale: 1.0 - 0.08 * k,
      globalT: opts.globalT,
    }));
    if (impactEl) {
      var se = easeOutBack(clamp01(u / 0.28), 1.6);
      impactEl.style.opacity = clamp01(u * 8).toFixed(3);
      impactEl.style.transform = 'scale(' + lerp(2.2, 1.0, se).toFixed(4) + ') rotate(-10deg)';
    }
  }

  // -------------------------------------------------------------------------
  // v8.1.0 Interactive IP Choreography Primitives (Anti-Static-Corner-Mannequin!)
  // -------------------------------------------------------------------------
  function peekFromEdge(ctrl, t, t0, t1, opts) {
    opts = opts || {};
    var edge = opts.edge || 'right';
    var durIn = Math.max(0.18, Number(opts.durIn || 0.36));
    var durOut = Math.max(0.18, Number(opts.durOut || 0.32));
    var uIn = clamp01((t - t0) / durIn);
    var uOut = t1 != null ? clamp01((t1 - t) / durOut) : 1.0;
    var e = easeOutBack(uIn, 1.15) * easeOutExpo(uOut);
    var baseX = opts.baseX != null ? Number(opts.baseX) : (edge === 'left' ? 240 : 1640);
    var baseY = opts.baseY != null ? Number(opts.baseY) : 1055;
    var offsetPx = opts.offsetPx != null ? Number(opts.offsetPx) : 340;
    var x = baseX, y = baseY, rot = 0;
    if (edge === 'right') {
      x = lerp(baseX + offsetPx, baseX, e);
      rot = lerp(12, -4, e);
    } else if (edge === 'left') {
      x = lerp(baseX - offsetPx, baseX, e);
      rot = lerp(-12, 4, e);
    } else {
      y = lerp(baseY + offsetPx, baseY, e);
    }
    var visible = (t >= t0 - 0.02) && (t1 == null || t <= t1 + 0.02) && e > 0.02;
    setIPState(ctrl, t, Object.assign({}, opts.ipState || {}, {
      pose: opts.pose || 'pose_window_peek',
      x: x, y: y, rot: rot,
      z: opts.z != null ? opts.z : (ctrl.layer ? ctrl.layer.z : 0),
      scale: opts.scale != null ? opts.scale : 0.78,
      flip: opts.flip != null ? opts.flip : (edge === 'left'),
      opacity: clamp01(e * 2.5),
      visible: visible,
      globalT: opts.globalT != null ? opts.globalT : t,
      _interaction: 'peekFromEdge',
    }));
  }

  function pushCardIn(ctrl, cardEl, t, t0, dur, opts) {
    opts = opts || {};
    var u = clamp01((t - t0) / Math.max(0.18, Number(dur || 0.48)));
    var e = easeOutExpo(u);
    var fromSide = opts.fromSide || 'right';
    var sign = fromSide === 'left' ? -1 : 1;
    var travel = opts.travelPx != null ? Number(opts.travelPx) : 520;
    var restX = opts.restX != null ? Number(opts.restX) : (fromSide === 'left' ? 320 : 1560);
    var restY = opts.restY != null ? Number(opts.restY) : 1055;
    var ipX = lerp(restX + sign * travel, restX, e);
    var lean = Math.sin(u * Math.PI) * (-sign * 8.5);
    setIPState(ctrl, t, Object.assign({}, opts.ipState || {}, {
      pose: opts.pose || 'pose_point',
      x: ipX, y: restY, rot: lean,
      z: opts.z != null ? opts.z : (ctrl.layer ? ctrl.layer.z : 0),
      scale: opts.scale != null ? opts.scale : 0.78,
      flip: opts.flip != null ? opts.flip : (fromSide === 'left'),
      opacity: clamp01(u * 4.0),
      visible: t >= t0 - 0.02,
      globalT: opts.globalT != null ? opts.globalT : t,
      _interaction: 'pushCardIn',
    }));
    if (cardEl) {
      var cardDx = lerp(sign * travel, 0, e);
      var cardTilt = Math.sin(u * Math.PI) * (-sign * 2.6);
      cardEl.style.opacity = clamp01(u * 3.5).toFixed(3);
      cardEl.style.transform = 'translate3d(' + cardDx.toFixed(1) + 'px, 0, 0) rotate(' + cardTilt.toFixed(2) + 'deg)';
    }
  }

  function slideToTarget(ctrl, t, t0, t1, fromPos, toPos, opts) {
    opts = opts || {};
    fromPos = fromPos || { x: 1620, y: 1055, z: 0 };
    toPos = toPos || { x: 1280, y: 1055, z: 0 };
    var u = clamp01((t - t0) / Math.max(0.15, Number(t1 - t0)));
    var e = easeOutExpo(u);
    var x = lerp(fromPos.x, toPos.x, e);
    var y = lerp(fromPos.y, toPos.y, e);
    var z = lerp(fromPos.z != null ? fromPos.z : 0, toPos.z != null ? toPos.z : 0, e);
    var hopY = -Math.sin(u * Math.PI) * (opts.hopPx != null ? Number(opts.hopPx) : 24);
    var lean = Math.sin(u * Math.PI) * (toPos.x < fromPos.x ? -5.0 : 5.0);
    setIPState(ctrl, t, Object.assign({}, opts.ipState || {}, {
      pose: opts.pose || 'point_up_eureka',
      x: x, y: y + hopY, z: z, rot: lean,
      scale: opts.scale != null ? opts.scale : 0.78,
      flip: opts.flip != null ? opts.flip : false,
      opacity: opts.opacity != null ? opts.opacity : 1.0,
      visible: true,
      globalT: opts.globalT != null ? opts.globalT : t,
      _interaction: 'slideToTarget',
    }));
  }

  function recoilOnImpact(ctrl, t, tImpact, opts) {
    opts = opts || {};
    var dur = Math.max(0.25, Number(opts.dur || 0.55));
    var u = clamp01((t - tImpact) / dur);
    var k = t >= tImpact ? dampedRecoil(u, opts.decay || 5.2) : 0;
    var dir = opts.dirX != null ? Number(opts.dirX) : 1;
    var dist = opts.distPx != null ? Number(opts.distPx) : 64;
    var baseX = opts.baseX != null ? Number(opts.baseX) : (ctrl.layer ? ctrl.layer.x : 1620);
    var baseY = opts.baseY != null ? Number(opts.baseY) : (ctrl.layer ? ctrl.layer.y : 1055);
    setIPState(ctrl, t, Object.assign({}, opts.ipState || {}, {
      pose: (t >= tImpact && u < 0.85) ? (opts.shockPose || 'shocked_cheeks') : (opts.restPose || 'jaw_drop_awe'),
      x: baseX + dir * dist * k,
      y: baseY - Math.abs(k) * 18,
      rot: dir * 9.5 * k,
      scale: (opts.scale != null ? opts.scale : 0.78) * (1.0 - 0.07 * k),
      opacity: opts.opacity != null ? opts.opacity : 1.0,
      visible: true,
      globalT: opts.globalT != null ? opts.globalT : t,
      _interaction: 'recoilOnImpact',
    }));
  }

  function exitClean(ctrl, t, t0, opts) {
    opts = opts || {};
    var dur = Math.max(0.18, Number(opts.dur || 0.34));
    var u = clamp01((t - t0) / dur);
    var e = easeOutExpo(u);
    var edge = opts.edge || 'right';
    var baseX = opts.baseX != null ? Number(opts.baseX) : (ctrl.layer ? ctrl.layer.x : 1620);
    var baseY = opts.baseY != null ? Number(opts.baseY) : (ctrl.layer ? ctrl.layer.y : 1055);
    var dist = opts.distPx != null ? Number(opts.distPx) : 420;
    var x = edge === 'right' ? lerp(baseX, baseX + dist, e) : (edge === 'left' ? lerp(baseX, baseX - dist, e) : baseX);
    var y = edge === 'bottom' ? lerp(baseY, baseY + dist, e) : baseY;
    var op = clamp01(1.0 - u * 1.35);
    setIPState(ctrl, t, Object.assign({}, opts.ipState || {}, {
      pose: opts.pose || ctrl.curPose || 'front',
      x: x, y: y,
      opacity: op,
      visible: op > 0.02,
      globalT: opts.globalT != null ? opts.globalT : t,
      _interaction: 'exitClean',
    }));
  }

  root.StageIPBridge = {
    DEFAULT_ANCHORS: DEFAULT_ANCHORS,
    MOUTH_STATES: MOUTH_STATES,
    mouthCodeAtTime: mouthCodeAtTime,
    springTo: springTo,
    dampedRecoil: dampedRecoil,
    mountStageIP: mountStageIP,
    setIPState: setIPState,
    getIPTelemetry: getIPTelemetry,
    peekFromEdge: peekFromEdge,
    pushCardIn: pushCardIn,
    slideToTarget: slideToTarget,
    recoilOnImpact: recoilOnImpact,
    exitClean: exitClean,
    ipPushElement: ipPushElement,
    ipPullCurtain: ipPullCurtain,
    ipDealPair: ipDealPair,
    ipPointHighlight: ipPointHighlight,
    ipImpactRecoil: ipImpactRecoil,
  };
})(typeof window !== 'undefined' ? window : globalThis);
