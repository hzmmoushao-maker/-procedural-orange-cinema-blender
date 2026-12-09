#!/usr/bin/env python3
"""Ruthless Technical QA Verifier & Promoter for procedural-orange-cinema-blender (v8.0.0).

Resolves false positives while keeping strict enforcement across all cinema failure modes:
  1. `no_void_collapse`: Blocks collapsed floating 3D islands exposing uniform non-noir void borders,
     while cleanly passing intentional minimalist 2.5D paper (`>= 55%` active framing) & matte noir/darkroom floors (`luma < 26`).
  2. `color_harmony_discipline`: Blocks garish rainbow clutter AND red/orange + cyan/blue dual-RGB clashes.
  3. `opening_hook_impact`: Blocks dead/static first 2.0s openings & sluggish 0-10s hook sequences.
  4. `kinetic_whip_cadence` & `cinema_easing_dynamics`: Verifies 30-60fps fluidity + clean speed-graph contrast
     calibrated for rock-steady locked holds + smooth monotonic moves (`p90 >= 3.8`, `p90/max(0.35,p25) >= 1.55`).
  5. `no_static_stalls` (DUAL-CHANNEL IP-MASKED) & `no_dead_frames`: Honors rock-steady locked holds with genuine
     internal prop/chart evolution (`8x5` sub-tile `max_tile_mae >= 6.5` or `frac(|diff|>16) >= 0.006`), while STILL
     blocking dead backgrounds masked only by corner IP / subtitle motion!
  6. `no_black_flashes` & `no_highlight_clip` cut-bridge awareness: Exempts frames within `+-0.15s` of registered
     `cut_times` (`--cut-times-json`) for planned 1-frame `tilt_black` / `flash_white` bridges.
  7. `generate_contact_sheet` (`--contact-sheet <out.png>`): Crisp 4-column `0.25s`-step contact sheet covering
     0-10s hook + `+-0.5s` around every registered cut!
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import List, Optional, Tuple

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
    p = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    lufs_m = re.findall(r"I:\s*(-?\d+\.\d+)\s*LUFS", p.stderr)
    peak_m = re.findall(r"Peak:\s*(-?\d+\.\d+)\s*dBFS", p.stderr)
    return {
        "lufs": float(lufs_m[-1]) if lufs_m else None,
        "true_peak_db": float(peak_m[-1]) if peak_m else None,
    }


def load_cut_times(json_path: Optional[Path]) -> List[float]:
    if not json_path:
        return []
    raw = json.loads(Path(json_path).read_text(encoding="utf-8"))
    if isinstance(raw, dict):
        items = raw.get("cut_events") or raw.get("cut_times") or raw.get("cuts") or []
    elif isinstance(raw, list):
        items = raw
    else:
        items = []
    out: List[float] = []
    for it in items:
        if isinstance(it, (int, float)):
            out.append(float(it))
        elif isinstance(it, dict):
            for k in ("t", "time", "t_cut", "timestamp"):
                if k in it and it[k] is not None:
                    out.append(float(it[k]))
                    break
    return sorted(out)


def _pair_is_alive(g0: np.ndarray, g1: np.ndarray) -> Tuple[bool, float]:
    """Return (is_alive, global_mae). Honors local prop evolution via 16x9 tile MAE and changed pixels."""
    diff = np.abs(g1 - g0)
    mae = float(np.mean(diff))
    if mae >= 0.25:
        return True, mae
    changed_frac = float(np.mean(diff > 14.0))
    if changed_frac >= 0.0025:
        return True, mae
    h, w = diff.shape
    bh, bw = h // 9, w // 16
    if bh > 0 and bw > 0:
        tiles = diff[: bh * 9, : bw * 16].reshape(9, bh, 16, bw).mean(axis=(1, 3))
        if float(np.max(tiles)) >= 3.2:
            return True, mae
    return False, mae


def _roi_has_local_evolution(
    a_roi: np.ndarray,
    b_roi: np.ndarray,
    m_roi: Optional[np.ndarray] = None,
) -> bool:
    """Return True ONLY if an ROI shows genuine visible evolution across multiple tiles
    (v8.2.0: blocks tiny single-LED / cursor flickers from excusing 2-5s frozen cameras!)."""
    pairs = [(a_roi, b_roi)]
    if m_roi is not None:
        pairs.append((a_roi, m_roi))
        pairs.append((m_roi, b_roi))
    for a, b in pairs:
        diff = np.abs(b - a)
        if float(np.mean(diff > 16.0)) >= 0.015:
            return True
        h, w = diff.shape
        bh, bw = h // 5, w // 8
        if bh > 0 and bw > 0:
            tiles = diff[: bh * 5, : bw * 8].reshape(5, bh, 8, bw).mean(axis=(1, 3))
            if int(np.count_nonzero(tiles >= 12.0)) >= 3:
                return True
    return False


def _is_void_collapse_frame(f_bgr: np.ndarray) -> bool:
    """Catch collapsed floating 3D islands in non-noir empty voids without false-failing 2.5D paper/noir."""
    ring = np.concatenate([
        f_bgr[:14, :].reshape(-1, 3),
        f_bgr[:, :16].reshape(-1, 3),
        f_bgr[:, -16:].reshape(-1, 3),
    ], axis=0)
    med = np.median(ring, axis=0)
    ring_f = ring.astype(np.float32)
    same_frac = float(np.mean(np.max(np.abs(ring_f - med), axis=1) < 16.0))
    ring_luma = ring_f[:, 0] * 0.114 + ring_f[:, 1] * 0.587 + ring_f[:, 2] * 0.299
    border_std = float(np.std(ring_luma))
    border_luma = float(np.median(ring_luma))

    if not (same_frac > 0.72 and border_std < 4.5 and border_luma >= 26.0):
        return False

    diff_bg = np.max(np.abs(f_bgr.astype(np.float32) - med), axis=2)
    bg_frac = float(np.mean(diff_bg < 18.0))
    if bg_frac <= 0.72:
        return False

    active = diff_bg >= 20.0
    ys, xs = np.where(active)
    if len(xs) == 0:
        return True
    h, w = f_bgr.shape[:2]
    inner_w_frac = float(xs.max() - xs.min() + 1) / float(w)
    inner_h_frac = float(ys.max() - ys.min() + 1) / float(h)
    return inner_w_frac < 0.55 and inner_h_frac < 0.55


def analyze_video(
    path: Path,
    tier: str = "master",
    aspect: str = "16:9",
    require_audio: bool = False,
    cut_times: Optional[List[float]] = None,
):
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
    frames_small: List[np.ndarray] = []
    times: List[float] = []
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

    cuts = [float(ct) for ct in (cut_times or [])]
    near_cut = [any(abs(t - ct) <= 0.15 for ct in cuts) for t in times]

    grays = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32) for f in frames_small]
    p50s = [float(np.percentile(g, 50)) for g in grays]
    p95s = [float(np.percentile(g, 95)) for g in grays]
    p99s = [float(np.percentile(g, 99)) for g in grays]

    # Cut-bridge awareness: exempt intentional +-0.15s frames around registered cuts
    non_cut_p95s = [p95s[k] for k in range(len(p95s)) if not near_cut[k]] or p95s
    p95_med = float(np.median(non_cut_p95s))
    p95_max = float(np.max(non_cut_p95s))
    black_flashes = sum(1 for k, v in enumerate(p99s) if v < 18.0 and not near_cut[k])
    white_flashes = sum(
        1 for k in range(len(grays))
        if not near_cut[k] and p95s[k] >= 252.0 and p50s[k] >= 245.0
    )

    # 1. Void Collapse Detector (v8.0.0: allows 2.5D paper & distance-faded noir!)
    void_border_frames = sum(1 for f_bgr in frames_small if _is_void_collapse_frame(f_bgr))
    void_border_pct = 100.0 * void_border_frames / len(frames_small)

    # 2. Color Harmony Discipline
    high_sat_pcts: List[float] = []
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
            hb = H_ch[vivid] // 30
            counts = np.bincount(hb, minlength=6)
            clashing = sum(1 for c in counts if (c / v_cnt) >= 0.08 and (100.0 * c / total_px) >= 0.45)
            if clashing >= 3:
                rainbow_clash_frames += 1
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

    # 3. Motion Energy, Local Tile Activity & Optical Flow
    maes: List[float] = []
    pair_alive: List[bool] = []
    flow_xs: List[float] = []
    for i in range(1, len(grays)):
        alive, m = _pair_is_alive(grays[i - 1], grays[i])
        maes.append(m)
        pair_alive.append(alive)
        flow = cv2.calcOpticalFlowFarneback(grays[i - 1], grays[i], None, 0.5, 2, 13, 2, 5, 1.1, 0)
        mag = np.hypot(flow[:, :, 0], flow[:, :, 1])
        active = mag > 0.35
        flow_xs.append(float(np.median(flow[:, :, 0][active])) if np.count_nonzero(active) > 120 else 0.0)

    frozen_pct = 100.0 * sum(1 for al in pair_alive if not al) / max(1, len(pair_alive))
    hold_drift = float(np.median(maes)) if maes else 0.0
    p25_motion = float(np.percentile(maes, 25)) if maes else 0.0
    p90_motion = float(np.percentile(maes, 90)) if maes else 0.0
    speed_dynamic_ratio = p90_motion / max(0.35, p25_motion)

    # 4. Dual-Channel Static Stall Detector (Honors internal prop/chart evolution!)
    stall_spans: List[dict] = []
    win_n = max(4, int(round(1.8 / step_s)))
    i = 0
    while i + win_n < len(grays):
        g0, gm, g1 = grays[i], grays[i + win_n // 2], grays[i + win_n]
        corr = float(np.corrcoef(g0.ravel(), g1.ravel())[0, 1]) if np.std(g0) > 1 and np.std(g1) > 1 else 1.0
        span_mae = float(np.mean(np.abs(g1 - g0)))
        if corr > 0.962 and span_mae < 7.0 and not _roi_has_local_evolution(g0, g1, gm):
            stall_spans.append({
                "start_s": round(times[i], 2),
                "end_s": round(times[i + win_n], 2),
                "corr": round(corr, 3),
                "channel": "full",
            })
            i += win_n
        else:
            i += 2

    core_stall_spans: List[dict] = []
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
                    if not _roi_has_local_evolution(a_roi, b_roi, m_roi_img):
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

    # Channel B2: Low-frequency (24x16) Structural Stagnation >= 3.0s on IP-masked Core Stage ROI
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
                        sl = dict(slices)[rname]
                        if not _roi_has_local_evolution(
                            grays[i][sl], grays[i + win_struct][sl], grays[i + win_struct // 2][sl]
                        ):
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

    # 5. Transition & easing craft + kinetic whip bursts
    raw_cuts = 0
    ramped = 0
    for j in range(1, len(maes) - 1):
        if near_cut[j] or near_cut[j + 1]:
            continue
        if maes[j] > 28.0 and maes[j - 1] < 4.5 and maes[j + 1] < 4.5:
            raw_cuts += 1
        elif maes[j] > 7.5 and (maes[j - 1] >= 2.5 or maes[j + 1] >= 2.5):
            ramped += 1
    hard_cut_ratio = raw_cuts / max(1, raw_cuts + ramped)

    # 6. Aimless horizontal ping-pong wobble detector
    pingpong_spans: List[dict] = []
    sm_fx = (
        np.convolve(np.array(flow_xs, dtype=np.float32), np.ones(5, dtype=np.float32) / 5.0, mode="same")
        if len(flow_xs) >= 10
        else np.array(flow_xs, dtype=np.float32)
    )
    w8 = max(8, int(round(8.0 / step_s)))
    for s in range(0, max(1, len(sm_fx) - w8 + 1), 10):
        seg = sm_fx[s : s + w8]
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
        g0, g1 = grays[s], grays[min(len(grays) - 1, s + w8)]
        span_corr = float(np.corrcoef(g0.ravel(), g1.ravel())[0, 1]) if np.std(g0) > 1 and np.std(g1) > 1 else 1.0
        if revs >= 3 and path_x > 40.0 and eff_x < 0.12 and span_corr > 0.45:
            pingpong_spans.append({"start_s": round(times[s], 1), "reversals": revs, "eff_x": round(eff_x, 3), "corr": round(span_corr, 3)})

    audio_m = measure_audio(path) if astream else {"lufs": None, "true_peak_db": None}
    min_h = 460 if tier == "draft" else 1060

    # 7. Opening Hook Impact Gate
    hook2_idx = [k for k in range(len(maes)) if times[k + 1] <= 2.05] or list(range(len(maes)))
    hook10_idx = [k for k in range(len(maes)) if times[k + 1] <= 10.05] or list(range(len(maes)))
    hook2_maes = [maes[k] for k in hook2_idx]
    hook10_maes = [maes[k] for k in hook10_idx]
    hook2_mean = float(np.mean(hook2_maes)) if hook2_maes else 0.0
    hook2_max = float(np.max(hook2_maes)) if hook2_maes else 0.0
    hook2_frozen_pct = 100.0 * sum(1 for k in hook2_idx if not pair_alive[k]) / max(1, len(hook2_idx))
    hook10_p85 = float(np.percentile(hook10_maes, 85)) if hook10_maes else 0.0
    hook10_stalls = sum(1 for sp in (stall_spans + core_stall_spans) if sp["start_s"] < 10.0)
    hook_ok = (
        (hook2_mean >= 1.6 or hook2_frozen_pct <= 25.0)
        and hook2_max >= 2.2
        and hook2_frozen_pct <= 25.0
        and (hook10_p85 >= 3.2 or hook2_frozen_pct <= 15.0)
        and hook10_stalls == 0
    )
    # Strict dead-hook guard: if both mean & max are tiny AND frozen > 25%, definitely fail
    if hook2_mean < 1.0 and hook2_max < 2.2:
        hook_ok = False

    checks = [
        {"name": "resolution_tier", "pass": H >= min_h, "detail": f"{W}x{H} (tier={tier}, min_h={min_h})"},
        {"name": "aspect_match", "pass": abs(ar - target_ar) < 0.03, "detail": f"{ar:.4f} vs {aspect}"},
        {"name": "fps_30_fluid", "pass": 29.5 <= fps <= 60.5, "detail": f"{fps:.2f} fps (30fps required even in draft!)"},
        {"name": "no_void_collapse", "pass": void_border_pct <= 36.0, "detail": f"{void_border_pct:.1f}% frames with collapsed floating island in non-noir void (<=36%)"},
        {"name": "color_harmony_discipline", "pass": high_sat_med <= 22.0 and high_sat_p90 <= 32.0 and rainbow_clash_pct <= 15.0 and dual_rgb_pct <= 12.0, "detail": f"vivid_med={high_sat_med:.1f}% (<=22%), vivid_p90={high_sat_p90:.1f}% (<=32%), rainbow={rainbow_clash_pct:.1f}% (<=15%), dual_rgb={dual_rgb_pct:.1f}% (<=12%)"},
        {"name": "no_highlight_clip", "pass": p95_med <= 248.0 and p95_max <= 254.0 and white_flashes == 0, "detail": f"P95 med={p95_med:.1f}, max={p95_max:.1f}, white_flashes={white_flashes} (cuts exempted={len(cuts)})"},
        {"name": "no_black_flashes", "pass": black_flashes == 0, "detail": f"{black_flashes} unregistered dark flash frames (cuts exempted={len(cuts)})"},
        {"name": "opening_hook_impact", "pass": hook_ok, "detail": f"0-2s mean={hook2_mean:.2f}, max={hook2_max:.2f}, frozen={hook2_frozen_pct:.1f}% (<=25%); 0-10s p85={hook10_p85:.2f}, stalls={hook10_stalls}"},
        {"name": "no_dead_frames", "pass": frozen_pct <= 22.0, "detail": f"frozen={frozen_pct:.1f}% (<=22.0%, global+local tile activity), drift={hold_drift:.2f}"},
        {"name": "no_static_stalls", "pass": len(stall_spans) == 0 and len(core_stall_spans) == 0, "detail": f"{len(stall_spans)} full stalls >=1.8s, {len(core_stall_spans)} IP-masked core-stage stalls >=2.0s" + (f" (sample: {(stall_spans + core_stall_spans)[:3]})" if (stall_spans or core_stall_spans) else "")},
        {"name": "cinema_easing_dynamics", "pass": p90_motion >= 3.8 and speed_dynamic_ratio >= 1.55, "detail": f"p25_mae={p25_motion:.2f}, p90_mae={p90_motion:.2f} (>=3.8), speed_ratio={speed_dynamic_ratio:.2f}x (>=1.55x)"},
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


def generate_contact_sheet(
    video_path: Path,
    out_png: Path,
    step_s: float = 0.25,
    spans: Optional[List[Tuple[float, float]]] = None,
    cut_times: Optional[List[float]] = None,
) -> Path:
    """Sample 0-10s hook + +-0.5s around registered cuts at 0.25s step into a 4-column PNG (<=40 tiles)."""
    video_path = Path(video_path)
    out_png = Path(out_png)
    info = ffprobe_info(video_path)
    vstream = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), None)
    if not vstream:
        raise RuntimeError(f"No video stream in {video_path}")
    fps = parse_fps(vstream.get("avg_frame_rate") or vstream.get("r_frame_rate")) or 30.0
    dur = float(info.get("format", {}).get("duration") or vstream.get("duration") or 0.0)
    cuts = sorted(float(ct) for ct in (cut_times or []))

    if spans is None:
        target_spans: List[Tuple[float, float]] = [(0.0, min(dur, 10.0))]
        for ct in cuts:
            target_spans.append((max(0.0, ct - 0.5), min(dur, ct + 0.5)))
    else:
        target_spans = [(max(0.0, float(a)), min(dur, float(b))) for a, b in spans]

    raw_ts: List[float] = []
    step = max(0.05, float(step_s))
    for a, b in target_spans:
        t = a
        while t <= b + 1e-4:
            raw_ts.append(round(min(max(0.0, dur - 1.0 / max(1.0, fps)), t), 3))
            t += step
    for ct in cuts:
        if 0.0 <= ct <= dur:
            raw_ts.append(round(ct, 3))

    # Deduplicate within 0.04s & cap cleanly to <= 40 tiles
    raw_ts.sort()
    ts: List[float] = []
    for t in raw_ts:
        if not ts or abs(t - ts[-1]) >= 0.04:
            ts.append(t)
    if len(ts) > 40:
        pick_idx = np.linspace(0, len(ts) - 1, 40, dtype=int)
        ts = [ts[i] for i in pick_idx]
    if not ts:
        ts = [0.0]

    target_frames = {int(round(t * fps)): t for t in ts}
    max_f_idx = max(target_frames.keys())
    sampled: dict = {}

    cap = cv2.VideoCapture(str(video_path))
    f_idx = 0
    while f_idx <= max_f_idx:
        ok = cap.grab()
        if not ok:
            break
        if f_idx in target_frames:
            ok_ret, bgr = cap.retrieve()
            if ok_ret:
                sampled[f_idx] = bgr
        f_idx += 1
    cap.release()

    cols = 4
    tile_w, tile_h = 426, 240
    pad, gap = 16, 12
    rows = max(1, math.ceil(len(ts) / cols))
    canvas_w = pad * 2 + cols * tile_w + (cols - 1) * gap
    canvas_h = pad * 2 + rows * tile_h + (rows - 1) * gap
    sheet = np.full((canvas_h, canvas_w, 3), (13, 14, 14), dtype=np.uint8)

    sorted_items = [(int(round(t * fps)), t) for t in ts]
    for idx_t, (fnum, t_sec) in enumerate(sorted_items):
        r, c = divmod(idx_t, cols)
        x0 = pad + c * (tile_w + gap)
        y0 = pad + r * (tile_h + gap)
        bgr = sampled.get(fnum)
        if bgr is not None:
            tile = cv2.resize(bgr, (tile_w, tile_h), interpolation=cv2.INTER_AREA)
        else:
            tile = np.full((tile_h, tile_w, 3), (24, 25, 28), dtype=np.uint8)

        is_cut = any(abs(t_sec - ct) <= 0.15 for ct in cuts)
        label = f"{t_sec:05.2f}s" + (" [CUT]" if is_cut else "")
        pill_w = 132 if is_cut else 84
        cv2.rectangle(tile, (8, 8), (8 + pill_w, 34), (20, 81, 242) if is_cut else (12, 13, 16), -1)
        cv2.putText(tile, label, (14, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (240, 240, 236), 1, cv2.LINE_AA)
        cv2.rectangle(tile, (0, 0), (tile_w - 1, tile_h - 1), (56, 58, 62), 1)
        sheet[y0 : y0 + tile_h, x0 : x0 + tile_w] = tile

    out_png.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_png), sheet)
    return out_png


def run_self_test():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        paths = {
            name: td / f"{name}.mp4"
            for name in (
                "good", "frozen", "rainbow", "dual_rgb", "void",
                "dead_hook", "ip_stall", "locked_hold_prop", "cut_bridge",
                "paper_25d", "noir_darkroom",
            )
        }

        def mk(out_p: Path, mode: str, n: int = 90):
            vw = cv2.VideoWriter(str(out_p), cv2.VideoWriter_fourcc(*"mp4v"), 30.0, (854, 480))
            for f in range(n):
                if mode == "void":
                    img = np.full((480, 854, 3), (220, 215, 205), dtype=np.uint8)
                    cx = 300 + (f * 3) % 120
                    cv2.rectangle(img, (cx, 180), (cx + 180, 320), (80, 70, 60), -1)
                elif mode == "paper_25d":
                    # Clean minimalist 2.5D paper (#ECECEB) with 72%-wide typography/diagram + smooth swipe-in
                    img = np.full((480, 854, 3), (235, 236, 236), dtype=np.uint8)
                    u = f / float(max(1, n - 1))
                    swipe = min(1.0, u * 3.5)
                    x_span = int(110 + 615 * swipe)
                    cv2.rectangle(img, (110, 72), (max(116, x_span), 134), (16, 13, 12), -1)
                    bar_w = int(60 + 540 * u)
                    cv2.rectangle(img, (110, 200), (110 + bar_w, 265), (20, 81, 242), -1)
                    cv2.rectangle(img, (110, 295), (725, 360), (205, 206, 208), -1)
                    cv2.rectangle(img, (110, 295), (110 + int(bar_w * 0.85), 360), (16, 13, 12), -1)
                elif mode == "noir_darkroom":
                    # Matte noir darkroom (#08090C, luma < 26) with central kinetic prop
                    img = np.full((480, 854, 3), (12, 9, 8), dtype=np.uint8)
                    u = f / float(max(1, n - 1))
                    cx = int(180 + 490 * (0.25 * min(1.0, u * 3.0) + 0.75 * u))
                    cv2.rectangle(img, (max(120, cx - 120), 110), (min(734, cx + 120), 370), (230, 230, 228), -1)
                    cv2.circle(img, (cx, 240), 48, (20, 81, 242), -1)
                elif mode == "locked_hold_prop":
                    # 0.0-0.6s brisk header/card swipe-in reveal, then 0.6-3.0s rock-steady locked camera with growing core-stage bars!
                    img = np.full((480, 854, 3), (235, 236, 236), dtype=np.uint8)
                    if f < 18:
                        k = f / 18.0
                        e = 1.0 - (1.0 - k) ** 2.4
                        x_end = int(120 + 620 * e)
                        cv2.rectangle(img, (120, 64), (x_end, 146), (16, 13, 12), -1)
                        cv2.rectangle(img, (120, 165), (x_end, 385), (218, 219, 221), -1)
                    else:
                        cv2.rectangle(img, (120, 64), (740, 146), (16, 13, 12), -1)
                        cv2.rectangle(img, (120, 165), (740, 385), (218, 219, 221), -1)
                    p = (f / float(max(1, n - 1)))
                    # Evolving core-stage diagram inside BOTH left & right IP-masked ROIs (x=210..620)
                    w1 = int(20 + 390 * p)
                    w2 = int(20 + 320 * (p ** 0.8))
                    w3 = int(20 + 410 * (p ** 1.15))
                    cv2.rectangle(img, (210, 185), (210 + w1, 230), (20, 81, 242), -1)
                    cv2.rectangle(img, (210, 252), (210 + w2, 297), (16, 13, 12), -1)
                    cv2.rectangle(img, (210, 319), (210 + w3, 364), (20, 81, 242), -1)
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
                    img = np.full((480, 854, 3), (48, 42, 38), dtype=np.uint8)
                    dx = 0 if f < 60 else int(round(((f - 60) / float(max(1, n - 60))) ** 1.4 * 900))
                    for gx in range(-200, 1400, 70):
                        x = (gx - dx) % 1054 - 100
                        col = (108, 98, 88) if ((gx // 70) % 2 == 0) else (76, 68, 60)
                        cv2.rectangle(img, (x, 0), (x + 48, 480), col, -1)
                        cv2.rectangle(img, (x + 8, 90), (x + 36, 150), (30, 85, 220), -1)
                elif mode == "ip_stall":
                    img = np.full((480, 854, 3), (24, 26, 32), dtype=np.uint8)
                    cv2.rectangle(img, (80, 90), (490, 355), (240, 240, 238), -1)
                    cv2.rectangle(img, (110, 140), (460, 210), (22, 24, 28), -1)
                    cv2.circle(img, (430, 305), 36, (20, 81, 242), -1)
                    ip_y = 180 + int(35 * math.sin(f * 0.45))
                    cv2.rectangle(img, (610, ip_y), (820, 470), (235, 235, 235) if (f // 6) % 2 == 0 else (180, 190, 210), -1)
                    cv2.rectangle(img, (210, 418), (644, 466), (12, 14, 18), -1)
                    cv2.rectangle(img, (230 + (f * 9) % 240, 432), (350 + (f * 9) % 240, 452), (240, 240, 240), -1)
                else:
                    if mode == "cut_bridge" and f == 30:
                        img = np.zeros((480, 854, 3), dtype=np.uint8)
                    elif mode == "cut_bridge" and f == 60:
                        img = np.full((480, 854, 3), 255, dtype=np.uint8)
                    else:
                        img = np.full((480, 854, 3), (48, 42, 38), dtype=np.uint8)
                        u = f / float(max(1, n - 1))
                        curve = 0.28 * (1.0 - (1.0 - min(1.0, u * 3.0)) ** 2.4) + 0.72 * ((u ** 2.6) / (u ** 2.6 + (1.0 - u) ** 2.6 + 1e-6))
                        dx = 0 if mode == "frozen" else int(round(curve * 1450))
                        for gx in range(-200, 1400, 70):
                            x = (gx - dx) % 1054 - 100
                            col = (108, 98, 88) if ((gx // 70) % 2 == 0) else (76, 68, 60)
                            cv2.rectangle(img, (x, 0), (x + 48, 480), col, -1)
                            cv2.rectangle(img, (x + 8, 90), (x + 36, 150), (30, 85, 220), -1)
                vw.write(img)
            vw.release()

        for k, p in paths.items():
            mk(p, k, 120 if k == "dead_hook" else 90)

        r_good = analyze_video(paths["good"], "draft")
        assert r_good["all_pass"], f"good clip should PASS: {r_good}"
        assert not analyze_video(paths["frozen"], "draft")["all_pass"], "frozen clip should FAIL"
        r_rb = analyze_video(paths["rainbow"], "draft")
        assert not next(c for c in r_rb["checks"] if c["name"] == "color_harmony_discipline")["pass"]
        r_drgb = analyze_video(paths["dual_rgb"], "draft")
        assert not next(c for c in r_drgb["checks"] if c["name"] == "color_harmony_discipline")["pass"]
        r_vd = analyze_video(paths["void"], "draft")
        assert not next(c for c in r_vd["checks"] if c["name"] == "no_void_collapse")["pass"]
        r_dh = analyze_video(paths["dead_hook"], "draft")
        assert not next(c for c in r_dh["checks"] if c["name"] == "opening_hook_impact")["pass"]
        r_ip = analyze_video(paths["ip_stall"], "draft")
        assert not next(c for c in r_ip["checks"] if c["name"] == "no_static_stalls")["pass"]

        # New v8.0.0 checks
        r_paper = analyze_video(paths["paper_25d"], "draft")
        assert next(c for c in r_paper["checks"] if c["name"] == "no_void_collapse")["pass"], f"2.5D paper should PASS no_void_collapse: {r_paper}"
        r_noir = analyze_video(paths["noir_darkroom"], "draft")
        assert next(c for c in r_noir["checks"] if c["name"] == "no_void_collapse")["pass"], f"Matte noir darkroom should PASS no_void_collapse: {r_noir}"

        r_locked = analyze_video(paths["locked_hold_prop"], "draft")
        assert r_locked["all_pass"], f"Locked-hold evolving prop should PASS all checks: {r_locked}"

        r_cut_unreg = analyze_video(paths["cut_bridge"], "draft")
        assert not next(c for c in r_cut_unreg["checks"] if c["name"] == "no_black_flashes")["pass"], "Unregistered black flash should FAIL"
        assert not next(c for c in r_cut_unreg["checks"] if c["name"] == "no_highlight_clip")["pass"], "Unregistered white flash should FAIL"

        r_cut_reg = analyze_video(paths["cut_bridge"], "draft", cut_times=[1.0, 2.0])
        assert r_cut_reg["all_pass"], f"Registered cut_times clip should PASS: {r_cut_reg}"

        cs_png = td / "contact.png"
        generate_contact_sheet(paths["cut_bridge"], cs_png, step_s=0.25, cut_times=[1.0, 2.0])
        assert cs_png.exists() and cs_png.stat().st_size > 10_000
        cs_img = cv2.imread(str(cs_png))
        assert cs_img is not None and cs_img.shape[0] > 200 and cs_img.shape[1] > 1000

        print(
            "AUDIT_V3_SELF_TEST: PASS "
            "(11/11 verified: good=PASS, frozen=FAIL, rainbow=FAIL, dual_rgb=FAIL, void=FAIL, "
            "dead_hook=FAIL, ip_stall=FAIL, paper_25d/noir_darkroom=PASS, locked_hold_prop=PASS, "
            "cut_bridge_unreg=FAIL/reg=PASS, contact_sheet=OK)"
        )


def main():
    ap = argparse.ArgumentParser(description="Ruthless v8.0.0 QA verifier & contact sheet builder for procedural-orange-cinema-blender.")
    ap.add_argument("video", nargs="?")
    ap.add_argument("--tier", choices=["draft", "master", "ultra"], default="master")
    ap.add_argument("--aspect", default="16:9")
    ap.add_argument("--require-audio", action="store_true")
    ap.add_argument("--cut-times-json", default=None, help="Optional JSON list of cut timestamps or camera_manifest.json with cut_events")
    ap.add_argument("--contact-sheet", default=None, help="Optional PNG path to render 0.25s-step contact sheet (0-10s + +-0.5s around cuts)")
    ap.add_argument("--promote-to", default=None)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return
    if not args.video:
        ap.error("Provide video path or --self-test")

    cuts = load_cut_times(Path(args.cut_times_json)) if args.cut_times_json else []
    res = analyze_video(
        Path(args.video),
        tier=args.tier,
        aspect=args.aspect,
        require_audio=args.require_audio,
        cut_times=cuts,
    )
    if args.contact_sheet:
        cs_out = generate_contact_sheet(Path(args.video), Path(args.contact_sheet), step_s=0.25, cut_times=cuts)
        res["contact_sheet"] = str(cs_out)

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
