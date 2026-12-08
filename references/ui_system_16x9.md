# 16:9 Editorial UI, Pure Color, Typography Hygiene & Video Overlay Constitution (`v8.0.0`)

Single Source of Truth: [`../engine/design_tokens.py`](../engine/design_tokens.py) · [`../engine/stage2d_and_ip.py`](../engine/stage2d_and_ip.py) · [`../engine/camera_25d.js`](../engine/camera_25d.js) · [`../engine/kinetic_type.js`](../engine/kinetic_type.js) · [`../engine/word_sync.js`](../engine/word_sync.js) · [`../engine/stage_ip_bridge.js`](../engine/stage_ip_bridge.js) · [`../scripts/audit_stage_25d.py`](../scripts/audit_stage_25d.py).

---

## 0. Narrative-First Anti-Moving-PPT Visual Design

1. **Audio vs. Visual Division of Labor & The Mute Test**:
   - Voiceover + bottom 1-line subtitle (`<= 18` chars/beat) carry full spoken prose; the visual stage NEVER duplicates spoken prose as bulleted slides (`Title + Bullets` strictly banned).
   - Every beat must pass the **Mute Test** (`visual_enactment`, `camera_intent`, `transition_bridge` in `build/storyboard_spec.json`): with sound muted, concrete visual action, live artifacts, physical quantities, or cause-and-effect state changes make the logic self-evident.
2. **Anti-Card-Spam Frameless Composition (`<= 30%` `.ed-card`)**:
   - At least `70%` of 2.5D beats use frameless primitives in `design_tokens.py`:
     - **`.ed-bare-stage`**: Monumental display + metric typography directly on the open `#ECECEB` grid or `#08090C` matte noir canvas.
     - **`.ed-split-duel`**: Full-bleed 50/50 stark paper vs. noir/accent duel (zero nested cards).
     - **`.ed-stat-takeover`**: Giant metric KPI (`--fs-metric`) + hairline `.stat-rule` + punchy verdict.
     - **`.ed-highlight-bar` + `.hl-sweep`**: Accent marker bar sweeping behind/under focal keywords.
     - **`.ed-diagram-bare`**: Open-canvas SVG arrows, graphs, equations, and timelines directly on the grid.
     - **`.ed-curtain-panel`**: Full-bleed editorial curtain pulled into view by `StageIPBridge.ipPullCurtain()`.
   - Reserve **`.ed-card` / `.ed-card-active`** (`<= 30%`) strictly for genuine software UI, terminal proof, or archival evidence.
3. **Single-Focus Hierarchy & Evidence Spotlight**:
   - When multiple elements share the stage, keep ONLY the active spoken subject 100% sharp; dim inactive siblings (`ed-focus-dim`: `blur(6.5–7.5px) brightness(0.48–0.76) saturate(0) scale(0.965)`).
   - Cite documents/reports via full-page blurred/dimmed backing with a razor-sharp `clip-path: inset(...)` accent spotlight (`Shot`).
   - Replace bulleted lists with single-focus `Ticker` replacement, negation with `0%` B&W `FallAway` / `dimAt` / `multiply` crimson stamp, and use solid SVG arrows with `markerUnits="userSpaceOnUse"`.
4. **Zero-Snap Word-Locked Kinetic Typography (`word_sync.js` + `kinetic_type.js`)**:
   - NEVER use instant `opacity: 0 -> 1` text snaps or dimmed pre-spoilers (`opacity: 0.35`).
   - Bind every reveal to `WordSync.start()` / `WordSync.gateVisibility()` (`visibility: hidden` until spoken cue) + `KineticType` (`applyMaskSlide`, `applyPopStamp`, `applyHighlightSweep`, `applyOdometer`, `applyTypewriter`).

---

## 1. Pure Color Discipline (`2 × 2` Monochrome + Single Accent)

All 2D/2.5D stages, 3D-mounted signage, overlays, and photographic cutouts maintain **0%-saturation (`R == G == B`) monochrome neutrality** paired with **ONE focal accent**:

- **2 Monochrome Surfaces (`data-surface`)**:
  1. **`paper` (`#ECECEB`)**: Matte silver-grey collage grid (`48px` `rgba(12,13,16,0.085)` lines), `#FFFFFF` floating cards, `#0C0D10` ink display type, `1px solid rgba(12,13,16,0.14)` hairlines.
  2. **`noir` (`#08090C`)**: Matte black paper grain, pure `#FFFFFF` display type, `1px solid rgba(255,255,255,0.13)` hairlines.
- **2 Focal Accents (`data-accent`)**: **`orange` (`#F25114`)** or **`klein` (`#0038FF` / `#0A3BFF`)**. (*Emergency Crimson `#E61E2A` reserved exclusively for rejection stamps or system-failure cues `<= 10%` frame area.*)
- **3D Color-Management Alignment**: Use `Standard` view transform for `klein_noir` (pure blacks + true `#0038FF`) and `AgX - High Contrast` for Orange palettes via shared `create_look_kit(...)`.
- **Strict Pure-Color Bans**:
  - **ZERO** blue/lavender post-LUT tinting over 0%-sat `paper #ECECEB` / `noir #08090C` canvases.
  - **ZERO** high-contrast B&W chessboard floors in 3D (use `make_distance_fade_floor(...)` pure shader fade).
  - **ZERO** yellow, champagne gold, warm beige, or cream gradients.
  - **ZERO** macOS traffic-light dots (use `PT Mono` coordinate strips) and **ZERO** raw OS color emojis (use `ICON_SVG` `1.75px` strokes or 0%-sat cutouts).

