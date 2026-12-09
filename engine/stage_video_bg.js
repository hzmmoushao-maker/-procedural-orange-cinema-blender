/**
 * Deterministic Video-as-2.5D-Canvas Background Surface Driver (`StageVideoBg`, v8.3.0)
 *
 * Liberates `video_real` scenes from flat Python text-over-video plates!
 * Treats real footage as a first-class background canvas surface inside any HTML5 +
 * `CinemaCamera25D` + `KineticType` + `StageIPBridge` 2.5D stage (on equal footing with
 * `paper` and `noir` surfaces) so video scenes get full SVG data streams, dynamic spotlights,
 * tactile 2D props, multi-depth Z parallax, and causal IP interactions.
 *
 * Pre-extract graded frames via `stage2d_and_ip.extract_video_frames_for_stage(...)`, then:
 *   var vbg = StageVideoBg.mount(viewportEl, {
 *     dir: '../video_frames/sc04', count: 605, fps: 30, t0: 42.32, scrim: 'cinema_scrim'
 *   });
 *   // Inside window.renderAt(t):
 *   vbg.setTime(t);
 */
(function (root) {
  'use strict';

  function padNum(n, width) {
    var s = String(Math.max(0, Math.floor(n)));
    while (s.length < width) s = '0' + s;
    return s;
  }

  function formatPattern(pattern, idx) {
    return String(pattern || 'f_{04d}.jpg').replace(/\{0(\d+)d\}/g, function (_, w) {
      return padNum(idx, parseInt(w, 10) || 4);
    });
  }

  function mount(container, opts) {
    opts = opts || {};
    var wrap = document.createElement('div');
    wrap.className = 'stage-video-bg';
    Object.assign(wrap.style, {
      position: 'absolute',
      inset: '0',
      width: '100%',
      height: '100%',
      overflow: 'hidden',
      zIndex: String(opts.zIndex != null ? opts.zIndex : 0),
      pointerEvents: 'none',
      background: '#08090C',
    });

    var img = document.createElement('img');
    Object.assign(img.style, {
      position: 'absolute',
      inset: '0',
      width: '100%',
      height: '100%',
      objectFit: 'cover',
      display: 'block',
      userSelect: 'none',
    });
    if (opts.filter) {
      img.style.filter = String(opts.filter);
    }
    wrap.appendChild(img);

    // Optional optical scrim / vignette overlay (when frames were extracted `raw`)
    var scrimMode = opts.scrim || 'none';
    var scrimEl = null;
    if (scrimMode && scrimMode !== 'none') {
      scrimEl = document.createElement('div');
      var bgCss = 'none';
      if (scrimMode === 'cinema_scrim') {
        bgCss = 'radial-gradient(ellipse at 50% 48%, rgba(8,9,12,0.52) 0%, rgba(8,9,12,0.78) 100%)';
      } else if (scrimMode === 'editorial_dim') {
        bgCss = 'radial-gradient(ellipse at 50% 48%, rgba(8,9,12,0.28) 0%, rgba(8,9,12,0.58) 100%)';
      } else if (scrimMode === 'subtle_vignette') {
        bgCss = 'radial-gradient(ellipse at 50% 50%, rgba(8,9,12,0.0) 45%, rgba(8,9,12,0.48) 100%)';
      }
      Object.assign(scrimEl.style, {
        position: 'absolute',
        inset: '0',
        background: bgCss,
        pointerEvents: 'none',
      });
      wrap.appendChild(scrimEl);
    }

    if (container.firstChild) {
      container.insertBefore(wrap, container.firstChild);
    } else {
      container.appendChild(wrap);
    }

    var clips = Array.isArray(opts.clips) && opts.clips.length
      ? opts.clips
      : [{
          t0: opts.t0 != null ? Number(opts.t0) : 0.0,
          t1: opts.t1 != null ? Number(opts.t1) : 1e9,
          dir: String(opts.dir || '').replace(/\/+$/, ''),
          pattern: opts.pattern || 'f_{04d}.jpg',
          count: Math.max(1, Number(opts.count || 1)),
          fps: Number(opts.fps || 30),
          loop: opts.loop !== false,
          speed: Number(opts.speed || 1.0),
        }];

    var lastSrc = '';

    function resolveClip(t) {
      for (var i = clips.length - 1; i >= 0; i--) {
        if (t >= Number(clips[i].t0 || 0) - 1e-4) return clips[i];
      }
      return clips[0];
    }

    function setTime(t) {
      var c = resolveClip(Number(t || 0));
      var localT = Math.max(0, Number(t || 0) - Number(c.t0 || 0));
      var fps = Number(c.fps || 30);
      var speed = Number(c.speed || 1.0);
      var cnt = Math.max(1, Number(c.count || 1));
      var idx = Math.round(localT * fps * speed);
      if (c.loop !== false) {
        idx = ((idx % cnt) + cnt) % cnt;
      } else {
        idx = Math.max(0, Math.min(cnt - 1, idx));
      }
      var base = String(c.dir || '').replace(/\/+$/, '');
      var fname = formatPattern(c.pattern || 'f_{04d}.jpg', idx);
      var src = base ? (base + '/' + fname) : fname;
      if (src !== lastSrc) {
        img.src = src;
        lastSrc = src;
      }
      return src;
    }

    function setOpacity(op) {
      wrap.style.opacity = String(Math.max(0, Math.min(1, Number(op))));
    }

    function setFilter(cssFilter) {
      img.style.filter = String(cssFilter || 'none');
    }

    setTime(opts.t0 != null ? Number(opts.t0) : 0);

    return {
      wrap: wrap,
      img: img,
      scrimEl: scrimEl,
      setTime: setTime,
      setOpacity: setOpacity,
      setFilter: setFilter,
    };
  }

  root.StageVideoBg = {
    mount: mount,
  };
})(typeof window !== 'undefined' ? window : globalThis);
