#!/usr/bin/env python3
"""Ruthless Technical QA Verifier & Promoter for procedural-orange-cinema-blender (v7.0.0).

NO MORE FAKE 10/10 PASSES! Directly catches and BLOCKS all 7 cinema failure modes:
  1. `no_void_collapse`: Blocks collapsed floating LEGO slabs exposing blank uniform void borders.
  2. `color_harmony_discipline`: Blocks garish rainbow clutter AND red/orange + cyan/blue dual-RGB clashes.
  3. `opening_hook_impact`: Blocks dead/static first 2.0s openings & sluggish 0-10s hook sequences!
  4. `kinetic_whip_cadence`: Verifies TRUE 30fps fluidity (even in 480p draft!) AND crisp cinema speed-graph contrast.
  5. `no_static_stalls` (DUAL-CHANNEL IP-MASKED v7.0.0!) & `no_dead_frames`: Blocks BOTH full-frame freezes (>=1.8s)
     AND IP-masked / subtitle-masked core-stage freezes (>=2.0s where only the corner IP talks/swaps poses over a dead canvas!).
  6. `transition_easing_craft`, `no_aimless_pingpong`, `no_highlight_clip`, `audio_master`.
"""

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np


def ffprobe_info(path: Path) -> dict:
    cmd = [
        "ffprobe", "-v", "error", "-show_entries",
        "stream=codec_type,width,height,r_frame_rate,avg_frame_rate,duration:format=duration",
        "-of", "json", str(path),
    ]
    return json.loads(subprocess.check_output(cmd, text=True))


def parse_fps(rate_str: str) -> float:
    if not rate_str or rate_str == "0/0":
        return 0.0
    if "/" in rate_str:
        a, b = rate_str.split("/")
        return float(a) / max(1.0, float(b))
    return float(rate_str)


