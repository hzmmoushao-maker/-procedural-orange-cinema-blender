#!/usr/bin/env python3
"""Pre-Render Zero-Spoiler Word-Cue Sync Auditor Across ALL 4 Modalities (v8.1.0).

Blocks early text/prop spoilers and late off-beat reveals across Blender 3D, 3D-to-2D pins,
3D HUD overlays, real-video Mode A statements, AND 2.5D HTML stages BEFORE rendering!

Checks:
  1. `all_cues_word_bound`     — Every cue in `build/cue_sheet.json` must declare a matched `anchor_word`.
  2. `zero_early_spoilers`     — Visual/text reveals must NOT appear earlier than `spoken_t - 0.20s`
                                 (camera anticipation leads `kind="camera_lead"` allowed up to `0.35s`).
  3. `zero_late_drift`         — Reveals must NOT lag behind `spoken_t + 0.35s`.
  4. `no_25d_hardcoded_bypass` — Scans optional `--stages` HTML files for `var CUE_X = 76.00` bypasses
                                 that hardcode numeric timestamps instead of `WordSync.start(...)`.

Usage:
  python3 scripts/audit_cue_sync.py \
      --timeline build/word_timeline.json \
      --cues build/cue_sheet.json \
      --stages build/stages/*.html
  python3 scripts/audit_cue_sync.py --self-test
"""
from __future__ import annotations

import argparse
import glob
import json
import re
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "engine"))
from word_cue import WordCueBinder  # noqa: E402

HARDCODED_CUE_RE = re.compile(
    r"""(?:var|let|const)\s+(CUE_[A-Za-z0-9_]+)\s*=\s*([0-9]+(?:\.[0-9]+)?)\s*;""",
    re.MULTILINE,
)


def scan_25d_hardcoded_cues(stage_paths: List[Path]) -> List[Dict[str, Any]]:
    violations: List[Dict[str, Any]] = []
    for sp in stage_paths:
        if not sp.exists():
            continue
        txt = sp.read_text(encoding="utf-8", errors="ignore")
        for m in HARDCODED_CUE_RE.finditer(txt):
            line_no = txt[: m.start()].count("\n") + 1
            violations.append({
                "file": sp.name,
                "line": line_no,
                "var": m.group(1),
                "value": float(m.group(2)),
                "reason": "Hardcoded numeric CUE_* bypasses WordSync.start()",
            })
    return violations


def audit_cue_sync(
    timeline_path: Path,
    cues_path: Path,
    stage_paths: Optional[List[Path]] = None,
    *,
    max_early_s: float = 0.20,
    max_camera_lead_s: float = 0.35,
    max_late_s: float = 0.35,
) -> Dict[str, Any]:
    binder = WordCueBinder(timeline_path)
    cue_doc = json.loads(cues_path.read_text(encoding="utf-8"))
    cues = list(cue_doc.get("cues") or [])

    unbound: List[Dict[str, Any]] = []
    early_spoilers: List[Dict[str, Any]] = []
    late_cues: List[Dict[str, Any]] = []

    for c in cues:
        lbl = str(c.get("label", "<unnamed>"))
        mod = str(c.get("modality", "unknown"))
        kind = str(c.get("kind", "reveal")).lower()
        anchor = str(c.get("anchor_word", "") or "").strip()
        appear_t = float(c.get("appear_t", 0.0))
        after = float(c.get("after", 0.0))
        before = c.get("before")

        if not anchor:
            unbound.append({"label": lbl, "modality": mod, "appear_t": appear_t, "reason": "missing anchor_word"})
            continue

        hit = binder.lookup(anchor, after=after, before=float(before) if before is not None else None)
        if hit is None:
            unbound.append({
                "label": lbl,
                "modality": mod,
                "anchor_word": anchor,
                "appear_t": appear_t,
                "reason": f"anchor_word {anchor!r} not found in word_timeline.json",
            })
            continue

        spoken_t = float(hit["start"])
        delta = round(appear_t - spoken_t, 3)
        early_lim = max_camera_lead_s if kind == "camera_lead" else max_early_s
        if delta < -early_lim - 1e-6:
            early_spoilers.append({
                "label": lbl,
                "modality": mod,
                "anchor_word": anchor,
                "appear_t": round(appear_t, 3),
                "spoken_t": round(spoken_t, 3),
                "early_by_s": round(-delta, 3),
            })
        elif delta > max_late_s + 1e-6:
            late_cues.append({
                "label": lbl,
                "modality": mod,
                "anchor_word": anchor,
                "appear_t": round(appear_t, 3),
                "spoken_t": round(spoken_t, 3),
                "late_by_s": round(delta, 3),
            })

    stage_bypasses = scan_25d_hardcoded_cues(stage_paths or [])

    checks = {
        "has_cues": len(cues) > 0,
        "all_cues_word_bound": len(unbound) == 0,
        "zero_early_spoilers": len(early_spoilers) == 0,
        "zero_late_drift": len(late_cues) == 0,
        "no_25d_hardcoded_bypass": len(stage_bypasses) == 0,
    }
    return {
        "all_pass": all(checks.values()),
        "cue_count": len(cues),
        "checks": checks,
        "unbound": unbound,
        "early_spoilers": early_spoilers,
        "late_cues": late_cues,
        "stage_bypasses": stage_bypasses,
    }


