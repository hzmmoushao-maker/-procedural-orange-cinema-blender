# procedural-orange-cinema-blender (`v3.4.0` — Warm Micro-Voxel Humanity × Monochrome 2.5D UI × Anti-Washout Lighting × `shouzhuo-sfx`)

World-Scale Blender 4.5+ Warm Architectural Micro-Voxel 3D × **True Film Cinematography (`CinemaDirectorRig`)** × **16:9 Editorial Monochrome 2.5D UI (`design_tokens.py`)** × **Anti-Washout Filmic Lighting (EEVEE Next / Cycles Metal GPU)** × **Expressive Physical Comedy & Safe-Bay IP** × **`shouzhuo-sfx` Motion-Synced Foley**.

## Core Pillars (`v3.4.0`)
1. **Warm Micro-Voxel Humanity + Anti-Washout Filmic Lighting (`engine/voxel_engine.py`)**:
   - Preserves warm limestone, walnut/oak wood, and sunlit `vs=0.20` architectural cutaways ("有人味") while disciplining stray background clutter so Blaze Orange (`#F25114`) stays the single hero focal accent.
   - `AgX - High Contrast` (`exposure=-0.08`, `bg_strength=0.24`), tight bloom (`threshold=1.38`), `emit_soft=0.85` (zero pink-peach orange bleaching), `glass_soft=0.32`, `place_2d_screen_in_3d(anti_glare=True)`, localized darkroom bay lighting (zero shadowless floodlights), and dual `--engine eevee` (`~1.3s/f` default full-film master) / `--engine cycles` (Apple Silicon Metal GPU + OIDN for hero stills/openers).
2. **True Film Cinematography & Expressive Acting (`engine/cinema_camera.py` + `references/camera_playbook.md`)**:
   - Exact **Cubic-Bezier Speed-Graph Curves** (`ease_in_out_cinema`, `slow_in_fast_out`, `fast_in_slow_out`, `dramatic_s_surge`, `weighted_steadicam`, `overshoot_settle`) + **7 Real Film Shot Archetypes** (Optical Rack Focus, Spherical Polar Orbits, `24→56mm` Vertigo Dolly-Zoom, 3D Bezier Cranes, Curved Parallax Glides, Portal Plunge/Emergence, true Camera Roll/Banking).
   - Physical comedy prop/character acting (squash-and-stretch, parabolic impacts, staggered wave entrances, active `peek_edge`/`scale_push`/`recoil_dodge` IP choreography) + long-form (`60–120s`) alternating **3D ↔ 2.5D** optical whip-pan rhythm.
3. **16:9 Editorial Monochrome 2.5D UI & 6-Role Typography (`engine/design_tokens.py` + `references/ui_system_16x9.md`)**:
   - **2 × 2 Orthogonal Palette**: Stark 0%-saturation `paper` (`#ECECEB` 48px fine grid) / `noir` (`#08090C` matte black) × switchable **`orange` (`#F25114`)** or **`klein` (`#0038FF`)** — zero yellow/gold/beige in 2D UI, zero macOS traffic-light dots, zero raw OS emojis.
   - **6-Role Gallery Fonts + `fontTools` Preflight (`assert_glyphs_covered`)**: `HouZunSongTi` · `Smiley Sans` · `Glow Sans SC` · `Cochin Italic` · `DIN Condensed Bold` · `Baskerville` (+ 500px 6%-ink BG bleed) · `PT Mono`.
   - **3D-Safe Overlays & Pitfall Guards**: `draw_frameless_tag(..., backdrop_veil=True)` for crisp readability over textured 3D scenes, `PIL LANCZOS` RGBA sprite scaling (zero `cv2.INTER_AREA` dark halos), deterministic `SAFE_16X9` IP bays with 3D framing clearance, and "Settle Still, Yet Alive" 2.5D pacing (`0` static stalls).
4. **3-Track Audio Mastering (`scripts/audio_upbeat_mix.py` + `shouzhuo-sfx`)**:
   - Stage 2B extracts frame-locked `actions.json` (`70–85%` `click`/`whoosh`/`type` skeleton + `<=25%` `select` milestones, `match_cut` peak-locked whips) via `shouzhuo-sfx`, mixed cleanly with verbatim VO + 128 BPM sidechain-ducked BGM at `-14 LUFS`.
5. **Silky `480p @ 30fps` Motion-Blurred Draft -> One-Flag `1080p` Master + Silent-Watch QA (`audit_voxel_cinema.py`)**.

## Quick Self-Test
```bash
python3 scripts/smoke_test.py
```
