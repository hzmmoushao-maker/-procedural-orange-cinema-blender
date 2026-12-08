# 16:9 Editorial Monochrome UI, Word-Locked Zero-Spoiler Props, Dynamic AI Video Overlays & Free Z-Layer IP Constitution (`v7.0.0`)

Single Source of Truth: [`../engine/design_tokens.py`](../engine/design_tokens.py) · [`../engine/camera_25d.js`](../engine/camera_25d.js) · [`../engine/kinetic_type.js`](../engine/kinetic_type.js) · [`../engine/word_sync.js`](../engine/word_sync.js) · [`../engine/stage_ip_bridge.js`](../engine/stage_ip_bridge.js) · [`../scripts/audit_stage_25d.py`](../scripts/audit_stage_25d.py) · [`../scripts/fetch_video_clip.py`](../scripts/fetch_video_clip.py).

> **HARD-GATED ANTI-PURE-TEXT, ZERO-SPOILER & DYNAMIC-AI IRON RULE (`v7.0.0`)**: Never build 2D scenes consisting ONLY of text + tiny 24px wireframe icons, NEVER reveal upcoming words before the VO speaks them (bind every reveal to **`WordSync.start()`** + **`KineticType`**; pre-render verified by **`scripts/audit_stage_25d.py`**!), NEVER rely on IP lip-sync/pose swaps to hide a motionless stage, enforce **`<= 30%` boxed `.ed-card`**, break out of 1D horizontal conveyors using **`addZCorridorDive` / `addOcclusionWipe` / `addShotSizePunch` / `addCraneVertical` / `addDiagonalArc` / `addRackFocusBeat`**, lock ALL **`video_ai`** first-frame conditioning plates (`assets/video_ai/ref_frames/<clip_id>_first.png`) strictly to the **white-hair IP's hand-drawn dark-ink cel-shaded comic style** paired with **DYNAMIC-CAMERA Omni 1.2 Flash I2V prompts** (static/locked-off cameras strictly banned!), and maintain WCAG **`>= 4.5:1`** contrast over Video Background Scenes (`VideoBackgroundPlate`)!

---

## 0. Anti-Card-Spam Layout Diversity & Zero-Snap Kinetic Typography (`v5.0.0`)

1. **Hard `<= 30%` Boxed Card Cap (彻底告别 99% 都是圆角卡片!)**:
   - **`>= 70%` of 2.5D beats MUST be card-free**, using the 6 frameless editorial primitives in `engine/design_tokens.py`:
     - **`.ed-bare-stage`**: Pure monumental HouZunSongTi + DIN Condensed kinetic typography straight on the open `#ECECEB` grid or `#08090C` matte noir canvas!
     - **`.ed-split-duel`**: Full-bleed 50/50 stark paper vs inverted noir/accent high-contrast duel (zero nested cards!).
     - **`.ed-stat-takeover`**: Giant `160–240px` DIN Condensed KPI figure + hairline `.stat-rule` + punchy 4-char Chinese verdict!
     - **`.ed-highlight-bar` + `.hl-sweep`**: Accent marker bar sweeping cleanly behind/under keywords via `KineticType.applyHighlightSweep()`!
     - **`.ed-diagram-bare`**: Open-canvas SVG arrows, graphs, equations, and node timelines floating directly on the grid!
     - **`.ed-curtain-panel`**: Full-bleed editorial curtain physically pulled into view by `StageIPBridge.ipPullCurtain()`!
   - Reserve **`.ed-card` / `.ed-card-active`** (`<= 30%` of beats) strictly for genuine real-world software UI quotes, terminal proof, or document evidence (`Shot` spotlight)!
