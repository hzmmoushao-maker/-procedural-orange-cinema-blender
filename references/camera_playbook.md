# Creative 3D Cinematography Playbook (`procedural-orange-cinema-blender`)

Flat straight-on push-ins and static wide shots kill micro-voxel films. Every 3D beat MUST use a **motivated spatial camera move** built from these 6 signature grammar patterns in `engine/voxel_engine.py`:

## 1. High-Altitude Tilt-Shift Banking Dive (`diorama_dive`)
- **When**: Opening hook (0–2.5s) or entering a brand-new 3D world.
- **Craft**: Start high & diagonal (`z: 9–12m`, `lens: 38–50mm`, `fstop: 1.8–2.0`), curve downward with a non-zero `arc` bulge (`arc: (2.0, -1.6, -0.8)`) past a foreground building silhouette onto the hero landmark using `expo_long_tail` (`power: 2.8`).
- **Result**: Immediate scale + foreground parallax wipe + glittering bokeh background.

## 2. Low-Angle Heroic Orbit Arc (`low_angle_orbit`)
- **When**: Climax slam, breakthrough arrival, or giant 3D text/emblem landing.
- **Craft**: Drop camera below hero midline (`z: 2.3–3.2m`), swing horizontally across `-X -> +X` with a forward `arc` (`(0.4, -2.0, -0.6)`), looking UP at the hero (`tgt_z > cam_z`), synchronized with `impact_times=[t_hit]` micro-shake (`shake_amp=0.14–0.16`).

## 3. Cross-Landmark Narrative Whip-Orbit (`whip_orbit_compare`)
- **When**: Explicit A-vs-B visual comparison ("Option A on West Plaza vs Option B on East Citadel").
- **Craft**: Fast `expo_long_tail` (`power: 3.0`) diagonal swoop onto Landmark A (`fstop: 2.2`), followed by a continuous **object-tracking fly-by** (`slow_fast_slow`, deep forward `arc: (0, -3.5, 0.8)`) riding alongside a moving physical prop (e.g., gliding gold chest, flying packet) straight to Landmark B.
- **Rule**: Maximum ONE motivated A→B comparison sweep per act; NEVER oscillate back and forth aimlessly (`>=3` reversals in 8s).

## 4. 45° Isometric Architectural Cutaway Glide (`isometric_cutaway_glide`)
- **When**: Indoor multi-level workshops, labs, offices, factories, kitchens.
- **Craft**: **NEVER shoot head-on flat against a back wall with wide `24–35mm` lens!** Use telephoto miniature focal lengths (**`48–68mm`**) from a **35°–45° diagonal angle**, framing a stepped foreground cutaway wall on the left edge (clear of the hero's face!) to establish dollhouse depth.

## 5. Diagonal Chute / Conveyor Surfing Track (`diagonal_chute_track`)
- **When**: Showing delegation, pipelines, cause-and-effect, or upstairs→downstairs workflows.
- **Craft**: Camera tracks diagonally down-right along the exact slope of the stepped metallic micro-voxel conveyor chute (`slow_fast_slow`, `arc: (1.6, -1.8, -0.4)`), naturally connecting the upstairs decision-maker to the downstairs worker consoles without a single hard cut.

## 6. Creamy Macro Bokeh Dip -> Explosive Pull-Back Crane (`macro_bokeh_dip_and_crane`)
- **When**: Comedic scale contrast ("NOT a tiny X — instead a MASSIVE Y!").
- **Craft**:
  - Beat A (`expo_long_tail`, `lens: 60mm`, `fstop: 1.6–1.8`): Dip tight onto the tiny 3D foreground prop (`普通论文` / single coin / tiny box) while background workers melt into creamy bokeh.
  - Beat B (`expo_long_tail`, `power: 2.6`, `lens: 60 -> 36mm`, `fstop: 1.8 -> 2.8`): Blast the tiny prop spinning off-screen while an architectural micro-voxel monolith/mountain erupts upward; crane rapidly BACK & UP with real shutter motion blur (`arc: (2.2, -2.4, -1.5)`) to reveal the entire scale contrast.

## Banned Anti-Patterns
- Zero flat frontal Z-only zooms against bare walls.
- Zero raw single-frame hard cuts between worlds (always bridge with `mosaic_blend` or `directional_wipe`).
- Zero static camera holds `>= 2.4s` (even 2D halftone evidence boards use the 3-stage push → crane-down → pull-back transform!).
- Zero top chapter progress bars unless explicitly requested by the user.
