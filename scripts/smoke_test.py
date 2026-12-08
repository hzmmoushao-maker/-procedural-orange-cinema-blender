#!/usr/bin/env python3
"""End-to-End Smoke Test for procedural-orange-cinema-blender v8.0.0.

Verifies ALL core systems & v8.0.0 zero-Band-Aid hard compiler/auditor gates:
  1. Pure-Python Look-Kit & Color Fidelity: `PALETTES['klein_gallery']`, `PALETTES['klein_noir']`,
     `create_look_kit('klein_noir')` (`view_transform == 'Standard'`), `hex_to_lin('#0038FF')`
     full saturation preserved.
  2. World-Scale Blender 4.5 Scene using `create_look_kit('editorial_daylight')`,
     `make_distance_fade_floor()`, `make_paper_prop()`, `build_voxel_materials(matte_imperfection=True)`,
     `add_area_light(..., hide_from_camera_and_glossy=True)`, `load_word_timeline()`,
     `CinemaDirectorRig.add_continuous_flight()` (PCHIP monotonic with `hold_until`),
     `add_frame_subject()`, `add_follow_object()`, `add_hidden_cut_bridge(..., kind='mist_card')`,
     `bake(..., strict_sightlines=True, strict_framing=True, strict_motion=True)`,
     `export_manifest(..., pin_objects=...)`, `render_approval_stills(...)`,
     negative sightline + framing catches, 480p@30fps draft video + 1080p master still!
  3. 2.5D + Tokens + Video Hero + 3D Pin Receiver:
     - `generate_css()` font weights, `font-synthesis: none;`, `.ed-metric-unit`,
       `.ed-video-hero-plate`, `"HouZun"` in `--font-metric`.
     - `VideoBackgroundPlate(..., grade='cinema_scrim')`, `draw_video_hero_statement()`,
       `draw_pinned_3d_labels()` (consuming Blender's real `camera_manifest.json`),
       and `apply_hidden_cut_frame()`.
     - Node `cam25d_probe`: `addContinuousFlight`, `logZoomLerp`, `addPathFollow`,
       `addApertureDive`, `addColorFillZoom`, `breathPx === 0`, `drunkReversalCount === 0`,
       and `anticipation_burst` camera sanitization.
  4. Tooling Gates & Storyboard:
     - `--self-test` on `build_word_index.py`, `audit_stage_25d.py`, `extract_lipsync.py`,
       `audio_upbeat_mix.py`, `fetch_video_clip.py`, `audit_voxel_cinema.py`.
     - `build_storyboard_board.py` with `vo_audio` + `word_timeline_json` +
       `visual_enactment` + `camera_intent` + `transition_bridge` on Step 1 & Step 2
       (ZERO `vh`, inline JS `node --check` pass).
     - `audit_voxel_cinema.py` on `smoke_v2_draft.mp4` WITH `--cut-times-json` AND
       `--contact-sheet` verifying `all_pass == True` and non-empty contact sheet PNG!
"""

import json
import os
import re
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
    MOBILE_TYPE_FLOOR_1080P,
    SAFE_16X9,
    SURFACES,
    assert_glyphs_covered,
    generate_css,
)
from pixel_cast_kit import PixelCanvas
from stage2d_and_ip import (
    DEFAULT_IP_DIR,
    MultiPoseIPHost,
    VideoBackgroundPlate,
    apply_hidden_cut_frame,
    composite_depth_sandwich,
    draw_bottom_caption,
    draw_browser_card,
    draw_frameless_tag,
    draw_metric_counter,
    draw_pinned_3d_labels,
    draw_pixel_tag,
    draw_summary_card,
    draw_video_hero_statement,
    make_mobile_preview,
    mask_wipe_transition,
    morph_zoom_transition,
    optical_whip_bridge,
)
from voxel_engine import PALETTES, create_look_kit, hex_to_lin, srgb_to_linear
from PIL import Image


def find_blender() -> str:
    for c in (os.environ.get("BLENDER_BIN"), shutil.which("blender"), "/Applications/Blender.app/Contents/MacOS/Blender"):
        if c and Path(c).exists():
            return str(c)
    raise FileNotFoundError("Blender 4.5+ not found")


