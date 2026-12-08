# True Film Cinematography (3D Auto-Framing + 2.5D Spatial Z-Dive), Mandatory 3D Hook & Dynamic AI Camera Playbook (`v7.0.0`)

You are **shooting a high-retention, film-grade 4-scene visual cinema piece**, NOT flipping flat horizontal PowerPoint slides!
**HARD-BLOCKED BY AUTOMATED COMPILER/AUDITOR GATES**:
- **Blind 3D coordinate guessing that clips/drops hero objects off-screen**: ALWAYS use **`rig.add_frame_subject(...)`** / **`rig.add_follow_object(...)`** and pass **`rig.bake(..., strict_sightlines=True, strict_framing=True)`** (`[SIGHTLINE_PASS]` + `[FRAMING_PASS]`!).
- **1D Horizontal 2.5D Conveyor Pans (`x += 2100, y = 540, zoom = 1.05, focusZ = 0`)**: Hard-rejected by **`scripts/audit_stage_25d.py`**! Mix **`addZCorridorDive`**, **`addOcclusionWipe`**, **`addShotSizePunch`** (`WIDE 0.80x ↔ CLOSEUP 1.65x ↔ EXTREME_CLOSE 2.02x`), **`addCraneVertical`**, **`addDiagonalArc`**, and **`addRackFocusBeat`** (`|ΔfocusZ| >= 120`)!
- **Static/Locked-Off Flow AI Video Prompts**: Banned (`static camera`, `locked-off`, `freezes mid-step`, `subtle slow push-in` auto-flagged in storyboard!). Every Omni 1.2 Flash I2V prompt MUST choreograph bold dynamic camera motion (FPV swoop, low-angle crane surge, rapid tracking whip, dolly-orbit w/ foreground parallax occlusion) + shot-size change + exit momentum!
- **IP-Masked Static Frames & Premature Text Spoilers**: Hard-rejected by **`audit_stage_25d.py`** (pre-render, hides IP + subtitles!) AND **`audit_voxel_cinema.py`** (post-render Dual-Channel IP-Masked 2.0s freeze + 3.0s structural stagnation!).
- **Flat 2D `0–10s` Opening Hooks**: `SCENE 01` (`0–10s`, `is_hook: true`) MUST ALWAYS be a **High-Tension Blender 3D Cinema Scene** moving immediately at `t = 0.0s`!

---

## 0. The Hard-Gated Spatial Cinematography Constitution (`v7.0.0`)

1. **Mandatory High-Tension 3D `0–10s` Opening Hook + Bounding-Box Framing (`SCENE 01`, `is_hook: true`)**:
   - Frame 1 (`t = 0.0s`) opens INSIDE a bold Blender 3D world ALREADY in kinetic motion; EVERY hero station and moving prop is locked via `add_frame_subject()` / `add_follow_object()` and verified by `audit_subject_framing(strict=True)`!
2. **Same-Color 2.5D Continuity (Spatial 3D Canvas, NEVER 1D X-Conveyor!) vs Cross-Scene Transitions**:
   - **Within ONE Color Family (`Paper` OR `Noir`)**: Compose across X, Y, AND Z using `addZCorridorDive`, `addOcclusionWipe`, `addShotSizePunch`, `addCraneVertical`, `addDiagonalArc`, and `addRackFocusBeat` — passing `scripts/audit_stage_25d.py` 5/5 BEFORE rendering!
   - **Across Color Families or Dimensions (`Paper ↔ Noir ↔ 3D ↔ Video`)**: Use designed transitions (`mask_wipe_transition`, `morph_zoom_transition`, `optical_whip_bridge`, `addOcclusionWipe`, Match Cut) paired with `0.15–0.30s` **J-cut / L-cut** audio breath!
3. **2.5D Disney-12 Motion Craft + Word-Locked Zero-Spoiler Timing (`word_sync.js` + `kinetic_type.js`)**:
   - Keep `motionBlur: true` enabled on `CinemaCamera25D`; bind every reveal to `WordSync.start()` + `applyAnticipationPop()` / `applyFollowThroughGroup()` / `applyMaskSlide()` / `applyPopStamp()` / `applyOdometer()` (strictly `visibility: hidden` before spoken cue!).
4. **Zero-Occlusion 3D Sightlines (`audit_sightlines=True`) + Exact Frustum Framing (`audit_framing=True`) + Comma Pacing (`0.8–2.2s`)**:
   - Every 3D Blender script passes `strict_sightlines=True` (`0` blocked rays) AND `strict_framing=True` (`0` clipped/subtitle-buried heroes), with `motion_blur_position="START"`.

---

