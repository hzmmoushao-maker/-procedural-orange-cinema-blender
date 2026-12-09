# 16:9 Editorial UI, Pure Color, Typography Hygiene, Video Overlay & Interactive IP Constitution (`v8.2.0`)

Single Source of Truth: [`../engine/design_tokens.py`](../engine/design_tokens.py) · [`../engine/stage2d_and_ip.py`](../engine/stage2d_and_ip.py) · [`../engine/word_cue.py`](../engine/word_cue.py) · [`../engine/camera_25d.js`](../engine/camera_25d.js) · [`../engine/kinetic_type.js`](../engine/kinetic_type.js) · [`../engine/word_sync.js`](../engine/word_sync.js) · [`../engine/stage_ip_bridge.js`](../engine/stage_ip_bridge.js) · [`../scripts/audit_stage_25d.py`](../scripts/audit_stage_25d.py) · [`../scripts/audit_cue_sync.py`](../scripts/audit_cue_sync.py).

---

## 0. Narrative-First Anti-Moving-PPT Visual Design & All-Modality Word Sync

1. **Audio vs. Visual Division of Labor & Mute Test**:
   - Voiceover + bottom 1-line subtitle (`<= 18` chars/beat) carry full spoken prose; the visual stage NEVER repeats prose as bulleted slides (`Title + Bullets` strictly banned).
   - Every beat declares **`visual_enactment`**, **`camera_intent`**, **`transition_bridge`**, and **`ip_interaction`** in `build/storyboard_spec.json`.
   - Pair concepts with **tactile RGBA visual props (`assets/props_2d/`)** and real depth layers (`z = +130..+240` blurred foreground & `z = -140..-300` deep background) that move, feed, split, or transform on beat!
2. **Spatial Infinite Canvas + Anti-Card-Spam (`<= 30%` `.ed-card`)**:
   - Place successive beats at **distinct `(x, y, z)` coordinates** across the 2.5D canvas — NEVER stack Beat 1/2/3 on top of each other at `(960, 540)` swapping opacity (`no_in_place_slide_swap` is hard-gated!).
   - At least `70%` of 2.5D beats use frameless primitives: **`.ed-bare-stage`**, **`.ed-split-duel`**, **`.ed-stat-takeover`**, **`.ed-highlight-bar` + `.hl-sweep`**, **`.ed-diagram-bare`**, **`.ed-curtain-panel`**. Reserve `.ed-card` (`<= 30%`) for genuine software UI, terminals, or archival documents.
3. **Single-Focus Hierarchy & Evidence Spotlight**:
   - Keep ONLY the active spoken subject 100% sharp; dim inactive siblings (`ed-focus-dim`).
   - Cite documents via full-page blurred backing + razor-sharp `clip-path: inset(...)` accent spotlight (`Shot`). Replace lists with `Ticker`, negation with `FallAway` / crimson stamp, and use solid SVG arrows (`markerUnits="userSpaceOnUse"`).
4. **All-Modality Zero-Spoiler Word-Locked Kinetic Typography**:
   - **2.5D**: Bind every reveal to `WordSync.start()` / `WordSync.gateVisibility()` (`visibility: hidden` until spoken word) + `KineticType` (`applyMaskSlide`, `applyPopStamp`, `applyHighlightSweep`, `applyOdometer`, `applyTypewriter`). **NEVER bypass with hardcoded numeric `var CUE_X = 76.00`!**
   - **3D / Embedded 3D Screens / 3D Pins / Video Mode A**: Bind EVERY reveal, headline, metric, and prop arrival to `WordCueBinder("build/word_timeline.json")` -> `build/cue_sheet.json`, verified by `scripts/audit_cue_sync.py` (`early <= 0.20s`, `late <= 0.35s`)! Reveal multi-part statements incrementally on each spoken phrase — never spoil a verdict 3–5s early!

---

## 1. Pure Color Discipline (`2 × 2` Monochrome + Single Accent)

- **2 Monochrome 2.5D Surfaces (`data-surface`)**: **`paper` (`#ECECEB`)** (matte silver-grey collage grid + `#0C0D10` ink) and **`noir` (`#08090C`)** (matte black + pure `#FFFFFF` display type).
- **2 Focal Accents (`data-accent`)**: **`klein` (`#0038FF` / `#0A3BFF`)** or **`orange` (`#F25114`)** (*Emergency Crimson `#E61E2A` reserved exclusively for failure/rejection cues `<= 10%` frame area*).
- **3D Architectural Color Harmony**: Use `create_look_kit("klein_noir")` (restored `v7.0.0` Architectural Klein Blue 75/15/10 `#181C24`–`#D4D8DF` + `#0038FF`), `"klein_gallery"`, or `"editorial_daylight"` / `"slate_atelier"` (Blaze Orange) under **`AgX - High Contrast`** with skylight & wall-wash lighting — ZERO pitch-black `Standard` neon-void clipping!
- **Low-Luma Accent Contrast Rule**: Never print dark `#0038FF` text directly on dark `#0A0B0F` scrims (`2.84:1` fails WCAG); use solid `#0038FF` badge/pill with stark `#FFFFFF` text (`7.0:1` contrast, 100% pure `#0038FF` chroma!).
- **Strict Pure-Color Bans**: ZERO blue/lavender post-LUT tinting over 0%-sat 2.5D canvases; ZERO yellow/gold/beige; ZERO macOS traffic-light dots; ZERO raw OS color emojis.

---

## 2. Typography Hygiene & Smartphone-First Legibility

- Declare `@font-face` `font-weight: 100 900` + **`font-synthesis: none`**, include CJK fallback in `--font-metric`, and style suffixes with **`.ed-metric-unit`**.

