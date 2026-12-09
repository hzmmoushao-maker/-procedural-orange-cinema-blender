/**
 * Unified 2D/2.5D In-DOM White-Hair IP + Live 4-State Transparent Lip-Sync &
 * Causal Physical-Interaction Spatial Element (v8.3.0)
 *
 * ANTI-STATIC-CORNER-MANNEQUIN ARCHITECTURE:
 *   The IP is a first-class physical actor inside `CinemaCamera25D` (or any 2.5D/Video stage):
 *     - Free Z-layer depth sandwiching (occluding giant background typography, behind blurred
 *       foreground props, or focus-racking seamlessly with scene geometry).
 *     - Transparent-background `mouth_*.png` sprites aligned to `UPPER_LIP_RATIO = 0.25` on
 *       mouth-erased base/custom poses (ZERO hardcoded peach oval blobs!).
 *     - 6 Causal Physical-Coupling Primitives where IP movement directly transforms DOM/SVG elements:
 *         1. `pullSwapPanel`       (IP physically yanks old panel off-screen & pulls new panel in)
 *         2. `rideBarOrChart`      (IP perches on top of a growing/crashing bar or headline)
 *         3. `magnifyingLensScan`  (IP's loupe center live-drives CSS `clip-path: circle(...)` X-ray zoom!)
 *         4. `slapScatterElements` (IP swipes/slaps myth text or cards -> physics scatter + recoil)
 *         5. `peelCurtainReveal`   (IP pulls top/side curtain ledge to reveal next cluster/world)
 *         6. `liftHeroProp`        (IP physically hoists a hero stat/prop into center spotlight)
 */