## 1. Exact Cubic-Bezier Speed-Graph Vocabulary (`SPEED_CURVES`)

| Curve Name | Speed Profile (先慢后快 / 先快后慢) | When a Real Film Director Uses It |
| :--- | :--- | :--- |
| **`snappy_station_whip`** | **干脆爆发跃迁** `(0.72, 0, 0.20, 1.0)` | **`0.25–0.45s` high-energy one-take travel between comma stations** with lush mid-arc shutter motion blur! |
| **`comma_push`** | **踩字果断推进 + 丝滑余韵** `(0.16, 0.88, 0.24, 1.0)` | **Comma-clause landings (`0.8–1.8s`)**: crisp initial push on the stressed word feathering into an alive hold drift! |
| **`ease_in_out_cinema`** | **先慢 → 丝滑加速 → 温柔落定** `(0.44, 0, 0.56, 1)` | Graceful hero orbits, crane reveals, and Rack-Focus Steadicam drifts |
| **`slow_in_fast_out`** | **先慢后快（蓄力冲刺）** `(0.68, 0, 0.90, 0.28)` | Mounting suspense, Hitchcock Vertigo Dolly-Zoom dread, accelerating straight through a 3D portal |
| **`fast_in_slow_out`** | **先快后慢（破门长尾余韵）** `(0.12, 0.86, 0.22, 1.0)` | Emerging fast from a portal/transition and feathering into a long-tail deceleration |
| **`dramatic_s_surge`** | **极慢起步 → 中段爆发动态 → 极慢柔刹** `(0.80, 0, 0.18, 1.0)` | Expressive dramatic arc / whip-swing between two major story subjects |
| **`weighted_steadicam`** | **电影斯坦尼康稳重滑轨** `(0.26, 0.08, 0.28, 1.0)` | Continuous parallax gallery glides passing foreground pillars/windows |
| **`overshoot_settle`** | **物理阻尼微过冲回正** (+4% soft head inertia) | Playful comedic beats or crisp mechanical lock-on |

**MANDATORY RULE**: Every 15–30s act MUST average **`<= 2.2s` per motivated shot/comma event** (`CinemaDirectorRig.bake()` warns if `avg_beat_s > 2.8s`) and mix **>= 3 distinct Speed-Graph Curves** (`snappy_station_whip` + `comma_push` + `ease_in_out_cinema` / `slow_in_fast_out` / `fast_in_slow_out`)!

---

## 2. Nine Real Film Shot Archetypes (`CinemaDirectorRig`)

Every 15–30s 3D act MUST deploy **>= 4 distinct Shot Archetypes** chained seamlessly (each shot inherits the exact ending position/rotation/lens/roll of the previous shot):

1. **`add_station_hop(...)` — One-Take Comma Station Hop (`一镜到底逗号站点跃迁`, NEW v4.0.0)**:
   - Chains a brisk `0.25–0.45s` curved Bezier transfer (`snappy_station_whip`, shutter blur + crane bank) directly into a `0.8–1.8s` motivated alive hold drift (`comma_push` + optional foreground→hero Optical Rack Focus)!
2. **`add_dolly_along_row(...)` — Continuous Timeline / Prop-Row Parallax Glide (`沿序列视差横移`, NEW v4.0.0)**:
   - Glides along a sequence of props, dates, or comparison pillars with `f/1.9` foreground/background bokeh and genuine horizontal/oblique parallax shear.
3. **`add_rack_focus_drift(...)` — Optical Rack Focus (`真电影拉焦`)**:
   - Decouples `dof.focus_distance` from the target distance! Opens tight (`48–56mm`, `f/1.8`) on an out-of-focus foreground prop/character while the background melts in creamy bokeh, then smoothly shifts optical focus (`focus_dist0 -> focus_dist1`) onto the midground hero.
4. **`add_orbit_arc(...)` — True Spherical Polar Orbit (`大弧度圆弧环绕`)**:
   - Moves along exact polar coordinates `(radius, az_deg, el_deg)` around the hero with subtle crane banking roll (`bank_deg = -3°..-5°`).
5. **`add_dolly_zoom(...)` — Real Hitchcock Vertigo Dolly-Zoom (`希区柯克变焦`)**:
   - Physically dollies backward/forward while scaling focal length by exact optical perspective: `lens(t) = base_lens * (dist(t) / dist0)`, optionally paired with `+5°..+7°` Dutch Roll on `slow_in_fast_out`.
6. **`add_crane_reveal(...)` — 3D Bezier Technocrane Sweep (`电影大摇臂升拉`)**:
   - Sweeps smoothly upward and outward along a curved 3D Bezier arc (`ctrl_pos`) from intimate low-angle detail into grand architectural scale.