2. **Zero-Snap Kinetic Typography (`engine/kinetic_type.js`)**:
   - **STRICTLY BANNED**: Instant `opacity: 0 -> 1` snap-on text!
   - Every 2.5D headline, keyword, stat, and terminal line MUST animate deterministically on its exact spoken word via `KineticType`:
     - `applyMaskSlide(el, t, t0, {split, dur, stagger, axis, curve})` — masked bottom-up/sideways staggered slide (`expo` / `circ`)
     - `applyPopStamp(el, t, t0, {dur, overshoot, blurPx})` — punchline overshoot pop + optical blur `10→0px`
     - `applyHighlightSweep(el, t, t0, {dur})` — accent marker sweep left→right
     - `applyOdometer(el, t, t0, {from, to, prefix, suffix})` — mechanical numeral roll
     - `applyTypewriter(el, t, t0, {cps, caret})` — humanist terminal/code typing reveal!

---

## 1. Orthogonal 2 × 2 Monochrome Palette (`ZERO Yellow / ZERO Gold / ZERO Beige`)

All 2D/2.5D editorial interfaces, 3D-mounted signage cards, overlays, and photographic cutouts maintain **0% saturation (`R == G == B`) monochrome neutrality** paired with **ONE switchable high-voltage accent**:

- **2 Monochrome Surfaces (`data-surface`)**:
  1. **`paper` (`#ECECEB`)**: Matte silver-grey collage grid (`48px` `rgba(12,13,16,0.085)` lines + subtle center white spotlight), pure white `#FFFFFF` floating cards, stark ink `#0C0D10` display typography, `1px solid rgba(12,13,16,0.14)` hairlines.
  2. **`noir` (`#08090C`)**: Full-bleed crumpled matte black with fine 0%-sat paper grain, stark pure-white `#FFFFFF` display typography (ZERO cream/yellow gradients!), subtle ambient radial accent aura, `1px solid rgba(255,255,255,0.13)` hairlines.
- **2 Switchable High-Voltage Accents (`data-accent`)**:
  - **`orange`**: Pure Blaze Orange **`#F25114`** (default for Procedural Orange Cinema films)
  - **`klein`**: Klein Electric Blue **`#0038FF`** / Poster **`#0A3BFF`** (switchable 1-flag gallery variant)
  - *Emergency Crimson `#E61E2A` is reserved exclusively for rejection stamps (`Stamp`) or critical system-failure moments (`<= 10%` frame area).*
- **Strict Visual Bans**:
  - **ZERO** yellow, champagne gold, warm beige paper, or cream-yellow title gradients.
  - **ZERO** macOS red/yellow/green (or fake grey) window traffic-light dots — replace window headers with crisp `PT Mono` coordinate strips (`02. WORKSPACE // 06`).
  - **ZERO** raw OS color emojis in cards or headers — use `design_tokens.ICON_SVG` (`1.75px` monochrome vector strokes) or `0%`-saturation real photography / squircle app icons (`border-radius: 22.5%`).
  - **ZERO** clunky `3–4px` cartoon borders or thick dark boxed top tags.

---

## 2. Locked 6-Role Editorial Typography + Mobile-First Self-Media Size Floors (`v4.0.0`)

> **SMARTPHONE-FIRST IRON LAW**: Viewers watch on **6-inch mobile screens** (Douyin / Bilibili / Xiaohongshu feeds)! Tiny magazine-print tables, dense multi-sentence paragraphs, and `14–22px` micro-annotations turn into unreadable dust on phones. **Every comma beat displays ONLY `1–3` punchy scannable keywords/numbers**, sized to survive downscaling to **`390px` phone width** (`make_mobile_preview(img, 390)` check required on Look-Dev stills!).

