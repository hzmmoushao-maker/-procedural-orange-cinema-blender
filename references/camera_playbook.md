# Unified Cinematography & Camera Playbook (`v8.3.0` — Silky Ease Curves <=2.82x × Beat-Locked 3D Cadence × Anti-Whip 2.5D × True 3D World IP)

Single Source of Truth: [`../engine/cinema_camera.py`](../engine/cinema_camera.py) · [`../engine/voxel_engine.py`](../engine/voxel_engine.py) · [`../engine/camera_25d.js`](../engine/camera_25d.js) · [`../engine/stage_video_bg.js`](../engine/stage_video_bg.js) · [`../engine/word_cue.py`](../engine/word_cue.py) · [`../engine/word_sync.js`](../engine/word_sync.js) · [`../scripts/audit_stage_25d.py`](../scripts/audit_stage_25d.py) · [`../scripts/audit_voxel_cinema.py`](../scripts/audit_voxel_cinema.py).

---

## 0. Unified Cinematography Constitution (Silky, Rhythmic, Zero Whip, Zero Slow Drone Crawl!)

> **Director Principle**: Great camera work feels **weighted, silky, and beat-locked** — NEVER violently snapped across the screen in 5 frames (2.5D over-whip) AND NEVER sleepwalking at `0.8 m/s` for 5 seconds (3D slow drone crawl). Every curve begins and ends with controlled acceleration, and every move lands cleanly on a spoken phrase boundary.

1. **The 5 Pure Mathematical Sobriety & Smoothness Rules**:
   - **Zero Harsh Whips & Zero Frame-1 Jumps**: ALL camera `SPEED_CURVES` are recalibrated to **`v_peak <= 2.82×`** (`cinema_glide` default `2.37×`, `v(0)=0, v(1)=0`). Never let a 2.5D move exceed **`maxScreenVelPxPerFrame <= 240 px/f`** (hard-gated by `audit_stage_25d.py`!) — space adjacent 2.5D clusters `700–1,200px` apart or allow `1.10–1.55s` glide durations!
   - **Beat-Locked 3D Dynamic Cadence**: Break 3D acts into purposeful **`1.5–2.6s` phrase-locked beats** (`0.95–1.35s` crisp `cinema_glide` / `ease_slow_to_fast` / `ease_fast_to_slow` station move -> `1.0–1.6s` beat arrival & prop/screen transformation). **NEVER stretch a single slow `< 1.15 m/s` glide across `4.0–5.4s`** (`[PACING_ADVISORY]` in `audit_camera_motion`).
   - **Zero Horizon Wobble & Zero Rebound**: Default `bank_deg = 0` / `bankDeg = 0`, `breath_amp = 0` / `breathPx = 0`, zero camera bounce curves (auto-redirected to `cinema_glide`), Dutch roll strictly on motivated `add_dolly_zoom` climaxes returning cleanly to `0°`.
   - **Logarithmic Zoom + Straight-Chord Pan (`logZoomLerp`)**: Zooms glide directly onto target without sideways drift.
   - **Intent-Driven Shot Sizes**: `WIDE` ONLY for full architecture/topology/collapses; `MEDIUM_CLOSE`/`CLOSEUP` via `add_frame_subject()` for readable screens, proofs, and props above `subtitle_safe_v = 0.18`.
2. **Conditional Hold Rule (Anti-Dead-Frame Guard)**:
   - Lock the camera dead-still ONLY while physical props/diagrams actively spawn or transform every `<= 1.5s`. On reading beats without prop assembly, keep ONE calm single-direction glide so `lockedHoldRatio <= 0.78` and no span freezes `>= 1.8s`.
3. **Same World = Continuous Space; Cross-Scene Bridges = Silky `0.40–0.55s`**:
   - Same 3D hall = continuous flight (NEVER `mist_card` blackout cuts inside the same world!).
   - Same 2.5D canvas = distinct `(x, y, z)` clusters (NEVER stacked opacity slide swaps at `(960, 540)`!).
   - Cross-scene transitions (`morph_zoom_transition`, `optical_whip_bridge`, `mask_wipe_transition`) use silky `ease_sfs(u, 2.25..2.45)` over **`0.40–0.55s` (`BRIDGE_HALF_S = 0.20..0.26s`, 12–16 frames)** — never a jarring 8-frame flash!

---

## 1. Recalibrated v8.3.0 Silky Speed-Graph Curves (`SPEED_CURVES` — Exact JS & Python Parity)

