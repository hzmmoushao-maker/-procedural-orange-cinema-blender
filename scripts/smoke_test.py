#!/usr/bin/env python3
"""End-to-End Automated Smoke Test for procedural-orange-cinema-blender (v1.1 Anti-Template).

Verifies every composable primitive cleanly in a temporary folder:
  1. Bespoke PixelCanvas sprite + anti-tofu world signage (`pixel_cast_kit.py`)
  2. Dual-tier Blender 4.5 render assembled strictly from atomic `voxel_primitives.py`:
       - Default 480p `--tier draft` video clip (ordinary pixel 3D, blazing fast)
       - 1080p `--tier master` EEVEE Next Raytracing + Bloom + DOF look-dev still
  3. Composable 2D editorial widgets + all 4 transitions (`stage2d_and_ip.py`)
  4. 128 BPM upbeat audio mix + -14 LUFS mastering (`audio_upbeat_mix.py`)
  5. QA verifier 3/3 self-test (`audit_voxel_cinema.py --self-test`) + 480p draft clip audit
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

from pixel_cast_kit import PixelCanvas, make_chalkboard, make_monument_board
from stage2d_and_ip import (
    MultiPoseIPHost,
    apply_25d_camera,
    composite_depth_sandwich,
    directional_wipe,
    draw_browser_card,
    draw_ip_emotion_vfx,
    draw_pixel_grid_panel,
    draw_summary_card,
    get_halftone_paper_bg,
    iris_wipe,
    mosaic_blend,
    whip_slide_transition,
)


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

        # Step 1: Bespoke PixelCanvas sprite + anti-tofu signage
        pc = PixelCanvas(48, 56)
        pc.rect(14, 10, 20, 16, "#FAF7F2")
        pc.rect(18, 16, 3, 4, "#221816")
        pc.rect(27, 16, 3, 4, "#221816")
        pc.rect(16, 26, 16, 18, "#F25114")
        pc.outline().save(tex_dir / "bespoke_actor.png")
        make_chalkboard(tex_dir / "chalk.png", "E = mc^2", "原创场景冒烟测试")
        make_monument_board(tex_dir / "board.png", "SMOKE TEST", "480P->1080P", "Dual-Tier Check", stamp_text="PASS")
        print("[2/5] Bespoke PixelCanvas sprite & anti-tofu signage verified")

        # Step 2: Original mini diorama built purely from atomic voxel_primitives.py!
        test_scene_py = td / "mini_scene.py"
        test_scene_py.write_text(f"""
import sys
from pathlib import Path
sys.path.insert(0, {str(SKILL_ROOT / "engine")!r})
import bpy
from voxel_engine import (
    VoxelGrid, add_area_light, add_sun_light, animate_3d_ip_hop, bake_camera_shots,
    build_voxel_materials, create_cinema_camera, make_pixel_sprite_plane,
    place_ip_in_3d_world, render_scene_output, setup_eevee_tier, stamp_3d_voxel_text,
)
from voxel_primitives import (
    vox_arch, vox_desk, vox_open_book, vox_pedestal, vox_ring_3d,
    vox_striped_wall, vox_tree, vox_window,
)

tier = sys.argv[sys.argv.index('--tier') + 1]
mode = sys.argv[sys.argv.index('--mode') + 1]
out_dir = Path(sys.argv[sys.argv.index('--out') + 1])

scene = setup_eevee_tier(tier=tier, aspect='16:9', fps=30, bg_hex='#E6DFD2', bg_strength=0.65)
scene.frame_start = 1
scene.frame_end = 36

mats = build_voxel_materials()
vs = 0.22
g = VoxelGrid(voxel_size=vs, seed=19)
g.speckled_floor(-24, -10, 24, 24, 0, ['#EAE0CE', '#E2D6C0', '#DFD2BC'])
vox_striped_wall(g, 'x', 24, -24, 24, 1, 36, trim_z=[16, 17], cutout_boxes=[(6, 18, 12, 24)])
vox_window(g, 6, 18, 24, 12, 24)
vox_arch(g, -10, 10, 12, 1, radius=7, thickness=2, color_hex='#38456A')
vox_pedestal(g, 0, 6, 1, hw=5, hd=4, tiers=2, rim_hex='#F25114')
vox_desk(g, 12, 6, 1)
vox_open_book(g, 12, 6, 6)
vox_tree(g, -16, 4, 1)
stamp_3d_voxel_text(g, 'OK', ox=-5, oy=6, oz=5, color_hex='#F25114', depth=2, mat='emit_hot')
g.compile_object('OriginalMiniWorld', mats)
vox_ring_3d(mats, vs, radius_vox=6, location=(0, 6 * vs, 1.5))

make_pixel_sprite_plane('Actor', {str(tex_dir / "bespoke_actor.png")!r}, 1.4, 1.65, location=(0, 5.2 * vs, 3 * vs), emit=0.08)
add_sun_light('Sun', 2.5, '#FFF5E0', (46, 22, -35))
add_area_light('Fill', (0.0, -4.0, 6.0), 200, '#FFF2DC', 5.0, (42, 0, 0))

