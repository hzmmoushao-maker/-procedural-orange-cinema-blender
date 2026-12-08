#!/usr/bin/env python3
"""Pre-Render 2.5D Stage Compiler & Hard Choreography Auditor (v7.0.0 — Playwright Chromium).

RUNS BEFORE RENDERING ANY 2D/2.5D STAGE VIDEO TO BLOCK ALL 5 ROOT 2D FAILURE MODES:
  1. `anti_conveyor_pan`         — Blocks 1D horizontal PPT slide conveyors (`x += 2100, y = 540`) & fake `zoom = 1.05` pushes!
  2. `real_depth_rack_focus`     — Requires true Z-layer spread (`>= 140`) & optical Rack Focus (`|ΔfocusZ| >= 80`)!
  3. `ip_free_no_static_stalls`  — Hides IP host AND subtitle bar, then checks PURE stage frames across 1.8s windows!
                                   Completely closes the loophole where IP lip-sync/pose swaps masked a frozen 8s background!
  4. `zero_early_spoiler`        — Verifies every `WordSync`/`KineticType` cued element stays strictly invisible before its
                                   spoken timestamp (`t0 - 0.35s`) and appears cleanly on beat!
  5. `storyboard_contract_match` — Cross-checks `storyboard_spec.json` promises (`CLOSEUP`, `WIDE`, `Z-Dive`, `Occlusion`,
                                   `Rack Focus`) against ACTUAL measured camera telemetry — zero bait-and-switch!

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
import os
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Optional

import cv2
import numpy as np
from playwright.sync_api import sync_playwright

SKILL_ROOT = Path(__file__).resolve().parent.parent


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
    for hit in sorted(glob.glob(str(Path.home() / "Library/Caches/ms-playwright/chromium*/**/chrome*"), recursive=True), reverse=True):
        p = Path(hit)
        if p.is_file() and os.access(p, os.X_OK) and p.name in ("chrome-headless-shell", "Google Chrome for Testing", "chrome"):
            return str(p)
    return None


def _decode_gray(png_or_jpg_bytes: bytes) -> np.ndarray:
    arr = np.frombuffer(png_or_jpg_bytes, dtype=np.uint8)
    bgr = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    small = cv2.resize(bgr, (320, 180), interpolation=cv2.INTER_AREA)
    return cv2.cvtColor(small, cv2.COLOR_BGR2GRAY).astype(np.float32)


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

        # Extract CinemaCamera25D telemetry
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

        # Warm-sweep timeline once so all KineticType/WordSync calls register their cues in window.__WORD_CUES__
        sample_ts = []
        cur = s0
        while cur <= s1 + 1e-4:
            sample_ts.append(round(min(s1, cur), 3))
            cur += step_s
        if sample_ts[-1] < s1 - 0.05:
            sample_ts.append(round(s1, 3))

        page.evaluate(
            """(ts) => { for (const t of ts) window.renderAt(t); }""",
            sample_ts,
        )

        # ------------------------------------------------------------------
        # CHECK 4: Zero Early Spoiler (Check BEFORE injecting audit hide mask!)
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
                  list.push({ idx: list.length, id: el.id || '', label: el.dataset.cueLabel || (el.textContent||'').trim().slice(0,24), t0: tVal });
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
        # CHECK 3: IP-FREE & SUBTITLE-FREE Pure-Stage Static Stall Detection!
        # ------------------------------------------------------------------
        page.add_style_tag(content="""
            .stage-ip-host, [data-stage-ip="1"],
            .hud-sub-wrap, .hud-sub, #hudSub, #hud-sub {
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

    # Analyze pure-stage (IP-masked, subtitle-masked) stalls:
    #   1) Hard freeze >= 1.8s (full 320x180 grayscale)
    #   2) Low-frequency 24x16 structural stagnation >= 2.7s (defeats fake 5% micro-drift over a static card!)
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
            stall_spans.append({
                "start_s": sample_ts[i],
                "end_s": sample_ts[i + win_steps],
                "corr": round(corr, 3),
                "mae": round(mae, 2),
                "kind": "hard_freeze",
            })
            i += win_steps
        else:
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
                    stall_spans.append({
                        "start_s": sample_ts[i],
                        "end_s": sample_ts[i + win_struct],
                        "corr": round(ce, 3),
                        "mae": round(me, 2),
                        "kind": "structural_stagnation_2.7s",
                    })
                    i += win_struct
                    continue
            i += 2

    # ------------------------------------------------------------------
    # CHECK 1 & 2: Anti-Conveyor-Pan + Real Depth / Rack Focus
    # ------------------------------------------------------------------
    zoom_range = float(tel["zoomRange"])
    h_only_ratio = float(tel["horizontalOnlyRatio"])
    travel_moves = int(tel["travelMoves"])
    z_layer_span = float(tel["zLayerSpan"])
    focus_z_range = float(tel["focusZRange"])
    z_travel_range = float(tel["zTravelRange"])
    occ_wipes = int(tel["occlusionWipeCount"])

    anti_conveyor_ok = (zoom_range >= 0.32) and not (travel_moves >= 2 and h_only_ratio > 0.60)
    real_depth_ok = (z_layer_span >= 140.0) and (focus_z_range >= 80.0)

    checks = [
        {
            "name": "anti_conveyor_pan",
            "pass": anti_conveyor_ok,
            "detail": (
                f"zoomRange={zoom_range:.2f} (>=0.32, [{tel['minZoom']}..{tel['maxZoom']}]), "
                f"horizOnly={tel['horizontalOnlyMoves']}/{travel_moves} ({h_only_ratio*100:.0f}% <=60%), "
                f"zTravel={z_travel_range:.0f}, yRange={tel['yRange']:.0f}, occWipes={occ_wipes}"
            ),
        },
        {
            "name": "real_depth_rack_focus",
            "pass": real_depth_ok,
            "detail": f"zLayerSpan={z_layer_span:.0f} (>=140), focusZRange={focus_z_range:.0f} (>=80)",
        },
        {
            "name": "ip_free_no_static_stalls",
            "pass": len(stall_spans) == 0,
            "detail": f"{len(stall_spans)} pure-stage static stalls >= {stall_window_s}s (IP & subtitles masked!)"
                      + (f": {stall_spans[:3]}" if stall_spans else ""),
        },
        {
            "name": "zero_early_spoiler",
            "pass": len(spoiler_issues) == 0,
            "detail": f"{len(spoiler_issues)} premature spoilers across {len(cues)} cued elements"
                      + (f": {spoiler_issues[:3]}" if spoiler_issues else ""),
        },
    ]

    # ------------------------------------------------------------------
    # CHECK 5: Optional Storyboard Contract Verification (Zero Bait-and-Switch!)
    # ------------------------------------------------------------------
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
                str(sc.get("summary", "")),
                " ".join(str(f.get("shot_size", "")) + " " + str(f.get("motion", "")) + " " + str(f.get("dof", "")) for f in sc.get("frames", [])),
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

        # 1. BAD STAGE: 1D horizontal conveyor + weak zoom 1.05 + focusZ=0 + early spoiler + frozen stage with moving IP!
        bad_html = td / "bad_conveyor.html"
        bad_html.write_text(f"""<!DOCTYPE html><html><head><meta charset="utf-8"/>
<script src="{(eng / 'camera_25d.js').as_uri()}"></script>
<script src="{(eng / 'kinetic_type.js').as_uri()}"></script>
<script src="{(eng / 'word_sync.js').as_uri()}"></script>
<style>body{{margin:0;background:#08090c;}}#vp{{width:1920px;height:1080px;position:relative;overflow:hidden;background:#08090c;}}</style>
</head><body><div id="vp">
  <div id="card1" style="width:700px;height:400px;background:#fff;color:#000;font-size:64px;display:flex;align-items:center;justify-content:center;">STATIC VOUCHER</div>
  <div id="spoiler" data-cue-t="2.5" style="width:500px;height:120px;background:#f25114;color:#fff;font-size:48px;opacity:0.45;">PREMATURE SPOILER</div>
  <div id="fakeIp" class="stage-ip-host" data-stage-ip="1" style="width:420px;height:620px;background:#e5e5e5;">IP</div>
</div><script>
const vp = document.getElementById('vp');
const cam = CinemaCamera25D.create(vp, {{ startX: 960, startY: 540, startZoom: 1.0, startFocusZ: 0, breathPx: 0 }});
cam.addParallaxGlide(0.0, 0.6, {{ x1: 3060, y1: 540, zoom1: 1.05, focusZ1: 0 }})
   .addParallaxGlide(0.6, 3.8, {{ x1: 3065, y1: 540, zoom1: 1.06, focusZ1: 0 }})
   .addParallaxGlide(3.8, 4.4, {{ x1: 5160, y1: 540, zoom1: 1.08, focusZ1: 0 }});
cam.registerLayer(document.getElementById('card1'), {{ x: 3060, y: 540, z: 0 }});
cam.registerLayer(document.getElementById('spoiler'), {{ x: 3060, y: 300, z: 0 }});
const ipL = cam.registerLayer(document.getElementById('fakeIp'), {{ x: 3500, y: 760, z: 0, isIP: true }});
window.renderAt = function(t) {{
  // Wildly bouncing IP masking a frozen 3.2s stage!
  ipL.y = 760 + Math.sin(t * 14) * 95;
  ipL.rot = Math.cos(t * 10) * 12;
  cam.applyFrame(t);
}};
</script></body></html>""", encoding="utf-8")

        r_bad = audit_stage(bad_html, t0=0.0, t1=4.4, storyboard_path=sb_path, scene_id="SCENE 02")
        bad_map = {c["name"]: c["pass"] for c in r_bad["checks"]}
        assert not r_bad["all_pass"], f"Bad stage should FAIL: {r_bad}"
        for k in ("anti_conveyor_pan", "real_depth_rack_focus", "ip_free_no_static_stalls", "zero_early_spoiler", "storyboard_contract_match"):
            assert bad_map[k] is False, f"Expected bad stage to FAIL {k}, got {r_bad}"

        # 2. GOOD STAGE: True WIDE -> CLOSEUP Shot-Size Punch + Z-Corridor Dive + Occlusion Wipe + Crane + Rack Focus + Zero-Spoiler Cues!
        good_html = td / "good_spatial.html"
        good_html.write_text(f"""<!DOCTYPE html><html><head><meta charset="utf-8"/>
<script src="{(eng / 'camera_25d.js').as_uri()}"></script>
<script src="{(eng / 'kinetic_type.js').as_uri()}"></script>
<script src="{(eng / 'word_sync.js').as_uri()}"></script>
<style>body{{margin:0;background:#ececeb;}}#vp{{width:1920px;height:1080px;position:relative;overflow:hidden;background:#ececeb;}}</style>
</head><body><div id="vp">
  <div id="bgGiant" style="font-size:260px;font-weight:900;color:#0c0d10;">DEPTH</div>
  <div id="hero1" style="width:760px;height:220px;background:#0c0d10;color:#fff;font-size:74px;display:flex;align-items:center;justify-content:center;">HERO BEAT ONE</div>
  <div id="hero2" style="width:760px;height:220px;background:#f25114;color:#fff;font-size:74px;display:flex;align-items:center;justify-content:center;">DEEP WORLD TWO</div>
  <div id="occBar" style="width:480px;height:1300px;background:#0c0d10;"></div>
</div><script>
const vp = document.getElementById('vp');
const cam = CinemaCamera25D.create(vp, {{ startX: 960, startY: 540, startZoom: 0.82, startFocusZ: 0, breathPx: 0 }});
cam.addShotSizePunch(0.0, 1.4, {{ x: 960, y: 500, z: 0 }}, {{ shotSize: 'CLOSEUP', focusZ: 0, holdUntil: 2.0, driftZoom: 0.14 }})
   .addRackFocusBeat(2.0, 2.8, {{ focusZ0: 0, focusZ1: -180, zoom1: 1.25, y1: 380 }})
   .addZCorridorDive(2.8, 4.2, {{ x1: 1120, y1: -120, z1: -340, focusZ1: -360, shotSize: 'MEDIUM_CLOSE' }});
cam.registerLayer(document.getElementById('bgGiant'), {{ x: 960, y: 520, z: -180 }});
cam.registerLayer(document.getElementById('hero1'), {{ x: 960, y: 500, z: 0 }});
cam.registerLayer(document.getElementById('hero2'), {{ x: 1120, y: -120, z: -360 }});
cam.addOcclusionWipe(2.6, 3.2, document.getElementById('occBar'), {{ axis: 'x', direction: -1 }});
const h1 = document.getElementById('hero1');
const h2 = document.getElementById('hero2');
window.renderAt = function(t) {{
  KineticType.applyAnticipationPop(h1, t, 0.20, {{ dur: 0.45 }});
  KineticType.applyPopStamp(h2, t, 2.95, {{ dur: 0.35 }});
  cam.applyFrame(t);
}};
</script></body></html>""", encoding="utf-8")

        r_good = audit_stage(good_html, t0=0.0, t1=4.2, storyboard_path=sb_path, scene_id="SCENE 02")
        assert r_good["all_pass"], f"Good spatial stage should PASS 5/5: {r_good}"
        print("AUDIT_STAGE_25D_SELF_TEST: PASS (bad_conveyor=5/5 FAIL caught; good_spatial=5/5 PASS verified!)")


def main() -> None:
    ap = argparse.ArgumentParser(description="Pre-render 2.5D stage compiler & hard choreography auditor (v7.0.0).")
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
