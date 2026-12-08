#!/usr/bin/env python3
"""128 BPM Upbeat Synth-Pop/Marimba BGM + VO Sidechain Ducking + Tactile Foley Mixer.

Produces clean, zero-hiss broadcast-ready 48kHz stereo audio mastered to -14.0 LUFS / <= -1.0 dBTP:
  - Synthesizes bright upbeat 128 BPM progression (Fmaj7 -> C -> Dm7 -> Bbmaj7) with punchy kick,
    crisp snare, 16th hi-hats, warm bass, and bouncy marimba arpeggio (no external royalty BGM required!)
  - Sidechain-ducks BGM smoothly whenever real VO is speaking so narration stays crystal clear
  - Layers synced tactile foley cues from JSON (shutter_pass, chime_tick, impact_hit, spark_clink,
    paper_slide, error_knock, marker_stroke, metal_clang)
"""

import argparse
import json
import math
import subprocess
import tempfile
import wave
from pathlib import Path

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

    # Fmaj7 - C - Dm7 - Bbmaj7 chord loop (4 bars = 16 beats)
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

        # 1. Punchy 4-on-the-floor kick (steps 0, 4, 8, 12)
        if step_in_bar in (0, 4, 8, 12):
            ln = min(int(0.14 * SR), n - i0)
            tt = np.arange(ln, dtype=np.float32) / SR
            f_env = 138.0 * np.exp(-tt * 34.0) + 48.0
            ph = 2.0 * np.pi * np.cumsum(f_env) / SR
            sig = np.sin(ph) * np.exp(-tt * 20.0) * 0.34
            out[i0:i0 + ln, 0] += sig
            out[i0:i0 + ln, 1] += sig

        # 2. Crisp snappy clap/snare (steps 4, 12)
        if step_in_bar in (4, 12):
            ln = min(int(0.11 * SR), n - i0)
            tt = np.arange(ln, dtype=np.float32) / SR
            rng = np.random.default_rng(1000 + s)
            noise = rng.standard_normal(ln).astype(np.float32)
            # High-pass emphasize snap
            noise[1:] = noise[1:] - 0.65 * noise[:-1]
            sig = (noise * np.exp(-tt * 36.0) * 0.16 + np.sin(2 * np.pi * 210 * tt) * np.exp(-tt * 42.0) * 0.10)
            out[i0:i0 + ln, 0] += sig
            out[i0:i0 + ln, 1] += sig

        # 3. Crisp off-beat hi-hat (every 2nd 16th)
        if step_in_bar % 2 == 1:
            ln = min(int(0.04 * SR), n - i0)
            tt = np.arange(ln, dtype=np.float32) / SR
            rng = np.random.default_rng(5000 + s)
            noise = rng.standard_normal(ln).astype(np.float32)
            noise[1:] -= 0.85 * noise[:-1]
            sig = noise * np.exp(-tt * 85.0) * 0.065
            pan = 0.62 if (step_in_bar % 4 == 1) else 0.38
            out[i0:i0 + ln, 0] += sig * (1.0 - pan)
            out[i0:i0 + ln, 1] += sig * pan

        # 4. Bouncy syncopated synth bass (steps 0, 3, 6, 8, 10, 14)
        if step_in_bar in (0, 3, 6, 8, 10, 14):
            ln = min(int(0.18 * SR), n - i0)
            tt = np.arange(ln, dtype=np.float32) / SR
            f0 = midi_hz(bass_m)
            sig = (np.sin(2 * np.pi * f0 * tt) * 0.7 + np.sin(4 * np.pi * f0 * tt) * 0.25) * np.exp(-tt * 12.0) * 0.19
            out[i0:i0 + ln, 0] += sig
            out[i0:i0 + ln, 1] += sig

        # 5. Bright stereo marimba pluck arpeggio (every 8th note!)
        if step_in_bar % 2 == 0:
            ln = min(int(0.22 * SR), n - i0)
            tt = np.arange(ln, dtype=np.float32) / SR
            note = notes[mel_offsets[(step_in_bar // 2) % len(mel_offsets)]]
            f0 = midi_hz(note)
            sig = (np.sin(2 * np.pi * f0 * tt) + 0.28 * np.sin(6 * np.pi * f0 * tt) * np.exp(-tt * 28.0)) * np.exp(-tt * 14.0) * 0.14
            pan = 0.32 if ((step_in_bar // 2) % 2 == 0) else 0.68
            out[i0:i0 + ln, 0] += sig * (1.0 - pan)
            out[i0:i0 + ln, 1] += sig * pan

    return np.clip(out, -0.95, 0.95)


def synth_foley_cue(kind: str) -> np.ndarray:
    """Clean procedural tactile foley cues (zero continuous noise hiss!)."""
    rng = np.random.default_rng(abs(hash(kind)) % 100000)
    if kind == "impact_hit":
        ln = int(0.32 * SR)
        tt = np.arange(ln, dtype=np.float32) / SR
        f = 155.0 * np.exp(-tt * 22.0) + 36.0
        sig = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 11.0) * 0.72
        snap = rng.standard_normal(ln).astype(np.float32) * np.exp(-tt * 48.0) * 0.25
        return sig + snap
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
    # default paper_slide
    ln = int(0.22 * SR)
    tt = np.arange(ln, dtype=np.float32) / SR
    n = rng.standard_normal(ln).astype(np.float32)
    n[1:] -= 0.55 * n[:-1]
    return n * np.sin(np.pi * tt / 0.22) * 0.22


def load_wav_48k_stereo(path: Path) -> np.ndarray:
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        tmp = tf.name
    try:
        subprocess.run(["ffmpeg", "-y", "-i", str(path), "-ar", str(SR), "-ac", "2", "-f", "wav", tmp],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with wave.open(tmp, "rb") as wf:
            raw = wf.readframes(wf.getnframes())
            arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
            return arr.reshape(-1, 2)
    finally:
        Path(tmp).unlink(missing_ok=True)


def write_wav_16bit(path: Path, stereo: np.ndarray):
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def synthesize_bouncy_funk_bgm(duration_s: float, bpm: float = 122.0) -> np.ndarray:
    """Light, crisp, bouncy knowledge-explainer funk/city-pop groove (Rhodes stabs + slap bass + shaker)
    engineered to lock effortlessly onto fast comma-clause (0.8-2.0s) visual beats!"""
    n = int(round(duration_s * SR))
    out = np.zeros((n, 2), dtype=np.float32)
    beat = 60.0 / bpm
    step16 = beat / 4.0

    # Bright Major-7 / Add9 funk progression (Cmaj9 -> Am7 -> Fmaj7 -> G6)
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

        # 1. Tight light kick (steps 0, 6, 8)
        if step_in_bar in (0, 6, 8):
            ln = min(int(0.11 * SR), n - i0)
            tt = np.arange(ln, dtype=np.float32) / SR
            f_env = 124.0 * np.exp(-tt * 38.0) + 52.0
            ph = 2.0 * np.pi * np.cumsum(f_env) / SR
            sig = np.sin(ph) * np.exp(-tt * 24.0) * 0.28
            out[i0:i0 + ln, 0] += sig
            out[i0:i0 + ln, 1] += sig

        # 2. Crisp finger-snap / rim snare (steps 4, 12)
        if step_in_bar in (4, 12):
            ln = min(int(0.08 * SR), n - i0)
            tt = np.arange(ln, dtype=np.float32) / SR
            rng = np.random.default_rng(2000 + s)
            noise = rng.standard_normal(ln).astype(np.float32)
            noise[1:] -= 0.72 * noise[:-1]
            sig = (noise * np.exp(-tt * 46.0) * 0.14 + np.sin(2 * np.pi * 880 * tt) * np.exp(-tt * 65.0) * 0.08)
            out[i0:i0 + ln, 0] += sig
            out[i0:i0 + ln, 1] += sig

        # 3. Light 16th brushed shaker (every step, subtle swing accent on off-beats)
        ln_sh = min(int(0.032 * SR), n - i0)
        tt_sh = np.arange(ln_sh, dtype=np.float32) / SR
        rng_sh = np.random.default_rng(7000 + s)
        sh = rng_sh.standard_normal(ln_sh).astype(np.float32)
        sh[1:] -= 0.88 * sh[:-1]
        gain_sh = 0.052 if (step_in_bar % 2 == 1) else 0.026
        sh_sig = sh * np.exp(-tt_sh * 95.0) * gain_sh
        pan = 0.60 if (step_in_bar % 2 == 1) else 0.40
        out[i0:i0 + ln_sh, 0] += sh_sig * (1.0 - pan)
        out[i0:i0 + ln_sh, 1] += sh_sig * pan

        # 4. Bouncy syncopated slap bass
        if step_in_bar in bass_pattern:
            ln = min(int(0.15 * SR), n - i0)
            tt = np.arange(ln, dtype=np.float32) / SR
            f0 = midi_hz(bass_root + bass_pattern[step_in_bar])
            sig = (
                np.sin(2 * np.pi * f0 * tt) * 0.65
                + np.sin(4 * np.pi * f0 * tt) * 0.28 * np.exp(-tt * 16.0)
                + np.sin(6 * np.pi * f0 * tt) * 0.12 * np.exp(-tt * 28.0)
            ) * np.exp(-tt * 15.0) * 0.20
            out[i0:i0 + ln, 0] += sig
            out[i0:i0 + ln, 1] += sig

        # 5. Crisp Rhodes / electric-piano chord stabs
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
            out[i0:i0 + ln, 0] += chord_l
            out[i0:i0 + ln, 1] += chord_r

    return np.clip(out, -0.95, 0.95)


def mix_audio(duration_s: float, out_wav: Path, vo_path: Path = None, cues: list = None,
              bpm: float = 128.0, bgm_gain: float = 0.24, duck_ratio: float = 0.38,
              sfx_wav: Path = None, sfx_gain: float = 1.0, style: str = "bouncy_funk",
              breaks: list = None):
    n = int(round(duration_s * SR))
    if style == "bouncy_funk":
        bgm = synthesize_bouncy_funk_bgm(duration_s, bpm=bpm) * bgm_gain
    else:
        bgm = synthesize_upbeat_bgm(duration_s, bpm=bpm) * bgm_gain

    # Optional brief BGM silence-drop stingers right before punchlines (e.g. [{"t0": 12.4, "dur": 0.35}])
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

    mix = np.zeros((n, 2), dtype=np.float32)

    if vo_path and Path(vo_path).exists():
        vo = load_wav_48k_stereo(Path(vo_path))
        vn = min(n, len(vo))
        vo_pad = np.zeros((n, 2), dtype=np.float32)
        vo_pad[:vn] = vo[:vn]
        # Smooth RMS envelope sidechain ducking
        mono_abs = np.mean(np.abs(vo_pad), axis=1)
        win = int(0.09 * SR)
        env = np.convolve(mono_abs, np.ones(win, dtype=np.float32) / win, mode="same")
        duck = np.where(env > 0.015, duck_ratio, 1.0).astype(np.float32)
        duck = np.convolve(duck, np.ones(int(0.06 * SR), dtype=np.float32) / int(0.06 * SR), mode="same")
        mix += vo_pad + bgm * duck[:, None]
    else:
        mix += bgm

    for cue in (cues or []):
        t_s = float(cue["t"])
        kind = cue.get("kind", "chime_tick")
        gain = float(cue.get("gain", 0.55))
        sig = synth_foley_cue(kind) * gain
        i0 = int(round(t_s * SR))
        if 0 <= i0 < n:
            ln = min(len(sig), n - i0)
            mix[i0:i0 + ln, 0] += sig[:ln]
            mix[i0:i0 + ln, 1] += sig[:ln]

    if sfx_wav and Path(sfx_wav).exists():
        sfx = load_wav_48k_stereo(Path(sfx_wav))
        sn = min(n, len(sfx))
        sfx_pad = np.zeros((n, 2), dtype=np.float32)
        sfx_pad[:sn] = sfx[:sn]
        mix += sfx_pad * float(sfx_gain)

    raw_tmp = out_wav.with_suffix(".raw.wav")
    write_wav_16bit(raw_tmp, np.clip(mix, -0.98, 0.98))
    # Broadcast EBU R128 loudness normalization (-14.0 LUFS / -1.2 dBTP)
    subprocess.run([
        "ffmpeg", "-y", "-i", str(raw_tmp),
        "-af", "loudnorm=I=-14.0:TP=-1.2:LRA=8",
        "-ar", str(SR), "-ac", "2", str(out_wav),
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    raw_tmp.unlink(missing_ok=True)
    print(f"AUDIO_MASTER_READY: {out_wav} ({duration_s:.2f}s @ {bpm} BPM)")


def main():
    ap = argparse.ArgumentParser(description="Mix VO + 128 BPM Upbeat BGM + Synced Foley (-14 LUFS).")
    ap.add_argument("--duration", type=float, required=True)
    ap.add_argument("--vo", default=None, help="Optional voiceover WAV/MP3 path")
    ap.add_argument("--cues", default=None, help="Optional JSON list of {t, kind, gain} foley cues")
    ap.add_argument("--sfx-wav", default=None, help="Optional 48kHz stereo WAV rendered by shouzhuo-sfx/scripts/render_sfx.py")
    ap.add_argument("--sfx-gain", type=float, default=1.0, help="Gain multiplier for --sfx-wav (default 1.0)")
    ap.add_argument("--bpm", type=float, default=124.0)
    ap.add_argument("--style", choices=["bouncy_funk", "upbeat_pop"], default="bouncy_funk",
                    help="BGM groove style: bouncy_funk (light crisp tech-explainer funk) or upbeat_pop (marimba synth-pop)")
    ap.add_argument("--breaks-json", default=None, help="Optional JSON list of {t0, dur} brief BGM silence drops before punchlines")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    cues = json.loads(Path(args.cues).read_text()) if args.cues else []
    breaks = json.loads(Path(args.breaks_json).read_text()) if args.breaks_json else []
    mix_audio(
        args.duration,
        Path(args.out),
        Path(args.vo) if args.vo else None,
        cues,
        bpm=args.bpm,
        sfx_wav=Path(args.sfx_wav) if args.sfx_wav else None,
        sfx_gain=args.sfx_gain,
        style=args.style,
        breaks=breaks,
    )


if __name__ == "__main__":
    main()
