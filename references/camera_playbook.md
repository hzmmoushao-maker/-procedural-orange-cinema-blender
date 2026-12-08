# Unified Cinematography & Camera Playbook (`v8.0.0`)

Single Source of Truth: [`../engine/cinema_camera.py`](../engine/cinema_camera.py) · [`../engine/voxel_engine.py`](../engine/voxel_engine.py) · [`../engine/camera_25d.js`](../engine/camera_25d.js) · [`../engine/word_sync.js`](../engine/word_sync.js) · [`../scripts/audit_stage_25d.py`](../scripts/audit_stage_25d.py) · [`../scripts/audit_voxel_cinema.py`](../scripts/audit_voxel_cinema.py).

---

## 0. Unified Cinematography Constitution (All 4 Scene Types)

> **Director Principle**: The camera is NEVER moved just to keep pixels wiggling. Every camera action directs attention, reveals causality, or amplifies emotion.

1. **Binary State Separation** (replaces all forced shot quotas and beat-rate caps):
   - **Rock-Steady Locked Hold**: Set `breathPx = 0` in 2.5D and `breath_amp = 0`, `drift = 0` (default) in 3D whenever internal props, mechanisms, diagrams, or host actions are playing out for the viewer. Never shake or drift the camera over an active stage.
   - **Single-Intent Monotonic Move**: Every move has one clear motivation and one clean landing point. **STRICTLY BANNED on camera**: `anticipation_burst` pullback, `overshoot_settle` bounce, forced lateral bows, and unmotivated roll wobble.
2. **Shot-Size Semantic Grammar (Intent-Driven)**:
   - **`WIDE`**: Reserved ONLY for scale, architectural overview, system topology, or full-structure events — never waste on a single readable plaque or small hero object.
   - **`MEDIUM`**: 2–3 part causal interaction.
   - **`MEDIUM_CLOSE` / `CLOSEUP`**: Readable hero signage/plaques (frame the focal plaque or mechanism itself, NOT the whole room), detail proofs, emotional pivots, and portal/transition anchors.
3. **Mandatory `0–10s` Kinetic 3D Hook**: `SCENE 01` (`is_hook: true`) opens inside a Blender 3D world already in motivated motion at `t = 0.0s`.

---

## 1. Monotonic Speed-Graph Curves (`SPEED_CURVES`)

Choose curves strictly by narrative intent — smooth monotonic deceleration/acceleration with zero camera bounce or overshoot:

| Curve Name | Motion Feel | When a Director Uses It |
| :--- | :--- | :--- |
| **`ease_in_out_cinema`** | Smooth accelerate -> gentle settle | Hero arrivals, crane reveals, and focus racks |
| **`comma_push`** | Crisp entry -> long-tail settle | Punctuated word landings into a steady hold |
| **`fast_in_slow_out`** | Rapid exit -> feathered deceleration | Emerging from a bridge/portal into a reveal |
| **`slow_in_fast_out`** | Deliberate gather -> decisive push | Driving straight into a portal, plaque, or climax |
| **`snappy_station_whip`** | Fast one-take bridge transfer | Crisp travel between distant spatial stations |
| **`weighted_steadicam`** | Even, physical tracking momentum | Continuous parallax glides past architectural layers |

---

## 2. Blender 3D PCHIP One-Take, Look Kit & Hidden-Cut Bridges

### A. Shared Look Kit & Physical World Grounding (`voxel_engine.py`)
- **One Shared Look Kit Across All 3D Acts**: Initialize `create_look_kit(...)` once (`klein_gallery`, `klein_noir`, or Orange palettes) so tonal response, surface roughness, and lens discipline stay consistent across every cut:
  - **`klein_noir`**: Uses **`Standard` view transform** for pure blacks and true `#0038FF` Klein Blue.
  - **Orange palettes**: Use **`AgX - High Contrast`**.
- **Seamless Ground & Materials**:
  - Use `make_distance_fade_floor(...)` (pure shader fade — ZERO high-contrast B&W checkerboards, ZERO hard floating slab edges).
  - Use matte-imperfection shaders, hide lights from camera rays and glossy reflections, build flat archival elements with `make_paper_prop(...)`, and set camera `clip_end = 1500m`.
- **Fast EEVEE Next Default**: Render with `--engine eevee` (`motion_blur_position="START"`, zero slow 3D volumetric clouds); reserve `--engine cycles` selectively for hero stills or short openers when physical bounce light is specifically needed.

### B. Fritsch-Carlson PCHIP 5-Channel One-Take & Auto-Framing (`cinema_camera.py`)
- **Word-Timeline Binding**: Load exact spoken cues via `wt = load_word_timeline("build/word_timeline.json")` so every camera arrival and `animate_3d_reveal(...)` lands on the exact spoken word.
- **PCHIP One-Take & Bounding-Box Framing** (never guess blind coordinates for hero props):
  - `rig.add_continuous_flight(waypoints, ...)` — Fritsch-Carlson 5-channel PCHIP continuous camera flight across waypoints with zero overshoot ringing.
  - `rig.add_frame_subject(t_move0, t_move1, obj_or_names, t_hold_end=..., shot_size="MEDIUM_CLOSE", ...)` — reads Blender's evaluated world-space bounding box and lifts framing cleanly above the bottom subtitle band (`subtitle_safe_v = 0.18`).
  - `rig.add_follow_object(t0, t1, moving_obj, shot_size="MEDIUM_CLOSE", ...)` — tracks moving 3D props cleanly to their exact resting position.

