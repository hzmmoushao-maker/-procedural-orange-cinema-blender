# procedural-orange-cinema-blender (`v5.0.0` — Sightline-Verified 3D × In-DOM Lip-Synced IP × Kinetic Non-Card Editorial UI)

High-Retention 16:9 Visual Explainers in Blender 4.5+ × Monochrome 2.5D UI: **Mandatory Stage 2 Static Keyframe Storyboard Gate (`build_storyboard_board.py`)** × **3D Sightline Raycast Verified `CinemaDirectorRig` (`v5.0.0`)** × **Unified In-DOM White-Hair IP + Live 4-State Audio Lip-Sync (`stage_ip_bridge.js` + `extract_lipsync.py` + `MultiPoseIPHost`)** × **Zero-Snap Kinetic Typography Everywhere (`kinetic_type.js` + `place_animated_screen_in_3d` + `animate_3d_reveal`)** × **Anti-Card-Spam `<=30%` Card Cap (`design_tokens.py`)** × **Anti-RGB Physical-Material 3D (EEVEE Next / Cycles Metal GPU)** × **`bouncy_funk` BGM + `shouzhuo-sfx` Foley**.

## Core Pillars (`v5.0.0`)
1. **Stage 2 Static Keyframe Storyboard Gate (`scripts/build_storyboard_board.py`)**:
   - Generates a self-contained Figma/AE-style Horizontal Scene-Row × Keyframe-Column HTML board BEFORE rendering full video — external artboard header bars, exact motion/camera terms, `0` blocked sightline badge, one-click `390px` phone legibility toggle, and click-to-zoom lightbox!
2. **Sightline-Verified Comma-Beat 3D Cinematography (`engine/cinema_camera.py` + `engine/voxel_engine.py` + `references/camera_playbook.md`)**:
   - `CinemaDirectorRig.bake(..., audit_sightlines=True, strict_sightlines=True)` casts a `3×3` center-frame ray bundle across every shot to catch foreground pillar/wall occlusions BEFORE rendering!
   - Breaks narration by **comma clauses (`0.8–2.2s`)** with exact clause-to-action timestamp lock, `0.25–0.45s` `snappy_station_whip` hops + `comma_push` alive holds, 3-layer DOF bokeh, real parallax, `place_animated_screen_in_3d()` (live 30fps 3D screen sequences), and `animate_3d_reveal()` (`pop_up`/`rise_in`/`drop_slam`)!
3. **Unified In-DOM 2.5D IP + Live 4-State Audio Lip-Sync (`engine/stage_ip_bridge.js` + `scripts/extract_lipsync.py` + `engine/stage2d_and_ip.py` + `assets/default_ip/mouths/`)**:
   - Audio-driven 4-state anime mouth (`closed`/`small`/`open`/`wide_o`) calibrated across all 10 speaking poses in `assets/default_ip/manifest.json` (`v2.0.0`), working seamlessly in BOTH 3D Python `MultiPoseIPHost(lip_sync_path=...)` AND 2.5D HTML `StageIPBridge`!
   - Eliminates split-brain 2.5D "站桩" forever by mounting IP directly inside HTML DOM with coupled `ipPushElement`, `ipPullCurtain`, `ipDealPair`, `ipPointHighlight`, and `ipImpactRecoil` springs!
4. **Anti-Card-Spam Frameless 2.5D × Zero-Snap Kinetic Typography (`engine/kinetic_type.js` + `engine/design_tokens.py` + `references/ui_system_16x9.md`)**:
   - Hard **`<= 30%` boxed `.ed-card` cap**: `>= 70%` of 2.5D beats use `.ed-bare-stage`, `.ed-split-duel`, `.ed-stat-takeover`, `.ed-highlight-bar`, `.ed-diagram-bare`, and `.ed-curtain-panel`!
   - Zero instant snap-on text via deterministic frame-clock `KineticType` (`applyMaskSlide`, `applyPopStamp`, `applyHighlightSweep`, `applyOdometer`, `applyTypewriter`), `MOBILE_TYPE_FLOOR_1080P` (`56px` mobile subtitles, `96–220px` hero words), `2×2` monochrome `paper`/`noir` × `orange`/`klein`, and `fontTools` glyph preflight!
5. **Physical-Material Anti-RGB 3D Worlds & Audio (`scripts/audit_voxel_cinema.py` + `scripts/audio_upbeat_mix.py`)**:
   - Tactile AgX High Contrast 3D materials (`<=3%` emission, zero dual-RGB clash), `480p@30fps` motion-blurred draft -> one-flag `1080p` EEVEE Next / Cycles Metal master, `--style bouncy_funk` BGM + `shouzhuo-sfx` foley at `-14 LUFS`.

## Quick Self-Test
```bash
python3 scripts/smoke_test.py
```
