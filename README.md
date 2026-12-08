# procedural-orange-cinema-blender (`v5.1.0` — 3D + 2.5D Virtual Cinema Camera × Free Z-Layer Auto-LipSync IP × `0–10s` Kinetic Hook)

High-Retention 16:9 Visual Explainers in Blender 4.5+ × Spatial Monochrome 2.5D UI: **Stage 2 Storyboard Gate (`build_storyboard_board.py` v5.1.0 w/ Custom IP Lip-Sync Strip + `0–10s` Hook Row + 2.5D Z-Layer Badges)** × **True 2.5D Film Virtual Camera, Optical Z-DOF & 3-Layer Parallax (`engine/camera_25d.js`)** × **Free Z-Layer Spatial White-Hair IP + Automatic Custom-Pose Lip-Sync Calibration (`stage_ip_bridge.js` + `key_ip_poses.py --auto-mouth` + `extract_lipsync.py` + `MultiPoseIPHost`)** × **`0–10s` Opening Hook Impact QA Gate (`audit_voxel_cinema.py` 6/6)** × **3D Sightline Raycast Verified `CinemaDirectorRig`** × **Zero-Snap Kinetic Typography Everywhere** × **Anti-Card-Spam `<=30%` Card Cap**.

## Core Pillars (`v5.1.0`)
1. **Stage 2 Static Keyframe Storyboard Gate & `0–10s` Kinetic Hook (`scripts/build_storyboard_board.py` + `scripts/audit_voxel_cinema.py`)**:
   - Figma/AE-style Scene-Row × Keyframe-Column HTML board BEFORE rendering video: includes top **Custom IP + 4-State Lip-Sync QA strip**, highlighted **dense `0–10s` Hook row (`is_hook: true`, starting at `0.0s`)**, **2.5D `z_layers` depth tags**, `0` blocked sightline pill, `390px` smartphone toggle, and click-to-zoom lightbox!
   - `audit_voxel_cinema.py` (`6/6` self-test) enforces **`opening_hook_impact`** — catches dead/static `0–2s` openings & sluggish `0–10s` hooks automatically!
2. **True 2.5D Virtual Film Camera, Optical Z-DOF & Parallax (`engine/camera_25d.js`)**:
   - Brings one-take infinite-canvas camera flight (`addStationHop`, `addRackFocus`, `addParallaxGlide`, `addZoomThrough`, `addImpactPunch`), exact Cubic-Bezier speed graphs, automatic 3-layer perspective parallax (`fg z>0`, `mid z=0`, `bg z<0`), and live animated **`focusZ` Optical Rack Focus** to 2D/2.5D editorial HTML stages!
3. **Free Z-Layer Spatial IP + Auto-Calibrated Custom-Pose Lip-Sync (`engine/stage_ip_bridge.js` + `scripts/key_ip_poses.py` + `scripts/extract_lipsync.py` + `engine/stage2d_and_ip.py`)**:
   - No longer trapped at a hardcoded top `zIndex` or canned interaction scripts: IP registers as a free spatial layer inside `CinemaCamera25D` (enlarged midground IP naturally occluding giant text behind it, swept by foreground bokeh, racking focus cleanly!).
   - `scripts/key_ip_poses.py` automatically calibrates `mouthAnchor` (`<=2.1%` verified error) on newly generated per-script `2×2` custom IP sheets, emitting `manifest.json` + `manifest_browser.js` + `qa_lipsync.png` so brand-new poses talk with live 4-state lip-sync in BOTH 3D and 2.5D!
4. **Sightline-Verified 3D Cinematography & Kinetic Typography (`engine/cinema_camera.py` + `engine/voxel_engine.py` + `engine/kinetic_type.js` + `engine/design_tokens.py`)**:
   - `CinemaDirectorRig.bake(..., audit_sightlines=True, strict_sightlines=True)` eliminates 3D pillar/wall occlusions before rendering; `place_animated_screen_in_3d()` & `animate_3d_reveal()` eliminate static 3D text; `<=30%` card cap (`>=70%` `.ed-bare-stage` / `.ed-split-duel` / `.ed-stat-takeover` / `.ed-diagram-bare` / `.ed-curtain-panel`) + `MOBILE_TYPE_FLOOR_1080P` + `bouncy_funk` BGM + `shouzhuo-sfx` foley at `-14 LUFS`.

## Quick Self-Test
```bash
python3 scripts/smoke_test.py
```
