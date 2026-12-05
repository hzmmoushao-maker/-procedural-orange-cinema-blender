---
name: procedural-orange-cinema-blender
description: Direct, invent, build, and render world-scale, cinema-grade fast-paced micro-voxel explainer films in Blender 4.5+ (AgX filmic color harmony, continuous 240m world horizon + atmospheric haze, zero collapsed floating LEGO slabs, unified 3D-space 2D-in-3D continuous camera portals with zero PPT wipes, true AE 0.45s snap-and-tail multi-axis whip-pan/orbit/dive cinematography, 30fps motion-blurred 480p rapid drafts upgrading one-flag to 1080p EEVEE Next raytraced masters, bespoke 48-64px pixel cast, 6-mode IP integration, and 128 BPM upbeat audio).
---

# Procedural Orange Cinema — Blender World-Scale Cinema Engine (`v2.0.0`)

Build **real, expansive, living micro-voxel worlds** shot with **true cinema camera craft** — NEVER collapsed floating LEGO slabs, NEVER garish rainbow neon toys, NEVER glacial frontal crawling, and NEVER PowerPoint 2D↔3D slide wipes!

---

## THE 5 IRONCLAD ARCHITECTURAL LAWS (Engine-Enforced + QA-Blocked!)

### LAW 1 — FULL WORLD-SCALE HORIZON (禁止“坍缩的小乐高舞台”!)
- **EVERY 3D scene MUST call `build_world_horizon(palette_name=..., kind=...)`** (`city_horizon` | `sunlit_campus` | `interior_hall` | `ocean_harbor`).
- Never leave a tiny `10m` voxel plate floating on a blank beige or pitch-black void! Build **foreground silhouettes + midground hero zone + expansive 240m horizon ground/water + 360° distant perimeter architecture + atmospheric volume haze** so every frame feels like **an entire real world stretching to the horizon**.
- Spread beats across **distinct spatial zones** (`15–35m` apart in the same vast world!) rather than cramming 4 signs shoulder-to-shoulder on one tiny shelf!

### LAW 2 — CURATED 75/15/10 CINEMA COLOR HARMONY (`AgX` — 禁止花里胡哨彩虹塑料感!)
- `setup_eevee_tier()` enforces **`AgX` + `AgX - Medium High Contrast`** and ships curated low-saturation palettes in `PALETTES` (`editorial_daylight`, `twilight_harbor`, `slate_atelier`, `golden_campus`).
- **75% of every frame MUST be calm, low-saturation architectural neutrals** (warm cream/linen, oak wood, muted slate, deep twilight indigo), **15% secondary muted tone**, and **<=10% ONE disciplined hero accent** (e.g. Blaze Orange `#E8551E` + soft warm gold highlights).
- **STRICTLY BANNED**: Mixing full-saturation electric cyan (`#00FFFF`), screaming yellow (`#FFFF00`), fire-engine red (`#FF0000`), and neon green (`#00FF00`) together on pure `#000000` black! `audit_voxel_cinema.py` (`color_harmony_discipline`) automatically FAILS rainbow clutter.

### LAW 3 — UNIFIED 3D-SPACE 2D-IN-3D CONTINUOUS CAMERA (禁止 PPT 翻页转场!)
- **PowerPoint wipes (`iris_wipe`, `directional_wipe`, flat static PIL slides) are DELETED and BANNED!**
- Whenever the script needs 2D browser windows, chat tabs, code editors, primary-source documents, or charts, render them as sharp PNG textures (`draw_browser_card`, `draw_summary_card`, `draw_pixel_grid_panel`) and **mount them directly INSIDE Blender's 3D camera space via `place_2d_screen_in_3d()`**!
- **How 3D ↔ 2D ↔ 3D transitions actually work**:
  1. **Screen-Dive Portal**: 3D camera snaps rapidly (`0.42s`, `snap_whip` + motion blur) straight INTO a glowing 3D monitor glass -> flies smoothly through a **3D depth-of-field corridor of tilted floating browser windows** (real perspective, banking, DOF focus rack across windows — NEVER a flat static grid!) -> **whip-plunges straight through/past the exploding UI glass** into the next vast sunlit 3D architectural world behind it!
  2. When splicing two separately rendered Blender `.mp4` worlds, use **ONLY `optical_whip_bridge()`** (`0.24s` heavy motion-blurred directional camera whip-pan) OR an **in-camera foreground pillar parallax wipe**!

