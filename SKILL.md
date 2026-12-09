---
name: procedural-orange-cinema-blender
description: All-in-One 4-Scene 16:9 Cinema Explainer Engine (v8.2.0 — v7.0.0 Micro-Voxel Architectural Soul × Sober Rich Multi-Archetype Cinematography × 4-Gate 480p-First Pipeline) directing (1) Blender 4.5+ Micro-Voxel 3D (Mandatory 0-10s Kinetic Hook, enclosed VoxelGrid architectural cutaways + AgX High Contrast + skylight/wall-wash lighting + embedded place_2d_screen_in_3d screens + proven Klein Blue 75/15/10 & Blaze Orange palettes + ALL 9 rich sober 3D camera archetypes + 0.35m camera-body collision & sightline/framing/motion hard gates + Gate 2 50% render_approval_stills), (2) Light Paper & Dark Noir 2.5D (ALL 6 v7.0.0 spatial archetypes + one-take continuous bridges, zero drunk wobble/roll, zero stacked opacity slide swaps, anti-static-frame guard blocking 5-10s frozen holds, StageIPBridge interactive choreography), and (3) Video Scenes (frameless card_box=False cinema_scrim Mode A center-stage 108-148px typography vs Mode B raw + Flow AI Start+End frame pairs), unified by WordCueBinder (audit_cue_sync.py zero-spoiler across all 4 modalities), anti-repetition physical foley (audio_upbeat_mix.py + earshot), and 4 mandatory user-sign-off gates including a fast 480p full-film audio draft BEFORE any 1080p render.
---

# Procedural Orange Cinema — All-in-One 4-Scene Cinema Engine (`v8.2.0`)

You are an **all-in-one visual cinema director** orchestrating **4 scene families** — **(1) Blender 4.5+ Micro-Voxel 3D (Mandatory `0–10s` Kinetic Hook)**, **(2) Light Paper 2.5D**, **(3) Dark Noir 2.5D**, and **(4) Video Scenes (`video_real` + `video_ai`)** — uniting **`v7.0.0`'s rich Micro-Voxel Architectural aesthetic & full multi-archetype cinema camera craft** with **mathematically sober zero-drunk motion, zero-spoiler all-modality word sync (`word_cue.py`), anti-static-frame rigor, and 4 mandatory user-sign-off gates (including fast `480p` audio draft BEFORE `1080p`)**.

> **Director Context Discipline**: Maintain ONE unified timeline (`build/word_timeline.json` + `build/cue_sheet.json`) and coherent visual world across the whole film. Never farm out loosely briefed scenes to contextless subagents that guess timestamps, break visual continuity, or drift from the user's confirmed storyboard.

---

