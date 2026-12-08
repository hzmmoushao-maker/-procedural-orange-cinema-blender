#!/usr/bin/env python3
"""End-to-End Smoke Test for procedural-orange-cinema-blender v7.0.0.

Verifies ALL core systems & v7.0.0 zero-Band-Aid hard compiler/auditor gates:
  1. Bespoke PixelCanvas sprite + animated 3D screen PNG sequence (`pixel_cast_kit.py` + `stage2d_and_ip.py`)
  2. World-Scale Blender 4.5 Scene using `AgX` + `PALETTES` + `build_world_horizon()` +
     `place_animated_screen_in_3d()` + `animate_3d_reveal()` +
     `CinemaDirectorRig.add_frame_subject()` + `add_follow_object()` +
     DUAL 3D HARD GATES: `audit_sightlines()` (catches pillar blocker + passes clear) AND
     `audit_subject_framing()` (catches off-screen/clipped hero + passes auto-framed heroes!):
       - 480p @ 30fps motion-blurred `--tier draft` video
       - 1080p `--tier master` EEVEE Next Raytraced + Bloom still
  3. Live 4-state audio lip-sync (`extract_lipsync.py`, `key_ip_poses.py --calibrate-only`)
     + Word-Locked Zero-Spoiler Engine (`build_word_index.py --self-test` + `engine/word_sync.js`)
     + 2.5D Spatial Engine (`camera_25d.js` Z-Dive / OcclusionWipe / ShotSizePunch / CraneVertical / RackFocus)
     + Pre-Render 2.5D Hard Gate (`scripts/audit_stage_25d.py --self-test` 5/5 FAIL bad + 5/5 PASS good!)
  4. Minimal Obsidian Glass Storyboard CLI (`build_storyboard_board.py` v7.0.0: Step 1 -> Step 2, ZERO `vh`,
     static-camera AI prompt warning test, inline JS `node --check`) + `fetch_video_clip.py` + `VideoBackgroundPlate`
  5. Ruthless Dual-Channel IP-Masked QA verifier 7/7 self-test (`ip_masked_stall=FAIL`) + full audit PASS on 480p@30fps draft!
"""

