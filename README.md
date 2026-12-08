# procedural-orange-cinema-blender (`v6.1.0` — Visual-First 4-Scene Director × Mandatory 3D Hook × IP-Style-Locked Omni 1.2 Flash I2V)

All-in-One 16:9 Cinema Explainer Engine intelligently directing **4 Scene Families** — **(1) Blender 4.5+ Micro-Voxel 3D (Mandatory `0–10s` High-Tension Opening Hook)**, **(2) Light Paper 2.5D**, **(3) Dark Noir 2.5D**, and **(4) Video Background Scenes (`yt-dlp` real promos/keynotes + IP-Style-Locked Hand-Drawn Cel-Shaded 16:9 First-Frame Conditioning Plates & Omni 1.2 Flash I2V)** — driven by ONE evolving **Visual-First Full-Screen Browser Storyboard** (`Step 1 Architecture & Asset Split` → `Step 2 Real Static Visuals & AI Ref Plates` → `Step 3 3D Build & Render`).

## Core Pillars (`v6.1.0`)
1. **Visual-First Step 1 -> Step 2 Evolving Browser Storyboard (`scripts/build_storyboard_board.py --open`)**:
   - **ZERO Pure-Text Stage 1 Walls**: Step 1 immediately opens a full-screen browser board (`stage: "step1_blueprint"`, `1680px` wide) enforcing **One Row = One Scene = One Modality** — showing verbatim `script_text`, explicit modality, active **9-Point Pro Animation Standards**, and per-scene Asset Inventory tagged `🟢 ready` (with thumbnails!) / `🟡 to_generate` / `🔵 to_fetch` / `🟣 user_drop` **BEFORE burning 3D modeling or bulk image-gen tokens**.
   - **Step 2 Real Visual Fill (`stage: "step2_visuals"`)**: Updates the SAME HTML board with real 2D keyframes, auto-lip-synced `2×2` custom IP (`qa_lipsync.png`), tactile `assets/props_2d/`, `yt-dlp` real-video previews, and **side-by-side 16:9 AI First-Frame Ref Plates + one-click copyable Omni 1.2 Flash I2V prompts**.
2. **Mandatory High-Tension 3D `0–10s` Opening Hook + IP-Style-Locked `video_ai` (`assets/video_ai/ref_frames/`)**:
   - `SCENE 01` (`0–10s`, `is_hook: true`) MUST always be a high-tension Blender 3D cinema opener with immediate `0.0s` kinetic camera push/whip/orbit/dolly-zoom (never a flat 2D opening!).
   - Photoreal live-action is strictly reserved for `video_real` (`yt-dlp`/local official footage). ALL `video_ai` clips lock to the **hand-drawn dark-ink cel-shaded style of the white-hair IP** (`#2A1A17` ink linework + flat cel colors), ship with a mandatory `1920×1080` first-frame conditioning plate, and use crisp motion-first **Omni 1.2 Flash I2V prompts**!
3. **Same-Color Continuous Camera vs Cross-Scene Designed Transitions (`engine/camera_25d.js` + `engine/stage2d_and_ip.py`)**:
   - **Same color family = ONE continuous camera** (ZERO PPT page swaps!): explicit **Shot Sizes (`WIDE`..`EXTREME_CLOSE`)** + **`addFocusZoom()`** + automatic **Velocity Shutter Motion Blur** + **3-Layer Z-DOF Parallax & Optical Rack Focus**!
   - **Cross color / cross dimension (`Paper ↔ Noir ↔ 3D ↔ Video`)**: high-tension **`mask_wipe_transition()`**, **`morph_zoom_transition()`**, **`optical_whip_bridge()`**, Match Cuts, and J-cut/L-cut audio breath!
4. **Disney-12 2.5D Motion Craft + Free Z-Layer Auto-LipSync IP + Sightline-Verified 3D + `0–10s` Hook QA**:
   - `applyAnticipationPop()`, `applyFollowThroughGroup()`, `applyMaskSlide()`, tactile `assets/props_2d/` (`<=30%` boxed cards), free Z-layer spatial IP (`engine/stage_ip_bridge.js`), `key_ip_poses.py` auto-mouth calibration, `CinemaDirectorRig.bake(audit_sightlines=True, strict_sightlines=True)`, `motion_blur_position="START"`, `audit_voxel_cinema.py` 6/6 (`opening_hook_impact`), `shouzhuo-sfx` + `-14 LUFS` `bouncy_funk` audio.

## Quick Self-Test
```bash
python3 scripts/smoke_test.py
```
