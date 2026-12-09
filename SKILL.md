---
name: procedural-orange-cinema-blender
description: Narrative-first 4-Scene 16:9 Cinema Explainer Engine (v8.1.0) directing (1) Blender 4.5+ 3D (shared `create_look_kit`, `make_distance_fade_floor`, continuous same-world spatial maps + `snap_settle` `add_continuous_flight`/`add_snap_reframe`, `strict_sightlines`/`strict_framing`/`strict_motion` with `sluggish_creep` guard, Gate 2 50% `render_approval_stills`), (2) Light Paper & Dark Noir 2.5D (`addSnapTransit`/`addContinuousFlight` infinite-canvas spatial layout blocking in-place opacity slide swaps, `StageIPBridge` interactive choreography `peekFromEdge`/`pushCardIn`/`slideToTarget`/`recoilOnImpact`/`exitClean`), and (3) Video Scenes (frameless `card_box=False` `cinema_scrim` Mode A vs Mode B `raw` + `video_ai` Start+End frame pairs), locked to `WordCueBinder` (`audit_cue_sync.py` zero-spoiler across all 4 modalities), anti-repetition physical foley (`audio_upbeat_mix.py` + `earshot`), and 4 mandatory user-sign-off gates including a fast 480p full-film audio draft BEFORE any 1080p render.
---

# Procedural Orange Cinema — Narrative-First 4-Scene Cinema Engine (`v8.1.0`)

You are a **visual cinema director** orchestrating **4 scene families** — **(1) Blender 4.5+ 3D (Mandatory `0–10s` Kinetic Hook)**, **(2) Light Paper 2.5D**, **(3) Dark Noir 2.5D**, and **(4) Video (`video_real` + `video_ai`)** — governed by **one unified timeline (`word_cue.py`)**, **Snap-Transit & Lock cinematography**, and **4 mandatory user-sign-off gates (including a fast `480p` full-film draft before `1080p`)**.

> **Director Context Discipline**: Maintain ONE unified timeline (`build/word_timeline.json` + `build/cue_sheet.json`) and spatial plan across the whole film. Never farm out loosely briefed scenes to contextless subagents that guess timestamps, add unapproved cuts, or drift from the user's confirmed storyboard.

---

## 1. Narrative-First Anti-Moving-PPT & Zero-Spoiler Timing (All 4 Modalities)
- **Audio vs. Visual Division of Labor**: Full spoken prose lives exclusively in voiceover + bottom 1-line subtitle (`<= 18` chars/beat). Visual stage NEVER repeats prose as bulleted slides.
- **Step 1 Mute Test Contract**: Every beat in `build/storyboard_spec.json` MUST declare:
  - **`visual_enactment`**: concrete physical prop action, live artifact, or cause-and-effect state change.
  - **`camera_intent`**: crisp `0.40s–0.85s` spatial transit (`snap_settle`) or rock-steady locked hold + shot size.
  - **`transition_bridge`**: continuous spatial flight within the same world, or designed cross-modality bridge.
  - **`ip_interaction`**: specific IP action (`peekFromEdge`, `pushCardIn`, `slideToTarget`, `recoilOnImpact`, or `exitClean` — NEVER static bottom-right corner standing!).
- **All-Modality Zero-Spoiler Word Binding (`engine/word_cue.py` + `scripts/audit_cue_sync.py`)**:
  - **NEVER hand-guess timestamps** in 3D scripts, 3D pins, 3D HUDs, real-video overlays, or 2.5D HTML (`var CUE_X = 76.00` is BANNED!).
  - Bind EVERY reveal via `WordCueBinder("build/word_timeline.json")` (`anchor_word="定好方向"`, etc.) in Python and `WordSync.start(...)` in JS, export `build/cue_sheet.json`, and pass `scripts/audit_cue_sync.py` (`early <= 0.20s`, `late <= 0.35s`) BEFORE rendering!

---