### C. Segmented Multi-World Hidden-Cut Bridges & 3D-to-2D Pin Labels
- **Hidden-Cut Bridges**: Separate distinct 3D environments cleanly without slow volumetric clouds using:
  `rig.add_hidden_cut_bridge(t_cut, kind="mist_card"|"occluder_wipe"|"tilt_black"|"push_into_plane"|"flash_white")`.
- **Crisp 1080p Pinned Labels**: Export `cut_events` and object `(u, v)` projections via `rig.export_manifest(out_json, pin_objects=...)`, then render razor-sharp 2D telemetry/labels via `stage2d_and_ip.draw_pinned_3d_labels(...)` — zero 3D motion blur on readable UI pins.

### D. 3D Pre-Render Hard Gates (`rig.bake` + 50% Approval Stills)
- Always run the full pre-render gate and inspect the 50% contact sheet (annotated with `s/f` timing) via `read_file` BEFORE launching a full render:
  ```python
  rig.bake(fps=30, total_frames=..., strict_sightlines=True, strict_framing=True, strict_motion=True)
  rig.export_manifest("build/camera_manifest.json", pin_objects=[...])
  rig.render_approval_stills(...)
  ```

---

## 3. 2.5D Spatial Camera Primitives & Gate (`camera_25d.js` + `audit_stage_25d.py`)

Within each same-surface 2.5D scene (`paper` or `noir`), compose across real `(x, y, z)` depth without 1D horizontal conveyor slides or drunk camera oscillation:

- **Smooth PCHIP & Van Wijk-Nuij Trajectory**:
  - `addContinuousFlight(waypoints)` — Fritsch-Carlson PCHIP + log-zoom interpolation across multi-station routes.
  - `logZoomLerp` + **Van Wijk-Nuij straight-chord pan** — keeps simultaneous pan + zoom traveling along an optically natural straight visual chord.
- **Semantic 2.5D Moves (Use Only When Story Requires)**:
  - `addPathFollow(t0, t1, ...)` — follow a spatial curve, trace, or sequence cleanly.
  - `addApertureDive(t0, t1, ...)` — dive through a physical aperture or frame into a deeper plane.
  - `addColorFillZoom(t0, t1, ...)` — push cleanly into a solid accent or surface plane to transition.
  - `addZCorridorDive(t0, t1, { z1, focusZ1, ... })` — fly forward in Z past foreground layers.
  - `addOcclusionWipe(t0, t1, occluderEl, { axis, direction })` — sweep a foreground prop/word across the lens for physical occlusion.
  - `addShotSizePunch(t0, t1, target, { shotSize, holdUntil })` — purposeful shot-size shift (`WIDE` / `MEDIUM` / `MEDIUM_CLOSE` / `CLOSEUP`).
  - `addRackFocusBeat(t0, t1, { focusZ0, focusZ1 })` — optical focus pull across depth layers.
  - `addHiddenCutBridge(...)` — seamless hidden-cut bridge across 2.5D worlds.
- **Word-Locked Reveals & Mandatory Pre-Render Gate**:
  - Bind every reveal to `WordSync.start()` / `WordSync.gateVisibility()` + `KineticType` (`visibility: hidden` until spoken cue).
  - Pass `python3 scripts/audit_stage_25d.py <stage.html> --t0 <t0> --t1 <t1> --storyboard build/storyboard_spec.json --scene-id "<id>"` verifying: `no_drunk_camera`, `zero_early_spoiler`, `ip_free_no_dead_screen`, `font_and_framing_hygiene`, `anti_conveyor_pan`, and `storyboard_contract_match`.

---

## 4. Video Camera Discipline, Cross-Scene Bridges & Audio-Visual Lock

- **`video_real`**: Respect the footage's real camera motion — NEVER overlay fake `1.00->1.08` zoom drift. Use `VideoBackgroundPlate(..., grade="cinema_scrim")` + `draw_video_hero_statement(...)` (Mode A) OR `grade="raw"` clean proof (Mode B).
- **`video_ai`**: Condition on a `1920x1080` IP cel-shaded (`#2A1A17`) first-frame plate (`assets/video_ai/ref_frames/`) with ONE clear monotonic camera move (no erratic wobble, no frozen static camera).
- **Cross-Scene Transitions & Audio Lock**:
  - Bridge across modalities (`3D ↔ Paper ↔ Noir ↔ Video`) with `mask_wipe_transition()`, `morph_zoom_transition()`, `optical_whip_bridge()`, `addOcclusionWipe()`, or `addHiddenCutBridge()`, paired with `0.15–0.30s` J-cut / L-cut audio overlap.
  - Mix 4-stem peak-aligned audio (`scripts/audio_upbeat_mix.py` `--bgm-wav` / `--style minimal_pulse|bouncy_funk`, `--beds-json`, `--hits-json` `align="peak"`, `-14.0 LUFS / <= -1.0 dBTP`).
  - Verify final output via `scripts/audit_voxel_cinema.py --cut-times-json <cuts.json> --contact-sheet build/stills/final_025s_qa.png` and inspect the `0.25s` contact sheet before delivery.
