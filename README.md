# procedural-orange-cinema-blender (`v3.2.0` — Film Cinematography × Editorial Monochrome UI Edition)

World-Scale Blender 4.5+ Micro-Voxel 3D × **True Film Cinematography (`CinemaDirectorRig`)** × **16:9 Editorial Monochrome UI & 6-Role Typography (`design_tokens.py`)** × Clean Safe-Bay 2D IP × 128 BPM Audio.

## Core Pillars (`v3.2.0`)
1. **True Film Cinematography Rig (`engine/cinema_camera.py` -> `CinemaDirectorRig`)**:
   - Exact **Cubic-Bezier Speed-Graph Curves** (`ease_in_out_cinema`, `slow_in_fast_out`, `fast_in_slow_out`, `dramatic_s_surge`, `weighted_steadicam`, `overshoot_settle`) — zero robotic left-right twitching!
   - **7 Real Film Shot Archetypes**: Decoupled Optical Rack Focus (`add_rack_focus_drift`), True Polar Crane Orbits (`add_orbit_arc`), Hitchcock Vertigo Dolly-Zoom (`add_dolly_zoom`), 3D Bezier Technocrane Reveals (`add_crane_reveal`), Curved Parallax Gallery Glides (`add_steadicam_parallax`), Portal Plunge & Match Emergence, with true orthonormal Camera Roll/Banking.
2. **16:9 Editorial Monochrome UI & 6-Role Typography (`engine/design_tokens.py` + `references/ui_system_16x9.md`)**:
   - **2 × 2 Orthogonal Palette**: Stark 0%-saturation `paper` (`#ECECEB` 48px fine grid) / `noir` (`#08090C` matte black) × switchable **`orange` (`#F25114`)** or **`klein` (`#0038FF`)** single accent — **zero yellow/gold/beige, zero macOS traffic-light dots, zero raw OS emojis**.
   - **6-Role Gallery Fonts + Automated `fontTools` Preflight (`assert_glyphs_covered`)**: `HouZunSongTi` (猴尊宋体) · `Smiley Sans` (得意黑) · `Glow Sans SC` (未来荧黑) · `Cochin Italic` · `DIN Condensed Bold` · `Baskerville` (+ 500px 6%-ink BG bleed) · `PT Mono`.
   - **Atomic 2.5D Focus & Micro-Motion**: Strong-brake optical focus entry (`blur 14→0px`), `ed-focus-dim` multi-window depth dimming, `Shot` `clip-path` document spotlight, `Ticker` single-word replacement, `0%` B&W `FallAway` + paper-multiply crimson `Stamp`, deterministic `SAFE_16X9` IP bays & restrained translucent cinema subtitles.
3. **World-Scale Horizons (`build_world_horizon`) & Ultra-Fine `vs=0.20` Architectural Cutaways**: Zero collapsed floating LEGO slabs or chunky Duplo blocks.
4. **Silky `480p @ 30fps` Motion-Blurred Draft -> One-Flag `1080p` Master**: Real 30fps + 2-step shutter motion blur + shallow DOF even in draft; one flag (`--tier master`) to 1080p EEVEE Next Raytracing GI + GTAO + Optical Bloom + AgX.
5. **Silent-Watch Storyboard Iron Law + Ruthless QA (`audit_voxel_cinema.py`)**: 100% mute-readable visual storytelling + automated visual/motion/audio audit.

## Quick Self-Test
```bash
python3 scripts/smoke_test.py
```