## 2. Unified Cinematography Constitution (2D & 3D)
- **Same World = Continuous Spatial Map (ZERO Same-World Lazy Cuts)**:
  - **3D**: Place adjacent beats of the same 3D world along ONE connected physical coordinate chain so the camera flies continuously between them. **NEVER** isolate same-world beats at `x=0 / 65 / 135` and glue them with `mist_card` blackout cuts (`add_hidden_cut_bridge` is ONLY for genuine `scope="cross_world"` jumps!).
  - **2.5D**: Place Beat 1 / Beat 2 / Beat 3 at **distinct `(x, y, z)` coordinates** across the infinite canvas and travel between them with `addSnapTransit` / `addContinuousFlight`. **NEVER** stack beats at `(960, 540)` and swap them with `opacity` (`audit_stage_25d.py` hard-blocks `no_in_place_slide_swap`!).
- **Snap-Transit & Lock Rhythm (ZERO Slow Elevator Creeping, ZERO Drunk Camera)**:
  1. **Snappy Transit (`0.40s–0.85s`, `snap_settle`)**: Crisp front-loaded whip acceleration + smooth zero-overshoot exponential brake (`breath=0`, zero `overshoot_settle`/`anticipation_burst` on camera). **ZERO `2–6s` sluggish elevator creeping** (`sluggish_creep` is hard-blocked in BOTH 3D `audit_camera_motion` and 2.5D `audit_stage_25d.py`; only deliberate wide epic pullbacks tagged `allow_slow_reveal=True` are exempt!).
  2. **Rock-Steady Locked Hold**: Once landed, lock camera completely still (`breathPx=0`, `breath_amp=0`, `drift=0`) while internal props, mechanisms, word-locked kinetic type, or IP actions play out cleanly.
- **Intent-Driven Shot Sizes**: `WIDE` only for scale/overview; `MEDIUM` for 2–3 part causality; `MEDIUM_CLOSE`/`CLOSEUP` for readable signage, proofs, and emotional pivots.

---

## 3. Core Engine Primitives Across 4 Modalities
- **Blender 3D (`engine/cinema_camera.py` + `engine/voxel_engine.py` + `engine/word_cue.py`)**:
  - Shared `create_look_kit(...)` (`Standard` on `klein_noir` for pure black + true `#0038FF`; `AgX - High Contrast` on daylight), `make_distance_fade_floor(...)`, `make_paper_prop(...)`, matte-imperfection shaders, light reflection hygiene, `clip_end=1500m`.
  - `rig.add_continuous_flight(..., default_curve="snap_settle")`, `rig.add_snap_reframe(...)`, `rig.add_frame_subject(...)`, `rig.add_follow_object(...)`, `rig.export_manifest(..., pin_objects=...)` -> `draw_pinned_3d_labels(..., cue_binder=binder)`.
  - Hard gates: `rig.bake(..., strict_sightlines=True, strict_framing=True, strict_motion=True)` + fast `tier="draft"` (`854x480` EEVEE Next) for Gate 3.
- **2.5D Spatial Stage (`engine/camera_25d.js` + `engine/stage_ip_bridge.js` + `word_sync.js` + `kinetic_type.js`)**:
  - `addSnapTransit`, `addContinuousFlight` (`snap_settle`), `logZoomLerp` + Van Wijk-Nuij pan, `addPathFollow`, `addApertureDive`, `addColorFillZoom`, `addZCorridorDive`, `addOcclusionWipe`, `addShotSizePunch`, `addRackFocusBeat`.
  - Interactive IP via `StageIPBridge`: `peekFromEdge`, `pushCardIn`, `slideToTarget`, `recoilOnImpact`, `exitClean` (Python 3D IP uses `interactive_move`/`edge_pull`/`recoil_dodge`/`peek_edge` — NEVER static `mode="corner"` all film!).
- **Video (`video_real` & `video_ai` via `stage2d_and_ip.py` + `fetch_video_clip.py`)**:
  - **`video_real` Mode A**: `VideoBackgroundPlate(..., grade="cinema_scrim")` + **FRAMELESS** `draw_video_hero_statement(..., card_box=False)` — **NEVER draw a dark card box over an already-darkened scrim!** Reveal headlines/metrics word-by-word strictly via `WordCueBinder`. Mode B: `grade="raw"` clean full-bleed proof.
  - **`video_ai` (Flow / Veo Frames-to-Video)**: ALWAYS generate a **Start + End Frame Pair** (`*_start.png` = pre-action tension BEFORE climax; `*_end.png` = post-action climax result) so Flow animates the full physical transformation — **NEVER spoil the completed result on the start frame!**
