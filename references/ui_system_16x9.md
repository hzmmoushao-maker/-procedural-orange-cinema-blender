# 16:9 Editorial UI, Video-as-2.5D-Canvas, Transparent Lip-Sync & Causal IP Constitution (`v8.3.0`)

Single Source of Truth: [`../engine/design_tokens.py`](../engine/design_tokens.py) · [`../engine/stage2d_and_ip.py`](../engine/stage2d_and_ip.py) · [`../engine/stage_video_bg.js`](../engine/stage_video_bg.js) · [`../engine/stage_ip_bridge.js`](../engine/stage_ip_bridge.js) · [`../engine/word_cue.py`](../engine/word_cue.py) · [`../engine/camera_25d.js`](../engine/camera_25d.js) · [`../engine/kinetic_type.js`](../engine/kinetic_type.js) · [`../engine/word_sync.js`](../engine/word_sync.js) · [`../scripts/key_ip_poses.py`](../scripts/key_ip_poses.py) · [`../scripts/audit_stage_25d.py`](../scripts/audit_stage_25d.py).

---

## 0. Narrative-First Anti-Moving-PPT Visual Design & All-Modality Word Sync

1. **Audio vs. Visual Division of Labor & Vertical Matrix Continuity**:
   - Voiceover + bottom 1-line subtitle (`<= 18` chars/beat) carry full spoken prose; the visual stage NEVER repeats prose as bulleted slides (`Title + Bullets` strictly banned).
   - Every scene in `build/storyboard_spec.json` declares **4–6 sequential beat states (`frames`)** with `visual_enactment`, `camera_intent`, `motion_to_next`, `element_morph`, `ease_curve`, `ip_interaction`, plus scene-level `bridge_to_next`, rendered in the **`Frontal AI` vertical-column matrix** by `scripts/build_storyboard_board.py`.
   - Pair concepts with **tactile RGBA visual props (`assets/props_2d/`)** and real Z-depth layers (`z = +130..+240` foreground bokeh, `z = 0` sharp midground hero, `z = -140..-320` background) that visibly transform on beat!
2. **Spatial Infinite Canvas + Anti-Card-Spam (`<= 30%` `.ed-card`)**:
   - Place successive beats at distinct `(x, y, z)` coordinates spaced `700–1,200px` apart (NEVER stack opacity swaps at `(960, 540)` — `no_in_place_slide_swap` hard-gated!).
   - At least `70%` of 2.5D beats use frameless primitives (`.ed-bare-stage`, `.ed-split-duel`, `.ed-stat-takeover`, `.ed-highlight-bar`, `.ed-diagram-bare`, `.ed-curtain-panel`); keep only 1 active sharp focus (`ed-focus-dim` on siblings), cite documents via blurred backing + sharp `clip-path: inset(...)` spotlight (`Shot`).
3. **All-Modality Zero-Spoiler Word-Locked Reveals**:
   - **2.5D & Video-HTML**: Bind every reveal via `WordSync.start()` / `WordSync.gateVisibility()` + `KineticType` (ZERO hardcoded numeric `CUE_*`!).
   - **3D & Python Compositing**: Bind every reveal via `WordCueBinder("build/word_timeline.json")` -> `build/cue_sheet.json`, verified by `scripts/audit_cue_sync.py` (`early <= 0.20s`, `late <= 0.35s`).

---

## 1. Pure Color Discipline (`3` Monochrome/Video Surfaces × `2` Focal Accents)

- **3 First-Class 2.5D Surfaces (`data-surface`)**:
  - **`paper` (`#ECECEB`)**: matte silver-grey collage grid + `#0C0D10` ink.
  - **`noir` (`#08090C`)**: matte black + pure `#FFFFFF` display type.
  - **`video` (`StageVideoBg`)**: graded real footage (`cinema_scrim` / `editorial_bw` / `editorial_dim`) acting as a live motion-graphics canvas with full SVG/2.5D/IP layers on top!
- **2 Focal Accents (`data-accent`)**: **`klein` (`#0038FF` / `#0A3BFF`)** or **`orange` (`#F25114`)** (*Emergency Crimson `#E61E2A` for failure/rejection `<= 10%` area*).
- **3D Architectural Color Harmony**: `create_look_kit("klein_noir")` / `"klein_gallery"` / `"editorial_daylight"` / `"slate_atelier"` under **`AgX - High Contrast`** with skylight + wall-wash area lights.
- **Strict Bans**: ZERO blue/lavender post-LUT tinting over 0%-sat paper/noir; ZERO dark `#0038FF` text on dark scrims (use solid `#0038FF` badge + `#FFFFFF` text); ZERO yellow/gold/beige; ZERO macOS dots; ZERO raw OS emojis.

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