| Role Key | Font | 1080p Mobile Floor (`MOBILE_TYPE_FLOOR_1080P`) | Craft Rule |
| :--- | :--- | :--- | :--- |
| `hero_title` | **`HouZunSongTi` 猴尊宋体** | **`96–220px`** (`--fs-hero`) | Monumental keywords & verdicts; `+12%` optical scale + `0.35–0.45px` stroke. |
| `metric_num` | **`DIN Condensed Bold`** | **`88–180px`** (`--fs-metric`) | High-impact metrics (`--font-metric` CJK fallback + `.ed-metric-unit`). |
| `body_cn` | **`Smiley Sans` 得意黑** | **Subtitle `54–62px` / Pills `44–56px`** | Pure-white bottom 1-line captions (`<= 18` chars/beat) over `rgba(10,11,15,0.84)` pill. |
| `ui_prose` | **`Glow Sans SC` 未来荧黑** | **Card Title `>= 46px` / Phrase `>= 36px`** | Concise scannable phrases — zero dense micro-paragraphs. |
| `index_num` | **`Cochin Italic`** | **`48–64px`** | Sculpted editorial indices (`01.`, `01 / 02`). |
| `inline_en` | **`Baskerville`** | **`>= 30px`** (or BG bleed) | Supporting English typographic contrast. |
| `tag_mono` | **`PT Mono`** | **`>= 26px`** (`--fs-label`, absolute floor) | Coordinate headers (`01. SOURCE // ...`). |

- Active hero text stays locked sharp at `focusZ` inside `1920x1080` bounds (`audit_stage_25d.py` `font_and_framing_hygiene`). Always call `design_tokens.assert_glyphs_covered({...})` and inspect mobile legibility (`make_mobile_preview(img, 390)`).

---

## 3. Frameless Video Typography, Flow Start/End Frames & Embedded/Pinned 3D UI

- **`video_real` Polarized Modes** (ZERO fake zoom drift, ZERO corner micro-text, ZERO dark card over dark scrim!):
  - **Mode A — Frameless Typography as Hero**: `VideoBackgroundPlate(..., grade="cinema_scrim")` + **`draw_video_hero_statement(..., card_box=False)`** — pure frameless monumental center-stage typography (`108–148px`, `> 12:1` contrast, soft shadow + animated accent bar — **NEVER stack a dark-grey rectangle card on top of an already-darkened scrim!**). Time every beat via `WordCueBinder`.
  - **Mode B — Footage as Pure Proof**: `VideoBackgroundPlate(..., grade="raw")` + minimal source tag + 1-line bottom subtitle.
- **`video_ai` Start + End Frame Pairs (Flow / Veo Frames-to-Video)**:
  - ALWAYS generate BOTH **`*_start.png`** (pre-action tension BEFORE climax) AND **`*_end.png`** (post-action climax result) locked to the white-hair IP's hand-drawn dark-ink (`#2A1A17`) cel-shaded style. Embed both in `storyboard_spec.json` (`start_frame_image` + `end_frame_image`). **NEVER draw the already-completed climax on frame 1!**
- **3D Embedded Screens + Crisp Pin Callouts**:
  - Prefer physically mounted opaque 3D screens (`place_2d_screen_in_3d` / `place_animated_screen_in_3d`, `alpha=255`, `anti_glare=True`) inside micro-voxel architecture for rich in-world displays (`$1,000,000`, `41 DAYS`, charts), complemented by `rig.export_manifest(..., pin_objects=...)` -> `stage2d_and_ip.draw_pinned_3d_labels(..., cue_binder=binder)` when crisp 1080p overlay callouts are needed.

---

## 4. Interactive Z-Layer Spatial IP (ZERO Corner Mannequin Standing!)

- **Anti-Static-Mannequin Rule**: NEVER park the IP statically in the bottom-right corner across scenes. Every scene featuring IP MUST use purposeful physical interaction declared in `ip_interaction`:
  - **2.5D (`StageIPBridge` inside `CinemaCamera25D`)**:
    - `StageIPBridge.peekFromEdge(ip, t, t0, t1, { edge: 'right'|'left'|'bottom' })` — peek into frame on cue.
    - `StageIPBridge.pushCardIn(ip, cardEl, t, t0, dur, { fromSide })` — physically shove a card/dossier onto the stage in sync with the IP's hands.
    - `StageIPBridge.slideToTarget(ip, t, t0, t1, fromPos, toPos, { pose })` — move across spatial depth to inspect/point at a prop.
    - `StageIPBridge.recoilOnImpact(ip, t, tImpact, { shockPose })` — physical kickback & shock reaction when stamps slam, errors trigger, or structures collapse.
    - `StageIPBridge.exitClean(ip, t, t0, { edge })` — clear off-stage cleanly during epic wide reveals or emotional quotes.
  - **3D Compositing (`MultiPoseIPHost`)**: Use `mode="interactive_move"`, `"edge_pull"`, `"peek_edge"`, `"recoil_dodge"`, `"slide_track"`, or `"hidden"` — NEVER static `mode="corner"` all film!
- **Custom Poses, Lip-Sync & Compositing Safeguards**:
  - Key `2x2` chroma sheets via `scripts/key_ip_poses.py` + `scripts/extract_lipsync.py`.
  - Paint 3D screen textures on 100% opaque (`alpha=255`) backgrounds; resize RGBA sprites via `PIL Image.Resampling.LANCZOS` only; run Gate 3 at `--tier draft` (`854x480`) before `--tier master` (`1920x1080`).
