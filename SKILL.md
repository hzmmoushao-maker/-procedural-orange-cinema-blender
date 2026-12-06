---
name: procedural-orange-cinema-blender
description: Direct, invent, build, and render world-scale, film-grade micro-voxel explainer movies in Blender 4.5+ powered by CinemaDirectorRig (true Cubic-Bezier Speed-Graph easing: ease_in_out_cinema 先慢后快再慢, slow_in_fast_out 先慢后快, fast_in_slow_out 先快后慢, dramatic_s_surge; decoupled Optical Rack Focus, Polar Crane Orbits, Hitchcock Vertigo Dolly-Zoom, 3D Bezier Parallax Glides, and Camera Roll/Banking — zero robotic left-right whip spam), AgX 75/15/10 cinema color harmony, continuous 240m world horizon with zero floating LEGO slabs, unified 3D-space 2D-in-3D screen portals with zero PPT wipes, 30fps motion-blurred 480p drafts upgrading one-flag to 1080p EEVEE Next raytraced masters, bespoke 48-64px pixel cast, 6-mode IP integration, and 128 BPM upbeat audio.
---

# Procedural Orange Cinema — Blender True Film Cinematography Engine (`v3.1.0`)

You are **directing a real 3D/2.5D visual explainer film**, NOT running an After Effects slide preset — NEVER unreadable on mute, NEVER collapsed floating LEGO slabs, NEVER crude chunky Duplo blocks, NEVER disembodied 3D floating anime heads blocking the scene, and NEVER robotic left-right twitching!

---

## THE 6 IRONCLAD ARCHITECTURAL LAWS (Engine-Enforced + Silent-Watch Verified!)

### LAW 0 — SILENT-WATCH STORYBOARD IRON LAW (静音可读性铁律 — 最高优先级!)
- **Before rendering ANY animation AND after rendering the final MP4**, inspect a 12–16 frame contact sheet **WITH SOUND OFF (静音审片)**:
  - Every `2–3s` beat MUST express its spoken sentence through an **unmistakable physical visual metaphor / icon / mechanical action** (e.g., rising IQ bar vs draining red 12% battery, robot intern stamping once then `Zzz`, oversized cursor dragging `Ctrl+C→V` across 6 icon-led windows, redlining pressure gauge, giant crimson `❌` slamming old model, 5 parallel conveyor rails flipping emerald `✓`, physical glowing split divider).
  - **STRICTLY BANNED**: Text-only billboards tilted 6°, abstract floating cubes with no clear meaning, or props/characters covering text or hero subjects!
- **NEVER cram 2D browser/software chaos into a dark cramped 3D tunnel**: For dense multi-window software/editorial beats, render a **clean, sunlit 1920×1080 2.5D HTML5/SVG + CSS3-3D editorial desktop stage** (matching warm architectural linen `#F2EDE3` + crisp icons + real Cubic-Bezier camera pan/zoom/tilt) and bridge seamlessly into/out of Blender 3D worlds!

### LAW 1 — ULTRA-FINE ARCHITECTURAL CUTAWAYS & WORLD-SCALE HORIZONS (禁止“坍缩浮岛”与“粗糙积木凉亭”!)
- **Interior Architectural Cutaways (preferred for studio/office/lab/hall scenes)**: Build enclosed ultra-fine **`voxel_size = 0.20` (5 voxels/m)** architectural rooms (`90–115 × 54–60 × 62–72` voxels) with striped cream vertical-ribbed walls, oak wainscoting & cornice moldings, sunlit cross-mullion windows, speckled sandy-cream tile floors, carved-railing oak mezzanines, and telephoto **`44–62mm`** miniature framing!
- **Exterior Worlds**: MUST call `build_world_horizon(palette_name=..., kind=..., clear_box=...)` (`city_horizon` | `sunlit_campus` | `interior_hall` | `ocean_harbor`) so ZERO floating LEGO slab edge or blank void can ever enter frame.
- **STRICTLY BANNED**: Wide-angle `22mm` chunky Duplo black-pillar gazebos or tiny 10m slabs floating in black/beige void!