import json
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
    composite_depth_sandwich,
    draw_bottom_caption,
    draw_browser_card,
    draw_frameless_tag,
    draw_ip_emotion_vfx,
    draw_metric_counter,
    draw_pixel_tag,
    draw_summary_card,
    make_mobile_preview,
    mask_wipe_transition,
    morph_zoom_transition,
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
        draw_browser_card(960, 540, "console.studio/portal", highlights=[{"x": 40, "y": 140, "w": 360, "progress": 1.0}]).save(tex_dir / "screen3d.png")
        for sf in range(1, 4):
            draw_summary_card(
                640, 360, f"SEQ {sf:02d}", "动态三帧牌", f"帧序 #{sf}",
                progress=sf / 3.0, bar_color="orange", surface="noir",
            ).save(tex_dir / f"anim_seq_{sf:04d}.png")
        print("[2/5] Bespoke PixelCanvas sprite, static & 3-frame animated 3D screen sequences created")

        sightline_json = td / "out" / "sightline_report.json"
        framing_json = td / "out" / "framing_report.json"
        scene_py = td / "v2_smoke_scene.py"
        scene_py.write_text(f"""
import sys
from pathlib import Path
sys.path.insert(0, {str(SKILL_ROOT / "engine")!r})
import bpy
from voxel_engine import (
    CinemaDirectorRig, PALETTES, VoxelGrid, add_area_light, add_sun_light, animate_3d_ip_hop,
    animate_3d_reveal, build_voxel_materials, build_world_horizon,
    place_2d_screen_in_3d, place_animated_screen_in_3d, place_ip_in_3d_world,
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
stamp_3d_voxel_text(g, 'V5', ox=-5, oy=26, oz=16, color_hex=pal['accent'], depth=2, mat='emit_soft')
g.compile_object('SmokeWorldV5', mats)

# Animated 3D screen sequence + 3D kinetic reveal tests (v5.0.0!)
anim_scr, anim_tex = place_animated_screen_in_3d(
    'AnimatedPortalScreen', {str(tex_dir / "anim_seq_0001.png")!r}, frame_count=3,
    width=3.8, height=2.14, location=(0.0, 5.5, 2.6), start_frame=1, use_cyclic=True, emit=0.55,
)
assert anim_tex.image.source == 'SEQUENCE' and anim_tex.image_user.frame_duration == 3
animate_3d_reveal(anim_scr, 4, 20, style='pop_up')

# Test rise_in & drop_slam kinetic 3D reveals on lightweight accent props
bpy.ops.mesh.primitive_cube_add(size=0.45, location=(-1.8, 4.8, 0.8))
prop_rise = bpy.context.active_object
prop_rise.name = 'RevealRiseProp'
animate_3d_reveal(prop_rise, 8, 24, style='rise_in', drop_height=0.8)

bpy.ops.mesh.primitive_cube_add(size=0.45, location=(1.8, 4.8, 0.8))
prop_slam = bpy.context.active_object
prop_slam.name = 'RevealSlamProp'
animate_3d_reveal(prop_slam, 12, 28, style='drop_slam', drop_height=1.1)

add_sun_light('Sun', 2.5, pal['sun'], (46, 22, -35))
add_area_light('Fill', (0.0, -6.0, 7.0), 200, pal['fill'], 6.0, (42, 0, 0))

# TRUE FILM CINEMATOGRAPHY RIG (v7.0.0: Auto-Framing + Live Object Tracking + Sightline & Frustum Gates!)
rig = CinemaDirectorRig('V7CinemaCam', dof_fstop=2.0, use_dof=True)
ip3d, _ = place_ip_in_3d_world('IP3D', {str(tex_dir / "actor.png")!r}, height_m=1.8, location=(-2.4, 2.0, 0.25), face_camera=rig.cam_obj)
animate_3d_ip_hop(ip3d, (-2.4, 2.0, 0.25), 1, 90)

rig.add_frame_subject(
    0.0, 0.45, anim_scr, t_hold_end=1.15,
    shot_size='MEDIUM_CLOSE', az_deg=-18.0, el_deg=10.0, lens=44.0, fstop=2.0,
    drift_az_deg=12.0, drift_dist_scale=0.92, eval_frame=24,
).add_follow_object(
    1.15, 2.05, prop_slam,
    shot_size='MEDIUM', az0_deg=-10.0, az1_deg=18.0, el0_deg=14.0, el1_deg=10.0,
    lens0=42.0, lens1=46.0, fstop=1.9,
).add_dolly_zoom(
    2.05, 3.0, hero_target=(0.0, 5.5, 2.6), start_dir_vec=(0.18, -0.98, 0.04),
    dist0=4.6, dist1=8.6, base_lens=28.0, dutch_roll_deg=5.0, curve='slow_in_fast_out'
)

# 3D Sightline Raycast NEGATIVE test: plant an intentional pillar right in front of the hero screen!
bpy.ops.mesh.primitive_cube_add(size=1.4, location=(-1.2, 1.5, 2.5))
blocker = bpy.context.active_object
blocker.name = 'TestBlockerPillar'
blocker.scale = (1.8, 0.5, 3.2)
bpy.context.view_layer.update()
blocked_issues = rig.audit_sightlines(fps=30, total_frames=90, strict=False)
assert any(it['blocker'] == 'TestBlockerPillar' for it in blocked_issues), f'Expected TestBlockerPillar catch, got {{blocked_issues}}'
bpy.data.objects.remove(blocker, do_unlink=True)
bpy.context.view_layer.update()

# 3D Subject Frustum Framing NEGATIVE test: plant an off-screen clipped prop!
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(18.0, 5.0, -4.0))
offscreen = bpy.context.active_object
offscreen.name = 'OffscreenClippedHero'
bpy.context.view_layer.update()

# Positive DUAL 3D GATE: clean scene MUST pass BOTH strict_sightlines=True AND strict_framing=True!
rig.bake(
    fps=30, total_frames=90,
    audit_sightlines=True, strict_sightlines=True, sightline_report_path={str(sightline_json)!r},
    audit_framing=True, strict_framing=True, framing_report_path={str(framing_json)!r},
)
assert len(rig.sightline_issues) == 0 and len(rig.framing_issues) == 0
bad_framing = rig.audit_subject_framing(
    subject_schedule=[{{'t0': 0.5, 't1': 0.9, 'subject': 'OffscreenClippedHero'}}],
    fps=30, total_frames=90, strict=False,
)
assert any('OffscreenClippedHero' in it['subjects'] for it in bad_framing), f'Expected off-screen hero catch, got {{bad_framing}}'
bpy.data.objects.remove(offscreen, do_unlink=True)
bpy.context.view_layer.update()

render_scene_output(scene, out_dir, 'smoke_v2', mode=mode, frames=[45])
""")

        subprocess.run(
            [blender, "--background", "--python-exit-code", "1", "--python", str(scene_py), "--", "--tier", "draft", "--mode", "video", "--out", str(td / "out")],
            check=True,
        )
        draft_mp4 = td / "out" / "smoke_v2_draft.mp4"
        assert draft_mp4.exists() and draft_mp4.stat().st_size > 20_000

        subprocess.run(
            [blender, "--background", "--python-exit-code", "1", "--python", str(scene_py), "--", "--tier", "master", "--mode", "stills", "--out", str(td / "out")],
            check=True,
        )
        master_png = td / "out" / "smoke_v2_master_f0045.png"
        assert master_png.exists() and master_png.stat().st_size > 50_000
        print(f"[3/5] World-scale v2.0 dual-tier render verified: 480p@30fps MB draft ({draft_mp4.stat().st_size // 1024} KB) + 1080p AgX master still ({master_png.stat().st_size // 1024} KB)")

        # Step 2b: Verify v7.0.0 Editorial Tokens, 6 Non-Card CSS Classes, CinemaCamera25D, WordSync & Pre-Render 2.5D Audit Gate
        assert sightline_json.exists() and json.loads(sightline_json.read_text(encoding="utf-8"))["blocked_count"] == 0
        assert framing_json.exists() and json.loads(framing_json.read_text(encoding="utf-8"))["issue_count"] == 0
        assert "paper" in SURFACES and "noir" in SURFACES
        assert "orange" in ACCENTS and "klein" in ACCENTS and len(ICON_SVG) >= 8
        assert SAFE_16X9["ip_bay_right"].h >= 680 and "ip_stage_half_left" in SAFE_16X9
        assert MOBILE_TYPE_FLOOR_1080P["subtitle_cn_min"] >= 54 and MOBILE_TYPE_FLOOR_1080P["hero_keyword_min"] >= 96
        assert_glyphs_covered({"hero_title": ["架构跃迁"], "body_cn": ["核心测试通过"], "ui_prose": ["清晰聚焦"]})
        css_out = generate_css(td / "tokens.css")
        assert "#ECECEB" in css_out and "#08090C" in css_out and "#F25114" in css_out and "--fs-subtitle: 54px" in css_out
        for cls in (".ed-bare-stage", ".ed-split-duel", ".ed-stat-takeover", ".ed-highlight-bar", ".ed-diagram-bare", ".ed-curtain-panel"):
            assert cls in css_out, f"Missing non-card CSS class {cls}"
        subprocess.run(["node", "--check", str(SKILL_ROOT / "engine" / "camera_25d.js")], check=True)
        subprocess.run(["node", "--check", str(SKILL_ROOT / "engine" / "kinetic_type.js")], check=True)
        subprocess.run(["node", "--check", str(SKILL_ROOT / "engine" / "stage_ip_bridge.js")], check=True)
        subprocess.run(["node", "--check", str(SKILL_ROOT / "engine" / "word_sync.js")], check=True)
        subprocess.run([sys.executable, str(SKILL_ROOT / "scripts" / "build_word_index.py"), "--self-test"], check=True)
        subprocess.run([sys.executable, str(SKILL_ROOT / "scripts" / "audit_stage_25d.py"), "--self-test"], check=True)

        # Verify CinemaCamera25D optical Z-DOF Rack Focus, Z-index sandwich occlusion & perspective parallax in Node!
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

