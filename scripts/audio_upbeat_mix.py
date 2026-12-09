#!/usr/bin/env python3
"""4-Stem Broadcast Audio Mixer (v8.0.0): VO + BGM + Ambience Beds + Peak-Aligned Hits (-14.0 LUFS / -1.0 dBTP).

Produces clean, zero-hiss broadcast-ready 48kHz stereo audio:
  - 3 built-in BGM synthesis styles: `bouncy_funk`, `upbeat_pop`, and `minimal_pulse` (96 BPM restrained tech-essay pulse),
    PLUS optional external `--bgm-wav <path>` (looped/trimmed cleanly with smooth fade-out).
  - Dedicated Ambience Beds stem (`--beds-json`): crossfaded across scene joins, sidechain-ducked under VO (-5 dB).
  - Acoustic Peak-Aligned Hits stem (`--hits-json` + `put_peak_aligned()`): finds max short-window RMS peak sample
    and locks it directly onto `round(event_t * 48000)`.
  - True Asymmetric Attack/Release Envelope Sidechain Ducking (80ms attack / 400ms release: BGM -7 dB, Beds -5 dB).
  - Optional 4-Stem Export (`--save-stems-dir`): saves `stem_voice.wav`, `stem_music.wav`, `stem_beds.wav`, `stem_hits.wav`.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import tempfile
import wave
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np

SR = 48000


def midi_hz(note: float) -> float:
    return 440.0 * (2.0 ** ((note - 69.0) / 12.0))


def synthesize_upbeat_bgm(duration_s: float, bpm: float = 128.0) -> np.ndarray:
    """Synthesize a bright, lively 128 BPM knowledge-explainer synth-pop/marimba groove (stereo float32)."""
    n = int(round(duration_s * SR))
    out = np.zeros((n, 2), dtype=np.float32)
    beat = 60.0 / bpm
    step16 = beat / 4.0

    chords = [
        (53, [65, 69, 72, 76]),  # Fmaj7
        (48, [64, 67, 72, 74]),  # Cadd9
        (50, [65, 69, 72, 77]),  # Dm7
        (46, [62, 65, 69, 74]),  # Bbmaj7
    ]
    mel_offsets = [0, 2, 1, 3, 2, 3, 1, 2]

    total_steps = int(duration_s / step16) + 1
    for s in range(total_steps):
        t0 = s * step16
        i0 = int(round(t0 * SR))
        if i0 >= n:
            break
        bar_idx = (s // 16) % 4
        step_in_bar = s % 16
        bass_m, notes = chords[bar_idx]

        if step_in_bar in (0, 4, 8, 12):
            ln = min(int(0.14 * SR), n - i0)
            tt = np.arange(ln, dtype=np.float32) / SR
            f_env = 138.0 * np.exp(-tt * 34.0) + 48.0
            ph = 2.0 * np.pi * np.cumsum(f_env) / SR
            sig = np.sin(ph) * np.exp(-tt * 20.0) * 0.34
            out[i0 : i0 + ln, 0] += sig
            out[i0 : i0 + ln, 1] += sig

        if step_in_bar in (4, 12):
            ln = min(int(0.11 * SR), n - i0)
            tt = np.arange(ln, dtype=np.float32) / SR
            rng = np.random.default_rng(1000 + s)
            noise = rng.standard_normal(ln).astype(np.float32)
            noise[1:] = noise[1:] - 0.65 * noise[:-1]
            sig = noise * np.exp(-tt * 36.0) * 0.16 + np.sin(2 * np.pi * 210 * tt) * np.exp(-tt * 42.0) * 0.10
            out[i0 : i0 + ln, 0] += sig
            out[i0 : i0 + ln, 1] += sig

        if step_in_bar % 2 == 1:
            ln = min(int(0.04 * SR), n - i0)
            tt = np.arange(ln, dtype=np.float32) / SR
            rng = np.random.default_rng(5000 + s)
            noise = rng.standard_normal(ln).astype(np.float32)
            noise[1:] -= 0.85 * noise[:-1]
            sig = noise * np.exp(-tt * 85.0) * 0.065
            pan = 0.62 if (step_in_bar % 4 == 1) else 0.38
            out[i0 : i0 + ln, 0] += sig * (1.0 - pan)
            out[i0 : i0 + ln, 1] += sig * pan

        if step_in_bar in (0, 3, 6, 8, 10, 14):
            ln = min(int(0.18 * SR), n - i0)
            tt = np.arange(ln, dtype=np.float32) / SR
            f0 = midi_hz(bass_m)
            sig = (np.sin(2 * np.pi * f0 * tt) * 0.7 + np.sin(4 * np.pi * f0 * tt) * 0.25) * np.exp(-tt * 12.0) * 0.19
            out[i0 : i0 + ln, 0] += sig
            out[i0 : i0 + ln, 1] += sig

        if step_in_bar % 2 == 0:
            ln = min(int(0.22 * SR), n - i0)
            tt = np.arange(ln, dtype=np.float32) / SR
            note = notes[mel_offsets[(step_in_bar // 2) % len(mel_offsets)]]
            f0 = midi_hz(note)
            sig = (np.sin(2 * np.pi * f0 * tt) + 0.28 * np.sin(6 * np.pi * f0 * tt) * np.exp(-tt * 28.0)) * np.exp(-tt * 14.0) * 0.14
            pan = 0.32 if ((step_in_bar // 2) % 2 == 0) else 0.68
            out[i0 : i0 + ln, 0] += sig * (1.0 - pan)
            out[i0 : i0 + ln, 1] += sig * pan

    return np.clip(out, -0.95, 0.95)


def synthesize_bouncy_funk_bgm(duration_s: float, bpm: float = 122.0) -> np.ndarray:
    """Light, crisp, bouncy knowledge-explainer funk/city-pop groove (Rhodes stabs + slap bass + shaker)."""
    n = int(round(duration_s * SR))
    out = np.zeros((n, 2), dtype=np.float32)
    beat = 60.0 / bpm
    step16 = beat / 4.0

    chords = [
        (48, [64, 67, 71, 74]),  # Cmaj9
        (45, [60, 64, 67, 72]),  # Am7
        (41, [60, 64, 69, 72]),  # Fmaj7
        (43, [62, 67, 71, 76]),  # G6
    ]
    stab_steps = {0, 3, 6, 10, 14}
    bass_pattern = {0: 0, 3: 0, 6: 7, 8: 0, 11: 5, 14: 7}

    total_steps = int(duration_s / step16) + 1
    for s in range(total_steps):
        t0 = s * step16
        i0 = int(round(t0 * SR))
        if i0 >= n:
            break
        bar_idx = (s // 16) % 4
        step_in_bar = s % 16
        bass_root, notes = chords[bar_idx]

        if step_in_bar in (0, 6, 8):
            ln = min(int(0.11 * SR), n - i0)
            tt = np.arange(ln, dtype=np.float32) / SR
            f_env = 124.0 * np.exp(-tt * 38.0) + 52.0
            ph = 2.0 * np.pi * np.cumsum(f_env) / SR
            sig = np.sin(ph) * np.exp(-tt * 24.0) * 0.28
            out[i0 : i0 + ln, 0] += sig
            out[i0 : i0 + ln, 1] += sig

        if step_in_bar in (4, 12):
            ln = min(int(0.08 * SR), n - i0)
            tt = np.arange(ln, dtype=np.float32) / SR
            rng = np.random.default_rng(2000 + s)
            noise = rng.standard_normal(ln).astype(np.float32)
            noise[1:] -= 0.72 * noise[:-1]
            sig = noise * np.exp(-tt * 46.0) * 0.14 + np.sin(2 * np.pi * 880 * tt) * np.exp(-tt * 65.0) * 0.08
            out[i0 : i0 + ln, 0] += sig
            out[i0 : i0 + ln, 1] += sig

        ln_sh = min(int(0.032 * SR), n - i0)
        tt_sh = np.arange(ln_sh, dtype=np.float32) / SR
        rng_sh = np.random.default_rng(7000 + s)
        sh = rng_sh.standard_normal(ln_sh).astype(np.float32)
        sh[1:] -= 0.88 * sh[:-1]
        gain_sh = 0.052 if (step_in_bar % 2 == 1) else 0.026
        sh_sig = sh * np.exp(-tt_sh * 95.0) * gain_sh
        pan = 0.60 if (step_in_bar % 2 == 1) else 0.40
        out[i0 : i0 + ln_sh, 0] += sh_sig * (1.0 - pan)
        out[i0 : i0 + ln_sh, 1] += sh_sig * pan

        if step_in_bar in bass_pattern:
            ln = min(int(0.15 * SR), n - i0)
            tt = np.arange(ln, dtype=np.float32) / SR
            f0 = midi_hz(bass_root + bass_pattern[step_in_bar])
            sig = (
                np.sin(2 * np.pi * f0 * tt) * 0.65
                + np.sin(4 * np.pi * f0 * tt) * 0.28 * np.exp(-tt * 16.0)
                + np.sin(6 * np.pi * f0 * tt) * 0.12 * np.exp(-tt * 28.0)
            ) * np.exp(-tt * 15.0) * 0.20
            out[i0 : i0 + ln, 0] += sig
            out[i0 : i0 + ln, 1] += sig

        if step_in_bar in stab_steps:
            ln = min(int(0.18 * SR), n - i0)
            tt = np.arange(ln, dtype=np.float32) / SR
            chord_l = np.zeros(ln, dtype=np.float32)
            chord_r = np.zeros(ln, dtype=np.float32)
            for idx_n, m_note in enumerate(notes):
                f0 = midi_hz(m_note)
                tone = (np.sin(2 * np.pi * f0 * tt) + 0.18 * np.sin(4 * np.pi * f0 * tt) * np.exp(-tt * 22.0)) * np.exp(-tt * 16.0) * 0.055
                p_n = 0.30 + 0.40 * (idx_n / max(1, len(notes) - 1))
                chord_l += tone * (1.0 - p_n)
                chord_r += tone * p_n
            out[i0 : i0 + ln, 0] += chord_l
            out[i0 : i0 + ln, 1] += chord_r

    return np.clip(out, -0.95, 0.95)


def synthesize_minimal_pulse_bgm(duration_s: float, bpm: float = 96.0) -> np.ndarray:
    """Restrained deep documentary / tech-essay pulse (warm sub pulse + muted felt tick + dark Rhodes plucks)."""
    n = int(round(duration_s * SR))
    out = np.zeros((n, 2), dtype=np.float32)
    beat = 60.0 / bpm
    step8 = beat / 2.0

    # Restrained minor-9 documentary loop: Am9 -> Fmaj9 -> Dm9 -> Em7 (4 bars = 32 eighth-notes)
    chords = [
        (45, [57, 64, 67, 71]),  # Am9
        (41, [57, 60, 64, 67]),  # Fmaj9
        (38, [57, 60, 65, 69]),  # Dm9
        (40, [55, 59, 64, 67]),  # Em7
    ]
    total_steps = int(duration_s / step8) + 1
    for s in range(total_steps):
        t0 = s * step8
        i0 = int(round(t0 * SR))
        if i0 >= n:
            break
        bar_idx = (s // 8) % 4
        step_in_bar = s % 8
        bass_root, notes = chords[bar_idx]

        # 1. Soft muted sub-kick pulse on 1 & 3 (steps 0, 4)
        if step_in_bar in (0, 4):
            ln = min(int(0.22 * SR), n - i0)
            tt = np.arange(ln, dtype=np.float32) / SR
            f_env = 78.0 * np.exp(-tt * 28.0) + 42.0
            ph = 2.0 * np.pi * np.cumsum(f_env) / SR
            env = np.minimum(1.0, tt / 0.006) * np.exp(-tt * 14.0)
            sig = np.sin(ph) * env * 0.28
            out[i0 : i0 + ln, 0] += sig
            out[i0 : i0 + ln, 1] += sig

        # 2. Deep sustained sub-bass pulse on bar downbeat + off-beat syncopation
        if step_in_bar in (0, 3, 6):
            ln = min(int(0.38 * SR), n - i0)
            tt = np.arange(ln, dtype=np.float32) / SR
            f0 = midi_hz(bass_root)
            env = np.minimum(1.0, tt / 0.012) * np.exp(-tt * 5.8)
            sig = (np.sin(2 * np.pi * f0 * tt) * 0.78 + np.sin(4 * np.pi * f0 * tt) * 0.16) * env * 0.18
            out[i0 : i0 + ln, 0] += sig
            out[i0 : i0 + ln, 1] += sig

        # 3. Muted clock-like felt percussive tick (gentle, zero bright sizzle)
        ln_tk = min(int(0.035 * SR), n - i0)
        tt_tk = np.arange(ln_tk, dtype=np.float32) / SR
        amp_tk = 0.055 if (step_in_bar % 2 == 0) else 0.025
        tk = np.sin(2 * np.pi * 620.0 * tt_tk) * np.exp(-tt_tk * 95.0) * amp_tk
        pan = 0.44 if (step_in_bar % 2 == 0) else 0.56
        out[i0 : i0 + ln_tk, 0] += tk * (1.0 - pan)
        out[i0 : i0 + ln_tk, 1] += tk * pan

        # 4. Restrained felt Rhodes pluck arpeggio (gentle mid-warmth, never intrusive under VO)
        if step_in_bar in (0, 2, 5, 7):
            ln = min(int(0.45 * SR), n - i0)
            tt = np.arange(ln, dtype=np.float32) / SR
            note = notes[(step_in_bar // 2) % len(notes)]
            f0 = midi_hz(note)
            env = np.minimum(1.0, tt / 0.008) * np.exp(-tt * 6.5)
            tone = (np.sin(2 * np.pi * f0 * tt) + 0.12 * np.sin(4 * np.pi * f0 * tt) * np.exp(-tt * 16.0)) * env * 0.095
            pan = 0.36 if (step_in_bar in (0, 5)) else 0.64
            out[i0 : i0 + ln, 0] += tone * (1.0 - pan)
            out[i0 : i0 + ln, 1] += tone * pan

    return np.clip(out, -0.95, 0.95)


TRANSITION_FOLEY_KINDS = frozenset({
    "shutter_pass",
    "air_whoosh_soft",
    "sub_drop",
    "paper_flip",
    "mechanical_click",
    "whoosh",
    "whip",
})


def synth_foley_cue(kind: str) -> np.ndarray:
    """Clean procedural tactile foley cues across distinct material families (zero hiss).
    Tip: for hero foley, prefer external recorded WAVs generated via `earshot` via hit['path']!"""
    rng = np.random.default_rng(abs(hash(kind)) % 100000)
    if kind == "impact_hit":
        ln = int(0.32 * SR)
        tt = np.arange(ln, dtype=np.float32) / SR
        f = 155.0 * np.exp(-tt * 22.0) + 36.0
        sig = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 11.0) * 0.72
        snap = rng.standard_normal(ln).astype(np.float32) * np.exp(-tt * 48.0) * 0.25
        return sig + snap
    if kind == "sub_drop":
        ln = int(0.46 * SR)
        tt = np.arange(ln, dtype=np.float32) / SR
        f = 108.0 * np.exp(-tt * 7.5) + 32.0
        env = np.minimum(1.0, tt / 0.018) * np.exp(-tt * 5.8)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env * 0.68
    if kind == "air_whoosh_soft":
        ln = int(0.34 * SR)
        tt = np.arange(ln, dtype=np.float32) / SR
        env = np.sin(np.pi * tt / 0.34) ** 2.2
        n = rng.standard_normal(ln).astype(np.float32)
        ker = np.ones(42, dtype=np.float32) / 42.0
        n = np.convolve(np.convolve(n, ker, mode="same"), ker, mode="same")
        return n * env * 0.62
    if kind == "paper_flip":
        ln = int(0.24 * SR)
        tt = np.arange(ln, dtype=np.float32) / SR
        n = rng.standard_normal(ln).astype(np.float32)
        n[1:] -= 0.62 * n[:-1]
        env = (np.sin(np.pi * tt / 0.24) ** 1.4) * (0.65 + 0.35 * np.sin(2 * np.pi * 16.0 * tt))
        return n * env * 0.28
    if kind == "mechanical_click":
        ln = int(0.09 * SR)
        tt = np.arange(ln, dtype=np.float32) / SR
        c1 = np.sin(2 * np.pi * 1950 * tt) * np.exp(-tt * 140.0) * 0.45
        c2 = np.sin(2 * np.pi * 880 * tt) * np.exp(-tt * 90.0) * 0.35
        imp = rng.standard_normal(ln).astype(np.float32) * np.exp(-tt * 220.0) * 0.30
        return c1 + c2 + imp
    if kind == "stamp_thud":
        ln = int(0.28 * SR)
        tt = np.arange(ln, dtype=np.float32) / SR
        f = 130.0 * np.exp(-tt * 30.0) + 42.0
        thump = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 15.0) * 0.78
        slap = rng.standard_normal(ln).astype(np.float32) * np.exp(-tt * 90.0) * 0.22
        return thump + slap
    if kind == "lock_snap":
        ln = int(0.22 * SR)
        tt = np.arange(ln, dtype=np.float32) / SR
        out = np.zeros(ln, dtype=np.float32)
        for off_s, hz, amp in ((0.0, 1420.0, 0.42), (0.045, 2240.0, 0.48), (0.055, 510.0, 0.35)):
            i0 = int(off_s * SR)
            sub = tt[: ln - i0]
            out[i0:] += np.sin(2 * np.pi * hz * sub) * np.exp(-sub * 75.0) * amp
        return out
    if kind == "laser_slice":
        ln = int(0.42 * SR)
        tt = np.arange(ln, dtype=np.float32) / SR
        f = 980.0 * np.exp(-tt * 3.8) + 210.0
        env = np.minimum(1.0, tt / 0.015) * np.exp(-tt * 6.0)
        buzz = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.42 + np.sin(4 * np.pi * np.cumsum(f) / SR) * 0.16
        return buzz * env
    if kind == "stone_rumble":
        ln = int(0.58 * SR)
        tt = np.arange(ln, dtype=np.float32) / SR
        n = rng.standard_normal(ln).astype(np.float32)
        ker = np.ones(96, dtype=np.float32) / 96.0
        low_n = np.convolve(np.convolve(n, ker, mode="same"), ker, mode="same")
        sub = np.sin(2 * np.pi * 52.0 * tt) * 0.35
        env = np.sin(np.pi * tt / 0.58) ** 1.3
        return (low_n * 1.4 + sub) * env * 0.48
    if kind == "glass_chime":
        ln = int(0.48 * SR)
        tt = np.arange(ln, dtype=np.float32) / SR
        return (
            np.sin(2 * np.pi * 1568 * tt) * 0.42
            + np.sin(2 * np.pi * 2349 * tt) * 0.28
            + np.sin(2 * np.pi * 3136 * tt) * 0.14
        ) * np.exp(-tt * 8.5) * 0.45
    if kind == "bean_scatter":
        ln = int(0.55 * SR)
        out = np.zeros(ln, dtype=np.float32)
        for k in range(12):
            off = int(rng.uniform(0.0, 0.42) * SR)
            dur_t = min(int(0.045 * SR), ln - off)
            if dur_t <= 4:
                continue
            sub = np.arange(dur_t, dtype=np.float32) / SR
            hz = rng.uniform(1400.0, 3200.0)
            out[off : off + dur_t] += np.sin(2 * np.pi * hz * sub) * np.exp(-sub * 115.0) * rng.uniform(0.14, 0.30)
        return np.clip(out, -0.85, 0.85)
    if kind == "chime_tick":
        ln = int(0.28 * SR)
        tt = np.arange(ln, dtype=np.float32) / SR
        return (np.sin(2 * np.pi * 1174 * tt) * 0.5 + np.sin(2 * np.pi * 1760 * tt) * 0.3) * np.exp(-tt * 15.0) * 0.42
    if kind == "shutter_pass":
        ln = int(0.26 * SR)
        tt = np.arange(ln, dtype=np.float32) / SR
        env = np.sin(np.pi * tt / 0.26) ** 1.6
        n = rng.standard_normal(ln).astype(np.float32)
        n = np.convolve(n, np.ones(12, dtype=np.float32) / 12.0, mode="same")
        return n * env * 0.35
    if kind == "error_knock":
        ln = int(0.24 * SR)
        tt = np.arange(ln, dtype=np.float32) / SR
        return (np.sin(2 * np.pi * 220 * tt) + 0.5 * np.sin(2 * np.pi * 165 * tt)) * np.exp(-tt * 18.0) * 0.52
    if kind == "marker_stroke":
        ln = int(0.36 * SR)
        tt = np.arange(ln, dtype=np.float32) / SR
        n = rng.standard_normal(ln).astype(np.float32)
        n[1:] -= 0.7 * n[:-1]
        return n * np.sin(np.pi * tt / 0.36) * 0.16
    if kind == "spark_clink":
        ln = int(0.16 * SR)
        tt = np.arange(ln, dtype=np.float32) / SR
        return (np.sin(2 * np.pi * 2400 * tt) + 0.4 * np.sin(2 * np.pi * 3800 * tt)) * np.exp(-tt * 28.0) * 0.26
    if kind == "metal_clang":
        ln = int(0.45 * SR)
        tt = np.arange(ln, dtype=np.float32) / SR
        return (np.sin(2 * np.pi * 580 * tt) + 0.6 * np.sin(2 * np.pi * 920 * tt) + 0.35 * np.sin(2 * np.pi * 1510 * tt)) * np.exp(-tt * 9.0) * 0.42
    ln = int(0.22 * SR)
    tt = np.arange(ln, dtype=np.float32) / SR
    n = rng.standard_normal(ln).astype(np.float32)
    n[1:] -= 0.55 * n[:-1]
    return n * np.sin(np.pi * tt / 0.22) * 0.22


def audit_sfx_diversity(hits: Optional[list], max_same_transition_share: float = 0.35) -> List[str]:
    """v8.1.0 Anti-Repetition SFX Gate:
    Prevents slapping the exact same transition SFX (e.g. 11x `shutter_pass`) across every scene join.
    Checks:
      1. Zero back-to-back identical transition SFX tags (distinct external `.wav` paths are allowed).
      2. When >= 4 transition hits exist, no single transition tag may exceed `max_same_transition_share` (35%)."""
    if not hits:
        return []
    tr_seq = []
    for h in sorted(hits, key=lambda x: float(x.get("t", 0.0))):
        kind = str(h.get("kind", "") or "").strip().lower()
        role = str(h.get("role", "") or "").strip().lower()
        path = str(h.get("path", "") or "").strip()
        is_tr = (role == "transition") or (kind in TRANSITION_FOLEY_KINDS)
        if not is_tr:
            continue
        sig_id = f"wav:{Path(path).name}" if path else f"kind:{kind or 'unknown'}"
        tr_seq.append((round(float(h.get("t", 0.0)), 2), sig_id))

    issues: List[str] = []
    if len(tr_seq) < 2:
        return issues

    for i in range(1, len(tr_seq)):
        if tr_seq[i][1] == tr_seq[i - 1][1]:
            issues.append(
                f"Consecutive identical transition SFX '{tr_seq[i][1]}' at t={tr_seq[i - 1][0]}s and t={tr_seq[i][0]}s "
                f"(vary material textures or drop redundant SFX on smooth camera flights!)"
            )

    if len(tr_seq) >= 4:
        counts: Dict[str, int] = {}
        for _, sid in tr_seq:
            counts[sid] = counts.get(sid, 0) + 1
        top_id, top_n = max(counts.items(), key=lambda kv: kv[1])
        share = top_n / float(len(tr_seq))
        if share > float(max_same_transition_share) + 1e-6:
            issues.append(
                f"Monotone transition SFX spam: '{top_id}' accounts for {top_n}/{len(tr_seq)} ({share * 100:.0f}% > "
                f"{max_same_transition_share * 100:.0f}%) — diversify with physical foley / earshot WAVs!"
            )
    return issues


def load_wav_48k_stereo(path: Path) -> np.ndarray:
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        tmp = tf.name
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(path), "-ar", str(SR), "-ac", "2", "-f", "wav", tmp],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        with wave.open(tmp, "rb") as wf:
            raw = wf.readframes(wf.getnframes())
            arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
            return arr.reshape(-1, 2)
    finally:
        Path(tmp).unlink(missing_ok=True)


def write_wav_16bit(path: Path, stereo: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def _loop_or_trim_stereo(src: np.ndarray, target_len: int, loop_xfade_s: float = 0.03) -> np.ndarray:
    """Loop or trim stereo audio cleanly to exact `target_len` samples with smooth seam crossfade."""
    if target_len <= 0:
        return np.zeros((0, 2), dtype=np.float32)
    if len(src) == 0:
        return np.zeros((target_len, 2), dtype=np.float32)
    if len(src) >= target_len:
        return src[:target_len].copy()

    xf = min(len(src) // 4, int(round(loop_xfade_s * SR)))
    step = max(1, len(src) - xf)
    out = np.zeros((target_len, 2), dtype=np.float32)
    pos = 0
    first = True
    while pos < target_len:
        seg = src.copy()
        if not first and xf > 0:
            seg[:xf] *= np.linspace(0.0, 1.0, xf, dtype=np.float32)[:, None]
        if pos + step < target_len and xf > 0 and len(seg) > xf:
            seg[-xf:] *= np.linspace(1.0, 0.0, xf, dtype=np.float32)[:, None]
        ln = min(len(seg), target_len - pos)
        out[pos : pos + ln] += seg[:ln]
        pos += step
        first = False
    return out


def compute_ducking_envelope(
    vo_stereo: np.ndarray,
    duck_gain: float,
    attack_s: float = 0.080,
    release_s: float = 0.400,
    thresh: float = 0.015,
) -> np.ndarray:
    """Compute asymmetric attack/release sidechain gain curve (1.0 when silent -> duck_gain when VO speaks)."""
    n = len(vo_stereo)
    if n == 0:
        return np.ones(0, dtype=np.float32)
    blk = 96  # 2ms control frame @ 48kHz
    m = max(1, math.ceil(n / blk))
    pad_n = m * blk
    mono = np.mean(np.abs(vo_stereo), axis=1)
    if pad_n > n:
        mono = np.pad(mono, (0, pad_n - n))
    blk_rms = np.sqrt(np.mean((mono.reshape(m, blk)) ** 2, axis=1) + 1e-12)

    # Tiny 40ms speech hangover so inter-syllable gaps don't pump
    hang_frames = int(round(0.040 / (blk / float(SR))))
    active = blk_rms > thresh
    if hang_frames > 1:
        held = active.copy()
        cnt = 0
        for i in range(m):
            if active[i]:
                cnt = hang_frames
                held[i] = True
            elif cnt > 0:
                cnt -= 1
                held[i] = True
        active = held

    dt = blk / float(SR)
    # Use tau = T / 2.3 so 90% transition completes right at attack_s / release_s
    alpha_atk = 1.0 - math.exp(-dt / max(1e-4, attack_s / 2.3))
    alpha_rel = 1.0 - math.exp(-dt / max(1e-4, release_s / 2.3))

    env_blk = np.ones(m, dtype=np.float32)
    g = 1.0
    for i in range(m):
        tgt = duck_gain if active[i] else 1.0
        a = alpha_atk if tgt < g else alpha_rel
        g += a * (tgt - g)
        env_blk[i] = g

    t_blk = (np.arange(m, dtype=np.float32) + 0.5) * blk
    t_smp = np.arange(n, dtype=np.float32)
    return np.interp(t_smp, t_blk, env_blk).astype(np.float32)


def put_peak_aligned(
    target_buf: np.ndarray,
    sig: np.ndarray,
    event_t: float,
    gain: float = 1.0,
    align: str = "peak",
    fade_ms: float = 8.0,
) -> int:
    """Place `sig` into `target_buf` so its acoustic RMS peak (or onset/start) lands at `round(event_t * SR)`."""
    if len(sig) == 0 or len(target_buf) == 0:
        return int(round(float(event_t) * SR))
    s = np.asarray(sig, dtype=np.float32)
    if s.ndim == 1:
        s = np.column_stack([s, s])
    elif s.shape[1] == 1:
        s = np.repeat(s, 2, axis=1)
    else:
        s = s[:, :2].copy()

    win = max(1, min(len(s), int(round(0.005 * SR))))  # 5ms RMS window
    pwr = np.mean(s * s, axis=1)
    rms_sq = np.convolve(pwr, np.ones(win, dtype=np.float32) / win, mode="same")
    peak_idx = int(np.argmax(rms_sq))

    if align == "start":
        anchor_idx = 0
    elif align == "onset":
        thr = float(np.max(rms_sq)) * 0.20
        hits_idx = np.where(rms_sq >= thr)[0]
        anchor_idx = int(hits_idx[0]) if len(hits_idx) else peak_idx
    else:
        anchor_idx = peak_idx

    fade_n = min(len(s) // 3, int(round(max(0.0, fade_ms) * 0.001 * SR)))
    if fade_n > 0:
        s[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)[:, None]
        if anchor_idx > fade_n:
            s[:fade_n] *= np.linspace(0.0, 1.0, fade_n, dtype=np.float32)[:, None]
        elif anchor_idx > 4:
            tiny = min(anchor_idx, int(round(0.001 * SR)))
            if tiny > 1:
                s[:tiny] *= np.linspace(0.0, 1.0, tiny, dtype=np.float32)[:, None]

    target_peak_idx = int(round(float(event_t) * SR))
    start_idx = target_peak_idx - anchor_idx
    dst0 = max(0, start_idx)
    dst1 = min(len(target_buf), start_idx + len(s))
    if dst1 > dst0:
        src0 = dst0 - start_idx
        src1 = src0 + (dst1 - dst0)
        target_buf[dst0:dst1] += s[src0:src1] * float(gain)
    return target_peak_idx


def _master_loudnorm(raw_wav: Path, out_wav: Path) -> None:
    """Two-pass EBU R128 loudness master to -14.0 LUFS / -1.0 dBTP (with safe 1-pass fallback)."""
    p1 = subprocess.run(
        ["ffmpeg", "-y", "-i", str(raw_wav), "-af", "loudnorm=I=-14.0:TP=-1.0:LRA=8:print_format=json", "-f", "null", "-"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    m = re.search(r"\{[\s\S]*?\}", p1.stderr)
    af = "loudnorm=I=-14.0:TP=-1.0:LRA=8"
    if m:
        try:
            stats = json.loads(m.group(0))
            mi = float(stats["input_i"])
            if math.isfinite(mi) and mi > -65.0:
                af = (
                    f"loudnorm=I=-14.0:TP=-1.0:LRA=8:"
                    f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
                    f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
                    f"offset={stats['target_offset']}:linear=true"
                )
        except Exception:
            pass

    out_wav.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(raw_wav), "-af", af, "-ar", str(SR), "-ac", "2", str(out_wav)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def mix_audio(
    duration_s: float,
    out_wav: Path,
    vo_path: Optional[Path] = None,
    cues: Optional[list] = None,
    bpm: float = 128.0,
    bgm_gain: float = 0.24,
    duck_ratio: Optional[float] = None,
    sfx_wav: Optional[Path] = None,
    sfx_gain: float = 1.0,
    style: str = "bouncy_funk",
    breaks: Optional[list] = None,
    bgm_wav: Optional[Path] = None,
    beds: Optional[list] = None,
    hits: Optional[list] = None,
    save_stems_dir: Optional[Path] = None,
    strict_sfx_diversity: bool = True,
) -> Dict[str, str]:
    out_wav = Path(out_wav)
    sfx_issues = audit_sfx_diversity((cues or []) + (hits or []))
    if sfx_issues:
        for iss in sfx_issues:
            print(f"[SFX_DIVERSITY_BLOCKED] {iss}")
        if strict_sfx_diversity:
            raise ValueError(f"SFX Diversity Gate FAILED ({len(sfx_issues)} issues): {sfx_issues[0]}")
    n = int(round(duration_s * SR))
    bgm_duck = float(duck_ratio) if duck_ratio is not None else (10.0 ** (-7.0 / 20.0))  # -7 dB default
    beds_duck = 10.0 ** (-5.0 / 20.0)  # -5 dB default

    # 1. Music Stem (external WAV or procedural style)
    if bgm_wav and Path(bgm_wav).exists():
        ext_bgm = load_wav_48k_stereo(Path(bgm_wav))
        bgm = _loop_or_trim_stereo(ext_bgm, n) * float(bgm_gain)
        fi = min(n // 4, int(round(0.05 * SR)))
        fo = min(n // 3, int(round(min(1.2, duration_s * 0.12) * SR)))
        if fi > 0:
            bgm[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
        if fo > 0:
            bgm[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    elif style == "minimal_pulse":
        bgm = synthesize_minimal_pulse_bgm(duration_s, bpm=bpm) * float(bgm_gain)
    elif style == "bouncy_funk":
        bgm = synthesize_bouncy_funk_bgm(duration_s, bpm=bpm) * float(bgm_gain)
    else:
        bgm = synthesize_upbeat_bgm(duration_s, bpm=bpm) * float(bgm_gain)

    for br in (breaks or []):
        i0 = max(0, int(round(float(br["t0"]) * SR)))
        i1 = min(n, int(round((float(br["t0"]) + float(br.get("dur", 0.35))) * SR)))
        if i1 > i0:
            fade = min(int(0.03 * SR), (i1 - i0) // 2)
            env = np.zeros(i1 - i0, dtype=np.float32)
            if fade > 0:
                env[:fade] = np.linspace(1.0, 0.0, fade, dtype=np.float32)
                env[-fade:] = np.linspace(0.0, 1.0, fade, dtype=np.float32)
            bgm[i0:i1] *= env[:, None]

    # 2. Ambience Beds Stem
    beds_stem = np.zeros((n, 2), dtype=np.float32)
    for bed in (beds or []):
        bp = bed.get("path")
        if not bp or not Path(bp).exists():
            continue
        t0 = max(0.0, float(bed.get("t0", 0.0)))
        t1 = min(duration_s, float(bed.get("t1", duration_s)))
        if t1 <= t0:
            continue
        i0 = int(round(t0 * SR))
        i1 = int(round(t1 * SR))
        seg_n = i1 - i0
        if seg_n <= 0:
            continue
        src = load_wav_48k_stereo(Path(bp))
        seg = _loop_or_trim_stereo(src, seg_n) * float(bed.get("gain", 0.18))
        fade_n = min(seg_n // 2, int(round(float(bed.get("fade", 0.45)) * SR)))
        if fade_n > 0:
            seg[:fade_n] *= np.linspace(0.0, 1.0, fade_n, dtype=np.float32)[:, None]
            seg[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)[:, None]
        beds_stem[i0:i1] += seg

    # 3. Voice Stem & Asymmetric Sidechain Ducking
    voice_stem = np.zeros((n, 2), dtype=np.float32)
    if vo_path and Path(vo_path).exists():
        vo = load_wav_48k_stereo(Path(vo_path))
        vn = min(n, len(vo))
        voice_stem[:vn] = vo[:vn]
        duck_bgm_env = compute_ducking_envelope(voice_stem, duck_gain=bgm_duck, attack_s=0.080, release_s=0.400)
        duck_beds_env = compute_ducking_envelope(voice_stem, duck_gain=beds_duck, attack_s=0.080, release_s=0.400)
        music_stem = bgm * duck_bgm_env[:, None]
        beds_stem = beds_stem * duck_beds_env[:, None]
    else:
        music_stem = bgm

    # 4. Hits & Foley Stem (acoustic peak-aligned hits + legacy cues + sfx_wav)
    hits_stem = np.zeros((n, 2), dtype=np.float32)
    for cue in (cues or []):
        t_s = float(cue["t"])
        kind = cue.get("kind", "chime_tick")
        gain = float(cue.get("gain", 0.55))
        align = str(cue.get("align", "start"))
        sig = synth_foley_cue(kind)
        put_peak_aligned(hits_stem, sig, t_s, gain=gain, align=align)

    for hit in (hits or []):
        t_s = float(hit["t"])
        gain = float(hit.get("gain", 0.75))
        align = str(hit.get("align", "peak"))
        fade_ms = float(hit.get("fade_ms", 8.0))
        hp = hit.get("path")
        if hp and Path(hp).exists():
            sig = load_wav_48k_stereo(Path(hp))
        else:
            sig = synth_foley_cue(str(hit.get("kind", "impact_hit")))
        put_peak_aligned(hits_stem, sig, t_s, gain=gain, align=align, fade_ms=fade_ms)

    if sfx_wav and Path(sfx_wav).exists():
        sfx = load_wav_48k_stereo(Path(sfx_wav))
        sn = min(n, len(sfx))
        hits_stem[:sn] += sfx[:sn] * float(sfx_gain)

    if save_stems_dir is not None:
        sdir = Path(save_stems_dir)
        sdir.mkdir(parents=True, exist_ok=True)
        write_wav_16bit(sdir / "stem_voice.wav", np.clip(voice_stem, -0.98, 0.98))
        write_wav_16bit(sdir / "stem_music.wav", np.clip(music_stem, -0.98, 0.98))
        write_wav_16bit(sdir / "stem_beds.wav", np.clip(beds_stem, -0.98, 0.98))
        write_wav_16bit(sdir / "stem_hits.wav", np.clip(hits_stem, -0.98, 0.98))

    mix = voice_stem + music_stem + beds_stem + hits_stem
    raw_tmp = out_wav.with_suffix(".raw.wav")
    write_wav_16bit(raw_tmp, np.clip(mix, -0.98, 0.98))
    _master_loudnorm(raw_tmp, out_wav)
    raw_tmp.unlink(missing_ok=True)
    print(f"AUDIO_MASTER_READY: {out_wav} ({duration_s:.2f}s @ {bpm} BPM, style={style})")
    return {"master": str(out_wav)}


def run_self_test() -> None:
    with tempfile.TemporaryDirectory(prefix="audio_mix_v8_test_") as td:
        td = Path(td)

        # 1. Peak-alignment accuracy check (<= 2ms error)
        buf = np.zeros((int(2.5 * SR), 2), dtype=np.float32)
        ln = int(0.60 * SR)
        tt = np.arange(ln, dtype=np.float32) / SR
        # Build a whoosh-ramp peaking right at local t = 0.350s
        env = np.exp(-((tt - 0.350) ** 2) / (2 * 0.012 ** 2))
        sig = np.sin(2 * np.pi * 440.0 * tt) * env
        target_event_t = 1.250
        put_peak_aligned(buf, sig, event_t=target_event_t, gain=0.9, align="peak")
        mono_pwr = np.mean(buf * buf, axis=1)
        rms = np.convolve(mono_pwr, np.ones(240, dtype=np.float32) / 240.0, mode="same")
        measured_peak_t = float(np.argmax(rms)) / SR
        assert abs(measured_peak_t - target_event_t) <= 0.002, (
            f"Peak alignment error too large: measured={measured_peak_t:.4f}s vs target={target_event_t:.4f}s"
        )

        # 2. Synthesize VO burst (0.4s..1.8s), external BGM WAV, 2 crossfaded Ambience Beds, and Hits JSON
        dur = 3.5
        n = int(round(dur * SR))
        t_arr = np.arange(n, dtype=np.float32) / SR
        vo_sig = np.zeros((n, 2), dtype=np.float32)
        v_mask = (t_arr >= 0.40) & (t_arr <= 1.80)
        vo_sig[v_mask, 0] = np.sin(2 * np.pi * 220.0 * t_arr[v_mask]) * 0.35
        vo_sig[v_mask, 1] = vo_sig[v_mask, 0]
        vo_wav = td / "vo.wav"
        write_wav_16bit(vo_wav, vo_sig)

        ext_bgm = synthesize_minimal_pulse_bgm(1.5, bpm=96.0)
        ext_bgm_wav = td / "ext_bgm.wav"
        write_wav_16bit(ext_bgm_wav, ext_bgm)

        bed1_wav = td / "bed1.wav"
        bed2_wav = td / "bed2.wav"
        b_tt = np.arange(int(1.2 * SR), dtype=np.float32) / SR
        write_wav_16bit(bed1_wav, np.column_stack([np.sin(2 * np.pi * 110 * b_tt) * 0.25] * 2))
        write_wav_16bit(bed2_wav, np.column_stack([np.sin(2 * np.pi * 165 * b_tt) * 0.25] * 2))

        hit_wav = td / "hit_whoosh_slam.wav"
        write_wav_16bit(hit_wav, np.column_stack([sig, sig]))

        beds = [
            {"path": str(bed1_wav), "t0": 0.0, "t1": 2.0, "gain": 0.25, "fade": 0.40},
            {"path": str(bed2_wav), "t0": 1.6, "t1": 3.5, "gain": 0.25, "fade": 0.40},
        ]
        hits = [
            {"path": str(hit_wav), "t": 1.25, "gain": 0.8, "align": "peak"},
            {"kind": "chime_tick", "t": 2.40, "gain": 0.6, "align": "peak"},
        ]

        stems_dir = td / "stems"
        master_wav = td / "master.wav"
        mix_audio(
            duration_s=dur,
            out_wav=master_wav,
            vo_path=vo_wav,
            bgm_wav=ext_bgm_wav,
            beds=beds,
            hits=hits,
            style="minimal_pulse",
            bpm=96.0,
            save_stems_dir=stems_dir,
        )
        assert master_wav.exists() and master_wav.stat().st_size > 10_000
        for sname in ("stem_voice.wav", "stem_music.wav", "stem_beds.wav", "stem_hits.wav"):
            sp = stems_dir / sname
            assert sp.exists() and sp.stat().st_size > 10_000, f"Missing stem {sname}"

        # 3. Verify sidechain ducking attenuation under VO (0.7..1.6s) vs silent region (2.6..3.3s)
        m_stem = load_wav_48k_stereo(stems_dir / "stem_music.wav")
        b_stem = load_wav_48k_stereo(stems_dir / "stem_beds.wav")
        rms_music_vo = float(np.sqrt(np.mean(m_stem[int(0.7 * SR) : int(1.6 * SR)] ** 2)))
        rms_music_free = float(np.sqrt(np.mean(m_stem[int(2.4 * SR) : int(3.0 * SR)] ** 2)))
        rms_beds_vo = float(np.sqrt(np.mean(b_stem[int(0.7 * SR) : int(1.6 * SR)] ** 2)))
        rms_beds_free = float(np.sqrt(np.mean(b_stem[int(2.4 * SR) : int(3.0 * SR)] ** 2)))
        assert rms_music_vo < rms_music_free * 0.60, f"Music ducking failed: vo={rms_music_vo:.4f} vs free={rms_music_free:.4f}"
        assert rms_beds_vo < rms_beds_free * 0.72, f"Beds ducking failed: vo={rms_beds_vo:.4f} vs free={rms_beds_free:.4f}"

        # 4. Verify -14.0 LUFS / <= -1.0 dBTP via ffmpeg ebur128
        p = subprocess.run(
            ["ffmpeg", "-i", str(master_wav), "-af", "ebur128=peak=true", "-f", "null", "-"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        lufs_m = re.findall(r"I:\s*(-?\d+\.\d+)\s*LUFS", p.stderr)
        peak_m = re.findall(r"Peak:\s*(-?\d+\.\d+)\s*dBFS", p.stderr)
        assert lufs_m and peak_m, f"ffmpeg ebur128 failed: {p.stderr}"
        lufs, tp = float(lufs_m[-1]), float(peak_m[-1])
        assert -15.5 <= lufs <= -12.5, f"Expected ~-14.0 LUFS, got {lufs}"
        assert tp <= -0.5, f"Expected <= -1.0 dBTP (tol -0.5), got {tp}"

        # 5. Also verify minimal_pulse & bouncy_funk & upbeat_pop direct calls
        for st in ("minimal_pulse", "bouncy_funk", "upbeat_pop"):
            out_s = td / f"{st}.wav"
            mix_audio(duration_s=2.0, out_wav=out_s, style=st, bpm=96.0 if st == "minimal_pulse" else 124.0)
            assert out_s.exists()

        # 6. Verify v8.1.0 Anti-Repetition SFX Diversity Gate (blocks 5x shutter_pass, passes diverse foley)
        bad_hits = [{"t": float(i + 1), "kind": "shutter_pass"} for i in range(5)]
        bad_issues = audit_sfx_diversity(bad_hits)
        assert len(bad_issues) >= 2, f"Expected monotone transition SFX failure, got {bad_issues}"
        good_hits = [
            {"t": 1.0, "kind": "paper_flip"},
            {"t": 2.0, "kind": "sub_drop"},
            {"t": 3.0, "kind": "air_whoosh_soft"},
            {"t": 4.0, "kind": "mechanical_click"},
            {"t": 5.0, "kind": "bean_scatter"},
            {"t": 6.0, "kind": "lock_snap"},
            {"t": 7.0, "kind": "laser_slice"},
        ]
        good_issues = audit_sfx_diversity(good_hits)
        assert not good_issues, f"Expected diverse foley PASS, got {good_issues}"

        print(
            f"AUDIO_UPBEAT_MIX_SELF_TEST: PASS "
            f"(4-stem + peak_align_err={abs(measured_peak_t - target_event_t)*1000:.2f}ms <= 2ms, "
            f"ducking + sfx_diversity verified, LUFS={lufs:.1f}, TP={tp:.1f} dBFS)"
        )


def main() -> None:
    ap = argparse.ArgumentParser(description="4-Stem Audio Mixer (VO + BGM + Beds + Peak-Aligned Hits, -14 LUFS).")
    ap.add_argument("--duration", type=float, default=None)
    ap.add_argument("--vo", default=None, help="Optional voiceover WAV/MP3 path")
    ap.add_argument("--cues", default=None, help="Optional JSON list of {t, kind, gain} foley cues")
    ap.add_argument("--hits-json", default=None, help="Optional JSON list of {path|kind, t, gain, align, fade_ms} peak-aligned hits")
    ap.add_argument("--beds-json", default=None, help="Optional JSON list of {path, t0, t1, gain, fade} crossfaded ambience beds")
    ap.add_argument("--bgm-wav", default=None, help="Optional external BGM WAV/MP3 path (loops/trims cleanly)")
    ap.add_argument("--sfx-wav", default=None, help="Optional 48kHz stereo WAV rendered by shouzhuo-sfx")
    ap.add_argument("--sfx-gain", type=float, default=1.0, help="Gain multiplier for --sfx-wav (default 1.0)")
    ap.add_argument("--bgm-gain", type=float, default=0.24, help="Gain multiplier for BGM (default 0.24)")
    ap.add_argument("--bpm", type=float, default=None)
    ap.add_argument(
        "--style",
        choices=["bouncy_funk", "upbeat_pop", "minimal_pulse"],
        default="bouncy_funk",
        help="BGM groove style: bouncy_funk, upbeat_pop, or minimal_pulse (restrained 96 BPM pulse)",
    )
    ap.add_argument("--breaks-json", default=None, help="Optional JSON list of {t0, dur} brief BGM silence drops before punchlines")
    ap.add_argument("--save-stems-dir", default=None, help="Optional directory to save stem_voice/music/beds/hits.wav")
    ap.add_argument("--allow-repeated-sfx", action="store_true", help="Disable anti-repetition transition SFX gate (testing only)")
    ap.add_argument("--out", default=None)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return
    if args.duration is None or not args.out:
        ap.error("--duration and --out are required unless --self-test is set")

    bpm = float(args.bpm) if args.bpm is not None else (96.0 if args.style == "minimal_pulse" else 124.0)
    cues = json.loads(Path(args.cues).read_text(encoding="utf-8")) if args.cues else []
    hits = json.loads(Path(args.hits_json).read_text(encoding="utf-8")) if args.hits_json else []
    beds = json.loads(Path(args.beds_json).read_text(encoding="utf-8")) if args.beds_json else []
    breaks = json.loads(Path(args.breaks_json).read_text(encoding="utf-8")) if args.breaks_json else []

    mix_audio(
        args.duration,
        Path(args.out),
        Path(args.vo) if args.vo else None,
        cues=cues,
        bpm=bpm,
        bgm_gain=args.bgm_gain,
        sfx_wav=Path(args.sfx_wav) if args.sfx_wav else None,
        sfx_gain=args.sfx_gain,
        style=args.style,
        breaks=breaks,
        bgm_wav=Path(args.bgm_wav) if args.bgm_wav else None,
        beds=beds,
        hits=hits,
        save_stems_dir=Path(args.save_stems_dir) if args.save_stems_dir else None,
        strict_sfx_diversity=not args.allow_repeated_sfx,
    )


if __name__ == "__main__":
    main()