| Curve Name | Bezier `(x1, y1, x2, y2)` | Peak `v_peak` | `v(0) / v(1)` | When a Director Uses It |
| :--- | :--- | :---: | :---: | :--- |
| **`cinema_glide`** *(NEW DEFAULT)* | `(0.42, 0.0, 0.30, 1.0)` | **`2.37×`** | `0.00 / 0.00` | Default for 2.5D/3D station arcs, cranes, Z-dives, continuous flights — smooth takeoff, fluid glide, velvety long-tail settle |
| **`ease_in_out_cinema`** | `(0.45, 0.0, 0.55, 1.0)` | **`1.82×`** | `0.00 / 0.00` | Symmetric calm filmic S-curve for orbits, focus racks, steady reveals |
| **`ease_slow_to_fast`** / `slow_in_fast_out` | `(0.50, 0.0, 0.80, 0.54)` | **`2.30×`** | `0.00 / 2.30` | True silky **先慢后快** — smooth gathering acceleration into portals/dives (`add_portal_plunge`, `addApertureDive`, `addColorFillZoom`) |
| **`ease_fast_to_slow`** / `fast_in_slow_out` | `(0.20, 0.46, 0.45, 1.0)` | **`2.30×`** | `2.30 / 0.00` | True silky **先快后慢** — smooth emergence deceleration (`add_match_emergence`) feathering softly into beat arrival |
| **`weighted_steadicam`** | `(0.38, 0.0, 0.34, 1.0)` | **`2.17×`** | `0.00 / 0.00` | Weighted Steadicam tracking (`add_follow_object`, `addPathFollow`, `addParallaxGlide`) |
| **`snap_settle`** | `(0.36, 0.0, 0.22, 1.0)` | **`2.56×`** | `0.00 / 0.00` | Decisive punchy reframe (`0.65–1.0s`) with controlled ease-in & crisp long brake |
| **`snappy_station_whip`** / `dramatic_s_surge` | `(0.56, 0.0, 0.28, 1.0)` | **`2.82×`** | `0.00 / 0.00` | Peak energy cross-hall sweeps (capped `<= 2.82×` — NEVER harsh 5.8× whip!) |
| **`comma_push`** | `(0.28, 0.12, 0.24, 1.0)` | **`2.34×`** | `0.43 / 0.00` | Gentle reading push landing softly on spoken clauses |

---

## 2. Blender 3D Micro-Voxel Architecture, World Talking IP & ALL 9 Archetypes (`voxel_engine.py` + `cinema_camera.py`)

- **Look Kit & Architecture**: ONE shared `create_look_kit(...)` (`"klein_noir"`, `"klein_gallery"`, `"editorial_daylight"`, `"slate_atelier"`) under **`AgX - High Contrast`**, enclosed `VoxelGrid(0.16..0.22)` architecture + Corner Crevice AO + `speckled_floor` + `build_world_horizon` + opaque `place_2d_screen_in_3d()` + multi-bay skylights & wall-wash area lights (`hide_from_camera_and_glossy=True`).
- **True 3D World Talking IP (`place_talking_ip_in_3d` + `animate_3d_ip_motion`)**:
  - Mount the white-hair IP physically INSIDE the 3D set with `lip_sync_path="build/lipSync.json"`, live 4-state `CONSTANT`-keyframed mouth switching, `ground_shadow=True`, `face_camera=rig.cam_obj`, and `animate_3d_ip_motion(ip_obj, waypoints, curve="cinema_glide")` so the IP peeks from behind 3D pillars, strides beside 3D monuments, and reacts inside real 3D lighting & DOF!
- **ALL 9 Sober 3D Archetypes** (`add_frame_subject`, `add_follow_object`, `add_orbit_arc`, `add_crane_reveal`, `add_dolly_zoom`, `add_portal_plunge`, `add_match_emergence`, `add_steadicam_parallax`, `add_rack_focus_drift`, `add_continuous_flight`) baked with `strict_sightlines=True, strict_framing=True, strict_motion=True` (`0.35m` camera-body clearance).
- **Gate 2 Sequential Stills**: Render **4–6 sequential 50% approval stills per 3D scene** (`rig.render_approval_stills`) showing Entrance → Mid Evolution → Camera Pivot → Exit Handoff in the `Frontal AI` storyboard matrix!

---

## 3. 2.5D Infinite Canvas & Video-as-2.5D-Canvas (`camera_25d.js` + `stage_video_bg.js` + `audit_stage_25d.py`)

- **ALL Spatial Primitives**: Combine `addZCorridorDive`, `addOcclusionWipe`, `addShotSizePunch`, `addCraneVertical`, `addDiagonalArc`, `addRackFocusBeat`, `addFocusZoom`, `addPathFollow`, `addApertureDive`, `addColorFillZoom`, and `addContinuousFlight` using silky `cinema_glide` / `ease_slow_to_fast` / `ease_fast_to_slow` curves (`maxScreenVelPxPerFrame <= 240 px/f`).
- **Video-as-2.5D-Canvas (`video_real` Mode A)**: Pre-extract graded frames via `stage2d_and_ip.extract_video_frames_for_stage(...)`, mount `StageVideoBg.mount(vp, { dir, count, fps, t0, scrim })` as the background surface, and build full 2.5D motion graphics + SVG diagrams + `CinemaCamera25D` parallax + causal `StageIPBridge` IP on top!
- **Pre-Render Hard Gate (`scripts/audit_stage_25d.py`)**: 7/7 MUST PASS (`anti_conveyor_pan`, `no_drunk_camera` incl. `peakVel <= 240 px/f`, `no_in_place_slide_swap`, `ip_free_no_dead_screen`, `zero_early_spoiler`, `font_and_framing_hygiene`, `ip_interactive_check` incl. causal `coupledCount`, + `storyboard_contract_match`).
- **Anti-Repetition Physical Foley (`audio_upbeat_mix.py` + `earshot`)**: Real physical materials, zero repetitive swoosh spam (`audit_sfx_diversity`), `-14.0 LUFS / <= -1.0 dBTP`, verified at Gate 3 (`draft_480p.mp4`) and Gate 4 (`audit_voxel_cinema.py --contact-sheet`).