const stage = mkEl('div');
const cam = ctx.CinemaCamera25D.create(stage, {{ startX: 960, startY: 540, startFocusZ: 0, breathPx: 0 }});
const bgWord = mkEl('div');
const fgBar = mkEl('div');
cam.registerLayer(bgWord, {{ x: 960, y: 540, z: -140 }});
const ip = ctx.StageIPBridge.mountStageIP(stage, {{ camera: cam, ipDir: '/ip', customDir: '/custom', x: 960, y: 1080, z: 0 }});
cam.registerLayer(fgBar, {{ x: 960, y: 540, z: 160 }});

// Shot 1: focus on IP (z=0), pan right by +400px; Shot 2: focusZoom CLOSEUP onto bgWord (-140) with velocity blur!
cam.addParallaxGlide(0.0, 1.0, {{ x1: 1360, focusZ1: 0 }})
   .addFocusZoom(1.0, 1.8, {{ x: 960, y: 540, z: -140 }}, {{ shotSize: 'CLOSEUP', holdUntil: 2.2 }});

ctx.StageIPBridge.setIPState(ip, 0.1, {{ pose: 'bespoke_hero', mouthCode: 3 }});
if (!ip.anchors.bespoke_hero) throw new Error('custom manifest anchor not merged');
if (ip.mouthImgs.wide_o.style.display !== 'block') throw new Error('custom pose mouth not active');