| Role Key | Font | 1080p Mobile Floor (`MOBILE_TYPE_FLOOR_1080P`) | Craft Rule |
| :--- | :--- | :--- | :--- |
| `hero_title` | **`HouZunSongTi` 猴尊宋体** | **`96–220px`** (`--fs-hero`) | Monumental 1–6 char focus keywords & verdicts; `+12%` optical scale + `0.35–0.45px` optical stroke. |
| `metric_num` | **`DIN Condensed Bold`** | **`88–180px`** (`--fs-metric`) | High-impact tall numbers (`124×`, `16%`, `38天`) readable from arm's length on a phone! |
| `body_cn` | **`Smiley Sans` 得意黑** | **Subtitle `54–62px` (`--fs-subtitle`) / Pills `44–56px`** | Bold pure-white spoken captions (`<= 18` chars/line) over high-contrast translucent dark pill (`rgba(10,11,15,0.84)`); crisp punchy tag pills. |
| `ui_prose` | **`Glow Sans SC` 未来荧黑** | **Card Title `>= 46px` / Short Phrase `>= 36px`** | **Information subtraction!** Short scannable phrases ONLY — NEVER cram tiny `16–22px` paragraphs or dense tables! |
| `index_num` | **`Cochin Italic`** | **`48–64px`** | Sculpted editorial indices (`01.`, `01 / 02`) replacing boxy numbered badges. |
| `inline_en` | **`Baskerville`** | **`>= 30px`** (or **`480–520px` `5–6%` BG bleed**) | Decorative BG bleed words NEVER carry information viewers need to read! |
| `tag_mono` | **`PT Mono`** | **`>= 26px`** (`--fs-label`, absolute minimum readable text!) | Crisp coordinate headers (`01. SOURCE // ...`) — zero sub-`24px` readable micro-text! |

- **Mandatory Preflight**: ALWAYS call `design_tokens.assert_glyphs_covered({...})` before rendering ANY 2D/3D text board or subtitle track so missing glyphs (`□` tofu boxes) fail fast!
- **Mandatory Smartphone Shrink Check (`v4.0.0`)**: Run `stage2d_and_ip.make_mobile_preview(still, phone_w=390)` on key Look-Dev frames and inspect via `read_file` — if ANY intended text looks blurry or tiny at `390px` width, enlarge or cut it immediately!

---

## 3. Free Z-Layer Spatial IP + Auto-Calibrated Custom-Pose Lip-Sync (`v5.1.0`)

- **IP IS A FREE SPATIAL ELEMENT — NEVER A HARDCODED TOP-LAYER STICKER OR FIXED TEMPLATE!**
  - In **2D / 2.5D stages**, ALWAYS mount the IP inside **`CinemaCamera25D`** (`engine/camera_25d.js`) via `StageIPBridge.mountStageIP(stageEl, { camera, ipDir, customDir, heightPx: 780, z: 0 })` and mark those cues **`ip_baked_in_stage: true`** in Python!
  - Because `CinemaCamera25D` derives `zIndex = 1000 + z`, optical `blur(|z - focusZ|)`, and perspective parallax from `z`, **freely compose depth hierarchy per beat without hardcoding any fixed trick**:
    - Enlarge the IP at midground `z = 0` with monumental `220–320px` headline typography placed behind it (`z = -120`) so the IP silhouette cleanly half-occludes the type (editorial magazine depth!);
    - Sweep blurred foreground framing elements or keywords (`z = +160`) across in front of the IP;
    - Rack optical focus (`focusZ`) smoothly between foreground graphic -> IP -> giant background stat/diagram, with all layers shearing in real parallax!
- **MANDATORY PER-SCRIPT CUSTOM `2×2` POSES + AUTOMATIC 4-STATE LIP-SYNC CALIBRATION**:
  - In Stage 1, generate **ONE `2×2` chroma-green (`#00FF00`) sheet of 4 bespoke poses/expressions** tailored to the script (anchored to `assets/default_ip/front.png` + `point_up_eureka.png`).
  - Run `python3 scripts/key_ip_poses.py --sheet <sheet.png> --names p1,p2,p3,p4 --out-dir assets/ip_custom` — automatically detects nose-bridge blush & mouth geometry (`<= 2.1%` error), emits **`manifest.json`** (3D Python `MultiPoseIPHost`) + **`manifest_browser.js`** (`window.IP_CUSTOM_MANIFEST` for 2.5D `StageIPBridge`) + **`qa_lipsync.png`** (4-state visual check — inspect via `read_file` and include in Stage 2 Storyboard `custom_ip` strip!).
  - Run `python3 scripts/extract_lipsync.py --audio <vo> --fps 30 --out-json build/lipSync.json --out-browser-js build/lipSync_browser.js` so EVERY default AND custom speaking pose talks crisply on all frames!
