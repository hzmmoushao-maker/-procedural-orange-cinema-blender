#!/usr/bin/env python3
"""Unified Zero-Spoiler Word-Cue Binder across ALL 4 Modalities (v8.1.0).

Eliminates manual timestamp guessing across Blender 3D scripts, 3D-to-2D pin labels,
3D editorial HUD overlays, and real-video Mode A/B typography by binding every visual
beat directly to exact spoken timestamps from `build/word_timeline.json` and exporting
a machine-auditable `build/cue_sheet.json` consumed by `scripts/audit_cue_sync.py`.

Usage:
    from word_cue import WordCueBinder
    binder = WordCueBinder("build/word_timeline.json")
    t_dir = binder.at("定好方向", after=42.0, label="sc04:headline_dir", modality="video_real")
    bound_pins = binder.bind_specs(PIN_SPECS, seg_t0=0.0, modality="3d_pin")
    binder.export_cue_sheet("build/cue_sheet.json")
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union


def _norm_token(s: str) -> str:
    """Normalize CJK / ASCII alphanumerics identically to `engine/word_sync.js`."""
    return re.sub(r"[^0-9a-zA-Z\u4e00-\u9fff]+", "", str(s or "")).lower()


class WordCueBinder:
    """Single-source-of-truth phrase-to-timestamp binder & cue-sheet recorder."""

    def __init__(self, timeline_or_path: Union[dict, Path, str]):
        if isinstance(timeline_or_path, dict):
            data = timeline_or_path
            self.source_path = "<in-memory>"
        else:
            p = Path(timeline_or_path)
            if not p.exists():
                raise FileNotFoundError(f"Missing word_timeline.json: {p}")
            data = json.loads(p.read_text(encoding="utf-8"))
            self.source_path = str(p)

        raw_words: List[dict] = []
        if isinstance(data, list):
            raw_words = data
        elif isinstance(data, dict):
            if isinstance(data.get("words"), list):
                raw_words = data["words"]
            elif isinstance(data.get("timeline"), list):
                raw_words = data["timeline"]
            elif isinstance(data.get("segments"), list):
                for seg in data["segments"]:
                    if isinstance(seg.get("words"), list) and seg["words"]:
                        raw_words.extend(seg["words"])
                    elif seg.get("text"):
                        raw_words.append({
                            "word": seg["text"],
                            "start": seg.get("start", 0.0),
                            "end": seg.get("end", seg.get("start", 0.0)),
                        })

        self.words: List[Dict[str, Any]] = []
        for w in raw_words:
            txt = str(w.get("word", w.get("text", ""))).strip()
            st = float(w.get("start", w.get("t0", 0.0)) or 0.0)
            en = float(w.get("end", w.get("t1", st + 0.18)) or (st + 0.18))
            if txt:
                self.words.append({"word": txt, "start": st, "end": en, "norm": _norm_token(txt)})
        self.words.sort(key=lambda item: (item["start"], item["end"]))
        self.duration: float = max((w["end"] for w in self.words), default=0.0)
        self.recorded_cues: List[Dict[str, Any]] = []

    def lookup(
        self,
        phrase: str,
        after: float = 0.0,
        before: Optional[float] = None,
    ) -> Optional[Dict[str, Any]]:
        """Find exact `(start, end)` of `phrase` inside `[after, before]` via char-level match."""
        needle = _norm_token(phrase)
        if not needle:
            return None

        joined_chars: List[str] = []
        char_starts: List[float] = []
        char_ends: List[float] = []
        for w in self.words:
            st, en = w["start"], w["end"]
            if st < after - 0.05:
                continue
            if before is not None and st > before + 0.05:
                continue
            norm = w["norm"]
            if not norm:
                continue
            n_ch = len(norm)
            for idx, ch in enumerate(norm):
                # Interpolate multi-char word spans smoothly across characters
                c_st = st + (en - st) * (idx / float(n_ch)) if n_ch > 1 else st
                c_en = st + (en - st) * ((idx + 1) / float(n_ch)) if n_ch > 1 else en
                joined_chars.append(ch)
                char_starts.append(c_st)
                char_ends.append(c_en)

        haystack = "".join(joined_chars)
        pos = haystack.find(needle)
        if pos < 0:
            return None
        return {
            "phrase": phrase,
            "start": round(char_starts[pos], 3),
            "end": round(char_ends[pos + len(needle) - 1], 3),
            "matched": True,
        }

    def at(
        self,
        anchor_word: str,
        *,
        after: float = 0.0,
        before: Optional[float] = None,
        offset: float = 0.0,
        label: str = "",
        modality: str = "3d",
        kind: str = "reveal",
        strict: bool = True,
        fallback: Optional[float] = None,
    ) -> float:
        """Resolve exact global spoken timestamp for `anchor_word` and record it to cue sheet."""
        hit = self.lookup(anchor_word, after=after, before=before)
        if hit is None:
            if strict and fallback is None:
                raise ValueError(
                    f"WordCueBinder: anchor_word={anchor_word!r} not found in "
                    f"[{after:.2f}s, {before if before is not None else self.duration:.2f}s]!"
                )
            spoken_t = float(fallback if fallback is not None else after)
            matched = False
        else:
            spoken_t = float(hit["start"])
            matched = True

        resolved_t = round(max(0.0, spoken_t + float(offset)), 3)
        self.recorded_cues.append({
            "label": label or anchor_word,
            "modality": modality,
            "kind": kind,
            "anchor_word": anchor_word,
            "after": round(float(after), 3),
            "before": round(float(before), 3) if before is not None else None,
            "spoken_t": round(spoken_t, 3),
            "appear_t": resolved_t,
            "offset": round(float(offset), 3),
            "matched": matched,
        })
        return resolved_t

    def end_of(
        self,
        anchor_word: str,
        *,
        after: float = 0.0,
        before: Optional[float] = None,
        pad: float = 0.0,
        fallback: Optional[float] = None,
    ) -> float:
        """Resolve exact spoken END timestamp of `anchor_word` + optional `pad`."""
        hit = self.lookup(anchor_word, after=after, before=before)
        if hit is None:
            if fallback is None:
                raise ValueError(f"WordCueBinder: end_of({anchor_word!r}) not found after {after:.2f}s")
            return round(max(0.0, float(fallback) + float(pad)), 3)
        return round(max(0.0, float(hit["end"]) + float(pad)), 3)

    def range_for(
        self,
        start_word: str,
        end_word: Optional[str] = None,
        *,
        after: float = 0.0,
        before: Optional[float] = None,
        pad_start: float = 0.0,
        pad_end: float = 0.35,
        label: str = "",
        modality: str = "3d",
        kind: str = "reveal",
    ) -> Tuple[float, float]:
        """Resolve `(t0, t1)` spanning `start_word` through `end_word` (or `start_word` end)."""
        t0 = self.at(
            start_word,
            after=after,
            before=before,
            offset=pad_start,
            label=label or start_word,
            modality=modality,
            kind=kind,
            strict=True,
        )
        if end_word:
            t1 = self.end_of(end_word, after=t0 - 0.05, before=before, pad=pad_end, fallback=t0 + 2.0)
        else:
            t1 = self.end_of(start_word, after=after, before=before, pad=pad_end, fallback=t0 + 1.5)
        return (t0, max(t0 + 0.25, t1))

    def bind_specs(
        self,
        specs: List[Dict[str, Any]],
        *,
        seg_t0: float = 0.0,
        modality: str = "3d_pin",
        strict: bool = True,
    ) -> List[Dict[str, Any]]:
        """Resolve `anchor_word` -> segment-local `t0` (and optional `end_word` -> `t1`) on a list of
        pin / HUD / video-hero / prop specs, recording every event in `self.recorded_cues`."""
        out: List[Dict[str, Any]] = []
        for idx, spec in enumerate(specs):
            item = dict(spec)
            anchor = str(item.get("anchor_word", "") or "").strip()
            lbl = str(item.get("label") or item.get("title") or item.get("headline") or item.get("pin") or f"cue_{idx}")
            if anchor:
                search_after = float(item.get("after", seg_t0))
                search_before = item.get("before")
                offset = float(item.get("offset", 0.0))
                g_t0 = self.at(
                    anchor,
                    after=search_after,
                    before=float(search_before) if search_before is not None else None,
                    offset=offset,
                    label=lbl,
                    modality=modality,
                    kind=str(item.get("kind", "reveal")),
                    strict=strict,
                    fallback=(seg_t0 + float(item["t0"])) if "t0" in item else None,
                )
                item["t0"] = round(max(0.0, g_t0 - seg_t0), 3)
                end_word = str(item.get("end_word", "") or "").strip()
                if end_word:
                    g_t1 = self.end_of(
                        end_word,
                        after=g_t0 - 0.05,
                        before=float(search_before) if search_before is not None else None,
                        pad=float(item.get("pad_end", 0.35)),
                        fallback=g_t0 + float(item.get("dur", 2.5)),
                    )
                    item["t1"] = round(max(item["t0"] + 0.25, g_t1 - seg_t0), 3)
                elif "t1" not in item and "dur" in item:
                    item["t1"] = round(item["t0"] + float(item["dur"]), 3)
            elif "t0" in item:
                # Record manually timed cue too so `audit_cue_sync.py` can flag unbound/spoiler cues!
                g_t0 = round(seg_t0 + float(item["t0"]), 3)
                self.recorded_cues.append({
                    "label": lbl,
                    "modality": modality,
                    "kind": str(item.get("kind", "reveal")),
                    "anchor_word": "",
                    "after": round(seg_t0, 3),
                    "before": None,
                    "spoken_t": None,
                    "appear_t": g_t0,
                    "offset": 0.0,
                    "matched": False,
                })
            out.append(item)
        return out

    def export_cue_sheet(self, out_path: Union[Path, str], merge_existing: bool = True) -> Path:
        """Write/merge all recorded cues to `build/cue_sheet.json` for `scripts/audit_cue_sync.py`."""
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        existing: List[Dict[str, Any]] = []
        if merge_existing and p.exists():
            try:
                old = json.loads(p.read_text(encoding="utf-8"))
                existing = list(old.get("cues") or [])
            except Exception:
                existing = []

        # Deduplicate by (modality, label, anchor_word) keeping newest entry
        merged_map: Dict[Tuple[str, str, str], Dict[str, Any]] = {}
        for c in existing + self.recorded_cues:
            k = (str(c.get("modality", "")), str(c.get("label", "")), str(c.get("anchor_word", "")))
            merged_map[k] = c
        merged = sorted(merged_map.values(), key=lambda c: float(c.get("appear_t", 0.0)))
        payload = {
            "version": "8.1.0",
            "word_timeline": self.source_path,
            "cue_count": len(merged),
            "cues": merged,
        }
        p.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return p


def load_cue_binder(timeline_path: Union[Path, str]) -> WordCueBinder:
    return WordCueBinder(timeline_path)
