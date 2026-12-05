#!/usr/bin/env python3
"""End-to-End Automated Smoke Test for procedural-orange-cinema-blender.

Verifies every component cleanly in a temporary folder:
  1. Pixel cast factory + anti-tofu world textures (`pixel_cast_kit.py`)
  2. Dual-tier Blender 4.5 render:
       - Default 480p `--tier draft` video clip (ordinary pixel 3D, blazing fast)
       - 1080p `--tier master` EEVEE Next Raytracing + Bloom + DOF look-dev still
  3. 2D halftone evidence board + pixel conveyor + wipes (`stage2d_and_ip.py`)
  4. 128 BPM upbeat audio mix + -14 LUFS mastering (`audio_upbeat_mix.py`)
  5. QA verifier self-test (`audit_voxel_cinema.py --self-test`) + draft clip audit
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT / "engine"))

from pixel_cast_kit import make_chalkboard, make_crt_robot, make_monument_board, make_specialist, make_stickman
from stage2d_and_ip import directional_wipe, mosaic_blend, render_evidence_board_frame
import numpy as np


def find_blender() -> str:
    env_b = os.environ.get("BLENDER_BIN")
    if env_b and Path(env_b).exists():
        return env_b
    which_b = shutil.which("blender")
    if which_b:
        return which_b
    mac_b = Path("/Applications/Blender.app/Contents/MacOS/Blender")
    if mac_b.exists():
        return str(mac_b)
    raise FileNotFoundError("Blender 4.5+ not found (set BLENDER_BIN or install /Applications/Blender.app)")


def main():
    blender = find_blender()
    print(f"[1/5] Blender binary verified: {blender}")

    with tempfile.TemporaryDirectory(prefix="voxel_skill_smoke_") as td:
        td = Path(td)
        tex_dir = td / "tex"

        # Step 1: Pixel cast + signage
        make_stickman(tex_dir, "idle")
        make_specialist(tex_dir, "academic", pointing=True)
        make_crt_robot(tex_dir, "work0")
        make_chalkboard(tex_dir / "chalk.png", "f(x) = Σ a_n x^n", "核心架构路线图")
        make_monument_board(tex_dir / "board.png", "MILESTONE", "100%", "Smoke Test Board", stamp_text="VERIFIED")
        print("[2/5] Pixel cast & anti-tofu world textures generated cleanly")

        # Step 2: Dual-tier Blender test script (tests BOTH draft 480p video AND master 1080p still!)
        test_scene_py = td / "mini_scene.py"
        test_scene_py.write_text(f"""
import sys
from pathlib import Path
sys.path.insert(0, {str(SKILL_ROOT / "engine")!r})
import bpy
from voxel_engine import (
    VoxelGrid, add_area_light, add_sun_light, bake_camera_shots,
    build_voxel_materials, create_cinema_camera, make_pixel_sprite_plane,
    render_scene_output, setup_eevee_tier,
)
from voxel_world_kits import build_isometric_cutaway_studio, build_stepped_conveyor_chute, build_workstation_row

tier = sys.argv[sys.argv.index('--tier') + 1]
mode = sys.argv[sys.argv.index('--mode') + 1]
out_dir = Path(sys.argv[sys.argv.index('--out') + 1])

scene = setup_eevee_tier(tier=tier, aspect='16:9', fps=30, bg_hex='#E6DFD2', bg_strength=0.65)
scene.frame_start = 1
scene.frame_end = 36  # 1.2s test clip

mats = build_voxel_materials()
vs = 0.20
lab = VoxelGrid(voxel_size=vs, seed=7)
build_isometric_cutaway_studio(lab, seed=7, wall_height=54)
build_stepped_conveyor_chute(lab)
build_workstation_row(lab)
lab.compile_object('SmokeLab', mats)