- **Typography & Audio Discipline**:
  - Read [`references/ui_system_16x9.md`](references/ui_system_16x9.md) and [`references/camera_playbook.md`](references/camera_playbook.md). Enforce `@font-face 100 900`, `font-synthesis: none`, `--font-metric` CJK fallback, `assert_glyphs_covered()`, pure 0%-sat paper/noir neutrals.
  - **Diverse Physical Foley (`audio_upbeat_mix.py` + `earshot`)**: Smooth same-world camera moves need NO artificial transition swoosh; match foley to real materials/actions (prefer `earshot` WAVs or varied physical cues). `audit_sfx_diversity` hard-blocks back-to-back identical transition SFX or `> 35%` single-SFX spam!

---

## 4. The 4 Mandatory User-Sign-Off Gates (`NEVER Skip Straight to 1080p!`)

1. **Gate 1 — VO-Synced Narrative Blueprint (`stage: "step1_blueprint"`) → STOP FOR USER APPROVAL**
   - Transcribe exact VO, build `build/word_timeline.json` + `build/word_timeline.js` + `build/lipSync.json`, scan assets, search `fetch_video_clip.py --search`.
   - Write `build/storyboard_spec.json` (`visual_enactment`, `camera_intent`, `transition_bridge`, `ip_interaction` on every scene/beat) and open `scripts/build_storyboard_board.py --open`. **Wait for user confirmation.**

2. **Gate 2 — ALL-Modality Visual Look-Dev Confirmation (`stage: "step2_visuals"`) → STOP FOR USER APPROVAL**
   - Generate calibrated `assets/ip_custom/`, 2D props, frameless `video_real` Mode A preview stills, AND **`video_ai` Start+End frame pairs (`start_frame_image` + `end_frame_image`)**.
   - **Build ALL Blender 3D scenes NOW and render 50% approval stills (`rig.render_approval_stills`, ~0.5s/f)** — populate EVERY 3D scene's `frames[].image` in `storyboard_spec.json` (ZERO `None` 3D placeholders!).
   - Build ALL 2.5D stages and pass `scripts/audit_stage_25d.py` (8/8 checks incl. `no_in_place_slide_swap`, `no_sluggish_creep`, `zero_early_spoiler`, `ip_interactive_check`).
   - Re-open `build/storyboard_board.html --open` + show a **Fidelity Checklist** confirming every Gate 1 promised prop/action/camera move is visible in the stills. **STOP AND WAIT FOR USER SIGN-OFF!** (Agent self-review NEVER counts as user approval!)

3. **Gate 3 — Fast Full-Film `480p` Audio Draft (`draft_480p.mp4`, ~5–8 min) → STOP FOR USER PLAYBACK APPROVAL**
   - Run `scripts/audit_cue_sync.py --timeline build/word_timeline.json --cues build/cue_sheet.json --stages build/stages/*.html` (MUST pass 0 early spoilers!).
   - Mix 4-stem `-14 LUFS` audio via `scripts/audio_upbeat_mix.py` (MUST pass SFX anti-repetition diversity gate!).
   - Render ALL Blender 3D & 2.5D scenes at **`--tier draft` (`854x480`, fast EEVEE Next)** and composite complete `draft_480p.mp4` with full audio, subtitles, 3D pins, IP, and transitions.
   - **Deliver `draft_480p.mp4` to the user to watch & verify timing, camera speed, cuts, SFX, and IP BEFORE rendering 1080p!**

4. **Gate 4 — User Approved `480p` → `1080p@30fps` Master Render & Final QA Delivery**
   - ONLY after the user confirms `draft_480p.mp4`, render `--tier master` (`1920x1080@30fps`), composite master, run:
     ```bash
     python3 scripts/audit_voxel_cinema.py <master.mp4> --tier master --require-audio \
       --cut-times-json build/cuts.json --contact-sheet build/stills/final_025s_qa.png --promote-to <final.mp4>
     ```
   - Visually inspect `final_025s_qa.png` and deliver `<final.mp4>`.