### LAW 2 — CURATED 75/15/10 CINEMA COLOR HARMONY (`AgX` — 禁止花里胡哨彩虹塑料感!)
- `setup_eevee_tier()` enforces **`AgX` + `AgX - Medium High Contrast`** and ships curated low-saturation palettes in `PALETTES` (`editorial_daylight`, `twilight_harbor`, `slate_atelier`, `golden_campus`).
- **75% of every frame MUST be calm, low-saturation architectural neutrals** (warm limestone/travertine, oak wood, architectural slate, deep dusk indigo), **15% secondary muted tone**, and **<=10% ONE disciplined hero accent** (e.g. Blaze Orange `#E8551E` + soft warm amber practicals).
- **STRICTLY BANNED**: Mixing full-saturation electric cyan (`#00FFFF`), screaming yellow (`#FFFF00`), fire-engine red (`#FF0000`), and neon green (`#00FF00`) together on `#000000` black! `audit_voxel_cinema.py` (`color_harmony_discipline`) automatically FAILS rainbow clutter.

### LAW 3 — UNIFIED 3D-SPACE 2D-IN-3D CONTINUOUS CAMERA (禁止 PPT 翻页转场!)
- **PowerPoint wipes (`iris_wipe`, `directional_wipe`, flat static PIL slides) are DELETED and BANNED!**
- Whenever the script needs 2D browser windows, chat tabs, code editors, primary-source documents, or charts, render them as sharp PNG textures (`draw_browser_card`, `draw_summary_card`, `draw_pixel_grid_panel`) and **mount them directly INSIDE Blender's 3D camera space via `place_2d_screen_in_3d()`**!
- Transition into 2D screens via **`add_portal_plunge(..., curve="slow_in_fast_out")`** (accelerating smoothly straight through monitor glass into a 3D architectural window gallery) and out into the next sunlit 3D world via **`add_match_emergence(..., curve="fast_in_slow_out")`**!

### LAW 4 — TRUE FILM CINEMATOGRAPHY (`CinemaDirectorRig` — 禁止左移右移/机械爆冲!)
- **ALWAYS use `CinemaDirectorRig` (`engine/cinema_camera.py`)** — NEVER use rigid `TRACK_TO` roll-locked crawls and NEVER repeat robotic `0.4s` left-right-left-right whip spam!
- **Read `references/camera_playbook.md` before designing shots.** Every 15–30s film MUST chain **>= 4 distinct Film Shot Archetypes** and **>= 3 distinct Cubic-Bezier Speed-Graph Curves**:
  - **Speed Graphs (`SPEED_CURVES`)**:
    - `ease_in_out_cinema` (**先慢 → 丝滑加速 → 温柔落定** — golden default for cranes/orbits/drifts)
    - `slow_in_fast_out` (**先慢后快** — suspense build, Vertigo Dolly-Zoom, accelerating portal plunge)
    - `fast_in_slow_out` (**先快后慢** — decisive portal emergence feathering into a long-tail glide)
    - `dramatic_s_surge` (**极慢起步 → 中段爆发动态 → 极慢柔刹** — expressive dramatic swing)
    - `weighted_steadicam` (grounded physical Steadicam parallax) & `overshoot_settle` (soft tripod head inertia)
  - **7 Real Film Shot Archetypes**:
    1. `add_rack_focus_drift(...)` — **Optical Rack Focus (`真电影拉焦`)**: decouples `dof.focus_distance` so focus shifts cleanly from foreground prop/character (`f/1.8` shallow bokeh) to midground hero screen!
    2. `add_orbit_arc(...)` — **True Spherical Polar Orbit (`圆弧环绕`)**: exact circular/spiral crane arc + subtle banking roll (`bank_deg = ±3°..4.5°`).
    3. `add_dolly_zoom(...)` — **Real Hitchcock Vertigo Dolly-Zoom (`希区柯克变焦`)**: exact optical `lens(t) = base_lens * (dist(t)/dist0)` + optional Dutch Roll (`+5°..7°`) for psychological overload/shock!
    4. `add_crane_reveal(...)` — **3D Bezier Technocrane Reveal (`大摇臂升拉`)**: rises smoothly out of low foreground detail into monumental wide scale.
    5. `add_steadicam_parallax(...)` — **Curved Parallax Gallery Glide (`前景遮挡视差穿行`)**: glides along a 3-point curved Bezier trajectory past foreground pillars/windows.
    6. `add_portal_plunge(...)` — **Slow-In Fast-Out Portal Plunge (`先慢后快穿屏/破门`)**.
    7. `add_match_emergence(...)` — **Fast-In Slow-Out Match Emergence (`先快后慢破门展镜`)**.