7. **`add_steadicam_parallax(...)` — Curved Parallax Gallery Flight (`前景遮挡视差穿行`)**:
   - Glides along a 3-point curved 3D Bezier trajectory past foreground pillars/windows so near, mid, and far layers shear cleanly in real depth parallax.
8. **`add_portal_plunge(...)` — Slow-In Fast-Out Portal Plunge (`先慢后快穿屏/破门`)**:
   - Locks onto a 3D monitor glass or archway (`slow_in_fast_out`) and accelerates straight THROUGH the physical opening — zero PPT cut!
9. **`add_match_emergence(...)` — Fast-In Slow-Out Match Emergence (`先快后慢破门展镜`)**:
   - Exits the destination portal at matching forward velocity and coasts into a wide reveal (`fast_in_slow_out`).

---

## 3. Expressive Optical Grammar
- **Camera Roll (`bank_deg` / `dutch_roll_deg`)**: Use subtle `±3°–4.5°` crane banking during curved orbits/sweeps to give physical weight, and `+5°–7°` Dutch angle ONLY for motivated tension/chaos/overload — always return cleanly to `0°` on resolution.
- **Foreground Framing & Depth Layers**: Compose shots with **Foreground (soft bokeh)** + **Midground (razor-sharp hero)** + **Background (architectural horizon)**.
- **Steadicam Micro-Breath**: `breath_amp=0.015–0.022` adds organic 0.4 Hz human-operator float without ever introducing distracting jitter.

---

## 4. Expressive Physical Comedy, Active IP Choreography & 2.5D Continuous Life (`v3.4.0`)

Smooth camera moves alone can still feel stiff if props and characters stay frozen! Give EVERY act unmistakable physical vitality:

1. **3D Physical Comedy & Cause-and-Effect Prop Acting**:
   - **Squash & Stretch**: Expressive characters/props slump or compress (`scale Z 0.93, X 1.05`), or hop cleanly with anticipation + landing squash (`scale Z 1.12 -> 0.92 -> 1.0`).
   - **Parabolic Motion & Physical Impacts**: Moving tokens/objects fly on true parabolic arcs, bounce into slots with damped overshoot, strike idle props to trigger chain reactions, or trigger subtle 4–6 frame camera impact micro-shake on heavy slams!
   - **Staggered Wave Entrances**: Multi-screen arrays, desks, or bars emerge in crisp staggered waves (`0.08–0.14s` offset) with slight overshoot settle rather than snapping on simultaneously.
   - **High-Tension Dolly-Zooms**: For climax overload beats, push full `24mm → 56mm` Vertigo Dolly-Zoom arcs paired with `+5°..+6.5°` Dutch roll (`slow_in_fast_out`), then cleanly level back to `0°` on resolution!
2. **Expressive Foreground 2D IP Choreography (Beyond Static Corner Swaps)**:
   - Stay strictly inside `SAFE_16X9["ip_bay_left"]` / `["ip_bay_right"]`, but animate the host actively:
     - `peek_edge` (playful edge peek into a surprise beat),
     - `scale_push` (subtle forward lean on punchlines),
     - `recoil_dodge` (timed to the exact frame of a 3D slam or overload boom!),
     - Emotion VFX stickers (`idea`, `sweat`, `shock`, `sparkle`) synced to spoken reactions.
3. **2.5D Editorial UI — "Settle Still, Yet Alive" (Eliminating `no_static_stalls` Without Wobble)**:
   - Reading cards themselves MUST settle dead-still (`cubic-bezier(0.22,0.9,0.28,1)`) — NEVER apply cheap jitter to reading cards!
   - Instead, maintain continuous visual vitality across holds (`>= 1.5s`) via **story-motivated micro-motion**:
     - Whisper-gentle continuous 2.5D camera push (`scale 1.00 -> 1.035`),
     - Staggered beat-by-beat item illumination (`ed-focus-dim` -> sharp),
     - Traveling accent packets/comets along solid SVG Bezier paths,
     - Waveform/counter progression or crisp macOS cursor clicks (tip-anchored `scale 0.85 -> 1.0`).
4. **Long-Form (`60–120s`) Multi-Act 3D ↔ 2.5D Alternating Rhythm**:
   - For full-length scripts (`1–2 min`, never truncate the user's VO!), alternate **Warm Micro-Voxel 3D Worlds** with **Stark Monochrome 2.5D Editorial UI Acts** bridged by **8-frame optical whip-pan match cuts** (`optical_whip_bridge`). Split each act into its own standalone script so multiple acts render in parallel!
