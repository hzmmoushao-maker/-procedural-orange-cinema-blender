#!/usr/bin/env python3
"""Pre-Render 2.5D Stage Compiler & Hard Choreography Auditor (v8.0.0 — Playwright Chromium).

RUNS BEFORE RENDERING ANY 2D/2.5D STAGE VIDEO TO BLOCK ROOT-CAUSE 2.5D FAILURE MODES
(WITHOUT PERVERSE ZOOM/FOCUS QUOTAS!):
  1. `anti_conveyor_pan`         — Blocks ONLY dumb 1D horizontal PPT slide conveyors
                                   (`travel_moves >= 2 and h_only_ratio > 0.75 and zoom_range < 0.12 and focus_z_range < 40.0`).
                                   Motivated locked-hold diagrams and intentional pans with zoom/focus/Z-depth PASS cleanly!
  2. `no_drunk_camera`           — Reads `drunkReversalCount`, `teleportCount`, `maxUnmotivatedRollDeg`, `breathPx`
                                   (with deterministic fallback computed via `cam.evalCameraAt` for older `camera_25d.js`).
                                   FAILS on `drunkReversals > 0`, `teleports > 0`, `maxRoll > 3.0`, or `breathPx > 1.2`.
  3. `ip_free_no_dead_screen`    — Hides IP & subtitles; inspects PURE stage frames! Honors rock-steady locked holds
                                   (`breathPx = 0`) when internal diagrams/props/SVG genuinely evolve
                                   (`mean(|g1 - g0| > 16) >= 0.003` OR peak 16x9 block diff `>= 14.0`).
  4. `zero_early_spoiler`        — Verifies every `WordSync`/`KineticType` cued element stays strictly invisible before
                                   its spoken timestamp (`t0 - 0.35s`) and appears cleanly on beat.
  5. `font_and_framing_hygiene`  — Awaits `document.fonts.ready`; excludes IP/subtitles/bleed/decorative/focus-dim nodes;
                                   blocks broken `@font-face`, pure-Latin fonts on CJK without CJK fallback,
                                   blurred foreground hero text (`> 1.4px` over `>= 2` settled samples), and
                                   clipped settled foreground hero text past `1920x1080`.
  6. `storyboard_contract_match` — Cross-checks `storyboard_spec.json` promises (`CLOSEUP`, `EXTREME_CLOSE`, `WIDE`,
                                   `Z-Dive`, `Occlusion`, `Rack Focus`) ONLY when promised in `storyboard_spec.json`!

Usage:
  python3 scripts/audit_stage_25d.py build/stages/scene02.html \
      --t0 10.30 --t1 34.05 \
      --storyboard build/storyboard_spec.json --scene-id "SCENE 02"
  python3 scripts/audit_stage_25d.py --self-test
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import re
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Optional

import cv2
import numpy as np
from playwright.sync_api import sync_playwright

SKILL_ROOT = Path(__file__).resolve().parent.parent

_HARDCODED_CUE_RE = re.compile(
    r"""(?:var|let|const)\s+(CUE_[A-Za-z0-9_]+)\s*=\s*([0-9]+(?:\.[0-9]+)?)\s*;""",
    re.MULTILINE,
)

_LAYER_STATE_SAMPLE_JS = """(t) => {
  window.renderAt(t);
  const cam = window.__CINEMA_CAM__;
  if (!cam || !Array.isArray(cam.layers)) return [];
  const bgPat = /(bleed|aura|reticle|grid|bg|rain|code|backdrop|decor|vignette)/i;
  const out = [];
  for (let i = 0; i < cam.layers.length; i++) {
    const l = cam.layers[i];
    if (!l || !l.el || l.isIP || l.role === 'occluder') continue;
    const idCls = String(l.el.id || '') + ' ' + String(l.el.className || '');
    if (bgPat.test(idCls)) continue;
    if (Number(l.z || 0) <= -200 && l.depthDim === false) continue;
    const cs = getComputedStyle(l.el);
    const elOp = parseFloat(cs.opacity || '1');
    const lOp = l.opacity != null ? Number(l.opacity) : 1.0;
    const vis = l.visible !== false && cs.display !== 'none' && cs.visibility !== 'hidden';
    const effOp = vis ? Math.min(elOp, lOp) : 0.0;
    const r = l.el.getBoundingClientRect();
    out.push({
      idx: i,
      id: l.el.id || ('layer_' + i),
      x: Number(l.x || 0),
      y: Number(l.y || 0),
      z: Number(l.z || 0),
      op: Number(effOp.toFixed(3)),
      w: Math.round(r.width || l.el.offsetWidth || 0),
      h: Math.round(r.height || l.el.offsetHeight || 0),
    });
  }
  return out;
}"""


def _find_chrome_executable() -> Optional[str]:
    candidates = [
        os.environ.get("CHROME_BIN", ""),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    ]
    for c in candidates:
        if c and Path(c).exists():
            return c
    for hit in sorted(
        glob.glob(str(Path.home() / "Library/Caches/ms-playwright/chromium*/**/chrome*"), recursive=True),
        reverse=True,
    ):
        p = Path(hit)
        if p.is_file() and os.access(p, os.X_OK) and p.name in (
            "chrome-headless-shell",
            "Google Chrome for Testing",
            "chrome",
        ):
            return str(p)
    return None


def _decode_gray(png_or_jpg_bytes: bytes) -> np.ndarray:
    arr = np.frombuffer(png_or_jpg_bytes, dtype=np.uint8)
    bgr = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    small = cv2.resize(bgr, (320, 180), interpolation=cv2.INTER_AREA)
    return cv2.cvtColor(small, cv2.COLOR_BGR2GRAY).astype(np.float32)


def _has_local_stage_activity(g0: np.ndarray, g1: np.ndarray, gm: Optional[np.ndarray] = None) -> bool:
    """Return True ONLY when internal props/diagrams/SVG show genuine visible evolution on a locked stage.
    v8.2.0: Tightened so tiny cursor blinks / 1-block flickers (0.3%) can NEVER excuse 5-10s dead static holds!"""
    pairs = [(g0, g1)]
    if gm is not None:
        pairs.append((g0, gm))
        pairs.append((gm, g1))
    for a, b in pairs:
        diff = np.abs(b - a)
        changed_frac = float(np.mean(diff > 16.0))
        # 320x180 divides cleanly into 16x9 blocks of 20x20 pixels each
        h, w = diff.shape
        bh, bw = h // 9, w // 16
        if bh > 0 and bw > 0:
            blocks = diff[: bh * 9, : bw * 16].reshape(9, bh, 16, bw).mean(axis=(1, 3))
            active_blocks = int(np.count_nonzero(blocks >= 14.0))
        else:
            active_blocks = 3 if float(np.mean(diff)) >= 14.0 else 0
        if changed_frac >= 0.012 or active_blocks >= 3:
            return True
    return False


_FALLBACK_DRUNK_JS = """([s0, s1, tel]) => {
  const cam = window.__CINEMA_CAM__;
  const clamp01 = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x);

  function evalRaw(t) {
    const shots = Array.isArray(cam.shots) ? cam.shots.slice().sort((a, b) => a.t0 - b.t0) : [];
    if (!shots.length) return cam.evalCameraAt(t);
    let active = shots[0];
    for (let i = 0; i < shots.length; i++) {
      if (t >= shots[i].t0) active = shots[i];
    }
    const span = Math.max(1e-4, active.t1 - active.t0);
    const u = clamp01((t - active.t0) / span);
    return Object.assign({}, active.eval(u));
  }

  const hasDrunkField = tel && tel.drunkReversalCount != null;
  const hasTeleField = tel && tel.teleportCount != null;
  const hasRollField = tel && tel.maxUnmotivatedRollDeg != null;
  const hasBreathField = tel && tel.breathPx != null;

  if (hasDrunkField && hasTeleField && hasRollField && hasBreathField) {
    return {
      drunkReversalCount: Number(tel.drunkReversalCount),
      teleportCount: Number(tel.teleportCount),
      maxUnmotivatedRollDeg: Number(tel.maxUnmotivatedRollDeg),
      breathPx: Number(tel.breathPx),
      source: 'telemetry',
    };
  }

  const dt = 0.05;
  const samples = [];
  for (let t = s0; t <= s1 + 1e-6; t += dt) {
    const tc = Math.min(s1, t);
    const ev = cam.evalCameraAt(tc);
    const raw = evalRaw(tc);
    samples.push({ t: tc, ev, raw });
  }

  // 1. Estimate ambient breathPx (comparing evalCameraAt vs shot raw state; p85 suppresses short <0.26s impacts)
  let estBreath = 0.0;
  if (hasBreathField) {
    estBreath = Number(tel.breathPx);
  } else {
    const res = [];
    for (const s of samples) {
      res.push(Math.max(Math.abs((s.ev.y || 0) - (s.raw.y || 0)), Math.abs((s.ev.x || 0) - (s.raw.x || 0))));
    }
    res.sort((a, b) => a - b);
    if (res.length) {
      const med = res[Math.floor(res.length * 0.5)];
      const p85 = res[Math.min(res.length - 1, Math.floor(res.length * 0.85))];
      estBreath = med > 0.05 ? Number((p85 / 0.96).toFixed(3)) : 0.0;
    }
  }

  // 2. Teleport detection (discontinuous jump across a 2ms window at shot boundaries or sudden steps)
  let teleports = hasTeleField ? Number(tel.teleportCount) : 0;
  if (!hasTeleField) {
    const checkedTimes = new Set();
    const checkBoundary = (tb) => {
      if (tb <= s0 + 0.01 || tb >= s1 - 0.01) return;
      const key = tb.toFixed(3);
      if (checkedTimes.has(key)) return;
      checkedTimes.add(key);
      const a = evalRaw(tb - 0.002);
      const b = evalRaw(tb + 0.002);
      const dx = Math.abs((b.x || 0) - (a.x || 0));
      const dy = Math.abs((b.y || 0) - (a.y || 0));
      const dz = Math.abs((b.z || 0) - (a.z || 0));
      const dZoom = Math.abs((b.zoom || 1) - (a.zoom || 1));
      if (dx > 80 || dy > 80 || dz > 80 || dZoom > 0.25) teleports++;
    };
    for (const sh of (cam.shots || [])) checkBoundary(Number(sh.t0));
    for (let i = 1; i < samples.length; i++) {
      const a = samples[i - 1].ev, b = samples[i].ev;
      if (Math.hypot((b.x || 0) - (a.x || 0), (b.y || 0) - (a.y || 0)) > 140) {
        const tm = 0.5 * (samples[i - 1].t + samples[i].t);
        const c0 = cam.evalCameraAt(Math.max(s0, tm - 0.002));
        const c1 = cam.evalCameraAt(Math.min(s1, tm + 0.002));
        if (Math.hypot((c1.x || 0) - (c0.x || 0), (c1.y || 0) - (c0.y || 0)) > 80) {
          checkBoundary(tm);
        }
      }
    }
  }

  // 3. Unmotivated roll detection
  let maxRoll = hasRollField ? Number(tel.maxUnmotivatedRollDeg) : 0.0;
  if (!hasRollField) {
    for (let i = 0; i < samples.length; i++) {
      const s = samples[i];
      const absR = Math.abs(s.ev.roll || 0);
      if (absR <= 0.01) continue;
      const prev = samples[Math.max(0, i - 1)].raw;
      const next = samples[Math.min(samples.length - 1, i + 1)].raw;
      const dts = Math.max(1e-3, samples[Math.min(samples.length - 1, i + 1)].t - samples[Math.max(0, i - 1)].t);
      const speed = Math.hypot((next.x - prev.x) / dts, (next.y - prev.y) / dts, ((next.z || 0) - (prev.z || 0)) / dts);
      // Unmotivated roll: any roll during slow/stationary camera (<220 px/s), or excessive banking > 4.0 deg mid-whip
      if (speed < 220 || absR > 4.0) {
        if (absR > maxRoll) maxRoll = absR;
      }
    }
  }

  // 4. Drunk reversal detection on smooth trajectory (ignoring tiny breath/impact & initial anticipation pullback)
  let drunkReversals = hasDrunkField ? Number(tel.drunkReversalCount) : 0;
  if (!hasDrunkField && samples.length >= 6) {
    const extractAxisReversals = (vals, minLegPx, maxGapHoldS) => {
      const legs = [];
      let curDir = 0, acc = 0, legStartT = samples[0].t, lastMoveT = samples[0].t;
      for (let i = 1; i < samples.length; i++) {
        const dv = vals[i] - vals[i - 1];
        if (Math.abs(dv) < 0.8) continue;
        const d = dv > 0 ? 1 : -1;
        if (d === curDir) {
          acc += dv;
          lastMoveT = samples[i].t;
        } else {
          if (curDir !== 0 && Math.abs(acc) >= minLegPx) {
            legs.push({ dir: curDir, disp: acc, t0: legStartT, t1: lastMoveT });
          }
          curDir = d;
          acc = dv;
          legStartT = samples[i - 1].t;
          lastMoveT = samples[i].t;
        }
      }
      if (curDir !== 0 && Math.abs(acc) >= minLegPx) {
        legs.push({ dir: curDir, disp: acc, t0: legStartT, t1: lastMoveT });
      }
      let rev = 0;
      for (let k = 1; k < legs.length; k++) {
        const prev = legs[k - 1], cur = legs[k];
        if (prev.dir === cur.dir) continue;
        const pauseS = cur.t0 - prev.t1;
        const prevDur = prev.t1 - prev.t0;
        const curDur = cur.t1 - cur.t0;
        // Skip gentle single-shot anticipation pullback (short <0.35s small pullback followed by >=3x larger main move)
        if (prevDur <= 0.35 && Math.abs(cur.disp) >= Math.abs(prev.disp) * 3.0) continue;
        // Skip tiny damped overshoot settle tail (< 12% of preceding main leg)
        if (curDur <= 0.45 && Math.abs(cur.disp) <= Math.abs(prev.disp) * 0.14) continue;
        // Rapid reversal without deliberate station pause OR repeated oscillatory ping-pong
        if (pauseS < maxGapHoldS && Math.abs(cur.disp) >= minLegPx && Math.abs(prev.disp) >= minLegPx) {
          rev++;
        }
      }
      return rev;
    };
    const xs = samples.map((s) => s.raw.x || 0);
    const ys = samples.map((s) => s.raw.y || 0);
    drunkReversals = extractAxisReversals(xs, 24.0, 0.8) + extractAxisReversals(ys, 24.0, 0.8);
  }

  return {
    drunkReversalCount: drunkReversals,
    teleportCount: teleports,
    maxUnmotivatedRollDeg: Number(maxRoll.toFixed(2)),
    breathPx: Number(estBreath.toFixed(3)),
    source: 'fallback_evalCameraAt',
  };
}"""


_FONT_HYGIENE_SAMPLE_JS = """([t, idx]) => {
  window.renderAt(t);
  const cams = window.__CINEMA_CAMS__ || (window.__CINEMA_CAM__ ? [window.__CINEMA_CAM__] : []);
  const layerMap = new Map();
  let camSpeed = 0;
  for (const c of cams) {
    if (!c) continue;
    for (const L of (c.layers || [])) {
      if (L && L.el) layerMap.set(L.el, L);
    }
    if (typeof c.evalCameraAt === 'function') {
      const a = c.evalCameraAt(Math.max(0, t - 0.03));
      const b = c.evalCameraAt(t + 0.03);
      camSpeed = Math.max(
        camSpeed,
        Math.hypot(
          ((b.x || 0) - (a.x || 0)) / 0.06,
          ((b.y || 0) - (a.y || 0)) / 0.06,
          (((b.zoom || 1) - (a.zoom || 1)) / 0.06) * 620,
          (((b.z || 0) - (a.z || 0)) / 0.06) * 1.4
        )
      );
    }
  }
  const isFastMove = camSpeed > 220;

  const EXCLUDE_SEL = '.stage-ip-host, [data-stage-ip="1"], [class*="hud-sub"], #hudSub, #hud-sub, .ed-bleed-word, [data-decorative="1"], [aria-hidden="true"], .ed-focus-dim';
  const PURE_LATIN_RE = /(baskerville|cochin|pt\\s*mono|menlo|courier)/i;
  const CJK_FALLBACK_RE = /(pingfang|songti|heiti|hiragino|noto|houzun|smileysans|editorialsans|yahei|simsun|simhei|kaiti|fangsong|source\\s*han|sc\\b|tc\\b|cjk|stsong|stheiti|stkaiti|dingtalk|ibm\\s*plex\\s*sans\\s*sc|glow)/i;
  const HAS_CJK_RE = /[\\u4e00-\\u9fff\\u3400-\\u4dbf]/;

  function parseBlurPx(filterStr) {
    if (!filterStr || filterStr === 'none') return 0;
    let total = 0;
    const re = /blur\\(([-0-9.]+)px\\)/gi;
    let m;
    while ((m = re.exec(filterStr)) !== null) {
      total += parseFloat(m[1]) || 0;
    }
    return total;
  }

  // Gather candidate text elements (avoiding duplicate parent+child reporting & collapsing KineticType .kt-mask containers)
  const candidates = [];
  const all = document.querySelectorAll('body *');
  for (const el of all) {
    const tag = el.tagName;
    if (tag === 'SCRIPT' || tag === 'STYLE' || tag === 'NOSCRIPT') continue;
    if (el.closest(EXCLUDE_SEL)) continue;
    if (el.classList.contains('kt-mask') || el.classList.contains('kt-tok')) continue;

    let isTextTarget = false;
    if (el.dataset && el.dataset.ktPrepared === '1') {
      isTextTarget = true;
    } else {
      for (const ch of el.childNodes) {
        if (ch.nodeType === 3 && ch.nodeValue && ch.nodeValue.trim().length > 0) {
          isTextTarget = true;
          break;
        }
      }
    }
    if (!isTextTarget) continue;

    const text = (el.dataset && el.dataset.ktFullText) ? el.dataset.ktFullText : (el.textContent || '').trim();
    if (!text) continue;

    // Walk ancestor chain for visibility, effective opacity, cumulative blur, layer metadata, cueT
    let cur = el;
    let visible = true;
    let effOp = 1.0;
    let effBlur = 0.0;
    let layerZ = 0;
    let layerInfo = null;
    let cueT = null;
    while (cur && cur.nodeType === 1) {
      const cs = getComputedStyle(cur);
      if (cs.display === 'none' || cs.visibility === 'hidden') {
        visible = false;
        break;
      }
      effOp *= parseFloat(cs.opacity || '1');
      effBlur += parseBlurPx(cs.filter);
      if (!layerInfo && layerMap.has(cur)) {
        layerInfo = layerMap.get(cur);
        layerZ = Number(layerInfo.z || 0);
      }
      if (cueT === null && cur.dataset && cur.dataset.cueT != null) {
        const parsed = Number(cur.dataset.cueT);
        if (!isNaN(parsed)) cueT = parsed;
      }
      cur = cur.parentElement;
    }
    if (!visible) continue;
    if (layerInfo && (layerInfo.isIP || layerInfo.role === 'occluder')) continue;
    if (cueT === null && Array.isArray(window.__WORD_CUES__)) {
      for (const wc of window.__WORD_CUES__) {
        if (wc && (wc.el === el || wc.el.contains(el))) {
          cueT = Number(wc.t0);
          break;
        }
      }
    }

    const csEl = getComputedStyle(el);
    const fontSize = parseFloat(csEl.fontSize || '0');
    const fontFamily = csEl.fontFamily || '';
    const r = el.getBoundingClientRect();
    const intersects = r.right > 0 && r.left < 1920 && r.bottom > 0 && r.top < 1080 && r.width > 1 && r.height > 1;
    const isHero = fontSize >= 48 && effOp >= 0.85 && layerZ >= -400 && layerZ <= 100;
    const isSettled = !isFastMove && (cueT === null || (t - cueT) >= 0.35);

    if (!el.dataset.auditUid) {
      window.__AUDIT_UID_SEQ__ = (window.__AUDIT_UID_SEQ__ || 0) + 1;
      el.dataset.auditUid = 'u' + window.__AUDIT_UID_SEQ__;
    }

    const hasCjk = HAS_CJK_RE.test(text);
    const pureLatinNoFallback = hasCjk && PURE_LATIN_RE.test(fontFamily) && !CJK_FALLBACK_RE.test(fontFamily);

    candidates.push({
      uid: el.dataset.auditUid,
      label: (el.id || text).slice(0, 28),
      fontSize: Number(fontSize.toFixed(1)),
      fontFamily: fontFamily,
      pureLatinNoFallback,
      effOp: Number(effOp.toFixed(3)),
      effBlur: Number(effBlur.toFixed(2)),
      layerZ,
      intersects,
      isHero,
      isSettled,
      clipped: intersects && (r.top < -8 || r.left < -8 || r.right > 1928 || r.bottom > 1088),
      rect: { top: Math.round(r.top), left: Math.round(r.left), right: Math.round(r.right), bottom: Math.round(r.bottom) },
    });
  }

  return { t, isFastMove, camSpeed: Math.round(camSpeed), candidates };
}"""


def audit_stage(
    html_path: Path,
    t0: Optional[float] = None,
    t1: Optional[float] = None,
    storyboard_path: Optional[Path] = None,
    scene_id: Optional[str] = None,
    step_s: float = 0.45,
    stall_window_s: float = 1.8,
) -> dict:
    html_path = html_path.resolve()
    if not html_path.exists():
        raise FileNotFoundError(f"2.5D stage HTML not found: {html_path}")

    with sync_playwright() as p:
        chrome_exe = _find_chrome_executable()
        browser = p.chromium.launch(
            executable_path=chrome_exe,
            headless=True,
            args=["--allow-file-access-from-files", "--disable-web-security", "--font-render-hinting=none"],
        )
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.goto(html_path.as_uri(), wait_until="load")

        has_render = page.evaluate("() => typeof window.renderAt === 'function'")
        if not has_render:
            browser.close()
            raise RuntimeError(f"{html_path.name} does not expose deterministic `window.renderAt(t)`!")

        tel = page.evaluate(
            """([t0, t1]) => {
              const cam = window.__CINEMA_CAM__;
              if (!cam || typeof cam.getTelemetry !== 'function') return null;
              return cam.getTelemetry(t0, t1, 0.1);
            }""",
            [t0, t1],
        )
        if not tel:
            browser.close()
            raise RuntimeError(f"{html_path.name} does not mount CinemaCamera25D (missing window.__CINEMA_CAM__)!")

        s0 = float(t0 if t0 is not None else tel["tStart"])
        s1 = float(t1 if t1 is not None else tel["tEnd"])
        dur = max(0.1, s1 - s0)

        # Warm-sweep timeline so all KineticType/WordSync calls register their cues in window.__WORD_CUES__
        sample_ts: List[float] = []
        cur = s0
        while cur <= s1 + 1e-4:
            sample_ts.append(round(min(s1, cur), 3))
            cur += step_s
        if sample_ts[-1] < s1 - 0.05:
            sample_ts.append(round(s1, 3))

        page.evaluate("(ts) => { for (const t of ts) window.renderAt(t); }", sample_ts)

        # ------------------------------------------------------------------
        # CHECK 2: No Drunk Camera (telemetry + fallback via cam.evalCameraAt)
        # ------------------------------------------------------------------
        drunk_tel = page.evaluate(_FALLBACK_DRUNK_JS, [s0, s1, tel])

        # ------------------------------------------------------------------
        # CHECK 4: Zero Early Spoiler (BEFORE injecting audit hide mask!)
        # ------------------------------------------------------------------
        cues = page.evaluate(
            """() => {
              const list = [];
              const seen = new Set();
              for (const c of (window.__WORD_CUES__ || [])) {
                if (!c || !c.el || seen.has(c.el)) continue;
                seen.add(c.el);
                list.push({ idx: list.length, id: c.id || c.el.id || '', label: c.label || '', t0: Number(c.t0) });
              }
              document.querySelectorAll('[data-cue-t]').forEach(el => {
                if (seen.has(el)) return;
                seen.add(el);
                const tVal = Number(el.dataset.cueT);
                if (!isNaN(tVal)) {
                  list.push({
                    idx: list.length,
                    id: el.id || '',
                    label: el.dataset.cueLabel || (el.textContent || '').trim().slice(0, 24),
                    t0: tVal,
                  });
                }
              });
              window.__AUDIT_CUE_ELS__ = Array.from(seen);
              return list;
            }"""
        )

        spoiler_issues: List[dict] = []
        for idx, c in enumerate(cues):
            ct0 = float(c["t0"])
            if ct0 < s0 + 0.45 or ct0 > s1 - 0.10:
                continue
            t_early = max(s0, ct0 - 0.35)
            vis_early = page.evaluate(
                """([t, idx]) => {
                  window.renderAt(t);
                  const el = (window.__AUDIT_CUE_ELS__ || [])[idx];
                  if (!el) return { visible: false, op: 0 };
                  const cs = getComputedStyle(el);
                  const op = parseFloat(cs.opacity || '1');
                  const r = el.getBoundingClientRect();
                  const vis = cs.visibility !== 'hidden' && cs.display !== 'none' && op > 0.05 && r.width > 1 && r.height > 1;
                  return { visible: vis, op: Number(op.toFixed(3)), visibility: cs.visibility };
                }""",
                [t_early, idx],
            )
            if vis_early["visible"]:
                spoiler_issues.append({
                    "id": c["id"] or c["label"],
                    "cue_t0": round(ct0, 2),
                    "checked_at": round(t_early, 2),
                    "early_opacity": vis_early["op"],
                })

        # ------------------------------------------------------------------
        # CHECK 5: Font & Framing Hygiene (await document.fonts.ready)
        # ------------------------------------------------------------------
        broken_font_faces = page.evaluate(
            """async () => {
              await document.fonts.ready;
              const usedFamilies = new Set();
              for (const el of document.querySelectorAll('body *')) {
                const ff = getComputedStyle(el).fontFamily || '';
                for (const part of ff.split(',')) {
                  const clean = part.trim().replace(/^['"]|['"]$/g, '').toLowerCase();
                  if (clean) usedFamilies.add(clean);
                }
              }
              for (const f of Array.from(document.fonts)) {
                const fam = String(f.family || '').replace(/^['"]|['"]$/g, '').toLowerCase();
                if (f.status === 'unloaded' && usedFamilies.has(fam)) {
                  try { await f.load(); } catch (_) {}
                }
              }
              const broken = [];
              for (const f of Array.from(document.fonts)) {
                if (f.status === 'error') {
                  broken.push({ family: f.family, status: f.status });
                }
              }
              return broken;
            }"""
        )

        # Sample typography & framing hygiene AND layer spatial/opacity timelines BEFORE hiding IP/subtitles
        hygiene_samples = []
        layer_timeline: List[tuple] = []
        for i, t in enumerate(sample_ts):
            hygiene_samples.append(page.evaluate(_FONT_HYGIENE_SAMPLE_JS, [t, i]))
            layer_timeline.append((t, page.evaluate(_LAYER_STATE_SAMPLE_JS, t)))

        # Read occlusion wipes and IP telemetry while IP is still visible!
        occ_wipe_spans = page.evaluate(
            """() => {
              const cam = window.__CINEMA_CAM__;
              if (!cam || !Array.isArray(cam.occlusionWipes)) return [];
              return cam.occlusionWipes.map(w => ({ t0: Number(w.t0 || 0), t1: Number(w.t1 || 0) }));
            }"""
        )
        ip_tel = page.evaluate(
            """() => {
              if (window.StageIPBridge && typeof window.StageIPBridge.getIPTelemetry === 'function') {
                return window.StageIPBridge.getIPTelemetry();
              }
              return null;
            }"""
        )

        # ------------------------------------------------------------------
        # CHECK 3: IP-FREE & SUBTITLE-FREE Pure-Stage Dead Screen Detection
        # ------------------------------------------------------------------
        page.add_style_tag(content="""
            .stage-ip-host, [data-stage-ip="1"],
            .hud-sub-wrap, .hud-sub, #hudSub, #hud-sub, [class*="hud-sub"] {
              display: none !important;
              opacity: 0 !important;
              visibility: hidden !important;
            }
        """)
        page.evaluate(
            """() => {
              for (const c of (window.__CINEMA_CAMS__ || [window.__CINEMA_CAM__])) {
                if (c && typeof c.setAuditMask === 'function') c.setAuditMask({ hideIP: true });
              }
            }"""
        )

        grays: List[np.ndarray] = []
        for t in sample_ts:
            page.evaluate("(t) => window.renderAt(t)", t)
            shot_bytes = page.screenshot(type="jpeg", quality=75)
            grays.append(_decode_gray(shot_bytes))

        browser.close()

    # ----------------------------------------------------------------------
    # Analyze CHECK 5: Font & Framing Hygiene issues
    # ----------------------------------------------------------------------
    cjk_fallback_issues: Dict[str, dict] = {}
    clipped_hero_issues: Dict[str, dict] = {}
    blur_streak: Dict[str, int] = {}
    blurred_hero_issues: Dict[str, dict] = {}

    for smp in hygiene_samples:
        is_fast = bool(smp["isFastMove"])
        t_val = float(smp["t"])
        seen_uids = set()
        for c in smp["candidates"]:
            uid = c["uid"]
            seen_uids.add(uid)
            if c["pureLatinNoFallback"] and c["effOp"] > 0.2 and uid not in cjk_fallback_issues:
                cjk_fallback_issues[uid] = {
                    "label": c["label"],
                    "fontFamily": c["fontFamily"],
                }
            if c["isHero"]:
                if c["isSettled"] and c["clipped"] and uid not in clipped_hero_issues:
                    clipped_hero_issues[uid] = {
                        "label": c["label"],
                        "t": t_val,
                        "rect": c["rect"],
                    }
                if not is_fast:
                    if c["intersects"] and c["effBlur"] > 1.4:
                        blur_streak[uid] = blur_streak.get(uid, 0) + 1
                        if blur_streak[uid] >= 2 and uid not in blurred_hero_issues:
                            blurred_hero_issues[uid] = {
                                "label": c["label"],
                                "t": t_val,
                                "blur_px": c["effBlur"],
                                "layerZ": c["layerZ"],
                            }
                    else:
                        blur_streak[uid] = 0
            elif not is_fast:
                blur_streak[uid] = 0
        for uid in list(blur_streak.keys()):
            if uid not in seen_uids and not is_fast:
                blur_streak[uid] = 0

    font_hygiene_issues: List[dict] = []
    for bf in broken_font_faces:
        font_hygiene_issues.append({"kind": "broken_font_face", **bf})
    for issue in cjk_fallback_issues.values():
        font_hygiene_issues.append({"kind": "latin_font_on_cjk_no_fallback", **issue})
    for issue in blurred_hero_issues.values():
        font_hygiene_issues.append({"kind": "blurred_hero_text", **issue})
    for issue in clipped_hero_issues.values():
        font_hygiene_issues.append({"kind": "clipped_hero_text", **issue})

    # ----------------------------------------------------------------------
    # Analyze CHECK 3: Pure-stage (IP-masked, subtitle-masked) Dead Screens
    # Honors rock-steady locked camera holds when internal diagrams/SVG animate!
    # ----------------------------------------------------------------------
    win_steps = max(2, int(round(stall_window_s / max(0.05, step_s))))
    stall_spans: List[dict] = []
    i = 0
    while i + win_steps < len(grays):
        g0, gm, g1 = grays[i], grays[i + win_steps // 2], grays[i + win_steps]
        std0, stdm, std1 = float(np.std(g0)), float(np.std(gm)), float(np.std(g1))
        corr = float(np.corrcoef(g0.ravel(), g1.ravel())[0, 1]) if (std0 > 1.0 and std1 > 1.0) else 1.0
        corr_m = float(np.corrcoef(g0.ravel(), gm.ravel())[0, 1]) if (std0 > 1.0 and stdm > 1.0) else 1.0
        mae = float(np.mean(np.abs(g1 - g0)))
        if corr > 0.968 and corr_m > 0.968 and mae < 4.5:
            if not _has_local_stage_activity(g0, g1, gm):
                stall_spans.append({
                    "start_s": sample_ts[i],
                    "end_s": sample_ts[i + win_steps],
                    "corr": round(corr, 3),
                    "mae": round(mae, 2),
                    "kind": "dead_screen",
                })
                i += win_steps
                continue
        i += 1

    win_struct = max(4, int(round(2.7 / max(0.05, step_s))))
    if len(grays) > win_struct:
        tinys = [cv2.resize(g, (24, 16), interpolation=cv2.INTER_AREA) for g in grays]
        i = 0
        while i + win_struct < len(tinys):
            ta, tm, tb = tinys[i], tinys[i + win_struct // 2], tinys[i + win_struct]
            if float(np.std(ta)) > 4.0 and float(np.std(tm)) > 4.0 and float(np.std(tb)) > 4.0:
                ce = float(np.corrcoef(ta.ravel(), tb.ravel())[0, 1])
                cm = float(np.corrcoef(ta.ravel(), tm.ravel())[0, 1])
                me = float(np.mean(np.abs(tb - ta)))
                if ce > 0.945 and cm > 0.955 and me < 14.0:
                    if not _has_local_stage_activity(grays[i], grays[i + win_struct], grays[i + win_struct // 2]):
                        stall_spans.append({
                            "start_s": sample_ts[i],
                            "end_s": sample_ts[i + win_struct],
                            "corr": round(ce, 3),
                            "mae": round(me, 2),
                            "kind": "structural_stagnation",
                        })
                        i += win_struct
                        continue
            i += 2

    # ----------------------------------------------------------------------
    # v8.1.0 CHECK A: Hardcoded CUE_* = <number> bypass scan in stage HTML
    # ----------------------------------------------------------------------
    html_src = html_path.read_text(encoding="utf-8", errors="ignore")
    for m_hc in _HARDCODED_CUE_RE.finditer(html_src):
        line_no = html_src[: m_hc.start()].count("\n") + 1
        spoiler_issues.append({
            "id": m_hc.group(1),
            "kind": "hardcoded_cue_bypass",
            "line": line_no,
            "value": float(m_hc.group(2)),
            "reason": "Hardcoded numeric CUE_* bypasses WordSync.start()",
        })

    # ----------------------------------------------------------------------
    # v8.1.0 CHECK B: No In-Place Stacked Opacity Slide Swaps
    # Catches stacking Beat 1/2/3 at the exact same (x, y, z) and opacity-swapping like PPT!
    # ----------------------------------------------------------------------
    layer_records: Dict[int, dict] = {}
    for t_s, llist in layer_timeline:
        for item in llist:
            idx_l = int(item["idx"])
            rec = layer_records.setdefault(idx_l, {
                "id": item["id"],
                "xs": [], "ys": [], "zs": [],
                "max_w": 0, "max_h": 0,
                "series": [],
            })
            rec["max_w"] = max(rec["max_w"], int(item["w"]))
            rec["max_h"] = max(rec["max_h"], int(item["h"]))
            rec["series"].append((float(t_s), float(item["op"]), float(item["x"]), float(item["y"]), float(item["z"])))
            if float(item["op"]) > 0.25:
                rec["xs"].append(float(item["x"]))
                rec["ys"].append(float(item["y"]))
                rec["zs"].append(float(item["z"]))

    major_layers = []
    for idx_l, rec in layer_records.items():
        if rec["xs"] and rec["max_w"] >= 320 and rec["max_h"] >= 180:
            vis_ts = [pt[0] for pt in rec["series"] if pt[1] >= 0.65]
            if not vis_ts:
                continue
            major_layers.append({
                "idx": idx_l,
                "id": rec["id"],
                "cx": float(np.median(rec["xs"])),
                "cy": float(np.median(rec["ys"])),
                "cz": float(np.median(rec["zs"])),
                "t_first": min(vis_ts),
                "t_last": max(vis_ts),
                "series": rec["series"],
            })

    in_place_swaps: List[dict] = []
    for ia in range(len(major_layers)):
        for ib in range(ia + 1, len(major_layers)):
            la, lb = major_layers[ia], major_layers[ib]
            dist_xy = math.hypot(la["cx"] - lb["cx"], la["cy"] - lb["cy"])
            dist_z = abs(la["cz"] - lb["cz"])
            if dist_xy >= 300.0 or dist_z >= 180.0:
                continue
            # Check if A and B are mutually exclusive in time (one fades out, the other fades in at same spot)
            first_l, second_l = (la, lb) if la["t_first"] <= lb["t_first"] else (lb, la)
            # Count samples where A is strongly on while B is off, AND later samples where B is strongly on while A is off
            a_only_ts = [ptA[0] for ptA, ptB in zip(first_l["series"], second_l["series"]) if ptA[1] >= 0.65 and ptB[1] <= 0.12]
            b_only_ts = [ptA[0] for ptA, ptB in zip(first_l["series"], second_l["series"]) if ptB[1] >= 0.65 and ptA[1] <= 0.12]
            if not a_only_ts or not b_only_ts:
                continue
            t_a_end = max(a_only_ts)
            t_b_start = min(b_only_ts)
            if t_b_start < t_a_end - 0.55:
                continue  # Interleaved/coexisting, not a sequential slide swap
            # Exempt if bridged by an explicit foreground occlusion wipe covering [t_a_end, t_b_start]
            bridged_by_occ = any(
                (w["t0"] - 0.35) <= (0.5 * (t_a_end + t_b_start)) <= (w["t1"] + 0.35)
                for w in (occ_wipe_spans or [])
            )
            if bridged_by_occ:
                continue
            in_place_swaps.append({
                "from": first_l["id"],
                "to": second_l["id"],
                "at_s": round(0.5 * (t_a_end + t_b_start), 2),
                "dist_xy_px": round(dist_xy, 1),
                "dist_z": round(dist_z, 1),
            })

    # ----------------------------------------------------------------------
    # v8.2.0: Deliberately removed `no_sluggish_creep` (which forced 5-10s dead static holds!).
    # Instead, inspect long frozen camera holds (`lockedHoldRatio`, `maxDeadHoldSec`) alongside
    # tightened `ip_free_no_dead_screen` (stall_window_s=1.8s) so dead static slides ALWAYS FAIL,
    # while smooth 2-4s orbits/glides/push-ins AND genuinely evolving locked diagrams PASS!
    # ----------------------------------------------------------------------
    locked_hold_ratio = float(tel.get("lockedHoldRatio", 0.0))
    max_dead_hold_s = float(tel.get("maxDeadHoldSec", 0.0))
    excessive_cam_freeze = (dur >= 8.0 and locked_hold_ratio > 0.78)
    if excessive_cam_freeze:
        stall_spans.append({
            "start_s": round(s0, 2),
            "end_s": round(s1, 2),
            "locked_hold_ratio": round(locked_hold_ratio, 3),
            "max_cam_hold_s": round(max_dead_hold_s, 2),
            "kind": "excessive_camera_freeze",
        })

    # ----------------------------------------------------------------------
    # v8.3.0 CHECK D: Interactive IP Check (Anti-Static-Corner-Mannequin & Causal Coupling!)
    # ----------------------------------------------------------------------
    ip_static_fail = False
    ip_detail = "no StageIPBridge mounted (exempt)"
    if ip_tel and int(ip_tel.get("ipCount", 0)) > 0:
        tot_s = max(1, int(ip_tel.get("totalSamples", 0)))
        vis_ratio = int(ip_tel.get("visibleSamples", 0)) / float(tot_s)
        max_trv = float(ip_tel.get("maxTravelPx", 0.0))
        max_trv_z = float(ip_tel.get("maxTravelZ", 0.0))
        inter_cnt = int(ip_tel.get("interactionCount", 0))
        coupled_cnt = int(ip_tel.get("coupledCount", 0))
        coupled_list = ip_tel.get("coupledInteractions") or []
        n_poses = len(ip_tel.get("uniquePoses") or [])
        if dur >= 5.0 and vis_ratio >= 0.55 and max_trv < 25.0 and inter_cnt == 0 and n_poses <= 1:
            ip_static_fail = True
        elif dur >= 8.0 and vis_ratio >= 0.45 and coupled_cnt == 0 and max_trv_z < 40.0 and (max_trv < 180.0 or n_poses < 2):
            ip_static_fail = True
        ip_detail = (
            f"travel={max_trv:.0f}px (dz={max_trv_z:.0f}), coupled={coupled_cnt} {coupled_list}, "
            f"interactions={ip_tel.get('interactionsUsed') or []}, poses={n_poses}, vis={vis_ratio * 100:.0f}%"
        )

    # ----------------------------------------------------------------------
    # CHECK 1: Anti-Conveyor-Pan (ONLY blocks dumb 1D horizontal PPT slides!)
    # ----------------------------------------------------------------------
    zoom_range = float(tel["zoomRange"])
    h_only_ratio = float(tel["horizontalOnlyRatio"])
    travel_moves = int(tel["travelMoves"])
    z_layer_span = float(tel["zLayerSpan"])
    focus_z_range = float(tel["focusZRange"])
    z_travel_range = float(tel["zTravelRange"])
    occ_wipes = int(tel["occlusionWipeCount"])

    is_dumb_conveyor = (
        travel_moves >= 2
        and h_only_ratio > 0.75
        and zoom_range < 0.12
        and focus_z_range < 40.0
    )
    anti_conveyor_ok = not is_dumb_conveyor

    drunk_revs = int(drunk_tel["drunkReversalCount"])
    teleports = int(drunk_tel["teleportCount"])
    max_roll = float(drunk_tel["maxUnmotivatedRollDeg"])
    breath_px = float(drunk_tel["breathPx"])
    max_vel_pf = float(tel.get("maxScreenVelPxPerFrame", 0.0))
    no_drunk_ok = (
        drunk_revs == 0
        and teleports == 0
        and max_roll <= 3.0
        and breath_px <= 1.2
        and max_vel_pf <= 240.0
    )

    checks = [
        {
            "name": "anti_conveyor_pan",
            "pass": anti_conveyor_ok,
            "detail": (
                f"travel={travel_moves}, horizOnly={tel['horizontalOnlyMoves']}/{travel_moves} ({h_only_ratio * 100:.0f}%), "
                f"zoomRange={zoom_range:.2f} ([{tel['minZoom']}..{tel['maxZoom']}]), "
                f"focusZRange={focus_z_range:.0f}, zTravel={z_travel_range:.0f}, occWipes={occ_wipes}"
            ),
        },
        {
            "name": "no_drunk_camera",
            "pass": no_drunk_ok,
            "detail": (
                f"drunkReversals={drunk_revs} (==0), teleports={teleports} (==0), "
                f"maxRoll={max_roll:.2f}deg (<=3.0), breathPx={breath_px:.2f} (<=1.2), "
                f"peakVel={max_vel_pf:.1f}px/f (<=240.0) [{drunk_tel['source']}]"
            ),
        },
        {
            "name": "no_in_place_slide_swap",
            "pass": len(in_place_swaps) == 0,
            "detail": (
                "0 stacked in-place opacity slide swaps (true spatial layout)"
                if not in_place_swaps
                else f"{len(in_place_swaps)} stacked opacity slide swaps at same (x,y,z): {in_place_swaps[:3]}"
            ),
        },
        {
            "name": "ip_free_no_dead_screen",
            "pass": len(stall_spans) == 0,
            "detail": (
                f"{len(stall_spans)} dead/frozen stage spans >= {stall_window_s}s "
                f"(IP & subtitles masked; camHold={locked_hold_ratio * 100:.0f}%, maxCamHold={max_dead_hold_s:.1f}s)"
                + (f": {stall_spans[:3]}" if stall_spans else "")
            ),
        },
        {
            "name": "zero_early_spoiler",
            "pass": len(spoiler_issues) == 0,
            "detail": f"{len(spoiler_issues)} premature spoilers / hardcoded CUE_* bypasses across {len(cues)} cued elements"
            + (f": {spoiler_issues[:3]}" if spoiler_issues else ""),
        },
        {
            "name": "font_and_framing_hygiene",
            "pass": len(font_hygiene_issues) == 0,
            "detail": f"{len(font_hygiene_issues)} font/blur/clipping issues"
            + (f": {font_hygiene_issues[:4]}" if font_hygiene_issues else ""),
        },
        {
            "name": "ip_interactive_check",
            "pass": not ip_static_fail,
            "detail": ip_detail,
        },
    ]

    # ----------------------------------------------------------------------
    # CHECK 6: Storyboard Contract Verification (ONLY when promised!)
    # ----------------------------------------------------------------------
    if storyboard_path and storyboard_path.exists():
        sb = json.loads(storyboard_path.read_text(encoding="utf-8"))
        sc = None
        for item in sb.get("scenes", []):
            if not scene_id or str(item.get("id", "")).strip().upper() == scene_id.strip().upper():
                sc = item
                break
        if sc:
            contract_blob = " ".join([
                str(sc.get("camera_continuity", "")),
                str(sc.get("camera_intent", "")),
                str(sc.get("summary", "")),
                " ".join(
                    str(f.get("shot_size", ""))
                    + " " + str(f.get("motion", ""))
                    + " " + str(f.get("dof", ""))
                    + " " + str(f.get("camera_intent", ""))
                    for f in (sc.get("frames") or sc.get("beats") or [])
                ),
            ]).lower()
            mismatches = []
            if "extreme_close" in contract_blob and float(tel["maxZoom"]) < 1.70:
                mismatches.append(f"promised EXTREME_CLOSE (>=1.70x) but maxZoom={tel['maxZoom']}")
            elif "closeup" in contract_blob and float(tel["maxZoom"]) < 1.42:
                mismatches.append(f"promised CLOSEUP (>=1.42x) but maxZoom={tel['maxZoom']}")
            if "wide" in contract_blob and float(tel["minZoom"]) > 0.94:
                mismatches.append(f"promised WIDE (<=0.94x) but minZoom={tel['minZoom']}")
            if any(k in contract_blob for k in ("遮挡穿越", "occlusion", "z_corridor", "z-dive", "纵深穿行")):
                if z_travel_range < 140.0 and occ_wipes < 1:
                    mismatches.append(f"promised Z-Dive/Occlusion pass-through but zTravel={z_travel_range:.0f}, occWipes={occ_wipes}")
            if any(k in contract_blob for k in ("拉焦", "rack focus", "rack_focus")):
                if focus_z_range < 80.0:
                    mismatches.append(f"promised Rack Focus (>=80) but focusZRange={focus_z_range:.0f}")
            checks.append({
                "name": "storyboard_contract_match",
                "pass": len(mismatches) == 0,
                "detail": "100% matched storyboard promises" if not mismatches else "; ".join(mismatches),
            })

    return {
        "stage": str(html_path),
        "span": [round(s0, 2), round(s1, 2)],
        "duration_s": round(dur, 2),
        "telemetry": tel,
        "drunk_telemetry": drunk_tel,
        "all_pass": all(c["pass"] for c in checks),
        "checks": checks,
    }


def run_self_test() -> None:
    eng = SKILL_ROOT / "engine"
    with tempfile.TemporaryDirectory(prefix="audit_25d_selftest_") as td:
        td = Path(td)
        sb_path = td / "sb.json"
        sb_path.write_text(json.dumps({
            "scenes": [{
                "id": "SCENE 02",
                "camera_continuity": "WIDE -> CLOSEUP + 遮挡穿越 + 光学拉焦",
                "frames": [{"shot_size": "WIDE -> CLOSEUP", "motion": "Z-Dive 纵深穿行", "dof": "拉焦"}],
            }]
        }, ensure_ascii=False), encoding="utf-8")

        # 1. BAD STAGE: fails ALL 6 checks!
        # - dumb 1D conveyor (`travel>=2, h_only_ratio=1.0, zoomRange=0.06, focusZRange=0`)
        # - drunk reversal (+2100 then -1800) + unmotivated roll (4.5deg) + breathPx=2.4
        # - dead frozen screen with moving corner IP
        # - early spoiler
        # - broken @font-face + pure-Latin Baskerville on CJK + blurred hero text + clipped hero text
        # - storyboard contract mismatch
        bad_html = td / "bad_stage.html"
        bad_html.write_text(f"""<!DOCTYPE html><html><head><meta charset="utf-8"/>
<script src="{(eng / 'camera_25d.js').as_uri()}"></script>
<script src="{(eng / 'kinetic_type.js').as_uri()}"></script>
<script src="{(eng / 'word_sync.js').as_uri()}"></script>
<style>
@font-face {{ font-family: "MissingBrokenFont"; src: url("file:///tmp/definitely_missing_font_v8_test.ttf"); }}
body {{ margin:0; background:#08090c; font-family:"PingFang SC", sans-serif; }}
#vp {{ width:1920px; height:1080px; position:relative; overflow:hidden; background:#08090c; }}
</style>
</head><body><div id="vp">
  <div id="card1" style="width:700px;height:400px;background:#fff;color:#000;font-size:64px;font-family:'MissingBrokenFont','PingFang SC',sans-serif;display:flex;align-items:center;justify-content:center;">STATIC VOUCHER</div>
  <div id="cjkBad" style="position:absolute;left:120px;top:80px;font-size:52px;font-family:'Baskerville',Georgia,serif;color:#fff;">字体回退缺失</div>
  <div id="blurHero" style="width:600px;height:140px;background:#111;color:#fff;font-size:64px;display:flex;align-items:center;justify-content:center;">BLURRED HERO</div>
  <div id="clipHero" style="position:absolute;left:1740px;top:400px;width:440px;height:120px;background:#f25114;color:#fff;font-size:64px;">CLIPPED HERO TEXT</div>
  <div id="spoiler" data-cue-t="2.5" style="width:500px;height:120px;background:#f25114;color:#fff;font-size:48px;opacity:0.45;">PREMATURE SPOILER</div>
  <div id="fakeIp" class="stage-ip-host" data-stage-ip="1" style="width:420px;height:620px;background:#e5e5e5;">IP</div>
</div><script>
const vp = document.getElementById('vp');
const cam = CinemaCamera25D.create(vp, {{ startX: 960, startY: 540, startZoom: 1.0, startFocusZ: 0, breathPx: 0 }});
cam.addParallaxGlide(0.0, 0.5, {{ x1: 3060, y1: 540, zoom1: 1.04, focusZ1: 0, roll1: 4.5, bankDeg: 0 }})
   .addParallaxGlide(0.5, 3.3, {{ x1: 3060, y1: 540, zoom1: 1.04, focusZ1: 0, roll1: 4.5, bankDeg: 0 }})
   .addParallaxGlide(3.3, 3.8, {{ x1: 5160, y1: 540, zoom1: 1.06, focusZ1: 0, roll1: 4.5, bankDeg: 0 }})
   .addParallaxGlide(3.8, 4.3, {{ x1: 3360, y1: 540, zoom1: 1.06, focusZ1: 0, roll1: 4.5, bankDeg: 0 }});
cam.registerLayer(document.getElementById('card1'), {{ x: 3060, y: 540, z: 0 }});
cam.registerLayer(document.getElementById('blurHero'), {{ x: 3060, y: 200, z: -180 }});
cam.registerLayer(document.getElementById('spoiler'), {{ x: 3060, y: 860, z: 0 }});
const ipL = cam.registerLayer(document.getElementById('fakeIp'), {{ x: 3500, y: 760, z: 0, isIP: true }});
window.renderAt = function(t) {{
  ipL.y = 760 + Math.sin(t * 14) * 95;
  ipL.rot = Math.cos(t * 10) * 12;
  cam.applyFrame(t);
}};
</script></body></html>""", encoding="utf-8")

        r_bad = audit_stage(bad_html, t0=0.0, t1=4.3, storyboard_path=sb_path, scene_id="SCENE 02")
        bad_map = {c["name"]: c["pass"] for c in r_bad["checks"]}
        assert not r_bad["all_pass"], f"Bad stage should FAIL: {r_bad}"
        for k in (
            "anti_conveyor_pan",
            "no_drunk_camera",
            "ip_free_no_dead_screen",
            "zero_early_spoiler",
            "font_and_framing_hygiene",
            "storyboard_contract_match",
        ):
            assert bad_map[k] is False, f"Expected bad stage to FAIL {k}, got {r_bad}"
        hyg_detail = next(c["detail"] for c in r_bad["checks"] if c["name"] == "font_and_framing_hygiene")
        for bug_kind in ("broken_font_face", "latin_font_on_cjk_no_fallback", "blurred_hero_text", "clipped_hero_text"):
            assert bug_kind in hyg_detail, f"Expected font_and_framing_hygiene to catch {bug_kind}, got {hyg_detail}"

        # 2. GOOD STAGE: Rock-steady locked hold (0.0-2.4s, breathPx=0) with growing internal SVG/prop bars
        #    + clean monotonic shot-size zoom punch & Z-dive + zero drunk wobble + crisp focused in-bounds typography + zero spoilers!
        good_html = td / "good_spatial.html"
        good_html.write_text(f"""<!DOCTYPE html><html><head><meta charset="utf-8"/>
<script src="{(eng / 'camera_25d.js').as_uri()}"></script>
<script src="{(eng / 'kinetic_type.js').as_uri()}"></script>
<script src="{(eng / 'word_sync.js').as_uri()}"></script>
<style>
body {{ margin:0; background:#ececeb; font-family:"PingFang SC", sans-serif; }}
#vp {{ width:1920px; height:1080px; position:relative; overflow:hidden; background:#ececeb; }}
</style>
</head><body><div id="vp">
  <div id="bgGiant" class="ed-bleed-word" style="font-size:260px;font-weight:900;color:rgba(12,13,16,0.08);">DEPTH</div>
  <div id="chartStage" style="width:920px;height:420px;display:flex;flex-direction:column;justify-content:center;gap:24px;">
    <div id="hero1" style="font-size:74px;font-weight:800;color:#0c0d10;">数据核心指标</div>
    <svg width="860" height="220" viewBox="0 0 860 220">
      <rect x="0" y="20" width="860" height="44" fill="#d8d8d6"/>
      <rect id="bar1" x="0" y="20" width="10" height="44" fill="#f25114"/>
      <rect x="0" y="90" width="860" height="44" fill="#d8d8d6"/>
      <rect id="bar2" x="0" y="90" width="10" height="44" fill="#0c0d10"/>
      <rect x="0" y="160" width="860" height="44" fill="#d8d8d6"/>
      <rect id="bar3" x="0" y="160" width="10" height="44" fill="#f25114"/>
    </svg>
  </div>
  <div id="hero2" style="width:760px;height:220px;background:#f25114;color:#fff;font-size:74px;display:flex;align-items:center;justify-content:center;">深层架构聚焦</div>
  <div id="occBar" style="width:480px;height:1300px;background:#0c0d10;"></div>
</div><script>
const vp = document.getElementById('vp');
const cam = CinemaCamera25D.create(vp, {{ startX: 960, startY: 540, startZoom: 0.82, startFocusZ: 0, breathPx: 0 }});
// Pure rock-steady locked hold (0.0-2.4s) while internal SVG bars animate -> ShotSizePunch -> RackFocus + Z-Dive!
cam.addParallaxGlide(0.0, 2.4, {{ x1: 960, y1: 540, zoom1: 0.82, focusZ1: 0, bankDeg: 0 }})
   .addShotSizePunch(2.4, 3.2, {{ x: 960, y: 500, z: 0 }}, {{ shotSize: 'CLOSEUP', focusZ: 0, bankDeg: 0 }})
   .addRackFocusBeat(3.2, 3.8, {{ focusZ0: 0, focusZ1: -180, zoom1: 1.35, y1: 380 }})
   .addZCorridorDive(3.8, 5.0, {{ x1: 1120, y1: -120, z1: -340, focusZ1: -360, shotSize: 'MEDIUM_CLOSE', bankDeg: -2.0 }});
cam.registerLayer(document.getElementById('bgGiant'), {{ x: 960, y: 520, z: -180 }});
const chartL = cam.registerLayer(document.getElementById('chartStage'), {{ x: 960, y: 500, z: 0 }});
cam.registerLayer(document.getElementById('hero2'), {{ x: 1120, y: -120, z: -360 }});
cam.addOcclusionWipe(3.7, 4.3, document.getElementById('occBar'), {{ axis: 'x', direction: -1 }});
const h2 = document.getElementById('hero2');
const b1 = document.getElementById('bar1');
const b2 = document.getElementById('bar2');
const b3 = document.getElementById('bar3');
window.renderAt = function(t) {{
  const p = Math.max(0, Math.min(1, t / 2.4));
  b1.setAttribute('width', String(40 + p * 780));
  b2.setAttribute('width', String(40 + Math.pow(p, 0.8) * 620));
  b3.setAttribute('width', String(40 + Math.pow(p, 1.2) * 810));
  // Fade foreground chart smoothly before focus racks far behind it so hero1 is never left blurred
  chartL.opacity = t < 3.15 ? 1.0 : Math.max(0, 1.0 - (t - 3.15) / 0.25);
  KineticType.applyPopStamp(h2, t, 4.15, {{ dur: 0.35 }});
  cam.applyFrame(t);
}};
</script></body></html>""", encoding="utf-8")

        r_good = audit_stage(good_html, t0=0.0, t1=5.0, storyboard_path=sb_path, scene_id="SCENE 02")
        assert r_good["all_pass"], f"Good spatial stage should PASS 6/6: {r_good}"

        # 3. ZERO-PERVERSE-QUOTA TEST: Pure locked-camera diagram scene (zoomRange=0, focusZRange=0, zLayerSpan=0)
        #    with internal animated SVG bars MUST PASS cleanly without forced zoom/focus quotas!
        locked_html = td / "good_locked_diagram.html"
        locked_html.write_text(f"""<!DOCTYPE html><html><head><meta charset="utf-8"/>
<script src="{(eng / 'camera_25d.js').as_uri()}"></script>
<script src="{(eng / 'kinetic_type.js').as_uri()}"></script>
<script src="{(eng / 'word_sync.js').as_uri()}"></script>
<style>body{{margin:0;background:#ececeb;font-family:"PingFang SC",sans-serif;}}#vp{{width:1920px;height:1080px;position:relative;overflow:hidden;background:#ececeb;}}</style>
</head><body><div id="vp">
  <div id="diag" style="width:1000px;height:520px;">
    <div style="font-size:64px;font-weight:800;color:#0c0d10;margin-bottom:24px;">稳态锁镜动态图表</div>
    <svg width="960" height="300" viewBox="0 0 960 300">
      <rect x="0" y="30" width="960" height="56" fill="#dcdcd9"/>
      <rect id="lbar" x="0" y="30" width="20" height="56" fill="#f25114"/>
      <rect x="0" y="130" width="960" height="56" fill="#dcdcd9"/>
      <rect id="lbar2" x="0" y="130" width="20" height="56" fill="#0c0d10"/>
    </svg>
  </div>
</div><script>
const cam = CinemaCamera25D.create(document.getElementById('vp'), {{ startX: 960, startY: 540, startZoom: 1.0, startFocusZ: 0, breathPx: 0 }});
cam.addParallaxGlide(0.0, 3.0, {{ x1: 960, y1: 540, zoom1: 1.0, focusZ1: 0, bankDeg: 0 }});
cam.registerLayer(document.getElementById('diag'), {{ x: 960, y: 540, z: 0 }});
const b1 = document.getElementById('lbar');
const b2 = document.getElementById('lbar2');
window.renderAt = function(t) {{
  const u = Math.max(0, Math.min(1, t / 3.0));
  b1.setAttribute('width', String(30 + u * 900));
  b2.setAttribute('width', String(30 + u * 720));
  cam.applyFrame(t);
}};
</script></body></html>""", encoding="utf-8")

        r_locked = audit_stage(locked_html, t0=0.0, t1=3.0)
        assert r_locked["all_pass"], f"Locked-hold animated diagram should PASS cleanly: {r_locked}"

        # 4. DRUNK BREATH + TELEPORT TEST: breathPx=2.4 + discontinuous teleport MUST fail no_drunk_camera
        breath_html = td / "bad_breath_teleport.html"
        breath_html.write_text(f"""<!DOCTYPE html><html><head><meta charset="utf-8"/>
<script src="{(eng / 'camera_25d.js').as_uri()}"></script>
<style>body{{margin:0;background:#ececeb;}}#vp{{width:1920px;height:1080px;position:relative;overflow:hidden;}}</style>
</head><body><div id="vp">
  <div id="box" style="width:400px;height:400px;background:#f25114;"></div>
</div><script>
const cam = CinemaCamera25D.create(document.getElementById('vp'), {{ startX: 960, startY: 540, breathPx: 2.4 }});
cam.addParallaxGlide(0.0, 1.5, {{ x1: 960, y1: 540, zoom1: 1.0 }})
   .addParallaxGlide(1.5, 2.5, {{ from: {{ x: 1800, y: 200, z: 0, zoom: 1.5, roll: 0, focusZ: 0 }}, x1: 1800, y1: 200, zoom1: 1.5 }});
cam.registerLayer(document.getElementById('box'), {{ x: 960, y: 540, z: 0 }});
window.renderAt = function(t) {{ cam.applyFrame(t); }};
</script></body></html>""", encoding="utf-8")
        r_breath = audit_stage(breath_html, t0=0.0, t1=2.5)
        drunk_chk = next(c for c in r_breath["checks"] if c["name"] == "no_drunk_camera")
        assert drunk_chk["pass"] is False, f"Expected breathPx=2.4 + teleport to FAIL no_drunk_camera: {r_breath}"
        assert r_breath["drunk_telemetry"]["breathPx"] > 1.2 and r_breath["drunk_telemetry"]["teleportCount"] >= 1

        print(
            "AUDIT_STAGE_25D_SELF_TEST: PASS "
            "(bad_stage=6/6 FAIL caught; good_spatial=6/6 PASS verified; pure locked-hold diagram=5/5 PASS verified; breath+teleport=FAIL caught!)"
        )


def main() -> None:
    ap = argparse.ArgumentParser(description="Pre-render 2.5D stage compiler & hard choreography auditor (v8.0.0).")
    ap.add_argument("html", nargs="?", help="Path to 2.5D stage HTML file")
    ap.add_argument("--t0", type=float, default=None)
    ap.add_argument("--t1", type=float, default=None)
    ap.add_argument("--storyboard", default=None, help="Optional storyboard_spec.json to enforce contract parity")
    ap.add_argument("--scene-id", default=None, help="Scene ID inside storyboard_spec.json (e.g. 'SCENE 02')")
    ap.add_argument("--step-s", type=float, default=0.45)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return
    if not args.html:
        ap.error("Provide stage HTML path or --self-test")

    res = audit_stage(
        Path(args.html),
        t0=args.t0,
        t1=args.t1,
        storyboard_path=Path(args.storyboard) if args.storyboard else None,
        scene_id=args.scene_id,
        step_s=args.step_s,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))
    sys.exit(0 if res["all_pass"] else 2)


if __name__ == "__main__":
    main()
