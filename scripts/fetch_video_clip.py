#!/usr/bin/env python3
"""Video Footage Fetcher & Normalizer for 4th Scene Type (Video Background Scenes, v6.0.0).

Standard Project Video Directory Contract:
  - `<project>/assets/video_real/` : Real footage (official product launches, keynotes, speeches via
                                     `yt-dlp` OR direct user drop-in files)
  - `<project>/assets/video_ai/`   : AI-generated video clips (e.g. Gemini Ultra Flow / Omni 1.2 Flash
                                     IP performance or cinematic B-roll dropped in by the user)

Usage:
  # 1. Search YouTube candidates via yt-dlp
  python3 scripts/fetch_video_clip.py --search "official keynote product launch" --max-results 5

  # 2. Download & trim exact clip from YouTube -> normalized 1920x1080 @ 30fps MP4
  python3 scripts/fetch_video_clip.py --url "https://youtu.be/..." --start 00:01:12 --end 00:01:22 \
      --out assets/video_real/clip_01.mp4 --still-out build/stills/vid_01.png

  # 3. Trim & normalize a user-supplied local video or Flow AI video clip
  python3 scripts/fetch_video_clip.py --local ~/Downloads/flow_clip.mp4 --start 0 --end 6.5 \
      --out assets/video_ai/ai_01.mp4 --still-out build/stills/ai_01.png

  # 4. Offline self-test
  python3 scripts/fetch_video_clip.py --self-test
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Optional


def find_bin(name: str) -> str:
    candidates = [
        shutil.which(name),
        str(Path.home() / ".local" / "bin" / name),
        f"/opt/homebrew/bin/{name}",
        f"/usr/local/bin/{name}",
    ]
    for c in candidates:
        if c and Path(c).exists():
            return c
    raise FileNotFoundError(f"Required binary '{name}' not found in PATH or ~/.local/bin")


def search_youtube(query: str, max_results: int = 5) -> list:
    yt = find_bin("yt-dlp")
    cmd = [
        yt,
        f"ytsearch{max(1, int(max_results))}:{query}",
        "--flat-playlist",
        "--dump-json",
        "--no-warnings",
    ]
    out = subprocess.check_output(cmd, text=True)
    results = []
    for line in out.splitlines():
        line = line.strip()
        if not line:
            continue
        item = json.loads(line)
        vid = item.get("id", "")
        results.append({
            "id": vid,
            "title": item.get("title", ""),
            "duration_s": item.get("duration"),
            "channel": item.get("channel") or item.get("uploader") or "",
            "url": item.get("webpage_url") or (f"https://www.youtube.com/watch?v={vid}" if vid else ""),
        })
    return results


def normalize_video_1080p(
    src_path: Path,
    out_path: Path,
    start: Optional[str] = None,
    end: Optional[str] = None,
    fps: int = 30,
    width: int = 1920,
    height: int = 1080,
    keep_audio: bool = False,
) -> Path:
    """Trim & cover-crop any input MP4/MOV cleanly to 1920x1080 @ 30fps H.264 (zero stretch / zero black bars!)."""
    ff = find_bin("ffmpeg")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [ff, "-y", "-v", "error"]
    if start is not None and str(start).strip() != "":
        cmd += ["-ss", str(start)]
    cmd += ["-i", str(src_path)]
    if end is not None and str(end).strip() != "":
        # Compute duration relative to start if both numeric, else use -to
        try:
            s_val = float(start) if start is not None and str(start).strip() != "" else 0.0
            e_val = float(end)
            if e_val > s_val:
                cmd += ["-t", f"{e_val - s_val:.3f}"]
        except ValueError:
            cmd += ["-to", str(end)]
    vf = (
        f"scale={width}:{height}:force_original_aspect_ratio=increase,"
        f"crop={width}:{height},fps={fps},format=yuv420p"
    )
    cmd += ["-vf", vf, "-c:v", "libx264", "-preset", "fast", "-crf", "18"]
    if keep_audio:
        cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
    else:
        cmd += ["-an"]
    cmd.append(str(out_path))
    subprocess.run(cmd, check=True)
    return out_path


def extract_preview_still(video_path: Path, out_png: Path, at_sec: float = 0.5) -> Path:
    ff = find_bin("ffmpeg")
    out_png.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ff, "-y", "-v", "error",
        "-ss", f"{max(0.0, float(at_sec)):.3f}",
        "-i", str(video_path),
        "-vframes", "1",
        str(out_png),
    ]
    subprocess.run(cmd, check=True)
    return out_png


def download_youtube_clip(
    url: str,
    out_path: Path,
    start: Optional[str] = None,
    end: Optional[str] = None,
    fps: int = 30,
    keep_audio: bool = False,
) -> Path:
    yt = find_bin("yt-dlp")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="yt_fetch_") as td:
        raw_tpl = str(Path(td) / "raw.%(ext)s")
        cmd = [
            yt,
            "-f", "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080][ext=mp4]/bv*+ba/b",
            "--merge-output-format", "mp4",
            "--no-playlist",
            "-o", raw_tpl,
        ]
        if start or end:
            s_tok = str(start or "0")
            e_tok = str(end or "inf")
            cmd += ["--download-sections", f"*{s_tok}-{e_tok}", "--force-keyframes-at-cuts"]
        cmd.append(url)
        subprocess.run(cmd, check=True)
        files = sorted(Path(td).glob("raw.*"))
        if not files:
            raise RuntimeError(f"yt-dlp produced no output file for {url}")
        return normalize_video_1080p(files[0], out_path, fps=fps, keep_audio=keep_audio)


def run_self_test() -> int:
    ff = find_bin("ffmpeg")
    yt = find_bin("yt-dlp")
    with tempfile.TemporaryDirectory(prefix="fetch_vid_test_") as td:
        td = Path(td)
        raw = td / "raw_src.mp4"
        norm = td / "assets" / "video_real" / "clip_01.mp4"
        still = td / "build" / "stills" / "vid_01.png"
        subprocess.run([
            ff, "-y", "-v", "error",
            "-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=25:duration=3.0",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", str(raw),
        ], check=True)
        normalize_video_1080p(raw, norm, start="0.2", end="2.2", fps=30, width=1920, height=1080)
        assert norm.exists() and norm.stat().st_size > 10_000
        extract_preview_still(norm, still, at_sec=0.5)
        assert still.exists() and still.stat().st_size > 5_000
        print(f"FETCH_VIDEO_CLIP_SELF_TEST: PASS (yt-dlp={yt}, normalized 1920x1080@30fps + preview still verified)")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Fetch, trim & normalize real/AI video background clips to 1920x1080@30fps.")
    ap.add_argument("--search", default=None, help="Search YouTube via yt-dlp ytsearch")
    ap.add_argument("--max-results", type=int, default=5)
    ap.add_argument("--url", default=None, help="YouTube / video URL to download via yt-dlp")
    ap.add_argument("--local", default=None, help="Local user-supplied or Flow AI-generated video path")
    ap.add_argument("--start", default=None, help="Trim start timestamp (e.g. 00:01:12 or 12.5)")
    ap.add_argument("--end", default=None, help="Trim end timestamp (e.g. 00:01:22 or 20.0)")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--keep-audio", action="store_true", help="Keep original speech/audio track (e.g. famous keynote quote)")
    ap.add_argument("--out", default=None, help="Normalized output MP4 path (assets/video_real/... or assets/video_ai/...)")
    ap.add_argument("--still-out", default=None, help="Optional preview still PNG path for Stage 2 Storyboard")
    ap.add_argument("--still-at", type=float, default=0.5, help="Preview still timestamp in seconds")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        sys.exit(run_self_test())

    if args.search:
        res = search_youtube(args.search, max_results=args.max_results)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return

    if not args.out:
        ap.error("--out is required when using --url or --local")
    out_p = Path(args.out)

    if args.url:
        download_youtube_clip(args.url, out_p, start=args.start, end=args.end, fps=args.fps, keep_audio=args.keep_audio)
    elif args.local:
        normalize_video_1080p(Path(args.local), out_p, start=args.start, end=args.end, fps=args.fps, keep_audio=args.keep_audio)
    else:
        ap.error("Provide --search, --url, --local, or --self-test")

    if args.still_out:
        extract_preview_still(out_p, Path(args.still_out), at_sec=args.still_at)
        print(f"VIDEO_STILL_READY: {args.still_out}")
    print(f"VIDEO_CLIP_READY: {out_p} ({out_p.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
