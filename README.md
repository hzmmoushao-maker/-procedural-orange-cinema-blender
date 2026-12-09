# procedural-orange-cinema-blender (`v8.2.0` — `v7.0.0` Micro-Voxel Soul × Sober Rich Cinematography × 4-Gate 480p-First Engine)

All-in-One 16:9 Cinema Explainer Engine directing **4 Scene Families** — **(1) Blender 4.5+ Micro-Voxel 3D (Mandatory `0–10s` Kinetic Hook, enclosed `VoxelGrid` architectural cutaways, `AgX - High Contrast`, embedded `place_2d_screen_in_3d` screens, proven Klein Blue 75/15/10 & Blaze Orange palettes)**, **(2) Light Paper 2.5D**, **(3) Dark Noir 2.5D**, and **(4) Video Scenes (frameless `card_box=False` `cinema_scrim` Mode A vs Mode B `raw` + Flow AI Start+End frame pairs)** — uniting **`v7.0.0`'s visual soul & full multi-archetype camera craft** with **mathematically sober zero-drunk motion, all-modality word-cue sync (`word_cue.py`), anti-static-frame rigor, interactive IP, and 4 mandatory user-sign-off gates (including fast `480p` audio draft BEFORE `1080p`)**.

## Core Architectural Pillars (`v8.2.0`)
1. **Restored `v7.0.0` Micro-Voxel 3D Craft & Architectural `AgX` Lighting (`voxel_engine.py`)**:
   - Enclosed `VoxelGrid` architectural cutaways (Corner Crevice AO, `vox_striped_wall`, `speckled_floor`, multi-bay skylights + wall-wash lights, crisp embedded `place_2d_screen_in_3d` displays) under universal **`AgX - High Contrast`** (with `v7.0.0`'s proven Architectural Klein Blue 75/15/10 `#181C24`–`#D4D8DF` + `#0038FF` built directly into `PALETTES["klein_noir"]` / `"klein_architecture"` — ZERO pitch-black `Standard` wireframe voids!).
2. **Sober, Rich, Never-Frozen Multi-Archetype Cinematography (`cinema_camera.py` + `camera_25d.js`)**:
   - Keeps ALL **9 3D cinema archetypes** (`add_frame_subject`, `add_follow_object`, `add_orbit_arc`, `add_crane_reveal`, `add_dolly_zoom`, `add_portal_plunge`, `add_match_emergence`, `add_steadicam_parallax`, `add_rack_focus_drift`, `add_continuous_flight`) and ALL **2.5D spatial archetypes** (`addZCorridorDive`, `addOcclusionWipe`, `addShotSizePunch`, `addCraneVertical`, `addDiagonalArc`, `addRackFocusBeat`, `addPathFollow`, `addApertureDive`, `addColorFillZoom`).
   - Fixes ONLY the 4 drunk-camera math bugs (`bankDeg=0`, `breathPx=0`/`breath_amp=0`, monotonic curve sanitization, `logZoomLerp` straight-chord pan) while **removing `sluggish_creep`** and enforcing **anti-static-frame rigor** (`1.8s` IP-masked dead-screen window, `lockedHoldRatio <= 0.78` on `>= 8s` stages, plus `0.35m` 3D camera-body collision clearance and `no_in_place_slide_swap` / `same_world_blackout_cut` bans).
3. **4 Mandatory User-Sign-Off Gates (`Gate 1 -> Gate 2 -> Gate 3 480p Draft -> Gate 4 1080p Master`)**:
   - **Gate 1**: VO-synced blueprint (`visual_enactment`, `camera_intent`, `transition_bridge`, `ip_interaction`) via `build_storyboard_board.py --open`.
   - **Gate 2**: ALL-modality visual sign-off — **3D 50% approval stills (`rig.render_approval_stills`)**, audited 2.5D keyframes, frameless `video_real` stills, and **Flow AI Start+End frame pairs (`*_start.png` before action + `*_end.png` after climax)**.
   - **Gate 3**: Fast **`480p` full-film audio draft (`draft_480p.mp4`)** verified by `audit_cue_sync.py` + `audit_stage_25d.py` + `audio_upbeat_mix.py` BEFORE committing to 1080p!
   - **Gate 4**: User confirms `draft_480p.mp4` -> `1080p@30fps` master render + `audit_voxel_cinema.py --contact-sheet`.
4. **All-Modality Word Sync, Interactive IP, Frameless Video & Anti-Repetition Physical Foley**:
   - `WordCueBinder` + `audit_cue_sync.py` (`early <= 0.20s`, `late <= 0.35s`, zero hardcoded `CUE_*`).
   - `draw_video_hero_statement(..., card_box=False)` frameless center-stage `108–148px` typography over `cinema_scrim`.
   - `StageIPBridge` 5 interactive primitives (`peekFromEdge`, `pushCardIn`, `slideToTarget`, `recoilOnImpact`, `exitClean`) + `audio_upbeat_mix.py` `audit_sfx_diversity` + `earshot`.

## Quick Self-Test
```bash
python3 scripts/smoke_test.py
```
