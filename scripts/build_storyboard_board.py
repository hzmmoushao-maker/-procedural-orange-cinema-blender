#!/usr/bin/env python3
"""Minimal Obsidian Frosted-Glass Director Storyboard & Playable VO Animatic Workspace (v8.0.0).

Supports seamless Step 1 -> Step 2 workflow with ZERO `vh` units and 100% backward compatibility:
  - Per-scene & per-beat narrative blueprint fields:
      * `visual_enactment`  (画面怎么演 / 静音能否看懂)
      * `camera_intent`     (镜头为何锁停或运动)
      * `transition_bridge` (暗切/几何转场桥)
    Displayed as compact 1-line narrative cues directly under scenes/frames AND in full in the Inspector Drawer.
  - Built-In Playable VO Animatic Dock (activated whenever `vo_audio` is provided in spec):
      * Real `<audio>` player + Play/Pause + scrubbable progress bar + live synced timecode + live word-by-word
        highlighted subtitle strip (`word_timeline` / `word_timeline_json`).
      * Step 1 (`step1_blueprint`): live-syncs active scene row & timeline segment + displays live Director Cue Card.
      * Step 2 (`step2_visuals`): upgrades into a 16:9 Playable Animatic Player rendering the active beat's real
        keyframe / AI ref plate with subtle simulated camera pan/zoom matching `camera_intent`!
  - Refined `STATIC_CAM_PAT`: flags dead AI camera prompts (`static camera`, `locked-off`, `fixed shot`,
    `fixed camera`, `stationary camera`, `freezes mid-step`, `no camera movement`) without false-warning calm
    single-intent cinema moves like `smooth steady push-in`.

Usage:
  python3 scripts/build_storyboard_board.py --spec build/storyboard_spec.json --out build/storyboard_board.html [--open]
"""
from __future__ import annotations

import argparse
import base64
import html as html_lib
import io
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import List, Tuple
from PIL import Image


STATIC_CAM_PAT = re.compile(
    r"\b(static camera|locked[- ]off|fixed shot|fixed camera|stationary camera|freezes mid[- ]step|no camera movement)\b",
    re.I,
)


