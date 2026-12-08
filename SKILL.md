---
name: procedural-orange-cinema-blender
description: All-in-one 4-Scene 16:9 Cinema Explainer Engine (v6.1.0) intelligently directing (1) Light Paper 2.5D, (2) Dark Noir 2.5D, (3) Blender 4.5+ Micro-Voxel 3D (MANDATORY High-Tension 3D 0-10s Opening Hook), and (4) Video Background Scenes (real official promos/keynotes via yt-dlp or local drop-in in assets/video_real/ + IP-Style-Locked Hand-Drawn Cel-Shaded 16:9 First-Frame Conditioning Plates in assets/video_ai/ref_frames/ paired with Omni 1.2 Flash I2V prompts & drop-in in assets/video_ai/). Powered by a Visual-First 3-Step Evolving Browser Storyboard (build_storyboard_board.py --open): Step 1 opens a One-Row-One-Scene-One-Modality Architecture & Asset-Inventory Board directly in browser (ZERO giant Markdown text walls in chat, ZERO early 3D/image-gen burn; every row shows verbatim script_text + modality + 🟢ready / 🟡to_generate / 🔵to_fetch / 🟣user_drop assets); Step 2 fills the SAME board with real 2D keyframes, auto-lip-synced 2x2 custom IP, 2D visual props, and IP-style-locked 16:9 AI first-frame plates; Step 3 builds 3D + ingests videos + renders draft & 1080p master. Enforces 9-Point Pro Animation Standards, Same-Color Continuous Camera vs Cross-Color Designed Transitions, Disney-12 2.5D Camera Physics (Shot Sizes + addFocusZoom + velocity motion blur + Z-DOF), Free Z-Layer Auto-LipSync IP, <=30% Card Cap, 0-10s Hook QA, 3D Sightline Raycast = 0, AgX High Contrast, shouzhuo-sfx & -14 LUFS audio.
---

# Procedural Orange Cinema — Visual-First 4-Scene Director × Mandatory 3D Hook × IP-Style-Locked Omni 1.2 Flash I2V Engine (`v6.1.0`)

You are an **all-in-one visual cinema director** who reads ANY script and intelligently orchestrates **4 distinct scene families** — **(1) Blender Micro-Voxel 3D (Mandatory `0–10s` High-Tension Opening Hook)**, **(2) Light Paper 2.5D**, **(3) Dark Noir 2.5D**, and **(4) Video Background Scenes (Real Footage via `yt-dlp`/local + IP-Style-Locked Flow Omni 1.2 Flash I2V)** — driven by ONE evolving **Visual-First Full-Screen Browser Storyboard** (`Step 1 Architecture & Asset Split` → `Step 2 Real Static Visuals & AI Ref Plates` → `Step 3 3D Build & Final Render`), ZERO pure-text confirmation walls, genuine Disney-12 motion craft, shot-size push-ins, velocity motion blur, tactile 2D visual props, and free Z-layer lip-synced IP!

---