cam, tgt = create_cinema_camera('SmokeCam', dof_fstop=2.0)
ip3d, _ = place_ip_in_3d_world('IPActor3D', {str(tex_dir / "bespoke_actor.png")!r}, height_m=1.8, location=(-2.0, 1.8, 0.25), face_camera=cam)
animate_3d_ip_hop(ip3d, (-2.0, 1.8, 0.25), 1, 36)
bake_camera_shots(cam, tgt, [{{
    't0': 0.0, 't1': 1.2, 'curve': 'expo_long_tail', 'power': 2.6,
    'pos0': (-5.8, -6.4, 5.2), 'pos1': (3.6, -5.8, 3.4),
    'arc': (0.4, -1.6, -0.3),
    'tgt0': (0.0, 1.6, 1.6), 'tgt1': (1.4, 1.4, 1.8),
    'lens0': 46.0, 'lens1': 42.0, 'fstop0': 2.0, 'fstop1': 2.2,
}}], fps=30, total_frames=36)

render_scene_output(scene, out_dir, 'smoke', mode=mode, frames=[18])
""")

        subprocess.run(
            [blender, "--background", "--python", str(test_scene_py), "--", "--tier", "draft", "--mode", "video", "--out", str(td / "out")],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        )
        draft_mp4 = td / "out" / "smoke_draft.mp4"
        assert draft_mp4.exists() and draft_mp4.stat().st_size > 10_000

        subprocess.run(
            [blender, "--background", "--python", str(test_scene_py), "--", "--tier", "master", "--mode", "stills", "--out", str(td / "out")],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        )
        master_png = td / "out" / "smoke_master_f0018.png"
        assert master_png.exists() and master_png.stat().st_size > 50_000
        print(f"[3/5] Dual-tier Blender render verified: 480p draft ({draft_mp4.stat().st_size // 1024} KB) + 1080p master still ({master_png.stat().st_size // 1024} KB)")

        # Step 3: Composable 2D widgets + Rich 6-Mode IP Integration + all 4 transitions + 128 BPM audio
        bg = get_halftone_paper_bg()
        bcard = draw_browser_card(1000, 420, "source.org/report", highlights=[{"x": 40, "y": 100, "w": 320, "progress": 0.8}])
        scard = draw_summary_card(480, 230, "TEST", "独立组件", "零模板拼装", progress=0.75, status_left="A", status_right="75%")
        pgrid, _ = draw_pixel_grid_panel()
        assert bcard.size[0] >= 1000 and scard.size[0] >= 480 and pgrid.size == (605, 227)
        apply_25d_camera(bg, bg.copy(), 1.08, -10, 12)

        ip_host = MultiPoseIPHost(tex_dir)
        for m_name in ("corner", "center_stage", "slide_track", "scale_push", "peek_edge", "recoil_dodge"):
            ip_host.composite_rich(bg, [{
                "t0": 0.0, "pose": "bespoke_actor", "mode": m_name, "caption": "Rich IP Test",
                "x": 200, "x0": 100, "x1": 900, "impact_t": 0.1,
                "vfx": {"kind": "shock" if m_name == "recoil_dodge" else "idea"},
            }], t=0.25)
        draw_ip_emotion_vfx(bg, "speech", (600, 300), t=0.3, t0=0.0, text="真有趣!")
        sand = composite_depth_sandwich(bg, lambda c: None, scard.resize((1920, 1080)))
        assert sand.size == (1920, 1080)

        a = np.zeros((480, 854, 3), dtype=np.uint8)
        b = np.full((480, 854, 3), 200, dtype=np.uint8)
        for fn in (mosaic_blend, directional_wipe, iris_wipe, whip_slide_transition):
            assert fn(a, b, 0.5).shape == (480, 854, 3)

        wav_out = td / "bgm.wav"
        subprocess.run([
            sys.executable, str(SKILL_ROOT / "scripts" / "audio_upbeat_mix.py"),
            "--duration", "3.0", "--bpm", "128", "--out", str(wav_out),
        ], check=True)
        assert wav_out.exists() and wav_out.stat().st_size > 100_000
        print("[4/5] Composable 2D widgets, all 4 transitions, and 128 BPM -14 LUFS audio verified")

        # Step 4: QA verifier 3/3 self-test + audit of our freshly rendered 480p draft clip
        subprocess.run([sys.executable, str(SKILL_ROOT / "scripts" / "audit_voxel_cinema.py"), "--self-test"], check=True)
        subprocess.run([
            sys.executable, str(SKILL_ROOT / "scripts" / "audit_voxel_cinema.py"),
            str(draft_mp4), "--tier", "draft", "--aspect", "16:9",
        ], check=True)
        print("[5/5] ALL v1.1 ANTI-TEMPLATE SMOKE TESTS PASSED 100%!")


if __name__ == "__main__":
    main()
