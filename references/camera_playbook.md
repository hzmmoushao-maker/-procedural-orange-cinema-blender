# True Film Cinematography Playbook (`v3.0.0` — `CinemaDirectorRig`)

You are **shooting a real 3D cinema film**, NOT running an After Effects slide preset.
**STRICTLY BANNED**:
- Robotic left-right-left-right slalom twitching ("左移右移左移右移").
- Repeating a single `0.4s` hyperactive whip-burst on every beat ("机械爆冲 → 急刹 → 爆冲").
- Flat constant-velocity linear crawling with zero speed-graph emotion.
- Rigid `TRACK_TO` roll-locked camera tracks that can never bank or Rack Focus.

Every shot MUST be built via **`CinemaDirectorRig`** (`engine/cinema_camera.py`) and answer two director questions BEFORE writing a single coordinate:
1. **What emotion/story beat is this shot expressing?** (Curiosity / Intimacy / Scale Reveal / Mounting Dread / Psychological Overload / Relief & Clarity)
2. **Which Film Shot Archetype + Cubic-Bezier Speed Graph expresses that emotion?**

---

## 1. Exact Cubic-Bezier Speed-Graph Vocabulary (`SPEED_CURVES`)

| Curve Name | Speed Profile (先慢后快 / 先快后慢) | When a Real Film Director Uses It |
| :--- | :--- | :--- |
| **`ease_in_out_cinema`** | **先慢 → 丝滑加速 → 温柔落定** `(0.44, 0, 0.56, 1)` | Golden default for 60% of cinema moves: crane reveals, graceful hero orbits, Rack-Focus Steadicam drifts |
| **`slow_in_fast_out`** | **先慢后快（蓄力冲刺）** `(0.68, 0, 0.90, 0.28)` | Mounting suspense, Hitchcock Vertigo Dolly-Zoom dread, locking on and accelerating smoothly THROUGH a 3D screen/portal |
| **`fast_in_slow_out`** | **先快后慢（破门长尾余韵）** `(0.12, 0.86, 0.22, 1.0)` | Emerging fast from a portal/transition and feathering into a silky 1.5–2.5s long-tail deceleration so the audience absorbs the architecture |
| **`dramatic_s_surge`** | **极慢起步 → 中段爆发动态 → 极慢柔刹** `(0.80, 0, 0.18, 1.0)` | Expressive dramatic arc / whip-swing between two major story subjects (zero hard-brake click!) |
| **`weighted_steadicam`** | **电影斯坦尼康稳重滑轨** `(0.26, 0.08, 0.28, 1.0)` | Continuous parallax gallery glides passing foreground pillars/windows |
| **`overshoot_settle`** | **物理阻尼微过冲回正** (+4% soft head inertia) | Playful comedic beats or crisp mechanical lock-on |

**MANDATORY RULE**: Every 15–30s film MUST mix **>= 3 distinct Speed-Graph Curves** (`ease_in_out_cinema`, `slow_in_fast_out`, `fast_in_slow_out`, etc.) so the film BREATHES — calm deliberate holds contrasting against smooth builds and lush long-tail reveals!

---

## 2. Seven Real Film Shot Archetypes (`CinemaDirectorRig`)

Every 15–30s film MUST deploy **>= 4 distinct Shot Archetypes** chained seamlessly (each shot inherits the exact ending position/rotation/lens/roll of the previous shot):

1. **`add_rack_focus_drift(...)` — Optical Rack Focus (`真电影拉焦`)**:
   - Decouples `dof.focus_distance` from the target distance!
   - Opens tight (`48–56mm`, `f/1.8`) on a foreground prop/character while the background melts in creamy bokeh, then smoothly shifts optical focus (`focus_dist0 -> focus_dist1`) onto the mid/background hero during a gentle weighted glide.
2. **`add_orbit_arc(...)` — True Spherical Polar Orbit (`大弧度圆弧环绕`)**:
   - Moves along exact polar coordinates `(radius, az_deg, el_deg)` around the hero with subtle crane banking roll (`bank_deg = -3°..-5°`). Smooth, noble, monumental — NEVER a straight chord line!
3. **`add_dolly_zoom(...)` — Real Hitchcock Vertigo Dolly-Zoom (`希区柯克变焦`)**:
   - Physically dollies backward/forward while scaling focal length by exact optical perspective:
     $$\text{lens}(t) = \text{base\_lens} \times \frac{\text{dist}(t)}{\text{dist}_0}$$
   - Optionally pairs with subtle psychological Dutch Roll (`dutch_roll_deg = +5°..+7°`) on a `slow_in_fast_out` dread curve — the subject stays locked at exact frame scale while the entire 3D environment warps/compresses violently around them!
4. **`add_crane_reveal(...)` — 3D Bezier Technocrane Sweep (`电影大摇臂升拉`)**:
   - Sweeps smoothly upward and outward along a curved 3D Bezier arc (`ctrl_pos`), rising from intimate low-angle detail into grand architectural scale.
5. **`add_steadicam_parallax(...)` — Curved Parallax Gallery Flight (`前景遮挡视差穿行`)**:
   - Glides along a 3-point curved 3D Bezier trajectory past foreground pillars/screens/props so near, mid, and far layers shear cleanly past one another in real depth parallax (ZERO left-right twitching!).
6. **`add_portal_plunge(...)` — Slow-In Fast-Out Portal Plunge (`先慢后快穿屏/破门`)**:
   - Calmly locks onto a 3D monitor glass or archway (`slow_in_fast_out`) and accelerates smoothly straight THROUGH the physical opening — zero PPT cut!
7. **`add_match_emergence(...)` — Fast-In Slow-Out Match Emergence (`先快后慢破门展镜`)**:
   - Exits the destination portal at matching forward velocity and coasts into a breathtaking long-tail wide reveal (`fast_in_slow_out`).

---

## 3. Expressive Optical Grammar
- **Camera Roll (`bank_deg` / `dutch_roll_deg`)**: Use subtle `±3°–4.5°` crane banking during curved orbits/sweeps to give physical weight, and `+5°–7°` Dutch angle ONLY for motivated tension/chaos/overload — always return cleanly to `0°` on resolution.
- **Foreground Framing & Depth Layers**: Compose shots with **Foreground (soft bokeh)** + **Midground (razor-sharp hero)** + **Background (architectural horizon)**.
- **Steadicam Micro-Breath**: `breath_amp=0.015–0.022` adds organic 0.4 Hz human-operator float without ever introducing distracting jitter.

---

## 4. Expressive Physical Comedy, Active IP Choreography & 2.5D Continuous Life (`v3.4.0`)

Smooth camera moves alone can still feel stiff if props and characters stay frozen! Give EVERY act unmistakable physical vitality:

1. **3D Physical Comedy & Cause-and-Effect Prop Acting**:
   - **Squash & Stretch**: Tired characters exhale/slump (`scale Z 0.93, X 1.05`); startled workers hop cleanly with anticipation + landing squash (`scale Z 1.12 -> 0.92 -> 1.0`).
   - **Parabolic Motion & Physical Impacts**: Prompts/messages/packets fly on true parabolic arcs, bounce into slots with damped overshoot, strike sleeping props to trigger wake-ups, or trigger subtle 4–6 frame camera impact micro-shake on heavy slams!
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
