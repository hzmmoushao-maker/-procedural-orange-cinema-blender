# procedural-orange-cinema-blender

Original, script-driven **Blender 4.5+ True Micro-Voxel 3D × Bespoke 2D Editorial Stages × Script-Reactive Multi-Pose IP × 128 BPM Audio** visual explainer production skill.

## Two Core Pillars
1. **Strict Anti-Template Originality**: Every script invents its own fresh 3D micro-voxel world, physical metaphors, props, bespoke 48–64px pixel cast (`PixelCanvas`), creative First-5-Seconds Hook (3-way concept divergence), and script-reactive IP acting — **zero pre-baked demo scene templates**, zero "swap-text reskins".
2. **Single-Source Dual-Tier Rendering (`480p draft` -> `1080p master`)**: Author ONE Blender micro-voxel scene codebase controlled by `--tier`:
   - **`--tier draft` (Default)**: `854×480 @ 15fps` (`frame_step=2`), 4-sample ordinary pixel-3D preview powered by baked MagicaVoxel corner AO (~0.12–0.19s/f -> 60s full draft in ~2–3 min for rapid iteration & approval).
   - **`--tier master`**: Flip ONE flag after full draft sign-off -> `1920×1080 @ 30fps`, 16-sample × 2-step EEVEE Next Raytracing GI + GTAO + Optical Bloom + Tilt-Shift DOF + Shutter Motion Blur with zero rewrite or framing drift (`--tier ultra` for 24×4 hero showreels).

## Layout
- `SKILL.md` — Anti-Template Constitution, First-5s Hook Law, Dual-Tier 3-Stage Workflow
- `engine/voxel_engine.py` — Integer `VoxelGrid` (exposed-face culling + baked per-vertex corner AO), 3D voxel typography, dual-tier EEVEE Next renderer, AE speed-graph camera track
- `engine/voxel_primitives.py` — Pure atomic micro-voxel building blocks (walls, cutaway edges, windows, stairs, arches, trees, pipes, desks, bookshelves, open books, consoles, ramps, skyscrapers, shock rings — zero pre-baked demo layouts)
- `engine/pixel_cast_kit.py` — `PixelCanvas` bespoke 48–64px warm-ink sprite builder + character helpers & anti-tofu world signage generator
- `engine/stage2d_and_ip.py` — Composable 2D widgets (`draw_browser_card`, `draw_summary_card`, `draw_pixel_grid_panel`, `apply_25d_camera`), multi-pose rhythmic IP host, sharp pixel tags, and 4 speed-ramped wipes (`mosaic_blend`, `directional_wipe`, `iris_wipe`, `whip_slide_transition`)
- `scripts/audio_upbeat_mix.py` — 128 BPM synth-pop/marimba BGM + VO sidechain ducking + tactile foley (`-14.0 LUFS`)
- `scripts/key_ip_poses.py` — Clean green-screen chroma-key splitter + QA contact sheet for prop-free IP pose sheets
- `scripts/audit_voxel_cinema.py` — Technical QA verifier & safe `--promote-to` gate
- `scripts/smoke_test.py` — End-to-end automated verification (480p draft + 1080p master still + 2D primitives + audio + audit)
- `references/camera_playbook.md` — 5 First-5s Hook recipes & 10 creative 3D camera moves

## Quick Self-Test
```bash
python3 scripts/smoke_test.py
```