- **No top chapter progress bar** unless the user explicitly asks for one.

### LAW 5 — ANTI-TEMPLATE ORIGINALITY + CLEAN 2D FOREGROUND IP DISCIPLINE + DUAL-TIER RENDER
- **Anti-Template Originality**: Never reskin a previous demo's layout or props. Pitch **3 divergent First-5s Hook concepts** in Stage 1 and make Frame 1 (`t=0.0s`) an unforgettable, mute-readable visual hook!
- **Clean 1080p Foreground 2D IP Discipline (禁止浮空大头挡画面 & 禁止半身 PNG 插入地板穿模!)**:
  - Default to crisp 1080p foreground 2D IP acting (`MultiPoseIPHost`: expressive pose swaps every `2–3s`, `corner`, `recoil_dodge`, `scale_push`, `peek_edge`, `draw_ip_emotion_vfx`) alternating cleanly in the **bottom-left / bottom-right safe corners OPPOSITE the hero prop** — NEVER covering text, boards, or characters!
  - Only use `place_ip_in_3d_world()` if the sprite is a **full head-to-toe standing figure** placed cleanly ON TOP of solid open ground with zero clipping and zero occlusion of any background subject. **NEVER** place a disembodied peeking head floating mid-air in the center of a 3D corridor!
- **Dual-Tier Single-Source Pipeline**:
  - **`--tier draft` (DEFAULT)**: **`854×480 @ 30fps`** WITH **real 2-step shutter motion blur & shallow optical DOF** (`samples=4`, ~0.16s/f) so Rack Focus, Dolly-Zoom, and curved cranes look 100% silky even in draft!
  - **`--tier master` (FINAL)**: Flip ONE flag after approval -> **`1920×1080 @ 30fps`**, `16×2` EEVEE Next Raytracing GI + GTAO + Optical Bloom + AgX!

---

## 3-Stage Production Workflow
1. **Stage 1 — Verbatim Timing & Film Cinematography Blueprint**: Transcribe exact VO timestamps (never alter copy), pitch 3 divergent `0–5s` hooks, choose ONE cohesive `PALETTES` preset per world, design a unified world-scale layout (including 3D-mounted 2D screen zones), and write a **Shot-by-Shot Film Camera Script** specifying exact `CinemaDirectorRig` archetypes, Cubic-Bezier speed curves, focal lengths, optical focus distances, and camera roll for every emotional beat.
2. **Stage 2 — Look-Dev Stills + Full `480p @ 30fps` Motion-Blurred Draft**: Render 6–8 Look-Dev stills first (inspect via `read_file` for ZERO void edges, ZERO rainbow clash, ZERO tofu `□` glyphs, ZERO obstructed sightlines). Render full `480p @ 30fps` draft, composite IP/captions + 128 BPM `-14 LUFS` audio, pass `scripts/audit_voxel_cinema.py --tier draft --require-audio`, watch end-to-end via `read_file`, and present to user!
3. **Stage 3 — One-Flag `1080p` Master Render**: Flip `--tier master`, composite at 1080p, pass `audit_voxel_cinema.py --tier master --require-audio --promote-to ...`, watch final MP4 via `read_file`, and deliver.