- **Generous Proportions & Safe Zones**: `58–68%` height (`680px` default) in 3D, `68–85%+` dynamic scale in 2.5D; bold `56px` mobile subtitle in `SAFE_16X9["subtitle_zone"]`; top frameless tag (`backdrop_veil=False` on 2.5D, `backdrop_veil=True` on 3D).

---

## 4. Atomic 2.5D Micro-Motion & Focus Grammar (Complements 3D `CinemaDirectorRig`)

1. **Strong Brake + Optical Focus Entry/Exit**: Enter 2D cards/text with `cubic-bezier(0.22, 0.90, 0.28, 1.00)` + `blur(14px → 0px)` + slight rise; exit with `blur(0 → 11px)`.
2. **Settle Still, Yet Alive**: Reading cards and archival prints (`10px` pure white square border) decelerate `1.05 → 1.00` into dead-steady clarity (zero cheap jitter); keep holds alive via gentle camera push, staggered highlight beats, or flowing Bezier packets so `no_static_stalls` passes effortlessly.
3. **Multi-Element Focus Dimming (`ed-focus-dim`)**: Whenever `>= 2` windows/nodes share a screen, keep ONLY the active spoken subject 100% razor sharp; recede all inactive siblings via `blur(6.5–7.5px) brightness(0.48–0.76) saturate(0) scale(0.965)`.
4. **Full-Page Evidence Spotlight (`Shot`)**: When citing reports, code, or webpages, display the full page blurred + dimmed underneath and punch out a razor-sharp `clip-path: inset(...)` spotlight rimmed in the active accent — never float tiny unreadable snippet slips.
5. **One Concept at a Time & Elegant Rejection**:
   - Enumerations use single-focus replacement (`Ticker` — departing word recedes upward blurred, active word centers crisp) rather than dumping bulleted PPT lists.
   - Negation prefers **`0%` B&W `FallAway`** (desaturate + tilt drop), **`dimAt`** (recede dim), or **paper `mix-blend-mode: multiply` crimson stamp** over crude red strikethroughs.
   - All diagram arrows MUST be **solid color** with `markerUnits="userSpaceOnUse"` (never semi-transparent overlapping shafts/arrowheads).

---

## 5. Battle-Tested Rendering & Compositing Pitfalls (`v3.4.0` — Never Repeat!)

1. **Opaque Base for Blender 3D Screen Textures**: When drawing 2D cards/boards via PIL for `place_2d_screen_in_3d()`, NEVER paint low-alpha RGBA fills onto transparent backgrounds — Blender's texture sampling leaks dark premultiplied noise speckles. Always paint on a 100% opaque (`alpha=255`) background!
2. **Resize RGBA Foreground Sprites via `PIL LANCZOS` ONLY**: In Python compositors, NEVER resize transparent PNGs (IP hosts, emotion stickers, cutouts) with `cv2.INTER_AREA` (OpenCV blends transparent black pixels into edges, creating dirty dark halos). Always use `PIL Image.Resampling.LANCZOS` (built into `MultiPoseIPHost`)!
3. **Darkroom / Mezzanine Recessed Lighting (No Shadowless Floods)**: Removing giant shadowless floodlights (`>500W`) fixes washout, but do NOT leave recessed alcoves crushed pure black — pair shadow-casting key/fill lights with dedicated low-wattage localized bay/cabin area lights to sculpt cozy depth.
4. **EEVEE Next vs Cycles Metal Selection Guide**:
   - **Anti-washout EEVEE Next (`--engine eevee`, default)**: `~1.3s/frame` at 1080p — best default for full 30–120s 1080p masters with crisp AgX High Contrast shadows and zero washout.
   - **Cycles Metal GPU (`--engine cycles`)**: `~14.8s/frame` (~11× slower) — reserve for hero stills, covers, or short 5-second showcase openers when physical bounce light is specifically requested.
