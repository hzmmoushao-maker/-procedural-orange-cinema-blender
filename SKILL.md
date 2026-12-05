---
name: procedural-orange-cinema-blender
description: Direct, build, and render fast-paced knowledge-explainer and tech-story films combining Blender 4.5+ True Micro-Voxel 3D Dioramas (baked MagicaVoxel corner AO, EEVEE Next Raytracing GI, Optical Bloom, Tilt-Shift DOF, Shutter Motion Blur, 48-64px warm-ink pixel characters, 3D sculpted voxel typography) with 2D Warm Halftone Primary-Source Evidence Boards, 2D Side-View Pixel Conveyor Mini-Stages, 8-12 Prop-Free Multi-Pose Rhythmic IP Hosts, and 128 BPM Upbeat BGM + Foley (-14 LUFS). Uses a mandatory Single-Source Dual-Tier Pipeline — defaulting to fast 480p ordinary pixel-3D drafts (--tier draft) for rapid full-film iteration and approval, then flipping ONE flag (--tier master) for 1080p Blender EEVEE Next cinema final rendering with zero code rewrite or framing drift. Use whenever the user asks for a fast-paced voxel 3D + 2D pixel + multi-pose IP explainer film, MagicaVoxel/Blender miniature diorama storytelling, or dual-tier draft-to-Blender-master production from a script and voiceover.
---

# Procedural Orange Cinema — Blender Micro-Voxel Edition

Produce high-retention, fast-paced visual explainers by fusing **four tightly unified visual layers**:
1. **True Micro-Voxel 3D Miniature Worlds** (`engine/voxel_engine.py` + `engine/voxel_world_kits.py`) — built from thousands of integer micro-voxels with baked per-vertex corner crevice AO, organic per-voxel shade jitter, glowing emissive windows/cables, and sculpted 3D voxel lettering (ZERO flat smooth primitive slabs!).
2. **48–64px High-Craft Warm-Ink Pixel Cast** (`engine/pixel_cast_kit.py`) — chubby pixel stickman crowds, specialists (academic/executive/chef), and rounded-helmet CRT workshop robots with animated screens (`loading` / `> <` / `✓`).
3. **2D Warm Halftone Primary-Source Evidence Boards & 2D Side-View Pixel Stages** (`engine/stage2d_and_ip.py`) — real screenshots inside crisp browser frames with dual highlighter sweeps, unclipped foreground parallax summary cards, animated 2D pixel conveyor/verifier machines, and 3-stage 2.5D camera moves.
4. **8–12 Prop-Free Rhythmic IP Host + 128 BPM Upbeat Audio** (`scripts/key_ip_poses.py` + `scripts/audio_upbeat_mix.py`) — swapping poses every `1.5–2.6s` on exact voiceover clauses with 220ms squash-and-stretch entrance and 128 BPM rhythmic groove, backed by sidechain-ducked upbeat synth-pop/marimba BGM + synced tactile foley (`-14.0 LUFS / <= -1.0 dBTP`).

---

## Mandatory Core Law: Single-Source Dual-Tier Rendering (`480p draft` -> `1080p master`)

**NEVER** write a Three.js prototype and then rewrite the 3D worlds in Blender. Author **ONE** Blender micro-voxel scene script per 3D act, accepting `--tier {draft,master,ultra}` via `setup_eevee_tier()`:

- **Step A — ALWAYS Build & Iterate in `--tier draft` (Default `480p` Ordinary Pixel 3D)**:
  - `854×480` (16:9; responsive `360×480` for 3:4, `270×480` for 9:16), `frame_step=2` (`15fps` output matching exact VO wall-clock duration), `4` samples, Raytracing/GTAO/DOF/Bloom/Motion-Blur OFF.
  - Relies on our baked per-vertex Voxel Color + MagicaVoxel Corner AO, rendering a clean, crisp **ordinary pixel-3D** preview at **~0.12–0.19s/frame (~10×–20× faster than master!)**.
  - Render the **entire full-length film** (all 3D acts + 2D evidence boards + IP poses + pixel callouts + wipes + mastered VO/BGM/foley audio) in `draft` mode first, watch it end-to-end, and present it to the user for review & edits.
- **Step B — ONLY After Full Film Approval, Flip ONE Flag to `--tier master` (Blender 精渲)**:
  - Re-run the exact same approved scene scripts with `--tier master` (`1920×1080 @ 30fps`, `16` samples × `2` motion-blur steps, EEVEE Next Raytracing GI + Contact GTAO + Compositor Optical `BLOOM` + Tilt-Shift `DOF f/1.8–2.6` + Reflective Water). Use `--tier ultra` (`24×4`) only for short hero showreels.
  - Run the exact same compositor script with `--tier master`, audit with `scripts/audit_voxel_cinema.py --tier master --require-audio --promote-to ...`, watch the final MP4, and deliver!

---

## 3-Stage Production Workflow

### Stage 1 — Script Beat Alignment, Creative 3D Shot Plan & Asset Prep
1. **Never rewrite user voiceover copy.** Extract exact word/clause timestamps from the user's VO audio (Whisper / `words.json`) and align every visual action to spoken keywords.
2. **Design Creative 3D Cinematography** — read `references/camera_playbook.md` before writing a single shot!
   - Every 3D act MUST combine motivated spatial moves (`diorama_dive`, `low_angle_orbit`, `whip_orbit_compare`, `isometric_cutaway_glide`, `diagonal_chute_track`, `macro_bokeh_dip_and_crane`) with AE non-linear speed curves (`expo_long_tail`, `slow_fast_slow`, `long_tail_wave`) and curved `arc` vectors.
   - **Indoor scenes MUST use 45° isometric architectural cutaway framing (`lens: 48–68mm`)**, NEVER head-on wide flat walls.
   - **No top chapter progress bar** unless the user explicitly asks for one.
