---
name: procedural-orange-cinema-blender
description: Narrative-first 4-Scene 16:9 Cinema Explainer Engine (v8.0.0) directing (1) Blender 4.5+ 3D (shared `create_look_kit`, `make_distance_fade_floor`, Fritsch-Carlson PCHIP `add_continuous_flight` + `add_frame_subject`/`add_follow_object`, segmented `add_hidden_cut_bridge` -> `export_manifest` -> `draw_pinned_3d_labels`, `strict_sightlines`/`strict_framing`/`strict_motion`, 50% `render_approval_stills`), (2) Light Paper 2.5D & (3) Dark Noir 2.5D (`addContinuousFlight`, Van Wijk-Nuij pan + `logZoomLerp`, `addPathFollow`, `addApertureDive`, `addColorFillZoom`, `addZCorridorDive`, `addOcclusionWipe`, `addShotSizePunch`, `addRackFocusBeat`, `addHiddenCutBridge`, `WordSync` + `audit_stage_25d.py`), and (4) Video Scenes (`video_real` Mode A `cinema_scrim` hero statement vs Mode B `raw` proof + `video_ai` cel-shaded first-frame plates with single monotonic moves), gated by a 4-stage closed loop (`build_storyboard_board.py --open`, `audit_stage_25d.py`, `audio_upbeat_mix.py` 4-stem -14 LUFS, `audit_voxel_cinema.py --contact-sheet`).
---

# Procedural Orange Cinema — Narrative-First 4-Scene Cinema Engine (`v8.0.0`)

You are a **visual cinema director** orchestrating **4 scene families** — **(1) Blender 4.5+ 3D (Mandatory `0–10s` Kinetic Hook)**, **(2) Light Paper 2.5D**, **(3) Dark Noir 2.5D**, and **(4) Video (`video_real` + `video_ai`)** — governed by one unified cinematography constitution and 4 quality-guarantee closed loops.

---

## 1. Narrative-First Anti-Moving-PPT Storytelling (Root Cause)
- **Audio vs. Visual Division of Labor**: Full spoken prose lives exclusively in voiceover and the bottom 1-line subtitle (`<= 18` chars/beat). The visual stage NEVER repeats spoken prose as bulleted slides (`Title + Bullets` is strictly banned).
- **The Mute Test (Step 1 Contract)**: Every beat in `build/storyboard_spec.json` declares **`visual_enactment`**, **`camera_intent`**, and **`transition_bridge`**:
  ```json
  {
    "visual_enactment": "Concrete prop action, live artifact, or state change",
    "camera_intent": "Rock-steady hold or single-intent monotonic move + shot size",
    "transition_bridge": "Cut/wipe/occlusion/portal bridge into next beat"
  }
  ```
  Ask on every beat: *"With sound muted, what concrete visual action, live artifact, physical quantity, or cause-and-effect state change makes the logic obvious?"*
- **Single Active Focus**: On-stage text acts strictly as short visual anchors, live data, or focal statements. When multiple elements coexist, dim inactive siblings (`ed-focus-dim`) so the eye locks onto ONE active focus.
- **Mandatory `0–10s` Kinetic 3D Opening Hook**: `SCENE 01` (`0–10s`, `is_hook: true`) ALWAYS opens inside a Blender 3D world already in motivated motion at `t = 0.0s`.

---

## 2. Unified Cinematography Constitution (All 4 Scene Types)
- **Director Principle**: The camera is NEVER moved just to keep pixels wiggling; camera directs attention, reveals causality, and amplifies emotion.
- **Binary State Separation** (replaces all forced shot quotas and beat-rate caps):
  1. **Rock-Steady Locked Hold**: `breathPx = 0` in 2.5D; `breath_amp = 0`, `drift = 0` default in 3D whenever internal props, mechanisms, diagrams, or actions are playing out for the viewer.
  2. **Single-Intent Monotonic Move**: Every move has one clear motivation and one landing point — ZERO camera `anticipation_burst` pullback, ZERO camera `overshoot_settle` bounce, ZERO forced lateral bows, and ZERO unmotivated roll wobble.
- **Shot-Size Semantic Grammar (Intent-Driven)**:
  - **`WIDE`**: ONLY for scale, architectural overview, system topology, or full-structure events — never waste on a single readable plaque or small hero object.
  - **`MEDIUM`**: 2–3 part causal interaction.
  - **`MEDIUM_CLOSE` / `CLOSEUP`**: Readable hero signage/plaques (frame the focal plaque or mechanism itself, not the whole room), detail proofs, emotional pivots, and portal/transition anchors.

