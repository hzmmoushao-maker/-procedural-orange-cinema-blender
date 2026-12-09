# Unified Cinematography & Camera Playbook (`v8.2.0` — Rich Multi-Archetype × Sober Zero-Drunk × Zero Static Slideshow)

Single Source of Truth: [`../engine/cinema_camera.py`](../engine/cinema_camera.py) · [`../engine/voxel_engine.py`](../engine/voxel_engine.py) · [`../engine/camera_25d.js`](../engine/camera_25d.js) · [`../engine/word_cue.py`](../engine/word_cue.py) · [`../engine/word_sync.js`](../engine/word_sync.js) · [`../scripts/audit_stage_25d.py`](../scripts/audit_stage_25d.py) · [`../scripts/audit_cue_sync.py`](../scripts/audit_cue_sync.py) · [`../scripts/audit_voxel_cinema.py`](../scripts/audit_voxel_cinema.py).

---

## 0. Unified Cinematography Constitution (Sober, Rich, Never Frozen!)

> **Director Principle**: Keep **`v7.0.0`'s rich multi-archetype cinematic language** (orbits, cranes, dolly-zooms, portal plunges, Z-corridor dives, occlusion wipes, rack focus) — while fixing ONLY the **4 mathematical drunk-camera bugs** (`bankDeg` roll wobble, `anticipation_burst`/`overshoot_settle` camera rebound, `breathPx` jitter, linear-zoom drift). **NEVER replace rich cinema camera craft with repetitive "0.55s snap + 5–10s dead static holds"!**

1. **The 4 Pure Mathematical Sobriety Rules (Cures "Drunk Camera" WITHOUT Killing Motion)**:
   - **Zero Horizon Wobble**: Default `bank_deg = 0` / `bankDeg = 0` on all routine moves. Never tilt left `-4°` then right `+4°` every 2 seconds! Reserve controlled Dutch roll (`+4°..+6°`) strictly for motivated `add_dolly_zoom` climax shots, returning cleanly to `0°`.
   - **Zero Camera Pullback / Rebound**: Camera paths automatically sanitize `anticipation_burst` and `overshoot_settle` into strictly monotonic curves (`ease_in_out_quint` / `ease_in_out_cinema` / `comma_push` / `snappy_station_whip` / `dramatic_s_surge`). **Props & typography** still retain full Disney anticipation & bounce!
   - **Zero Random Micro-Jitter & Zero Sideways Loops**: Keep `breath_amp = 0` / `breathPx = 0` and zero unrequested lateral `bowX`/`bowY` detours. Smooth life comes from **single-direction, motivated camera travel**, NEVER random shaking!
   - **Logarithmic Zoom + Straight-Chord Pan (`logZoomLerp`)**: Zooms glide directly into the target without drifting sideways.
2. **Conditional Hold Rule (Cures 5–10s Dead Static Frames `静止帧`!)**:
   - Lock the camera still (`v = 0`) **ONLY when physical props, diagrams, hands, or mechanisms are actively spawning or transforming on-beat every `<= 1.5s`** inside the frame!
   - During reading/explanatory beats WITHOUT rapid prop assembly, maintain **ONE calm, single-direction, zero-wobble motivated movement** (steady slow dolly-in `1.00 -> 1.12`, clean 1-way `8°–12°` orbital glide via `add_frame_subject(..., drift_az_deg=8, drift_dist_scale=0.92)`, vertical crane rise, or gentle parallax glide).
   - Never let `lockedHoldRatio > 0.75` on `>= 8s` 2.5D stages, and never hold a motionless screen `>= 1.8s` (hard-blocked by BOTH `audit_stage_25d.py` and `audit_voxel_cinema.py`).
3. **Intent-Driven Shot-Size Grammar (Never Waste `WIDE` on Details!)**:
   - **`WIDE`**: Architectural scale, topology, world establishing, or full-structure collapse.
   - **`MEDIUM`**: 2–3 part physical causality or spatial relationship.
   - **`MEDIUM_CLOSE` / `CLOSEUP`**: Specific props, readable 3D screens/signage, wallets, servers, proofs, and emotional pivots — frame the subject tightly via `add_frame_subject()` so text is crisp and mobile-readable above `subtitle_safe_v = 0.18`!
4. **Same World = Continuous Space**:
   - **3D**: Fly continuously between adjacent stations in the same enclosed architectural hall. NEVER isolate same-world beats with `mist_card` blackout cuts (`add_hidden_cut_bridge` is strictly `scope="cross_world"`).
   - **2.5D**: Lay out beats across distinct `(x, y, z)` coordinates (`dist >= 300px` or `|dz| >= 180`) — NEVER stack beats at `(960, 540)` swapping opacity (`no_in_place_slide_swap` hard-blocked!).
