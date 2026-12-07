# 16:9 Editorial Monochrome UI & Typography Constitution (`v2.0`)

Single Source of Truth: [`../engine/design_tokens.py`](../engine/design_tokens.py).

> **ANTI-TEMPLATE IRON RULE**: This specification locks **surfaces, typography, border weights, safe zones, and atomic 2D micro-motion physics** — NEVER rigid slide layouts! Every film MUST invent fresh topic-driven worlds, physical visual metaphors, props, and compositions from the new script. Never recycle a previous episode's layout!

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

## 2. Locked 6-Role Editorial Typography + Automated Glyph Preflight

| Role Key | Font | Usage | Craft Rule |
| :--- | :--- | :--- | :--- |
| `hero_title` | **`HouZunSongTi` 猴尊宋体** | Monumental keywords, section titles, paper stamps | `+12%` optical scale compensation; use `WebkitTextStroke: 0.35–0.45px` + `paintOrder: stroke fill` instead of faux bold; widen tracking (`0.12–0.16em`) on wide strokes (`习/生/醒/器`). |
| `body_cn` | **`Smiley Sans` 得意黑** | Crisp short accent pills & decoupled bottom subtitles | Single-line `<= 22` chars; never stuff paragraphs. |
| `ui_prose` | **`Glow Sans SC` 未来荧黑** (`Bold`/`Book`) | Multi-line card body, technical callouts, document text | Clean Swiss legibility on dense 2.5D boards. |
| `index_num` | **`Cochin Italic`** | Sculpted editorial indices (`01.`, `01 / 02`) & quotes | Replaces boxy numbered badges. |
| `metric_num` | **`DIN Condensed Bold`** | High-impact tall condensed numbers (`5.4×`, `99%`, `2026`) | Reserve for KPI counters & ratios; add generous top margin above tall ascenders. |
| `inline_en` | **`Baskerville`** | Inline English nouns, italic sub-accents, **`480–520px` `5–6%` BG bleed words** | Instant gallery poster depth without visual clutter. |
| `tag_mono` | **`PT Mono`** | Coordinate headers (`01. SOURCE // ...`), timestamps, URLs | Crisp humanist typewriter metadata. |

- **Mandatory Preflight**: ALWAYS call `design_tokens.assert_glyphs_covered({...})` before rendering ANY 2D/3D text board or subtitle track so missing glyphs (`□` tofu boxes) fail fast before GPU time is spent.

---

## 3. Deterministic 16:9 (`1920×1080`) Safe-Zone Contract (`SAFE_16X9`)

- **Top Frameless Tag Zone**: `y: 42..116` (`left x: 72..612` or `right x: 1308..1848`) — sculpted `Cochin Italic 01.` + `HouZunSongTi` label, zero thick black box, only shown when a beat genuinely introduces a new chapter/concept.
- **Hero Visual Stage**:
  - No foreground IP: `x: 96..1824, y: 118..926`
  - Foreground IP on right: `x: 88..1556, y: 118..926`
  - Foreground IP on left: `x: 364..1832, y: 118..926`
- **Dedicated Foreground 2D IP Bays**:
  - `ip_bay_left`: `x: 24..340, y: 592..1080` (`316×488`)
  - `ip_bay_right`: `x: 1580..1896, y: 592..1080` (`316×488`)
- **Decoupled Cinema Subtitle Zone**: `x: 340..1580, y: 954..1052` — strictly disjoint from both IP bays (`0px` overlap!), translucent dark veil + `Smiley Sans` pure white + subtle shadow (zero thick outline, zero colored triangle).
- **3D Framing IP-Bay Clearance Rule (`v3.4.0`)**: When framing Blender 3D cameras and foreground props, actively leave open floor or negative breathing space in whichever bottom corner hosts the foreground 2D IP (`ip_bay_left` or `ip_bay_right`) so the IP host NEVER clips a 3D monitor corner or foreground plaque!
- **3D Backdrop Tag Legibility Rule (`v3.4.0`)**: On pure 2.5D canvases (`paper` / `noir`), keep `draw_frameless_tag(..., backdrop_veil=False)` completely frameless. When overlaying section tags on textured sunlit/wooden 3D Blender scenes, pass **`backdrop_veil=True`** so a subtle dark translucent veil (`rgba(10,11,15,0.70)` + `1px` hairline) keeps `01. ...` razor-legible over dark wood rafters or bright highlights!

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
