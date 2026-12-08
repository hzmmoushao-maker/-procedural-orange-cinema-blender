# True Film Cinematography, 3D Sightline Safety & Comma-Beat Pacing Playbook (`v5.0.0` — `CinemaDirectorRig`)

You are **shooting a high-retention, film-grade 3D/2.5D visual cinema piece**, NOT slowly drifting across an After Effects slide!
**STRICTLY BANNED**:
- **Blocked center-frame sightlines** (foreground pillars, arches, or dark walls standing in front of hero plaques/text — auto-caught by `CinemaDirectorRig.bake(..., audit_sightlines=True, strict_sightlines=True)`!).
- **Delayed subject-action mismatch** (camera staring at a wall/prop while the narrator talks about a hazard whose animation does not start until 3–4 seconds later!).
- **Static frame-1 3D text plaques** (use `place_animated_screen_in_3d()` or `animate_3d_reveal(obj, f0, f1, style=...)` so 3D titles/props reveal right on their spoken word!).
- **Sentence-level sluggishness (`4–8s` slow flat drifts)** where one camera glide drags lazily across an entire paragraph while the audience waits for something to happen.
- **Aimless mechanical wobble** ("左移右移 / 上下晃动" with zero narrative subject change).
- Flat constant-velocity linear crawling or rigid `TRACK_TO` roll-locked camera tracks.

Every shot MUST be built via **`CinemaDirectorRig`** (`engine/cinema_camera.py`) and obey the **Comma-Clause & Sightline Constitution**:

---

## 0. The Sightline, Clause-Lock & Comma-Pacing Constitution (`v5.0.0`)

1. **Zero-Occlusion 3D Sightline Raycast (`audit_sightlines=True`, MANDATORY!)**:
   - Every 3D Blender script MUST call `rig.bake(fps=30, total_frames=N, audit_sightlines=True, strict_sightlines=True)` (and pass `[SIGHTLINE_PASS]` with `0` blocked center-frame rays BEFORE Stage 2 Storyboard export!).
   - Foreground bokeh framing props MUST sit on the **outer `<= 15%` screen edges ONLY** — NEVER park a structural pillar, beam, or wall inside the center `3×3` ray cone between camera and hero target!
2. **Exact Clause-to-Action Timestamp Lock (`t_spoken == t_action ± 0.15s`)**:
   - Map EVERY comma clause's exact audio timestamp `(t0, t1)` directly to: (a) the camera station looking cleanly at that clause's hero object, AND (b) the exact keyframe `(f0, f1)` when that hero prop/plaque moves, cracks, slips, or reveals (`animate_3d_reveal` / `place_animated_screen_in_3d`)!
3. **Split by COMMAS (`0.8–2.2s`), NOT Periods (`4–8s`)!**
   - A "line" is a **comma-delimited clause (`逗号短句`, `0.8–2.2s`)**, NOT a full period sentence!
   - Target **`0.9–1.8` meaningful visual/camera events per second**, landing right on the stressed spoken word (`~0.0s` offset)!
4. **Brisk Station Transfer (`0.20–0.45s`) + Intentional Alive Hold (`0.8–1.8s`)**:
   - **Never drift sluggishly from A to B over 4 seconds!** Hop between spatial stations in **`0.20–0.45s`** using **`snappy_station_whip`** (shutter motion blur + `±3.5°` crane banking), then land smoothly into a **`comma_push`** (`1–1.5%/s` forward/arc drift)!
   - Pair with lighthearted bouncy BGM (`audio_upbeat_mix.py --style bouncy_funk` @ `122–126 BPM` + brief `0.3s` silence-drop stingers before punchlines)!
5. **True High-Craft Film Depth: One-Take Continuity × 3-Layer DOF Bokeh × Parallax**:
   - Pre-stage an act's stations in ONE coherent 3D world so upcoming stations foreshadow softly in defocused background; compose EVERY 3D shot with outer-edge foreground bokeh (`<=15%` edge, `f/1.8–2.2`) + razor-sharp midground hero + dim defocused background so oblique camera moves shear in genuine parallax!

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
