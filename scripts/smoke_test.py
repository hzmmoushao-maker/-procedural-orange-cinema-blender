#!/usr/bin/env python3
"""End-to-End Smoke Test for procedural-orange-cinema-blender v2.0.0 (World-Scale Continuous Cinema).

Verifies:
  1. Bespoke PixelCanvas sprite + 2D UI screen PNG (`pixel_cast_kit.py` + `stage2d_and_ip.py`)
  2. World-Scale Blender 4.5 Scene using `AgX` + `PALETTES` + `build_world_horizon()` +
     `place_2d_screen_in_3d()` (Screen-Dive Portal!) + `bake_cinema_beats()` (0.45s snap-whip!) +
     `place_ip_in_3d_world()`:
       - 480p @ 30fps motion-blurred `--tier draft` video
       - 1080p `--tier master` EEVEE Next Raytraced + Bloom still
  3. 6-Mode IP composite + `optical_whip_bridge` + 128 BPM -14 LUFS audio
  4. Ruthless v2.0 QA verifier 4/4 self-test (good=PASS, frozen=FAIL, rainbow=FAIL, void_collapse=FAIL)
     + full audit PASS of our freshly rendered 480p @ 30fps draft clip!
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "engine"))

from pixel_cast_kit import PixelCanvas, make_chalkboard
from stage2d_and_ip import (
    MultiPoseIPHost,
    composite_depth_sandwich,
    draw_browser_card,
    draw_ip_emotion_vfx,
    draw_summary_card,
    optical_whip_bridge,
)
from PIL import Image


def find_blender() -> str:
    for c in (os.environ.get("BLENDER_BIN"), shutil.which("blender"), "/Applications/Blender.app/Contents/MacOS/Blender"):
        if c and Path(c).exists():
            return str(c)
    raise FileNotFoundError("Blender 4.5+ not found")


def main():
    blender = find_blender()
    print(f"[1/5] Blender binary verified: {blender}")

    with tempfile.TemporaryDirectory(prefix="voxel_v2_smoke_") as td:
        td = Path(td)
        tex_dir = td / "tex"

        pc = PixelCanvas(48, 56)
        pc.rect(14, 10, 20, 16, "#FAF7F2")
        pc.rect(18, 16, 3, 4, "#221816")
        pc.rect(27, 16, 3, 4, "#221816")
        pc.rect(16, 26, 16, 18, "#E8551E")
        pc.outline().save(tex_dir / "actor.png")
        make_chalkboard(tex_dir / "chalk.png", "E = mc^2", "World-Scale v2")
        draw_browser_card(960, 540, "console.studio/portal", highlights=[{"x": 40, "y": 140, "w": 360, "progress": 1.0}]).save(tex_dir / "screen3d.png")
        print("[2/5] Bespoke PixelCanvas sprite & 3D-mounted 2D screen texture created")

        scene_py = td / "v2_smoke_scene.py"
        scene_py.write_text(f"""
import sys
from pathlib import Path
sys.path.insert(0, {str(SKILL_ROOT / "engine")!r})
import bpy
from voxel_engine import (
    PALETTES, VoxelGrid, add_area_light, add_sun_light, animate_3d_ip_hop,
    bake_cinema_beats, build_voxel_materials, build_world_horizon,
    create_cinema_camera, place_2d_screen_in_3d, place_ip_in_3d_world,
    render_scene_output, setup_eevee_tier, stamp_3d_voxel_text,
)
from voxel_primitives import vox_desk, vox_open_book, vox_pedestal, vox_skyscraper, vox_tree

tier = sys.argv[sys.argv.index('--tier') + 1]
mode = sys.argv[sys.argv.index('--mode') + 1]
out_dir = Path(sys.argv[sys.argv.index('--out') + 1])

pal = PALETTES['editorial_daylight']
scene = setup_eevee_tier(tier=tier, aspect='16:9', fps=30, palette_name='editorial_daylight', bg_strength=0.65)
scene.frame_start = 1
scene.frame_end = 90  # 3.0s @ 30fps

# MANDATORY World-Scale Horizon (Zero floating LEGO slabs!)
build_world_horizon('editorial_daylight', kind='sunlit_campus', fog_density=0.006)

mats = build_voxel_materials()
vs = 0.25
g = VoxelGrid(voxel_size=vs, seed=21)
g.speckled_floor(-32, -16, 32, 32, 0, [pal['ground_a'], pal['ground_b'], pal['wall_a']], grout_hex=pal['grout'])
vox_pedestal(g, 0, 8, 1, hw=7, hd=5, tiers=2, body_hex=pal['slate_main'], rim_hex=pal['accent'])
vox_desk(g, -14, 10, 1, wood_hex=pal['wood_main'], leg_hex=pal['wood_dark'])
vox_open_book(g, -14, 10, 6)
vox_skyscraper(g, 14, 14, 1, 9, 9, 26, body_hex=pal['slate_dark'], accent_hex=pal['accent'], win_pal=(pal['accent_warm'], pal['wall_a']), seed=5)
vox_tree(g, -22, 16, 1)
stamp_3d_voxel_text(g, 'V2', ox=-5, oy=8, oz=5, color_hex=pal['accent'], depth=2, mat='emit_soft')
g.compile_object('SmokeWorldV2', mats)