def encode_thumb(img_path: Path, max_w: int = 840, quality: int = 86) -> str:
    im = Image.open(img_path)
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        bg = Image.new("RGB", im.size, (236, 236, 235))
        im_rgba = im.convert("RGBA")
        bg.paste(im_rgba, mask=im_rgba.split()[3])
        im = bg
    else:
        im = im.convert("RGB")
    if im.width > max_w:
        th = max(1, int(round(im.height * (max_w / float(im.width)))))
        im = im.resize((max_w, th), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=quality, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def _resolve_img(raw_img: str, base_dir: Path, max_w: int = 840) -> str:
    if not raw_img:
        return ""
    if raw_img.startswith("data:"):
        return raw_img
    p = Path(raw_img)
    if not p.is_absolute():
        p = base_dir / p
    if not p.exists() or not p.is_file():
        return ""
    try:
        return encode_thumb(p, max_w=max_w)
    except Exception:
        return ""


def _resolve_audio_uri(raw_audio: str, base_dir: Path) -> str:
    raw = str(raw_audio or "").strip()
    if not raw:
        return ""
    if raw.startswith(("http://", "https://", "file://", "data:")):
        return raw
    p = Path(raw)
    if not p.is_absolute():
        p = (base_dir / p).resolve()
    else:
        p = p.resolve()
    return p.as_uri()


def _load_word_timeline(spec: dict, base_dir: Path) -> List[dict]:
    raw_tl = spec.get("word_timeline")
    if raw_tl is None and spec.get("word_timeline_json"):
        tl_path = Path(str(spec["word_timeline_json"]))
        if not tl_path.is_absolute():
            tl_path = base_dir / tl_path
        if tl_path.exists() and tl_path.is_file():
            try:
                raw_tl = json.loads(tl_path.read_text(encoding="utf-8"))
            except Exception:
                raw_tl = None
    if isinstance(raw_tl, dict):
        items = raw_tl.get("words") or raw_tl.get("segments") or []
    elif isinstance(raw_tl, list):
        items = raw_tl
    else:
        items = []

    out: List[dict] = []
    for it in items:
        if not isinstance(it, dict):
            continue
        w = str(it.get("word", it.get("text", it.get("w", "")))).strip()
        if not w:
            continue
        try:
            st = float(it.get("start", it.get("s", 0.0)) or 0.0)
            en = float(it.get("end", it.get("e", st + 0.18)) or (st + 0.18))
            out.append({"w": w, "s": round(st, 3), "e": round(max(st + 0.02, en), 3)})
        except Exception:
            continue
    return out


def _safe_json(obj) -> str:
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def _infer_scene_type(sc: dict) -> str:
    st = str(sc.get("scene_type", "")).strip().lower()
    if st in ("2d_paper", "2d_noir", "3d_plan", "3d_rendered", "video_real", "video_ai"):
        return st
    tag = (str(sc.get("tag", "")) + " " + str(sc.get("kind", ""))).lower()
    if "video_ai" in tag or "flow" in tag or "omni" in tag:
        return "video_ai"
    if "video" in tag or "footage" in tag or "实拍" in tag or "视频" in tag:
        return "video_real"
    if "3d" in tag or "voxel" in tag or "blender" in tag:
        has_img = any(bool(fr.get("image")) for fr in sc.get("frames", []))
        return "3d_rendered" if has_img else "3d_plan"
    if "paper" in tag or "纸白" in tag or "白" in tag:
        return "2d_paper"
    return "2d_noir"


def _normalize_asset_status(raw: str) -> str:
    s = str(raw or "").strip().lower()
    if s in ("ready", "existing", "done", "已有", "已就绪"):
        return "ready"
    if s in ("to_fetch", "fetch", "yt_dlp", "yt-dlp", "待抓取"):
        return "to_fetch"
    if s in ("user_drop", "drop", "user", "flow", "待投放", "待用户投放"):
        return "user_drop"
    return "to_generate"


def _parse_duration_s(time_str: str) -> float:
    nums = re.findall(r"(\d+(?:\.\d+)?)\s*s", str(time_str or ""))
    if len(nums) >= 2:
        try:
            d = float(nums[1]) - float(nums[0])
            if d > 0.2:
                return round(d, 2)
        except Exception:
            pass
    mmss = re.findall(r"(\d+):(\d+(?:\.\d+)?)", str(time_str or ""))
    if len(mmss) >= 2:
        try:
            t0 = int(mmss[0][0]) * 60 + float(mmss[0][1])
            t1 = int(mmss[1][0]) * 60 + float(mmss[1][1])
            if t1 > t0:
                return round(t1 - t0, 2)
        except Exception:
            pass
    return 10.0


def _parse_time_span_s(time_str: str, fallback_t0: float, fallback_dur: float = 10.0) -> Tuple[float, float]:
    nums = re.findall(r"(\d+(?:\.\d+)?)\s*s", str(time_str or ""))
    if len(nums) >= 2:
        try:
            a, b = float(nums[0]), float(nums[1])
            if b > a:
                return round(a, 3), round(b, 3)
        except Exception:
            pass
    mmss = re.findall(r"(\d+):(\d+(?:\.\d+)?)", str(time_str or ""))
    if len(mmss) >= 2:
        try:
            t0 = int(mmss[0][0]) * 60 + float(mmss[0][1])
            t1 = int(mmss[1][0]) * 60 + float(mmss[1][1])
            if t1 > t0:
                return round(t0, 3), round(t1, 3)
        except Exception:
            pass
    return round(fallback_t0, 3), round(fallback_t0 + max(0.5, fallback_dur), 3)


def _parse_point_time_s(t_val, fallback_t: float) -> float:
    if isinstance(t_val, (int, float)):
        return round(float(t_val), 3)
    s = str(t_val or "").strip()
    mmss = re.search(r"(\d+):(\d+(?:\.\d+)?)", s)
    if mmss:
        return round(int(mmss.group(1)) * 60 + float(mmss.group(2)), 3)
    num = re.search(r"(\d+(?:\.\d+)?)", s)
    if num:
        return round(float(num.group(1)), 3)
    return round(fallback_t, 3)


def build_storyboard_html(spec: dict, base_dir: Path, thumb_w: int = 840, html_abs_path: str = "") -> str:
    stage = str(spec.get("stage", "step2_visuals")).strip().lower()
    if stage not in ("step1_blueprint", "step2_visuals"):
        stage = "step2_visuals"
    default_title = (
        "Step 1 · 全片架构与素材盘点"
        if stage == "step1_blueprint"
        else "Step 2 · 静态定妆与全片分镜"
    )
    title = spec.get("title", default_title)
    accent_hex = spec.get("accent_hex", "#F25114")
    swatches = spec.get("swatches", ["#ECECEB", "#08090C", "#C8C3B9", accent_hex])
    badges = spec.get("badges", [])
    standards = spec.get("production_standards", [])

    vo_audio_raw = str(spec.get("vo_audio", "") or "").strip()
    vo_audio_uri = _resolve_audio_uri(vo_audio_raw, base_dir)
    word_timeline = _load_word_timeline(spec, base_dir)

    custom_ip_raw = spec.get("custom_ip") or None
    custom_ip_out = None
    if isinstance(custom_ip_raw, dict):
        poses_out = []
        for po in custom_ip_raw.get("poses", []):
            poses_out.append({
                "name": po.get("name", "custom_pose"),
                "use": po.get("use", ""),
                "mouth": po.get("mouth", "4-state lip-sync"),
                "status": _normalize_asset_status(po.get("status", "ready" if po.get("image") else "to_generate")),
                "img": _resolve_img(str(po.get("image", "")), base_dir, max_w=460),
            })
        qa_uri = _resolve_img(str(custom_ip_raw.get("qa_lipsync_image", "")), base_dir, max_w=920)
        if poses_out or qa_uri:
            custom_ip_out = {
                "summary": custom_ip_raw.get("summary", "本片定制 IP 动作与自动 4 态口型像素校准"),
                "poses": poses_out,
                "qa_lipsync_img": qa_uri,
            }

    props_out = []
    for pr in spec.get("props_2d", []):
        props_out.append({
            "name": pr.get("name", "prop"),
            "role": pr.get("role", ""),
            "layer": pr.get("layer", "mid"),
            "status": _normalize_asset_status(pr.get("status", "ready" if pr.get("image") else "to_generate")),
            "img": _resolve_img(str(pr.get("image", "")), base_dir, max_w=420),
        })

    scenes_out = []
    total_kf = 0
    asset_counts = {"ready": 0, "to_generate": 0, "to_fetch": 0, "user_drop": 0}
    cursor_t = 0.0

    for sc in spec.get("scenes", []):
        st = _infer_scene_type(sc)
        dur_s = _parse_duration_s(sc.get("time", ""))
        t0_s, t1_s = _parse_time_span_s(sc.get("time", ""), fallback_t0=cursor_t, fallback_dur=dur_s)
        cursor_t = max(cursor_t, t1_s)

        raw_frames = sc.get("frames") or sc.get("beats") or []
        frames_out = []
        for f_idx, fr in enumerate(raw_frames):
            total_kf += 1
            fb_t = t0_s + (t1_s - t0_s) * (f_idx / max(1, len(raw_frames)))
            frames_out.append({
                "id": fr.get("id", f"KF {total_kf:02d}"),
                "t": fr.get("t", f"{fb_t:.1f}s"),
                "t_s": _parse_point_time_s(fr.get("t_s", fr.get("t", fb_t)), fb_t),
                "img": _resolve_img(str(fr.get("image", "")), base_dir, max_w=thumb_w),
                "clause": fr.get("clause", ""),
                "shot_size": fr.get("shot_size", ""),
                "motion": fr.get("motion", ""),
                "z_layers": fr.get("z_layers", ""),
                "props": fr.get("props", ""),
                "dof": fr.get("dof", ""),
                "ip": fr.get("ip", ""),
                "visual_enactment": str(fr.get("visual_enactment", "") or "").strip(),
                "camera_intent": str(fr.get("camera_intent", "") or "").strip(),
                "transition_bridge": str(fr.get("transition_bridge", "") or "").strip(),
                "ip_interaction": str(fr.get("ip_interaction", "") or "").strip(),
                "motion_to_next": str(fr.get("motion_to_next", "") or "").strip(),
                "element_morph": str(fr.get("element_morph", "") or "").strip(),
                "ease_curve": str(fr.get("ease_curve", "") or "").strip(),
            })

        assets_out = []
        for ast in sc.get("assets", []):
            ast_status = _normalize_asset_status(ast.get("status", "to_generate"))
            asset_counts[ast_status] += 1
            assets_out.append({
                "status": ast_status,
                "kind": ast.get("kind", "素材"),
                "name": ast.get("name", ""),
                "path": ast.get("path", ""),
                "note": ast.get("note", ""),
                "img": _resolve_img(str(ast.get("image", "")), base_dir, max_w=420),
            })

        raw_script = sc.get("script_text", "")
        script_text = "\n".join(str(x) for x in raw_script if x) if isinstance(raw_script, list) else str(raw_script or "").strip()

        vplan_raw = sc.get("video_plan")
        vplan_out = None
        if isinstance(vplan_raw, dict):
            vplan_out = dict(vplan_raw)
            ref_img_candidate = str(
                vplan_raw.get("start_frame_image")
                or vplan_raw.get("ref_frame_image")
                or vplan_raw.get("ref_image_preview")
                or vplan_raw.get("ref_image")
                or ""
            )
            end_img_candidate = str(
                vplan_raw.get("end_frame_image")
                or vplan_raw.get("last_frame_image")
                or vplan_raw.get("end_image")
                or ""
            )
            vplan_out["ref_frame_img_uri"] = _resolve_img(ref_img_candidate, base_dir, max_w=thumb_w)
            vplan_out["end_frame_img_uri"] = _resolve_img(end_img_candidate, base_dir, max_w=thumb_w)
            vplan_out["ref_frame_path_display"] = str(
                vplan_raw.get("start_frame_path")
                or vplan_raw.get("ref_frame_path")
                or vplan_raw.get("start_frame_image")
                or vplan_raw.get("ref_frame_image")
                or vplan_raw.get("ref_image")
                or ""
            )
            vplan_out["end_frame_path_display"] = str(
                vplan_raw.get("end_frame_path")
                or vplan_raw.get("end_frame_image")
                or vplan_raw.get("last_frame_image")
                or ""
            )
            if "style_lock" not in vplan_out and st == "video_ai":
                vplan_out["style_lock"] = "锚定白毛 IP 手绘暗墨赛璐璐 · 首尾帧状态演变 + 单一推进动态运镜"
            prompt_str = str(vplan_out.get("flow_prompt", ""))
            m_static = STATIC_CAM_PAT.search(prompt_str)
            warns = []
            if st == "video_ai" and m_static:
                warns.append(f"检测到静态/弱运镜词「{m_static.group(0)}」：AI 视频必须改写为单一推进/推拉动态运镜！")
            if st == "video_ai" and stage == "step2_visuals" and not vplan_out["end_frame_img_uri"]:
                warns.append("缺少尾帧 (end_frame_image)：含状态变化的 Flow AI 镜头必须成对提供首帧(爆发前)+尾帧(爆发后)，严禁在首帧直接画完高潮结果！")
            vplan_out["static_cam_warning"] = " | ".join(warns)

        missing_3d_preview_warn = (
            "缺少 3D 50% 预览静帧：Gate 2 必须先出 3D 50% 静帧交用户核对确认（不可留空），严禁绕过直接渲染 1080p！"
            if (stage == "step2_visuals" and st in ("3d_plan", "3d_rendered") and not any(bool(fr["img"]) for fr in frames_out))
            else ""
        )

        scenes_out.append({
            "idx": len(scenes_out) + 1,
            "id": sc.get("id", f"SCENE {len(scenes_out) + 1:02d}"),
            "scene_type": st,
            "is_hook": bool(sc.get("is_hook", False)),
            "title": sc.get("title", ""),
            "time": sc.get("time", f"{t0_s:05.2f}s - {t1_s:05.2f}s"),
            "t0_s": t0_s,
            "t1_s": t1_s,
            "duration_s": round(max(0.2, t1_s - t0_s), 2),
            "script_text": script_text,
            "camera_continuity": sc.get("camera_continuity", ""),
            "transition_out": sc.get("transition_out", "Designed Transition →"),
            "summary": sc.get("summary", ""),
            "sightline": sc.get("sightline", ""),
            "visual_enactment": str(sc.get("visual_enactment", "") or "").strip(),
            "camera_intent": str(sc.get("camera_intent", "") or "").strip(),
            "transition_bridge": str(sc.get("transition_bridge", "") or "").strip(),
            "bridge_to_next": str(sc.get("bridge_to_next", "") or sc.get("transition_bridge", "") or sc.get("transition_out", "")).strip(),
            "ip_interaction": str(sc.get("ip_interaction", "") or "").strip(),
            "missing_3d_preview_warning": missing_3d_preview_warn,
            "assets": assets_out,
            "plan_3d": sc.get("plan_3d") or None,
            "video_plan": vplan_out,
            "frames": frames_out,
        })

    safe_title = html_lib.escape(str(title))
    swatch_html = "".join(
        f'<i class="swatch" style="background:{html_lib.escape(str(c))}" title="{html_lib.escape(str(c))}"></i>'
        for c in swatches
    )
    step_label = "STEP 1 · 架构拆分" if stage == "step1_blueprint" else "STEP 2 · 视觉定妆"

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{safe_title}</title>
<style>
  :root {{
    --bg: #0d0e0e;
    --bg-2: #151616;
    --glass: rgba(34, 35, 35, 0.56);
    --glass-hi: rgba(48, 49, 48, 0.62);
    --line: rgba(228, 228, 222, 0.10);
    --line-2: rgba(232, 232, 226, 0.22);
    --text: #ecece9;
    --text-2: #a5a6a1;
    --muted: #75766f;
    --gold: #e6cf98;
    --accent: {accent_hex};
    --sage: #6be3ad;
    --ice: #acd6e8;
    --lav: #c3bcf2;
    --rose: #ff7385;
    --radius: 14px;
    --font-sans: -apple-system, BlinkMacSystemFont, "SF Pro Text", "PingFang SC", "Hiragino Sans GB", "Helvetica Neue", sans-serif;
    --font-mono: ui-monospace, "SF Mono", Menlo, monospace;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    background: var(--bg);
    color: var(--text);
    font: 13px/1.55 var(--font-sans);
    font-feature-settings: "tnum";
    -webkit-font-smoothing: antialiased;
  }}
  button {{ font: inherit; color: inherit; cursor: pointer; }}
  code {{ font-family: var(--font-mono); font-size: 11.5px; color: var(--text-2); }}

  body::before {{
    content: "";
    position: fixed; inset: 0; pointer-events: none; z-index: 0;
    background:
      radial-gradient(640px 380px at 18% 0%, rgba(236, 236, 232, 0.045), transparent 72%),
      radial-gradient(560px 340px at 86% 8%, rgba(230, 207, 152, 0.032), transparent 70%);
  }}

  .glass {{
    background: linear-gradient(160deg, rgba(44, 45, 44, 0.44), rgba(14, 15, 15, 0.78));
    border: 1px solid var(--line);
    border-radius: var(--radius);
    backdrop-filter: blur(18px) saturate(1.2);
    -webkit-backdrop-filter: blur(18px) saturate(1.2);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.045), 0 18px 48px rgba(0, 0, 0, 0.34);
  }}

  .topbar {{
    position: sticky; top: 0; z-index: 40;
    display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; gap: 16px;
    padding: 12px 28px;
    background: rgba(13, 14, 14, 0.84);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border-bottom: 1px solid var(--line);
  }}
  @media (max-width: 1080px) {{
    .topbar {{ grid-template-columns: 1fr; gap: 10px; padding: 12px 16px; }}
    .top-right {{ justify-content: flex-start !important; }}
  }}
  .brand {{ display: flex; align-items: center; gap: 12px; min-width: 0; }}
  .brand-mark {{
    width: 30px; height: 30px; border-radius: 9px; flex-shrink: 0;
    display: grid; place-items: center;
    background: rgba(236, 236, 232, 0.06);
    border: 1px solid rgba(230, 207, 152, 0.24);
    font-family: var(--font-mono); font-size: 11px; font-weight: 700; color: var(--gold);
  }}
  .brand-text {{ display: flex; flex-direction: column; min-width: 0; }}
  .brand-title {{ font-size: 14px; font-weight: 600; color: var(--text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .brand-sub {{ font-family: var(--font-mono); font-size: 10.5px; letter-spacing: 0.08em; color: var(--muted); display: flex; align-items: center; gap: 8px; }}
  .brand-sub b {{ color: var(--gold); font-weight: 600; }}

  .nav-pills {{
    display: inline-flex; gap: 3px; padding: 3px; border-radius: 999px;
    background: rgba(26, 27, 27, 0.72); border: 1px solid var(--line);
    justify-self: center;
  }}
  .nav-pills button {{
    border: 0; background: none; padding: 6px 16px; border-radius: 999px;
    color: var(--text-2); font-size: 12.5px; font-weight: 500;
    display: inline-flex; align-items: baseline; gap: 6px; transition: all 0.16s ease;
  }}
  .nav-pills button em {{ font-style: normal; font-family: var(--font-mono); font-size: 10px; color: var(--muted); letter-spacing: 0.06em; }}
  .nav-pills button:hover {{ color: var(--text); }}
  .nav-pills button.active {{
    color: var(--text);
    background: linear-gradient(180deg, rgba(236, 236, 232, 0.13), rgba(236, 236, 232, 0.04));
    box-shadow: inset 0 0 0 1px rgba(236, 236, 232, 0.22);
  }}
  .nav-pills button.active em {{ color: var(--gold); }}

  .top-right {{ display: flex; justify-content: flex-end; align-items: center; gap: 8px; flex-wrap: wrap; }}
  .pill-btn {{
    display: inline-flex; align-items: center; gap: 6px;
    height: 30px; padding: 0 12px; border-radius: 999px;
    border: 1px solid var(--line); background: rgba(255, 255, 255, 0.03);
    color: var(--text-2); font-size: 11.5px; transition: all 0.15s ease;
  }}
  .pill-btn:hover {{ color: var(--text); border-color: var(--line-2); }}
  .pill-btn.active {{ color: var(--text); border-color: rgba(230, 207, 152, 0.45); background: rgba(230, 207, 152, 0.08); }}

  .shell {{
    position: relative; z-index: 1;
    max-width: 1560px; margin: 0 auto;
    padding: 20px 28px 64px;
    display: flex; flex-direction: column; gap: 18px;
  }}
  @media (max-width: 760px) {{ .shell {{ padding: 14px 14px 48px; }} }}

  .overview-bar {{
    padding: 14px 18px;
    display: flex; flex-direction: column; gap: 12px;
  }}
  .overview-top {{
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
  }}
  .meta-line {{ display: flex; flex-wrap: wrap; align-items: center; gap: 12px; font-size: 12px; color: var(--text-2); }}
  .meta-sep {{ width: 1px; height: 12px; background: var(--line-2); }}
  .swatch-row {{ display: inline-flex; align-items: center; gap: 5px; }}
  .swatch {{ width: 10px; height: 10px; border-radius: 3px; border: 1px solid rgba(255,255,255,0.2); display: inline-block; }}

  .dot {{ width: 6px; height: 6px; border-radius: 50%; display: inline-block; flex-shrink: 0; }}
  .dot-ready {{ background: var(--sage); }}
  .dot-to_generate {{ background: var(--gold); }}
  .dot-to_fetch {{ background: var(--ice); }}
  .dot-user_drop {{ background: var(--lav); }}
  .dot-accent {{ background: var(--accent); }}
  .stat-pair {{ display: inline-flex; align-items: center; gap: 5px; font-family: var(--font-mono); font-size: 11px; color: var(--text-2); }}

  .timeline-ribbon {{
    display: flex; gap: 4px; width: 100%; height: 38px;
  }}
  .tl-seg {{
    position: relative; min-width: 44px; border-radius: 8px;
    border: 1px solid var(--line); background: rgba(255, 255, 255, 0.025);
    padding: 4px 8px; display: flex; flex-direction: column; justify-content: center;
    overflow: hidden; cursor: pointer; transition: all 0.15s ease;
  }}
  .tl-seg:hover {{ border-color: var(--line-2); background: rgba(255, 255, 255, 0.06); }}
  .tl-seg.is-hook {{ border-color: rgba(242, 81, 20, 0.42); }}
  .tl-seg.is-playing {{
    border-color: var(--accent);
    background: rgba(242, 81, 20, 0.14);
    box-shadow: 0 0 0 1px rgba(242, 81, 20, 0.32);
  }}
  .tl-seg .tl-idx {{ font-family: var(--font-mono); font-size: 10px; color: var(--gold); line-height: 1.1; }}
  .tl-seg .tl-kind {{ font-size: 10.5px; color: var(--text-2); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; line-height: 1.2; }}

  .filter-row {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; }}
  .filter-group {{ display: flex; flex-wrap: wrap; gap: 6px; }}
  .f-chip {{
    border: 1px solid transparent; background: transparent; color: var(--muted);
    font-size: 11.5px; padding: 3px 10px; border-radius: 999px; transition: all 0.14s ease;
  }}
  .f-chip:hover {{ color: var(--text); }}
  .f-chip.active {{ color: var(--text); border-color: var(--line-2); background: rgba(255, 255, 255, 0.05); }}

  /* Playable VO Animatic Dock (v8.0.0 — Zero vh units!) */
  .animatic-dock {{
    padding: 14px 18px;
    display: none;
    flex-direction: column;
    gap: 12px;
    border-color: rgba(230, 207, 152, 0.24);
  }}
  .animatic-dock.enabled {{ display: flex; }}
  .vo-controls {{
    display: flex; flex-wrap: wrap; align-items: center; gap: 12px;
  }}
  .vo-play-btn {{
    display: inline-flex; align-items: center; gap: 6px;
    height: 32px; padding: 0 14px; border-radius: 999px;
    border: 1px solid rgba(242, 81, 20, 0.55);
    background: rgba(242, 81, 20, 0.16);
    color: var(--text); font-size: 12px; font-weight: 600;
    transition: all 0.15s ease;
  }}
  .vo-play-btn:hover {{ background: rgba(242, 81, 20, 0.28); }}
  .vo-time {{ font-family: var(--font-mono); font-size: 11.5px; color: var(--gold); min-width: 112px; }}
  .vo-seek {{
    flex: 1; min-width: 160px; height: 5px;
    accent-color: var(--accent); cursor: pointer;
  }}
  .vo-badge {{
    font-family: var(--font-mono); font-size: 11px; color: var(--text-2);
    padding: 3px 10px; border-radius: 999px; border: 1px solid var(--line-2);
    background: rgba(255, 255, 255, 0.03);
  }}
  .animatic-body {{
    display: grid; grid-template-columns: 1fr; gap: 14px; align-items: stretch;
  }}
  .animatic-body.with-stage {{
    grid-template-columns: minmax(320px, 500px) 1fr;
  }}
  @media (max-width: 920px) {{ .animatic-body.with-stage {{ grid-template-columns: 1fr; }} }}
  .animatic-stage {{
    position: relative; width: 100%; aspect-ratio: 16 / 9;
    border-radius: 11px; overflow: hidden;
    background: #08090c; border: 1px solid var(--line-2);
    display: flex; align-items: center; justify-content: center;
  }}
  .animatic-stage-img {{
    width: 100%; height: 100%; object-fit: cover; display: block;
    transition: transform 0.24s ease-out;
    will-change: transform;
  }}
  .animatic-stage-sub {{
    position: absolute; left: 12px; right: 12px; bottom: 10px;
    padding: 6px 12px; border-radius: 8px;
    background: rgba(8, 9, 12, 0.78); border: 1px solid rgba(255, 255, 255, 0.12);
    font-size: 13px; text-align: center; color: var(--text);
  }}
  .animatic-cue-card {{
    padding: 12px 14px; border-radius: 11px;
    background: rgba(13, 14, 14, 0.65); border: 1px solid var(--line);
    display: flex; flex-direction: column; justify-content: center; gap: 9px;
  }}
  .vo-sub-strip {{
    font-size: 14px; line-height: 1.65; color: var(--text-2);
    padding: 8px 10px; border-radius: 8px;
    background: rgba(255, 255, 255, 0.03); border: 1px solid var(--line);
    min-height: 44px;
  }}
  .vo-w {{ transition: color 0.08s ease; }}
  .vo-w.spoken {{ color: var(--text); }}
  .vo-w.active {{
    color: var(--accent); font-weight: 700;
    text-decoration: underline; text-underline-offset: 3px;
  }}
  .cue-grid {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 8px;
  }}
  .cue-cell {{
    padding: 7px 10px; border-radius: 8px;
    background: rgba(255, 255, 255, 0.025); border: 1px solid var(--line);
    display: flex; flex-direction: column; gap: 2px;
  }}
  .cue-cell b {{ font-family: var(--font-mono); font-size: 10px; color: var(--gold); letter-spacing: 0.06em; }}
  .cue-cell span {{ font-size: 12px; color: var(--text); }}

  /* Compact 1-line narrative bar directly under scene & frame */
  .narrative-line {{
    display: flex; flex-wrap: wrap; align-items: center; gap: 10px;
    padding: 5px 10px; border-radius: 8px;
    background: rgba(255, 255, 255, 0.025); border: 1px solid var(--line);
    font-size: 11.5px; color: var(--text-2);
    overflow: hidden;
  }}
  .narr-item {{
    display: inline-flex; align-items: center; gap: 5px;
    max-width: 100%; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  }}
  .narr-item b {{ font-family: var(--font-mono); font-size: 10px; color: var(--gold); flex-shrink: 0; }}
  .kf-narr {{
    font-size: 10.8px; color: var(--text-2);
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
    padding-top: 2px; border-top: 1px solid rgba(255, 255, 255, 0.06);
  }}
  .kf-narr b {{ font-family: var(--font-mono); font-size: 9.8px; color: var(--gold); margin-right: 4px; }}

  .view-panel {{ display: none; flex-direction: column; gap: 16px; }}
  .view-panel.active {{ display: flex; }}

  .scene-card {{
    padding: 18px 20px;
    display: flex; flex-direction: column; gap: 14px;
    transition: border-color 0.16s ease, box-shadow 0.16s ease;
  }}
  .scene-card:hover {{ border-color: var(--line-2); }}
  .scene-card.is-hook {{ border-color: rgba(230, 207, 152, 0.28); }}
  .scene-card.is-playing {{
    border-color: var(--accent);
    box-shadow: 0 0 0 1px rgba(242, 81, 20, 0.35), 0 18px 48px rgba(0, 0, 0, 0.42);
  }}
  .scene-card.hidden-by-filter {{ display: none; }}

  .sc-head {{
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
  }}
  .sc-head-left {{ display: flex; align-items: center; gap: 10px; flex-wrap: wrap; min-width: 0; }}
  .sc-num {{ font-family: var(--font-mono); font-size: 12px; font-weight: 600; color: var(--gold); letter-spacing: 0.08em; }}
  .sc-mode {{
    font-family: var(--font-mono); font-size: 10.5px; letter-spacing: 0.06em;
    padding: 2px 9px; border-radius: 999px;
    border: 1px solid var(--line-2); color: var(--text-2); background: rgba(255, 255, 255, 0.03);
    display: inline-flex; align-items: center; gap: 6px;
  }}
  .sc-title {{ font-size: 15.5px; font-weight: 600; color: var(--text); }}
  .sc-time {{ font-family: var(--font-mono); font-size: 11.5px; color: var(--muted); }}

  .sc-head-right {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
  .sc-trans {{
    font-family: var(--font-mono); font-size: 11px; color: var(--muted);
    padding: 3px 10px; border-radius: 999px; border: 1px solid var(--line);
  }}
  .inspect-btn {{
    font-size: 11.5px; padding: 4px 12px; border-radius: 999px;
    border: 1px solid var(--line-2); background: rgba(255, 255, 255, 0.04);
    color: var(--text); transition: all 0.14s ease;
  }}
  .inspect-btn:hover {{ border-color: var(--gold); color: var(--gold); }}

  .sc-excerpt {{
    font-size: 12.5px; color: var(--text-2);
    display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
    padding-left: 10px; border-left: 2px solid var(--line-2);
  }}

  .kf-grid {{
    display: grid; grid-template-columns: repeat(auto-fill, minmax(295px, 1fr)); gap: 13px;
  }}
  .kf-grid.compact {{
    grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 10px;
  }}
  .shell.phone-mode .kf-grid {{ display: flex; overflow-x: auto; gap: 14px; padding-bottom: 6px; }}
  .kf-tile {{
    background: var(--bg-2); border: 1px solid var(--line); border-radius: 11px;
    overflow: hidden; cursor: pointer; display: flex; flex-direction: column;
    transition: border-color 0.15s ease, transform 0.15s ease;
  }}
  .shell.phone-mode .kf-tile {{ flex: 0 0 390px; max-width: 100%; border-color: rgba(230, 207, 152, 0.45); }}
  .kf-tile:hover {{ border-color: var(--line-2); transform: translateY(-2px); }}
  .kf-media {{
    position: relative; width: 100%; aspect-ratio: 16 / 9; background: #090a0a;
    overflow: hidden; display: flex; align-items: center; justify-content: center;
  }}
  .kf-media img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .kf-shot-tag {{
    position: absolute; top: 8px; left: 8px;
    font-family: var(--font-mono); font-size: 10px; letter-spacing: 0.06em;
    padding: 2px 7px; border-radius: 5px;
    background: rgba(13, 14, 14, 0.78); border: 1px solid rgba(255,255,255,0.14); color: var(--gold);
  }}
  .kf-t-tag {{
    position: absolute; top: 8px; right: 8px;
    font-family: var(--font-mono); font-size: 10px;
    padding: 2px 7px; border-radius: 5px;
    background: rgba(13, 14, 14, 0.78); color: var(--text-2);
  }}
  .kf-meta {{ padding: 10px 12px 12px; display: flex; flex-direction: column; gap: 4px; }}
  .kf-top-inline {{ display: flex; justify-content: space-between; align-items: center; gap: 6px; font-family: var(--font-mono); font-size: 10.5px; color: var(--muted); }}
  .kf-top-inline b {{ color: var(--gold); font-weight: 600; }}
  .kf-clause {{ font-size: 13px; font-weight: 560; color: var(--text); }}
  .kf-motion {{ font-family: var(--font-mono); font-size: 11px; color: var(--text-2); }}

  .media-split {{
    display: grid; grid-template-columns: minmax(300px, 440px) 1fr; gap: 14px; align-items: stretch;
  }}
  @media (max-width: 900px) {{ .media-split {{ grid-template-columns: 1fr; }} }}
  .plate-frame {{
    background: #0a0b0b; border: 1px solid var(--line); border-radius: 11px; overflow: hidden;
    display: flex; flex-direction: column;
  }}
  .plate-frame.clickable {{ cursor: pointer; }}
  .plate-frame.clickable:hover {{ border-color: var(--line-2); }}
  .plate-canvas {{
    width: 100%; aspect-ratio: 16 / 9; display: flex; align-items: center; justify-content: center;
    background: #090a0a; overflow: hidden;
  }}
  .plate-canvas img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .plate-empty {{
    padding: 18px; text-align: center; font-family: var(--font-mono); font-size: 11.5px; color: var(--muted);
  }}
  .plate-foot {{ padding: 9px 12px; border-top: 1px solid var(--line); display: flex; flex-direction: column; gap: 3px; }}
  .plate-foot-title {{ font-size: 11.5px; color: var(--gold); }}

  .prompt-panel {{
    background: rgba(13, 14, 14, 0.72); border: 1px solid var(--line); border-radius: 11px;
    padding: 12px 14px; display: flex; flex-direction: column; gap: 8px; justify-content: space-between;
  }}
  .prompt-head {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap; }}
  .prompt-label {{ font-family: var(--font-mono); font-size: 10.5px; letter-spacing: 0.08em; color: var(--muted); text-transform: uppercase; }}
  .prompt-body {{
    font-family: var(--font-mono); font-size: 11.8px; color: var(--text); line-height: 1.6;
    white-space: pre-wrap; word-break: break-word;
  }}
  .warn-banner {{
    font-size: 11.5px; color: var(--rose);
    padding: 6px 10px; border-radius: 7px;
    background: rgba(255, 115, 133, 0.08); border: 1px solid rgba(255, 115, 133, 0.28);
  }}
  .copy-btn {{
    border: 1px solid var(--line-2); background: rgba(255,255,255,0.04); color: var(--text);
    font-size: 11px; padding: 4px 11px; border-radius: 999px; transition: all 0.14s ease;
  }}
  .copy-btn:hover {{ border-color: var(--gold); color: var(--gold); }}

  .plan-grid {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 10px;
    padding: 12px 14px; border-radius: 10px; background: rgba(255,255,255,0.02); border: 1px solid var(--line);
  }}
  .plan-cell {{ display: flex; flex-direction: column; gap: 3px; }}
  .plan-k {{ font-family: var(--font-mono); font-size: 10px; letter-spacing: 0.08em; color: var(--muted); text-transform: uppercase; }}
  .plan-v {{ font-size: 12.5px; color: var(--text); }}

  .sc-foot {{
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px;
    padding-top: 8px; border-top: 1px solid var(--line);
    font-size: 11.5px; color: var(--muted);
  }}
  .sc-asset-chips {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }}
  .ast-mini {{
    display: inline-flex; align-items: center; gap: 6px; color: var(--text-2);
    font-size: 11.5px; cursor: pointer;
  }}
  .ast-mini:hover {{ color: var(--text); }}
  .ast-mini img {{ width: 22px; height: 22px; border-radius: 4px; object-fit: contain; background: #ececeb; border: 1px solid var(--line); }}

  .section-block {{ padding: 18px 20px; display: flex; flex-direction: column; gap: 14px; }}
  .eyebrow {{ font-family: var(--font-mono); font-size: 10.5px; letter-spacing: 0.18em; color: var(--gold); text-transform: uppercase; }}
  .asset-gallery {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(186px, 1fr)); gap: 12px; }}
  .asset-tile {{
    background: var(--bg-2); border: 1px solid var(--line); border-radius: 10px;
    overflow: hidden; cursor: pointer; display: flex; flex-direction: column; transition: border-color 0.15s ease;
  }}
  .asset-tile:hover {{ border-color: var(--line-2); }}
  .asset-tile img {{ width: 100%; height: 132px; object-fit: contain; background: #ececeb; display: block; }}
  .asset-tile-cap {{ padding: 9px 10px; display: flex; flex-direction: column; gap: 2px; }}
  .asset-tile-cap b {{ font-size: 12px; font-weight: 560; color: var(--text); word-break: break-word; }}
  .asset-tile-cap span {{ font-family: var(--font-mono); font-size: 10.5px; color: var(--muted); }}

  .std-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(310px, 1fr)); gap: 12px; }}
  .std-card {{ padding: 14px 16px; background: rgba(255,255,255,0.02); border: 1px solid var(--line); border-radius: 10px; display: flex; flex-direction: column; gap: 5px; }}
  .std-card b {{ font-family: var(--font-mono); font-size: 11px; color: var(--gold); letter-spacing: 0.06em; }}
  .std-card p {{ font-size: 12.5px; color: var(--text-2); }}

  .drawer-backdrop {{
    display: none; position: fixed; inset: 0; z-index: 70;
    background: rgba(5, 6, 6, 0.54);
  }}
  .drawer-backdrop.open {{ display: block; }}
  .inspector-drawer {{
    position: fixed; top: 14px; right: 14px; bottom: 14px; width: 500px; max-width: calc(100% - 28px);
    z-index: 80; display: none; flex-direction: column; overflow: hidden;
  }}
  .inspector-drawer.open {{ display: flex; }}
  .drawer-head {{
    padding: 16px 18px; border-bottom: 1px solid var(--line);
    display: flex; align-items: center; justify-content: space-between; gap: 10px;
  }}
  .drawer-body {{
    padding: 18px; overflow-y: auto; display: flex; flex-direction: column; gap: 16px; flex: 1;
  }}
  .drawer-sec {{ display: flex; flex-direction: column; gap: 7px; }}
  .drawer-script {{
    font-size: 14px; line-height: 1.82; color: var(--text);
    padding: 12px 14px; border-radius: 10px;
    background: rgba(255,255,255,0.03); border: 1px solid var(--line);
    white-space: pre-wrap;
  }}
  .drawer-ast {{
    display: flex; gap: 10px; align-items: flex-start; padding: 9px 10px;
    border-radius: 9px; background: rgba(255,255,255,0.025); border: 1px solid var(--line);
  }}
  .drawer-ast.clickable {{ cursor: pointer; }}
  .drawer-ast.clickable:hover {{ border-color: var(--line-2); }}
  .drawer-ast img {{ width: 64px; height: 52px; object-fit: contain; background: #ececeb; border-radius: 5px; flex-shrink: 0; }}

  .modal-bg {{
    display: none; position: fixed; inset: 0; z-index: 95;
    background: rgba(6, 7, 7, 0.88);
    align-items: center; justify-content: center; padding: 20px;
  }}
  .modal-bg.open {{ display: flex; }}
  .modal-box {{
    width: 100%; max-width: 1120px; background: #141515;
    border: 1px solid var(--line-2); border-radius: 14px; overflow: hidden;
  }}
  .modal-box img {{ width: 100%; max-height: 620px; display: block; object-fit: contain; background: #090a0a; }}
  .modal-info {{ padding: 14px 18px; display: flex; flex-direction: column; gap: 6px; border-top: 1px solid var(--line); }}
  .modal-top {{ display: flex; justify-content: space-between; align-items: center; }}

  /* v8.3.0 Frontal-AI Style Vertical-Column Motion-Continuity Matrix (ZERO vh units!) */
  .board-mode-bar {{
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    margin-bottom: 12px; flex-wrap: wrap;
  }}
  .mode-switch {{
    display: inline-flex; gap: 4px; padding: 3px; border-radius: 999px;
    background: rgba(255,255,255,0.04); border: 1px solid var(--line);
  }}
  .mode-switch button {{
    border: 0; background: transparent; color: var(--text-2); cursor: pointer;
    padding: 5px 13px; border-radius: 999px; font-size: 12px; font-weight: 600;
    transition: background .15s, color .15s;
  }}
  .mode-switch button.active {{
    background: var(--accent); color: #fff;
  }}
  .matrix-hint {{ font-size: 12px; color: var(--text-2); }}
  .matrix-scroll {{
    display: flex; align-items: flex-start; gap: 14px;
    overflow-x: auto; padding-bottom: 16px;
    scrollbar-width: thin; scrollbar-color: rgba(255,255,255,0.22) transparent;
  }}
  .matrix-tokens-col {{
    flex: 0 0 248px; width: 248px; display: flex; flex-direction: column; gap: 10px;
    padding: 12px; border-radius: 14px;
    background: rgba(22, 24, 28, 0.88); border: 1px solid var(--line-2);
  }}
  .mx-col-pill {{
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
    padding: 8px 11px; border-radius: 10px;
    background: rgba(255,255,255,0.06); border: 1px solid var(--line-2);
    font-size: 13px; font-weight: 700; color: var(--text);
  }}
  .mx-token-block {{
    padding: 10px; border-radius: 10px; background: rgba(255,255,255,0.025);
    border: 1px solid var(--line); display: flex; flex-direction: column; gap: 7px;
  }}
  .mx-token-k {{
    font-family: var(--font-mono); font-size: 10px; letter-spacing: .08em;
    text-transform: uppercase; color: var(--muted);
  }}
  .mx-swatch-grid {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 5px; }}
  .mx-swatch-chip {{
    height: 24px; border-radius: 5px; border: 1px solid rgba(255,255,255,0.16);
  }}
  .mx-surface-row {{ display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }}
  .mx-surface-box {{
    padding: 7px 8px; border-radius: 7px; font-size: 11px; font-weight: 600;
    border: 1px solid rgba(255,255,255,0.12); text-align: center;
  }}
  .mx-mini-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }}
  .mx-mini-thumb {{
    border-radius: 7px; overflow: hidden; border: 1px solid var(--line);
    background: #ececeb; cursor: pointer;
  }}
  .mx-mini-thumb img {{ width: 100%; height: 68px; object-fit: contain; display: block; }}
  .mx-mini-thumb span {{
    display: block; padding: 3px 5px; font-size: 10px; color: #ddd;
    background: #141518; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  }}

  .matrix-col {{
    flex: 0 0 292px; width: 292px; display: flex; flex-direction: column; gap: 0;
    padding: 10px; border-radius: 14px;
    background: rgba(20, 22, 26, 0.78); border: 1px solid var(--line);
    transition: border-color .18s, box-shadow .18s;
  }}
  .matrix-col.is-hook {{ border-color: rgba(0, 56, 255, 0.55); }}
  .matrix-col.is-playing {{
    border-color: var(--accent);
    box-shadow: 0 0 0 1px var(--accent), 0 12px 32px rgba(0,0,0,0.45);
  }}
  .matrix-col.hidden-by-filter {{ display: none !important; }}
  .mx-head {{
    display: flex; flex-direction: column; gap: 6px; padding-bottom: 9px;
    border-bottom: 1px solid var(--line); margin-bottom: 9px;
  }}
  .mx-head-top {{
    display: flex; align-items: center; justify-content: space-between; gap: 6px;
  }}
  .mx-head-title {{
    font-size: 13px; font-weight: 700; color: var(--text);
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  }}
  .mx-head-meta {{
    display: flex; align-items: center; justify-content: space-between; gap: 6px;
    font-family: var(--font-mono); font-size: 10.5px; color: var(--text-2);
  }}
  .mx-script-snip {{
    font-size: 11px; line-height: 1.45; color: var(--text-2);
    display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
  }}
  .mx-actions {{ display: flex; gap: 5px; margin-top: 2px; }}
  .mx-btn {{
    font-size: 10.5px; padding: 3px 8px; border-radius: 6px; cursor: pointer;
    border: 1px solid var(--line-2); background: rgba(255,255,255,0.04); color: var(--text);
  }}
  .mx-btn:hover {{ background: rgba(255,255,255,0.10); }}

  .mx-frame-card {{
    border-radius: 10px; overflow: hidden; cursor: pointer;
    background: #101216; border: 1px solid var(--line);
    transition: border-color .16s, transform .16s;
  }}
  .mx-frame-card:hover {{ border-color: var(--line-2); transform: translateY(-1px); }}
  .mx-frame-card.is-active-frame {{
    border-color: var(--accent);
    box-shadow: 0 0 0 1px var(--accent);
  }}
  .mx-media {{
    position: relative; aspect-ratio: 16 / 9; background: #0a0b0e; overflow: hidden;
  }}
  .mx-media img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .mx-schematic {{
    width: 100%; height: 100%; padding: 10px; display: flex; flex-direction: column;
    justify-content: center; align-items: center; text-align: center; gap: 5px;
    background: radial-gradient(circle at 50% 45%, rgba(255,255,255,0.06), rgba(8,9,12,0.95));
  }}
  .mx-schematic b {{ font-size: 12px; color: var(--text); line-height: 1.35; }}
  .mx-schematic span {{ font-size: 10px; color: var(--text-2); line-height: 1.35; }}
  .mx-frame-cap {{
    padding: 7px 9px; display: flex; flex-direction: column; gap: 3px;
  }}
  .mx-frame-clause {{
    font-size: 11.5px; font-weight: 600; color: var(--text); line-height: 1.38;
  }}
  .mx-frame-sub {{
    font-size: 10.5px; color: var(--text-2); line-height: 1.38;
  }}

  /* Inter-frame vertical motion continuity connector (Frame i -> Frame i+1) */
  .mx-connector {{
    position: relative; margin: 0 8px; padding: 6px 9px 6px 18px;
    border-left: 2px solid var(--accent);
    display: flex; flex-direction: column; gap: 2px;
  }}
  .mx-connector::before {{
    content: "↓"; position: absolute; left: -8px; top: 50%; transform: translateY(-50%);
    width: 14px; height: 14px; border-radius: 999px;
    background: var(--accent); color: #fff; font-size: 9px; font-weight: 800;
    display: flex; align-items: center; justify-content: center; line-height: 1;
  }}
  .mx-conn-cam {{
    font-size: 10.5px; font-weight: 600; color: var(--ice); line-height: 1.35;
  }}
  .mx-conn-morph {{
    font-size: 10px; color: var(--text-2); line-height: 1.32;
  }}
  .mx-conn-ip {{
    font-size: 10px; color: var(--gold); line-height: 1.32;
  }}

  /* Cross-scene bridge footer card connecting Column N -> Column N+1 */
  .mx-bridge-out {{
    margin-top: 9px; padding: 8px 10px; border-radius: 9px;
    background: rgba(0, 56, 255, 0.10); border: 1px dashed rgba(172, 214, 232, 0.35);
    display: flex; flex-direction: column; gap: 3px;
  }}
  .mx-bridge-tag {{
    font-family: var(--font-mono); font-size: 10px; font-weight: 700; color: var(--ice);
    letter-spacing: .04em;
  }}
  .mx-bridge-desc {{ font-size: 10.5px; color: var(--text); line-height: 1.4; }}
  .board-list-wrap {{ display: none; flex-direction: column; gap: 14px; }}
  .board-list-wrap.active {{ display: flex; }}
  .board-matrix-wrap {{ display: none; }}
  .board-matrix-wrap.active {{ display: block; }}
  .phone-mode .matrix-scroll {{ flex-direction: column; overflow-x: visible; }}
  .phone-mode .matrix-tokens-col, .phone-mode .matrix-col {{ flex: 1 1 auto; width: 100%; }}
</style>
</head>
<body>
<header class="topbar">
  <div class="brand">
    <div class="brand-mark">V8</div>
    <div class="brand-text">
      <div class="brand-title">{safe_title}</div>
      <div class="brand-sub"><b>{step_label}</b> · {len(scenes_out)} 幕 · {total_kf} 分镜节拍</div>
    </div>
  </div>
  <nav class="nav-pills" role="tablist">
    <button class="active" data-view="board" onclick="switchView('board', this)">故事板 <em>BOARD</em></button>
    <button data-view="assets" onclick="switchView('assets', this)">资产库 <em>ASSETS</em></button>
    <button data-view="craft" onclick="switchView('craft', this)">工艺规范 <em>CRAFT</em></button>
  </nav>
  <div class="top-right">
    <button class="pill-btn" id="btnPhone" onclick="togglePhone()">390px 手机实看</button>
  </div>
</header>

<main class="shell" id="sbWrap">
  <section class="glass overview-bar">
    <div class="overview-top">
      <div class="meta-line">
        <span class="swatch-row">色板 {swatch_html}</span>
        <span class="meta-sep"></span>
        <span class="stat-pair"><i class="dot dot-ready"></i>已就绪 {asset_counts["ready"]}</span>
        <span class="stat-pair"><i class="dot dot-to_generate"></i>待生成 {asset_counts["to_generate"]}</span>
        <span class="stat-pair"><i class="dot dot-to_fetch"></i>待抓取 {asset_counts["to_fetch"]}</span>
        <span class="stat-pair"><i class="dot dot-user_drop"></i>待投放 {asset_counts["user_drop"]}</span>
      </div>
      <div class="filter-group">
        <button class="f-chip active" data-filter="all" onclick="setFilter('all', this)">全部</button>
        <button class="f-chip" data-filter="3d" onclick="setFilter('3d', this)">3D</button>
        <button class="f-chip" data-filter="2d_paper" onclick="setFilter('2d_paper', this)">浅色 2D</button>
        <button class="f-chip" data-filter="2d_noir" onclick="setFilter('2d_noir', this)">深色 2D</button>
        <button class="f-chip" data-filter="video_real" onclick="setFilter('video_real', this)">实拍</button>
        <button class="f-chip" data-filter="video_ai" onclick="setFilter('video_ai', this)">AI 视频</button>
      </div>
    </div>
    <div class="timeline-ribbon" id="timelineRibbon"></div>
  </section>

  <!-- Playable VO Animatic Dock (shown automatically when vo_audio is provided!) -->
  <section class="glass animatic-dock" id="voAnimaticDock">
    <audio id="voAudio" preload="metadata"></audio>
    <div class="vo-controls">
      <button class="vo-play-btn" id="voPlayBtn" onclick="toggleVoPlay()">▶ 播放配音预演</button>
      <span class="vo-time" id="voTimeReadout">00:00.0 / 00:00.0</span>
      <input type="range" class="vo-seek" id="voSeek" min="0" max="100" step="0.02" value="0" />
      <span class="vo-badge" id="voActiveBadge">SCENE 01</span>
      <button class="pill-btn" id="voRateBtn" onclick="cycleVoRate()">1.0x</button>
    </div>
    <div class="animatic-body" id="voAnimaticBody">
      <div class="animatic-stage" id="voStageFrame" style="display:none;">
        <img id="voStageImg" class="animatic-stage-img" src="" alt="Animatic Beat Preview" />
        <div class="plate-empty" id="voStageEmpty">等待本幕定妆关键帧图像</div>
        <span class="kf-shot-tag" id="voStageShotTag"></span>
        <span class="kf-t-tag" id="voStageMotionTag"></span>
        <div class="animatic-stage-sub" id="voStageSub"></div>
      </div>
      <div class="animatic-cue-card" id="voCuePanel">
        <div class="eyebrow" id="voCueEyebrow">LIVE VO SYNC · 实时口播节拍同步</div>
        <div class="vo-sub-strip" id="voSubStrip"></div>
        <div class="cue-grid" id="voCueGrid"></div>
      </div>
    </div>
  </section>

  <section class="view-panel active" id="view-board">
    <div class="board-mode-bar">
      <div class="mode-switch" role="tablist">
        <button class="active" id="btnModeMatrix" onclick="setBoardLayout('matrix', this)">竖列连续矩阵 <em>MATRIX</em></button>
        <button id="btnModeList" onclick="setBoardLayout('list', this)">分幕详情列表 <em>LIST</em></button>
      </div>
      <div class="matrix-hint">横向每一列 = 1 幕，列内自上而下展示 <b>帧→帧运动演变 + 缓动曲线 + IP 联动</b>，列底标注 <b>跨幕衔接桥</b></div>
    </div>
    <div class="board-matrix-wrap active" id="boardMatrixWrap"></div>
    <div class="board-list-wrap" id="boardListWrap"></div>
  </section>
  <section class="view-panel" id="view-assets"></section>
  <section class="view-panel" id="view-craft"></section>
</main>

<div class="drawer-backdrop" id="drawerBg" onclick="closeDrawer()"></div>
<aside class="glass inspector-drawer" id="inspectorDrawer">
  <div class="drawer-head">
    <div>
      <div class="eyebrow" id="drEyebrow">SCENE DETAIL</div>
      <div class="sc-title" id="drTitle"></div>
    </div>
    <button class="pill-btn" onclick="closeDrawer()">关闭 ✕</button>
  </div>
  <div class="drawer-body" id="drBody"></div>
</aside>

<div class="modal-bg" id="modalBg" onclick="if(event.target===this) closeModal()">
  <div class="modal-box">
    <img id="mImg" src="" alt="" />
    <div class="modal-info">
      <div class="modal-top">
        <span class="eyebrow" id="mMeta"></span>
        <button class="pill-btn" onclick="closeModal()">关闭 ✕</button>
      </div>
      <div class="sc-title" id="mClause"></div>
      <div class="kf-motion" id="mMotion"></div>
      <div class="sc-time" id="mDetail"></div>
    </div>
  </div>
</div>

<script>
const BOARD_STAGE = {_safe_json(stage)};
const SWATCHES = {_safe_json(swatches)};
const ACCENT_HEX = {_safe_json(accent_hex)};
const BADGES = {_safe_json(badges)};
const STANDARDS = {_safe_json(standards)};
const CUSTOM_IP = {_safe_json(custom_ip_out)};
const PROPS_2D = {_safe_json(props_out)};
const SCENES = {_safe_json(scenes_out)};
const VO_AUDIO_URL = {_safe_json(vo_audio_uri)};
const WORD_TIMELINE = {_safe_json(word_timeline)};

function esc(v) {{
  return String(v ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}}

function fmtTime(sec) {{
  const s = Math.max(0, Number(sec || 0));
  const m = Math.floor(s / 60);
  const rem = (s - m * 60).toFixed(1).padStart(4, '0');
  return String(m).padStart(2, '0') + ':' + rem;
}}

const TYPE_META = {{
  '2d_paper':    {{ short: '2D 纸白',   label: '2.5D 浅色纸白 · 一镜到底', dot: 'dot-ready' }},
  '2d_noir':     {{ short: '2D 暗黑',   label: '2.5D 深色暗黑 · 一镜到底', dot: 'dot-ice' }},
  '3d_plan':     {{ short: '3D 规划',   label: '3D 微体素建模规划卡',     dot: 'dot-to_generate' }},
  '3d_rendered': {{ short: '3D 实景',   label: '3D 微体素实景',           dot: 'dot-to_generate' }},
  'video_real':  {{ short: '官方实拍',  label: '真实视频 (yt-dlp / 本地)', dot: 'dot-to_fetch' }},
  'video_ai':    {{ short: 'AI 视频',   label: 'Flow AI (Omni 1.2 Flash)', dot: 'dot-user_drop' }},
}};

const STATUS_META = {{
  ready:       {{ label: '已就绪', dot: 'dot-ready' }},
  to_generate: {{ label: '待生成', dot: 'dot-to_generate' }},
  to_fetch:    {{ label: '待抓取', dot: 'dot-to_fetch' }},
  user_drop:   {{ label: '待投放', dot: 'dot-user_drop' }},
}};

// 1. Render Proportional Timeline Ribbon
const ribbon = document.getElementById('timelineRibbon');
const totalDur = SCENES.reduce((acc, s) => Math.max(acc, s.t1_s || 0), 0)
  || SCENES.reduce((acc, s) => acc + Math.max(2, s.duration_s || 8), 0)
  || 1;

SCENES.forEach((sc, si) => {{
  const tm = TYPE_META[sc.scene_type] || TYPE_META['2d_noir'];
  const seg = document.createElement('div');
  seg.id = `tl_seg_${{si}}`;
  seg.className = `tl-seg${{sc.is_hook ? ' is-hook' : ''}}`;
  seg.style.flex = String(Math.max(2, sc.duration_s || 8));
  seg.title = `${{sc.id}} · ${{sc.title}} (${{sc.time}})`;
  seg.innerHTML = `<span class="tl-idx">${{String(sc.idx).padStart(2, '0')}}${{sc.is_hook ? ' · HOOK' : ''}}</span><span class="tl-kind">${{esc(tm.short)}}</span>`;
  seg.onclick = () => {{
    switchView('board', document.querySelector('.nav-pills button[data-view="board"]'));
    const matActive = document.getElementById('boardMatrixWrap').classList.contains('active');
    const targetEl = document.getElementById(matActive ? `matrix_col_${{si}}` : `scene_card_${{si}}`);
    if (targetEl) targetEl.scrollIntoView({{ behavior: 'smooth', inline: 'center', block: 'nearest' }});
    if (VO_AUDIO_URL) seekToScene(si);
    openDrawer(si);
  }};
  ribbon.appendChild(seg);
}});

// 2A. Render Frontal-AI Style Vertical-Column Motion-Continuity Matrix (DEFAULT!)
const matrixRoot = document.getElementById('boardMatrixWrap');
const matrixScroll = document.createElement('div');
matrixScroll.className = 'matrix-scroll';

// Leftmost Pinned Column: UI Elements & Tokens (Swatches, Surfaces, Typography, Custom IP, 2D Props)
const tokCol = document.createElement('aside');
tokCol.className = 'matrix-tokens-col';
const ipMiniHtml = (CUSTOM_IP && CUSTOM_IP.poses && CUSTOM_IP.poses.length)
  ? CUSTOM_IP.poses.slice(0, 4).map((p, idx) => `
      <div class="mx-mini-thumb" onclick="openIpModal(${{idx}})" title="${{esc(p.name)}}">
        ${{p.img ? `<img src="${{p.img}}" alt="${{esc(p.name)}}" />` : '<div style="height:68px;display:flex;align-items:center;justify-content:center;font-size:10px;color:#555;">待生成</div>'}}
        <span>${{esc(p.name)}}</span>
      </div>
    `).join('')
  : '<div class="sc-time">默认白毛宿主 (11 基础态)</div>';
const propMiniHtml = (PROPS_2D && PROPS_2D.length)
  ? PROPS_2D.slice(0, 4).map((p, idx) => `
      <div class="mx-mini-thumb" onclick="openPropModal(${{idx}})" title="${{esc(p.name)}}">
        ${{p.img ? `<img src="${{p.img}}" alt="${{esc(p.name)}}" />` : '<div style="height:68px;display:flex;align-items:center;justify-content:center;font-size:10px;color:#555;">待生成</div>'}}
        <span>${{esc(p.name)}}</span>
      </div>
    `).join('')
  : '<div class="sc-time">按幕内道具生成</div>';
const qaLipHtml = (CUSTOM_IP && CUSTOM_IP.qa_lipsync_img)
  ? `<div class="mx-mini-thumb" style="margin-top:4px;" onclick="openRawModal('4-STATE LIP-SYNC QA', '双目定位 + 透明嘴型 4 态校准复核', 'DETECT / closed / small / open / wide_o', CUSTOM_IP.qa_lipsync_img)">
       <img src="${{CUSTOM_IP.qa_lipsync_img}}" style="height:76px;object-fit:cover;" alt="Lip-Sync QA" />
       <span>4 态嘴型校准 QA（点击放大）</span>
     </div>`
  : '';
tokCol.innerHTML = `
  <div class="mx-col-pill"><span>UI Elements &amp; Tokens</span><span class="mx-token-k">SYS</span></div>
  <div class="mx-token-block">
    <div class="mx-token-k">PALETTE · 75/15/10 色彩系统</div>
    <div class="mx-swatch-grid">
      ${{(SWATCHES || []).map(c => `<div class="mx-swatch-chip" style="background:${{esc(c)}}" title="${{esc(c)}}"></div>`).join('')}}
    </div>
    <div class="mx-surface-row">
      <div class="mx-surface-box" style="background:#ECECEB;color:#0C0D10;">纸白 PAPER</div>
      <div class="mx-surface-box" style="background:#08090C;color:#FFFFFF;">暗黑 NOIR</div>
      <div class="mx-surface-box" style="background:#181C24;color:#D4D8DF;">3D 微体素</div>
      <div class="mx-surface-box" style="background:${{esc(ACCENT_HEX)}};color:#FFFFFF;">主强调色</div>
    </div>
  </div>
  <div class="mx-token-block">
    <div class="mx-token-k">CAMERA CURVES · 丝滑缓动基准</div>
    <div class="mx-frame-sub">默认 <b style="color:var(--ice)">cinema_glide</b> (v_peak ≤ 2.4x)<br/>先慢后快 <b style="color:var(--ice)">ease_slow_to_fast</b><br/>先快后慢 <b style="color:var(--ice)">ease_fast_to_slow</b><br/>零 5.8x 硬甩 · 零静止 PPT</div>
  </div>
  <div class="mx-token-block">
    <div class="mx-token-k">CUSTOM IP · 宿主与嘴型校准</div>
    <div class="mx-mini-grid">${{ipMiniHtml}}</div>
    ${{qaLipHtml}}
  </div>
  <div class="mx-token-block">
    <div class="mx-token-k">2D PROPS · 实体视觉道具 (${{(PROPS_2D || []).length}})</div>
    <div class="mx-mini-grid">${{propMiniHtml}}</div>
  </div>
`;
matrixScroll.appendChild(tokCol);

// Right Vertical Scene Columns (1 Column = 1 Scene, Top-to-Bottom Sequential Beats + Connectors!)
SCENES.forEach((sc, si) => {{
  const tm = TYPE_META[sc.scene_type] || TYPE_META['2d_noir'];
  const col = document.createElement('section');
  col.id = `matrix_col_${{si}}`;
  col.className = `matrix-col${{sc.is_hook ? ' is-hook' : ''}}`;
  col.dataset.sceneType = sc.scene_type;

  const isAi = sc.scene_type === 'video_ai';
  let framesList = sc.frames && sc.frames.length ? sc.frames.slice() : [];
  // For AI scenes with Start+End frames and no explicit frame list, synthesize 2 sequential cards!
  if (isAi && sc.video_plan && (!framesList.length || (framesList.length === 1 && sc.video_plan.end_frame_img_uri))) {{
    const v = sc.video_plan;
    framesList = [
      {{
        id: 'START · 爆发前',
        t: fmtTime(sc.t0_s),
        t_s: sc.t0_s,
        img: v.ref_frame_img_uri || '',
        shot_size: 'START FRAME',
        clause: sc.title || '首帧蓄势态（高潮前）',
        visual_enactment: sc.visual_enactment || '首帧建立冲突张力，不剧透最终结果',
        camera_intent: v.flow_prompt ? v.flow_prompt.slice(0, 90) : (sc.camera_intent || '单向推进运镜'),
        motion_to_next: 'Flow Frames-to-Video 首尾帧连续演化 + 单一推进动态运镜',
        element_morph: '爆发前蓄势状态 → 触发核心动作 → 高潮结果态',
        ip_interaction: sc.ip_interaction || '',
        _isAiPair: 'start',
      }},
      {{
        id: 'END · 爆发后',
        t: fmtTime(sc.t1_s),
        t_s: sc.t1_s,
        img: v.end_frame_img_uri || '',
        shot_size: 'END FRAME',
        clause: '尾帧高潮态（动作完成）',
        visual_enactment: '动作爆发完成，构图自然衔接到下一幕入口',
        camera_intent: sc.bridge_to_next || sc.transition_out || '',
        motion_to_next: '',
        element_morph: '',
        ip_interaction: '',
        _isAiPair: 'end',
      }},
    ];
  }}

  let stackHtml = '';
  if (sc.missing_3d_preview_warning) {{
    stackHtml += `<div class="warn-banner" style="margin-bottom:8px;font-size:10.5px;">${{esc(sc.missing_3d_preview_warning)}}</div>`;
  }}
  if (isAi && sc.video_plan && sc.video_plan.static_cam_warning) {{
    stackHtml += `<div class="warn-banner" style="margin-bottom:8px;font-size:10.5px;">${{esc(sc.video_plan.static_cam_warning)}}</div>`;
  }}

  framesList.forEach((fr, fi) => {{
    const clickJs = fr._isAiPair
      ? `openRefPlateModal(${{si}}, '${{fr._isAiPair}}')`
      : `openModal(${{si}}, ${{fi}})`;
    const mediaInner = fr.img
      ? `<img src="${{fr.img}}" alt="${{esc(fr.id)}}" />`
      : `<div class="mx-schematic"><b>${{esc(fr.clause || fr.id)}}</b><span>${{esc(fr.visual_enactment || sc.visual_enactment || 'Step 2 将渲染 16:9 实景帧')}}</span></div>`;
    stackHtml += `
      <div class="mx-frame-card" id="mx_frame_${{si}}_${{fi}}" onclick="${{clickJs}}">
        <div class="mx-media">
          ${{mediaInner}}
          ${{fr.shot_size ? `<span class="kf-shot-tag">${{esc(fr.shot_size)}}</span>` : ''}}
          <span class="kf-t-tag">${{esc(fr.t)}}</span>
        </div>
        <div class="mx-frame-cap">
          <div class="mx-frame-clause">${{esc(fr.clause || fr.id)}}</div>
          ${{fr.visual_enactment ? `<div class="mx-frame-sub">${{esc(fr.visual_enactment)}}</div>` : ''}}
        </div>
      </div>
    `;
    // Inter-frame continuity arrow & curve annotation between Frame fi -> Frame fi+1
    if (fi < framesList.length - 1) {{
      const nextFr = framesList[fi + 1];
      const camMove = fr.motion_to_next || nextFr.camera_intent || fr.camera_intent || nextFr.motion || fr.motion || 'cinema_glide 连续运镜衔接';
      const curveTag = fr.ease_curve || nextFr.ease_curve ? ` [${{fr.ease_curve || nextFr.ease_curve}}]` : '';
      const morphText = fr.element_morph || nextFr.visual_enactment || '';
      const ipText = fr.ip_interaction || nextFr.ip_interaction || '';
      stackHtml += `
        <div class="mx-connector">
          <div class="mx-conn-cam">${{esc(camMove)}}${{esc(curveTag)}}</div>
          ${{morphText ? `<div class="mx-conn-morph">演变：${{esc(morphText)}}</div>` : ''}}
          ${{ipText ? `<div class="mx-conn-ip">IP：${{esc(ipText)}}</div>` : ''}}
        </div>
      `;
    }}
  }});

  const nextSc = SCENES[si + 1] || null;
  const bridgeTitle = nextSc ? `↪ 跨幕衔接 → ${{String(nextSc.idx).padStart(2, '0')}} ${{nextSc.title}}` : '■ 全片收束定格';
  const bridgeBody = sc.bridge_to_next || sc.transition_bridge || sc.transition_out || '丝滑电影转场桥';

  col.innerHTML = `
    <div class="mx-head">
      <div class="mx-head-top">
        <div class="mx-head-title"><i class="dot ${{sc.is_hook ? 'dot-accent' : tm.dot}}" style="margin-right:6px;"></i>${{String(sc.idx).padStart(2, '0')}} — ${{esc(sc.title)}}</div>
      </div>
      <div class="mx-head-meta">
        <span>${{esc(tm.short)}}${{sc.is_hook ? ' · HOOK' : ''}}</span>
        <span>${{esc(sc.time)}}</span>
      </div>
      ${{sc.script_text ? `<div class="mx-script-snip">${{esc(sc.script_text)}}</div>` : ''}}
      <div class="mx-actions">
        ${{VO_AUDIO_URL ? `<button class="mx-btn" onclick="seekToScene(${{si}})">▶ 试听本幕</button>` : ''}}
        <button class="mx-btn" onclick="openDrawer(${{si}})">完整文案与参数 →</button>
      </div>
    </div>
    ${{stackHtml}}
    <div class="mx-bridge-out">
      <div class="mx-bridge-tag">${{esc(bridgeTitle)}}</div>
      <div class="mx-bridge-desc">${{esc(bridgeBody)}}</div>
    </div>
  `;
  matrixScroll.appendChild(col);
}});
matrixRoot.appendChild(matrixScroll);

// 2B. Render Classic Scene-Row Detail List (toggleable via `LIST` button!)
const boardRoot = document.getElementById('boardListWrap');
SCENES.forEach((sc, si) => {{
  const tm = TYPE_META[sc.scene_type] || TYPE_META['2d_noir'];
  const card = document.createElement('article');
  card.id = `scene_card_${{si}}`;
  card.className = `glass scene-card${{sc.is_hook ? ' is-hook' : ''}}`;
  card.dataset.sceneType = sc.scene_type;

  const is3d = sc.scene_type === '3d_plan' || sc.scene_type === '3d_rendered';
  const isAi = sc.scene_type === 'video_ai';
  const hookSuffix = sc.is_hook ? (is3d ? ' · HOOK 0-10s 3D 高张力' : ' · HOOK 0-10s') : '';

  let mainVisualHtml = '';
  if (sc.missing_3d_preview_warning) {{
    mainVisualHtml += `<div class="warn-banner" style="margin-bottom:12px;">${{esc(sc.missing_3d_preview_warning)}}</div>`;
  }}
  if (isAi && sc.video_plan) {{
    const v = sc.video_plan;
    const pid = `prompt_${{si}}`;
    const pairGrid = v.end_frame_img_uri
      ? `
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">
          <div class="plate-frame${{v.ref_frame_img_uri ? ' clickable' : ''}}" ${{v.ref_frame_img_uri ? `onclick="openRefPlateModal(${{si}}, 'start')"` : ''}}>
            <div class="plate-canvas">
              ${{v.ref_frame_img_uri
                ? `<img src="${{v.ref_frame_img_uri}}" alt="AI Start Frame" /><span class="kf-shot-tag">首帧 START · 爆发前</span>`
                : `<div class="plate-empty">待生成首帧 (爆发前)<br/>${{esc(v.ref_frame_path_display || 'assets/video_ai/ref_frames/ai_01_start.png')}}</div>`
              }}
            </div>
          </div>
          <div class="plate-frame clickable" onclick="openRefPlateModal(${{si}}, 'end')">
            <div class="plate-canvas">
              <img src="${{v.end_frame_img_uri}}" alt="AI End Frame" />
              <span class="kf-shot-tag">尾帧 END · 爆发后</span>
            </div>
          </div>
        </div>
        <div class="plate-foot" style="margin-top:6px;">
          <div class="plate-foot-title">${{esc(v.style_lock || '手绘暗墨赛璐璐 · 首尾帧演变')}}</div>
          <code>${{esc(v.target_path || 'assets/video_ai/ai_01.mp4')}}</code>
        </div>
      `
      : `
        <div class="plate-frame${{v.ref_frame_img_uri ? ' clickable' : ''}}" ${{v.ref_frame_img_uri ? `onclick="openRefPlateModal(${{si}}, 'start')"` : ''}}>
          <div class="plate-canvas">
            ${{v.ref_frame_img_uri
              ? `<img src="${{v.ref_frame_img_uri}}" alt="AI Start Frame Ref Plate" /><span class="kf-shot-tag">首帧 START</span>`
              : `<div class="plate-empty">待 Gate 2 成对生成 16:9 手绘赛璐璐首帧(爆发前)+尾帧(爆发后)<br/>${{esc(v.ref_frame_path_display || 'assets/video_ai/ref_frames/ai_01_start.png')}}</div>`
            }}
          </div>
          <div class="plate-foot">
            <div class="plate-foot-title">${{esc(v.style_lock || '手绘暗墨赛璐璐 · 首尾帧动态运镜')}}</div>
            <code>${{esc(v.target_path || 'assets/video_ai/ai_01.mp4')}}</code>
          </div>
        </div>
      `;
    mainVisualHtml += `
      <div class="media-split">
        <div>${{pairGrid}}</div>
        <div class="prompt-panel">
          <div class="prompt-head">
            <span class="prompt-label">Flow · Frames-to-Video 首尾帧动态提示词</span>
            <button class="copy-btn" onclick="copyPrompt('${{pid}}', this)">复制提示词</button>
          </div>
          ${{v.static_cam_warning ? `<div class="warn-banner">${{esc(v.static_cam_warning)}}</div>` : ''}}
          <div class="prompt-body" id="${{pid}}">${{esc(v.flow_prompt || '')}}</div>
        </div>
      </div>
    `;
  }} else if (sc.plan_3d && !sc.frames.some(f => Boolean(f.img))) {{
    const p = sc.plan_3d;
    mainVisualHtml += `
      <div class="plan-grid">
        <div class="plan-cell"><span class="plan-k">3D 空间世界</span><span class="plan-v">${{esc(p.world || '')}}</span></div>
        <div class="plan-cell"><span class="plan-k">核心物理道具</span><span class="plan-v">${{esc(p.props || '')}}</span></div>
        <div class="plan-cell"><span class="plan-k">动态运镜轨迹</span><span class="plan-v">${{esc(p.camera || '')}}</span></div>
      </div>
    `;
  }}

  const refUri = (sc.video_plan && sc.video_plan.ref_frame_img_uri) || '';
  const hasDistinctFrameImg = sc.frames.some(f => Boolean(f.img) && (!isAi || f.img !== refUri));
  if (sc.frames.length) {{
    const compact = !hasDistinctFrameImg;
    mainVisualHtml += `
      <div class="kf-grid${{compact ? ' compact' : ''}}">
        ${{sc.frames.map((f, fi) => {{
          const fNarr = [
            f.visual_enactment ? `<b>演</b>${{esc(f.visual_enactment)}}` : '',
            f.camera_intent ? `<b>镜</b>${{esc(f.camera_intent)}}` : '',
            f.transition_bridge ? `<b>桥</b>${{esc(f.transition_bridge)}}` : '',
            f.ip_interaction ? `<b>IP</b>${{esc(f.ip_interaction)}}` : '',
          ].filter(Boolean).join(' · ');
          return `
          <div class="kf-tile" onclick="openModal(${{si}}, ${{fi}})">
            ${{!compact ? `
              <div class="kf-media">
                ${{f.img ? `<img src="${{f.img}}" alt="${{esc(f.id)}}" />` : `<div class="plate-empty">${{esc(f.id)}}</div>`}}
                ${{f.shot_size ? `<span class="kf-shot-tag">${{esc(f.shot_size)}}</span>` : ''}}
                <span class="kf-t-tag">${{esc(f.t)}}</span>
              </div>
            ` : ''}}
            <div class="kf-meta">
              ${{compact ? `<div class="kf-top-inline"><b>${{esc(f.shot_size || f.id)}}</b><span>${{esc(f.t)}}</span></div>` : ''}}
              <div class="kf-clause">${{esc(f.clause)}}</div>
              ${{f.motion ? `<div class="kf-motion">${{esc(f.motion)}}</div>` : ''}}
              ${{fNarr ? `<div class="kf-narr">${{fNarr}}</div>` : ''}}
            </div>
          </div>
          `;
        }}).join('')}}
      </div>
    `;
  }}

  const scNarrParts = [
    sc.visual_enactment ? `<span class="narr-item"><b>画面演出</b>${{esc(sc.visual_enactment)}}</span>` : '',
    sc.camera_intent ? `<span class="narr-item"><b>运镜意图</b>${{esc(sc.camera_intent)}}</span>` : '',
    sc.transition_bridge ? `<span class="narr-item"><b>转场桥</b>${{esc(sc.transition_bridge)}}</span>` : '',
    sc.ip_interaction ? `<span class="narr-item"><b>IP 交互</b>${{esc(sc.ip_interaction)}}</span>` : '',
  ].filter(Boolean);
  const scNarrHtml = scNarrParts.length ? `<div class="narrative-line">${{scNarrParts.join('')}}</div>` : '';

  const astChips = (sc.assets || []).map((a, ai) => {{
    const sm = STATUS_META[a.status] || STATUS_META.to_generate;
    return `
      <span class="ast-mini" onclick="${{a.img ? `openSceneAssetModal(${{si}}, ${{ai}})` : `openDrawer(${{si}})`}}" title="${{esc(a.path || a.note)}}">
        <i class="dot ${{sm.dot}}"></i>
        ${{a.img ? `<img src="${{a.img}}" alt="" />` : ''}}
        <span>${{esc(a.name || a.kind)}}</span>
      </span>
    `;
  }}).join('');

  card.innerHTML = `
    <div class="sc-head">
      <div class="sc-head-left">
        <span class="sc-num">${{String(sc.idx).padStart(2, '0')}}</span>
        <span class="sc-mode"><i class="dot ${{sc.is_hook ? 'dot-accent' : tm.dot}}"></i>${{esc(tm.short)}}${{hookSuffix}}</span>
        <h2 class="sc-title">${{esc(sc.title)}}</h2>
        <span class="sc-time">${{esc(sc.time)}}</span>
      </div>
      <div class="sc-head-right">
        <span class="sc-trans">${{esc(sc.transition_out)}}</span>
        ${{VO_AUDIO_URL ? `<button class="inspect-btn" onclick="seekToScene(${{si}})">▶ 试听</button>` : ''}}
        <button class="inspect-btn" onclick="openDrawer(${{si}})">文案与详情 →</button>
      </div>
    </div>
    ${{sc.script_text ? `<div class="sc-excerpt">${{esc(sc.script_text)}}</div>` : ''}}
    ${{scNarrHtml}}
    ${{mainVisualHtml}}
    <div class="sc-foot">
      <div class="sc-asset-chips">${{astChips || '<span>无额外外部素材</span>'}}</div>
      <span>${{esc(sc.camera_continuity || tm.label)}}</span>
    </div>
  `;
  boardRoot.appendChild(card);
}});

// 3. Render Dedicated Assets View
const assetsRoot = document.getElementById('view-assets');
let assetsHtml = '';
if (CUSTOM_IP) {{
  let tiles = (CUSTOM_IP.poses || []).map((p, idx) => `
    <div class="asset-tile" onclick="openIpModal(${{idx}})">
      ${{p.img ? `<img src="${{p.img}}" alt="${{esc(p.name)}}" />` : '<div class="plate-empty">待 Step 2 生成</div>'}}
      <div class="asset-tile-cap"><b>${{esc(p.name)}}</b><span>${{esc(p.mouth)}}</span></div>
    </div>
  `).join('');
  if (CUSTOM_IP.qa_lipsync_img) {{
    tiles += `
      <div class="asset-tile" onclick="openRawModal('4-STATE LIP-SYNC QA', '定制 IP 自动嘴型 4 态校准复核', 'closed / small / open / wide_o', CUSTOM_IP.qa_lipsync_img)">
        <img src="${{CUSTOM_IP.qa_lipsync_img}}" alt="lip-sync QA" />
        <div class="asset-tile-cap"><b>4 态嘴型校准复核</b><span>点击放大查对位</span></div>
      </div>
    `;
  }}
  assetsHtml += `
    <div class="glass section-block">
      <div class="eyebrow">CUSTOM IP · 本片专属定制角色与 4 态口型</div>
      <div class="sc-time">${{esc(CUSTOM_IP.summary || '')}}</div>
      <div class="asset-gallery">${{tiles}}</div>
    </div>
  `;
}}
if (PROPS_2D && PROPS_2D.length) {{
  assetsHtml += `
    <div class="glass section-block">
      <div class="eyebrow">2D VISUAL PROPS · 实体视觉道具库 (${{PROPS_2D.length}})</div>
      <div class="asset-gallery">${{PROPS_2D.map((p, idx) => `
        <div class="asset-tile" onclick="openPropModal(${{idx}})">
          ${{p.img ? `<img src="${{p.img}}" alt="${{esc(p.name)}}" />` : `<div class="plate-empty">${{esc(p.name)}}</div>`}}
          <div class="asset-tile-cap"><b>${{esc(p.name)}}</b><span>${{esc(p.layer)}} · ${{esc(p.role)}}</span></div>
        </div>
      `).join('')}}</div>
    </div>
  `;
}}
const allSceneAssets = [];
SCENES.forEach((sc, si) => {{
  (sc.assets || []).forEach((a, ai) => allSceneAssets.push({{ sc, si, a, ai }}));
}});
if (allSceneAssets.length) {{
  assetsHtml += `
    <div class="glass section-block">
      <div class="eyebrow">SCENE ASSET INVENTORY · 分幕素材状态总表 (${{allSceneAssets.length}})</div>
      <div class="std-grid">${{allSceneAssets.map(x => {{
        const sm = STATUS_META[x.a.status] || STATUS_META.to_generate;
        return `
          <div class="drawer-ast${{x.a.img ? ' clickable' : ''}}" ${{x.a.img ? `onclick="openSceneAssetModal(${{x.si}}, ${{x.ai}})"` : ''}}>
            ${{x.a.img ? `<img src="${{x.a.img}}" alt="" />` : ''}}
            <div class="plan-cell">
              <span class="stat-pair"><i class="dot ${{sm.dot}}"></i>${{esc(x.sc.id)}} · ${{sm.label}} · ${{esc(x.a.kind)}}</span>
              <span class="plan-v">${{esc(x.a.name)}}</span>
              ${{x.a.path ? `<code>${{esc(x.a.path)}}</code>` : ''}}
              ${{x.a.note ? `<span class="sc-time">${{esc(x.a.note)}}</span>` : ''}}
            </div>
          </div>
        `;
      }}).join('')}}</div>
    </div>
  `;
}}
assetsRoot.innerHTML = assetsHtml || '<div class="glass section-block"><div class="sc-time">暂无外部资产记录</div></div>';

// 4. Render Dedicated Craft View
const craftRoot = document.getElementById('view-craft');
craftRoot.innerHTML = `
  <div class="glass section-block">
    <div class="eyebrow">9-POINT PRO STANDARDS · 本片启用的视听与动效工业规范</div>
    <div class="std-grid">
      ${{(STANDARDS || []).map(s => typeof s === 'string'
        ? `<div class="std-card"><p>${{esc(s)}}</p></div>`
        : `<div class="std-card"><b>${{esc(s.category || '')}}</b><p>${{esc(s.detail || '')}}</p></div>`
      ).join('')}}
    </div>
  </div>
`;

// 5. Built-In Playable VO Animatic Dock
const voDock = document.getElementById('voAnimaticDock');
const voAudio = document.getElementById('voAudio');
const voSeek = document.getElementById('voSeek');
const voPlayBtn = document.getElementById('voPlayBtn');
const voTimeReadout = document.getElementById('voTimeReadout');
const voActiveBadge = document.getElementById('voActiveBadge');
const voRateBtn = document.getElementById('voRateBtn');
const voAnimaticBody = document.getElementById('voAnimaticBody');
const voStageFrame = document.getElementById('voStageFrame');
const voStageImg = document.getElementById('voStageImg');
const voStageEmpty = document.getElementById('voStageEmpty');
const voStageShotTag = document.getElementById('voStageShotTag');
const voStageMotionTag = document.getElementById('voStageMotionTag');
const voStageSub = document.getElementById('voStageSub');
const voSubStrip = document.getElementById('voSubStrip');
const voCueGrid = document.getElementById('voCueGrid');
const voRates = [1.0, 1.25, 0.85];
let voRateIdx = 0;
let voRafId = null;

function findActiveSceneAndBeat(t) {{
  let si = 0;
  for (let i = 0; i < SCENES.length; i++) {{
    if (t >= SCENES[i].t0_s - 0.02) si = i;
  }}
  const sc = SCENES[si] || null;
  let fi = -1;
  let fr = null;
  if (sc && sc.frames && sc.frames.length) {{
    fi = 0;
    for (let j = 0; j < sc.frames.length; j++) {{
      if (t >= sc.frames[j].t_s - 0.02) fi = j;
    }}
    fr = sc.frames[fi];
  }}
  return {{ si, sc, fi, fr }};
}}

function computePreviewMotionTransform(sc, fr, t) {{
  const intent = ((fr && (fr.camera_intent || fr.motion)) || (sc && (sc.camera_intent || sc.camera_continuity)) || '').toLowerCase();
  if (!sc) return 'scale(1)';
  if (/(locked|lock|稳态|锁停|静态|静止|定机)/i.test(intent) && !/(push|pull|pan|zoom|dive|crane|arc|推|拉|摇|移)/.test(intent)) {{
    return 'scale(1)';
  }}
  const b0 = fr ? fr.t_s : sc.t0_s;
  const nextFr = (sc.frames && fr) ? sc.frames[sc.frames.indexOf(fr) + 1] : null;
  const b1 = nextFr ? nextFr.t_s : sc.t1_s;
  const u = Math.max(0, Math.min(1, (t - b0) / Math.max(0.4, b1 - b0)));
  if (/(pull|wide|拉远|全景|后撤)/i.test(intent)) {{
    const scVal = (1.07 - 0.07 * u).toFixed(4);
    return `scale(${{scVal}})`;
  }}
  if (/(pan|whip|arc|横|扫|摇)/i.test(intent)) {{
    const tx = (-1.6 + 3.2 * u).toFixed(2);
    return `scale(1.06) translate3d(${{tx}}%, 0, 0)`;
  }}
  const scVal = (1.0 + 0.075 * u).toFixed(4);
  return `scale(${{scVal}})`;
}}

function renderWordWindow(t, sc) {{
  if (WORD_TIMELINE && WORD_TIMELINE.length) {{
    let activeIdx = 0;
    for (let i = 0; i < WORD_TIMELINE.length; i++) {{
      if (t >= WORD_TIMELINE[i].s) activeIdx = i;
    }}
    const w0 = Math.max(0, activeIdx - 8);
    const w1 = Math.min(WORD_TIMELINE.length, activeIdx + 12);
    const slice = WORD_TIMELINE.slice(w0, w1);
    return slice.map(item => {{
      const isAct = t >= item.s && t <= item.e + 0.08;
      const isSpoken = t > item.e + 0.08;
      return `<span class="vo-w${{isAct ? ' active' : (isSpoken ? ' spoken' : '')}}">${{esc(item.w)}}</span>`;
    }}).join(' ');
  }}
  return sc && sc.script_text ? esc(sc.script_text) : '<span class="sc-time">暂无逐词时间轴（可在 spec 中提供 word_timeline_json）</span>';
}}

function syncVoUi(tOverride) {{
  if (!VO_AUDIO_URL) return;
  const dur = (voAudio && isFinite(voAudio.duration) && voAudio.duration > 0) ? voAudio.duration : totalDur;
  const t = tOverride != null ? Number(tOverride) : Number((voAudio && voAudio.currentTime) || 0);
  voSeek.max = String(Math.max(1, dur));
  voSeek.value = String(Math.min(dur, Math.max(0, t)));
  voTimeReadout.textContent = `${{fmtTime(t)}} / ${{fmtTime(dur)}}`;

  const {{ si, sc, fi, fr }} = findActiveSceneAndBeat(t);
  document.querySelectorAll('.scene-card').forEach((el, idx) => el.classList.toggle('is-playing', idx === si));
  document.querySelectorAll('.matrix-col').forEach((el, idx) => el.classList.toggle('is-playing', idx === si));
  document.querySelectorAll('.mx-frame-card').forEach(el => el.classList.remove('is-active-frame'));
  if (fi >= 0) {{
    const actFrame = document.getElementById(`mx_frame_${{si}}_${{fi}}`);
    if (actFrame) actFrame.classList.add('is-active-frame');
  }}
  document.querySelectorAll('.tl-seg').forEach((el, idx) => el.classList.toggle('is-playing', idx === si));

  if (!sc) return;
  voActiveBadge.textContent = fr ? `${{sc.id}} · ${{fr.id}}` : sc.id;
  const subHtml = renderWordWindow(t, sc);
  voSubStrip.innerHTML = subHtml;

  const enact = (fr && fr.visual_enactment) || sc.visual_enactment || sc.summary || '静音物理/图示演化';
  const camInt = (fr && fr.camera_intent) || sc.camera_intent || sc.camera_continuity || '克制稳态运镜';
  const bridge = (fr && fr.transition_bridge) || sc.transition_bridge || sc.transition_out || '设计转场衔接';
  voCueGrid.innerHTML = `
    <div class="cue-cell"><b>画面怎么演 (VISUAL ENACTMENT)</b><span>${{esc(enact)}}</span></div>
    <div class="cue-cell"><b>镜头为何锁停/运动 (CAMERA INTENT)</b><span>${{esc(camInt)}}</span></div>
    <div class="cue-cell"><b>转场桥 (TRANSITION BRIDGE)</b><span>${{esc(bridge)}}</span></div>
  `;

  if (BOARD_STAGE === 'step2_visuals') {{
    const imgUri = (fr && fr.img)
      || (sc.video_plan && sc.video_plan.ref_frame_img_uri)
      || (sc.frames && sc.frames.find(x => x.img) || {{}}).img
      || '';
    if (imgUri) {{
      voStageImg.style.display = 'block';
      voStageEmpty.style.display = 'none';
      if (voStageImg.getAttribute('src') !== imgUri) voStageImg.src = imgUri;
      voStageImg.style.transform = computePreviewMotionTransform(sc, fr, t);
    }} else {{
      voStageImg.style.display = 'none';
      voStageEmpty.style.display = 'block';
      voStageEmpty.textContent = `${{sc.id}} · ${{sc.title}}（当前幕待渲染关键帧）`;
    }}
    voStageShotTag.textContent = (fr && (fr.shot_size || fr.id)) || sc.id;
    voStageMotionTag.textContent = (fr && (fr.camera_intent || fr.motion)) || sc.camera_intent || '';
    voStageSub.innerHTML = subHtml;
  }}
}}

function voTickLoop() {{
  syncVoUi();
  if (voAudio && !voAudio.paused && !voAudio.ended) {{
    voRafId = requestAnimationFrame(voTickLoop);
  }} else {{
    voRafId = null;
  }}
}}

function toggleVoPlay() {{
  if (!VO_AUDIO_URL || !voAudio) return;
  if (voAudio.paused) {{
    voAudio.play().catch(() => {{}});
  }} else {{
    voAudio.pause();
  }}
}}

function cycleVoRate() {{
  voRateIdx = (voRateIdx + 1) % voRates.length;
  const r = voRates[voRateIdx];
  if (voAudio) voAudio.playbackRate = r;
  voRateBtn.textContent = `${{r}}x`;
}}

function seekToScene(si) {{
  const sc = SCENES[si];
  if (!sc || !VO_AUDIO_URL || !voAudio) return;
  const targetT = Math.max(0, Number(sc.t0_s || 0));
  try {{ voAudio.currentTime = targetT; }} catch (_) {{}}
  syncVoUi(targetT);
  voAudio.play().catch(() => {{}});
}}

if (VO_AUDIO_URL) {{
  voDock.classList.add('enabled');
  voAudio.src = VO_AUDIO_URL;
  if (BOARD_STAGE === 'step2_visuals') {{
    voAnimaticBody.classList.add('with-stage');
    voStageFrame.style.display = 'flex';
  }}
  voAudio.addEventListener('loadedmetadata', () => syncVoUi());
  voAudio.addEventListener('timeupdate', () => syncVoUi());
  voAudio.addEventListener('seeked', () => syncVoUi());
  voAudio.addEventListener('play', () => {{
    voPlayBtn.textContent = '⏸ 暂停预演';
    if (!voRafId) voRafId = requestAnimationFrame(voTickLoop);
  }});
  voAudio.addEventListener('pause', () => {{
    voPlayBtn.textContent = '▶ 播放配音预演';
    if (voRafId) {{ cancelAnimationFrame(voRafId); voRafId = null; }}
  }});
  voAudio.addEventListener('ended', () => {{
    voPlayBtn.textContent = '▶ 播放配音预演';
    if (voRafId) {{ cancelAnimationFrame(voRafId); voRafId = null; }}
  }});
  voSeek.addEventListener('input', (e) => {{
    const v = Number(e.target.value || 0);
    try {{ voAudio.currentTime = v; }} catch (_) {{}}
    syncVoUi(v);
  }});
  syncVoUi(0);
}}

// 6. Right-Side Frosted Glass Inspector Drawer
function openDrawer(si) {{
  const sc = SCENES[si];
  const tm = TYPE_META[sc.scene_type] || TYPE_META['2d_noir'];
  document.getElementById('drEyebrow').textContent = `${{sc.id}} · ${{tm.label}} · ${{sc.time}}`;
  document.getElementById('drTitle').textContent = sc.title;

  let body = '';
  if (sc.script_text) {{
    body += `<div class="drawer-sec"><div class="eyebrow">本幕逐字口播文案</div><div class="drawer-script">${{esc(sc.script_text)}}</div></div>`;
  }}
  if (sc.visual_enactment || sc.camera_intent || sc.transition_bridge || sc.ip_interaction) {{
    body += `
      <div class="drawer-sec">
        <div class="eyebrow">导演叙事与运镜意图 · NARRATIVE & CAMERA INTENT</div>
        ${{sc.visual_enactment ? `<div class="plan-cell"><span class="plan-k">画面怎么演 / 静音能否看懂 (visual_enactment)</span><span class="plan-v">${{esc(sc.visual_enactment)}}</span></div>` : ''}}
        ${{sc.camera_intent ? `<div class="plan-cell"><span class="plan-k">镜头为何锁停或运动 (camera_intent)</span><span class="plan-v">${{esc(sc.camera_intent)}}</span></div>` : ''}}
        ${{sc.transition_bridge ? `<div class="plan-cell"><span class="plan-k">转场桥 (transition_bridge)</span><span class="plan-v">${{esc(sc.transition_bridge)}}</span></div>` : ''}}
        ${{sc.ip_interaction ? `<div class="plan-cell"><span class="plan-k">IP 道具交互编排 (ip_interaction)</span><span class="plan-v">${{esc(sc.ip_interaction)}}</span></div>` : ''}}
      </div>
    `;
  }}
  if (sc.summary || sc.camera_continuity) {{
    body += `
      <div class="drawer-sec">
        <div class="eyebrow">运镜与跨幕契约</div>
        <div class="plan-cell"><span class="plan-k">镜头连续性</span><span class="plan-v">${{esc(sc.camera_continuity || '')}}</span></div>
        <div class="plan-cell"><span class="plan-k">跨幕出口</span><span class="plan-v">${{esc(sc.transition_out || '')}}</span></div>
        ${{sc.summary ? `<div class="sc-time">${{esc(sc.summary)}}</div>` : ''}}
      </div>
    `;
  }}
  if (sc.frames && sc.frames.some(f => f.visual_enactment || f.camera_intent || f.transition_bridge)) {{
    body += `
      <div class="drawer-sec">
        <div class="eyebrow">逐节拍导演提示</div>
        ${{sc.frames.filter(f => f.visual_enactment || f.camera_intent || f.transition_bridge).map(f => `
          <div class="drawer-ast"><div class="plan-cell">
            <span class="plan-k">${{esc(f.id)}} (${{esc(f.t)}}) · ${{esc(f.clause)}}</span>
            ${{f.visual_enactment ? `<span class="plan-v"><b>演：</b>${{esc(f.visual_enactment)}}</span>` : ''}}
            ${{f.camera_intent ? `<span class="plan-v"><b>镜：</b>${{esc(f.camera_intent)}}</span>` : ''}}
            ${{f.transition_bridge ? `<span class="sc-time"><b>桥：</b>${{esc(f.transition_bridge)}}</span>` : ''}}
          </div></div>
        `).join('')}}
      </div>
    `;
  }}
  if (sc.plan_3d) {{
    const p = sc.plan_3d;
    body += `
      <div class="drawer-sec">
        <div class="eyebrow">3D 建模规划</div>
        <div class="plan-cell"><span class="plan-k">空间与材质</span><span class="plan-v">${{esc(p.world || '')}}</span></div>
        <div class="plan-cell"><span class="plan-k">物理道具</span><span class="plan-v">${{esc(p.props || '')}}</span></div>
        <div class="plan-cell"><span class="plan-k">运镜轨迹</span><span class="plan-v">${{esc(p.camera || '')}}</span></div>
      </div>
    `;
  }}
  if (sc.video_plan) {{
    const v = sc.video_plan;
    const pid = `dr_prompt_${{si}}`;
    body += `
      <div class="drawer-sec">
        <div class="eyebrow">视频素材与提示词</div>
        <div class="plan-cell"><span class="plan-k">投放 / 抓取路径</span><code>${{esc(v.target_path || '')}}</code></div>
        ${{v.overlay_2d ? `<div class="plan-cell"><span class="plan-k">上层 2D 叠字</span><span class="plan-v">${{esc(v.overlay_2d)}}</span></div>` : ''}}
        ${{v.flow_prompt ? `
          <div class="prompt-panel">
            <div class="prompt-head">
              <span class="prompt-label">Omni 1.2 Flash I2V Prompt</span>
              <button class="copy-btn" onclick="copyPrompt('${{pid}}', this)">复制提示词</button>
            </div>
            ${{v.static_cam_warning ? `<div class="warn-banner">${{esc(v.static_cam_warning)}}</div>` : ''}}
            <div class="prompt-body" id="${{pid}}">${{esc(v.flow_prompt)}}</div>
          </div>
        ` : ''}}
        ${{(v.candidates && v.candidates.length) ? v.candidates.map(c => `
          <div class="drawer-ast"><div class="plan-cell"><span class="plan-v">${{esc(c.title || '')}} (${{esc(c.duration || '')}})</span><code>${{esc(c.url || '')}}</code><span class="sc-time">${{esc(c.note || '')}}</span></div></div>
        `).join('') : ''}}
      </div>
    `;
  }}
  if (sc.assets && sc.assets.length) {{
    body += `
      <div class="drawer-sec">
        <div class="eyebrow">本幕素材清单 (${{sc.assets.length}})</div>
        ${{sc.assets.map((a, ai) => {{
          const sm = STATUS_META[a.status] || STATUS_META.to_generate;
          return `
            <div class="drawer-ast${{a.img ? ' clickable' : ''}}" ${{a.img ? `onclick="openSceneAssetModal(${{si}}, ${{ai}})"` : ''}}>
              ${{a.img ? `<img src="${{a.img}}" alt="" />` : ''}}
              <div class="plan-cell">
                <span class="stat-pair"><i class="dot ${{sm.dot}}"></i>${{sm.label}} · ${{esc(a.kind)}}</span>
                <span class="plan-v">${{esc(a.name)}}</span>
                ${{a.path ? `<code>${{esc(a.path)}}</code>` : ''}}
                ${{a.note ? `<span class="sc-time">${{esc(a.note)}}</span>` : ''}}
              </div>
            </div>
          `;
        }}).join('')}}
      </div>
    `;
  }}
  document.getElementById('drBody').innerHTML = body;
  document.getElementById('drawerBg').classList.add('open');
  document.getElementById('inspectorDrawer').classList.add('open');
}}
function closeDrawer() {{
  document.getElementById('drawerBg').classList.remove('open');
  document.getElementById('inspectorDrawer').classList.remove('open');
}}

function switchView(viewId, btn) {{
  document.querySelectorAll('.nav-pills button').forEach(b => b.classList.remove('active'));
  if (btn) btn.classList.add('active');
  document.querySelectorAll('.view-panel').forEach(p => p.classList.remove('active'));
  const target = document.getElementById('view-' + viewId);
  if (target) target.classList.add('active');
}}

function setBoardLayout(mode, btn) {{
  document.querySelectorAll('.mode-switch button').forEach(b => b.classList.remove('active'));
  if (btn) btn.classList.add('active');
  const mat = document.getElementById('boardMatrixWrap');
  const lst = document.getElementById('boardListWrap');
  if (mat) mat.classList.toggle('active', mode === 'matrix');
  if (lst) lst.classList.toggle('active', mode === 'list');
}}

function setFilter(f, btn) {{
  document.querySelectorAll('.f-chip[data-filter]').forEach(b => b.classList.remove('active'));
  if (btn) btn.classList.add('active');
  document.querySelectorAll('.scene-card, .matrix-col').forEach(r => {{
    const st = r.dataset.sceneType || '';
    const match = f === 'all'
      || (f === '3d' && (st === '3d_plan' || st === '3d_rendered'))
      || (f === 'video' && (st === 'video_real' || st === 'video_ai'))
      || st === f;
    r.classList.toggle('hidden-by-filter', !match);
  }});
}}

function togglePhone() {{
  const wrap = document.getElementById('sbWrap');
  const active = wrap.classList.toggle('phone-mode');
  document.getElementById('btnPhone').classList.toggle('active', active);
}}

function copyPrompt(id, btn) {{
  const el = document.getElementById(id);
  if (el && navigator.clipboard) navigator.clipboard.writeText(el.textContent);
  btn.textContent = '已复制 ✓';
  setTimeout(() => {{ btn.textContent = '复制提示词'; }}, 1400);
}}

function openRawModal(meta, clause, motion, img, detail) {{
  const imgEl = document.getElementById('mImg');
  imgEl.style.display = img ? 'block' : 'none';
  imgEl.src = img || '';
  document.getElementById('mMeta').textContent = meta;
  document.getElementById('mClause').textContent = clause;
  document.getElementById('mMotion').textContent = motion;
  document.getElementById('mDetail').textContent = detail || '';
  document.getElementById('modalBg').classList.add('open');
}}
function openIpModal(idx) {{
  const p = CUSTOM_IP.poses[idx];
  openRawModal('CUSTOM IP POSE', p.name, p.mouth, p.img, p.use || '');
}}
function openPropModal(idx) {{
  const p = PROPS_2D[idx];
  openRawModal('2D VISUAL PROP', p.name, `${{p.layer}} · ${{p.role}}`, p.img, '');
}}
function openSceneAssetModal(si, ai) {{
  const sc = SCENES[si], a = sc.assets[ai];
  const sm = STATUS_META[a.status] || STATUS_META.to_generate;
  openRawModal(`${{sc.id}} · ${{sm.label}} · ${{a.kind}}`, a.name, a.path || '', a.img, a.note || '');
}}
function openRefPlateModal(si, which) {{
  const sc = SCENES[si], v = sc.video_plan || {{}};
  const isEnd = which === 'end' && Boolean(v.end_frame_img_uri);
  openRawModal(
    `${{sc.id}} · AI ${{isEnd ? '尾帧 END · 爆发后 (16:9)' : '首帧 START · 爆发前 (16:9)'}}`,
    (isEnd ? v.end_frame_path_display : v.ref_frame_path_display) || 'AI Conditioning Plate',
    v.style_lock || '',
    (isEnd ? v.end_frame_img_uri : v.ref_frame_img_uri) || '',
    v.flow_prompt || ''
  );
}}
function openModal(si, fi) {{
  const sc = SCENES[si], f = sc.frames[fi];
  const narr = [
    f.visual_enactment ? '演出：' + f.visual_enactment : '',
    f.camera_intent ? '运镜：' + f.camera_intent : '',
    f.transition_bridge ? '转场：' + f.transition_bridge : '',
    f.ip_interaction ? 'IP交互：' + f.ip_interaction : '',
  ].filter(Boolean).join('   ·   ');
  const tech = `${{f.z_layers ? 'Z层级：' + f.z_layers + '   ·   ' : ''}}${{f.props ? '道具：' + f.props + '   ·   ' : ''}}${{f.dof ? '景深：' + f.dof : ''}}   ${{f.ip ? '·   IP：' + f.ip : ''}}`.trim();
  openRawModal(
    `${{sc.id}} · ${{f.id}} (${{f.t}})${{f.shot_size ? ' · ' + f.shot_size : ''}}`,
    `「${{f.clause}}」`,
    `${{f.motion}}   |   ${{sc.transition_out}}`,
    f.img,
    [narr, tech].filter(Boolean).join('   |   ')
  );
}}
function closeModal() {{ document.getElementById('modalBg').classList.remove('open'); }}
document.addEventListener('keydown', (e) => {{
  if (e.key === 'Escape') {{ closeModal(); closeDrawer(); }}
}});
</script>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser(description="Build Minimal Obsidian Glass Director Storyboard HTML (v8.0.0).")
    ap.add_argument("--spec", required=True, help="JSON manifest describing Step 1 blueprint or Step 2 real visuals")
    ap.add_argument("--out", required=True, help="Output self-contained HTML path")
    ap.add_argument("--thumb-w", type=int, default=840, help="Thumbnail width px (default 840)")
    ap.add_argument("--open", action="store_true", help="Open generated storyboard HTML in default macOS browser immediately")
    args = ap.parse_args()

    spec_path = Path(args.spec)
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    out_path = Path(args.out).resolve()
    html = build_storyboard_html(spec, base_dir=spec_path.parent, thumb_w=args.thumb_w, html_abs_path=str(out_path))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html, encoding="utf-8")
    print(f"STORYBOARD_BOARD_READY: {out_path} ({out_path.stat().st_size // 1024} KB)")
    if args.open and sys.platform == "darwin":
        subprocess.Popen(["open", str(out_path)])


if __name__ == "__main__":
    main()
