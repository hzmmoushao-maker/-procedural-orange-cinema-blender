# procedural-orange-cinema-blender (`v8.0.0` — Narrative-First Unified Cinematography 4-Scene Cinema Engine)

All-in-One 16:9 Cinema Explainer Engine directing **4 Scene Families** — **(1) Blender 4.5+ 3D (Mandatory `0–10s` Kinetic Hook)**, **(2) Light Paper 2.5D**, **(3) Dark Noir 2.5D**, and **(4) Video Scenes (`video_real` Mode A `cinema_scrim` hero statements vs Mode B `raw` proof + `video_ai` cel-shaded single-move plates)** — governed by a **Narrative-First Anti-Moving-PPT workflow**, a **Unified Cinematography Constitution** (Rock-Steady Locked Holds vs Single-Intent Monotonic Moves), and **4 executable quality-guarantee closed loops**.

## Core Architectural Pillars (`v8.0.0`)
1. **Unified 3D Look-Dev, One-Take PCHIP Camera & 3D-Pin Bridge (`engine/voxel_engine.py` + `engine/cinema_camera.py` + `engine/stage2d_and_ip.py`)**:
   - `create_look_kit()` preserves pure focal chroma (`#0038FF` Klein Blue, `#F25114` Blaze Orange) without saturation clamping and auto-selects `Standard` / `None` on `klein_noir` (zero grey-lifted blacks) vs `AgX - High Contrast` on daylight.
   - `make_distance_fade_floor()`, `make_paper_prop()`, `build_voxel_materials(matte_imperfection=True)`, and light camera/glossy hygiene deliver grounded architectural darkroom/gallery worlds.
   - `add_continuous_flight()` (Fritsch-Carlson PCHIP with `hold_until` flat knots), recalibrated `add_frame_subject()` / `add_follow_object()`, segmented `add_hidden_cut_bridge()`, `audit_camera_motion(strict_motion=True)`, `export_manifest()` -> `draw_pinned_3d_labels()`, and 50% `render_approval_stills()` unify 3D pacing with VO (`load_word_timeline`).
2. **Zero-Drunk Spatial 2.5D Engine + Objective Pre-Render Gate (`engine/camera_25d.js` + `scripts/audit_stage_25d.py`)**:
   - Exact Fritsch-Carlson PCHIP (`addContinuousFlight`), Van Wijk-Nuij straight-chord pan + `logZoomLerp`, `addPathFollow`, `addApertureDive`, `addColorFillZoom`, `addZCorridorDive`, `addOcclusionWipe`, `addShotSizePunch`, `addRackFocusBeat`, and `addHiddenCutBridge`.
   - Default `breathPx = 0.0`, zero forced bows/tilts/hold-drifts, and `sanitizeCameraCurve()` redirecting `anticipation_burst` / `overshoot_settle` off camera moves.
   - `scripts/audit_stage_25d.py` enforces objective gates (`no_drunk_camera`, `anti_conveyor_pan`, `ip_free_no_dead_screen`, `zero_early_spoiler`, `font_and_framing_hygiene`, `storyboard_contract_match`) without perverse zoom/focus quotas.
3. **Typography Hygiene, Mode A/B Video & Playable VO Animatic (`engine/design_tokens.py` + `engine/stage2d_and_ip.py` + `scripts/build_storyboard_board.py`)**:
   - `font-weight: 100 900`, `font-synthesis: none`, and CJK-safe `--font-metric` fallback eliminate bold-clipping and fallback jumps across every scene.
   - `VideoBackgroundPlate(grade="cinema_scrim")` + `draw_video_hero_statement()` deliver high-contrast Mode A video typography alongside clean Mode B raw proof.
   - `build_storyboard_board.py --open` integrates a playable VO Animatic Player synced to `word_timeline.json` with `visual_enactment`, `camera_intent`, and `transition_bridge` fields.
4. **4-Stem Peak-Aligned Audio & Contact-Sheet Video Audit (`scripts/audio_upbeat_mix.py` + `scripts/audit_voxel_cinema.py`)**:
   - 4-stem (`vo`/`music`/`beds`/`sfx`) audio mastering with `minimal_pulse`, external `--bgm-wav`, crossfaded `--beds-json`, exact peak-aligned `--hits-json`, `80ms/400ms` sidechain ducking, and two-pass `-14.0 LUFS / -1.0 dBTP`.
   - `audit_voxel_cinema.py --cut-times-json <manifest.json> --contact-sheet <out.png>` supports registered 1-frame cut bridges, rock-steady locked holds with internal motion, clean minimalist canvases, and visual contact-sheet inspection.

## Quick Self-Test
```bash
python3 scripts/smoke_test.py
```
