---
name: procedural-orange-cinema-blender
description: Direct, invent, build, and render world-scale, film-grade 16:9 micro-voxel explainer movies in Blender 4.5+ × 2.5D Editorial Monochrome UI powered by CinemaDirectorRig (exact Cubic-Bezier Speed-Graph easing: ease_in_out_cinema, slow_in_fast_out, fast_in_slow_out, dramatic_s_surge; decoupled Optical Rack Focus, Polar Crane Orbits, Hitchcock Vertigo Dolly-Zoom, 3D Bezier Parallax Glides, and Camera Roll/Banking), warm-wood sunlit vs=0.20 architectural micro-voxel worlds with AgX High Contrast anti-washout lighting (dual EEVEE Next raytracing & Apple Silicon Cycles Metal GPU, anti-glare 2D-in-3D screens, pruned stray clutter), unified 2x2 Editorial Monochrome 2.5D UI (paper #ECECEB / noir #08090C × switchable Blaze Orange #F25114 or Klein Blue #0038FF, ZERO yellow/gold/beige in 2D UI, ZERO macOS dots, ZERO OS emojis, 6-Role Typography HouZunSongTi + Smiley Sans + Glow Sans SC + Cochin Italic + DIN Condensed Bold + Baskerville + PT Mono, fontTools glyph preflight, 16:9 Safe Zones & 3D IP-bay clearance, backdrop_veil 3D tags, makeFocus depth dimming & Shot spotlight), expressive physical comedy prop/IP acting, 30fps motion-blurred 480p drafts upgrading one-flag to 1080p masters, shouzhuo-sfx motion-synced foley, and 128 BPM -14 LUFS audio.
---

# Procedural Orange Cinema — Blender True Film Cinematography & Editorial Monochrome UI Engine (`v3.4.0`: Warm Micro-Voxel Humanity × Monochrome 2.5D UI × Anti-Washout Lighting × Expressive Acting × `shouzhuo-sfx`)

You are **directing a real 3D/2.5D visual explainer film**, NOT running an After Effects slide preset — NEVER unreadable on mute, NEVER collapsed floating LEGO slabs, NEVER crude chunky Duplo blocks, NEVER washed-out pale 3D lighting, NEVER disembodied 3D floating anime heads blocking the scene, NEVER cluttered random UI boxes/emojis/yellow tints, and NEVER robotic left-right twitching!

---

## THE 7 IRONCLAD ARCHITECTURAL LAWS (Engine-Enforced + Silent-Watch Verified!)

### LAW 0 — SILENT-WATCH STORYBOARD IRON LAW (静音可读性铁律 — 最高优先级!)
- **Before rendering ANY animation AND after rendering the final MP4**, inspect a 12–16 frame contact sheet **WITH SOUND OFF (静音审片)**:
  - Every `2–3s` beat MUST express its spoken sentence through an **unmistakable physical visual metaphor / icon / mechanical action** invented fresh for that script.
  - **STRICTLY BANNED**: Text-only billboards tilted 6°, abstract floating cubes with no clear meaning, or props/characters covering text or hero subjects!
- **NEVER cram 2D browser/software chaos into a dark cramped 3D tunnel**: For dense software/editorial/document beats, render a **clean `1920×1080` 2.5D HTML5/SVG editorial stage** styled strictly by **`engine/design_tokens.py`** (`paper #ECECEB` 48px silver-grey grid or `noir #08090C` matte black × switchable `orange #F25114` / `klein #0038FF`) with real Cubic-Bezier motion and optical focus dimming, and bridge seamlessly into/out of Blender 3D worlds!

### LAW 1 — ULTRA-FINE ARCHITECTURAL CUTAWAYS & WORLD-SCALE HORIZONS (禁止“坍缩浮岛”与“粗糙积木凉亭”!)
- **Interior Architectural Cutaways (preferred for studio/office/lab/hall scenes)**: Build enclosed ultra-fine **`voxel_size = 0.20` (5 voxels/m)** architectural rooms (`90–115 × 54–60 × 62–72` voxels) with striped cream vertical-ribbed walls, oak wainscoting & cornice moldings, sunlit cross-mullion windows, speckled sandy-cream tile floors, carved-railing oak mezzanines, and telephoto **`44–62mm`** miniature framing!
- **Exterior Worlds**: MUST call `build_world_horizon(palette_name=..., kind=..., clear_box=...)` (`city_horizon` | `sunlit_campus` | `interior_hall` | `ocean_harbor`) so ZERO floating LEGO slab edge or blank void can ever enter frame.
- **STRICTLY BANNED**: Wide-angle `22mm` chunky Duplo black-pillar gazebos or tiny 10m slabs floating in black/beige void!

### LAW 2 — CURATED 75/15/10 CINEMA COLOR HARMONY (`AgX` — 禁止花里胡哨彩虹塑料感!)
- `setup_eevee_tier()` enforces **`AgX` + `AgX - High Contrast`** (`exposure=-0.08`, `bg_strength=0.24`) and ships curated low-saturation palettes in `PALETTES` (`editorial_daylight`, `twilight_harbor`, `slate_atelier`, `golden_campus`).
- **Anti-Washout Filmic Lighting & Warm-Humanity Balance (`v3.4.0`)**:
  - **Preserve 3D Warmth & Humanity ("保留暖木微体素人味"), Prune Stray Clutter**: Keep warm limestone walls, rich walnut/oak wood, and natural diagonal sunlight in 3D architectural worlds (do NOT bleach default 3D rooms into sterile greyscale white models — monochrome 3D is optional only when explicitly requested). At the same time, discipline background props (books, tiles, lamps, minor characters) strictly to calm low-saturation wood/limestone/slate/charcoal tones so ONLY the hero Blaze Orange (`#F25114`) pops!
  - **NEVER** attach giant `use_shadow=False` wash floodlights (`>500W`); keep `bg_strength <= 0.25`. For darkroom/mezzanine recesses, pair shadow-casting key/fill with dedicated low-wattage localized bay/cabin lights so alcoves sculpt richly instead of crushing pure black.
  - Use `AgX - High Contrast` (`exposure -0.10..0.0`) so blacks stay grounded and highlights stay sculpted.
  - Keep `emit_soft <= 0.85` (never `>1.0` so AgX never bleaches Blaze Orange `#F25114` into pale pink-peach) and `emit_hot <= 1.55`; use `glass_soft=0.32` for sunlit/atrium architectural glass.
  - Keep `anti_glare=True` (default) on `place_2d_screen_in_3d()` and paint all 3D screen PNGs on **100% opaque backgrounds** (zero low-alpha RGBA fills) so 2D cards never double-expose, catch milky glare, or show premultiply black speckles.
  - Keep Bloom tight (`bloom_threshold >= 1.35`, `bloom_size <= 0.34`, `bloom_strength <= 0.10`).
  - **Dual-Engine Cost/Quality Rule**: Use anti-washout `--engine eevee` (`~1.3s/f` at 1080p, `gtao_distance=1.6, gtao_quality=0.75`) as default for full 30–120s masters; use `--engine cycles` (Apple Silicon **Metal GPU** + `OPENIMAGEDENOISE`, `~14.8s/f`) selectively for hero stills, covers, or short 5s showcase openers.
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
- **Expressive Physical Comedy & Prop Acting (`v3.4.0`, see `references/camera_playbook.md` §4)**: Never let 3D props sit rigid! Animate squash-and-stretch character reactions, parabolic prop impacts & slot bounces, staggered wave screen pop-ins, impact micro-shakes, and bold `24→56mm` Vertigo Dolly-Zoom climaxes.

### LAW 5 — ANTI-TEMPLATE ORIGINALITY + EXPRESSIVE 2D IP SAFE-BAY DISCIPLINE + DUAL-TIER RENDER
- **Anti-Template Originality**: Never reskin a previous demo's layout or props. Pitch **3 divergent First-5s Hook concepts** in Stage 1 and make Frame 1 (`t=0.0s`) an unforgettable, mute-readable visual hook! Never truncate the user's VO — for long scripts (`60–120s`), split into alternating **Warm 3D Micro-Voxel Acts ↔ Monochrome 2.5D Editorial UI Acts** bridged by 8-frame optical whips and render acts in parallel!
- **Expressive 1080p Foreground 2D IP Discipline & 3D Bay Clearance (禁止浮空大头挡画面 & 禁止暗边毛刺!)**:
  - Default to crisp 1080p foreground 2D IP acting (`MultiPoseIPHost`: expressive pose swaps every `2–3s`, actively mixing `corner`, `peek_edge`, `scale_push`, impact-timed `recoil_dodge`, and `draw_ip_emotion_vfx`) strictly inside `SAFE_16X9["ip_bay_left"]` / `["ip_bay_right"]`!
  - **3D Camera IP-Bay Clearance**: Frame Blender 3D cameras so the active IP corner has open floor/negative breathing space — NEVER let the IP host clip a 3D monitor corner or foreground plaque!
  - **PIL LANCZOS Only for RGBA Scaling**: Always resize transparent PNGs/IP sprites via `PIL Image.Resampling.LANCZOS` (built into `MultiPoseIPHost`) — NEVER `cv2.INTER_AREA` (prevents dark edge halos).
  - Only use `place_ip_in_3d_world()` if the sprite is a **full head-to-toe standing figure** placed cleanly ON TOP of solid open ground with zero clipping and zero occlusion of any background subject. **NEVER** place a disembodied peeking head floating mid-air in the center of a 3D corridor!
- **Dual-Tier Single-Source Pipeline**:
  - **`--tier draft` (DEFAULT)**: **`854×480 @ 30fps`** WITH **real 2-step shutter motion blur & shallow optical DOF** (`samples=4`, ~0.16s/f) so Rack Focus, Dolly-Zoom, and curved cranes look 100% silky even in draft!
  - **`--tier master` (FINAL)**: Flip ONE flag after approval -> **`1920×1080 @ 30fps`**, `16×2` EEVEE Next Raytracing GI + GTAO + Optical Bloom + AgX!

### LAW 6 — 16:9 EDITORIAL MONOCHROME UI, 6-ROLE TYPOGRAPHY & ZERO-TEMPLATE HYGIENE (`engine/design_tokens.py`)
- **Read `references/ui_system_16x9.md` before building ANY 2D card, 3D wall board, overlay tag, or subtitle!**
- **2 × 2 Orthogonal Monochrome Palette (`ZERO Yellow / ZERO Gold / ZERO Warm Beige` in 2D UI)**:
  - Surfaces (`data-surface`): **`paper` (`#ECECEB` 48px matte silver-grey fine grid + `#FFFFFF` cards + `#0C0D10` ink)** or **`noir` (`#08090C` full-bleed matte charcoal + pure `#FFFFFF` display text + ambient accent aura)**.
  - Switchable Single Accent (`data-accent`): **`orange` (`#F25114` Blaze Orange, default)** or **`klein` (`#0038FF` Klein Electric Blue)** — max ONE focal accent per beat; emergency crimson `#E61E2A` strictly for rejection stamps / critical system-crash beats.
- **Locked 6-Role Typography + Mandatory Glyph Preflight**:
  - `hero_title` (`HouZunSongTi` 猴尊宋体 + `+12%` optical scale + `0.35–0.45px` optical stroke) · `body_cn` (`Smiley Sans` 得意黑 pills/subtitles) · `ui_prose` (`Glow Sans SC` 未来荧黑 card body) · `index_num` (`Cochin Italic` `01.`) · `metric_num` (`DIN Condensed Bold` tall numbers) · `inline_en` (`Baskerville` + `480–520px` `6%`-ink BG bleed words) · `tag_mono` (`PT Mono` coordinate headers).
  - **ALWAYS call `design_tokens.assert_glyphs_covered({...})`** before rendering so `□` tofu glyphs fail fast!
- **Pure Hairline Discipline & Zero Visual Clutter**:
  - **1px architectural borders** (`1.5px` active focus), **ZERO 3–4px black cartoon outlines**, **ZERO macOS traffic-light dots** (use `PT Mono` headers), **ZERO raw OS emojis** (use `ICON_SVG` `1.75px` monochrome vectors or `0%` B&W archival photos in `10px` pure white square mats).
  - Use **`draw_frameless_tag()`** (Cochin Italic `01.` + HouZunSongTi) instead of bulky black header boxes — keep `backdrop_veil=False` on clean 2.5D canvases and enable **`backdrop_veil=True`** whenever overlaying tags on complex sunlit/wooden 3D scenes so contrast stays razor-clear! Use **`draw_bottom_caption()`** (restrained translucent Smiley Sans subtitle in `SAFE_16X9["subtitle_zone"]` — zero border/triangle).
- **Atomic 2.5D Focus & Micro-Motion Grammar (NOT Rigid Page Templates!)**:
  - Apply **AE strong-brake `cubic-bezier(0.22,0.9,0.28,1)` + `blur(14→0px)` optical focus entry**, **"Settle Still, Yet Alive"** (reading cards settle dead-still while staggered item illumination, Bezier packet/comet travel, and gentle micro-dolly guarantee `0` static stalls!), **`ed-focus-dim` multi-element depth dimming** (only the active spoken window/node stays 100% sharp!), **`Shot` `clip-path` full-page document spotlight**, **`Ticker` single-word replacement**, **`0%` B&W `FallAway` + paper-multiply crimson `Stamp` rejection**, and **solid-color `markerUnits="userSpaceOnUse"` diagram arrows**.
  - **Deterministic 16:9 Safe Zones (`SAFE_16X9`)**: Foreground IP stays strictly inside `ip_bay_left` (`x:24..340`) or `ip_bay_right` (`x:1580..1896`), hero content stays inside `stage_ip_right` / `stage_ip_left`, and subtitles stay centered in `subtitle_zone` (`x:340..1580, y:954..1052`) — guaranteed `0px` overlap!

---

## 3-Stage Production Workflow
1. **Stage 1 — Verbatim Timing, Original Visual Concept & Cinematography Blueprint**: Transcribe exact VO timestamps (never alter copy), pitch **3 genuinely divergent `0–5s` hooks & topic-native visual worlds** (zero recycling of past layouts!), choose the surface (`paper`/`noir` + matching 3D `PALETTES`) and single accent (`orange` `#F25114` or `klein` `#0038FF`), run `assert_glyphs_covered()` on all planned on-screen copy, and author a **Shot-by-Shot Film Camera Script** (`CinemaDirectorRig` archetypes, Cubic-Bezier speed curves, focal lengths, optical focus distances, camera roll).
2. **Stage 2 — Look-Dev Stills + Full `480p @ 30fps` Motion-Blurred Draft**: Render 6–8 Look-Dev stills first (inspect via `read_file` for ZERO void edges, ZERO rainbow clash, ZERO yellow/beige leak in 2D UI, ZERO macOS dots/OS emojis, ZERO tofu `□` glyphs, ZERO obstructed sightlines). Render full `480p @ 30fps` draft, composite clean 16:9 safe-bay IP + frameless tags + restrained translucent subtitles + 128 BPM `-14 LUFS` audio, pass `scripts/audit_voxel_cinema.py --tier draft --require-audio`, inspect 16-frame silent contact sheet AND watch end-to-end via `read_file`, then present to user!
   - **Stage 2B — Motion-Synced Foley (`shouzhuo-sfx`)**: Right after animation scripts (`world_act*.py` & `stage_act*.html`) are finalized and Look-Dev approved (BEFORE final audio mix), invoke global skill `shouzhuo-sfx` to extract exact action timestamps, `cubic-bezier` / `velocity_curve` envelopes, and `peak_at_sec` into `actions.json` (enforcing `70–85%` physical `click`/`whoosh`/`type` skeleton + `<=25%` `select` milestones, exact `match_cut` peak lock on 8-frame optical whips, `-12..-18 dB` under narration, `warnings == []`). Render `shouzhuo_sfx.wav` and combine all **3 tracks** (original VO + 128 BPM sidechain-ducked BGM + `shouzhuo_sfx.wav`) via `scripts/audio_upbeat_mix.py --sfx-wav shouzhuo_sfx.wav`!
3. **Stage 3 — One-Flag `1080p` Master Render**: Flip `--tier master` (and optionally `--engine cycles` for Apple Silicon Metal GPU path-traced masters), composite at 1080p, pass `audit_voxel_cinema.py --tier master --require-audio --promote-to ...`, watch final MP4 via `read_file`, and deliver.