---

## 2. Typography Hygiene & Smartphone-First Legibility

- **Font Synthesis & Fallback Lock**: Declare `@font-face` weight range `100 900` with **`font-synthesis: none`** (no faux-bold/italic smearing). Include CJK fallback in `--font-metric` and style metric suffixes consistently with **`.ed-metric-unit`**.
- **Cross-Scene Role Consistency**: Maintain exact role-to-font assignment across 2.5D, Video overlays, and 3D signage:

| Role Key | Font | 1080p Mobile Floor (`MOBILE_TYPE_FLOOR_1080P`) | Craft Rule |
| :--- | :--- | :--- | :--- |
| `hero_title` | **`HouZunSongTi` 猴尊宋体** | **`96–220px`** (`--fs-hero`) | Monumental focal keywords & verdicts; `+12%` optical scale + `0.35–0.45px` stroke. |
| `metric_num` | **`DIN Condensed Bold`** | **`88–180px`** (`--fs-metric`) | High-impact metrics (`--font-metric` CJK fallback + `.ed-metric-unit`). |
| `body_cn` | **`Smiley Sans` 得意黑** | **Subtitle `54–62px` / Pills `44–56px`** | Pure-white bottom 1-line captions (`<= 18` chars/beat) over `rgba(10,11,15,0.84)` pill. |
| `ui_prose` | **`Glow Sans SC` 未来荧黑** | **Card Title `>= 46px` / Phrase `>= 36px`** | Concise scannable phrases only — zero dense micro-paragraphs. |
| `index_num` | **`Cochin Italic`** | **`48–64px`** | Sculpted editorial indices (`01.`, `01 / 02`). |
| `inline_en` | **`Baskerville`** | **`>= 30px`** (or BG bleed) | Supporting English typographic contrast. |
| `tag_mono` | **`PT Mono`** | **`>= 26px`** (`--fs-label`, absolute floor) | Coordinate headers (`01. SOURCE // ...`). |

- **Sharpness & Bounds Hygiene**:
  - Active hero text MUST stay locked sharp at `focusZ` and strictly inside `1920x1080` bounds (enforced by `audit_stage_25d.py` `font_and_framing_hygiene`).
  - Always run `design_tokens.assert_glyphs_covered({...})` before rendering any text board/subtitle track, and verify mobile legibility via `stage2d_and_ip.make_mobile_preview(img, phone_w=390)`.

---

## 3. Polarized Video Typography & 3D-to-2D Crisp Pin Labels

- **`video_real` Polarized Modes** (never combine tiny corner text boxes with fake zoom drift):
  - **Mode A — Typography as Hero**: `VideoBackgroundPlate(..., grade="cinema_scrim")` + `draw_video_hero_statement(...)` — monumental center or rule-of-thirds typography at `> 10:1` contrast.
  - **Mode B — Footage as Pure Proof**: `VideoBackgroundPlate(..., grade="raw")` — clean full-bleed footage + minimal source tag + 1-line bottom subtitle.
- **`video_ai` Cel-Shaded Conditioning**: Lock `1920x1080` first-frame plates (`assets/video_ai/ref_frames/`) to the white-hair IP's hand-drawn dark-ink (`#2A1A17`) cel-shaded style paired with a single clear monotonic camera move.
- **3D-to-2D Crisp Pin Labels**: Export object screen projections via `rig.export_manifest(out_json, pin_objects=...)` and render razor-sharp 1080p telemetry/labels with `stage2d_and_ip.draw_pinned_3d_labels(...)` — zero 3D motion blur on readable UI pins.

---

## 4. Free Z-Layer Spatial IP, Auto-Lip-Sync & Compositing Rules

- **Spatial Z-Layer IP**: Mount IP inside `CinemaCamera25D` via `StageIPBridge.mountStageIP(stageEl, { camera, ipDir, customDir, heightPx: 780, z: 0 })` (`ip_baked_in_stage: true`) so IP interacts freely with foreground and background Z layers.
- **Custom Poses & Lip-Sync**: Key `2x2` chroma-green sheets via `scripts/key_ip_poses.py` (emits `manifest.json`, `manifest_browser.js`, `qa_lipsync.png`) and drive mouth states via `scripts/extract_lipsync.py` (`lipSync.json`, `lipSync_browser.js`).
- **Compositing Safeguards**:
  1. Paint 3D screen textures (`place_2d_screen_in_3d` / `place_animated_screen_in_3d`) on 100% opaque (`alpha=255`) backgrounds.
  2. Resize RGBA sprites exclusively via `PIL Image.Resampling.LANCZOS` (never `cv2.INTER_AREA`).
  3. Pair directional key/fill lights with localized low-wattage bay lights (zero shadowless `>500W` floods).
  4. Use `--engine eevee` as default for 1080p masters (`--engine cycles` only for hero stills or short openers).
