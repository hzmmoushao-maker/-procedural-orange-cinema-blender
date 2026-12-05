# World-Scale Cinema Camera & Unified 3D↔2D Playbook (`v2.0.0`)

## The Golden Rhythm: `0.45s` Snap-Transit -> `1.6s` Silky Long-Tail Coast
Stop crawling slowly over 4 seconds! Every beat in `bake_cinema_beats()` follows real motion-design speed graphs:
- **88% of camera travel happens in `0.38–0.55s`** (`curve="snap_whip"`, `motion_blur=True` even in 480p@30fps draft!).
- **Remaining 12% coasts smoothly** (`drift_pos`, `drift_tgt`) while the visual punchline plays.

## Unified 3D-Space 2D↔3D Transitions (ZERO PPT Wipes!)
1. **Screen-Dive Portal (`3D -> 2D`)**:
   - Place a 3D monitor in the world with `place_2d_screen_in_3d(..., width=3.2, height=1.8)`.
   - Snap camera (`transit_dur=0.45s`) straight into the monitor center (`lens: 36 -> 92mm`), then pass cleanly through into a **3D Z-corridor of floating tilted UI windows** (`y = +4, +8, +12, +16`, staggered X/Z/rot_z) where camera banks and racks DOF across each window!
2. **Whip-Through / Shatter Emergence (`2D -> 3D`)**:
   - From the 3D UI window cluster, execute a `0.42s` 90° orbital whip or Z-plunge straight past/through the exploding window planes directly into the next vast sunlit architectural world!
3. **Foreground Pillar Parallax Wipe (In-Camera)**:
   - Swing camera behind a close foreground architectural voxel column so the pillar sweeps across 100% of frame for 2 motion-blurred frames — swap world visibility cleanly behind the dark blur!
4. **Optical Whip Bridge (`optical_whip_bridge`)**:
   - When splicing two separate Blender `.mp4` renders, bridge across `0.24s` (7 frames) with heavy directional shutter streak blur — NEVER use circle wipes or flat wipe bars!

## Mandatory Multi-Axis Shot Diversity (Never Stay Frontal!)
Alternate aggressively between these 6 distinct camera axes every 2–4 seconds:
1. **High-Angle Aerial Banking Dive** (`pitch -38°`, `yaw -35°`, `lens 32–38mm`)
2. **Low-Angle Heroic Up-Tilt** (`pitch +12°`, `yaw +28°`, `lens 48–60mm`)
3. **70° Side-Profile Tracking Glide** (`yaw ±68°`, tracking beside moving props/actors)
4. **45° Isometric Dollhouse Cutaway** (`lens 54–68mm`, stepped foreground cutaway framing)
5. **78° Overhead Top-Down Pitch Flip** (`pitch -78°`, turning a 3D world into a crisp kinetic map)
6. **Creamy Macro Bokeh Focus Rack** (`lens 68–85mm`, `fstop 1.6`, tiny hero in razor focus -> explosive pull-back crane `85mm -> 32mm`)