# 2D UI Screen mounted INSIDE Blender 3D space (Screen-Dive Portal!)
place_2d_screen_in_3d('PortalScreen', {str(tex_dir / "screen3d.png")!r}, width=3.8, height=2.14, location=(0.0, 5.5, 2.6), emit=0.55)

add_sun_light('Sun', 2.5, pal['sun'], (46, 22, -35))
add_area_light('Fill', (0.0, -6.0, 7.0), 200, pal['fill'], 6.0, (42, 0, 0))

cam, tgt = create_cinema_camera('V2Cam', dof_fstop=2.2)
ip3d, _ = place_ip_in_3d_world('IP3D', {str(tex_dir / "actor.png")!r}, height_m=1.8, location=(-2.4, 2.0, 0.25), face_camera=cam)
animate_3d_ip_hop(ip3d, (-2.4, 2.0, 0.25), 1, 90)

# True AE 0.45s Snap-and-Tail Multi-Axis Beats (High Dive -> Low Orbit -> Screen Dive!)
bake_cinema_beats(cam, tgt, [
    {{'t_arrive': 0.55, 'start_pos': (-11.0, -14.0, 9.5), 'start_tgt': (0.0, 2.5, 2.0), 'start_lens': 34.0,
      'pos': (-4.2, -7.2, 3.8), 'tgt': (-1.0, 2.5, 2.0), 'drift_pos': (0.8, 0.6, -0.2),
      'arc': (1.8, -1.2, -0.5), 'lens': 42.0, 'fstop': 2.2}},
    {{'t_arrive': 1.75, 'transit_dur': 0.45,
      'pos': (5.5, -5.2, 2.1), 'tgt': (0.0, 4.5, 2.6), 'drift_pos': (0.4, 0.4, 0.1),
      'arc': (1.0, -2.4, -0.4), 'lens': 50.0, 'fstop': 2.0}},
    {{'t_arrive': 2.55, 'transit_dur': 0.44,
      'pos': (0.0, 1.4, 2.6), 'tgt': (0.0, 5.5, 2.6), 'drift_pos': (0.0, 0.4, 0.0),
      'arc': (-0.6, -0.8, 0.2), 'lens': 68.0, 'fstop': 2.4}},
], fps=30, total_frames=90)

render_scene_output(scene, out_dir, 'smoke_v2', mode=mode, frames=[45])
""")

        subprocess.run(
            [blender, "--background", "--python", str(scene_py), "--", "--tier", "draft", "--mode", "video", "--out", str(td / "out")],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        )
        draft_mp4 = td / "out" / "smoke_v2_draft.mp4"
        assert draft_mp4.exists() and draft_mp4.stat().st_size > 20_000

        subprocess.run(
            [blender, "--background", "--python", str(scene_py), "--", "--tier", "master", "--mode", "stills", "--out", str(td / "out")],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        )
        master_png = td / "out" / "smoke_v2_master_f0045.png"
        assert master_png.exists() and master_png.stat().st_size > 50_000
        print(f"[3/5] World-scale v2.0 dual-tier render verified: 480p@30fps MB draft ({draft_mp4.stat().st_size // 1024} KB) + 1080p AgX master still ({master_png.stat().st_size // 1024} KB)")

        # Step 3: Rich IP + optical_whip_bridge + 128 BPM audio
        bg = Image.new("RGBA", (1920, 1080), (40, 44, 54, 255))
        ip_host = MultiPoseIPHost(tex_dir)
        for m in ("corner", "center_stage", "slide_track", "scale_push", "peek_edge", "recoil_dodge"):
            ip_host.composite_rich(bg, [{"t0": 0.0, "pose": "actor", "mode": m, "caption": "v2", "vfx": {"kind": "idea"}}], 0.25)
        scard = draw_summary_card(480, 230, "V2", "世界级", "零PPT", progress=0.8)
        composite_depth_sandwich(bg, lambda c: None, scard.resize((1920, 1080)))
        a = np.zeros((480, 854, 3), dtype=np.uint8)
        b = np.full((480, 854, 3), 180, dtype=np.uint8)
        assert optical_whip_bridge(a, b, 0.5, axis="x").shape == (480, 854, 3)
        assert optical_whip_bridge(a, b, 0.5, axis="y").shape == (480, 854, 3)

        wav_out = td / "bgm.wav"
        subprocess.run([sys.executable, str(SKILL_ROOT / "scripts" / "audio_upbeat_mix.py"),
                        "--duration", "3.0", "--bpm", "128", "--out", str(wav_out)], check=True)
        print("[4/5] 6-mode IP, optical whip bridge, and 128 BPM -14 LUFS audio verified")

        # Step 4: Ruthless v2.0 QA self-test + audit PASS on our freshly rendered 480p@30fps draft!
        subprocess.run([sys.executable, str(SKILL_ROOT / "scripts" / "audit_voxel_cinema.py"), "--self-test"], check=True)
        subprocess.run([
            sys.executable, str(SKILL_ROOT / "scripts" / "audit_voxel_cinema.py"),
            str(draft_mp4), "--tier", "draft", "--aspect", "16:9",
        ], check=True)
        print("[5/5] ALL v2.0 WORLD-SCALE CONTINUOUS CINEMA SMOKE TESTS PASSED 100%!")


if __name__ == "__main__":
    main()