5. **Mandatory `0–15s` Kinetic 3D Opening Hook**: First camera/visual move hits within **`0.5s`**, with word-locked visual state evolution every **`1.2–1.8s`** (`WordCueBinder`).

---

## 1. Monotonic Speed-Graph Curves (`SPEED_CURVES`)

| Curve Name | Motion Feel | When a Director Uses It |
| :--- | :--- | :--- |
| **`ease_in_out_cinema`** | Classic smooth filmic S-curve | Default for orbits, cranes, continuous PCHIP flights, focus racks |
| **`comma_push`** | Crisp arrival -> calm feathered single-direction push | Landing on a spoken beat with gentle continuous reading momentum |
| **`snappy_station_whip`** | High-energy station transfer with shutter blur | Whipping across an architectural hall or distant 2.5D cluster |
| **`snap_settle`** | Front-loaded whip -> crisp exponential settle | Punchy `0.45–0.80s` snap reframes before an active prop-building hold |
| **`dramatic_s_surge`** | Steep mid-curve acceleration | Hero cross-hall surges and climax reveals |
| **`slow_in_fast_out`** | Deliberate gather -> accelerating plunge | Driving into a portal (`add_portal_plunge`, `addApertureDive`, `addColorFillZoom`) |
| **`fast_in_slow_out`** | Rapid exit -> feathered deceleration | Emerging from a portal (`add_match_emergence`) into a grand reveal |
| **`ease_in_out_quint`** | High-inertia quintic S-curve | Epic wide crane pullbacks & telephoto focus shifts |
| **`weighted_steadicam`** | Even physical tracking momentum | Continuous object/path tracking (`add_follow_object`, `addPathFollow`) |

---

## 2. Blender 3D Micro-Voxel Architecture & ALL 9 Sober Cinema Archetypes (`voxel_engine.py` + `cinema_camera.py`)

### A. Restored `v7.0.0` Micro-Voxel Architectural Look Kit (`voxel_engine.py`)
- Initialize ONE shared `create_look_kit(...)` across all 3D acts — **universal `AgX - High Contrast`** (`exposure = -0.08`, `bg_strength = 0.22–0.24`):
  - `"klein_noir"` / `"klein_architecture"`: Proven `v7.0.0` Architectural Klein Blue 75/15/10 (`#181C24`–`#D4D8DF` rich slate/silver tonal hierarchy + `#0038FF` Klein Blue).
  - `"klein_gallery"`: Bright silver-white architectural gallery + `#0038FF`.
  - `"editorial_daylight"` / `"slate_atelier"` / `"twilight_harbor"`: Blaze Orange `#F25114` curated neutral worlds.
- **Enclosed Voxel Architecture First**: Build real `VoxelGrid(voxel_size=0.16..0.22)` spaces with Corner Crevice AO, `vox_striped_wall`, `vox_window`, `vox_pedestal`, textured `speckled_floor` mosaic ground, glowing floor conduits, `build_world_horizon`, and crisp embedded **`place_2d_screen_in_3d()` / `place_animated_screen_in_3d()`** (plus optional `draw_pinned_3d_labels(..., cue_binder=binder)` for clean overlay pins). Light with multi-bay skylights (`<= 280W`) + angled wall-wash area lights (`hide_from_camera_and_glossy=True`). **NEVER** replace enclosed voxel architecture with pitch-black `Standard` wireframe voids (`make_distance_fade_floor` is strictly optional for niche accents, never default!).

