# Creative 3D Cinematography & Hook Playbook (`procedural-orange-cinema-blender`)

**ANTI-TEMPLATE RULE**: Never repeat the same shot sequence across videos! Pick, combine, and customize these **10 creative camera & spatial storytelling patterns** to match each script's unique physical metaphor.

---

## Part A — First-5-Seconds Visual Hook Recipes (Pick 1 of 3 Divergent Concepts Per Film!)

1. **Macro-to-Colossus Scale Shock (`scale_shock_hook`)**
   - Frame 1 (`t=0.0s`): Telephoto `75mm`, `f/1.6` creamy bokeh locked onto one tiny ordinary micro-voxel object -> explosive `expo_long_tail` pull-back (`75mm -> 32mm`) reveals a gigantic glowing micro-voxel world/monster/mountain towering behind it!
2. **Impossible Cutaway Dive (`cutaway_plunge_hook`)**
   - Frame 1 (`t=0.0s`): Outside an everyday micro-voxel shell (brain, laptop, coffee cup, ocean surface, vault door) -> camera plunges straight through a glowing cutaway slice into the bustling hidden miniature world operating inside!
3. **Mid-Action Physical Collision (`collision_hook`)**
   - Frame 1 (`t=0.0s`): Two opposing physical forces/objects already mid-flight -> slam together inside the first `1.8s` with expanding 3D voxel shockwave (`vox_ring_3d`), flying sparks, and `impact_times` micro-shake!
4. **High-Altitude Tilt-Shift Banking Swoop (`diorama_dive_hook`)**
   - Frame 1 (`t=0.0s`): High diagonal aerial view (`lens: 42–52mm`, `f/1.8` glowing bokeh skyline/landscape) banking down past a dramatic foreground silhouette (`arc` parallax wipe) straight into the beating heart of the scene!
5. **Top-Down Geometric Flip (`pitch_flip_hook`)**
   - Frame 1 (`t=0.0s`): Crisp overhead 85° flat-lay diorama puzzle/board/map -> camera rapidly pitches down (`85° -> 18°`, `slow_fast_slow`) revealing that the flat diagram is actually a towering 3D micro-voxel landscape!

---

## Part B — 10 Non-Linear 3D Camera Moves (`engine/voxel_engine.py`)

| # | Move Name | Lens / DOF | Curve & Arc Recipe | Best Narrative Use |
| :--- | :--- | :--- | :--- | :--- |
| 1 | **Tilt-Shift Banking Dive** | `44 -> 36mm`, `f/1.8 -> 2.4` | `expo_long_tail (2.8)`, curved side `arc` past FG prop | Grand arrival into a sprawling miniature world |
| 2 | **Low-Angle Hero Orbit** | `36 -> 44mm`, `f/2.2` | `slow_fast_slow`, low `z`, forward `arc`, `tgt_z > cam_z` | Monumental reveal, victory slam, giant 3D text landing |
| 3 | **Cross-Landmark Whip-Orbit** | `40 -> 48mm`, `f/2.2` | `expo_long_tail (3.0)` to A -> object-tracking `slow_fast_slow` to B | Explicit A-vs-B comparison (max 1 motivated turn per act) |
| 4 | **45° Isometric Cutaway Glide** | `52 -> 64mm`, `f/2.2` | `slow_fast_slow` at 35–45° diagonal angle past FG cutaway edge | Multi-level interiors (labs, factories, offices, ships, brains) |
| 5 | **Pipeline / Chute Surfing Track** | `62 -> 48mm`, `f/2.2` | `slow_fast_slow` tracking exact slope of a chute, cable, river, or rail | Cause-and-effect delegation, supply chain, data flow |
| 6 | **Creamy Macro Bokeh Dip** | `48 -> 66mm`, `f/1.6–1.8` | `expo_long_tail (3.0)` dipping tightly onto a small hero prop | Intimate detail, tiny flaw, or comedic setup before scale twist |
| 7 | **Explosive Pull-Back Crane** | `66 -> 34mm`, `f/1.8 -> 2.8` | `expo_long_tail (2.6)` back + up with upward pitch tilt | Giant eruption, avalanche, crowd surge, scale punchline |
| 8 | **Corridor / Trench Fly-Through** | `30 -> 38mm`, `f/2.0` | `rush_accel` -> `expo_long_tail` flying right between tall pillars/walls | Speed sensation, diving inside chips, fiber cables, tunnels |
| 9 | **Overhead Pitch-Drop Reveal** | `42 -> 50mm`, `f/2.4` | `slow_fast_slow` swinging vertically from frontal view to 75° top-down | Transitioning from character action to spatial map / roadmap |
| 10 | **2.5D Parallax Stage Choreography** | `apply_25d_camera()` | Push onto source proof -> crane to custom 2D pixel animation -> pullback | Evidence verification, charts, documents, interactive breakdowns |

---

## Part C — Diverse Transition Palette (Rotate Per Film — Never Spam One Wipe!)
- `mosaic_blend(...)` — Diagonal chunky pixel-block reveal (2D paper <-> 3D micro-voxel world).
- `directional_wipe(...)` — Speed-ramped matte wipe with Blaze-Orange leading edge (fast tonal pivots).
- `iris_wipe(...)` — Expanding circular spotlight / portal reveal (zooming into a detail or mystery).
- `whip_slide_transition(...)` — Motion-blurred horizontal whip-pan slide (fast energetic scene jump).
- **In-Camera 3D Parallax Wipe** — Flying behind a close foreground micro-voxel pillar/wall in Blender so the scene switches seamlessly on the dark occlusion frame!

## Banned Anti-Patterns
- Zero flat frontal Z-axis zooms against blank walls.
- Zero raw single-frame hard cuts between worlds.
- Zero aimless horizontal back-and-forth wobble (`>= 3` sustained reversals in 8s).
- Zero static camera holds `>= 2.4s`.
- Zero top chapter progress bars unless explicitly requested by the user.