- Active hero text stays locked sharp at `focusZ` inside `1920x1080` bounds (`audit_stage_25d.py`). Always verify `design_tokens.assert_glyphs_covered({...})` and `make_mobile_preview(img, 390)`.

---

## 3. Video-as-2.5D-Canvas, Flow Start/End Frames & Embedded/Pinned 3D UI

- **`video_real` Mode A — Full 2.5D Motion Graphics Over Real Footage (DEFAULT!)**:
  - **NEVER reduce a 15–20s real-video scene to "darkened footage + plain centered white text"!**
  - Pre-extract graded frames via `stage2d_and_ip.extract_video_frames_for_stage(mp4, out_dir, grade="cinema_scrim")`, mount `StageVideoBg.mount(vp, { dir, count, fps, t0 })` inside a full HTML stage, and compose rich SVG data flows, live verification dashboards, `Shot` clip-path spotlights, tactile 2D props, multi-depth `CinemaCamera25D` parallax, and causal `StageIPBridge` IP interactions right over the live footage!
- **`video_real` Mode B — Pure Proof Footage**: `VideoBackgroundPlate(..., grade="raw")` + minimal source tag + 1-line subtitle (ZERO fake zoom drift!).
- **`video_ai` Start + End Pairs**: Generate BOTH `*_start.png` (pre-climax) and `*_end.png` (post-climax) locked to `#2A1A17` cel-shaded comic linework.
- **3D Embedded Screens + Crisp Pins**: Mount opaque `place_2d_screen_in_3d` / `place_animated_screen_in_3d` (`alpha=255`, `anti_glare=True`) inside micro-voxel architecture, complemented by `draw_pinned_3d_labels(..., cue_binder=binder)`.

---

## 4. Dual-Eye Transparent Lip-Sync & Causal Physical-Coupling IP (ZERO Mannequin Standing!)

- **Transparent Mouths + Local-Skin Erasure (`scripts/key_ip_poses.py`)**:
  - Built-in `assets/default_ip/` poses are cleanly mouth-erased and paired with 100% transparent-background `mouth_*.png` (`UPPER_LIP_RATIO = 0.25`, ZERO hardcoded warm-peach blobs!).
  - Key custom `2×2` chroma sheets with `scripts/key_ip_poses.py` (dual-eye `blue_iris -> white_sclera -> blush_core` detection + nose-skip + local-skin Telea erasure + `--mouth-override` if needed) and **visually inspect the 5-column `qa_lipsync.png` (`DETECT + 4 states`)** before Gate 2!
- **6 Causal 2.5D Physical-Coupling Primitives (`StageIPBridge`)**:
  1. **`pullSwapPanel(ip, oldEl, newEl, t, t0, dur)`**: IP grabs & yanks old panel off-screen while pulling new panel in on the same force vector.
  2. **`rideBarOrChart(ip, barEl, t, heightPx, { velocity })`**: IP perches atop a live growing/crashing bar or headline — rising with surges and tilting/panicking on crashes!
  3. **`magnifyingLensScan(ip, revealEl, t, t0, t1, pathPts, { lensRingEl })`**: IP's loupe center live-drives `clip-path: circle(r at lx ly)` on a razor-sharp zoomed X-ray layer!
  4. **`slapScatterElements(ip, targetEls, t, tImpact)`**: IP swipes/slaps myth text or cards -> ballistic scatter + Newton's-3rd-law IP recoil!
  5. **`peelCurtainReveal(ip, curtainEl, t, t0, dur)`**: IP grabs top/side curtain ledge and pulls it across the frame to bridge worlds!
  6. **`liftHeroProp(ip, propEl, t, t0, dur)`**: IP physically hoists a hero stat or prop up into center spotlight!
  *(Plus `pushCardIn`, `recoilOnImpact`, `peekFromEdge`, `slideToTarget`, `exitClean`, and Z-layer depth sandwiching behind blurred foreground props / in front of monumental background text!)*
- **True 3D World Talking IP (`voxel_engine.py`)**: Place IP directly inside 3D Blender halls via **`place_talking_ip_in_3d(...)`** + **`animate_3d_ip_motion(...)`** so IP interacts with 3D lighting, DOF, and architectural pillars (NEVER leave 3D scenes IP-empty or trapped as a flat corner sticker!).