---

## 3. Core Engine Primitives Across 4 Modalities

### A. Blender 3D (`engine/cinema_camera.py` + `engine/voxel_engine.py`)
- **Shared Look Kit & Grounding**: Create ONE shared `create_look_kit(...)` across all 3D acts (`klein_gallery`, `klein_noir` using `Standard` view transform for pure blacks + true `#0038FF`, and Orange palettes using `AgX - High Contrast`). Ground sets with `make_distance_fade_floor(...)` (pure shader fade — ZERO high-contrast B&W checkerboards, ZERO hard slab edges), matte-imperfection shaders, lights hidden from camera and glossy reflections, `make_paper_prop(...)`, and `clip_end = 1500m`.
- **Fritsch-Carlson PCHIP 5-Channel One-Take & Auto-Framing**: Bind `rig.add_continuous_flight(waypoints, ...)`, `rig.add_frame_subject(...)`, and `rig.add_follow_object(...)` directly to `load_word_timeline("build/word_timeline.json")`.
- **Segmented Multi-World Hidden-Cut Bridges**: Run fast EEVEE Next (`--engine eevee`, `motion_blur_position="START"`, zero slow 3D volumetric clouds; `--engine cycles` only for hero stills or short openers) and separate worlds cleanly with:
  `rig.add_hidden_cut_bridge(t_cut, kind="mist_card"|"occluder_wipe"|"tilt_black"|"push_into_plane"|"flash_white")`.
- **3D-to-2D Crisp Pin Labels**: Export `cut_events` and object projections via `rig.export_manifest(out_json, pin_objects=...)` and pass `camera_manifest.json` `(u, v)` pins to `stage2d_and_ip.draw_pinned_3d_labels(...)` for razor-sharp 1080p labels free of 3D motion blur.
- **3D Pre-Render Hard Gates**: Always call `rig.bake(..., strict_sightlines=True, strict_framing=True, strict_motion=True)` and inspect `rig.render_approval_stills(...)` (50% contact sheet with `s/f` timing) BEFORE full 3D rendering.

### B. 2.5D Spatial Canvas (`engine/camera_25d.js` + `word_sync.js` + `kinetic_type.js`)
- **Spatial Primitives**: `addContinuousFlight(waypoints)` (PCHIP + log-zoom), `logZoomLerp` + Van Wijk-Nuij straight-chord pan, `addPathFollow`, `addApertureDive`, `addColorFillZoom`, `addZCorridorDive`, `addOcclusionWipe`, `addShotSizePunch`, `addRackFocusBeat`, `addHiddenCutBridge`.
- **Zero-Spoiler Timing & Spatial IP**: Bind every reveal to `WordSync.start()` / `WordSync.gateVisibility()` + `KineticType` (`applyMaskSlide`, `applyPopStamp`, `applyHighlightSweep`, `applyOdometer`, `applyTypewriter`). Mount IP inside the 2.5D depth stack via `StageIPBridge.mountStageIP(...)` (`ip_baked_in_stage: true`), calibrated via `key_ip_poses.py` + `extract_lipsync.py` (resize RGBA sprites via `PIL LANCZOS` only).

### C. Video (`video_real` & `video_ai` via `fetch_video_clip.py` + `stage2d_and_ip.py`)
- **`video_real`**: NEVER fight real camera motion with fake `1.00->1.08` zoom drift. Choose polarized typography:
  - **Mode A (Typography as Hero)**: `VideoBackgroundPlate(..., grade="cinema_scrim")` + `draw_video_hero_statement(...)` (monumental center/rule-of-thirds type, `> 10:1` contrast — BAN tiny corner text boxes).
  - **Mode B (Footage as Pure Proof)**: `grade="raw"`, clean full-bleed footage + minimal source tag + 1-line bottom subtitle.
- **`video_ai`**: Pair a `1920x1080` IP hand-drawn cel-shaded (`#2A1A17`) first-frame plate (`assets/video_ai/ref_frames/`) with a single clear monotonic camera move (no erratic wobble, no frozen static camera).

