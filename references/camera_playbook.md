# Unified Cinematography & Camera Playbook (`v8.1.0`)

Single Source of Truth: [`../engine/cinema_camera.py`](../engine/cinema_camera.py) · [`../engine/voxel_engine.py`](../engine/voxel_engine.py) · [`../engine/camera_25d.js`](../engine/camera_25d.js) · [`../engine/word_cue.py`](../engine/word_cue.py) · [`../engine/word_sync.js`](../engine/word_sync.js) · [`../scripts/audit_stage_25d.py`](../scripts/audit_stage_25d.py) · [`../scripts/audit_cue_sync.py`](../scripts/audit_cue_sync.py) · [`../scripts/audit_voxel_cinema.py`](../scripts/audit_voxel_cinema.py).

---

## 0. Unified Cinematography Constitution (2D & 3D)

> **Director Principle**: The camera is NEVER moved just to keep pixels wiggling, and NEVER crept along like a 4-second sightseeing elevator. Every move has crisp physical authority, connects real space without lazy same-world cuts, and lands cleanly on the spoken beat.

1. **Same World = Continuous Physical Space (ZERO Same-World Lazy Cuts)**:
   - **Blender 3D**: Arrange adjacent beats of the same 3D set along ONE connected coordinate chain so the camera flies directly between them (dolly, whip-pan, crane-up, dive-down, pass-through). **NEVER** isolate same-world beats on disconnected islands (`x=0 / 65 / 135`) glued with `mist_card` blackout cuts! `add_hidden_cut_bridge(..., scope="cross_world")` is reserved strictly for genuine cross-world / cross-era jumps.
   - **2.5D Infinite Canvas**: Place Beat 1 / Beat 2 / Beat 3 at **distinct `(x, y, z)` coordinates** across the canvas (`dist >= 300px` or `|dz| >= 180`) and travel between them with `addSnapTransit` / `addContinuousFlight`. **NEVER** stack beats on top of each other at `(960, 540)` and swap them via `opacity` (`audit_stage_25d.py` hard-blocks `no_in_place_slide_swap`!).
2. **Snap-Transit & Lock Rhythm (ZERO Slow Elevator Creeping, ZERO Drunk Camera)**:
   - **Crisp Snap-Transit (`0.40s–0.85s`, `snap_settle`)**: Use front-loaded whip acceleration + smooth zero-overshoot exponential brake (`peak/mean ~ 2.8x`, zero frame-1 pop, zero rebound). **ZERO `2–6s` sluggish elevator creeping** (`sluggish_creep` is hard-blocked in BOTH 3D `audit_camera_motion` and 2.5D `audit_stage_25d.py`; exempt only when tracking a moving prop via `follow_object` or explicitly tagged `allow_slow_reveal=True` for a wide epic monument pullback).
   - **Rock-Steady Locked Hold**: Set `breathPx = 0` in 2.5D and `breath_amp = 0`, `drift = 0` in 3D whenever internal props, mechanisms, diagrams, or IP actions play out cleanly. **STRICTLY BANNED on camera**: `anticipation_burst` pullback, `overshoot_settle` bounce, forced lateral bows, and unmotivated roll wobble.
3. **Shot-Size Semantic Grammar (Intent-Driven)**:
   - **`WIDE`**: Scale, architectural overview, topology, full-structure reveals — never waste on a single readable plaque.
   - **`MEDIUM`**: 2–3 part causal interaction.
   - **`MEDIUM_CLOSE` / `CLOSEUP`**: Readable signage/plaques (frame the plaque itself, NOT the whole room), detail proofs, emotional pivots, portal anchors.
4. **Mandatory `0–10s` Kinetic 3D Hook**: `SCENE 01` (`is_hook: true`) opens in Blender 3D already in crisp motivated motion at `t = 0.0s`, with word-locked reveals (`WordCueBinder`).

---

## 1. Monotonic Speed-Graph Curves (`SPEED_CURVES`)

| Curve Name | Motion Feel | When a Director Uses It |
| :--- | :--- | :--- |
| **`snap_settle` (Default)** | Smooth whip launch -> ~2.8x peak -> silky zero-rebound lock | **Primary 0.40s–0.85s transit curve** in BOTH 3D (`add_continuous_flight`, `add_snap_reframe`) and 2.5D (`addSnapTransit`, `addContinuousFlight`) |
| **`snappy_station_whip`** | Fast one-take bridge transfer | High-energy whip across distant spatial stations |
| **`ease_in_out_quint`** | High-inertia quintic S-curve | Major crane reveals, focus racks, wide monument pullbacks |
| **`comma_push`** | Crisp entry -> long-tail settle | Punctuated word landings into a steady hold |
| **`fast_in_slow_out`** | Rapid exit -> feathered deceleration | Emerging from a bridge/portal into a reveal |
| **`slow_in_fast_out`** | Deliberate gather -> decisive push | Driving straight into a portal, plaque, or climax |
| **`weighted_steadicam`** | Even physical tracking momentum | Following a moving object (`add_follow_object`, `addPathFollow`) |

---

## 2. Blender 3D PCHIP One-Take, Look Kit & Fast 480p Draft Pipeline