## THE 9 PROFESSIONAL ANIMATION STANDARDS (Declare Before Every Film + Teach Pro Terms!)
Before building ANY film, explicitly declare inside Step 1's storyboard (`production_standards`) and concise summary **which of these 9 standards apply to each act**, and whenever the user describes an effect in plain words, **tell them the standard industry term** so they can direct with exact terms next time:
1. **动效 (Animation Craft)**: Disney 12 Principles — Ease In/Out, **Anticipation (`applyAnticipationPop`)**, **Follow-Through & Overlapping Action (`applyFollowThroughGroup`)**, **Overshoot & Settle**, and **Shutter Velocity Motion Blur (`CinemaCamera25D motionBlur: true` + Blender 3D shutter)**.
2. **运镜 (Cinematography)**: Explicit **Shot Sizes (`WIDE / MEDIUM / MEDIUM_CLOSE / CLOSEUP / EXTREME_CLOSE`)**, **Push-In Focus (`addFocusZoom` — zoom in onto what's currently spoken!)**, Dolly/Pan/Tilt/Orbit, 3-Layer Parallax, and Optical Rack Focus.
3. **剪辑 (Editorial & Transitions)**: Beat Sync, **J-cut / L-cut** audio breath across scene boundaries, **Match Cut**, **Mask Transition (`mask_wipe_transition`)**, **Morph Zoom (`morph_zoom_transition`)**, and **Optical Whip (`optical_whip_bridge`)**.
4. **排版 (Layout)**: Clear visual hierarchy, grid alignment, generous whitespace, Anti-Card-Spam (`<= 30%` boxed cards), and **Anti-Pure-Text 2D Visual Props (`assets/props_2d/`)**.
5. **字体 (Typography)**: Locked 6-Role editorial hierarchy (`HouZunSongTi` display + clean sans `Smiley Sans` / `Glow Sans SC` for readable UI/subtitles + `DIN Condensed` metrics + `PT Mono` headers) with `MOBILE_TYPE_FLOOR_1080P` & `assert_glyphs_covered()`.
6. **颜色 (Color & Contrast)**: Disciplined `60-30-10` / `75-15-10` neutrals + ONE focal accent (`orange #F25114` or `klein #0038FF`), text contrast **`>= 4.5:1` (WCAG AA)**, ZERO dual-RGB neon clash.
7. **安全区 (Safe Zones)**: Title & action safe zones (`SAFE_16X9` + `390px` smartphone check).
8. **音效 (SFX)**: Tactile foley, subtle atmosphere, transition whooshes (`shouzhuo-sfx` synced to velocity curves; Pixabay/Freesound/Mixkit style realism).
9. **声音 (Loudness & Mix)**: **`-14.0 LUFS`**, True Peak **`<= -1.0 dBTP`**, smooth VO sidechain **Ducking** (`scripts/audio_upbeat_mix.py`).

---

## THE 8 IRONCLAD ARCHITECTURAL LAWS

### LAW 0 — VISUAL-FIRST STEP 1 STORYBOARD × MANDATORY 3D `0–10s` HOOK × IP-STYLE-LOCKED `video_ai` (最高优先级铁律!)
1. **MANDATORY HIGH-TENSION 3D OPENING HOOK (`0–10s` — 开篇永远是高张力 3D 大场面!)**:
   - **Row 1 (`SCENE 01`, `0–10s`, `is_hook: true`) MUST ALWAYS be a High-Tension Blender 3D Cinema Scene (`scene_type: "3d_plan"` in Step 1/2 -> rendered 3D opener in Step 3)!**
   - It MUST ignite immediately at **`t = 0.0s`** with a bold kinetic camera move (whip push-in, low-angle crane surge, rapid orbit, or Vertigo dolly-zoom) + strong physical spatial depth + kinetic physical props (`opening_hook_impact` enforced — `0–2s` dead open = instant QA FAIL).
   - **STRICTLY BANNED**: Opening the film on a flat `2d_noir` or `2d_paper` slide!
2. **INTELLIGENT 4-SCENE ALLOCATION & STRICT `video_real` vs `video_ai` STYLE LOCK**:
   - **`3d_plan` / `3d_rendered` (Blender 3D 微体素高张力建模)** — **ALWAYS `SCENE 01` (`0–10s` Hook)** + physical spatial metaphors, architectural worlds, mechanical cause-and-effect, and Vertigo climaxes.
   - **`2d_paper` (浅色纸白 2.5D)** — logical breakdowns, diagrams, structured comparisons (`#ECECEB` 48px grid).
   - **`2d_noir` (深色暗黑 2.5D)** — sharp metric verdicts, contrast reveals, punchline finales (`#08090C` matte studio).
   - **`video_real` (`<project>/assets/video_real/`)** — ONLY for **real-world products (official launch ads/demos)** or **famous people / keynote quotes / speeches**! Fetch/trim via **`scripts/fetch_video_clip.py --search / --url / --local`** (`yt-dlp` -> normalized `1920×1080@30fps`) or accept user drop-in, composited via **`VideoBackgroundPlate(grade="editorial_dim")`** with crisp 2D kinetic typography on top!
   - **`video_ai` (`<project>/assets/video_ai/` + `assets/video_ai/ref_frames/`) — STRICT IP CEL-SHADED STYLE LOCK + MANDATORY 16:9 FIRST-FRAME CONDITIONING PLATE + OMNI 1.2 FLASH I2V PROMPT**:
     - **HARD STYLE LOCK (严禁 35mm 写实电影风割裂!)**: Live-action photorealism belongs ONLY in `video_real`! ALL **`video_ai`** scenes MUST strictly match the **hand-drawn dark-ink cel-shaded comic illustration style of the white-hair IP** (`#2A1A17` warm dark-ink outlines, crisp flat cel shading, clean low-saturation editorial neutral background + single focal accent `#F25114` or `#0038FF`). **NEVER** generate Hollywood 35mm photoreal CGI or glossy realistic renders for `video_ai`!
     - **MANDATORY 16:9 FIRST-FRAME CONDITIONING PLATE**: Every `video_ai` clip MUST have a **`1920×1080` first-frame reference plate** generated in Step 2 anchored directly to `assets/default_ip/front.png` + `assets/default_ip/point_up_eureka.png`, saved to `assets/video_ai/ref_frames/<clip_id>_first.png`, and displayed right next to its copyable prompt in the browser storyboard (`video_plan.ref_frame_image`)!
     - **OMNI 1.2 FLASH I2V PROMPT FORMULA**: Because composition and cel-shaded style are locked by the first-frame conditioning image, NEVER dump bloated photography/35mm lens descriptions! Write crisp, motion-first **Omni 1.2 Flash I2V prompts**:
       `[Exact action & facial expression evolution from the first frame] + [Single clear camera move (slow push-in / subtle pan / gentle crane)] + [Subtle secondary physical motion (hair/sleeve sway, floating particles, light pulse)] + [Strictly preserve original hand-drawn cel-shaded dark-ink linework and flat editorial colors, no photorealistic shift, no text, no watermarks]`.
3. **ZERO GIANT PURE-TEXT STAGE 1 WALLS — ONE ROW = ONE SCENE = ONE MODALITY BROWSER BOARD!**:
   - **STRICTLY BANNED**: Dumping 10,000+ characters of pure Markdown text tables in chat for Stage 1 confirmation, OR giving vague A/B/C multiple-choice quizzes!
   - In **Step 1**, immediately generate & open **`build/storyboard_board.html` (`stage: "step1_blueprint"`, `--open`)** where **ONE horizontal row block = ONE Scene = ONE Modality** (even if a scene contains multiple beats/keywords/assets, keep them grouped cleanly inside that single scene row!), visually displaying:
     1. **`script_text`**: Exact verbatim spoken lines belonging to this scene;
     2. **Modality & Craft**: Color-coded scene modality (`3D 高张力` / `2D 浅色` / `2D 深色` / `真实视频` / `Flow AI 视频`) + camera/transition notes;
     3. **`assets` Inventory**: Every asset this scene needs tagged with **`🟢 ready`** (existing built-in IP / local files — with real thumbnails!), **`🟡 to_generate`** (deferred to Step 2: custom IP, 2D props, AI first-frame plates, Blender 3D), **`🔵 to_fetch`** (`yt-dlp` YouTube candidates), or **`🟣 user_drop`** (Flow / local video drop-in paths).
   - Keep the Step 1 chat reply **<= 8 lines** (clickable HTML link + scene/asset counts + active 9-Point Standards summary). **NEVER build 3D models and NEVER burn bulk image-generation tokens before Step 1 approval!**

### LAW 1 — SAME-COLOR CONTINUOUS CAMERA vs CROSS-SCENE DESIGNED TRANSITIONS (色系划分与运镜铁律!)
- **SAME COLOR FAMILY = ONE CONTINUOUS CAMERA (严禁同色系内像 PPT 一样硬切或甩镜跳页!)**:
  - Whenever consecutive beats share the **same surface family** (e.g., all `2d_noir` OR all `2d_paper`), they MUST live in **ONE unified `CinemaCamera25D` continuous `(x, y, z)` space** navigated by **Shot-Size Push-Ins (`addFocusZoom`: `WIDE → MEDIUM → CLOSEUP` onto what's currently spoken!), smooth dolly/pan glides (`addParallaxGlide`), zoom-throughs (`addZoomThrough`), and optical Rack Focus (`addRackFocus`)** — NEVER whip-cut or PPT-swap between two disconnected black/white slides!
- **CROSS COLOR OR CROSS DIMENSION (`Paper ↔ Noir ↔ 3D ↔ Video`)**:
  - Hard cuts or fast optical whips are allowed, and **high-tension designed transitions are preferred**: **`mask_wipe_transition()`** (`diagonal_slash` / `center_split` / `iris_zoom` / `accent_bar`), **`morph_zoom_transition()`**, **`optical_whip_bridge()`**, Match Cuts, and **J-cut / L-cut** audio overlap (`0.15–0.30s`)!

### LAW 2 — ANTI-PURE-TEXT 2D VISUAL PROPS & REAL DEPTH LAYERS (`assets/props_2d/` — 告别 2D 全是纯文字!)
- **NEVER build 2D scenes made ONLY of text + tiny 24px wireframe icons!**
- Pair key ideas, categories, comparisons, and proof points with **tactile visual props** stored in `<project>/assets/props_2d/` (clean RGBA illustrated cutouts, product silhouettes, editorial photo cutouts in `10px` white mats, physical objects representing each category — guided as a creative visual principle, NEVER a rigid box template!).
- **Real Foreground & Background Blurred Props**: Stage genuine visual depth props in `CinemaCamera25D` foreground (`z = +130..+240`, fast parallax + soft bokeh) and background (`z = -140..-300`, slow parallax + soft bokeh) — NOT just a blurred line of decorative mono text — while keeping visual discipline clean and uncluttered!

### LAW 3 — ULTRA-FINE 3D ARCHITECTURAL CUTAWAYS & WORLD-SCALE HORIZONS (禁止“坍缩浮岛”与“粗糙积木凉亭”!)
- **Topic-Native Architectural Cutaways (`voxel_size = 0.20`, 5 voxels/m)**: For indoor scenes, invent a bespoke architectural space native to the script's world (e.g., laboratory, courtroom, factory floor, library, clinic, trading pit, archive vault, observatory — NEVER recycle a single default room across different topics!). Build enclosed `90–115 × 54–60 × 62–72` voxel shells with crisp architectural layering and telephoto **`44–62mm`** miniature framing!
- **Exterior & Bespoke Worlds**: Either compose a custom 360° perimeter world native to the script (terrain, ridges, water, skyline, industrial yard, etc.) or start from `build_world_horizon(palette_name=..., kind=..., clear_box=...)` (`city_horizon` | `sunlit_campus` | `interior_hall` | `ocean_harbor` — starter scaffolds, NOT mandatory templates!) so ZERO floating LEGO slab edge or blank void can ever enter frame.
- **STRICTLY BANNED**: Wide-angle `22mm` chunky Duplo black-pillar gazebos or tiny 10m slabs floating in black/beige void!

### LAW 4 — CURATED 75/15/10 CINEMA COLOR HARMONY (`AgX` — 禁止花里胡哨彩虹塑料感!)
- `setup_eevee_tier()` enforces **`AgX` + `AgX - High Contrast`** (`exposure=-0.08`, `bg_strength=0.24`). The built-in `PALETTES` (`editorial_daylight`, `twilight_harbor`, `slate_atelier`, `golden_campus`) are **starter references, NOT mandatory templates** — whenever a script calls for a different atmosphere (e.g., winter snowfield, cleanroom, dark forge, botanical greenhouse, nocturnal street), compose a fresh low-saturation 75/15/10 custom palette!
- **Anti-RGB Physical Material Priority & Sculptural Lighting**:
  - **Physical Materials & Real Directional Light First — STRICT Emission Budget (`<= 3%` frame area)**: Sculpt 3D architecture, monuments, letters/numbers, servers, vaults, and machines out of **tactile matte/metallic materials** lit by real key/fill/rim light — NEVER paint whole walls, code bars, server racks, or giant 3D letters with `emit_soft`/`emit_hot` like a cheap RGB neon sign!
  - **ZERO Dual-Hue RGB Gamer Clash (严禁红/橙 + 青/蓝双色自发光对撞)**: NEVER pair glowing red-orange (`emit_hot`) with electric cyan/blue (`emit_soft`) strips on dark backgrounds! Keep `signal_cool` as ultra-low-sat matte/metallic pewter mist ONLY. `audit_voxel_cinema.py` (`color_harmony_discipline`) automatically FAILS both `>=3`-hue rainbow clutter AND `2`-hue red/orange + cyan/blue RGB gamer clashes (plus P90 vivid spikes `>32%`)!
  - **No Pitch-Black Neon Dungeons**: Even twilight, mountain-night, canyon, or archive scenes MUST carry luminous sky gradients (`bg_strength 0.22–0.28`), warm tungsten practical pools, or grazing overhead architectural rim light so shadowed stone/wood crevices stay sculptural instead of crushing to pure `#000000` black!
  - **Preserve 3D Material Warmth & Humanity ("保留微体素人味")**: Discipline all background props to calm low-saturation neutrals so ONLY the single hero accent (`#F25114` orange or `#0038FF` klein) pops!
  - **NEVER** attach giant `use_shadow=False` wash floodlights (`>500W`); keep `bg_strength <= 0.28`, calibrated emission restrained (`emit_soft = 0.60`, `emit_hot = 1.15`), `glass_soft = 0.30`, tight Bloom (`bloom_threshold >= 1.35`, `bloom_size <= 0.34`, `bloom_strength <= 0.10`), and `anti_glare=True` + 100% opaque PNG bases on `place_2d_screen_in_3d()`.
  - **Dual-Engine Cost/Quality Rule**: Use anti-washout `--engine eevee` (`~1.3s/f` at 1080p) as default for full 30–120s masters; use `--engine cycles` (Apple Silicon **Metal GPU** + `OPENIMAGEDENOISE`, `~14.8s/f`) selectively for hero stills, covers, or short 5s showcase openers.
- **75% of every frame MUST be calm, low-saturation architectural neutrals**, **15% secondary muted tone**, and **<=10% ONE disciplined hero accent**.

### LAW 5 — UNIFIED 3D-SPACE 2D-IN-3D CONTINUOUS CAMERA + 3D KINETIC REVEALS (禁止 PPT 翻页与“静态贴纸字”!)
- **PowerPoint wipes (`iris_wipe`, `directional_wipe`, flat static PIL slides) are DELETED and BANNED!**
- Whenever a 3D world contains plaques, terminals, browsers, or primary-source documents, mount them directly INSIDE Blender's 3D camera space:
  - For **key hero plaques/monitors/headlines**, NEVER freeze a single pre-baked PNG from frame 1 — render a 30fps kinetic PNG sequence via `engine/kinetic_type.js` and mount it with **`place_animated_screen_in_3d()`** (`image.source = 'SEQUENCE'`, `use_auto_refresh = True`), OR animate 3D plaques/voxel text/props into the world ON their exact spoken beat via **`animate_3d_reveal(obj, f0, f1, style="pop_up"|"rise_in"|"drop_slam")`**!
  - Static `place_2d_screen_in_3d()` is allowed ONLY for ambient background wall monitors or already-established archival paper props (always `anti_glare=True`, opaque alpha=255 base).
- Transition into 2D screens via **`add_portal_plunge(..., curve="slow_in_fast_out")`** and out into the next sunlit 3D world via **`add_match_emergence(..., curve="fast_in_slow_out")`**!

### LAW 6 — DISNEY-12 2.5D CAMERA + SHOT-SIZE PUSH-IN + VELOCITY MOTION BLUR + 3D SIGHTLINE SAFETY
- **3D Worlds (`CinemaDirectorRig` in `engine/cinema_camera.py`)**:
  - **MANDATORY 3D Sightline Raycast Gate (`audit_sightlines=True, strict_sightlines=True`)**: Casts a `3×3` center-frame ray bundle across EVERY shot — **MUST log `[SIGHTLINE_PASS]` with `0` blocked rays!** Keep foreground bokeh framing strictly on the outer `<= 15%` screen edges!
  - **Exact Clause-to-Action Timestamp Lock (`±0.15s`)**: Camera station + 3D prop action MUST fire AT the exact spoken comma timestamp!
- **2D / 2.5D Stages (`CinemaCamera25D` in `engine/camera_25d.js` + `KineticType` in `engine/kinetic_type.js` — MANDATORY FOR ALL 2.5D ACTS!)**:
  - **Explicit Shot-Size Push-Ins (`SHOT_SIZES` + `addFocusZoom`)**: NEVER dump an entire screen at static `1.0x` overview framing! Start on context (`WIDE`/`MEDIUM`), **push tight (`MEDIUM_CLOSE` `1.28x` / `CLOSEUP` `1.62x`) onto the exact item currently being spoken**, then glide smoothly across the same-color canvas to the next focus!
  - **Disney-12 Motion Physics & Real 2.5D Velocity Motion Blur**: Keep `motionBlur: true` enabled on `CinemaCamera25D`; use `KineticType.applyAnticipationPop()`, `applyFollowThroughGroup()`, `applyMaskSlide()`, `applyPopStamp()`, `applyHighlightSweep()`, and `applyOdometer()`!
  - **Real 3-Layer Z-Depth Bokeh & Parallax**: Assign explicit `z` depths to foreground props (`z = +130..+240`), midground hero/IP (`z = 0`), and background props/type (`z = -140..-300`) and animate **`focusZ`** for genuine 2.5D Optical Rack Focus!
- **COMMA-CLAUSE PACING IRON LAW**: Break scripts by **comma clauses (`0.8–2.2s`)** averaging `<= 2.2s/beat` with `>= 4` shot archetypes & `>= 3` speed curves per act! No top chapter progress bar unless asked. Pair with `scripts/audio_upbeat_mix.py --style bouncy_funk` (`122–126 BPM`) or `upbeat_pop` (`128 BPM`).

### LAW 7 — FREE Z-LAYER SPATIAL IP + MANDATORY CUSTOM SCRIPT POSES + AUTO 4-STATE LIP-SYNC
- **Anti-Template Originality**: Never reskin a previous demo's layout or props; never truncate the user's VO!
- **IP AS A FREE SPATIAL COMPOSITIONAL ELEMENT — ZERO HARDCODED TOP-LAYER OVERLAYS OR CANNED TEMPLATES!**:
  - Mount the IP directly inside **`CinemaCamera25D`** via `StageIPBridge.mountStageIP(stageEl, { camera, ipDir, customDir, heightPx: 780, z: 0 })` and mark those cues **`ip_baked_in_stage: true`** in Python! Freely invent depth layering per beat (e.g., enlarged midground IP occluding giant text behind it, blurred foreground props sweeping across, optical Rack Focus between IP and background!).
- **MANDATORY PER-SCRIPT CUSTOM `2×2` IP POSES + AUTOMATIC 4-STATE LIP-SYNC CALIBRATION**:
  - In Step 2 (AFTER Step 1 architecture approval!), generate ONE `2×2` chroma-green sheet of 4 bespoke poses anchored to `assets/default_ip/front.png` + `point_up_eureka.png`, run `python3 scripts/key_ip_poses.py --sheet <sheet.png> --names p1,p2,p3,p4 --out-dir assets/ip_custom` (auto-emits `manifest.json` + `manifest_browser.js` + `qa_lipsync.png`), and pair with `build/lipSync.json` + `build/lipSync_browser.js`.
  - **PIL LANCZOS Only for RGBA Scaling**: NEVER resize RGBA sprites with `cv2.INTER_AREA`.
- **Dual-Tier Single-Source Pipeline**: `--tier draft` (`854×480@30fps` w/ real motion blur & DOF) -> one-flag `--tier master` (`1920×1080@30fps` EEVEE Next Raytracing / Cycles Metal GPU).

### LAW 8 — ANTI-CARD-SPAM FRAMELESS 2.5D DESIGN × SMARTPHONE FLOORS
- **Read `references/ui_system_16x9.md` before building ANY 2D stage, Video overlay, 3D plaque, tag, or subtitle!**
- **Hard `<= 30%` Boxed `.ed-card` Cap**: `>= 70%` of 2.5D beats use frameless `.ed-bare-stage`, `.ed-split-duel`, `.ed-stat-takeover`, `.ed-highlight-bar`, `.ed-diagram-bare`, `.ed-curtain-panel` paired with **real visual props (`assets/props_2d/`)**!
- **Smartphone Legibility (`MOBILE_TYPE_FLOOR_1080P` + `390px` check)** + **2×2 Monochrome Palette (`paper`/`noir` × `orange`/`klein`, WCAG `>= 4.5:1` contrast, ZERO yellow/gold/beige)** + **6-Role Typography** + **`assert_glyphs_covered()`** + **ZERO macOS dots / ZERO raw OS emojis**!

---

## Visual-First 3-Step Production Workflow (`v6.1.0` — Zero Text Walls, Zero Wasted Tokens!)

### STEP 1 — Visual Architecture & Asset-Inventory Storyboard (`stage: "step1_blueprint"`, Open Browser Immediately!)
- **Lightweight Prep ONLY (DO NOT model 3D and DO NOT bulk-generate images yet!)**:
  1. Transcribe exact VO word timestamps (never alter copy), split into comma clauses (`0.8–2.2s`), and run `scripts/extract_lipsync.py --audio <vo> --fps 30 --out-json build/lipSync.json --out-browser-js build/lipSync_browser.js`.
  2. Scan existing local assets (`assets/default_ip/`, user-supplied media) and run quick `scripts/fetch_video_clip.py --search "..."` candidate lookup for any `video_real` beats.
  3. Design the full film's **One-Row = One-Scene = One-Modality** split (**`SCENE 01` (`0–10s`) MUST be `scene_type: "3d_plan"`, `is_hook: true`!**) and write `build/storyboard_spec.json` with `stage: "step1_blueprint"`, populating for EVERY scene row:
     - `script_text` (exact verbatim copy belonging to that scene) + planned `frames` (compact comma beats with `shot_size` & `motion`),
     - `assets` list tagged `status: "ready" | "to_generate" | "to_fetch" | "user_drop"` (with `image` thumbnails for all `ready` items!),
     - `plan_3d` for 3D scenes, and `video_plan` (with `candidates` for `video_real` and draft Omni 1.2 Flash I2V prompts + `ref_frame_path` for `video_ai`),
     - `production_standards` (active subset of the 9-Point Pro Standards).
- **Deliver Visually in Browser**:
  - Run `python3 scripts/build_storyboard_board.py --spec build/storyboard_spec.json --out build/storyboard_board.html --open`.
  - Send the user a **short chat reply (`<= 8` lines)**: clickable `file://` path to `build/storyboard_board.html`, 1-line scene/asset count breakdown, active 9-Point Standards, and invite confirmation/adjustments to the scene split BEFORE generating assets! (**ZERO long Markdown walls!**)

### STEP 2 — Static Visual Fill + Real 2D Keyframes + IP-Style-Locked AI First-Frame Ref Plates (`stage: "step2_visuals"`)
- **Only AFTER Step 1 approval**:
  1. Generate & calibrate **`assets/ip_custom/`** (`2×2` custom poses anchored to `assets/default_ip/front.png` + `point_up_eureka.png` -> `key_ip_poses.py` -> inspect `qa_lipsync.png`!).
  2. Generate tactile 2D visual props (**`assets/props_2d/`**).
  3. For EVERY `video_ai` scene: generate its **IP-style-locked `1920×1080` cel-shaded hand-drawn first-frame conditioning plate** anchored to `assets/default_ip/front.png` + `point_up_eureka.png` -> save to **`assets/video_ai/ref_frames/<clip_id>_first.png`**, and finalize its **Omni 1.2 Flash I2V prompt** (motion-first, preserving cel-shaded dark-ink style, zero photoreal shift!).
  4. Fetch/preview real video stills for `video_real` (`scripts/fetch_video_clip.py`), and render **ALL `2d_paper` / `2d_noir` static 16:9 keyframes** (showing real props, blurred fg/bg depth props, shot-size framing, and free Z-layer IP!). Keep 3D scenes as `3d_plan` until Step 2 sign-off!
  5. Update `build/storyboard_spec.json` (`stage: "step2_visuals"`, linking real `image`s, `custom_ip`, `props_2d`, and `video_plan.ref_frame_image`) and re-run **`python3 scripts/build_storyboard_board.py --spec build/storyboard_spec.json --out build/storyboard_board.html --open`** so every 🟡 flips to real visuals (and the user can directly grab the AI first-frame plates + copy Omni 1.2 Flash prompts to drop clips into `assets/video_ai/`)!

### STEP 3 — Parallel 3D Build & Render + Video Ingest + `480p@30fps` Draft + 14-Check QA → One-Flag `1080p` Master
- **Only AFTER Step 2 visual approval**:
  1. Build Blender 3D acts (`SCENE 01` high-tension `0–10s` 3D Hook + remaining 3D acts, passing `audit_sightlines=True, strict_sightlines=True` with **`0` blocked rays!**) and ingest real/AI video clips via `scripts/fetch_video_clip.py` (`assets/video_real/` & `assets/video_ai/` -> `VideoBackgroundPlate`).
  2. Render `480p@30fps` drafts in parallel, run `shouzhuo-sfx` + `audio_upbeat_mix.py --style bouncy_funk` (`-14 LUFS`, `-1 dBTP`, VO ducking), composite with cross-scene Mask/Morph/Whip transitions + J-cut/L-cut breath, pass `audit_voxel_cinema.py --tier draft --require-audio` (including `opening_hook_impact`), and visually verify!
  3. Flip `--tier master` (or `--engine cycles` Metal GPU for hero acts), composite at `1920×1080@30fps`, pass `audit_voxel_cinema.py --tier master --require-audio --promote-to ...`, inspect final master via `read_file`, and deliver!