const cMid = cam.applyFrame(0.5);
if (!(cMid.speedMag > 100)) throw new Error('velocity tracking missing');
// 1. Natural sandwich z-index: bgWord (860) < IP (1000) < fgBar (1160)
if (!(Number(bgWord.style.zIndex) < Number(ip.wrap.style.zIndex) && Number(ip.wrap.style.zIndex) < Number(fgBar.style.zIndex))) {{
  throw new Error('z-index sandwich failed: ' + bgWord.style.zIndex + '/' + ip.wrap.style.zIndex + '/' + fgBar.style.zIndex);
}}
// 2. Optical DOF at focusZ=0: bgWord & fgBar blurred!
if (!bgWord.style.filter.includes('blur(') || !fgBar.style.filter.includes('blur(')) throw new Error('fg/bg bokeh missing');
// 3. True perspective parallax shear: fg moves further left than IP, which moves further left than bgWord!
const tx = (el) => parseFloat(el.style.transform.match(/translate3d\\(([-0-9.]+)px/)[1]);
if (!(tx(fgBar) < tx(ip.wrap) && tx(ip.wrap) < tx(bgWord))) throw new Error('parallax shear ordering wrong');

// 4. FocusZoom CLOSEUP to bgWord (z=-140): bgWord snaps sharp, IP blurs, zoom hits CLOSEUP (~1.62+)!
const cEnd = cam.applyFrame(2.1);
if (!(cEnd.zoom >= 1.60)) throw new Error('CLOSEUP shotSize zoom failed: ' + cEnd.zoom);
if (bgWord.style.filter !== 'none') throw new Error('bgWord should snap sharp after focusZoom: ' + bgWord.style.filter);
if (!ip.wrap.style.filter.includes('blur(')) throw new Error('IP should blur after focusZoom to bgWord');
if (ctx.CinemaCamera25D.anticipationEase(0.11, 0.14) >= 0) throw new Error('anticipation pullback missing');
console.log('CAMERA_25D_ZLAYER_OK');
"""
        probe_out = subprocess.check_output(["node", "-e", cam25d_probe], text=True)
        assert "CAMERA_25D_ZLAYER_OK" in probe_out

        # Verify key_ip_poses.py --calibrate-only auto-mouth calibration on custom poses!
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

        # Step 3: Live 4-State Audio Lip-Sync (Default + Auto-Calibrated Custom Poses!) + Storyboard v5.1 + Bouncy Funk Audio
        subprocess.run([sys.executable, str(SKILL_ROOT / "scripts" / "extract_lipsync.py"), "--self-test"], check=True)
        wav_out = td / "bgm.wav"
        subprocess.run([sys.executable, str(SKILL_ROOT / "scripts" / "audio_upbeat_mix.py"),
                        "--duration", "3.0", "--bpm", "124", "--style", "bouncy_funk", "--out", str(wav_out)], check=True)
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
        # Verify auto-calibrated custom pose ACTUALLY moves mouth pixels between closed vs wide_o!
        c_closed = np.asarray(ip_host.get_pose("custom_fist_pump_hype", flip=False, mouth_state="closed"))
        c_wide = np.asarray(ip_host.get_pose("custom_fist_pump_hype", flip=False, mouth_state="wide_o"))
        assert c_closed.shape == c_wide.shape and int(np.abs(c_closed.astype(int) - c_wide.astype(int)).sum()) > 1000
        # Verify default poses + flipped right-bay parity
        p_closed = np.asarray(ip_host.get_pose("point_up_eureka", flip=False, mouth_state="closed"))
        p_wide = np.asarray(ip_host.get_pose("point_up_eureka", flip=False, mouth_state="wide_o"))
        p_flip_open = np.asarray(ip_host.get_pose("pose_point", flip=True, mouth_state="open"))
        assert p_closed.shape == p_wide.shape and int(np.abs(p_closed.astype(int) - p_wide.astype(int)).sum()) > 1000
        assert p_flip_open.shape[0] == ip_host.target_h
        # Verify pose_window_peek safely ignores mouth compositing & ip_baked_in_stage skips double-paste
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
        assert resolved[1]["x"] < 1860  # auto right-edge anti-clip clamp verified!
        assert resolved[2]["ip_baked_in_stage"] is True
        for m in ("corner", "center_stage", "slide_track", "scale_push", "peek_edge", "recoil_dodge", "interactive_move", "edge_pull"):
            pose = "point_up_eureka" if m in ("corner", "interactive_move", "edge_pull") else "actor"
            ip_host.composite_rich(bg, [{"t0": 0.0, "pose": pose, "mode": m, "edge": "top", "caption": "v51", "vfx": {"kind": "idea"}}], 0.25)
        draw_frameless_tag(bg, "架构跃迁", 72, 44, t=0.5, t0=0.0, t1=3.0, index_str="01.", surface="noir", accent="orange")
        draw_frameless_tag(bg, "三维托底", 72, 130, t=0.5, t0=0.0, t1=3.0, index_str="02.", surface="paper", accent="orange", backdrop_veil=True)
        draw_pixel_tag(bg, "克莱因蓝切换", 1600, 64, t=0.5, t0=0.0, t1=3.0, accent="klein", surface="paper")
        draw_metric_counter(bg, t=1.2, t0=0.0, t1=3.0, kicker="THROUGHPUT", target_val=540, unit_text="倍", accent="klein", surface="noir")
        draw_bottom_caption(bg, "核心测试通过", en_text="mobile-first bold subtitle check", surface="noir")
        mob = make_mobile_preview(bg, phone_w=390)
        assert mob.size == (390, 219)
        scard = draw_summary_card(480, 230, "V5.1", "手机大字", "清晰可读零蚂蚁字", progress=0.8, bar_color="klein", surface="paper")
        composite_depth_sandwich(bg, lambda c: None, scard.resize((1920, 1080)))
        a = np.zeros((480, 854, 3), dtype=np.uint8)
        b = np.full((480, 854, 3), 180, dtype=np.uint8)
        assert optical_whip_bridge(a, b, 0.5, axis="x").shape == (480, 854, 3)
        assert optical_whip_bridge(a, b, 0.5, axis="y").shape == (480, 854, 3)
        for sh in ("diagonal_slash", "center_split", "iris_zoom", "accent_bar"):
            assert mask_wipe_transition(a, b, 0.5, shape=sh, accent="orange").shape == (480, 854, 3)
        assert morph_zoom_transition(a, b, 0.5, direction="in").shape == (480, 854, 3)

        # Verify 4th Scene Type: fetch_video_clip.py --self-test + VideoBackgroundPlate cover-crop reader!
        subprocess.run([sys.executable, str(SKILL_ROOT / "scripts" / "fetch_video_clip.py"), "--self-test"], check=True)
        vplate = VideoBackgroundPlate(draft_mp4, target_size=(1920, 1080), clip_start_s=0.0, clip_end_s=1.0, grade="editorial_dim")
        assert vplate.at_time(0.4).shape == (1080, 1920, 3)

        # Verify Minimal Obsidian Frosted-Glass Storyboard CLI v7.0.0:
        #   Phase A: Step 1 (`stage="step1_blueprint"`) — Mandatory 3D 0-10s Hook + script_text + asset statuses + static-cam warning check!
        sb_spec_s1 = td / "storyboard_step1.json"
        sb_html_s1 = td / "storyboard_step1.html"
        sb_spec_s1.write_text(json.dumps({
            "stage": "step1_blueprint",
            "title": "Smoke Test Step 1 Obsidian Storyboard (v7.0.0)",
            "accent_hex": "#F25114",
            "badges": ["One Row = One Scene = One Modality", "Mandatory 3D 0-10s Hook"],
            "production_standards": [
                {"category": "动效", "detail": "Disney Anticipation + Overlapping + Velocity Motion Blur"},
                {"category": "运镜", "detail": "3D Auto-Framing + 2.5D Z-Dive / OcclusionWipe / Shot-Size Punch"},
                {"category": "剪辑", "detail": "Same-color One-Take + Cross-color Mask/Morph + J-Cut"},
            ],
            "scenes": [
                {
                    "id": "SCENE 01",
                    "scene_type": "3d_plan",
                    "is_hook": True,
                    "title": "0-10s High-Tension 3D Opening Hook",
                    "time": "00.00s - 10.00s",
                    "script_text": "开篇第一秒镜头高速推入三维高张力空间，直接抛出核心冲突与视觉奇观。",
                    "transition_out": "Diagonal Mask Wipe ->",
                    "assets": [
                        {"status": "ready", "kind": "白毛 IP", "name": "内置 front 基准形象", "path": "assets/default_ip/front.png", "image": str(DEFAULT_IP_DIR / "front.png"), "note": "现成已就绪"},
                        {"status": "to_generate", "kind": "Blender 3D 场景", "name": "高张力三维开场空间", "path": "scripts/scene01_hook_3d.py", "note": "Step 2 过审后建模"},
                    ],
                    "plan_3d": {"world": "Architectural hall vs=0.20, immediate 0.0s push-in", "props": "Hero physical mechanism", "camera": "add_frame_subject + add_follow_object + dolly_zoom"},
                    "frames": [
                        {"id": "B01", "t": "00.0s", "shot_size": "CLOSEUP", "clause": "首帧即动三维钩子", "motion": "0.0s Whip Push-In + Shutter Blur"},
                    ],
                },
                {
                    "id": "SCENE 02",
                    "scene_type": "video_real",
                    "title": "Official Product Launch Footage + 2D Overlay",
                    "time": "10.00s - 18.00s",
                    "script_text": "实拍发布会原画面托底，上层叠放清晰的高对比无衬线关键词。",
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
        for needle in ("STEP 1", "timelineRibbon", "inspectorDrawer", "HOOK 0-10s", "已就绪 1", "待生成 2", "待抓取 1", "待投放 1", "检测到静态/弱运镜词", "Omni 1.2 Flash", "复制提示词"):
            assert needle in s1_text, f"Step 1 storyboard missing {needle!r}"
        assert "vh;" not in s1_text and "vh)" not in s1_text, "Generated storyboard HTML must not contain vh units!"
        s1_js = s1_text.split("<script>", 1)[1].rsplit("</script>", 1)[0]
        s1_js_file = td / "s1_inline.js"
        s1_js_file.write_text(s1_js, encoding="utf-8")
        subprocess.run(["node", "--check", str(s1_js_file)], check=True)

        #   Phase B: Step 2 (`stage="step2_visuals"`) — Real 2D Keyframes + Custom IP + Dynamic-Camera AI Ref Plate (ZERO static warning!)
        sb_spec_s2 = td / "storyboard_step2.json"
        sb_html_s2 = td / "storyboard_step2.html"
        sb_spec_s2.write_text(json.dumps({
            "stage": "step2_visuals",
            "title": "Smoke Test Step 2 Obsidian Real Visuals & Dynamic AI Ref Plate (v7.0.0)",
            "accent_hex": "#F25114",
            "badges": ["4-Scene Architecture", "Cards <= 25%", "Hook 0-10s 3D Kinetic"],
            "production_standards": [
                {"category": "动效", "detail": "Disney Anticipation + Overlapping + Velocity Motion Blur"},
                {"category": "运镜", "detail": "Z-Corridor Dive + OcclusionWipe + Shot-Size Punch + Rack Focus"},
                {"category": "剪辑", "detail": "Same-color One-Take + Cross-color Mask/Morph + J-Cut"},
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
                    "transition_out": "Diagonal Mask Wipe ->",
                    "plan_3d": {"world": "Architectural gallery vs=0.20", "props": "Hero physical mechanism", "camera": "add_frame_subject + add_follow_object + dolly_zoom"},
                    "frames": [],
                },
                {
                    "id": "SCENE 02",
                    "scene_type": "2d_noir",
                    "title": "Same-Color Noir 2.5D Spatial Z-Dive",
                    "time": "10.00s - 22.00s",
                    "script_text": "同色系深黑空间内 Z 轴纵深穿行并拉近大特写聚焦核心指标。",
                    "transition_out": "Morph Zoom ->",
                    "frames": [
                        {"id": "KF 01", "t": "10.2s", "shot_size": "CLOSEUP", "image": str(master_png), "clause": "核心指标大特写", "motion": "addShotSizePunch CLOSEUP + Z-Corridor Dive", "z_layers": "fg(+160) > IP(0) > 巨字(-180)", "props": "3D cutout prop", "dof": "focusZ=0 -> -180", "ip": "custom lip-sync live"},
                    ],
                },
                {
                    "id": "SCENE 03",
                    "scene_type": "video_ai",
                    "title": "Flow AI Dynamic-Camera Cel-Shaded Clip + 16:9 Ref Plate",
                    "time": "22.00s - 30.00s",
                    "script_text": "手绘赛璐璐画风白毛主角动态运镜演绎，与前后幕无缝衔接。",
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
        for needle in ("STEP 2", "390px", "HOOK 0-10s", "CUSTOM IP", "复制提示词", "2D VISUAL PROPS", "openRefPlateModal", "ref_frame_img_uri", "data:image/jpeg;base64,"):
            assert needle in s2_text, f"Step 2 storyboard missing {needle!r}"
        assert "检测到静态/弱运镜词" not in s2_text, "Dynamic-camera AI prompt should NOT trigger static-cam warning!"
        s2_js = s2_text.split("<script>", 1)[1].rsplit("</script>", 1)[0]
        s2_js_file = td / "s2_inline.js"
        s2_js_file.write_text(s2_js, encoding="utf-8")
        subprocess.run(["node", "--check", str(s2_js_file)], check=True)
        print("[4/5] v7.0.0 Obsidian Glass Storyboard, Dynamic AI Prompt Lint, 2.5D Pre-Render Gate & WordSync verified")

        # Step 4: Ruthless v7.0 QA 7/7 self-test (including ip_masked_stall=FAIL!) + full audit PASS on 480p@30fps draft!
        subprocess.run([sys.executable, str(SKILL_ROOT / "scripts" / "audit_voxel_cinema.py"), "--self-test"], check=True)
        subprocess.run([
            sys.executable, str(SKILL_ROOT / "scripts" / "audit_voxel_cinema.py"),
            str(draft_mp4), "--tier", "draft", "--aspect", "16:9",
        ], check=True)
        print("[5/5] ALL v7.0.0 ZERO-BAND-AID HARD-GATED CINEMA SMOKE TESTS PASSED 100%!")


if __name__ == "__main__":
    main()
