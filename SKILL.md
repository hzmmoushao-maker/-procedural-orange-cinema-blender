---
name: procedural-orange-cinema-blender
description: Direct, invent, build, and render original, script-driven fast-paced knowledge-explainer and tech-story films in Blender 4.5+ True Micro-Voxel 3D Dioramas (baked MagicaVoxel corner AO, EEVEE Next Raytracing GI, Optical Bloom, Tilt-Shift DOF, Shutter Motion Blur, bespoke 48-64px warm-ink pixel characters/props, 3D sculpted voxel typography) combined with bespoke 2D editorial/diagram stages, script-reactive multi-pose prop-free IP acting, and 128 BPM upbeat BGM + synced foley (-14 LUFS). Built on two non-negotiable laws: (1) STRICT ANTI-TEMPLATE ORIGINALITY — every script invents a fresh physical world, fresh visual metaphors, fresh props, bespoke IP choreography, and an unforgettable First-5-Seconds Hook (NEVER copy-pasting or reskinning a previous demo's layout or acts); (2) SINGLE-SOURCE DUAL-TIER RENDERING — defaulting to blazing-fast 480p ordinary pixel-3D drafts (--tier draft) for full-film iteration and approval, then flipping ONE flag (--tier master) for 1080p Blender EEVEE Next cinema final rendering with zero code rewrite.
---

# Procedural Orange Cinema — Blender Micro-Voxel Edition (v1.1 Anti-Template)

Direct and render fast-paced, visually inventive explainer films where **every spoken idea becomes an original physical micro-voxel diorama, bespoke pixel animation, or tactile 2D editorial visual**.

---

## IRONCLAD CONSTITUTION (Violating Any Law = Immediate Redo!)

### LAW 1 — STRICT ANTI-TEMPLATE ORIGINALITY (严禁套模板 / 严禁换汤不换药)
- **NEVER reuse a previous film's act structure, room floorplan, prop lineup, opening shot, character roster, or 2D layout.**
- Do NOT default to "Night City Plaza -> 2-Story Loft -> Conveyor Evidence Board"! That was ONE specific demo for ONE specific script — **never a template!**
- Every single script MUST invent **100% bespoke worlds, props, metaphors, cast, and transitions** derived directly from ITS OWN nouns, verbs, numbers, conflicts, and tone:
  - *Example contrast*:
    - A script about **submarine fiber-optic cables** -> sunlit ocean-surface cutaway diving down into a glowing abyssal voxel trench with pixel sharks, armored cable-laying ships, and light-pulse fiber tunnels!
    - A script about **how caffeine tricks your brain** -> giant micro-voxel neural synapse cathedral where glowing coffee-bean knights jam into adenosine dock gates as sleepy pixel sheep bounce off!
    - A script about **GPU chip manufacturing** -> ultraviolet EUV lithography cleanroom diorama diving microscopically into glowing silicon wafer canyons with laser-carved nanometer trenches!
    - A script about **AI pricing & capital** -> giant glowing power-plant dam pouring liquid light through voxel turbines into a bustling skyscraper trading floor!
- Our `engine/voxel_primitives.py`, `engine/pixel_cast_kit.py` (`PixelCanvas`), and `engine/stage2d_and_ip.py` deliberately provide ONLY **atomic LEGO-level craft primitives**, NEVER pre-baked demo worlds!

### LAW 2 — THE FIRST-5-SECONDS HOOK MANDATE (前 5 秒黄金钩子强制设计)
The opening `0.00–5.00s` decides whether viewers stay or swipe away. **Before writing a single line of scene code**, Stage 1 MUST brainstorm **3 genuinely distinct visual hook concepts** for `0.00–5.00s` and pick the strongest one:
- **Zero slow fade-ins, zero blank title screens, zero static talking heads.** Frame 1 (`t = 0.00s`) MUST drop straight into vivid visual motion, dramatic framing, or an unmistakable physical visual paradox!
- Pick from (or invent beyond) high-retention hook mechanics:
  1. **Physical Scale-Shock Reveal**: Start tight macro on a tiny ordinary object -> explosive pull-back reveals it's dwarfed by a colossal 3D micro-voxel colossus/mountain!
  2. **Impossible Cross-Section Dive**: Start outside an ordinary sunlit object -> camera plunges through a cutaway seam straight into a bustling hidden miniature micro-voxel world inside!
  3. **Instant Physical Clash / Shatter**: Frame 1 slams two opposing visual metaphors together (sparks, shockwave, flying voxel debris, dramatic silhouette contrast) right on the hook's twist word!
  4. **Visual Paradox Freeze-to-Motion**: Present an absurd/intriguing physical contradiction in miniature 3D (e.g., a giant waterfall of coins flowing into an empty box, a single domino toppling a skyscraper) while camera orbits smoothly into the mystery!
  5. **High-Altitude Portal Swoop**: Bank down at high speed past foreground silhouettes with shallow Tilt-Shift bokeh straight into the beating heart of the topic's world!

### LAW 3 — SCRIPT-TO-VISUAL LITERALIZATION & BESPOKE IP ACTING
- **Never rewrite the user's voiceover copy.** Extract exact sentence/word timestamps from the supplied VO first.
- Every `1.5–3.0s` spoken clause MUST map to a **literal physical prop action, transformation, counter, or character gag** (The **Mute Test**: watching the film on mute should still communicate the core story!).
- **Bespoke 48–64px Pixel Cast (`PixelCanvas`)**: Draw topic-specific warm-ink pixel characters and animated props for THAT script — never blindly reuse the same cast across unrelated topics.
- **Script-Reactive IP Host Choreography — RICH 6-MODE IP × SCENE INTEGRATION (ZERO Static Corner-Sticker Loops!)**:
  - Ensure the IP host has **8–12 prop-free expressive poses** (keyed cleanly with `scripts/key_ip_poses.py --qa-out ...` and inspected for zero green fringe). If a script needs a signature emotion/reaction missing from existing poses, generate a fresh prop-free pose!
  - **MANDATORY VARIETY**: Every film MUST combine **at least 3 distinct IP × Scene Integration modes** (NEVER leave the IP pinned at fixed scale in the bottom corner for 100% of the video!):
    1. **`in_world_3d` (`place_ip_in_3d_world` + `animate_3d_ip_hop` in Blender)**: Place the IP **directly inside the 3D micro-voxel diorama** (standing on a voxel balcony/rooftop/desk, riding a platform, peeking around a 3D pillar, receiving real 3D shadows & Tilt-Shift DOF bokeh with `face_camera=cam_obj`!).
    2. **`depth_sandwich` (`composite_depth_sandwich`)**: Sandwich the IP **behind** a foreground desk, cutaway wall, or evidence card so they lean elbows on a table or peek playfully over the top/side of a document!
    3. **`center_stage` (`composite_rich` mode `"center_stage"`)**: Pop the IP full-frame center-stage (`1.12x` scale) for an unforgettable opening hook or punchline reveal!
    4. **`slide_track` & `scale_push` (`composite_rich` modes `"slide_track"`, `"scale_push"`)**: Glide the IP horizontally across frame tracking the camera whip, or push close-up (`1.24x`) for a whispered secret / shrink back (`0.78x`) when a giant 3D structure erupts!
    5. **`peek_edge` & `recoil_dodge` (`composite_rich` modes `"peek_edge"`, `"recoil_dodge"`)**: Tilt-peek (`±14°`) from the edge of a card/scene, or physically jolt/recoil backward on a 3D slam `impact_t`!
    6. **`ip_vfx` (`draw_ip_emotion_vfx`)**: Attach crisp pixel/manga reaction VFX beside the IP's head (`shock !?`, `idea 💡`, `sweat 💧`, `anger 💢`, `sparkle ✦`, or sharp pixel `speech` bubble) synced to exact narration beats!

### LAW 4 — SINGLE-SOURCE DUAL-TIER RENDERING (`480p draft` -> `1080p master`)
**NEVER** prototype in Three.js and rewrite in Blender. Author **ONE** Blender micro-voxel scene script per 3D act accepting `--tier {draft,master,ultra}` via `setup_eevee_tier()`:
- **Default `--tier draft` (`480p` Ordinary Pixel 3D — MANDATORY FOR ALL ROUGH CUTS & ITERATION)**:
  - `854×480` (16:9; `360×480` for 3:4; `270×480` for 9:16), `frame_step=2` (`15fps` locked to exact VO wall-clock duration), `4` samples, Raytracing/GTAO/DOF/Bloom/Motion-Blur OFF, powered by baked per-vertex Voxel Color + MagicaVoxel Corner AO.
  - Renders **~10×–20× faster than master** (~0.12–0.19s/f -> 60s full draft in ~2–3 min!).
  - Do ALL creative iteration, timing tweaks, camera revisions, IP pose adjustments, and user full-film sign-off in **`480p draft`**!
- **One-Flag `--tier master` (`1080p` Blender 精渲 — ONLY AFTER FULL 480p DRAFT APPROVAL)**:
  - Flip ONE CLI flag (`--tier master`) on the exact same approved scripts — **zero code rewrite, zero framing drift**!
  - Automatically unlocks `1920×1080 @ 30fps` + EEVEE Next Raytracing GI + Contact GTAO + Compositor Optical `BLOOM` + Tilt-Shift `DOF (f/1.8–2.6)` + Real Cinema Shutter Motion Blur (`16×2` default, `24×4` optional `--tier ultra`).

---

## 3-Stage Creative & Technical Workflow

### Stage 1 — Original Creative Director Blueprint (MANDATORY BEFORE CODING!)
Before writing any Blender or Python scene code, design and verify:
1. **First-5-Seconds Hook 3-Way Divergence**: Draft 3 completely different visual hook concepts for `0.00–5.00s`, evaluate retention punch & visual originality, and select the winner.
2. **Original World & Visual Metaphor Map**: List every distinct 3D micro-voxel world and/or 2D visual stage invented specifically for this script, plus its color temperature, lighting mood, bespoke props, and bespoke 48–64px pixel cast.
3. **Beat-by-Beat Shot & IP Acting Table** (every `1.5–3.0s` VO clause):
   `Time | Spoken Line | Original World/Stage | Bespoke Prop Action | Creative 3D/2.5D Camera Move + Lens + DOF | IP Pose + Side + Reaction | Audio/Foley Cue`
   - Read `references/camera_playbook.md` and vary your camera moves & transitions (`mosaic_blend`, `directional_wipe`, `iris_wipe`, `whip_slide_transition`) so no two consecutive beats feel repetitive!
   - **No top chapter progress bar** unless the user explicitly asks for one.
4. **Asset Prep**:
   - Build bespoke pixel sprites & anti-tofu world textures (`engine/pixel_cast_kit.py`: use `load_math_font()` for Greek/Math symbols and vector polygons for checkmarks/crosses — ZERO `□` tofu glyphs!).
   - Prepare/key IP pose library (`scripts/key_ip_poses.py`) and mix 128 BPM upbeat BGM + VO sidechain ducking + synced foley (`scripts/audio_upbeat_mix.py`, `-14.0 LUFS / <= -1.0 dBTP`).

### Stage 2 — Look-Dev排雷 + Full `480p` Ordinary Pixel-3D Draft (`--tier draft`)
1. **Look-Dev Stills Check (6–8 key frames)**: Render 1 still per key shot (`--mode stills --tier draft`, plus 1–2 `--tier master` lighting probes if testing complex Bloom/DOF) and inspect EVERY still via `read_file`:
   - Confirm zero tofu `□` glyphs, zero wall textures hidden behind closed `hollow=True` boxes (always use `grid.open_frame(...)`!), zero foreground walls/pillars blocking hero faces, and strong frame-1 hook composition!
2. **Full-Length `480p` Draft Render & User Review**:
   - Render ALL 3D acts with `--tier draft --mode video` (`854×480 @ 15fps`).
   - Composite ALL 3D acts + bespoke 2D scenes + multi-pose IP + sharp pixel callouts + transitions + mastered audio at `480p` (`VideoTimelineReader` auto-locks exact timestamps!).
   - Audit with `scripts/audit_voxel_cinema.py --tier draft --require-audio`, **watch the full 480p draft yourself via `read_file`**, polish any rough timing/acting, and present the complete 480p draft to the user for approval!

### Stage 3 — One-Flag `1080p` Blender Master Render (`--tier master`) & Final Delivery
1. Once the user approves the full 480p draft (and any requested tweaks are verified in draft):
   - Give a crisp progress notice before launching, then re-render the exact same 3D scene scripts with `--tier master --mode video`.
   - Re-run the exact same compositor at `1920×1080 @ 30fps` + mux `audio_master.wav`.
2. Audit and safely promote:
   ```bash
   python3 "<SKILL_ROOT>/scripts/audit_voxel_cinema.py" "<project>/film_master_draft.mp4" \
     --tier master --aspect 16:9 --require-audio \
     --promote-to "<project>/film_master_final.mp4"
   ```
3. **Watch the promoted final MP4 yourself via `read_file`** (transcode a temp 540p copy ONLY if >90 MB) to confirm spotless lighting, transitions, audio sync, and framing, then deliver with clickable path and embedded video preview.

---

## Craft Standards & Pitfall Guardrails
- **True Micro-Voxel Detail**: Compile ALL 3D geometry through `VoxelGrid` (`voxel_size` `0.18–0.25m`) using composable `voxel_primitives.py` + custom voxel sculptures — never smooth flat primitive slabs.
- **Unified Pixel UI**: Never use modern rounded SaaS pills (`border-radius`) over micro-voxel scenes. Always use sharp dark `#161822` pixel callout cards (`draw_pixel_tag`) with vertical accent stripe + hard pixel shadow, and crisp bottom chevron captions (`draw_bottom_caption`).
- **Zero Static Stalls & Zero Raw Hard Cuts**: Every 3D shot uses curved AE speed graphs (`expo_long_tail`, `slow_fast_slow`, `long_tail_wave`); every 2D board uses motivated `apply_25d_camera()` motion with unclipped foreground parallax; every world switch bridges cleanly with `mosaic_blend`, `directional_wipe`, `iris_wipe`, or `whip_slide_transition`.
- **Blender 4.5 API**: `CompositorNodeGlare` (`glare_type='BLOOM'`) uses input sockets (`inputs['Threshold']`, `inputs['Strength']`, `inputs['Size']`) — encapsulated cleanly inside `setup_eevee_tier()`.
- **Self-Test**: Whenever updating skill modules, run `python3 "<SKILL_ROOT>/scripts/smoke_test.py"` to verify 480p draft + 1080p master + 2D primitives + audio + QA audit all pass 100%.