def measure_audio(path: Path) -> dict:
    p = subprocess.run(["ffmpeg", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    lufs_m = re.findall(r"I:\s*(-?\d+\.\d+)\s*LUFS", p.stderr)
    peak_m = re.findall(r"Peak:\s*(-?\d+\.\d+)\s*dBFS", p.stderr)
    return {
        "lufs": float(lufs_m[-1]) if lufs_m else None,
        "true_peak_db": float(peak_m[-1]) if peak_m else None,
    }


def analyze_video(path: Path, tier: str = "master", aspect: str = "16:9", require_audio: bool = False):
    info = ffprobe_info(path)
    streams = info.get("streams", [])
    vstream = next((s for s in streams if s.get("codec_type") == "video"), None)
    astream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if not vstream:
        raise RuntimeError(f"No video stream in {path}")

    W, H = int(vstream["width"]), int(vstream["height"])
    fps = parse_fps(vstream.get("avg_frame_rate") or vstream.get("r_frame_rate"))
    dur = float(info.get("format", {}).get("duration") or vstream.get("duration") or 0.0)
    ar = W / max(1.0, H)
    target_ar = {"16:9": 16 / 9, "3:4": 3 / 4, "9:16": 9 / 16, "1:1": 1.0}.get(aspect, 16 / 9)

    cap = cv2.VideoCapture(str(path))
    step_s = 0.1
    sample_stride = max(1, int(round(fps * step_s)))
    frames_small = []
    times = []
    idx = 0
    while True:
        ok, bgr = cap.read()
        if not ok:
            break
        if idx % sample_stride == 0:
            frames_small.append(cv2.resize(bgr, (320, 180), interpolation=cv2.INTER_AREA))
            times.append(idx / max(1.0, fps))
        idx += 1
    cap.release()

    if len(frames_small) < 4:
        raise RuntimeError(f"Too few frames decoded ({len(frames_small)}) from {path}")

    grays = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32) for f in frames_small]
    p95s = [float(np.percentile(g, 95)) for g in grays]
    p99s = [float(np.percentile(g, 99)) for g in grays]
    p95_med, p95_max = float(np.median(p95s)), float(np.max(p95s))
    black_flashes = sum(1 for v in p99s if v < 18.0)

    # 1. Collapsed Floating LEGO Slab / Empty Void Border Detector (Empirically calibrated!):
    # Measure fraction of outer-ring pixels (top 14px + left 16px + right 16px on 320x180)
    # matching the border median color within +-16 RGB -> catches pitch-black voids, blank beige
    # void surrounding tiny floating LEGO slabs, AND flat static blank PPT slides!
    void_border_frames = 0
    for f_bgr in frames_small:
        ring = np.concatenate([
            f_bgr[:14, :].reshape(-1, 3),
            f_bgr[:, :16].reshape(-1, 3),
            f_bgr[:, -16:].reshape(-1, 3),
        ], axis=0)
        med = np.median(ring, axis=0)
        same_frac = float(np.mean(np.max(np.abs(ring.astype(np.float32) - med), axis=1) < 16.0))
        if same_frac > 0.62:
            void_border_frames += 1
    void_border_pct = 100.0 * void_border_frames / len(frames_small)

    # 2. Color Harmony Discipline (Blocks Garish Rainbow AND Red+Cyan Dual-RGB Gamer Clutter!)
    high_sat_pcts = []
    rainbow_clash_frames = 0
    dual_rgb_frames = 0
    total_px = 320 * 180
    for f_bgr in frames_small:
        hsv = cv2.cvtColor(f_bgr, cv2.COLOR_BGR2HSV)
        H_ch, S_ch, V_ch = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
        vivid = (S_ch >= 150) & (V_ch >= 80)
        v_cnt = int(np.count_nonzero(vivid))
        high_sat_pct = 100.0 * v_cnt / total_px
        high_sat_pcts.append(high_sat_pct)
        if v_cnt >= 220:
            hb = (H_ch[vivid] // 30)
            counts = np.bincount(hb, minlength=6)
            clashing = sum(1 for c in counts if (c / v_cnt) >= 0.08 and (100.0 * c / total_px) >= 0.45)
            if clashing >= 3:
                rainbow_clash_frames += 1
            # Dual-RGB gamer clash: simultaneous high-sat warm red/orange (H<24 or H>=162)
            # AND cool electric cyan/blue (82<=H<=135) on the same frame!
            warm_red_orange = int(np.count_nonzero(vivid & ((H_ch < 24) | (H_ch >= 162))))
            cool_cyan_blue = int(np.count_nonzero(vivid & (H_ch >= 82) & (H_ch <= 135)))
            if (
                100.0 * warm_red_orange / total_px >= 0.55
                and 100.0 * cool_cyan_blue / total_px >= 0.55
                and (warm_red_orange / v_cnt) >= 0.10
                and (cool_cyan_blue / v_cnt) >= 0.10
            ):
                dual_rgb_frames += 1
    high_sat_med = float(np.median(high_sat_pcts))
    high_sat_p90 = float(np.percentile(high_sat_pcts, 90))
    rainbow_clash_pct = 100.0 * rainbow_clash_frames / len(frames_small)
    dual_rgb_pct = 100.0 * dual_rgb_frames / len(frames_small)

    # 3. Motion Energy, Kinetic Whip Cadence & Optical Flow
    maes = []
    flow_xs = []
    for i in range(1, len(grays)):
        maes.append(float(np.mean(np.abs(grays[i] - grays[i - 1]))))
        flow = cv2.calcOpticalFlowFarneback(grays[i - 1], grays[i], None, 0.5, 2, 13, 2, 5, 1.1, 0)
        mag = np.hypot(flow[:, :, 0], flow[:, :, 1])
        active = mag > 0.35
        flow_xs.append(float(np.median(flow[:, :, 0][active])) if np.count_nonzero(active) > 120 else 0.0)

    frozen_pct = 100.0 * sum(1 for m in maes if m < 0.25) / max(1, len(maes))
    hold_drift = float(np.median(maes)) if maes else 0.0
    p25_motion = float(np.percentile(maes, 25)) if maes else 0.0
    p90_motion = float(np.percentile(maes, 90)) if maes else 0.0
    speed_dynamic_ratio = p90_motion / max(0.5, p25_motion)

    # Static stall / flat PPT slide detector — DUAL-CHANNEL v7.0.0:
    #   Channel A: Full-frame stall (>= 1.8s)
    #   Channel B: Core-Stage IP-Masked & Subtitle-Masked stall (>= 2.0s)!
    #     Masks out bottom subtitle strip (y >= 146) AND right/left IP bays so an IP talking or
    #     swapping poses over a frozen background (e.g. a motionless certificate/card) CANNOT cheat QA!
    stall_spans = []
    win_n = max(4, int(round(1.8 / step_s)))
    i = 0
    while i + win_n < len(grays):
        g0, g1 = grays[i], grays[i + win_n]
        corr = float(np.corrcoef(g0.ravel(), g1.ravel())[0, 1]) if np.std(g0) > 1 and np.std(g1) > 1 else 1.0
        span_mae = float(np.mean(np.abs(g1 - g0)))
        if corr > 0.962 and span_mae < 7.0:
            stall_spans.append({"start_s": round(times[i], 2), "end_s": round(times[i + win_n], 2), "corr": round(corr, 3), "channel": "full"})
            i += win_n
        else:
            i += 2

    core_stall_spans = []
    win_core = max(5, int(round(2.0 / step_s)))
    win_struct = max(8, int(round(3.0 / step_s)))
    slices = [
        ("left_stage_ip_masked", (slice(14, 146), slice(14, 214))),
        ("right_stage_ip_masked", (slice(14, 146), slice(106, 306))),
    ]
    # Channel B1: Hard frozen Core Stage ROI >= 2.0s (IP & subtitle masked)
    i = 0
    while i + win_core < len(grays):
        g0, gm, g1 = grays[i], grays[i + win_core // 2], grays[i + win_core]
        hit_roi = None
        for rname, sl in slices:
            a_roi, m_roi_img, b_roi = g0[sl], gm[sl], g1[sl]
            if np.std(a_roi) > 5.0 and np.std(b_roi) > 5.0 and np.std(m_roi_img) > 5.0:
                c_end = float(np.corrcoef(a_roi.ravel(), b_roi.ravel())[0, 1])
                c_mid = float(np.corrcoef(a_roi.ravel(), m_roi_img.ravel())[0, 1])
                m_end = float(np.mean(np.abs(b_roi - a_roi)))
                m_mid = float(np.mean(np.abs(m_roi_img - a_roi)))
                if c_end > 0.970 and c_mid > 0.970 and m_end < 5.0 and m_mid < 4.5:
                    step_maes = [float(np.mean(np.abs(grays[k + 1][sl] - grays[k][sl]))) for k in range(i, i + win_core)]
                    med_step = float(np.median(step_maes))
                    if med_step < 1.8:
                        hit_roi = (rname, c_end, m_end, med_step)
                        break
        if hit_roi is not None:
            core_stall_spans.append({
                "start_s": round(times[i], 2),
                "end_s": round(times[i + win_core], 2),
                "corr": round(hit_roi[1], 3),
                "mae": round(hit_roi[2], 2),
                "med_step": round(hit_roi[3], 2),
                "channel": hit_roi[0],
            })
            i += win_core
        else:
            i += 2

    # Channel B2: Low-frequency (24x16) Structural Stagnation >= 3.0s on IP-masked Core Stage ROI!
    # Defeats "fake 5% micro-drift / subtle Ken-Burns cheat over an unchanged static slide"!
    if len(grays) > win_struct:
        tiny_rois = {
            rname: [cv2.resize(g[sl], (24, 16), interpolation=cv2.INTER_AREA) for g in grays]
            for rname, sl in slices
        }
        i = 0
        while i + win_struct < len(grays):
            hit_struct = None
            for rname, tlist in tiny_rois.items():
                ta, tm, tb = tlist[i], tlist[i + win_struct // 2], tlist[i + win_struct]
                if np.std(ta) > 5.0 and np.std(tm) > 5.0 and np.std(tb) > 5.0:
                    ce = float(np.corrcoef(ta.ravel(), tb.ravel())[0, 1])
                    cm = float(np.corrcoef(ta.ravel(), tm.ravel())[0, 1])
                    me = float(np.mean(np.abs(tb - ta)))
                    if ce > 0.945 and cm > 0.955 and me < 15.0:
                        # Also verify intermediate step motion isn't rapid periodic travel
                        sl = dict(slices)[rname]
                        step_maes = [float(np.mean(np.abs(grays[k + 1][sl] - grays[k][sl]))) for k in range(i, i + win_struct)]
                        if float(np.median(step_maes)) < 8.0:
                            hit_struct = (rname + "_structural_3s", ce, me)
                            break
            if hit_struct is not None:
                core_stall_spans.append({
                    "start_s": round(times[i], 2),
                    "end_s": round(times[i + win_struct], 2),
                    "corr": round(hit_struct[1], 3),
                    "mae": round(hit_struct[2], 2),
                    "channel": hit_struct[0],
                })
                i += win_struct
            else:
                i += 4

    # Transition & easing craft + kinetic whip bursts
    raw_cuts = 0
    ramped = 0
    whip_bursts = 0
    in_burst = False
    for j in range(1, len(maes) - 1):
        if maes[j] > 28.0 and maes[j - 1] < 4.5 and maes[j + 1] < 4.5:
            raw_cuts += 1
        elif maes[j] > 7.5 and (maes[j - 1] >= 2.5 or maes[j + 1] >= 2.5):
            ramped += 1
        if maes[j] >= 11.5 and (maes[j - 1] >= 4.0 or maes[j + 1] >= 4.0):
            if not in_burst:
                whip_bursts += 1
                in_burst = True
        elif maes[j] < 6.0:
            in_burst = False
    hard_cut_ratio = raw_cuts / max(1, raw_cuts + ramped)
    min_whips_needed = max(1, int(dur // 7.5)) if dur >= 5.0 else 0

    # Aimless horizontal ping-pong wobble detector
    pingpong_spans = []
    sm_fx = np.convolve(np.array(flow_xs, dtype=np.float32), np.ones(5, dtype=np.float32) / 5.0, mode="same") if len(flow_xs) >= 10 else np.array(flow_xs, dtype=np.float32)
    w8 = max(8, int(round(8.0 / step_s)))
    for s in range(0, max(1, len(sm_fx) - w8 + 1), 10):
        seg = sm_fx[s:s + w8]
        runs, cur_dir, cur_len = [], 0, 0
        for v in seg:
            d = 1 if v > 1.2 else (-1 if v < -1.2 else 0)
            if d == cur_dir and d != 0:
                cur_len += 1
            else:
                if cur_dir != 0 and cur_len >= 4:
                    runs.append(cur_dir)
                cur_dir, cur_len = d, (1 if d != 0 else 0)
        if cur_dir != 0 and cur_len >= 4:
            runs.append(cur_dir)
        revs = sum(1 for a, b in zip(runs, runs[1:]) if a != b)
        path_x = float(np.sum(np.abs(seg)))
        eff_x = float(abs(np.sum(seg))) / max(1e-5, path_x)
        # Only flag TRUE parked aimless wobble (camera stayed in front of the same scene, span_corr > 0.45),
        # NOT a forward-advancing 3D corridor slalom flying across completely different architectural stations!
        g0, g1 = grays[s], grays[min(len(grays) - 1, s + w8)]
        span_corr = float(np.corrcoef(g0.ravel(), g1.ravel())[0, 1]) if np.std(g0) > 1 and np.std(g1) > 1 else 1.0
        if revs >= 3 and path_x > 40.0 and eff_x < 0.12 and span_corr > 0.45:
            pingpong_spans.append({"start_s": round(times[s], 1), "reversals": revs, "eff_x": round(eff_x, 3), "corr": round(span_corr, 3)})

    audio_m = measure_audio(path) if astream else {"lufs": None, "true_peak_db": None}
    min_h = 460 if tier == "draft" else 1060

    # 4. Opening Hook Impact Gate (v5.1.0): First 0-2s MUST move immediately (zero dead opening!)
    #    AND full 0-10s hook sequence MUST sustain visual momentum with zero static stalls!
    hook2_maes = [maes[k] for k in range(len(maes)) if times[k + 1] <= 2.05] or maes
    hook10_maes = [maes[k] for k in range(len(maes)) if times[k + 1] <= 10.05] or maes
    hook2_mean = float(np.mean(hook2_maes)) if hook2_maes else 0.0
    hook2_max = float(np.max(hook2_maes)) if hook2_maes else 0.0
    hook2_frozen_pct = 100.0 * sum(1 for m in hook2_maes if m < 0.25) / max(1, len(hook2_maes))
    hook10_p85 = float(np.percentile(hook10_maes, 85)) if hook10_maes else 0.0
    hook10_stalls = sum(1 for sp in stall_spans if sp["start_s"] < 10.0)
    hook_ok = (
        hook2_mean >= 1.6
        and hook2_max >= 3.2
        and hook2_frozen_pct <= 25.0
        and hook10_p85 >= 4.2
        and hook10_stalls == 0
    )

    checks = [
        {"name": "resolution_tier", "pass": H >= min_h, "detail": f"{W}x{H} (tier={tier}, min_h={min_h})"},
        {"name": "aspect_match", "pass": abs(ar - target_ar) < 0.03, "detail": f"{ar:.4f} vs {aspect}"},
        {"name": "fps_30_fluid", "pass": 29.5 <= fps <= 60.5, "detail": f"{fps:.2f} fps (30fps required even in draft!)"},
        {"name": "no_void_collapse", "pass": void_border_pct <= 36.0, "detail": f"{void_border_pct:.1f}% frames surrounded by flat blank void ring (<=36%)"},
        {"name": "color_harmony_discipline", "pass": high_sat_med <= 22.0 and high_sat_p90 <= 32.0 and rainbow_clash_pct <= 15.0 and dual_rgb_pct <= 12.0, "detail": f"vivid_med={high_sat_med:.1f}% (<=22%), vivid_p90={high_sat_p90:.1f}% (<=32%), rainbow={rainbow_clash_pct:.1f}% (<=15%), dual_rgb={dual_rgb_pct:.1f}% (<=12%)"},
        {"name": "no_highlight_clip", "pass": p95_med <= 248.0 and p95_max <= 254.0, "detail": f"P95 med={p95_med:.1f}, max={p95_max:.1f}"},
        {"name": "no_black_flashes", "pass": black_flashes == 0, "detail": f"{black_flashes} dark flash frames"},
        {"name": "opening_hook_impact", "pass": hook_ok, "detail": f"0-2s mean={hook2_mean:.2f} (>=1.6), max={hook2_max:.2f} (>=3.2), frozen={hook2_frozen_pct:.1f}% (<=25%); 0-10s p85={hook10_p85:.2f} (>=4.2), stalls={hook10_stalls}"},
        {"name": "no_dead_frames", "pass": frozen_pct <= 16.0 and hold_drift >= 0.45, "detail": f"frozen={frozen_pct:.1f}%, drift={hold_drift:.2f}"},
        {"name": "no_static_stalls", "pass": len(stall_spans) == 0 and len(core_stall_spans) == 0, "detail": f"{len(stall_spans)} full stalls >=1.8s, {len(core_stall_spans)} IP-masked core-stage stalls >=2.0s" + (f" (sample: {(stall_spans + core_stall_spans)[:3]})" if (stall_spans or core_stall_spans) else "")},
        {"name": "cinema_easing_dynamics", "pass": p90_motion >= 5.5 and speed_dynamic_ratio >= 1.55, "detail": f"p25_mae={p25_motion:.2f}, p90_mae={p90_motion:.2f} (>=5.5), speed_ratio={speed_dynamic_ratio:.2f}x (>=1.55x)"},
        {"name": "transition_easing_craft", "pass": hard_cut_ratio <= 0.40, "detail": f"raw_cuts={raw_cuts}, ramped={ramped}, ratio={hard_cut_ratio:.3f}"},
        {"name": "no_aimless_pingpong", "pass": len(pingpong_spans) == 0, "detail": f"{len(pingpong_spans)} aimless >=3-rev wobble spans"},
    ]
    if require_audio:
        lufs, tp = audio_m["lufs"], audio_m["true_peak_db"]
        ok_a = (astream is not None) and (lufs is not None) and (-16.8 <= lufs <= -11.5) and (tp is not None) and (tp <= -0.2)
        checks.append({"name": "audio_master", "pass": ok_a, "detail": f"LUFS={lufs}, peak={tp} dBFS"})

    return {
        "file": str(path),
        "tier": tier,
        "resolution": f"{W}x{H}",
        "fps": round(fps, 2),
        "duration_s": round(dur, 2),
        "all_pass": all(c["pass"] for c in checks),
        "checks": checks,
    }


def run_self_test():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        good_p, frz_p, rainbow_p, dual_rgb_p, void_p, dead_hook_p, ip_stall_p = (
            td / "good.mp4", td / "frz.mp4", td / "rainbow.mp4",
            td / "dual_rgb.mp4", td / "void.mp4", td / "dead_hook.mp4", td / "ip_stall.mp4",
        )

        def mk(out_p, mode, n=90):
            vw = cv2.VideoWriter(str(out_p), cv2.VideoWriter_fourcc(*"mp4v"), 30.0, (854, 480))
            for f in range(n):
                if mode == "void":
                    img = np.full((480, 854, 3), (220, 215, 205), dtype=np.uint8)
                    cx = 300 + (f * 3) % 120
                    cv2.rectangle(img, (cx, 180), (cx + 180, 320), (80, 70, 60), -1)
                elif mode == "rainbow":
                    img = np.zeros((480, 854, 3), dtype=np.uint8)
                    shift = (f * 14) % 854
                    colors = [(0, 255, 255), (255, 255, 0), (0, 0, 255), (0, 255, 0), (255, 0, 255)]
                    for k, col in enumerate(colors):
                        x0 = (k * 170 + shift) % 854
                        cv2.rectangle(img, (x0, 0), (min(854, x0 + 165), 480), col, -1)
                elif mode == "dual_rgb":
                    img = np.full((480, 854, 3), (28, 22, 18), dtype=np.uint8)
                    shift = (f * 10) % 240
                    for gx in range(-120, 960, 120):
                        x = gx + shift
                        cv2.rectangle(img, (x, 40), (x + 28, 440), (20, 80, 245), -1)
                        cv2.rectangle(img, (x + 42, 40), (x + 70, 440), (240, 215, 35), -1)
                elif mode == "dead_hook":
                    # First 2.0s (60 frames) completely frozen, then active motion 2.0-4.0s!
                    img = np.full((480, 854, 3), (48, 42, 38), dtype=np.uint8)
                    dx = 0 if f < 60 else int(round(((f - 60) / float(max(1, n - 60))) ** 1.4 * 900))
                    for gx in range(-200, 1400, 70):
                        x = (gx - dx) % 1054 - 100
                        col = (108, 98, 88) if ((gx // 70) % 2 == 0) else (76, 68, 60)
                        cv2.rectangle(img, (x, 0), (x + 48, 480), col, -1)
                        cv2.rectangle(img, (x + 8, 90), (x + 36, 150), (30, 85, 220), -1)
                elif mode == "ip_stall":
                    # Frozen voucher/card on left-center stage while corner IP & bottom subtitle bounce wildly!
                    img = np.full((480, 854, 3), (24, 26, 32), dtype=np.uint8)
                    # Static left-center hero voucher (ZERO camera or stage motion!)
                    cv2.rectangle(img, (80, 90), (490, 355), (240, 240, 238), -1)
                    cv2.rectangle(img, (110, 140), (460, 210), (22, 24, 28), -1)
                    cv2.circle(img, (430, 305), 36, (20, 81, 242), -1)
                    # Wildly moving right-bay IP + flashing subtitle bar trying to cheat global MAE!
                    ip_y = 180 + int(35 * math.sin(f * 0.45))
                    cv2.rectangle(img, (610, ip_y), (820, 470), (235, 235, 235) if (f // 6) % 2 == 0 else (180, 190, 210), -1)
                    cv2.rectangle(img, (210, 418), (644, 466), (12, 14, 18), -1)
                    cv2.rectangle(img, (230 + (f * 9) % 240, 432), (350 + (f * 9) % 240, 452), (240, 240, 240), -1)
                else:
                    # World-filled architectural neutral + kinetic opening push-in -> brisk mid whip -> silky settle!
                    img = np.full((480, 854, 3), (48, 42, 38), dtype=np.uint8)
                    u = f / float(max(1, n - 1))
                    # Immediate kinetic motion at frame 0 (fast-in -> mid surge -> gentle hold)
                    curve = 0.28 * (1.0 - (1.0 - min(1.0, u * 3.0)) ** 2.4) + 0.72 * ((u ** 2.6) / (u ** 2.6 + (1.0 - u) ** 2.6 + 1e-6))
                    dx = 0 if mode == "frozen" else int(round(curve * 1450))
                    for gx in range(-200, 1400, 70):
                        x = (gx - dx) % 1054 - 100
                        col = (108, 98, 88) if ((gx // 70) % 2 == 0) else (76, 68, 60)
                        cv2.rectangle(img, (x, 0), (x + 48, 480), col, -1)
                        cv2.rectangle(img, (x + 8, 90), (x + 36, 150), (30, 85, 220), -1)
                vw.write(img)
            vw.release()

        mk(good_p, "good", 90); mk(frz_p, "frozen", 90); mk(rainbow_p, "rainbow", 90)
        mk(dual_rgb_p, "dual_rgb", 90); mk(void_p, "void", 90); mk(dead_hook_p, "dead_hook", 120)
        mk(ip_stall_p, "ip_stall", 90)
        r_good = analyze_video(good_p, "draft")
        assert r_good["all_pass"], f"good clip should PASS: {r_good}"
        assert not analyze_video(frz_p, "draft")["all_pass"], "frozen clip should FAIL"
        r_rb = analyze_video(rainbow_p, "draft")
        assert not next(c for c in r_rb["checks"] if c["name"] == "color_harmony_discipline")["pass"], "rainbow clip should FAIL color_harmony"
        r_drgb = analyze_video(dual_rgb_p, "draft")
        assert not next(c for c in r_drgb["checks"] if c["name"] == "color_harmony_discipline")["pass"], "dual-RGB red+cyan clip should FAIL color_harmony"
        r_vd = analyze_video(void_p, "draft")
        assert not next(c for c in r_vd["checks"] if c["name"] == "no_void_collapse")["pass"], "floating slab void clip should FAIL no_void_collapse"
        r_dh = analyze_video(dead_hook_p, "draft")
        assert not next(c for c in r_dh["checks"] if c["name"] == "opening_hook_impact")["pass"], "dead 0-2s opening clip should FAIL opening_hook_impact"
        r_ip = analyze_video(ip_stall_p, "draft")
        assert not next(c for c in r_ip["checks"] if c["name"] == "no_static_stalls")["pass"], f"IP-masked static stage should FAIL no_static_stalls: {r_ip}"
        print("AUDIT_V2_SELF_TEST: PASS (7/7 verified: good=PASS, frozen=FAIL, rainbow=FAIL, dual_rgb=FAIL, void_collapse=FAIL, dead_hook=FAIL, ip_masked_stall=FAIL)")


def main():
    ap = argparse.ArgumentParser(description="Ruthless v2.0 QA verifier for procedural-orange-cinema-blender.")
    ap.add_argument("video", nargs="?")
    ap.add_argument("--tier", choices=["draft", "master", "ultra"], default="master")
    ap.add_argument("--aspect", default="16:9")
    ap.add_argument("--require-audio", action="store_true")
    ap.add_argument("--promote-to", default=None)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return
    if not args.video:
        ap.error("Provide video path or --self-test")

    res = analyze_video(Path(args.video), tier=args.tier, aspect=args.aspect, require_audio=args.require_audio)
    if args.promote_to:
        if res["all_pass"]:
            Path(args.promote_to).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(args.video, args.promote_to)
            res["promoted"] = str(args.promote_to)
        else:
            res["promoted"] = None
    print(json.dumps(res, indent=2, ensure_ascii=False))
    sys.exit(0 if res["all_pass"] else 2)


if __name__ == "__main__":
    main()
