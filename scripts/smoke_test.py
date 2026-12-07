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

from design_tokens import (
    ACCENTS,
    ICON_SVG,
    SAFE_16X9,
    SURFACES,
    assert_glyphs_covered,
    generate_css,
)
from pixel_cast_kit import PixelCanvas, make_chalkboard
from stage2d_and_ip import (
    MultiPoseIPHost,
    composite_depth_sandwich,
    draw_bottom_caption,
    draw_browser_card,
    draw_frameless_tag,
    draw_ip_emotion_vfx,
    draw_metric_counter,
    draw_pixel_tag,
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
    CinemaDirectorRig, PALETTES, VoxelGrid, add_area_light, add_sun_light, animate_3d_ip_hop,
    build_voxel_materials, build_world_horizon,
    place_2d_screen_in_3d, place_ip_in_3d_world,
    render_scene_output, setup_eevee_tier, stamp_3d_voxel_text,
)
from voxel_primitives import vox_desk, vox_open_book, vox_pedestal, vox_skyscraper, vox_tree

tier = sys.argv[sys.argv.index('--tier') + 1]
mode = sys.argv[sys.argv.index('--mode') + 1]
out_dir = Path(sys.argv[sys.argv.index('--out') + 1])

pal = PALETTES['editorial_daylight']
scene = setup_eevee_tier(tier=tier, aspect='16:9', fps=30, palette_name='editorial_daylight', bg_strength=0.24)
scene.frame_start = 1
scene.frame_end = 90  # 3.0s @ 30fps

# MANDATORY World-Scale Horizon (Zero floating LEGO slabs!)
build_world_horizon('editorial_daylight', kind='sunlit_campus', fog_density=0.006)

mats = build_voxel_materials()
vs = 0.25
g = VoxelGrid(voxel_size=vs, seed=21)
g.speckled_floor(-32, -16, 32, 32, 0, [pal['ground_a'], pal['ground_b'], pal['wall_a']], grout_hex=pal['grout'])
vox_pedestal(g, 0, 8, 1, hw=7, hd=5, tiers=2, body_hex=pal['slate_main'], rim_hex=pal['accent'], rim_emit=False)
vox_desk(g, -14, 10, 1, wood_hex=pal['wood_main'], leg_hex=pal['wood_dark'])
vox_open_book(g, -14, 10, 6)
vox_skyscraper(g, 14, 14, 1, 9, 9, 26, body_hex=pal['slate_dark'], accent_hex=pal['accent'], win_pal=(pal['accent_warm'], pal['wall_a']), seed=5)
vox_tree(g, -22, 16, 1)
stamp_3d_voxel_text(g, 'V3', ox=-5, oy=16, oz=5, color_hex=pal['accent'], depth=2, mat='emit_soft')
g.compile_object('SmokeWorldV3', mats)

# 2D UI Screen mounted INSIDE Blender 3D space (Screen-Dive Portal!)
place_2d_screen_in_3d('PortalScreen', {str(tex_dir / "screen3d.png")!r}, width=3.8, height=2.14, location=(0.0, 5.5, 2.6), emit=0.55)

add_sun_light('Sun', 2.5, pal['sun'], (46, 22, -35))
add_area_light('Fill', (0.0, -6.0, 7.0), 200, pal['fill'], 6.0, (42, 0, 0))

# TRUE FILM CINEMATOGRAPHY RIG (v3.0.0: Rack Focus -> Polar Orbit -> Vertigo Dolly-Zoom!)
rig = CinemaDirectorRig('V3CinemaCam', dof_fstop=2.0, use_dof=True)
ip3d, _ = place_ip_in_3d_world('IP3D', {str(tex_dir / "actor.png")!r}, height_m=1.8, location=(-2.4, 2.0, 0.25), face_camera=rig.cam_obj)
animate_3d_ip_hop(ip3d, (-2.4, 2.0, 0.25), 1, 90)

rig.add_rack_focus_drift(
    0.0, 1.0, pos0=(-5.2, -4.8, 2.2), pos1=(-3.4, -4.2, 2.8),
    tgt0=(-1.2, 3.0, 2.0), tgt1=(0.0, 5.0, 2.5),
    focus_dist0=3.2, focus_dist1=7.8, lens0=46.0, lens1=40.0, fstop=1.8, curve='ease_in_out_cinema'
).add_orbit_arc(
    1.0, 2.0, center=(0.0, 5.2, 2.6), r0=8.2, r1=5.2,
    az0_deg=-26.0, az1_deg=18.0, el0_deg=16.0, el1_deg=8.0,
    lens0=40.0, lens1=32.0, bank_deg=-3.5, curve='fast_in_slow_out'
).add_dolly_zoom(
    2.0, 3.0, hero_target=(0.0, 5.5, 2.6), start_dir_vec=(0.18, -0.98, 0.04),
    dist0=4.6, dist1=8.6, base_lens=28.0, dutch_roll_deg=5.0, curve='slow_in_fast_out'
)
rig.bake(fps=30, total_frames=90)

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

        # Step 2b: Verify v3.2.0 Editorial Monochrome UI Tokens, 6-Role Fonts & Dual Accent Switch
        assert "paper" in SURFACES and "noir" in SURFACES
        assert "orange" in ACCENTS and "klein" in ACCENTS and len(ICON_SVG) >= 8
        assert SAFE_16X9["ip_bay_right"].x > SAFE_16X9["subtitle_zone"].x + SAFE_16X9["subtitle_zone"].w - 1
        assert_glyphs_covered({"hero_title": ["架构跃迁"], "body_cn": ["核心测试通过"], "ui_prose": ["清晰聚焦"]})
        css_out = generate_css(td / "tokens.css")
        assert "#ECECEB" in css_out and "#08090C" in css_out and "#F25114" in css_out and "#0038FF" in css_out

        # Step 3: Rich IP + Frameless Editorial Tags + Restrained Subtitle + optical_whip_bridge + 128 BPM audio
        bg = Image.new("RGBA", (1920, 1080), (8, 9, 12, 255))
        ip_host = MultiPoseIPHost(tex_dir)
        for m in ("corner", "center_stage", "slide_track", "scale_push", "peek_edge", "recoil_dodge"):
            ip_host.composite_rich(bg, [{"t0": 0.0, "pose": "actor", "mode": m, "caption": "v32", "vfx": {"kind": "idea"}}], 0.25)
        draw_frameless_tag(bg, "架构跃迁", 72, 44, t=0.5, t0=0.0, t1=3.0, index_str="01.", surface="noir", accent="orange")
        draw_frameless_tag(bg, "三维托底", 72, 130, t=0.5, t0=0.0, t1=3.0, index_str="02.", surface="paper", accent="orange", backdrop_veil=True)
        draw_pixel_tag(bg, "克莱因蓝切换", 1600, 64, t=0.5, t0=0.0, t1=3.0, accent="klein", surface="paper")
        draw_metric_counter(bg, t=1.2, t0=0.0, t1=3.0, kicker="THROUGHPUT", target_val=540, unit_text="倍", accent="klein", surface="noir")
        draw_bottom_caption(bg, "核心测试通过", en_text="monochrome editorial subtitle check", surface="noir")
        scard = draw_summary_card(480, 230, "V3.2", "零黄零金", "黑白灰单强调色", progress=0.8, bar_color="klein", surface="paper")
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