### LAW 4 — TRUE AE SNAP-AND-TAIL MULTI-AXIS CINEMATOGRAPHY (禁止慢吞吞正面平移!)
- **NEVER** stretch one sluggish camera crawl across 4 seconds at eye level!
- **ALWAYS use `bake_cinema_beats()`** (defined in `engine/voxel_engine.py`):
  - **Snap Transit (`0.38–0.55s`, `curve="snap_whip"`)**: Explosive motion-blurred camera leap (big distance + dramatic yaw/pitch/focal-length change) landing cleanly on the spoken beat!
  - **Silky Long-Tail Coast (`1.2–2.2s`)**: Smooth decelerating `drift_pos` / `drift_tgt` micro-glide while the viewer absorbs the gag — zero dead freeze, zero glacial creep!
- **Mandatory Multi-Axis Angle Diversity**: Rotate aggressively across consecutive beats — High-Angle 40° Aerial Dive -> Low-Angle -8° Hero Close-Up -> 70° Side-Profile Orbit -> 78° Top-Down Pitch Flip -> Screen-Dive Z-Plunge!
- **No top chapter progress bar** unless the user explicitly asks for one.

### LAW 5 — STRICT ANTI-TEMPLATE + FIRST-5s HOOK + 6-MODE IP + 30fps 480p DRAFT -> 1080p MASTER
- **Anti-Template Originality**: Never reskin a previous demo's layout or props. Pitch **3 divergent First-5s Hook concepts** in Stage 1 and make Frame 1 (`t=0.0s`) an unforgettable visual hook!
- **Rich 6-Mode IP × Scene Integration**: Combine at least **3 distinct modes** per film (`place_ip_in_3d_world`, `composite_depth_sandwich`, `center_stage`, `slide_track`, `scale_push`, `peek_edge`, `recoil_dodge`, plus `draw_ip_emotion_vfx`).
- **Dual-Tier Single-Source Pipeline**:
  - **`--tier draft` (DEFAULT)**: **`854×480 @ 30fps`** WITH **real 2-step shutter motion blur & Tilt-Shift DOF** (`samples=4`, ~0.18s/f) so whip-pans and screen dives look 100% silky even during draft review! Present the 480p draft to the user first.
  - **`--tier master` (FINAL)**: Flip ONE flag after approval -> **`1920×1080 @ 30fps`**, `16×2` EEVEE Next Raytracing GI + GTAO + Optical Bloom + AgX!

---

## 3-Stage Production Workflow
1. **Stage 1 — Verbatim Timing & World-Scale Blueprint**: Transcribe exact VO timestamps (never alter copy), pitch 3 divergent `0–5s` hooks, pick ONE cohesive `PALETTES` preset per world, design a unified 3D world (including 3D-mounted 2D screen zones!), and map every `1.5–3.0s` clause to a dramatic multi-axis `bake_cinema_beats` station + IP mode.
2. **Stage 2 — Look-Dev Stills + Full `480p @ 30fps` Motion-Blurred Draft**: Render 6–8 Look-Dev stills first (inspect via `read_file` for ZERO void edges, ZERO rainbow clash, ZERO tofu `□` glyphs, ZERO blocked faces!). Render full `480p @ 30fps` draft, composite IP/captions + 128 BPM `-14 LUFS` audio, pass `scripts/audit_voxel_cinema.py --tier draft --require-audio`, watch end-to-end via `read_file`, and get user approval!
3. **Stage 3 — One-Flag `1080p` Master Render**: Flip `--tier master`, composite at 1080p, pass `audit_voxel_cinema.py --tier master --require-audio --promote-to ...`, watch final MP4 via `read_file`, and deliver.
