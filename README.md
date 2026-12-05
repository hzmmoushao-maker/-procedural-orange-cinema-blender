# procedural-orange-cinema-blender (`v3.0.0` — True Film Cinematography Edition)

World-Scale Blender 4.5+ Micro-Voxel 3D × **True Film Cinematography (`CinemaDirectorRig`)** × Unified 3D-Space 2D Screen Portals × 6-Mode IP × 128 BPM Audio.

## What Makes `v3.0.0` Real Cinema (Zero Robotic Whip Spam, Zero PPT, Zero Void)
1. **True Film Cinematography Rig (`engine/cinema_camera.py` -> `CinemaDirectorRig`)**:
   - Exact **Cubic-Bezier Speed-Graph Curves** (`ease_in_out_cinema` 先慢后快再慢, `slow_in_fast_out` 先慢后快, `fast_in_slow_out` 先快后慢, `dramatic_s_surge`, `weighted_steadicam`, `overshoot_settle`) — **ZERO** robotic left-right twitching or monotonous 0.4s whip-spam!
   - **7 Real Film Shot Archetypes**: Decoupled **Optical Rack Focus** (`add_rack_focus_drift`), **True Polar Crane Orbits** (`add_orbit_arc`), **Hitchcock Vertigo Dolly-Zoom** (`add_dolly_zoom`), **3D Bezier Technocrane Reveals** (`add_crane_reveal`), **Curved Parallax Gallery Glides** (`add_steadicam_parallax`), **Slow-In Fast-Out Portal Plunge** (`add_portal_plunge`), and **Fast-In Slow-Out Match Emergence** (`add_match_emergence`).
   - **True Orthonormal Camera Roll & Banking**: Replaces rigid `TRACK_TO` roll-lock so cranes gently bank into turns (`±3°–4.5°`) and climaxes can deploy expressive Dutch Tilt (`+6°`).
2. **World-Scale Horizon (`build_world_horizon`)**: 240m textured ground/water + 360° perimeter distant skyline/campus/hall + sky gradient + `clear_box` corridor guard — **zero collapsed floating LEGO slabs**.
3. **Filmic `AgX` + Curated 75/15/10 Palettes (`PALETTES`)**: Low-saturation architectural neutrals + ONE disciplined accent — **zero garish rainbow neon plastic**.
4. **Unified 3D-Space 2D↔3D Portals (`place_2d_screen_in_3d`)**: 2D UI screens & documents mount directly inside Blender's 3D world — **all PowerPoint wipes deleted**.
5. **Silky `480p @ 30fps` Motion-Blurred Draft -> One-Flag `1080p` Master**: Real 30fps + 2-step shutter motion blur + shallow DOF even in draft (`~0.16s/frame`), one flag (`--tier master`) to 1080p EEVEE Next Raytracing GI + GTAO + Optical Bloom.
6. **Ruthless QA (`audit_voxel_cinema.py`)**: Mechanically enforces `fps_30_fluid`, `no_void_collapse`, `color_harmony_discipline`, `cinema_easing_dynamics` (true speed-graph variation), `no_static_stalls`, and `no_aimless_pingpong`.

## Quick Self-Test
```bash
python3 scripts/smoke_test.py
```
