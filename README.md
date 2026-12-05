# procedural-orange-cinema-blender

Fast-paced **Blender 4.5+ True Micro-Voxel 3D × 2D Warm Halftone Evidence Board × Multi-Pose Rhythmic IP × 128 BPM Audio** visual explainer production skill.

## Signature Architecture: Single-Source Dual-Tier Rendering
Never write two separate 3D engines for preview vs final. Every 3D scene runs from **one single Blender micro-voxel codebase** controlled by `--tier`:

| Tier | Resolution & FPS | Engine Settings | Speed (Apple Silicon) | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| **`draft` (Default)** | **`854×480 @ 15fps`** (`frame_step=2`) | 4-sample EEVEE Next, Raytracing/DOF/Bloom/Motion-Blur OFF, baked MagicaVoxel corner AO + vertex colors | **~0.12–0.19s / frame** (~2–3 min per 60s full cut) | Ordinary pixel-3D fast iteration, camera timing, IP swaps & full-film review |
| **`master`** | **`1920×1080 @ 30fps`** (`frame_step=1`) | 16-sample EEVEE Next Raytracing GI + GTAO + Optical Bloom + Tilt-Shift DOF (`f/1.8–2.6`) + 2-step Shutter Motion Blur | ~1.5–1.9s / frame | Zero-rewrite cinema master render after full draft approval |
| **`ultra`** | **`1920×1080 @ 30fps`** | 24-sample × 4-step motion blur | ~2.3s / frame | Hero showreel final |

## Layout
- `SKILL.md` — Complete 3-stage director workflow, visual constitution, and anti-pitfall rules
- `engine/voxel_engine.py` — Integer `VoxelGrid` (exposed-face culling + baked per-vertex corner AO), 3D sculpted voxel typography, dual-tier EEVEE Next setup, AE speed-graph camera track
- `engine/voxel_world_kits.py` — Plug-and-play dioramas (Reflective Harbor Night City, 45° Isometric Cutaway Loft Studio, Stepped Conveyor Chute, Sculpted Robot Workstations, Erupting Data Skyscraper)
- `engine/pixel_cast_kit.py` — 48–64px warm-ink pixel art cast factory & anti-tofu world signage generator
- `engine/stage2d_and_ip.py` — 2D warm halftone primary-source evidence board (3-stage 2.5D camera + unclipped foreground card), 2D side-view pixel conveyor machine, 128 BPM multi-pose IP compositor, sharp pixel callouts, diagonal mosaic & directional wipes
- `scripts/audio_upbeat_mix.py` — 128 BPM synth-pop/marimba BGM + VO sidechain ducking + tactile foley (`-14.0 LUFS`)
- `scripts/key_ip_poses.py` — Clean green-screen chroma-key splitter for 8–12 prop-free IP pose sheets
- `scripts/audit_voxel_cinema.py` — Technical QA verifier & safe `--promote-to` gate
- `scripts/smoke_test.py` — End-to-end automated self-test (480p draft + 1080p master still + 2D stage + audio + audit)
- `references/camera_playbook.md` — 6 creative 3D cinematography recipes

## Quick Self-Test
```bash
python3 scripts/smoke_test.py
```