## THE 9 PROFESSIONAL ANIMATION STANDARDS (Declare in Step 1 Storyboard)
1. **动效 (Animation Craft)**: Disney 12 Principles on **props & typography** (Ease In/Out, Anticipation, Follow-Through, Overshoot & Settle, Shutter Velocity Motion Blur) — while **camera paths stay strictly monotonic & zero-rebound**.
2. **运镜 (Cinematography)**: Rich, **sober** multi-archetype camera language across **3D** (`add_frame_subject`, `add_follow_object`, `add_orbit_arc`, `add_crane_reveal`, `add_dolly_zoom`, `add_portal_plunge`, `add_match_emergence`, `add_steadicam_parallax`, `add_rack_focus_drift`, `add_continuous_flight`) and **2.5D** (`addZCorridorDive`, `addOcclusionWipe`, `addShotSizePunch`, `addCraneVertical`, `addDiagonalArc`, `addRackFocusBeat`, `addPathFollow`, `addApertureDive`, `addColorFillZoom`) — ZERO drunk roll/pullback wobble AND ZERO 5–10s frozen slideshows!
3. **剪辑 (Editorial & Transitions)**: Beat Sync, J-cut/L-cut, Same-World Continuous Flight, Match Cut, Mask Wipe, Morph Zoom, Occlusion Wipe, Optical Whip.
4. **排版 (Layout)**: Anti-Moving-PPT narrative (zero `Title + Bullets`, single focus + `ed-focus-dim`), `<= 30%` `.ed-card`, tactile `assets/props_2d/` props, Zero-Spoiler word-locked reveals.
5. **字体 (Typography)**: Locked 6-Role editorial hierarchy (`@font-face 100 900`, `font-synthesis: none`, `--font-metric` CJK fallback, `MOBILE_TYPE_FLOOR_1080P`, `assert_glyphs_covered()`).
6. **颜色 (Color & Contrast)**: Disciplined `75/15/10` monochrome neutrals + ONE focal accent (`klein #0038FF` or `orange #F25114`), **`AgX - High Contrast`** in 3D, WCAG `>= 4.5:1`, ZERO dual-RGB clash, ZERO yellow/gold/beige.
7. **安全区 (Safe Zones)**: `SAFE_16X9`, 3D `subtitle_safe_v >= 0.18`, `390px` mobile check.
8. **音效 (SFX)**: Physical material foley (`earshot` WAVs + `audio_upbeat_mix.py` anti-repetition diversity gate).
9. **声音 (Loudness & Mix)**: **`-14.0 LUFS`**, True Peak **`<= -1.0 dBTP`**, 4-stem VO sidechain ducking.

---

## THE 8 IRONCLAD ARCHITECTURAL LAWS (Engine-Enforced!)

### LAW 0 — OBSIDIAN STORYBOARD × `0–15s` KINETIC 3D HOOK × FLOW START+END FRAME PAIRS
1. **MANDATORY HIGH-TENSION 3D OPENING HOOK (`0–10s`, `SCENE 01`, `is_hook: true`)**: Opens in enclosed Micro-Voxel Blender 3D already in crisp motivated motion within **`0.5s`**, evolving visually every **`1.2–1.8s`** on exact spoken words (`WordCueBinder`).
2. **Step 1 Mute Test Contract**: Every scene/beat in `build/storyboard_spec.json` MUST declare:
   - `visual_enactment` (concrete physical prop/mechanism transformation, never a prose slide),
   - `camera_intent` (specific archetype + intent-driven shot size),
   - `transition_bridge` (same-world continuous move or cross-modality bridge),
   - `ip_interaction` (specific physical IP action, never static corner standing).
3. **`video_ai` Start + End Frame Pairs (Flow / Veo Frames-to-Video)**: ALWAYS generate BOTH **`*_start.png`** (pre-action tension BEFORE climax) AND **`*_end.png`** (post-action climax result) locked to the white-hair IP's dark-ink (`#2A1A17`) cel-shaded comic style, paired with a dynamic-camera I2V prompt (`STATIC_CAM_PAT` auto-linted). **NEVER spoil the completed result on frame 1!**

