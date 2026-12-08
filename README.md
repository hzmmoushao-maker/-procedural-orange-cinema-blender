# procedural-orange-cinema-blender (`v6.0.0` — All-in-One 4-Scene Director × Disney-12 2.5D Camera × Early Browser Storyboard)

All-in-One 16:9 Cinema Explainer Engine intelligently directing **4 Scene Families** — **(1) Light Paper 2.5D**, **(2) Dark Noir 2.5D**, **(3) Blender 4.5+ Micro-Voxel 3D**, and **(4) Video Background Scenes (`yt-dlp` real promos/keynotes + Gemini Ultra Flow / Omni 1.2 Flash AI videos w/ 2D overlays)** — gated by an **Early 2D-First Full-Screen Browser Storyboard BEFORE 3D modeling**.

## Core Pillars (`v6.0.0`)
1. **4-Scene Intelligent Director + Early 2D-First Browser Storyboard (`scripts/build_storyboard_board.py --open` + `scripts/fetch_video_clip.py`)**:
   - Stage 1 outputs ONE complete 4-Scene Production Plan (zero shallow A/B/C quizzes) + explicit **9-Point Pro Animation Standards** declaration + standardized asset paths (`assets/video_real/`, `assets/video_ai/`, `assets/props_2d/`, `assets/ip_custom/`).
   - Stage 2 builds **real 2D keyframes first** while marking 3D acts as `3d_plan` blueprint cards (zero wasted Blender tokens before approval!) and Video acts with `yt-dlp` previews or **one-click copyable Flow / Omni 1.2 Flash prompts**, delivered as a full-screen browser HTML (`1680px` canvas, 4-scene filter bar, `390px` phone toggle, Lightbox).
2. **Same-Color Continuous Camera vs Cross-Scene Designed Transitions (`engine/camera_25d.js` + `engine/stage2d_and_ip.py`)**:
   - **Same color family = ONE continuous camera** (ZERO PPT page swaps or whip-jumps between same-color slides!): explicit **Shot Sizes (`WIDE` / `MEDIUM` / `MEDIUM_CLOSE` / `CLOSEUP` / `EXTREME_CLOSE`)** + **`addFocusZoom()`** (push tight onto what's currently spoken!) + automatic **Velocity Shutter Motion Blur** + **3-Layer Z-DOF Parallax & Optical Rack Focus**!
   - **Cross color / cross dimension (`Paper ↔ Noir ↔ 3D ↔ Video`)**: high-tension **`mask_wipe_transition()`**, **`morph_zoom_transition()`**, **`optical_whip_bridge()`**, Match Cuts, and J-cut/L-cut audio breath!
3. **Disney-12 2.5D Motion Craft + Anti-Pure-Text Visual Props (`engine/kinetic_type.js` + `assets/props_2d/`)**:
   - `applyAnticipationPop()` (wind-up squash -> launch -> overshoot), `applyFollowThroughGroup()` (overlapping child lag), `applyMaskSlide()` (with motion blur), `applyPopStamp()`, `applyHighlightSweep()`, `applyOdometer()`; pairs 2D beats with tactile visual props + blurred fg/bg depth props (`<=30%` boxed cards).
4. **Free Z-Layer Auto-LipSync White-Hair IP + Sightline-Verified 3D + `0–10s` Kinetic Hook QA**:
   - Free Z-layer spatial IP (`engine/stage_ip_bridge.js`), automatic custom `2×2` pose lip-sync calibration (`scripts/key_ip_poses.py`), `CinemaDirectorRig.bake(audit_sightlines=True, strict_sightlines=True)`, Frame-1 motion-blur shutter fix (`motion_blur_position="START"`), `audit_voxel_cinema.py` 6/6 (`opening_hook_impact` gate), `shouzhuo-sfx` + `-14 LUFS` `bouncy_funk` audio.

## Quick Self-Test
```bash
python3 scripts/smoke_test.py
```