(function (root) {
  'use strict';

  var MOUTH_STATES = ['closed', 'small', 'open', 'wide_o'];
  var DEFAULT_UPPER_LIP_RATIO = 0.25;
  var DEFAULT_ANCHORS = {
    front:                { x: 0.4220, y: 0.2280, widthRatio: 0.0950, rotateDeg: -2.0, mouthEnabled: true },
    arms_open_welcome:    { x: 0.5181, y: 0.3533, widthRatio: 0.0662, rotateDeg: -0.5, mouthEnabled: true },
    cross_arms_no:        { x: 0.4800, y: 0.3420, widthRatio: 0.1300, rotateDeg:  0.0, mouthEnabled: true },
    fist_pump_hype:       { x: 0.4559, y: 0.2885, widthRatio: 0.0771, rotateDeg: -4.9, mouthEnabled: true },
    headscratch_confused: { x: 0.4098, y: 0.3236, widthRatio: 0.1075, rotateDeg:  0.2, mouthEnabled: true },
    jaw_drop_awe:         { x: 0.4881, y: 0.3094, widthRatio: 0.0774, rotateDeg: -1.8, mouthEnabled: true },
    point_up_eureka:      { x: 0.4072, y: 0.3200, widthRatio: 0.0939, rotateDeg: -9.1, mouthEnabled: true },
    pose_point:           { x: 0.3540, y: 0.3440, widthRatio: 0.0680, rotateDeg:  4.0, mouthEnabled: true },
    pose_window_peek:     { x: 0.5000, y: 0.8200, widthRatio: 0.0800, rotateDeg:  0.0, mouthEnabled: false },
    shocked_cheeks:       { x: 0.4965, y: 0.3998, widthRatio: 0.1129, rotateDeg: -0.5, mouthEnabled: true },
    shrug_both_hands:     { x: 0.4876, y: 0.3262, widthRatio: 0.0734, rotateDeg: -1.8, mouthEnabled: true },
  };

  var COUPLED_TAGS = {
    pushCardIn: true,
    pullSwapPanel: true,
    rideBarOrChart: true,
    magnifyingLensScan: true,
    slapScatterElements: true,
    peelCurtainReveal: true,
    liftHeroProp: true,
    recoilOnImpact: true,
    ipPushElement: true,
    ipPullCurtain: true,
    ipDealPair: true,
    ipImpactRecoil: true,
  };

  function clamp01(x) { return x <= 0 ? 0 : x >= 1 ? 1 : x; }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function easeCinemaGlide(u) {
    u = clamp01(u);
    if (u <= 0) return 0;
    if (u >= 1) return 1;
    // Smooth cubic S-curve (graceful ease-in + long-tail settle, zero harsh whip)
    return u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2.4) * 0.5;
  }
  function easeOutExpo(u) { u = clamp01(u); return u >= 1 ? 1 : 1 - Math.pow(2, -9 * u); }
  function easeOutBack(u, s) {
    u = clamp01(u);
    var c1 = s == null ? 1.35 : s;
    var c3 = c1 + 1;
    return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2);
  }
  function springTo(u, from, to, overshoot) {
    return lerp(from, to, overshoot ? easeOutBack(u, overshoot) : easeOutExpo(u));
  }
  function dampedRecoil(u, decay) {
    u = clamp01(u);
    return Math.sin(clamp01(u / 0.22) * Math.PI * 0.5) * Math.exp(-Math.max(0, u - 0.18) * (decay || 5.0));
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
    var manLipRatio = manifestObj.mouth_upper_lip_ratio != null ? Number(manifestObj.mouth_upper_lip_ratio) : null;
    groups.forEach(function (grp) {
      if (!grp) return;
      Object.keys(grp).forEach(function (name) {
        var cfg = grp[name];
        if (!cfg) return;
        if (cfg.mouthAnchor) {
          merged[name] = Object.assign({}, cfg.mouthAnchor, {
            mouthEnabled: cfg.mouthEnabled !== false,
            upperLipRatio: cfg.mouthAnchor.upperLipRatio != null ? Number(cfg.mouthAnchor.upperLipRatio) : manLipRatio,
          });
        } else if (cfg.mouthEnabled === false) {
          merged[name] = { x: 0.5, y: 0.5, widthRatio: 0.10, rotateDeg: 0, mouthEnabled: false };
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
    var upperLipRatio = opts.upperLipRatio != null
      ? Number(opts.upperLipRatio)
      : (customManifest && customManifest.mouth_upper_lip_ratio != null
          ? Number(customManifest.mouth_upper_lip_ratio)
          : DEFAULT_UPPER_LIP_RATIO);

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
    var lipPct = (upperLipRatio * 100).toFixed(2) + '%';
    MOUTH_STATES.forEach(function (st) {
      var m = document.createElement('img');
      m.src = mouthDir + '/mouth_' + st + '.png';
      Object.assign(m.style, {
        position: 'absolute',
        display: 'none',
        pointerEvents: 'none',
        userSelect: 'none',
        transformOrigin: '50% ' + lipPct,
      });
      inner.appendChild(m);
      mouthImgs[st] = m;
    });

    wrap.appendChild(inner);
    container.appendChild(wrap);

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
      upperLipRatio: upperLipRatio,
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
        minZ: Infinity, maxZ: -Infinity,
        posesSeen: {},
        interactionsUsed: {},
        coupledInteractions: {},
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
      var cz = state.z != null ? Number(state.z) : (ctrl.layer ? Number(ctrl.layer.z) : 0);
      if (isFinite(cx)) {
        if (cx < tel.minX) tel.minX = cx;
        if (cx > tel.maxX) tel.maxX = cx;
      }
      if (isFinite(cy)) {
        if (cy < tel.minY) tel.minY = cy;
        if (cy > tel.maxY) tel.maxY = cy;
      }
      if (isFinite(cz)) {
        if (cz < tel.minZ) tel.minZ = cz;
        if (cz > tel.maxZ) tel.maxZ = cz;
      }
      if (ctrl.curPose) tel.posesSeen[ctrl.curPose] = true;
    }
    if (interactionTag) {
      tel.interactionsUsed[interactionTag] = true;
      if (COUPLED_TAGS[interactionTag] || state._coupled) {
        tel.coupledInteractions[interactionTag] = true;
      }
      if (interactionTag === 'exitClean') tel.exitCount++;
    }
  }

  function getIPTelemetry(ctrl) {
    var list = ctrl ? [ctrl] : (root.__STAGE_IPS__ || []);
    var maxTravelX = 0, maxTravelY = 0, maxTravelZ = 0;
    var poseSet = {}, interSet = {}, coupledSet = {}, visSamples = 0, totalSamples = 0;
    for (var i = 0; i < list.length; i++) {
      var t = list[i] && list[i].telemetry;
      if (!t) continue;
      totalSamples += t.samples;
      visSamples += t.visibleSamples;
      if (isFinite(t.maxX - t.minX)) maxTravelX = Math.max(maxTravelX, t.maxX - t.minX);
      if (isFinite(t.maxY - t.minY)) maxTravelY = Math.max(maxTravelY, t.maxY - t.minY);
      if (isFinite(t.maxZ - t.minZ)) maxTravelZ = Math.max(maxTravelZ, t.maxZ - t.minZ);
      Object.keys(t.posesSeen).forEach(function (k) { poseSet[k] = true; });
      Object.keys(t.interactionsUsed).forEach(function (k) { interSet[k] = true; });
      Object.keys(t.coupledInteractions || {}).forEach(function (k) { coupledSet[k] = true; });
    }
    return {
      ipCount: list.length,
      totalSamples: totalSamples,
      visibleSamples: visSamples,
      maxTravelX: Number(maxTravelX.toFixed(1)),
      maxTravelY: Number(maxTravelY.toFixed(1)),
      maxTravelZ: Number(maxTravelZ.toFixed(1)),
      maxTravelPx: Number(Math.hypot(maxTravelX, maxTravelY).toFixed(1)),
      uniquePoses: Object.keys(poseSet),
      interactionsUsed: Object.keys(interSet),
      interactionCount: Object.keys(interSet).length,
      coupledInteractions: Object.keys(coupledSet),
      coupledCount: Object.keys(coupledSet).length,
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
    var breath = state.settleStill ? 0 : Math.sin(t * 2.4) * 1.6;
    ctrl.inner.style.transform = flip ? 'scaleX(-1)' : 'none';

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

    // Live 4-state transparent lip-sync mouth update
    var anc = ctrl.anchors[pose];
    var mCode = state.mouthCode != null
      ? state.mouthCode
      : mouthCodeAtTime(ctrl.lipSync, state.globalT != null ? state.globalT : t, ctrl.fps);
    var mName = MOUTH_STATES[Math.max(0, Math.min(3, mCode))] || 'closed';
    var showMouth = anc && anc.mouthEnabled !== false && state.mouthEnabled !== false;
    var lipRatio = (anc && anc.upperLipRatio != null) ? Number(anc.upperLipRatio) : ctrl.upperLipRatio;
    var lipPctStr = (lipRatio * 100).toFixed(2) + '%';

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
      el.style.transformOrigin = '50% ' + lipPctStr;
      el.style.transform = 'translate(-50%, -' + lipPctStr + ') rotate(' + (anc.rotateDeg || 0) + 'deg)';
    });
  }

  // -------------------------------------------------------------------------
  // Legacy & v8.1 Interactive Primitives (100% backward compatible)
  // -------------------------------------------------------------------------
  function ipPushElement(ctrl, targetEl, u, opts) {
    opts = opts || {};
    var e = easeCinemaGlide(u);
    var dir = opts.dir || -1;
    var ipX = lerp(opts.ipX0 != null ? opts.ipX0 : 720, opts.ipX1 != null ? opts.ipX1 : 90, e);
    var ipTilt = Math.sin(clamp01(u) * Math.PI) * (dir * 6.5);
    setIPState(ctrl, opts.t || 0, Object.assign({}, opts.ipState || {}, {
      x: ipX, rot: ipTilt, globalT: opts.globalT, _interaction: 'ipPushElement', _coupled: true,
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
    var e = easeCinemaGlide(u);
    var reach = opts.reachPx || 680;
    if (edge === 'top') {
      var cy = lerp(-reach, 0, e);
      if (curtainEl) curtainEl.style.transform = 'translate3d(0, ' + cy.toFixed(1) + 'px, 0)';
      setIPState(ctrl, opts.t || 0, Object.assign({}, opts.ipState || {}, {
        pose: opts.pose || 'pose_window_peek',
        x: opts.x != null ? opts.x : 640,
        y: lerp(-960, opts.endY != null ? opts.endY : -220, e),
        globalT: opts.globalT, _interaction: 'ipPullCurtain', _coupled: true,
      }));
    } else {
      var by = lerp(reach, 0, e);
      if (curtainEl) curtainEl.style.transform = 'translate3d(0, ' + by.toFixed(1) + 'px, 0)';
      setIPState(ctrl, opts.t || 0, Object.assign({}, opts.ipState || {}, {
        x: opts.x != null ? opts.x : 120,
        y: lerp(420, 0, e),
        globalT: opts.globalT, _interaction: 'ipPullCurtain', _coupled: true,
      }));
    }
  }

  function ipDealPair(ctrl, leftEl, rightEl, u, opts) {
    opts = opts || {};
    var e = easeOutBack(u, 1.3);
    setIPState(ctrl, opts.t || 0, Object.assign({}, opts.ipState || {}, {
      pose: opts.pose || 'shrug_both_hands',
      x: opts.centerX != null ? opts.centerX : 680,
      scale: lerp(0.88, 1.0, clamp01(u * 2)),
      globalT: opts.globalT, _interaction: 'ipDealPair', _coupled: true,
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
    var e = easeCinemaGlide(u);
    var lean = (opts.leanPx != null ? opts.leanPx : 48) * e;
    setIPState(ctrl, opts.t || 0, Object.assign({}, opts.ipState || {}, {
      pose: opts.pose || 'pose_point',
      x: (opts.baseX != null ? opts.baseX : 40) + lean,
      scale: lerp(0.98, 1.05, e),
      globalT: opts.globalT, _interaction: 'ipPointHighlight', _coupled: true,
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
      globalT: opts.globalT, _interaction: 'ipImpactRecoil', _coupled: true,
    }));
    if (impactEl) {
      var se = easeOutBack(clamp01(u / 0.28), 1.5);
      impactEl.style.opacity = clamp01(u * 8).toFixed(3);
      impactEl.style.transform = 'scale(' + lerp(2.2, 1.0, se).toFixed(4) + ') rotate(-10deg)';
    }
  }

  function peekFromEdge(ctrl, t, t0, t1, opts) {
    opts = opts || {};
    var edge = opts.edge || 'right';
    var durIn = Math.max(0.22, Number(opts.durIn || 0.42));
    var durOut = Math.max(0.20, Number(opts.durOut || 0.36));
    var uIn = clamp01((t - t0) / durIn);
    var uOut = t1 != null ? clamp01((t1 - t) / durOut) : 1.0;
    var e = easeOutBack(uIn, 1.1) * easeCinemaGlide(uOut);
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
    var u = clamp01((t - t0) / Math.max(0.22, Number(dur || 0.56)));
    var e = easeCinemaGlide(u);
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
      _coupled: true,
    }));
    if (cardEl) {
      var cardDx = lerp(sign * travel, 0, e);
      var cardTilt = Math.sin(u * Math.PI) * (-sign * 2.8);
      cardEl.style.opacity = clamp01(u * 3.5).toFixed(3);
      cardEl.style.transform = 'translate3d(' + cardDx.toFixed(1) + 'px, 0, 0) rotate(' + cardTilt.toFixed(2) + 'deg)';
    }
  }

  function slideToTarget(ctrl, t, t0, t1, fromPos, toPos, opts) {
    opts = opts || {};
    fromPos = fromPos || { x: 1620, y: 1055, z: 0 };
    toPos = toPos || { x: 1280, y: 1055, z: 0 };
    var u = clamp01((t - t0) / Math.max(0.18, Number(t1 - t0)));
    var e = easeCinemaGlide(u);
    var x = lerp(fromPos.x, toPos.x, e);
    var y = lerp(fromPos.y, toPos.y, e);
    var z = lerp(fromPos.z != null ? fromPos.z : 0, toPos.z != null ? toPos.z : 0, e);
    var hopY = -Math.sin(u * Math.PI) * (opts.hopPx != null ? Number(opts.hopPx) : 22);
    var lean = Math.sin(u * Math.PI) * (toPos.x < fromPos.x ? -4.5 : 4.5);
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
    var dur = Math.max(0.28, Number(opts.dur || 0.62));
    var u = clamp01((t - tImpact) / dur);
    var k = t >= tImpact ? dampedRecoil(u, opts.decay || 4.8) : 0;
    var dir = opts.dirX != null ? Number(opts.dirX) : 1;
    var dist = opts.distPx != null ? Number(opts.distPx) : 72;
    var baseX = opts.baseX != null ? Number(opts.baseX) : (ctrl.layer ? ctrl.layer.x : 1620);
    var baseY = opts.baseY != null ? Number(opts.baseY) : (ctrl.layer ? ctrl.layer.y : 1055);
    setIPState(ctrl, t, Object.assign({}, opts.ipState || {}, {
      pose: (t >= tImpact && u < 0.85) ? (opts.shockPose || 'shocked_cheeks') : (opts.restPose || 'jaw_drop_awe'),
      x: baseX + dir * dist * k,
      y: baseY - Math.abs(k) * 20,
      rot: dir * 10.5 * k,
      scale: (opts.scale != null ? opts.scale : 0.78) * (1.0 - 0.08 * k),
      opacity: opts.opacity != null ? opts.opacity : 1.0,
      visible: true,
      globalT: opts.globalT != null ? opts.globalT : t,
      _interaction: 'recoilOnImpact',
      _coupled: true,
    }));
  }

  function exitClean(ctrl, t, t0, opts) {
    opts = opts || {};
    var dur = Math.max(0.20, Number(opts.dur || 0.42));
    var u = clamp01((t - t0) / dur);
    var e = easeCinemaGlide(u);
    var edge = opts.edge || 'right';
    var baseX = opts.baseX != null ? Number(opts.baseX) : (ctrl.layer ? ctrl.layer.x : 1620);
    var baseY = opts.baseY != null ? Number(opts.baseY) : (ctrl.layer ? ctrl.layer.y : 1055);
    var dist = opts.distPx != null ? Number(opts.distPx) : 440;
    var x = edge === 'right' ? lerp(baseX, baseX + dist, e) : (edge === 'left' ? lerp(baseX, baseX - dist, e) : baseX);
    var y = edge === 'bottom' ? lerp(baseY, baseY + dist, e) : baseY;
    var op = clamp01(1.0 - u * 1.25);
    setIPState(ctrl, t, Object.assign({}, opts.ipState || {}, {
      pose: opts.pose || ctrl.curPose || 'front',
      x: x, y: y,
      opacity: op,
      visible: op > 0.02,
      globalT: opts.globalT != null ? opts.globalT : t,
      _interaction: 'exitClean',
    }));
  }

  // -------------------------------------------------------------------------
  // v8.3.0 CAUSAL PHYSICAL-COUPLING INTERACTION PRIMITIVES (Anti-Mannequin!)
  // -------------------------------------------------------------------------

  /**
   * 1. `pullSwapPanel`: IP grabs the edge of `oldEl` and physically shoves/pulls it off-stage
   *    while yanking `newEl` into focus along the exact same force vector & tilt!
   */
  function pullSwapPanel(ctrl, oldEl, newEl, t, t0, dur, opts) {
    opts = opts || {};
    var u = clamp01((t - t0) / Math.max(0.28, Number(dur || 0.72)));
    var e = easeCinemaGlide(u);
    var dir = opts.dir != null ? Number(opts.dir) : -1; // -1: pull right->left; +1: left->right
    var span = opts.spanPx != null ? Number(opts.spanPx) : 1380;
    var ipX0 = opts.ipX0 != null ? Number(opts.ipX0) : (dir < 0 ? 1560 : 360);
    var ipX1 = opts.ipX1 != null ? Number(opts.ipX1) : (dir < 0 ? 320 : 1600);
    var ipY = opts.ipY != null ? Number(opts.ipY) : 980;
    var lean = Math.sin(u * Math.PI) * (dir * 11.5);
    var squash = 1.0 - Math.sin(u * Math.PI) * 0.05;

    setIPState(ctrl, t, Object.assign({}, opts.ipState || {}, {
      pose: opts.pose || 'pose_point',
      x: lerp(ipX0, ipX1, e),
      y: ipY - Math.sin(u * Math.PI) * 28,
      z: opts.z != null ? Number(opts.z) : (ctrl.layer ? ctrl.layer.z : 20),
      scale: (opts.scale != null ? Number(opts.scale) : 0.78) * squash,
      rot: lean,
      flip: opts.flip != null ? !!opts.flip : (dir < 0),
      opacity: opts.opacity != null ? Number(opts.opacity) : 1.0,
      visible: true,
      globalT: opts.globalT != null ? opts.globalT : t,
      _interaction: 'pullSwapPanel',
      _coupled: true,
    }));

    if (oldEl) {
      var oldDx = dir * span * e;
      var oldRot = Math.sin(u * Math.PI) * (dir * 5.2);
      var oldBlur = Math.sin(u * Math.PI) * 6.0;
      oldEl.style.transform = 'translate3d(' + oldDx.toFixed(1) + 'px, 0, 0) rotate(' + oldRot.toFixed(2) + 'deg) scale(' + (1 - 0.08 * e).toFixed(4) + ')';
      oldEl.style.opacity = clamp01(1.15 - e * 1.25).toFixed(3);
      oldEl.style.filter = oldBlur > 0.3 ? ('blur(' + oldBlur.toFixed(1) + 'px)') : 'none';
    }
    if (newEl) {
      var newDx = -dir * span * (1 - e);
      var newRot = Math.sin(u * Math.PI) * (dir * 3.8);
      newEl.style.transform = 'translate3d(' + newDx.toFixed(1) + 'px, 0, 0) rotate(' + newRot.toFixed(2) + 'deg)';
      newEl.style.opacity = clamp01(e * 1.65).toFixed(3);
    }
  }

  /**
   * 2. `rideBarOrChart`: IP physically perches on top of a live growing/crashing bar, chart peak,
   *    or hero text ledge — rising with upward spikes and tilting/panicking on sudden drops!
   */
  function rideBarOrChart(ctrl, barEl, t, heightPxNow, opts) {
    opts = opts || {};
    var baseBottomY = opts.baseBottomY != null ? Number(opts.baseBottomY) : 920;
    var barX = opts.barX != null ? Number(opts.barX) : 960;
    var hNow = Math.max(4, Number(heightPxNow || 0));
    var vel = Number(opts.velocity || 0); // positive = rising, negative = crashing!
    var topY = baseBottomY - hNow;

    if (barEl) {
      barEl.style.height = hNow.toFixed(1) + 'px';
    }
    var crashTilt = vel < -120 ? Math.max(-22, vel * 0.032) : (vel > 120 ? Math.min(8, vel * 0.012) : 0);
    var pose = vel < -140
      ? (opts.crashPose || 'shocked_cheeks')
      : (vel > 120 ? (opts.risePose || 'fist_pump_hype') : (opts.idlePose || 'pose_window_peek'));
    var footOffset = opts.footOffsetY != null ? Number(opts.footOffsetY) : 26;

    setIPState(ctrl, t, Object.assign({}, opts.ipState || {}, {
      pose: pose,
      x: barX + (opts.offsetX != null ? Number(opts.offsetX) : 0),
      y: topY + footOffset,
      z: opts.z != null ? Number(opts.z) : (ctrl.layer ? ctrl.layer.z : 15),
      scale: opts.scale != null ? Number(opts.scale) : 0.66,
      rot: crashTilt,
      flip: !!opts.flip,
      opacity: opts.opacity != null ? Number(opts.opacity) : 1.0,
      visible: true,
      globalT: opts.globalT != null ? opts.globalT : t,
      _interaction: 'rideBarOrChart',
      _coupled: true,
    }));
  }

  /**
   * 3. `magnifyingLensScan`: IP sweeps across a blurred document/code wall while the loupe center
   *    live-drives CSS `clip-path: circle(r at lx ly)` on a crisp zoomed-in `revealEl` layer
   *    (+ optional glass ring `lensRingEl`)!
   */
  function magnifyingLensScan(ctrl, revealEl, t, t0, t1, pathPts, opts) {
    opts = opts || {};
    var pts = (Array.isArray(pathPts) && pathPts.length >= 2)
      ? pathPts
      : [{ x: 520, y: 460 }, { x: 1360, y: 540 }];
    var u = clamp01((t - t0) / Math.max(0.25, Number(t1 - t0)));
    var e = easeCinemaGlide(u);
    var segF = e * (pts.length - 1);
    var i0 = Math.min(pts.length - 2, Math.floor(segF));
    var f = segF - i0;
    var lx = lerp(pts[i0].x, pts[i0 + 1].x, f);
    var ly = lerp(pts[i0].y, pts[i0 + 1].y, f);
    var lensR = opts.lensRadiusPx != null ? Number(opts.lensRadiusPx) : 135;
    // Offset from loupe lens center to IP bottom-center anchor (calibrated for `ip_magnifying_code`!)
    var ipOffX = opts.ipOffsetX != null ? Number(opts.ipOffsetX) : -148;
    var ipOffY = opts.ipOffsetY != null ? Number(opts.ipOffsetY) : 295;
    var flip = !!opts.flip;
    var effOffX = flip ? -ipOffX : ipOffX;

    setIPState(ctrl, t, Object.assign({}, opts.ipState || {}, {
      pose: opts.pose || 'ip_magnifying_code',
      x: lx + effOffX,
      y: ly + ipOffY,
      z: opts.z != null ? Number(opts.z) : (ctrl.layer ? ctrl.layer.z : 30),
      scale: opts.scale != null ? Number(opts.scale) : 0.76,
      rot: Math.sin(u * Math.PI * 2) * 3.5,
      flip: flip,
      opacity: opts.opacity != null ? Number(opts.opacity) : 1.0,
      visible: true,
      globalT: opts.globalT != null ? opts.globalT : t,
      _interaction: 'magnifyingLensScan',
      _coupled: true,
    }));

    if (revealEl) {
      var relX = lx - (opts.revealOriginX || 0);
      var relY = ly - (opts.revealOriginY || 0);
      revealEl.style.clipPath = 'circle(' + lensR.toFixed(1) + 'px at ' + relX.toFixed(1) + 'px ' + relY.toFixed(1) + 'px)';
      revealEl.style.opacity = '1';
    }
    if (opts.lensRingEl) {
      var ring = opts.lensRingEl;
      ring.style.left = (lx - lensR).toFixed(1) + 'px';
      ring.style.top = (ly - lensR).toFixed(1) + 'px';
      ring.style.width = (lensR * 2).toFixed(1) + 'px';
      ring.style.height = (lensR * 2).toFixed(1) + 'px';
      ring.style.opacity = '1';
    }
    return { lx: lx, ly: ly, lensR: lensR };
  }

  /**
   * 4. `slapScatterElements`: IP winds up and swipes/slaps myth text or cards on `tImpact` ->
   *    targets scatter outward along ballistic vectors while IP absorbs Newton's-3rd-law recoil!
   */
  function slapScatterElements(ctrl, targetEls, t, tImpact, opts) {
    opts = opts || {};
    var list = Array.isArray(targetEls) ? targetEls : (targetEls ? [targetEls] : []);
    var baseX = opts.baseX != null ? Number(opts.baseX) : 1380;
    var baseY = opts.baseY != null ? Number(opts.baseY) : 980;
    var dir = opts.dir != null ? Number(opts.dir) : -1; // -1: slap leftward
    var dt = t - tImpact;
    var ipX = baseX, ipRot = 0, ipScale = opts.scale != null ? Number(opts.scale) : 0.80;
    var pose = opts.prePose || 'cross_arms_no';

    if (dt < 0 && dt > -0.30) {
      // Crisp anticipation lean back before slap
      var uPre = clamp01((dt + 0.30) / 0.30);
      var ePre = Math.sin(uPre * Math.PI * 0.5);
      ipX = baseX - dir * 55 * ePre;
      ipRot = -dir * 8.0 * ePre;
    } else if (dt >= 0) {
      pose = opts.hitPose || 'fist_pump_hype';
      var uHit = clamp01(dt / Math.max(0.28, Number(opts.dur || 0.65)));
      var kStrike = dampedRecoil(uHit, 4.6);
      ipX = baseX + dir * 110 * kStrike;
      ipRot = dir * 12.0 * kStrike;
      ipScale *= (1.0 + 0.06 * kStrike);
    }

    setIPState(ctrl, t, Object.assign({}, opts.ipState || {}, {
      pose: pose,
      x: ipX,
      y: baseY,
      z: opts.z != null ? Number(opts.z) : (ctrl.layer ? ctrl.layer.z : 25),
      scale: ipScale,
      rot: ipRot,
      flip: opts.flip != null ? !!opts.flip : (dir < 0),
      opacity: opts.opacity != null ? Number(opts.opacity) : 1.0,
      visible: true,
      globalT: opts.globalT != null ? opts.globalT : t,
      _interaction: 'slapScatterElements',
      _coupled: true,
    }));

    var scatterDur = Math.max(0.35, Number(opts.scatterDur || 0.72));
    var uSc = dt >= 0 ? easeOutExpo(clamp01(dt / scatterDur)) : 0;
    for (var i = 0; i < list.length; i++) {
      var el = list[i];
      if (!el) continue;
      if (dt < 0) {
        el.style.transform = 'translate3d(0, 0, 0) rotate(0deg)';
        el.style.opacity = '1';
      } else {
        var spreadY = (i - (list.length - 1) * 0.5) * 190 - 90;
        var dx = dir * (680 + (i % 3) * 160) * uSc;
        var dy = spreadY * uSc + 260 * uSc * uSc;
        var rotDeg = dir * (24 + i * 17) * uSc;
        el.style.transform = 'translate3d(' + dx.toFixed(1) + 'px, ' + dy.toFixed(1) + 'px, 0) rotate(' + rotDeg.toFixed(1) + 'deg) scale(' + (1 - 0.25 * uSc).toFixed(3) + ')';
        el.style.opacity = clamp01(1.15 - uSc * 1.25).toFixed(3);
      }
    }
  }

  /**
   * 5. `peelCurtainReveal`: IP grabs a top or side curtain edge and physically pulls it across
   *    the viewport to wipe cleanly into the next beat/world!
   */
  function peelCurtainReveal(ctrl, curtainEl, t, t0, dur, opts) {
    opts = opts || {};
    var u = clamp01((t - t0) / Math.max(0.28, Number(dur || 0.75)));
    var e = easeCinemaGlide(u);
    var edge = opts.edge || 'top';
    var reach = opts.reachPx != null ? Number(opts.reachPx) : 1120;
    var camNow = (ctrl && ctrl.camera && typeof ctrl.camera.evalCameraAt === 'function')
      ? ctrl.camera.evalCameraAt(t)
      : { x: 960, y: 540 };

    if (edge === 'top') {
      var curY = lerp(-reach, 0, e);
      if (curtainEl) {
        curtainEl.style.transform = 'translate3d(0, ' + curY.toFixed(1) + 'px, 0)';
        curtainEl.style.opacity = '1';
      }
      var y0 = opts.yStart != null ? Number(opts.yStart) : (camNow.y - 460);
      var y1 = opts.yEnd != null ? Number(opts.yEnd) : (camNow.y + 620);
      setIPState(ctrl, t, Object.assign({}, opts.ipState || {}, {
        pose: opts.pose || 'pose_window_peek',
        x: opts.x != null ? Number(opts.x) : camNow.x,
        y: lerp(y0, y1, e),
        z: opts.z != null ? Number(opts.z) : (ctrl.layer ? ctrl.layer.z : 140),
        scale: opts.scale != null ? Number(opts.scale) : 0.85,
        rot: Math.sin(u * Math.PI) * 4.0,
        mouthEnabled: false,
        opacity: clamp01(u * 6.0),
        visible: t >= t0 - 0.02,
        globalT: opts.globalT != null ? opts.globalT : t,
        _interaction: 'peelCurtainReveal',
        _coupled: true,
      }));
    } else {
      var sign = edge === 'left' ? -1 : 1;
      var curX = lerp(sign * 1960, 0, e);
      if (curtainEl) {
        curtainEl.style.transform = 'translate3d(' + curX.toFixed(1) + 'px, 0, 0)';
        curtainEl.style.opacity = '1';
      }
      var x0 = opts.xStart != null ? Number(opts.xStart) : (camNow.x + sign * 980);
      var x1 = opts.xEnd != null ? Number(opts.xEnd) : (camNow.x - sign * 840);
      setIPState(ctrl, t, Object.assign({}, opts.ipState || {}, {
        pose: opts.pose || 'pose_point',
        x: lerp(x0, x1, e),
        y: opts.y != null ? Number(opts.y) : (camNow.y + 440),
        z: opts.z != null ? Number(opts.z) : (ctrl.layer ? ctrl.layer.z : 140),
        scale: opts.scale != null ? Number(opts.scale) : 0.80,
        rot: -sign * Math.sin(u * Math.PI) * 9.0,
        flip: sign > 0,
        opacity: clamp01(u * 6.0),
        visible: t >= t0 - 0.02,
        globalT: opts.globalT != null ? opts.globalT : t,
        _interaction: 'peelCurtainReveal',
        _coupled: true,
      }));
    }
  }

  /**
   * 6. `liftHeroProp`: IP physically hoists a hero stat badge or 2D prop upward into center spotlight
   *    with weighted easing & subtle spring settle!
   */
  function liftHeroProp(ctrl, propEl, t, t0, dur, opts) {
    opts = opts || {};
    var u = clamp01((t - t0) / Math.max(0.28, Number(dur || 0.65)));
    var e = easeOutBack(u, 1.05);
    var x = opts.x != null ? Number(opts.x) : 960;
    var ipY0 = opts.ipY0 != null ? Number(opts.ipY0) : 1380;
    var ipY1 = opts.ipY1 != null ? Number(opts.ipY1) : 1020;
    var propRise = opts.propRisePx != null ? Number(opts.propRisePx) : 360;

    setIPState(ctrl, t, Object.assign({}, opts.ipState || {}, {
      pose: opts.pose || 'arms_open_welcome',
      x: x,
      y: lerp(ipY0, ipY1, e),
      z: opts.z != null ? Number(opts.z) : (ctrl.layer ? ctrl.layer.z : 15),
      scale: lerp(0.84, opts.scale != null ? Number(opts.scale) : 0.80, clamp01(u)),
      rot: Math.sin(u * Math.PI) * -3.5,
      opacity: clamp01(u * 4.5),
      visible: t >= t0 - 0.02,
      globalT: opts.globalT != null ? opts.globalT : t,
      _interaction: 'liftHeroProp',
      _coupled: true,
    }));

    if (propEl) {
      var pdy = lerp(propRise, 0, e);
      var psc = lerp(0.76, 1.0, e);
      propEl.style.transform = 'translate3d(0, ' + pdy.toFixed(1) + 'px, 0) scale(' + psc.toFixed(4) + ')';
      propEl.style.opacity = clamp01(u * 3.8).toFixed(3);
    }
  }

  root.StageIPBridge = {
    DEFAULT_ANCHORS: DEFAULT_ANCHORS,
    DEFAULT_UPPER_LIP_RATIO: DEFAULT_UPPER_LIP_RATIO,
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
    // v8.3.0 Causal Physical-Coupling Primitives
    pullSwapPanel: pullSwapPanel,
    rideBarOrChart: rideBarOrChart,
    magnifyingLensScan: magnifyingLensScan,
    slapScatterElements: slapScatterElements,
    peelCurtainReveal: peelCurtainReveal,
    liftHeroProp: liftHeroProp,
    // Legacy helpers
    ipPushElement: ipPushElement,
    ipPullCurtain: ipPullCurtain,
    ipDealPair: ipDealPair,
    ipPointHighlight: ipPointHighlight,
    ipImpactRecoil: ipImpactRecoil,
  };
})(typeof window !== 'undefined' ? window : globalThis);