### A. Shared Look Kit & Physical Grounding (`voxel_engine.py`)
- Initialize ONE shared `create_look_kit(...)` across all 3D acts: **`Standard` view transform** on `klein_noir` (pure black + true `#0038FF`), **`AgX - High Contrast`** on Orange palettes.
- Ground sets with `make_distance_fade_floor(...)` (pure shader fade — zero B&W checkerboards, zero hard slab edges), matte-imperfection shaders, lights hidden from camera/glossy rays, `make_paper_prop(...)`, `clip_end = 1500m`.
- Fast EEVEE Next default (`--engine eevee`, `motion_blur_position="START"`, zero slow volumetric clouds). **Gate 3 MUST render `--tier draft` (`854x480`) first** so the user previews full timing/motion/audio in 5–8 minutes BEFORE committing to 1080p!

### B. Word-Locked PCHIP Flights & Crisp Snap Reframes (`cinema_camera.py` + `word_cue.py`)
- **Zero-Spoiler Binding**: Resolve EVERY 3D prop reveal, camera arrival, 3D pin, and HUD overlay via `WordCueBinder("build/word_timeline.json")` and export `build/cue_sheet.json` for `scripts/audit_cue_sync.py`.
- `rig.add_continuous_flight(waypoints, default_curve="snap_settle")` — 6-channel Fritsch-Carlson PCHIP flight with crisp `snap_settle` travel legs and exact zero-slope `hold_until` locks.
- `rig.add_snap_reframe(t0, t1, subject=..., shot_size="MEDIUM_CLOSE", hold_until=...)` — 1-line `0.45s–0.80s` snappy reframe + locked hold.
- `rig.add_frame_subject(...)` & `rig.add_follow_object(...)` — exact world-space bounding-box framing lifted above the bottom subtitle band (`subtitle_safe_v = 0.18`).
- `rig.export_manifest(out_json, pin_objects=...)` -> `stage2d_and_ip.draw_pinned_3d_labels(..., cue_binder=binder)` for razor-sharp 1080p word-locked labels free of 3D motion blur.

### C. Gate 2 50% User Approval Stills + Gate 3 480p Draft
- Run `rig.bake(fps=30, total_frames=..., strict_sightlines=True, strict_framing=True, strict_motion=True)` (enforces 0 teleports, 0 reversals, 0 unmotivated rolls, 0 `sluggish_creep`, 0 `same_world_blackout_cut`).
- At **Gate 2**, render `rig.render_approval_stills(..., scale_pct=50)` and embed those real 3D preview stills directly into `storyboard_spec.json` for **user sign-off** (NEVER leave 3D storyboard frames blank, NEVER self-approve!).

---

## 3. 2.5D Infinite-Canvas Spatial Primitives & Pre-Render Gate (`camera_25d.js` + `audit_stage_25d.py`)

- **Infinite-Canvas Travel (Not Stacked Slides!)**: Lay out beats across distinct `(x, y, z)` coordinates and link them via:
  - `addSnapTransit(t0, t1, { x, y, z, zoom, focusZ }, { holdUntil })` — crisp `0.40s–0.85s` spatial jump + rock-steady hold.
  - `addContinuousFlight(waypoints, { defaultCurve: 'snap_settle' })` — PCHIP + log-zoom multi-station route.
  - `addPathFollow`, `addApertureDive`, `addColorFillZoom`, `addZCorridorDive`, `addOcclusionWipe`, `addShotSizePunch`, `addRackFocusBeat`.
- **Mandatory Pre-Render Gate**: Pass `scripts/audit_stage_25d.py` (8/8 checks: `anti_conveyor_pan`, `no_drunk_camera`, `no_in_place_slide_swap`, `no_sluggish_creep`, `ip_free_no_dead_screen`, `zero_early_spoiler` incl. zero hardcoded `CUE_*`, `font_and_framing_hygiene`, `ip_interactive_check`, plus `storyboard_contract_match`).

---

## 4. Video Camera Discipline, Cross-Scene Bridges & Anti-Repetition Audio Lock

- **`video_real`**: NEVER add fake `1.00->1.08` zoom drift. Mode A uses `grade="cinema_scrim"` + **FRAMELESS** `draw_video_hero_statement(..., card_box=False)` timed via `WordCueBinder`; Mode B uses `grade="raw"` pure proof.
- **`video_ai` (Flow / Veo Frames-to-Video)**: Pair **`*_start.png` (pre-action tension BEFORE climax)** + **`*_end.png` (post-action climax result)** with ONE clear monotonic camera move so the video model animates the full physical transformation cleanly.
- **Cross-Scene Transitions & Anti-Repetition Foley**:
  - Smooth same-world camera travel needs NO artificial transition swoosh — match foley to real on-screen physical actions (prefer `earshot` real WAVs or varied material foley: `paper_flip`, `sub_drop`, `air_whoosh_soft`, `mechanical_click`, `stamp_thud`, `lock_snap`, `laser_slice`, `stone_rumble`, `bean_scatter`).
  - `scripts/audio_upbeat_mix.py` enforces **SFX Diversity Gate** (0 back-to-back identical transition SFX, `<= 35%` share per transition SFX kind) + 4-stem `-14.0 LUFS / <= -1.0 dBTP` mastering.
  - Final Gate 4 audit: `scripts/audit_voxel_cinema.py --cut-times-json build/cuts.json --contact-sheet build/stills/final_025s_qa.png`.
