#!/usr/bin/env python3
"""Technical QA Verifier & Safe Promoter for procedural-orange-cinema-blender.

Calibrated specifically for vibrant Blender 4.5 Micro-Voxel x 2D Evidence x Multi-Pose IP films:
  - Supports --tier draft (480p @ 15/30fps fast review) and --tier master (1080p @ 30/60fps delivery)
  - Enforces smooth speed-graph transitions, zero static stalls, zero black flashes, zero highlight
    blowout, and -14 LUFS broadcast audio mastering
  - Allows vibrant micro-voxel palettes (sky windows, green chalkboards, gold coins) and motivated
    1-turn cross-landmark narrative comparisons while blocking aimless >=3-reversal horizontal wobble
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
    out = subprocess.check_output(cmd, text=True)
    return json.loads(out)


def parse_fps(rate_str: str) -> float:
    if not rate_str or rate_str == "0/0":
        return 0.0
    if "/" in rate_str:
        a, b = rate_str.split("/")
        return float(a) / max(1.0, float(b))
    return float(rate_str)


def measure_audio(path: Path) -> dict:
    cmd = ["ffmpeg", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"]
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    stderr = p.stderr
    lufs_m = re.findall(r"I:\s*(-?\d+\.\d+)\s*LUFS", stderr)
    peak_m = re.findall(r"Peak:\s*(-?\d+\.\d+)\s*dBFS", stderr)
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
    step_s = 0.1  # 10 Hz analysis sampling
    sample_stride = max(1, int(round(fps * step_s)))
    frames_small = []
    times = []
    idx = 0
    while True:
        ok, bgr = cap.read()
        if not ok:
            break
        if idx % sample_stride == 0:
            small = cv2.resize(bgr, (320, 180), interpolation=cv2.INTER_AREA)
            frames_small.append(small)
            times.append(idx / max(1.0, fps))
        idx += 1
    cap.release()

    if len(frames_small) < 4:
        raise RuntimeError(f"Too few frames decoded ({len(frames_small)}) from {path}")

    grays = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32) for f in frames_small]
    p95s = [float(np.percentile(g, 95)) for g in grays]
    p99s = [float(np.percentile(g, 99)) for g in grays]
    p95_med = float(np.median(p95s))
    p95_max = float(np.max(p95s))
    black_flashes = sum(1 for v in p99s if v < 18.0)

    # Pairwise motion energy + optical flow horizontal velocity
    maes = []
    flow_xs = []
    for i in range(1, len(grays)):
        diff = np.abs(grays[i] - grays[i - 1])
        maes.append(float(np.mean(diff)))
        flow = cv2.calcOpticalFlowFarneback(
            grays[i - 1], grays[i], None, 0.5, 2, 13, 2, 5, 1.1, 0
        )
        mag = np.hypot(flow[:, :, 0], flow[:, :, 1])
        active = mag > 0.35
        fx = float(np.median(flow[:, :, 0][active])) if np.count_nonzero(active) > 120 else 0.0
        flow_xs.append(fx)

    frozen_pct = 100.0 * sum(1 for m in maes if m < 0.25) / max(1, len(maes))
    hold_drift = float(np.median(maes)) if maes else 0.0

    # Static stall detector (>= 2.4s where visual frame diff stays flat & correlation > 0.968)
    stall_spans = []
    win_n = max(4, int(round(2.4 / step_s)))
    i = 0
    while i + win_n < len(grays):
        g0, g1 = grays[i], grays[i + win_n]
        corr = float(np.corrcoef(g0.ravel(), g1.ravel())[0, 1]) if np.std(g0) > 1 and np.std(g1) > 1 else 1.0
        span_mae = float(np.mean(np.abs(g1 - g0)))
        if corr > 0.968 and span_mae < 6.5:
            stall_spans.append({"start_s": round(times[i], 2), "end_s": round(times[i + win_n], 2), "corr": round(corr, 3)})
            i += win_n
        else:
            i += 2

    # Transition & easing craft: distinguish raw 1-frame hard cuts vs ramped motion bursts
    raw_cuts = 0
    ramped = 0
    for j in range(1, len(maes) - 1):
        if maes[j] > 28.0 and maes[j - 1] < 4.5 and maes[j + 1] < 4.5:
            raw_cuts += 1
        elif maes[j] > 7.5 and (maes[j - 1] >= 2.5 or maes[j + 1] >= 2.5):
            ramped += 1
    hard_cut_ratio = raw_cuts / max(1, raw_cuts + ramped)

    # Aimless horizontal ping-pong wobble detector:
    # Smooth 0.5s camera velocity first so 1-frame impact shakes & foreground prop sparks never false-trigger;
    # flag ONLY sustained left-right-left-right camera oscillation (>=3 sustained flips, tiny net progress).
    pingpong_spans = []
    if len(flow_xs) >= 10:
        sm_fx = np.convolve(np.array(flow_xs, dtype=np.float32), np.ones(5, dtype=np.float32) / 5.0, mode="same")
    else:
        sm_fx = np.array(flow_xs, dtype=np.float32)
    w8 = max(8, int(round(8.0 / step_s)))
    for s in range(0, max(1, len(sm_fx) - w8 + 1), 10):
        seg = sm_fx[s:s + w8]
        # Collapse sustained directional runs (>= 4 consecutive 0.1s samples with |fx| > 1.2 px/step)
        runs = []
        cur_dir, cur_len = 0, 0
        for v in seg:
            d = 1 if v > 1.2 else (-1 if v < -1.2 else 0)
            if d == cur_dir and d != 0:
                cur_len += 1
            else:
                if cur_dir != 0 and cur_len >= 4:
                    runs.append(cur_dir)
                cur_dir = d
                cur_len = 1 if d != 0 else 0
        if cur_dir != 0 and cur_len >= 4:
            runs.append(cur_dir)
        revs = sum(1 for a, b in zip(runs, runs[1:]) if a != b)
        path_x = float(np.sum(np.abs(seg)))
        net_x = float(abs(np.sum(seg)))
        eff_x = net_x / max(1e-5, path_x)
        if revs >= 3 and path_x > 40.0 and eff_x < 0.12:
            pingpong_spans.append({"start_s": round(times[s], 1), "reversals": revs, "eff_x": round(eff_x, 3)})

    audio_m = measure_audio(path) if astream else {"lufs": None, "true_peak_db": None}

    # Tier-aware checks
    min_h = 460 if tier == "draft" else 1060
    valid_fps = (14.5 <= fps <= 60.5) if tier == "draft" else (29.5 <= fps <= 60.5)

    checks = [
        {"name": "resolution_tier", "pass": H >= min_h, "detail": f"{W}x{H} (tier={tier}, min_h={min_h})"},
        {"name": "aspect_match", "pass": abs(ar - target_ar) < 0.03, "detail": f"{ar:.4f} vs {aspect} ({target_ar:.4f})"},
        {"name": "fps_valid", "pass": valid_fps, "detail": f"{fps:.2f} fps (tier={tier})"},
        {"name": "no_highlight_clip", "pass": p95_med <= 248.0 and p95_max <= 254.0, "detail": f"P95 med={p95_med:.1f}, max={p95_max:.1f}"},
        {"name": "no_black_flashes", "pass": black_flashes == 0, "detail": f"{black_flashes} dark flash frames"},
        {"name": "no_dead_frames", "pass": frozen_pct <= 18.0 and hold_drift >= 0.4, "detail": f"frozen={frozen_pct:.1f}%, drift={hold_drift:.2f}"},
        {"name": "no_static_stalls", "pass": len(stall_spans) == 0, "detail": f"{len(stall_spans)} static stalls >=2.4s"},
        {"name": "transition_easing_craft", "pass": hard_cut_ratio <= 0.45, "detail": f"raw_cuts={raw_cuts}, ramped={ramped}, ratio={hard_cut_ratio:.3f}"},
        {"name": "no_aimless_pingpong", "pass": len(pingpong_spans) == 0, "detail": f"{len(pingpong_spans)} aimless >=3-rev wobble spans"},
    ]
    if require_audio:
        lufs = audio_m["lufs"]
        tp = audio_m["true_peak_db"]
        ok_a = (astream is not None) and (lufs is not None) and (-16.8 <= lufs <= -11.5) and (tp is not None) and (tp <= -0.2)
        checks.append({"name": "audio_master", "pass": ok_a, "detail": f"LUFS={lufs}, peak={tp} dBFS"})

    all_pass = all(c["pass"] for c in checks)
    return {
        "file": str(path),
        "tier": tier,
        "resolution": f"{W}x{H}",
        "fps": round(fps, 2),
        "duration_s": round(dur, 2),
        "all_pass": all_pass,
        "checks": checks,
    }


def run_self_test():
    """Synthetic self-test verifying pass on smooth motion and fail on frozen + pingpong wobble clips."""
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        smooth_mp4 = td / "smooth.mp4"
        frozen_mp4 = td / "frozen.mp4"
        wobble_mp4 = td / "wobble.mp4"

        def write_synth(out_p: Path, mode: str, n_frames: int = 90):
            vw = cv2.VideoWriter(str(out_p), cv2.VideoWriter_fourcc(*"mp4v"), 30.0, (854, 480))
            for f in range(n_frames):
                img = np.full((480, 854, 3), (45, 36, 28), dtype=np.uint8)
                if mode == "smooth":
                    dx = int(f * 5.0)
                elif mode == "frozen":
                    dx = 0
                else:
                    # 4 full back-and-forth horizontal sweeps in 8s (classic aimless ping-pong!)
                    dx = int(round(math.sin((f / 30.0) * math.pi * 1.15) * 180))
                for gx in range(-200, 1100, 90):
                    x = gx + dx
                    cv2.rectangle(img, (x, 80), (x + 56, 400), (20, 81, 242), -1)
                    cv2.circle(img, (x + 28, 220), 22, (63, 210, 255), -1)
                vw.write(img)
            vw.release()

        write_synth(smooth_mp4, "smooth", 90)
        write_synth(frozen_mp4, "frozen", 90)
        write_synth(wobble_mp4, "wobble", 250)
        r_ok = analyze_video(smooth_mp4, tier="draft", aspect="16:9", require_audio=False)
        r_frz = analyze_video(frozen_mp4, tier="draft", aspect="16:9", require_audio=False)
        r_wob = analyze_video(wobble_mp4, tier="draft", aspect="16:9", require_audio=False)
        assert r_ok["all_pass"], f"Expected smooth clip to PASS: {r_ok}"
        assert not r_frz["all_pass"], f"Expected frozen clip to FAIL: {r_frz}"
        wob_check = next(c for c in r_wob["checks"] if c["name"] == "no_aimless_pingpong")
        assert not wob_check["pass"], f"Expected ping-pong wobble clip to FAIL no_aimless_pingpong: {r_wob}"
        print("AUDIT_SELF_TEST: PASS (3/3 checks verified: smooth=PASS, frozen=FAIL, pingpong=FAIL)")


def main():
    ap = argparse.ArgumentParser(description="QA verifier for procedural-orange-cinema-blender.")
    ap.add_argument("video", nargs="?", help="Video file to audit")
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
        ap.error("Provide a video path or --self-test")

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