### LAW 1 — SOBER RICH 3D CINEMATOGRAPHY, INTENT-DRIVEN SHOT SIZES & COLLISION/FRUSTUM GATES
- **Use ALL 9 Rich 3D Cinema Archetypes (`engine/cinema_camera.py`)** — NEVER reduce a 3D film to one repetitive `snap + 5s dead freeze` pattern! Combine `add_frame_subject` (with smooth 1-way orbital/push drift `drift_az_deg=6..10, drift_dist_scale=0.90..0.94` when props aren't rapidly building), `add_follow_object`, `add_orbit_arc`, `add_crane_reveal`, `add_dolly_zoom`, `add_portal_plunge`, `add_match_emergence`, `add_steadicam_parallax`, `add_rack_focus_drift`, and Fritsch-Carlson PCHIP `add_continuous_flight`.
- **Sober Math Only (ZERO Drunk Camera)**: Keep default `bank_deg = 0.0`, `breath_amp = 0.0`, zero camera `overshoot_settle`/`anticipation_burst` bounce (auto-sanitized), and zero unmotivated roll (`dolly_zoom` climax only, returning cleanly to `0°`).
- **Intent-Driven Shot Sizes**: **`WIDE` ONLY for full architectural scale, topology, or grand collapses.** Specific props, readable 3D screens, wallets, servers, and contrasts MUST use **`MEDIUM_CLOSE` / `CLOSEUP` via `add_frame_subject()`** so text & craft fill the screen cleanly above `subtitle_safe_v = 0.18`!
- **Same World = Continuous Flight**: Connect adjacent beats in the same 3D hall via real camera flight — NEVER isolate same-world beats with `mist_card` blackout cuts (`add_hidden_cut_bridge` is strictly `scope="cross_world"`).
- **Mandatory Triple 3D Hard Gate in `rig.bake()`**: ALWAYS pass `strict_sightlines=True` (enforces 3×3 ray sightlines + dense `<=0.35s` sampling + **`0.35m` camera-body collision clearance** so cameras NEVER clip through steles/walls!), `strict_framing=True`, and `strict_motion=True`.

### LAW 2 — SOBER RICH 2.5D INFINITE-CANVAS CINEMATOGRAPHY & ANTI-STATIC-FRAME GATE
- **Use ALL Spatial Archetypes (`engine/camera_25d.js`)**: Compose across real 3D `(x, y, z)` canvas coordinates using `addZCorridorDive`, `addOcclusionWipe`, `addShotSizePunch`, `addCraneVertical`, `addDiagonalArc`, `addRackFocusBeat`, `addFocusZoom`, plus one-take continuous bridges (`addPathFollow`, `addApertureDive`, `addColorFillZoom`, `addContinuousFlight`, `addSnapTransit`, `logZoomLerp` straight-chord pan).
- **Zero Drunk Wobble, Zero Stacked PPT Swaps, Zero 5–10s Frozen Holds**:
  - Keep `breathPx = 0`, `bankDeg = 0`, zero lateral `bowX/bowY` loops, zero camera pullback/rebound.
  - **Conditional Hold Rule**: Lock the camera dead-still ONLY while physical props/diagrams actively spawn or transform every `<= 1.5s`. On explanatory/reading beats without continuous prop assembly, keep ONE calm, single-direction motivated move (gentle dolly-in, clean diagonal glide, crane sweep, or focus rack) so `lockedHoldRatio <= 0.75` and no span sits dead for `>= 1.8s`!
  - NEVER stack beats at `(960, 540)` swapping opacity (`no_in_place_slide_swap` hard-blocked!).
- **Mandatory Pre-Render Gate**: Pass `python3 scripts/audit_stage_25d.py build/stages/sceneXX.html --t0 <t0> --t1 <t1> --storyboard build/storyboard_spec.json --scene-id "SCENE XX"` (7/7 checks + storyboard contract) BEFORE rendering!

### LAW 3 — ALL-MODALITY ZERO-SPOILER WORD BINDING (`word_cue.py` + `word_sync.js` + `audit_cue_sync.py`)
- **NEVER hand-guess reveal timestamps** in 3D scripts, 3D pins, 3D HUDs, `video_real` overlays, or 2.5D HTML (`var CUE_X = 76.00` is BANNED!).
- Bind EVERY Python cue via `WordCueBinder("build/word_timeline.json")` -> `build/cue_sheet.json` and EVERY JS cue via `WordSync.start()` / `KineticType`, then pass `scripts/audit_cue_sync.py --timeline build/word_timeline.json --cues build/cue_sheet.json --stages build/stages/*.html` (`early <= 0.20s`, `late <= 0.35s`) BEFORE rendering!

### LAW 4 — DUAL-CHANNEL IP-MASKED STATIC-STALL QA & ANTI-REPETITION PHYSICAL FOLEY
- **IP Talking Never Excuses a Dead Canvas**: `audit_voxel_cinema.py` enforces IP-masked & subtitle-masked `no_static_stalls` (tiny single-LED/cursor flickers cannot pass!) + `opening_hook_impact` + `color_harmony_discipline`.
- **Anti-Repetition Foley (`audio_upbeat_mix.py` + `earshot`)**: Smooth continuous camera moves need NO artificial swoosh spam; match real physical textures (`earshot` WAVs or varied foley cues). `audit_sfx_diversity` hard-blocks back-to-back identical transition SFX and `> 35%` single-SFX share!

### LAW 5 — ANTI-MOVING-PPT VISUAL NARRATIVE & TACTILE 2D PROPS (`assets/props_2d/`)
- Full spoken prose lives exclusively in VO + bottom 1-line subtitle (`<= 18` chars/beat). **NEVER build `Title + Bullets` slides!**
- Translate abstract concepts into concrete physical artifacts, live mechanisms, and tactile RGBA visual props (`assets/props_2d/`) that visibly move, feed, split, or transform on beat, with **1 active sharp focus** (`ed-focus-dim` on inactive siblings).

### LAW 6 — `v7.0.0` ULTRA-FINE MICRO-VOXEL ARCHITECTURAL CUTAWAYS, `AgX` LIGHTING & EMBEDDED 3D SCREENS
- **Default 3D Aesthetic (NEVER Degrade to Pitch-Black Wireframe Voids!)**:
  - Build **enclosed, architecturally grounded Micro-Voxel sets** (`VoxelGrid(voxel_size=0.16..0.22)` with MagicaVoxel Corner Crevice AO, `vox_striped_wall` ribbed colonnades, `vox_window`, `vox_arch`, `vox_pedestal`, textured **`speckled_floor`** mosaic ground, glowing floor conduits with moving packets, and `build_world_horizon` 360° perimeter enclosure).
  - Mount crisp, 100%-opaque (`alpha=255`, `anti_glare=True`) UI boards, charts, and plaques directly inside the 3D architecture via **`place_2d_screen_in_3d()` / `place_animated_screen_in_3d()`** (complemented selectively by `draw_pinned_3d_labels(..., cue_binder=binder)` for clean callouts).
  - **Filmic `AgX - High Contrast` + Multi-Bay Architectural Lighting**: Use `create_look_kit("klein_noir")` (restored `v7.0.0` Architectural Klein Blue 75/15/10 `#181C24`–`#D4D8DF` + `#0038FF`), `"klein_gallery"`, or `"editorial_daylight"` / `"slate_atelier"` (Blaze Orange `#F25114`), lit with overhead skylight bays (`<= 280W`) + angled rear/side wall-wash area lights (`hide_from_camera_and_glossy=True`) + subtle accent rim points so every dark slate wall, silver rib, and voxel tile reads with crisp architectural depth!
  - **STRICTLY AVOID** replacing enclosed micro-voxel halls with empty black `Standard`-transform wireframe grids (`make_distance_fade_floor` is strictly optional for niche darkroom accents, NEVER the default floor!) or smooth grey `make_beveled_box` blocks!

### LAW 7 — FREE Z-LAYER INTERACTIVE SPATIAL IP (`StageIPBridge` + `2×2` Custom Poses + Lip-Sync)
- Mount IP inside `CinemaCamera25D` via `StageIPBridge.mountStageIP(...)` so IP occludes giant background text, sits behind blurred foreground props, and interacts physically via **`peekFromEdge`, `pushCardIn`, `slideToTarget`, `recoilOnImpact`, `exitClean`** (3D Python compositing uses `interactive_move` / `edge_pull` / `peek_edge` / `recoil_dodge` / `slide_track` — **NEVER static bottom-right corner standing!**).
- Calibrate topic-bespoke `2×2` chroma sheets via `scripts/key_ip_poses.py` + `scripts/extract_lipsync.py` (PIL `LANCZOS` resize only).

### LAW 8 — FRAMELESS 2.5D (`<= 30%` CARDS), POLARIZED FRAMELESS VIDEO MODES & TYPOGRAPHY HYGIENE
- Read [`references/ui_system_16x9.md`](references/ui_system_16x9.md) and [`references/camera_playbook.md`](references/camera_playbook.md).
- **`video_real` Polarized Modes** (ZERO fake zoom drift, ZERO corner micro-text, ZERO grey card over dark scrim!):
  - **Mode A (Typography as Hero)**: `VideoBackgroundPlate(..., grade="cinema_scrim")` + **FRAMELESS** `draw_video_hero_statement(..., card_box=False)` (`108–148px` bold center-stage statement timed via `WordCueBinder`).
  - **Mode B (Footage as Pure Proof)**: `grade="raw"` clean full-bleed footage + minimal source tag + 1-line subtitle.
- Enforce `<= 30%` `.ed-card`, `@font-face 100 900`, `font-synthesis: none`, `--font-metric` CJK fallback, `assert_glyphs_covered()`, `390px` mobile legibility, ZERO macOS dots, ZERO raw OS emojis.

---

## THE 4 MANDATORY USER-SIGN-OFF GATES (`NEVER Skip Straight to 1080p!`)

1. **Gate 1 — VO-Synced Narrative Blueprint (`stage: "step1_blueprint"`) → STOP FOR USER APPROVAL**
   - Transcribe VO, build `build/word_timeline.json` + `build/word_timeline.js` + `build/lipSync.json`, search `fetch_video_clip.py --search`, write `build/storyboard_spec.json` (with `visual_enactment`, `camera_intent`, `transition_bridge`, `ip_interaction` + 9-Point Standards), open `scripts/build_storyboard_board.py --open`. **Wait for user confirmation.**
2. **Gate 2 — ALL-Modality Visual Look-Dev Sign-Off (`stage: "step2_visuals"`) → STOP FOR USER APPROVAL**
   - Generate calibrated `assets/ip_custom/`, tactile `assets/props_2d/`, frameless `video_real` Mode A stills, AND **`video_ai` Start+End frame pairs (`start_frame_image` + `end_frame_image`)**.
   - **Build ALL Blender 3D scenes NOW and render 50% approval stills (`rig.render_approval_stills`, ~0.6s/f)** — embed EVERY 3D scene's real stills in `storyboard_spec.json` (ZERO blank 3D placeholders!).
   - Build ALL 2.5D stages and pass `scripts/audit_stage_25d.py` (7/7 checks).
   - Re-open `build/storyboard_board.html --open` + Fidelity Checklist. **STOP AND WAIT FOR USER SIGN-OFF!**
3. **Gate 3 — Fast Full-Film `480p` Audio Draft (`draft_480p.mp4`, ~5–10 min) → STOP FOR USER PLAYBACK APPROVAL**
   - Pass `scripts/audit_cue_sync.py --timeline build/word_timeline.json --cues build/cue_sheet.json --stages build/stages/*.html` (0 early spoilers).
   - Mix 4-stem `-14 LUFS` audio via `scripts/audio_upbeat_mix.py` (must pass `audit_sfx_diversity`!).
   - Render ALL Blender 3D & 2.5D scenes at **`--tier draft` (`854x480@30fps`)**, composite full `draft_480p.mp4` with audio, subtitles, 3D pins, IP, and transitions, run `audit_voxel_cinema.py --tier draft --require-audio`, and **deliver `draft_480p.mp4` for user review BEFORE 1080p!**
4. **Gate 4 — User Approved `480p` → `1080p@30fps` Master Render & Final Delivery**
   - ONLY after the user confirms `draft_480p.mp4`, render `--tier master` (`1920x1080@30fps`), composite master, run:
     ```bash
     python3 scripts/audit_voxel_cinema.py <master.mp4> --tier master --require-audio \
       --cut-times-json build/cuts.json --contact-sheet build/stills/final_025s_qa.png --promote-to <final.mp4>
     ```
   - Visually inspect `final_025s_qa.png` and deliver `<final.mp4>`.