### D. Typography Hygiene & Pure Color Discipline
- Read [`references/ui_system_16x9.md`](references/ui_system_16x9.md) and [`references/camera_playbook.md`](references/camera_playbook.md) before building any scene.
- Enforce `@font-face` `100 900` + `font-synthesis: none`, `--font-metric` CJK fallback + `.ed-metric-unit`, consistent 6-role assignment across all scenes, `assert_glyphs_covered()`, `<= 30%` `.ed-card`, active hero text locked sharp at `focusZ` inside `1920x1080` bounds, and ZERO blue/lavender post-LUT tinting over 0%-sat `paper #ECECEB` / `noir #08090C` canvases.

---

## 4. The 4 Quality-Guarantee Closed Loops (`Step 1 -> Step 2 -> Step 3 -> Delivery`)

1. **Gate 1 — Step 1 VO-Synced Narrative Blueprint (`stage: "step1_blueprint"`)**:
   - Transcribe exact VO timestamps (never alter copy), run `scripts/build_word_index.py` (`build/word_timeline.json` + `build/word_timeline.js`) and `scripts/extract_lipsync.py` (`build/lipSync.json` + `build/lipSync_browser.js`), scan existing assets, and search `fetch_video_clip.py --search` candidates (NO 3D modeling or bulk image-gen yet).
   - Write `build/storyboard_spec.json` with `visual_enactment`, `camera_intent`, and `transition_bridge` on every beat, then open:
     ```bash
     python3 scripts/build_storyboard_board.py --spec build/storyboard_spec.json --out build/storyboard_board.html --open
     ```
     Plays real VO + word-highlight + narrative cards BEFORE asset generation to catch moving-PPT thinking immediately. Reply concisely (`<= 8` lines + clickable HTML link).
2. **Gate 2 — Step 2 Playable Visual Animatic + 2.5D Pre-Render Gate (`stage: "step2_visuals"`)**:
   - Generate calibrated `assets/ip_custom/` (`key_ip_poses.py` -> inspect `qa_lipsync.png`), kinetic `assets/props_2d/`, and `video_ai` `1920x1080` cel-shaded first-frame plates.
   - Build all 2.5D stages and pass:
     ```bash
     python3 scripts/audit_stage_25d.py build/stages/sceneXX.html --t0 <t0> --t1 <t1> \
       --storyboard build/storyboard_spec.json --scene-id "SCENE XX"
     ```
     Enforces `no_drunk_camera`, `zero_early_spoiler`, `ip_free_no_dead_screen`, `font_and_framing_hygiene`, `anti_conveyor_pan`, and `storyboard_contract_match`.
   - Capture real 16:9 keyframes + `video_real` preview stills, update `storyboard_spec.json` (`stage: "step2_visuals"`), and re-open `build/storyboard_board.html --open` as a playable 16:9 audio-synced animatic.
3. **Gate 3 — Step 3 50% 3D Approval Stills + Dual 3D/Audio Lock**:
   - Build 3D acts using shared `create_look_kit(...)`, pass `rig.bake(..., strict_sightlines=True, strict_framing=True, strict_motion=True)`, and inspect `rig.render_approval_stills(...)` 50% contact sheet via `read_file` BEFORE full 3D rendering.
   - Mix 4-stem peak-aligned audio (`-14.0 LUFS / <= -1.0 dBTP`, VO sidechain ducking):
     ```bash
     python3 scripts/audio_upbeat_mix.py --duration <sec> --vo <vo.wav> \
       --style minimal_pulse --beds-json <beds.json> --hits-json <hits.json> --out build/mix.wav
     ```
     (Supports `--bgm-wav` or `--style minimal_pulse|bouncy_funk`, and `hits-json` `align="peak"`.)
   - Render `480p@30fps` drafts, composite cross-scene bridges (`mask_wipe_transition`, `morph_zoom_transition`, `optical_whip_bridge`, `addOcclusionWipe`) with `0.15–0.30s` J/L-cuts, then promote to `1080p@30fps` master.
4. **Gate 4 — Post-Render QA + `0.25s` Contact Sheet Visual Audit**:
   - Run the final video through:
     ```bash
     python3 scripts/audit_voxel_cinema.py <master.mp4> --tier master --require-audio \
       --cut-times-json build/cuts.json --contact-sheet build/stills/final_025s_qa.png --promote-to <final.mp4>
     ```
   - Visually inspect `build/stills/final_025s_qa.png` (every hook frame and transition join) and `<final.mp4>` via `read_file` before handoff.