def main():
    blender = find_blender()
    print(f"[1/5] Blender binary verified: {blender}")

    # Verify v8.0.0 palettes, look-kit view transform, and pure Klein Blue linear conversion
    assert "klein_gallery" in PALETTES and "klein_noir" in PALETTES
    assert PALETTES["klein_gallery"]["accent"] == "#0038FF"
    assert PALETTES["klein_noir"]["accent"] == "#0038FF"
    lk_noir = create_look_kit("klein_noir")
    assert lk_noir["view_transform"] == "Standard", f"Expected Standard view_transform for klein_noir, got {lk_noir['view_transform']}"
    klein_lin = hex_to_lin("#0038FF")
    expected_g = srgb_to_linear(0x38 / 255.0)
    assert abs(klein_lin[0] - 0.0) < 1e-6 and abs(klein_lin[1] - expected_g) < 1e-6 and abs(klein_lin[2] - 1.0) < 1e-6, (
        f"Klein Blue saturation clamped unexpectedly: {klein_lin}"
    )

    with tempfile.TemporaryDirectory(prefix="voxel_v8_smoke_") as td:
        td = Path(td)
        tex_dir = td / "tex"

        # Tooling self-test gates (all 6 scripts)
        for script_name in (
            "build_word_index.py",
            "audit_stage_25d.py",
            "extract_lipsync.py",
            "audio_upbeat_mix.py",
            "fetch_video_clip.py",
            "audit_voxel_cinema.py",
        ):
            subprocess.run([sys.executable, str(SKILL_ROOT / "scripts" / script_name), "--self-test"], check=True)

        # Build shared word_timeline.json + word_timeline.js for Blender load_word_timeline() & Storyboard
        transcript_raw = td / "transcript_raw.json"
        transcript_raw.write_text(json.dumps({
            "segments": [
                {
                    "start": 0.0,
                    "end": 3.0,
                    "text": "系统跃迁开始，核心模块切入，实时追踪达成",
                    "words": [
                        {"word": "系统", "start": 0.05, "end": 0.35},
                        {"word": "跃迁", "start": 0.35, "end": 0.65},
                        {"word": "开始", "start": 0.65, "end": 1.00},
                        {"word": "核心", "start": 1.25, "end": 1.50},
                        {"word": "模块", "start": 1.50, "end": 1.80},
                        {"word": "切入", "start": 1.80, "end": 2.15},
                        {"word": "实时", "start": 2.20, "end": 2.50},
                        {"word": "追踪", "start": 2.50, "end": 2.85},
                    ],
                },
            ],
        }, ensure_ascii=False), encoding="utf-8")
        word_tl_json = td / "word_timeline.json"
        word_tl_js = td / "word_timeline.js"
        subprocess.run([
            sys.executable, str(SKILL_ROOT / "scripts" / "build_word_index.py"),
            "--transcript", str(transcript_raw),
            "--out-json", str(word_tl_json),
            "--out-browser-js", str(word_tl_js),
        ], check=True)
        assert word_tl_json.exists() and word_tl_js.exists()

        # Generate bespoke PixelCanvas sprite + browser card + 3-frame animated 3D screen sequence
        pc = PixelCanvas(48, 56)
        pc.rect(14, 10, 20, 16, "#FAF7F2")
        pc.rect(18, 16, 3, 4, "#221816")
        pc.rect(27, 16, 3, 4, "#221816")
        pc.rect(16, 26, 16, 18, "#E8551E")
        pc.outline().save(tex_dir / "actor.png")
        draw_browser_card(960, 540, "console.studio/portal", highlights=[{"x": 40, "y": 140, "w": 360, "progress": 1.0}]).save(tex_dir / "screen3d.png")
        for sf in range(1, 4):
            draw_summary_card(
                640, 360, f"SEQ {sf:02d}", "动态三帧牌", f"帧序 #{sf}",
                progress=sf / 3.0, bar_color="orange", surface="noir",
            ).save(tex_dir / f"anim_seq_{sf:04d}.png")
        print("[2/5] Look-kit checks, 6 tooling --self-test gates, word timeline & 2D/3D textures ready")

        out_dir = td / "out"
        sightline_json = out_dir / "sightline_report.json"
        framing_json = out_dir / "framing_report.json"
        motion_json = out_dir / "motion_report.json"
        manifest_json = out_dir / "camera_manifest.json"
        approval_png = out_dir / "approval_stills.png"
        scene_py = td / "v8_smoke_scene.py"
        scene_py.write_text(f"""
import math
import sys
from pathlib import Path
sys.path.insert(0, {str(SKILL_ROOT / "engine")!r})
import bpy
from voxel_engine import (
    CinemaDirectorRig, PALETTES, VoxelGrid, add_area_light, add_sun_light, animate_3d_ip_hop,
    animate_3d_reveal, build_voxel_materials, build_world_horizon, create_look_kit,
    load_word_timeline, make_distance_fade_floor, make_paper_prop,
    place_animated_screen_in_3d, place_ip_in_3d_world,
    render_scene_output, setup_eevee_tier, stamp_3d_voxel_text,
)
from voxel_primitives import vox_desk, vox_open_book, vox_pedestal, vox_skyscraper, vox_tree

tier = sys.argv[sys.argv.index('--tier') + 1]
mode = sys.argv[sys.argv.index('--mode') + 1]
out_dir = Path(sys.argv[sys.argv.index('--out') + 1])

look = create_look_kit('editorial_daylight')
pal = look['palette']
scene = setup_eevee_tier(tier=tier, aspect='16:9', fps=30, look_kit=look)
scene.frame_start = 1
scene.frame_end = 90  # 3.0s @ 30fps

# World-scale horizon + v8.0.0 shader-based distance-fade floor
build_world_horizon('editorial_daylight', kind='sunlit_campus', fog_density=0.006)
fade_floor = make_distance_fade_floor(
    name='Floor_DistanceFade',
    size=240.0,
    z=0.0,
    base_hex=look['floor_base_hex'],
    grid_hex=look['floor_grid_hex'],
    fade_hex=look['floor_fade_hex'],
    grid_spacing=2.0,
    fade_start=14.0,
    fade_end=48.0,
)
assert fade_floor is not None

mats = build_voxel_materials(matte_imperfection=True)
vs = 0.25
g = VoxelGrid(voxel_size=vs, seed=21)
g.speckled_floor(-32, -16, 32, 32, 0, [pal['ground_a'], pal['ground_b'], pal['wall_a']], grout_hex=pal['grout'])
vox_pedestal(g, 0, 8, 1, hw=7, hd=5, tiers=2, body_hex=pal['slate_main'], rim_hex=pal['accent'], rim_emit=False)
vox_desk(g, -14, 10, 1, wood_hex=pal['wood_main'], leg_hex=pal['wood_dark'])
vox_open_book(g, -14, 10, 6)
vox_skyscraper(g, 14, 14, 1, 9, 9, 26, body_hex=pal['slate_dark'], accent_hex=pal['accent'], win_pal=(pal['accent_warm'], pal['wall_a']), seed=5)
vox_tree(g, -22, 16, 1)
stamp_3d_voxel_text(g, 'V8', ox=-5, oy=26, oz=16, color_hex=pal['accent'], depth=2, mat='emit_soft')
g.compile_object('SmokeWorldV8', mats)

# Tactile archival paper prop (v8.0.0) + animated 3D screen sequence
paper_prop = make_paper_prop(
    'ArchiveDocProp',
    {str(tex_dir / "screen3d.png")!r},
    width=2.2,
    height=1.24,
    location=(-1.9, 4.4, 1.55),
    rotation_euler=(0.0, 0.0, math.radians(10.0)),
    bend=0.05,
    torn_edge=True,
    disp_mm=1.2,
)
assert paper_prop is not None

anim_scr, anim_tex = place_animated_screen_in_3d(
    'AnimatedPortalScreen', {str(tex_dir / "anim_seq_0001.png")!r}, frame_count=3,
    width=3.8, height=2.14, location=(0.0, 5.5, 2.6), start_frame=1, use_cyclic=True, emit=0.55,
)
assert anim_tex.image.source == 'SEQUENCE' and anim_tex.image_user.frame_duration == 3
animate_3d_reveal(anim_scr, 4, 16, style='pop_up')

bpy.ops.mesh.primitive_cube_add(size=0.45, location=(-1.8, 4.8, 0.8))
prop_rise = bpy.context.active_object
prop_rise.name = 'RevealRiseProp'
animate_3d_reveal(prop_rise, 8, 22, style='rise_in', drop_height=0.8)

bpy.ops.mesh.primitive_cube_add(size=0.90, location=(1.6, 4.6, 1.05))
prop_slam = bpy.context.active_object
prop_slam.name = 'RevealSlamProp'
animate_3d_reveal(prop_slam, 12, 26, style='drop_slam', drop_height=1.1)

add_sun_light('Sun', 2.5, look['sun_hex'], (46, 22, -35))
fill_light = add_area_light('Fill', (0.0, -6.0, 7.0), 200, look['fill_hex'], 6.0, (42, 0, 0), hide_from_camera_and_glossy=True)
if hasattr(fill_light, 'visible_camera'):
    assert fill_light.visible_camera is False and fill_light.visible_glossy is False

wt = load_word_timeline({str(word_tl_json)!r})
t_cut = wt.start('核心', fallback=1.25)
assert 1.1 <= t_cut <= 1.5, f'Unexpected word timeline start: {{t_cut}}'

rig = CinemaDirectorRig('V8CinemaCam', dof_fstop=2.0, use_dof=True)
ip3d, _ = place_ip_in_3d_world('IP3D', {str(tex_dir / "actor.png")!r}, height_m=1.8, location=(-3.8, 2.4, 0.25), face_camera=rig.cam_obj)
animate_3d_ip_hop(ip3d, (-3.8, 2.4, 0.25), 1, 90)

# v8.0.0: PCHIP continuous flight with hold_until + mist_card hidden-cut bridge + frame_subject + follow_object
rig.add_continuous_flight([
    {{'t': 0.0, 'pos': (-2.6, -2.6, 2.3), 'tgt': (0.0, 5.2, 2.2), 'lens': 34.0}},
    {{'t': 0.60, 'subject': anim_scr, 'shot_size': 'MEDIUM_CLOSE', 'az_deg': -16.0, 'el_deg': 10.0, 'lens': 44.0, 'hold_until': 0.95, 'eval_frame': 20}},
    {{'t': 1.25, 'subject': paper_prop, 'shot_size': 'MEDIUM', 'az_deg': -4.0, 'el_deg': 8.0, 'lens': 42.0, 'eval_frame': 38}},
], fps=30)
rig.add_hidden_cut_bridge(t_cut, kind='mist_card', dur=0.22, color_hex=look['bg_hex'], reset_continuity=True, fps=30)
rig.add_frame_subject(
    t_cut, t_cut + 0.55, anim_scr, t_hold_end=2.20,
    shot_size='MEDIUM', az_deg=-12.0, el_deg=10.0, lens=42.0, fstop=2.0,
    drift_az_deg=8.0, drift_dist_scale=0.94, eval_frame=60,
).add_follow_object(
    2.20, 3.0, prop_slam,
    shot_size='MEDIUM_WIDE', az0_deg=-8.0, az1_deg=14.0, el0_deg=14.0, el1_deg=10.0,
    lens0=42.0, lens1=48.0, fstop=1.9,
)

# 3D Sightline Raycast NEGATIVE test
bpy.ops.mesh.primitive_cube_add(size=1.4, location=(-1.2, 1.5, 2.5))
blocker = bpy.context.active_object
blocker.name = 'TestBlockerPillar'
blocker.scale = (1.8, 0.5, 3.2)
bpy.context.view_layer.update()
blocked_issues = rig.audit_sightlines(fps=30, total_frames=90, strict=False)
assert any(it['blocker'] == 'TestBlockerPillar' for it in blocked_issues), f'Expected TestBlockerPillar catch, got {{blocked_issues}}'
bpy.data.objects.remove(blocker, do_unlink=True)
bpy.context.view_layer.update()

# 3D Subject Frustum Framing NEGATIVE test
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(18.0, 5.0, -4.0))
offscreen = bpy.context.active_object
offscreen.name = 'OffscreenClippedHero'
bpy.context.view_layer.update()

# Positive TRIPLE 3D GATE: sightlines + framing + motion!
rig.bake(
    fps=30, total_frames=90,
    audit_sightlines=True, strict_sightlines=True, sightline_report_path={str(sightline_json)!r},
    audit_framing=True, strict_framing=True, framing_report_path={str(framing_json)!r},
    audit_motion=True, strict_motion=True, motion_report_path={str(motion_json)!r},
)
assert len(rig.sightline_issues) == 0 and len(rig.framing_issues) == 0 and len(rig.motion_issues) == 0

bad_framing = rig.audit_subject_framing(
    subject_schedule=[{{'t0': 1.7, 't1': 2.1, 'subject': 'OffscreenClippedHero'}}],
    fps=30, total_frames=90, strict=False,
)
assert any('OffscreenClippedHero' in it['subjects'] for it in bad_framing), f'Expected off-screen hero catch, got {{bad_framing}}'
bpy.data.objects.remove(offscreen, do_unlink=True)
bpy.context.view_layer.update()

manifest = rig.export_manifest(
    {str(manifest_json)!r},
    pin_objects=['AnimatedPortalScreen', 'ArchiveDocProp', 'RevealSlamProp'],
    fps=30, total_frames=90,
)
assert len(manifest['cut_events']) == 1 and manifest['cut_events'][0]['kind'] == 'mist_card'
assert 'AnimatedPortalScreen' in manifest['pins'] and len(manifest['pins']['AnimatedPortalScreen']) == 90

if mode == 'stills':
    approval = rig.render_approval_stills(
        [15, 25, 60, 80],
        {str(approval_png)!r},
        scale_pct=50,
        labels=['Flight', 'Hold', 'Hero', 'Follow'],
        fps=30,
    )
    assert approval['sheet_path'] is not None and Path(approval['sheet_path']).exists()

render_scene_output(scene, out_dir, 'smoke_v2', mode=mode, frames=[60])
""")

        subprocess.run(
            [blender, "--background", "--python-exit-code", "1", "--python", str(scene_py), "--", "--tier", "draft", "--mode", "video", "--out", str(out_dir)],
            check=True,
        )
        draft_mp4 = out_dir / "smoke_v2_draft.mp4"
        assert draft_mp4.exists() and draft_mp4.stat().st_size > 20_000

        subprocess.run(
            [blender, "--background", "--python-exit-code", "1", "--python", str(scene_py), "--", "--tier", "master", "--mode", "stills", "--out", str(out_dir)],
            check=True,
        )
        master_png = out_dir / "smoke_v2_master_f0060.png"
        assert master_png.exists() and master_png.stat().st_size > 50_000
        assert approval_png.exists() and approval_png.stat().st_size > 10_000
        assert manifest_json.exists()
        assert sightline_json.exists() and json.loads(sightline_json.read_text(encoding="utf-8"))["blocked_count"] == 0
        assert framing_json.exists() and json.loads(framing_json.read_text(encoding="utf-8"))["issue_count"] == 0
        assert motion_json.exists() and json.loads(motion_json.read_text(encoding="utf-8"))["issue_count"] == 0
        print(
            f"[3/5] Blender v8.0.0 3D scene verified: 480p@30fps draft ({draft_mp4.stat().st_size // 1024} KB), "
            f"1080p master still ({master_png.stat().st_size // 1024} KB), 50% approval sheet ({approval_png.stat().st_size // 1024} KB)"
        )

        # Verify v8.0.0 Editorial Tokens & CSS
        assert "paper" in SURFACES and "noir" in SURFACES
        assert "orange" in ACCENTS and "klein" in ACCENTS and len(ICON_SVG) >= 8
        assert SAFE_16X9["ip_bay_right"].h >= 680 and "ip_stage_half_left" in SAFE_16X9
        assert MOBILE_TYPE_FLOOR_1080P["subtitle_cn_min"] >= 54 and MOBILE_TYPE_FLOOR_1080P["hero_keyword_min"] >= 96
        assert_glyphs_covered({"hero_title": ["架构跃迁"], "body_cn": ["核心测试通过"], "ui_prose": ["清晰聚焦"]})
        css_out = generate_css(td / "tokens.css")
        assert "#ECECEB" in css_out and "#08090C" in css_out and "#F25114" in css_out and "--fs-subtitle: 54px" in css_out
        for req_tok in ("font-weight: 100 900;", "font-synthesis: none;", ".ed-metric-unit", ".ed-video-hero-plate"):
            assert req_tok in css_out, f"Missing v8.0.0 CSS rule/token: {req_tok}"
        m_metric = re.search(r"--font-metric:\s*([^;]+);", css_out)
        assert m_metric and '"HouZun"' in m_metric.group(1), f"Expected \"HouZun\" in --font-metric, got {css_out}"
        for cls in (".ed-bare-stage", ".ed-split-duel", ".ed-stat-takeover", ".ed-highlight-bar", ".ed-diagram-bare", ".ed-curtain-panel"):
            assert cls in css_out, f"Missing non-card CSS class {cls}"

        for js_name in ("camera_25d.js", "kinetic_type.js", "stage_ip_bridge.js", "word_sync.js"):
            subprocess.run(["node", "--check", str(SKILL_ROOT / "engine" / js_name)], check=True)

        # Verify CinemaCamera25D v8.0.0 API in Node: addContinuousFlight, logZoomLerp, addPathFollow,
        # addApertureDive, addColorFillZoom, breathPx === 0, drunkReversalCount === 0, anticipation_burst sanitization
        cam25d_probe = f"""
const fs = require('fs');
const vm = require('vm');
function mkEl(tag) {{
  return {{
    tag, style: {{}}, children: [], attrs: {{}},
    getAttribute(k) {{ return this.attrs[k] || null; }},
    appendChild(c) {{ this.children.push(c); return c; }},
  }};
}}
const ctx = {{
  Math, Number, String, Object, Array,
  document: {{ createElement: mkEl }},
  IP_CUSTOM_MANIFEST: {{ custom_poses: {{ bespoke_hero: {{ mouthEnabled: true, mouthAnchor: {{ x: 0.48, y: 0.33, widthRatio: 0.22, rotateDeg: -2 }} }} }} }},
  LIP_SYNC: {{ fps: 30, mouthCodes: [0, 1, 2, 3, 2, 1] }},
}};
ctx.window = ctx;
ctx.globalThis = ctx;
vm.runInNewContext(fs.readFileSync({str(SKILL_ROOT / "engine" / "camera_25d.js")!r}, 'utf8'), ctx);
vm.runInNewContext(fs.readFileSync({str(SKILL_ROOT / "engine" / "stage_ip_bridge.js")!r}, 'utf8'), ctx);

// Verify logZoomLerp & anticipation_burst sanitization
if (Math.abs(ctx.CinemaCamera25D.logZoomLerp(1.0, 4.0, 0.5) - 2.0) > 1e-6) {{
  throw new Error('logZoomLerp geometric midpoint failed');
}}
if (ctx.CinemaCamera25D.sanitizeCameraCurve('anticipation_burst') !== 'ease_in_out_quint') {{
  throw new Error('anticipation_burst sanitization failed');
}}
if (ctx.CinemaCamera25D.anticipationEase(0.11, 0.14) >= 0) {{
  throw new Error('anticipation pullback missing for props');
}}

// Part A: Z-layer sandwich, DOF, parallax & focusZoom check
const stage = mkEl('div');
const cam = ctx.CinemaCamera25D.create(stage, {{ startX: 960, startY: 540, startFocusZ: 0 }});
const bgWord = mkEl('div');
const fgBar = mkEl('div');
cam.registerLayer(bgWord, {{ x: 960, y: 540, z: -140 }});
const ip = ctx.StageIPBridge.mountStageIP(stage, {{ camera: cam, ipDir: '/ip', customDir: '/custom', x: 960, y: 1080, z: 0 }});
cam.registerLayer(fgBar, {{ x: 960, y: 540, z: 160 }});

cam.addParallaxGlide(0.0, 1.0, {{ x1: 1360, focusZ1: 0, curve: 'anticipation_burst' }})
   .addFocusZoom(1.0, 1.8, {{ x: 960, y: 540, z: -140 }}, {{ shotSize: 'CLOSEUP', holdUntil: 2.2 }});
if (cam.shots[0].curve !== 'ease_in_out_quint') {{
  throw new Error('anticipation_burst curve on camera shot was not sanitized: ' + cam.shots[0].curve);
}}

ctx.StageIPBridge.setIPState(ip, 0.1, {{ pose: 'bespoke_hero', mouthCode: 3 }});
if (!ip.anchors.bespoke_hero) throw new Error('custom manifest anchor not merged');
if (ip.mouthImgs.wide_o.style.display !== 'block') throw new Error('custom pose mouth not active');

const cMid = cam.applyFrame(0.5);
if (!(cMid.speedMag > 100)) throw new Error('velocity tracking missing');
if (!(Number(bgWord.style.zIndex) < Number(ip.wrap.style.zIndex) && Number(ip.wrap.style.zIndex) < Number(fgBar.style.zIndex))) {{
  throw new Error('z-index sandwich failed');
}}
if (!bgWord.style.filter.includes('blur(') || !fgBar.style.filter.includes('blur(')) throw new Error('fg/bg bokeh missing');
const tx = (el) => parseFloat(el.style.transform.match(/translate3d\\(([-0-9.]+)px/)[1]);
if (!(tx(fgBar) < tx(ip.wrap) && tx(ip.wrap) < tx(bgWord))) throw new Error('parallax shear ordering wrong');

const cEnd = cam.applyFrame(2.1);
if (!(cEnd.zoom >= 1.60)) throw new Error('CLOSEUP shotSize zoom failed: ' + cEnd.zoom);
if (bgWord.style.filter !== 'none') throw new Error('bgWord should snap sharp after focusZoom');
if (!ip.wrap.style.filter.includes('blur(')) throw new Error('IP should blur after focusZoom to bgWord');

// Part B: v8.0.0 addContinuousFlight + addPathFollow + addApertureDive + addColorFillZoom + zero reversals
const stageV8 = mkEl('div');
const camV8 = ctx.CinemaCamera25D.create(stageV8, {{ startX: 960, startY: 540, startFocusZ: 0 }});
const lyr = mkEl('div');
camV8.registerLayer(lyr, {{ x: 960, y: 540, z: -120 }});

camV8.addContinuousFlight([
  {{ t: 0.0, x: 960, y: 540, z: 0, zoom: 1.0, focusZ: 0 }},
  {{ t: 0.8, x: 1180, y: 520, z: -40, zoom: 1.35, focusZ: -60, holdUntil: 1.1 }},
  {{ t: 1.8, x: 1320, y: 480, z: -90, zoom: 1.75, focusZ: -120 }},
]);
camV8.addPathFollow(1.8, 2.6, [
  {{ x: 1320, y: 480, z: -90, zoom: 1.75, focusZ: -120 }},
  {{ x: 1460, y: 440, z: -110 }},
  {{ x: 1580, y: 410, z: -130, zoom: 2.0, focusZ: -130 }},
], {{ curve: 'anticipation_burst' }});
camV8.addApertureDive(2.6, 3.3, {{ x: 1620, y: 400, z: -140 }}, {{ zoom1: 2.8, rot0: 0, rot1: 12 }});
camV8.addColorFillZoom(3.3, 4.0, {{ x: 1640, y: 400, z: -160 }}, {{ zoom1: 3.4, cutKind: 'white_flash' }});

const tel = camV8.getTelemetry(30);
if (tel.breathPx !== 0) throw new Error('Expected breathPx === 0, got ' + tel.breathPx);
if (tel.drunkReversalCount !== 0) throw new Error('Expected drunkReversalCount === 0, got ' + tel.drunkReversalCount);
if (!tel.shotKinds.includes('continuous_flight') || !tel.shotKinds.includes('path_follow_25d') ||
    !tel.shotKinds.includes('aperture_dive') || !tel.shotKinds.includes('color_fill_zoom')) {{
  throw new Error('Missing v8.0.0 shot kinds in telemetry: ' + JSON.stringify(tel.shotKinds));
}}
console.log('CAMERA_25D_V8_OK');
"""
        probe_out = subprocess.check_output(["node", "-e", cam25d_probe], text=True)
        assert "CAMERA_25D_V8_OK" in probe_out

        # Verify key_ip_poses.py --calibrate-only + audio_upbeat_mix.py + extract_lipsync.py
        custom_ip_dir = td / "ip_custom"
        custom_ip_dir.mkdir(parents=True, exist_ok=True)
        for sample_pose in ("fist_pump_hype", "jaw_drop_awe"):
            shutil.copy2(DEFAULT_IP_DIR / f"{sample_pose}.png", custom_ip_dir / f"custom_{sample_pose}.png")
        subprocess.run([
            sys.executable, str(SKILL_ROOT / "scripts" / "key_ip_poses.py"),
            "--calibrate-only", "--out-dir", str(custom_ip_dir),
        ], check=True)
        assert (custom_ip_dir / "manifest.json").exists()
        assert (custom_ip_dir / "manifest_browser.js").exists()
        assert (custom_ip_dir / "qa_lipsync.png").exists()
        subprocess.run(["node", "--check", str(custom_ip_dir / "manifest_browser.js")], check=True)

        wav_out = td / "bgm.wav"
        subprocess.run([
            sys.executable, str(SKILL_ROOT / "scripts" / "audio_upbeat_mix.py"),
            "--duration", "3.0", "--bpm", "124", "--style", "bouncy_funk", "--out", str(wav_out),
        ], check=True)
        lip_json = td / "lipSync.json"
        lip_browser_js = td / "lipSync_browser.js"
        subprocess.run([
            sys.executable, str(SKILL_ROOT / "scripts" / "extract_lipsync.py"),
            "--audio", str(wav_out), "--fps", "30",
            "--out-json", str(lip_json), "--out-browser-js", str(lip_browser_js),
        ], check=True)
        assert lip_json.exists() and lip_browser_js.exists()
        subprocess.run(["node", "--check", str(lip_browser_js)], check=True)

        bg = Image.new("RGBA", (1920, 1080), (8, 9, 12, 255))
        assert DEFAULT_IP_DIR.exists() and (DEFAULT_IP_DIR / "manifest.json").exists()
        ip_host = MultiPoseIPHost(custom_ip_dir, extra_ip_dirs=[tex_dir], fallback_default=True, lip_sync_path=lip_json)
        assert ip_host.target_h >= 640 and len(ip_host.mouth_sprites) == 4
        assert ip_host.mouth_state_at(0.5) in ("closed", "small", "open", "wide_o")
        c_closed = np.asarray(ip_host.get_pose("custom_fist_pump_hype", flip=False, mouth_state="closed"))
        c_wide = np.asarray(ip_host.get_pose("custom_fist_pump_hype", flip=False, mouth_state="wide_o"))
        assert c_closed.shape == c_wide.shape and int(np.abs(c_closed.astype(int) - c_wide.astype(int)).sum()) > 1000
        p_closed = np.asarray(ip_host.get_pose("point_up_eureka", flip=False, mouth_state="closed"))
        p_wide = np.asarray(ip_host.get_pose("point_up_eureka", flip=False, mouth_state="wide_o"))
        p_flip_open = np.asarray(ip_host.get_pose("pose_point", flip=True, mouth_state="open"))
        assert p_closed.shape == p_wide.shape and int(np.abs(p_closed.astype(int) - p_wide.astype(int)).sum()) > 1000
        assert p_flip_open.shape[0] == ip_host.target_h
        assert ip_host.get_pose("pose_window_peek", flip=False, mouth_state="open") is not None
        ip_host.composite_rich(bg, [{"t0": 0.0, "ip_baked_in_stage": True, "caption": "in-dom"}], 0.25)

        avail = ip_host.list_available_poses()
        assert "actor" in avail and "point_up_eureka" in avail and "front" in avail and "custom_fist_pump_hype" in avail
        resolved = ip_host.resolve_cues(
            [
                {"t0": 0.0, "pose": "missing_custom_pose", "mode": "corner", "x": 1820, "scale": 1.0},
                {"t0": 1.0, "pose": "arms_open_welcome", "mode": "corner", "x": 1860, "scale": 1.0},
                {"t0": 2.0, "ip_baked_in_stage": True, "caption": "2.5d-dom"},
            ],
            fallback_map={"missing_custom_pose": "pose_point"},
        )
        assert resolved[0]["pose"] == "pose_point" and resolved[0]["flip"] is True
        assert resolved[1]["x"] < 1860
        assert resolved[2]["ip_baked_in_stage"] is True
        for m in ("corner", "center_stage", "slide_track", "scale_push", "peek_edge", "recoil_dodge", "interactive_move", "edge_pull"):
            pose = "point_up_eureka" if m in ("corner", "interactive_move", "edge_pull") else "actor"
            ip_host.composite_rich(bg, [{"t0": 0.0, "pose": pose, "mode": m, "edge": "top", "caption": "v80", "vfx": {"kind": "idea"}}], 0.25)
        draw_frameless_tag(bg, "架构跃迁", 72, 44, t=0.5, t0=0.0, t1=3.0, index_str="01.", surface="noir", accent="orange")
        draw_frameless_tag(bg, "三维托底", 72, 130, t=0.5, t0=0.0, t1=3.0, index_str="02.", surface="paper", accent="orange", backdrop_veil=True)
        draw_pixel_tag(bg, "克莱因蓝切换", 1600, 64, t=0.5, t0=0.0, t1=3.0, accent="klein", surface="paper")
        draw_metric_counter(bg, t=1.2, t0=0.0, t1=3.0, kicker="THROUGHPUT", target_val=540, unit_text="倍", accent="klein", surface="noir")
        draw_bottom_caption(bg, "核心测试通过", en_text="mobile-first bold subtitle check", surface="noir")
        mob = make_mobile_preview(bg, phone_w=390)
        assert mob.size == (390, 219)
        scard = draw_summary_card(480, 230, "V8.0", "手机大字", "清晰可读零蚂蚁字", progress=0.8, bar_color="klein", surface="paper")
        composite_depth_sandwich(bg, lambda c: None, scard.resize((1920, 1080)))
        a = np.zeros((480, 854, 3), dtype=np.uint8)
        b = np.full((480, 854, 3), 180, dtype=np.uint8)
        assert optical_whip_bridge(a, b, 0.5, axis="x").shape == (480, 854, 3)
        assert optical_whip_bridge(a, b, 0.5, axis="y").shape == (480, 854, 3)
        for sh in ("diagonal_slash", "center_split", "iris_zoom", "accent_bar"):
            assert mask_wipe_transition(a, b, 0.5, shape=sh, accent="orange").shape == (480, 854, 3)
        assert morph_zoom_transition(a, b, 0.5, direction="in").shape == (480, 854, 3)

        # Verify v8.0.0 VideoBackgroundPlate(grade='cinema_scrim'), draw_video_hero_statement,
        # draw_pinned_3d_labels (consuming real Blender camera_manifest.json), & apply_hidden_cut_frame!
        vplate_raw = VideoBackgroundPlate(draft_mp4, target_size=(1920, 1080), clip_start_s=0.0, clip_end_s=1.0, grade="raw")
        vplate_scrim = VideoBackgroundPlate(draft_mp4, target_size=(1920, 1080), clip_start_s=0.0, clip_end_s=1.0, grade="cinema_scrim")
        raw_bgr = vplate_raw.at_time(0.4)
        scrim_bgr = vplate_scrim.at_time(0.4)
        assert scrim_bgr.shape == (1080, 1920, 3)
        assert float(scrim_bgr.mean()) < float(raw_bgr.mean()), "cinema_scrim should darken video plate for hero text contrast"

        hero_canvas = Image.fromarray(scrim_bgr[:, :, ::-1]).convert("RGBA")
        hero_box = draw_video_hero_statement(
            hero_canvas, "架构跃迁实证",
            t=0.5, t0=0.0, t1=3.0,
            kicker="THROUGHPUT", metric_val=540, metric_unit="倍",
            accent="orange", align="center",
        )
        assert hero_box is not None and hero_box[2] > hero_box[0] and hero_box[3] > hero_box[1]

        pin_canvas = Image.open(master_png).convert("RGBA")
        drawn_pins = draw_pinned_3d_labels(
            pin_canvas, manifest_json, frame_idx=60,
            label_specs=[{
                "pin": "AnimatedPortalScreen",
                "title": "动态门户",
                "value": "540x",
                "kicker": "PIN 01",
                "t0": 0.0,
                "t1": 3.0,
            }],
            accent="orange",
            surface="noir",
            ip_rect=SAFE_16X9["ip_bay_right"],
        )
        assert len(drawn_pins) == 1 and drawn_pins[0]["pin"] == "AnimatedPortalScreen"

        mid_gray = np.full((108, 192, 3), 120, dtype=np.uint8)
        flashed = apply_hidden_cut_frame(mid_gray, t=1.25, cut_events=[{"t": 1.25, "kind": "flash_white", "dur": 0.14}], fps=30.0)
        dipped = apply_hidden_cut_frame(mid_gray, t=1.25, cut_events=[{"t": 1.25, "kind": "tilt_black", "dur": 0.14}], fps=30.0)
        assert float(flashed.mean()) > 240.0 and float(dipped.mean()) < 15.0

        # Verify Minimal Obsidian Frosted-Glass Storyboard CLI v8.0.0 (Step 1 & Step 2 with vo_audio,
        # word_timeline_json, visual_enactment, camera_intent, transition_bridge, ZERO vh, JS syntax pass)
        sb_spec_s1 = td / "storyboard_step1.json"
        sb_html_s1 = td / "storyboard_step1.html"
        sb_spec_s1.write_text(json.dumps({
            "stage": "step1_blueprint",
            "title": "Smoke Test Step 1 Obsidian Storyboard (v8.0.0)",
            "accent_hex": "#F25114",
            "vo_audio": str(wav_out),
            "word_timeline_json": str(word_tl_json),
            "badges": ["One Row = One Scene = One Modality", "Mandatory 3D 0-10s Hook"],
            "production_standards": [
                {"category": "动效", "detail": "Disney Anticipation + Overlapping + Velocity Motion Blur"},
                {"category": "运镜", "detail": "3D PCHIP Flight + 2.5D Z-Dive / ApertureDive / ColorFillZoom"},
                {"category": "剪辑", "detail": "Mist-Card Hidden-Cut + Same-color One-Take + J-Cut"},
            ],
            "scenes": [
                {
                    "id": "SCENE 01",
                    "scene_type": "3d_plan",
                    "is_hook": True,
                    "title": "0-10s High-Tension 3D Opening Hook",
                    "time": "00.00s - 10.00s",
                    "script_text": "开篇第一秒镜头高速推入三维高张力空间，直接抛出核心冲突与视觉奇观。",
                    "visual_enactment": "三维台座与档案纸张依次升起，动态门户屏实时刷新指标，静音可看懂因果递进。",
                    "camera_intent": "PCHIP 连续推进接 0.35s 定格读数，切入 mist_card 暗切过桥。",
                    "transition_bridge": "mist_card 烟雾暗切桥接 ->",
                    "transition_out": "Diagonal Mask Wipe ->",
                    "assets": [
                        {"status": "ready", "kind": "白毛 IP", "name": "内置 front 基准形象", "path": "assets/default_ip/front.png", "image": str(DEFAULT_IP_DIR / "front.png"), "note": "现成已就绪"},
                        {"status": "to_generate", "kind": "Blender 3D 场景", "name": "高张力三维开场空间", "path": "scripts/scene01_hook_3d.py", "note": "Step 2 过审后建模"},
                    ],
                    "plan_3d": {"world": "Architectural hall vs=0.25, distance-fade floor", "props": "Hero physical mechanism + archival paper", "camera": "add_continuous_flight + add_frame_subject + add_follow_object"},
                    "frames": [
                        {
                            "id": "B01", "t": "00.0s", "shot_size": "CLOSEUP", "clause": "首帧即动三维钩子",
                            "motion": "0.0s PCHIP Flight + Shutter Blur",
                            "visual_enactment": "门户屏弹出并逐帧刷新",
                            "camera_intent": "单调推近后定格 0.35s",
                            "transition_bridge": "mist_card",
                        },
                    ],
                },
                {
                    "id": "SCENE 02",
                    "scene_type": "video_real",
                    "title": "Official Product Launch Footage + 2D Overlay",
                    "time": "10.00s - 18.00s",
                    "script_text": "实拍发布会原画面托底，上层叠放清晰的高对比无衬线关键词。",
                    "visual_enactment": "实拍画面叠加居中大字指标牌，重点数值高对比高亮。",
                    "camera_intent": "稳态托底配合 2D 排版上滑入画。",
                    "transition_bridge": "Color-Fill Zoom ->",
                    "transition_out": "Morph Zoom ->",
                    "assets": [
                        {"status": "to_fetch", "kind": "真实视频 (yt-dlp)", "name": "官方发布会剪辑", "path": "assets/video_real/clip_01.mp4", "note": "yt-dlp 检索候选"},
                    ],
                    "video_plan": {
                        "source_mode": "yt-dlp Real Footage",
                        "target_path": "assets/video_real/clip_01.mp4",
                        "query_or_url": "official keynote demo 4k",
                        "overlay_2d": "Bottom-third high-contrast kinetic keyword",
                        "candidates": [{"title": "Official Keynote Highlight", "duration": "01:45", "url": "https://example.com/watch?v=demo", "note": "00:12-00:20 最佳镜头"}],
                    },
                    "frames": [],
                },
                {
                    "id": "SCENE 03",
                    "scene_type": "video_ai",
                    "title": "Flow AI Cel-Shaded IP Clip (Static-Cam Lint Test)",
                    "time": "18.00s - 25.00s",
                    "script_text": "验证静态镜头提示词会被自动拦截提醒。",
                    "visual_enactment": "赛璐璐主角挥臂驱动前景视差束，动态运镜贯穿。",
                    "camera_intent": "低角度摇臂俯冲避免僵硬机位。",
                    "transition_bridge": "8f Optical Whip ->",
                    "transition_out": "8f Optical Whip ->",
                    "assets": [
                        {"status": "to_generate", "kind": "AI 首帧垫图 (16:9)", "name": "赛璐璐风格首帧参考图", "path": "assets/video_ai/ref_frames/ai_01_first.png", "note": "Step 2 锚定白毛 IP 生成"},
                        {"status": "user_drop", "kind": "Flow AI 视频", "name": "Omni 1.2 Flash 生成成片", "path": "assets/video_ai/ai_01.mp4", "note": "Step 2 拿垫图+提示词生成后投放"},
                    ],
                    "video_plan": {
                        "source_mode": "Gemini Ultra Flow (Omni 1.2 Flash I2V)",
                        "target_path": "assets/video_ai/ai_01.mp4",
                        "ref_frame_path": "assets/video_ai/ref_frames/ai_01_first.png",
                        "overlay_2d": "Kinetic HouZunSongTi verdict bottom-third",
                        "flow_prompt": "Static camera shot, character freezes mid-step.",
                    },
                    "frames": [],
                },
            ],
        }, ensure_ascii=False), encoding="utf-8")
        subprocess.run([sys.executable, str(SKILL_ROOT / "scripts" / "build_storyboard_board.py"), "--spec", str(sb_spec_s1), "--out", str(sb_html_s1)], check=True)
        s1_text = sb_html_s1.read_text(encoding="utf-8")
        for needle in (
            "STEP 1", "timelineRibbon", "inspectorDrawer", "HOOK 0-10s",
            "已就绪 1", "待生成 2", "待抓取 1", "待投放 1",
            "检测到静态/弱运镜词", "Omni 1.2 Flash", "复制提示词",
            "voAnimaticDock", "bgm.wav", "系统", "核心",
            "visual_enactment", "camera_intent", "transition_bridge",
        ):
            assert needle in s1_text, f"Step 1 storyboard missing {needle!r}"
        assert "vh;" not in s1_text and "vh)" not in s1_text, "Generated storyboard HTML must not contain vh units!"
        s1_js = s1_text.split("<script>", 1)[1].rsplit("</script>", 1)[0]
        s1_js_file = td / "s1_inline.js"
        s1_js_file.write_text(s1_js, encoding="utf-8")
        subprocess.run(["node", "--check", str(s1_js_file)], check=True)

        # Phase B: Step 2 (`stage="step2_visuals"`)
        sb_spec_s2 = td / "storyboard_step2.json"
        sb_html_s2 = td / "storyboard_step2.html"
        sb_spec_s2.write_text(json.dumps({
            "stage": "step2_visuals",
            "title": "Smoke Test Step 2 Obsidian Real Visuals & Dynamic AI Ref Plate (v8.0.0)",
            "accent_hex": "#F25114",
            "vo_audio": str(wav_out),
            "word_timeline_json": str(word_tl_json),
            "badges": ["4-Scene Architecture", "Cards <= 25%", "Hook 0-10s 3D Kinetic"],
            "production_standards": [
                {"category": "动效", "detail": "Disney Anticipation + Overlapping + Velocity Motion Blur"},
                {"category": "运镜", "detail": "PCHIP Continuous Flight + ApertureDive + ColorFillZoom + Rack Focus"},
                {"category": "剪辑", "detail": "Mist-Card Hidden-Cut + Same-color One-Take + J-Cut"},
            ],
            "custom_ip": {
                "summary": "2x2 bespoke custom poses auto-calibrated for 4-state talking mouth",
                "qa_lipsync_image": str(custom_ip_dir / "qa_lipsync.png"),
                "poses": [
                    {"name": "custom_fist_pump_hype", "image": str(custom_ip_dir / "custom_fist_pump_hype.png"), "use": "Opening hook punch", "mouth": "auto-calibrated 4-state"},
                ],
            },
            "props_2d": [
                {"name": "visual_prop_sample", "role": "Category concrete prop", "layer": "mid", "image": str(tex_dir / "actor.png")},
            ],
            "scenes": [
                {
                    "id": "SCENE 01",
                    "scene_type": "3d_plan",
                    "is_hook": True,
                    "title": "0-10s High-Tension 3D Opening Hook",
                    "time": "00.00s - 10.00s",
                    "script_text": "开篇直接进入高张力三维空间，一镜推进拉满悬念。",
                    "visual_enactment": "实景三维门户屏与档案纸件联动演化，镜头一镜串联无停滞。",
                    "camera_intent": "PCHIP 无过冲连续飞行接对象跟拍。",
                    "transition_bridge": "mist_card 烟雾暗切桥接 ->",
                    "transition_out": "Diagonal Mask Wipe ->",
                    "plan_3d": {"world": "Architectural gallery vs=0.25", "props": "Hero physical mechanism", "camera": "add_continuous_flight + add_frame_subject + add_follow_object"},
                    "frames": [],
                },
                {
                    "id": "SCENE 02",
                    "scene_type": "2d_noir",
                    "title": "Same-Color Noir 2.5D Spatial Z-Dive",
                    "time": "10.00s - 22.00s",
                    "script_text": "同色系深黑空间内 Z 轴纵深穿行并拉近大特写聚焦核心指标。",
                    "visual_enactment": "核心指标大特写与三维投影标签同步定格。",
                    "camera_intent": "ApertureDive 单调拉近至 CLOSEUP 聚焦前景。",
                    "transition_bridge": "ColorFillZoom + white_flash ->",
                    "transition_out": "Morph Zoom ->",
                    "frames": [
                        {
                            "id": "KF 01", "t": "10.2s", "shot_size": "CLOSEUP", "image": str(master_png),
                            "clause": "核心指标大特写", "motion": "addApertureDive CLOSEUP + PCHIP Flight",
                            "z_layers": "fg(+160) > IP(0) > 巨字(-180)", "props": "3D pinned callout",
                            "dof": "focusZ=0 -> -180", "ip": "custom lip-sync live",
                            "visual_enactment": "大特写指标与三维牵引标注同步锁定",
                            "camera_intent": "对数缩放无反转平滑推进",
                            "transition_bridge": "white_flash",
                        },
                    ],
                },
                {
                    "id": "SCENE 03",
                    "scene_type": "video_ai",
                    "title": "Flow AI Dynamic-Camera Cel-Shaded Clip + 16:9 Ref Plate",
                    "time": "22.00s - 30.00s",
                    "script_text": "手绘赛璐璐画风白毛主角动态运镜演绎，与前后幕无缝衔接。",
                    "visual_enactment": "主角挥臂带动前景档案蓝图高速掠过视差层。",
                    "camera_intent": "低机位 FPV 摇臂急升转宽景。",
                    "transition_bridge": "8f Optical Whip ->",
                    "transition_out": "8f Optical Whip ->",
                    "video_plan": {
                        "source_mode": "Gemini Ultra Flow (Omni 1.2 Flash I2V)",
                        "target_path": "assets/video_ai/ai_01.mp4",
                        "ref_frame_image": str(master_png),
                        "ref_frame_path": "assets/video_ai/ref_frames/ai_01_first.png",
                        "overlay_2d": "Kinetic HouZunSongTi verdict bottom-third",
                        "flow_prompt": "Dynamic low-angle FPV crane swoop starting tight on the white-haired cel-shaded character raising an arm as wind whips hair and archival blueprints past foreground parallax beams, rapidly pulling out and arcing upward into a dramatic wide shot while blazing orange light sweeps across the hall. Strictly preserve original dark-ink comic linework and flat cel editorial colors, zero photorealistic shift, zero 3D CGI, no text or watermarks.",
                    },
                    "frames": [],
                },
            ],
        }, ensure_ascii=False), encoding="utf-8")
        subprocess.run([sys.executable, str(SKILL_ROOT / "scripts" / "build_storyboard_board.py"), "--spec", str(sb_spec_s2), "--out", str(sb_html_s2)], check=True)
        s2_text = sb_html_s2.read_text(encoding="utf-8")
        for needle in (
            "STEP 2", "390px", "HOOK 0-10s", "CUSTOM IP", "复制提示词", "2D VISUAL PROPS",
            "openRefPlateModal", "ref_frame_img_uri", "data:image/jpeg;base64,",
            "voAnimaticDock", "bgm.wav", "系统", "核心",
            "visual_enactment", "camera_intent", "transition_bridge",
        ):
            assert needle in s2_text, f"Step 2 storyboard missing {needle!r}"
        assert "vh;" not in s2_text and "vh)" not in s2_text, "Generated Step 2 storyboard HTML must not contain vh units!"
        assert "检测到静态/弱运镜词" not in s2_text, "Dynamic-camera AI prompt should NOT trigger static-cam warning!"
        s2_js = s2_text.split("<script>", 1)[1].rsplit("</script>", 1)[0]
        s2_js_file = td / "s2_inline.js"
        s2_js_file.write_text(s2_js, encoding="utf-8")
        subprocess.run(["node", "--check", str(s2_js_file)], check=True)
        print("[4/5] v8.0.0 Tokens, Video Hero, 3D Pin Receiver, Cam25D Node Probe & Storyboard Step 1/2 verified")

        # Step 5: Audit rendered draft video WITH --cut-times-json and --contact-sheet!
        contact_png = out_dir / "smoke_contact_sheet.png"
        audit_proc = subprocess.run(
            [
                sys.executable, str(SKILL_ROOT / "scripts" / "audit_voxel_cinema.py"),
                str(draft_mp4), "--tier", "draft", "--aspect", "16:9",
                "--cut-times-json", str(manifest_json),
                "--contact-sheet", str(contact_png),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        audit_res = json.loads(audit_proc.stdout)
        assert audit_res.get("all_pass") is True, f"audit_voxel_cinema failed: {audit_proc.stdout}"
        assert contact_png.exists() and contact_png.stat().st_size > 10_000, "Contact sheet PNG missing or empty!"
        print(f"[5/5] ALL v8.0.0 END-TO-END SMOKE TESTS PASSED 100%! (contact sheet: {contact_png.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