def run_self_test() -> None:
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        tl = td_p / "word_timeline.json"
        tl.write_text(json.dumps({
            "wordCount": 8,
            "duration": 10.0,
            "words": [
                {"word": "悬赏", "start": 0.40, "end": 0.80},
                {"word": "100万", "start": 0.80, "end": 1.30},
                {"word": "突然", "start": 2.30, "end": 2.65},
                {"word": "AI", "start": 2.75, "end": 3.05},
                {"word": "定好", "start": 5.00, "end": 5.35},
                {"word": "方向", "start": 5.35, "end": 5.75},
                {"word": "41天", "start": 8.00, "end": 8.50},
                {"word": "通过", "start": 9.20, "end": 9.60},
            ],
        }, ensure_ascii=False), encoding="utf-8")

        # 1. Good cues via WordCueBinder + clean 2.5D stage -> PASS
        binder = WordCueBinder(tl)
        binder.at("100万", after=0.0, label="bounty_plaque", modality="3d")
        binder.at("AI", after=2.0, label="ai_breakthrough", modality="3d_hud")
        binder.at("定好方向", after=4.5, label="dir_headline", modality="video_real")
        binder.at("41天", after=7.0, offset=-0.10, label="days_metric", modality="video_real")
        good_sheet = binder.export_cue_sheet(td_p / "good_cues.json", merge_existing=False)
        good_html = td_p / "good_stage.html"
        good_html.write_text("<script>var CUE_DIR = WordSync.start('定好方向', { after: 4.5 });</script>", encoding="utf-8")
        res_good = audit_cue_sync(tl, good_sheet, [good_html])
        assert res_good["all_pass"], f"Expected good cue sheet PASS, got: {res_good}"

        # 2. Bad cues: early spoiler (-3.0s), late lag (+0.9s), unbound manual cue, hardcoded 2.5D bypass -> FAIL
        bad_sheet = td_p / "bad_cues.json"
        bad_sheet.write_text(json.dumps({
            "cues": [
                {"label": "early_headline", "modality": "video_real", "anchor_word": "定好方向", "after": 0.0, "appear_t": 2.00},
                {"label": "late_metric", "modality": "3d_pin", "anchor_word": "41天", "after": 6.0, "appear_t": 8.95},
                {"label": "manual_guess", "modality": "3d_hud", "anchor_word": "", "after": 0.0, "appear_t": 3.50},
            ],
        }, ensure_ascii=False), encoding="utf-8")
        bad_html = td_p / "bad_stage.html"
        bad_html.write_text("<script>var CUE_FLAW = 76.00;</script>", encoding="utf-8")
        res_bad = audit_cue_sync(tl, bad_sheet, [bad_html])
        assert not res_bad["all_pass"], "Expected bad cue sheet to FAIL!"
        assert not res_bad["checks"]["zero_early_spoilers"]
        assert not res_bad["checks"]["zero_late_drift"]
        assert not res_bad["checks"]["all_cues_word_bound"]
        assert not res_bad["checks"]["no_25d_hardcoded_bypass"]
        print("AUDIT_CUE_SYNC_SELF_TEST: PASS (good=5/5 PASS; bad caught early_spoiler + late_lag + unbound + 2.5D hardcoded bypass)")


def main() -> None:
    ap = argparse.ArgumentParser(description="Pre-Render Zero-Spoiler Word-Cue Sync Auditor (v8.1.0)")
    ap.add_argument("--timeline", default="build/word_timeline.json")
    ap.add_argument("--cues", default="build/cue_sheet.json")
    ap.add_argument("--stages", nargs="*", default=[], help="Optional 2.5D HTML stage paths/globs to scan for hardcoded CUE_* bypasses")
    ap.add_argument("--max-early-s", type=float, default=0.20)
    ap.add_argument("--max-late-s", type=float, default=0.35)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return

    stage_paths: List[Path] = []
    for pat in args.stages:
        matches = glob.glob(pat)
        if matches:
            stage_paths.extend(Path(m) for m in sorted(matches))
        else:
            stage_paths.append(Path(pat))

    res = audit_cue_sync(
        Path(args.timeline),
        Path(args.cues),
        stage_paths,
        max_early_s=args.max_early_s,
        max_late_s=args.max_late_s,
    )
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if res["all_pass"] else "FAIL"
        print(f"AUDIT_CUE_SYNC: {status} ({res['cue_count']} cues)")
        for k, v in res["checks"].items():
            print(f"  [{'PASS' if v else 'FAIL'}] {k}")
        for e in res["early_spoilers"]:
            print(f"    EARLY SPOILER: [{e['modality']}] {e['label']} ({e['anchor_word']!r}) appear={e['appear_t']}s vs spoken={e['spoken_t']}s (-{e['early_by_s']}s)")
        for l in res["late_cues"]:
            print(f"    LATE DRIFT:    [{l['modality']}] {l['label']} ({l['anchor_word']!r}) appear={l['appear_t']}s vs spoken={l['spoken_t']}s (+{l['late_by_s']}s)")
        for u in res["unbound"]:
            print(f"    UNBOUND CUE:   [{u['modality']}] {u['label']} -> {u['reason']}")
        for s in res["stage_bypasses"]:
            print(f"    2.5D BYPASS:   {s['file']}:L{s['line']} {s['var']}={s['value']} ({s['reason']})")
    sys.exit(0 if res["all_pass"] else 1)


if __name__ == "__main__":
    main()