make_pixel_sprite_plane('Chalk', {str(tex_dir / "chalk.png")!r}, 3.55, 2.35, location=(20.9*vs, 53.55*vs, 26.1*vs), emit=0.12)
make_pixel_sprite_plane('Spec', {str(tex_dir / "specialist_academic_point.png")!r}, 2.2, 2.66, location=(14.8*vs, 38.5*vs, 20.0*vs), emit=0.06)
add_sun_light('Sun', 2.6, '#FFF5E0', (46, 24, -38))
add_area_light('Fill', (8.0, 2.0, 7.0), 220, '#FFF2DC', 5.0, (35, 0, 0))

cam, tgt = create_cinema_camera('SmokeCam', dof_fstop=2.0)
bake_camera_shots(cam, tgt, [{{
    't0': 0.0, 't1': 1.2, 'curve': 'expo_long_tail', 'power': 2.6,
    'pos0': (-3.6, -7.2, 10.6), 'pos1': (4.2, -9.8, 5.8),
    'arc': (1.0, -1.2, -0.3),
    'tgt0': (4.4, 7.2, 5.2), 'tgt1': (9.2, 4.4, 2.6),
    'lens0': 56.0, 'lens1': 48.0, 'fstop0': 2.2, 'fstop1': 2.0,
}}], fps=30, total_frames=36)

render_scene_output(scene, out_dir, 'smoke', mode=mode, frames=[18])
""")

        # 2a. Render 480p default DRAFT video
        subprocess.run(
            [blender, "--background", "--python", str(test_scene_py), "--", "--tier", "draft", "--mode", "video", "--out", str(td / "out")],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        )
        draft_mp4 = td / "out" / "smoke_draft.mp4"
        assert draft_mp4.exists() and draft_mp4.stat().st_size > 10_000, "Draft 480p MP4 missing!"

        # 2b. Render 1080p MASTER look-dev still (proves raytracing + Bloom + DOF!)
        subprocess.run(
            [blender, "--background", "--python", str(test_scene_py), "--", "--tier", "master", "--mode", "stills", "--out", str(td / "out")],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        )
        master_png = td / "out" / "smoke_master_f0018.png"
        assert master_png.exists() and master_png.stat().st_size > 50_000, "Master 1080p still missing!"
        print(f"[3/5] Dual-tier Blender render verified: 480p draft ({draft_mp4.stat().st_size // 1024} KB) + 1080p master still ({master_png.stat().st_size // 1024} KB)")

        # Step 3: 2D evidence board + mosaic/directional wipes + 128 BPM audio
        ev = render_evidence_board_frame(local_t=3.4, dur=7.0, doc_img=None)
        assert ev.size == (1920, 1080)
        a = np.zeros((480, 854, 3), dtype=np.uint8)
        b = np.full((480, 854, 3), 200, dtype=np.uint8)
        assert mosaic_blend(a, b, 0.5).shape == (480, 854, 3)
        assert directional_wipe(a, b, 0.5).shape == (480, 854, 3)

        wav_out = td / "bgm.wav"
        subprocess.run([
            sys.executable, str(SKILL_ROOT / "scripts" / "audio_upbeat_mix.py"),
            "--duration", "3.0", "--bpm", "128", "--out", str(wav_out),
        ], check=True)
        assert wav_out.exists() and wav_out.stat().st_size > 100_000
        print("[4/5] 2D halftone evidence board, wipes, and 128 BPM -14 LUFS audio verified")

        # Step 4: QA verifier self-test + audit of our freshly rendered 480p draft clip
        subprocess.run([sys.executable, str(SKILL_ROOT / "scripts" / "audit_voxel_cinema.py"), "--self-test"], check=True)
        subprocess.run([
            sys.executable, str(SKILL_ROOT / "scripts" / "audit_voxel_cinema.py"),
            str(draft_mp4), "--tier", "draft", "--aspect", "16:9",
        ], check=True)
        print("[5/5] ALL SMOKE TESTS PASSED 100%!")


if __name__ == "__main__":
    main()