3. **Prepare Assets**:
   - Generate crisp 48–64px pixel cast & zero-tofu world textures via `engine/pixel_cast_kit.py`.
   - Ensure the IP host has **8–12 prop-free expressive poses** (welcome, eureka/point-up, shocked, shrug, point-side, fist-pump, cross-arms-no, jaw-drop, confused/headscratch, etc.). If generating new green-screen pose sheets, key and verify them with `scripts/key_ip_poses.py --qa-out ...` and inspect the QA sheet visually for zero green fringe.
   - Master the audio track via `scripts/audio_upbeat_mix.py` (`--bpm 128`, `--vo ...`, `--cues ...`).

### Stage 2 — Look-Dev Still Check + Full `480p` Ordinary Pixel-3D Draft (`--tier draft`)
1. **Quick Look-Dev Stills Check (6–8 key frames)**:
   - Render 1 key frame per major shot (`--mode stills --tier draft`, or `--tier master` on 2 hero frames if checking Bloom/DOF early) and inspect EVERY still visually via `read_file` to catch:
     - Tofu missing glyphs (`□`) on chalkboards/signs (always use `load_math_font()` for Greek/Math symbols and vector polygons for checkmarks/crosses!).
     - Wall textures buried behind closed `hollow=True` voxel boxes (ALWAYS use `grid.open_frame(...)` and mount texture planes cleanly in front!).
     - Cutaway foreground walls or monorail pylons blocking a character's face.
     - Camera cropping out 3D sculpted rooftop text or lower workstation consoles.
2. **Render Complete Full-Length `480p` Draft (`--tier draft --mode video`)**:
   - Render all 3D acts in `--tier draft` (`854×480 @ 15fps`).
   - Run the compositor (`engine/stage2d_and_ip.py` helpers: `VideoTimelineReader`, `MultiPoseIPHost`, `draw_pixel_tag`, `draw_metric_counter`, `draw_bottom_caption`, `render_evidence_board_frame`, `mosaic_blend`, `directional_wipe`) at `draft` resolution (`854×480`), mux `audio_master.wav`, and verify with `scripts/audit_voxel_cinema.py --tier draft --require-audio`.
   - **Watch the entire 480p draft MP4 yourself** via `read_file`, fix any timing/framing rough edges, then embed & present the 480p draft to the user for full-cut sign-off!

### Stage 3 — One-Flag `1080p` Blender Master Render (`--tier master`) & Delivery
1. Only after the user approves the 480p full draft (and any final edits are applied):
   - Re-render the exact same 3D scene scripts with `--tier master --mode video` (1080p @ 30fps EEVEE Next Raytracing + Optical Bloom + Tilt-Shift DOF + Shutter Motion Blur). Give the user a crisp milestone status update before launching long renders!
   - Re-run the compositor at `1920×1080 @ 30fps` + mux `audio_master.wav`.
2. Run final QA + promotion:
   ```bash
   python3 "<SKILL_ROOT>/scripts/audit_voxel_cinema.py" "<project>/film_master_draft.mp4" \
     --tier master --aspect 16:9 --require-audio \
     --promote-to "<project>/film_master_final.mp4"
   ```
3. **Watch the promoted final MP4 yourself** via `read_file` (transcode a temporary 540p copy ONLY if >90 MB) to verify zero visual glitches, zero clipping, crisp audio sync, and smooth transitions, then deliver with clickable absolute link and embedded video preview.

---

## Visual Style & Anti-Pitfall Constitution
- **Micro-Voxel Purity**: Never build walls, desks, machines, or towers from smooth untextured `BoxGeometry`/cubes. Always compile through `VoxelGrid` (`voxel_size` `0.20–0.25m`) with subtle per-voxel jitter and baked corner AO.
- **Unified Pixel UI Language**: Never paste rounded modern SaaS pills (`border-radius: 10px`) over a micro-voxel diorama. Always use `draw_pixel_tag()` (sharp dark `#161822` rectangular cards with thick vertical Blaze-Orange/Gold left accent bar and crisp hard pixel drop shadow) and `draw_bottom_caption()` (dark bar + orange `›` chevron).
- **Zero Static Stalls**: Even 2D warm halftone evidence boards MUST animate with `render_evidence_board_frame()`'s 3-stage push → crane-down → pull-back camera while keeping the left summary card unclipped in foreground parallax.
- **Zero Raw Hard Cuts**: Bridge act/world changes with `mosaic_blend()` (diagonal chunky pixel-block reveal) or `directional_wipe()` (Blaze-Orange leading-edge speed-ramped matte wipe).
- **Blender 4.5 Compositor API**: `CompositorNodeGlare` (`glare_type='BLOOM'`) uses input sockets (`inputs['Threshold']`, `inputs['Strength']`, `inputs['Size']`) — handled automatically inside `setup_eevee_tier()`.
- **Self-Test Verification**: Run `python3 "<SKILL_ROOT>/scripts/smoke_test.py"` whenever modifying engine modules to confirm 480p draft, 1080p master, 2D stage, 128 BPM audio, and QA audit all pass cleanly.