### B. ALL 9 Sober 3D Film Archetypes (`cinema_camera.py`)
1. **`add_frame_subject(t0, t1, obj_or_names, t_hold_end=..., shot_size="MEDIUM_CLOSE", drift_az_deg=8.0, drift_dist_scale=0.92)`**: Exact world-space bounding-box auto-framing lifted above `subtitle_safe_v = 0.18`, with smooth single-direction orbital/push drift so holds stay cinematically alive.
2. **`add_follow_object(t0, t1, moving_obj, shot_size="MEDIUM_CLOSE")`**: Dynamic tracking of animated hero props (collapsing towers, falling blocks, rising vaults).
3. **`add_orbit_arc(t0, t1, center, r0, r1, az0_deg, az1_deg, el0_deg, el1_deg, bank_deg=0.0)`**: True spherical polar orbit around a hero monument or mechanism.
4. **`add_crane_reveal(t0, t1, pos1, tgt1, ctrl_pos=..., bank_deg=0.0)`**: Curved 3D Technocrane sweep from intimate low-angle detail into grand architectural scale.
5. **`add_dolly_zoom(t0, t1, ...)`**: Authentic Hitchcock Vertigo perspective stretch (`lens(t) = base_lens * dist(t)/dist0`) for peak climax tension.
6. **`add_portal_plunge` & `add_match_emergence`**: Accelerating flight straight THROUGH an archway or 3D screen (`slow_in_fast_out`) -> matching velocity emergence (`fast_in_slow_out`).
7. **`add_steadicam_parallax`**: Curved gallery flight past foreground columns/frames creating real near/mid/far depth shear.
8. **`add_rack_focus_drift`**: Independent optical focus pull (`focus_dist0 -> focus_dist1`) shifting razor sharpness from foreground prop to midground hero.
9. **`add_continuous_flight(waypoints, default_curve="ease_in_out_cinema")`** & **`add_snap_reframe(...)`**: 6-channel Fritsch-Carlson PCHIP continuous one-take spline with zero overshoot.

### C. Mandatory Hard Gates + Fast 480p Draft First
- `rig.bake(fps=30, total_frames=..., strict_sightlines=True, strict_framing=True, strict_motion=True)` enforces:
  - **Dense Sightlines (`<= 0.35s` interval) + `0.35m` Camera-Body Collision Clearance** (zero mesh fly-through clipping!),
  - **Frustum Framing** (zero clipped/tiny/subtitle-buried subjects!),
  - **Sober Motion** (zero teleports, zero reversals/overshoot, zero unmotivated roll, zero same-world blackout cuts!).
- Gate 2: `rig.render_approval_stills(..., scale_pct=50)` -> embed real 3D stills in `storyboard_spec.json` for user approval.
- Gate 3: Render `--tier draft` (`854x480@30fps`) first for full-film audio preview BEFORE `--tier master` (`1920x1080`).

---

## 3. 2.5D Infinite-Canvas Spatial Primitives & Pre-Render Gate (`camera_25d.js` + `audit_stage_25d.py`)

- **Rich Sober Multi-Archetype Choreography**: Combine ALL 6 `v7.0.0` spatial primitives — **`addZCorridorDive`**, **`addOcclusionWipe`**, **`addShotSizePunch`**, **`addCraneVertical`**, **`addDiagonalArc`**, **`addRackFocusBeat`**, **`addFocusZoom`** — with one-take continuous bridges: **`addPathFollow`** (ride signal traces), **`addApertureDive`** (dive through concentric rings/frames), **`addColorFillZoom`** (fill-screen color morph), **`addContinuousFlight`** (Fritsch-Carlson PCHIP + `logZoomLerp`), and **`addSnapTransit`**.
- **Pre-Render Hard Gate (`scripts/audit_stage_25d.py`)**: 7/7 checks MUST PASS BEFORE rendering (`anti_conveyor_pan`, `no_drunk_camera`, `no_in_place_slide_swap`, `ip_free_no_dead_screen` with `1.8s` stall window & `lockedHoldRatio <= 0.78` on `>= 8s` stages, `zero_early_spoiler` incl. zero hardcoded `CUE_*`, `font_and_framing_hygiene`, `ip_interactive_check`, plus `storyboard_contract_match`).

---

## 4. Video Camera Discipline, Cross-Scene Bridges & Anti-Repetition Audio Lock

- **`video_real`**: ZERO fake `1.00->1.08` zoom drift. Mode A uses `grade="cinema_scrim"` + **FRAMELESS** `draw_video_hero_statement(..., card_box=False)` timed via `WordCueBinder`; Mode B uses `grade="raw"` clean full-bleed proof.
- **`video_ai` (Flow / Veo)**: Pair **`*_start.png` (pre-action tension BEFORE climax)** + **`*_end.png` (post-action climax result)** with ONE clear dynamic camera move.
- **Anti-Repetition Physical Foley (`audio_upbeat_mix.py` + `earshot`)**: Smooth continuous camera moves need NO repetitive swoosh spam; match physical materials (`earshot` WAVs or 10 distinct textures). `audit_sfx_diversity` hard-blocks consecutive identical transition SFX and `> 35%` single-SFX share; master at `-14.0 LUFS / <= -1.0 dBTP` + final Gate 4 `audit_voxel_cinema.py --cut-times-json build/cuts.json --contact-sheet build/stills/final_025s_qa.png`.
