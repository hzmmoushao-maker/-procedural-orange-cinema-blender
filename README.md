# procedural-orange-cinema-blender (`v7.0.0` — Zero-Band-Aid Hard-Gated 4-Scene Cinema Engine)

All-in-One 16:9 Cinema Explainer Engine directing **4 Scene Families** — **(1) Blender 4.5+ Micro-Voxel 3D (Mandatory `0–10s` High-Tension Hook)**, **(2) Light Paper 2.5D**, **(3) Dark Noir 2.5D**, and **(4) Video Background Scenes (`yt-dlp` real promos/keynotes + IP-Style-Locked Dynamic-Camera Flow Omni 1.2 Flash I2V)** — enforced by **executable engine primitives and automated compiler/auditor gates** instead of soft prompt wishes.

## Core Architectural Pillars (`v7.0.0`)
1. **3D Bounding-Box Auto-Framing & Frustum Gate (`engine/cinema_camera.py`)**:
   - `rig.add_frame_subject()` & `rig.add_follow_object()` compute exact pinhole framing & subtitle-safe vertical offsets from Blender's real evaluated world-space bounding boxes (zero blind coordinate guessing!).
   - `rig.audit_subject_framing(strict=True)` projects all 8 hero corners via `world_to_camera_view` and hard-blocks clipped, off-screen, or subtitle-buried 3D subjects BEFORE rendering (paired with `audit_sightlines(strict=True)`!).
2. **True Spatial 2.5D Cinematography + Pre-Render Hard Gate (`engine/camera_25d.js` + `scripts/audit_stage_25d.py`)**:
   - Kills 1D horizontal PPT conveyor slides with 6 spatial primitives: **`addZCorridorDive`**, **`addOcclusionWipe`**, **`addShotSizePunch`**, **`addCraneVertical`**, **`addDiagonalArc`**, **`addRackFocusBeat`**.
   - `scripts/audit_stage_25d.py` runs in headless Chrome BEFORE rendering and enforces 5/5 hard gates: `anti_conveyor_pan`, `real_depth_rack_focus`, `ip_free_no_static_stalls` (hides IP & subtitles!), `zero_early_spoiler`, and `storyboard_contract_match`!
3. **Word-Locked Zero-Spoiler Timing (`scripts/build_word_index.py` + `engine/word_sync.js` + `engine/kinetic_type.js`)**:
   - Compiles `transcript_raw.json` into `build/word_timeline.js`; `WordSync.start()` + `WordSync.gateVisibility()` / `KineticType` strictly keep elements hidden until their exact spoken word arrives (zero premature leaks!).
4. **Dual-Channel IP-Masked Static Stall QA (`scripts/audit_voxel_cinema.py` 7/7)**:
   - Masks out IP host bays & bottom subtitle strips to block BOTH 2.0s hard freezes AND 3.0s low-frequency structural stagnation (even with micro-drift cheats!). IP lip-sync/pose swaps never excuse a frozen canvas.
5. **Dynamic-Camera Flow AI Video + Minimal Obsidian Frosted-Glass Storyboard (`scripts/build_storyboard_board.py --open`)**:
   - Bans static/locked-off AI camera prompts (auto-warned on card!); enforces IP-style-locked hand-drawn cel-shaded 16:9 first-frame conditioning plates + dynamic FPV/crane/orbit Omni 1.2 Flash I2V prompts.
   - Calm obsidian monochrome glass UI (`#0d0e0e`, floating capsule nav `故事板 / 资产库 / 工艺规范`, proportional timeline ribbon, visual-first 16:9 gallery, slide-out frosted Inspector Drawer).

## Quick Self-Test
```bash
python3 scripts/smoke_test.py
```
