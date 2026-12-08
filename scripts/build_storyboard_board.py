#!/usr/bin/env python3
"""Full-Screen Evolving Browser Storyboard Board Generator (v6.1.0 — Visual-First Step 1 -> Step 2 Architecture).

Renders ONE unified, spacious full-screen browser HTML storyboard (`max-width: 1680px`, `--open`) that evolves cleanly
across the two lightweight pre-production gates BEFORE committing to expensive Blender 3D modeling or full video renders:

  - STEP 1 (`stage: "step1_blueprint"` — Architecture & Asset-Inventory Split, ZERO 3D modeling / ZERO bulk image-gen!):
      Replaces giant pure-text Markdown walls in chat with a visual "One Row = One Scene = One Modality" board.
      Every scene row displays:
        1. Exact verbatim spoken copy (`script_text`) + beat breakdown (`frames` / `beats`);
        2. Exact modality (`3d_plan` High-Tension 3D Hook `0–10s`, `2d_paper`, `2d_noir`, `video_real`, `video_ai`);
        3. Per-scene Asset Inventory (`assets`) with traffic-light badges & real thumbnails for existing assets:
             - 🟢 `ready`       (Existing ready-to-use assets: built-in IP poses, local footage/images)
             - 🟡 `to_generate` (To generate in Step 2: 2×2 custom IP, 2D props, IP-style-locked 16:9 AI ref plates, 3D build)
             - 🔵 `to_fetch`    (Real official video candidates via `yt-dlp`)
             - 🟣 `user_drop`   (User Flow / Omni 1.2 Flash or local video drop-in paths)
  - STEP 2 (`stage: "step2_visuals"` — Real 2D Keyframes + Custom IP Lip-Sync + AI 16:9 First-Frame Ref Plates!):
      Updates the SAME HTML file after Step 1 approval: every 🟡 static item flips to real high-res thumbnails,
      every `2d_paper` / `2d_noir` row shows real rendered 16:9 keyframes, and every `video_ai` row shows its
      **IP-style-locked 16:9 First-Frame Conditioning Plate (`ref_frame_image`)** side-by-side with its
      **one-click copyable Omni 1.2 Flash I2V prompt**!

Usage:
  python3 scripts/build_storyboard_board.py --spec build/storyboard_spec.json --out build/storyboard_board.html [--open]
"""
from __future__ import annotations

import argparse
import base64
import html as html_lib
import io
import json
import subprocess
import sys
from pathlib import Path
from PIL import Image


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


def build_storyboard_html(spec: dict, base_dir: Path, thumb_w: int = 840, html_abs_path: str = "") -> str:
    stage = str(spec.get("stage", "step2_visuals")).strip().lower()
    if stage not in ("step1_blueprint", "step2_visuals"):
        stage = "step2_visuals"
    default_title = (
        "Step 1 · 全片架构拆分与素材盘点故事板"
        if stage == "step1_blueprint"
        else "Step 2 · 静态定妆、2D关键帧与AI垫图确认板"
    )
    title = spec.get("title", default_title)
    accent_hex = spec.get("accent_hex", "#F25114")
    swatches = spec.get("swatches", ["#ECECEB", "#08090C", "#C8C3B9", accent_hex])
    badges = spec.get("badges", [])
    standards = spec.get("production_standards", [])

    # Optional bespoke custom IP + 4-state lip-sync QA strip
    custom_ip_raw = spec.get("custom_ip") or None
    custom_ip_out = None
    if isinstance(custom_ip_raw, dict):
        poses_out = []
        for po in custom_ip_raw.get("poses", []):
            poses_out.append({
                "name": po.get("name", "custom_pose"),
                "use": po.get("use", ""),
                "mouth": po.get("mouth", "4-state auto-calibrated"),
                "status": _normalize_asset_status(po.get("status", "ready" if po.get("image") else "to_generate")),
                "img": _resolve_img(str(po.get("image", "")), base_dir, max_w=420),
            })
        qa_uri = _resolve_img(str(custom_ip_raw.get("qa_lipsync_image", "")), base_dir, max_w=880)
        if poses_out or qa_uri:
            custom_ip_out = {
                "summary": custom_ip_raw.get("summary", "本片按文案新生成的定制 IP 动作与自动 4 态口型校准复核（点击放大）"),
                "poses": poses_out,
                "qa_lipsync_img": qa_uri,
            }

    # Optional global 2D Visual Props inventory (anti-pure-text verification!)
    props_out = []
    for pr in spec.get("props_2d", []):
        props_out.append({
            "name": pr.get("name", "prop"),
            "role": pr.get("role", ""),
            "layer": pr.get("layer", "mid"),
            "status": _normalize_asset_status(pr.get("status", "ready" if pr.get("image") else "to_generate")),
            "img": _resolve_img(str(pr.get("image", "")), base_dir, max_w=360),
        })

    scenes_out = []
    total_kf = 0
    asset_counts = {"ready": 0, "to_generate": 0, "to_fetch": 0, "user_drop": 0}

    for sc in spec.get("scenes", []):
        st = _infer_scene_type(sc)
        frames_out = []
        raw_frames = sc.get("frames") or sc.get("beats") or []
        for fr in raw_frames:
            total_kf += 1
            frames_out.append({
                "id": fr.get("id", f"KF {total_kf:02d}"),
                "t": fr.get("t", "00.0s"),
                "img": _resolve_img(str(fr.get("image", "")), base_dir, max_w=thumb_w),
                "clause": fr.get("clause", ""),
                "shot_size": fr.get("shot_size", ""),
                "motion": fr.get("motion", ""),
                "z_layers": fr.get("z_layers", ""),
                "props": fr.get("props", ""),
                "dof": fr.get("dof", ""),
                "ip": fr.get("ip", ""),
            })

        # Per-scene structured Asset Inventory (🟢 ready / 🟡 to_generate / 🔵 to_fetch / 🟣 user_drop)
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

        # Script text (supports string or list of lines)
        raw_script = sc.get("script_text", "")
        if isinstance(raw_script, list):
            script_text = "\n".join(str(x) for x in raw_script if x)
        else:
            script_text = str(raw_script or "").strip()

        # Enrich video_plan with resolved 16:9 First-Frame Conditioning Image if available!
        vplan_raw = sc.get("video_plan")
        vplan_out = None
        if isinstance(vplan_raw, dict):
            vplan_out = dict(vplan_raw)
            ref_img_candidate = str(
                vplan_raw.get("ref_frame_image")
                or vplan_raw.get("ref_image_preview")
                or vplan_raw.get("ref_image")
                or ""
            )
            vplan_out["ref_frame_img_uri"] = _resolve_img(ref_img_candidate, base_dir, max_w=thumb_w)
            vplan_out["ref_frame_path_display"] = str(
                vplan_raw.get("ref_frame_path")
                or vplan_raw.get("ref_frame_image")
                or vplan_raw.get("ref_image")
                or ""
            )
            if "style_lock" not in vplan_out and st == "video_ai":
                vplan_out["style_lock"] = "锚定白毛 IP 手绘暗墨赛璐璐画风（#2A1A17 暖黑描边 + 扁平赛璐璐上色，严禁 35mm 写实 CGI）"

        scenes_out.append({
            "id": sc.get("id", f"SCENE {len(scenes_out) + 1:02d}"),
            "scene_type": st,
            "accent_tag": sc.get("tag", sc.get("kind", st.upper())),
            "is_hook": bool(sc.get("is_hook", False)),
            "title": sc.get("title", ""),
            "time": sc.get("time", ""),
            "script_text": script_text,
            "camera_continuity": sc.get("camera_continuity", ""),
            "transition_out": sc.get("transition_out", "Cross-Scene Mask / Match Cut →"),
            "summary": sc.get("summary", ""),
            "sightline": sc.get("sightline", ""),
            "assets": assets_out,
            "plan_3d": sc.get("plan_3d") or None,
            "video_plan": vplan_out,
            "frames": frames_out,
        })

    swatch_html = "".join(
        f'<i class="swatch" style="background:{html_lib.escape(str(c))}" title="{html_lib.escape(str(c))}"></i>'
        for c in swatches
    )
    extra_meta = "".join(f"<span>{html_lib.escape(str(b))}</span>" for b in badges)
    safe_title = html_lib.escape(str(title))
    kicker_txt = (
        "STEP 1 · 视觉架构拆分与素材盘点板 (v6.1.0 — 一行一幕一形态 · 先定盘再出图建模)"
        if stage == "step1_blueprint"
        else "STEP 2 · 静态定妆、2D关键帧与AI首帧垫图确认板 (v6.1.0 — 浏览器全屏审片版)"
    )

    total_assets = sum(asset_counts.values())
    asset_summary_html = ""
    if total_assets > 0:
        asset_summary_html = (
            f'<span class="inv-pill inv-ready">🟢 已有 {asset_counts["ready"]}</span>'
            f'<span class="inv-pill inv-gen">🟡 待生成 {asset_counts["to_generate"]}</span>'
            f'<span class="inv-pill inv-fetch">🔵 待抓取 {asset_counts["to_fetch"]}</span>'
            f'<span class="inv-pill inv-drop">🟣 待投放 {asset_counts["user_drop"]}</span>'
        )

    s1_cls = "step-pill active" if stage == "step1_blueprint" else "step-pill done"
    s2_cls = "step-pill active" if stage == "step2_visuals" else "step-pill"

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{safe_title}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: var(--font-sans, -apple-system, BlinkMacSystemFont, "PingFang SC", "Helvetica Neue", sans-serif);
    color: var(--foreground, #eef0f4);
    background: var(--background, #0b0d12);
    line-height: 1.48;
    padding: 16px 20px 44px;
  }}
  .sb-wrap {{
    max-width: 1680px;
    margin: 0 auto;
    display: flex; flex-direction: column; gap: 15px; width: 100%;
  }}
  .sb-header {{
    background: var(--card, #141821);
    border: 1px solid var(--border, rgba(255,255,255,0.12));
    border-radius: var(--radius, 12px);
    padding: 16px 18px;
    display: flex; flex-direction: column; gap: 12px;
  }}
  .sb-header-top {{
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px;
  }}
  .sb-title-block {{ display: flex; flex-direction: column; gap: 5px; }}
  .sb-kicker {{ font-family: var(--font-mono, ui-monospace, monospace); font-size: 11.5px; letter-spacing: 0.08em; color: {accent_hex}; font-weight: 700; }}
  .sb-h1 {{ font-size: 20px; font-weight: 760; color: var(--foreground, #fff); }}
  .sb-meta {{ font-size: 12.5px; color: var(--muted-foreground, #9aa3b2); display: flex; flex-wrap: wrap; gap: 9px; align-items: center; }}
  .swatch-row {{ display: inline-flex; align-items: center; gap: 5px; }}
  .swatch {{ width: 12px; height: 12px; border-radius: 3px; border: 1px solid rgba(255,255,255,0.25); display: inline-block; }}

  /* 3-Step Visual-First Workflow Stepper */
  .step-bar {{
    display: flex; flex-wrap: wrap; align-items: center; gap: 8px;
    padding-top: 10px; border-top: 1px solid rgba(255,255,255,0.08);
  }}
  .step-pill {{
    font-family: var(--font-mono, monospace); font-size: 11.5px; font-weight: 650;
    padding: 4px 11px; border-radius: 99px;
    background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.12); color: #8c96a8;
  }}
  .step-pill.active {{
    background: color-mix(in srgb, {accent_hex} 20%, transparent);
    border-color: {accent_hex}; color: #fff;
  }}
  .step-pill.done {{
    background: rgba(34, 197, 94, 0.14); border-color: rgba(34, 197, 94, 0.45); color: #4ade80;
  }}
  .step-arrow {{ color: #525c70; font-size: 12px; }}

  .inv-pill {{
    font-family: var(--font-mono, monospace); font-size: 11px; font-weight: 700;
    padding: 2px 8px; border-radius: 99px;
  }}
  .inv-ready {{ background: rgba(34,197,94,0.16); color: #4ade80; border: 1px solid rgba(34,197,94,0.35); }}
  .inv-gen   {{ background: rgba(245,158,11,0.16); color: #fbbf24; border: 1px solid rgba(245,158,11,0.38); }}
  .inv-fetch {{ background: rgba(56,189,248,0.16); color: #38bdf8; border: 1px solid rgba(56,189,248,0.38); }}
  .inv-drop  {{ background: rgba(192,132,252,0.16); color: #d8b4fe; border: 1px solid rgba(192,132,252,0.40); }}

  .sb-controls {{ display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }}
  .sb-btn {{
    appearance: none; border: 1px solid var(--border, rgba(255,255,255,0.16));
    background: var(--secondary, #1d2230); color: var(--foreground, #eef0f4);
    font-size: 12px; font-weight: 600; padding: 6px 11px; border-radius: 7px; cursor: pointer;
    transition: all 0.16s ease;
  }}
  .sb-btn:hover {{ border-color: {accent_hex}; }}
  .sb-btn.active {{ background: {accent_hex}; border-color: {accent_hex}; color: #fff; }}

  /* Top Production Standards Bar */
  .std-panel {{
    background: var(--card, #141821);
    border: 1px solid var(--border, rgba(255,255,255,0.10));
    border-radius: 10px;
    padding: 12px 14px; display: flex; flex-direction: column; gap: 8px;
  }}
  .std-chips {{ display: flex; flex-wrap: wrap; gap: 7px; }}
  .std-chip {{
    font-size: 11.5px; padding: 4px 10px; border-radius: 6px;
    background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.10);
    color: var(--foreground, #e5e8ef);
  }}
  .std-chip b {{ color: {accent_hex}; margin-right: 4px; }}

  /* Global Asset Strips (Custom IP + 2D Visual Props) */
  .asset-panel {{
    background: var(--card, #141821);
    border: 1px solid color-mix(in srgb, {accent_hex} 35%, var(--border, rgba(255,255,255,0.12)));
    border-radius: 10px;
    padding: 12px 14px; display: flex; flex-direction: column; gap: 9px;
  }}
  .ip-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(156px, 1fr)); gap: 10px; align-items: stretch; }}
  .ip-tile {{
    background: var(--secondary, #1a1f2b); border: 1px solid var(--border, rgba(255,255,255,0.10));
    border-radius: 8px; overflow: hidden; cursor: pointer; display: flex; flex-direction: column;
  }}
  .ip-tile:hover {{ border-color: {accent_hex}; }}
  .ip-tile img {{ width: 100%; height: 116px; object-fit: contain; background: #ececeb; display: block; }}
  .ip-tile .ip-cap {{ padding: 6px 8px; font-size: 11px; color: var(--foreground, #eef0f4); }}
  .ip-tile .ip-cap span {{ display: block; font-family: var(--font-mono, monospace); font-size: 10px; color: {accent_hex}; }}

  /* One Row = One Scene = One Modality */
  .scene-row {{
    background: var(--card, #141821);
    border: 1px solid var(--border, rgba(255,255,255,0.10));
    border-left: 6px solid var(--border, rgba(255,255,255,0.2));
    border-radius: 12px;
    padding: 15px 17px; display: flex; flex-direction: column; gap: 12px;
  }}
  .scene-row.type-2d_paper {{ border-left-color: #E5E7EB; background: linear-gradient(180deg, rgba(236,236,235,0.06), rgba(20,24,33,0.98) 90px); }}
  .scene-row.type-2d_noir  {{ border-left-color: #60A5FA; background: linear-gradient(180deg, rgba(59,130,246,0.07), rgba(16,19,26,0.99) 90px); }}
  .scene-row.type-3d_plan, .scene-row.type-3d_rendered {{ border-left-color: #F59E0B; background: linear-gradient(180deg, rgba(245,158,11,0.09), rgba(20,24,33,0.98) 95px); }}
  .scene-row.type-video_real {{ border-left-color: #10B981; background: linear-gradient(180deg, rgba(16,185,129,0.08), rgba(20,24,33,0.98) 90px); }}
  .scene-row.type-video_ai {{ border-left-color: #C084FC; background: linear-gradient(180deg, rgba(192,132,252,0.10), rgba(20,24,33,0.98) 95px); }}
  .scene-row.hook-row {{ box-shadow: 0 0 0 1.5px {accent_hex}; }}
  .scene-row.hidden-by-filter {{ display: none; }}

  .scene-head {{
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px;
    padding-bottom: 9px; border-bottom: 1px solid rgba(255,255,255,0.08);
  }}
  .scene-left {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
  .pill-id {{
    font-family: var(--font-mono, monospace); font-size: 11.5px; font-weight: 700; padding: 3px 8px;
    border-radius: 5px; background: color-mix(in srgb, {accent_hex} 18%, transparent); color: {accent_hex};
    border: 1px solid color-mix(in srgb, {accent_hex} 40%, transparent);
  }}
  .pill-hook {{
    font-family: var(--font-mono, monospace); font-size: 11px; font-weight: 750; padding: 3px 9px;
    border-radius: 5px; background: {accent_hex}; color: #fff;
  }}
  .pill-type {{
    font-family: var(--font-mono, monospace); font-size: 11px; font-weight: 700; padding: 3px 8px; border-radius: 5px;
  }}
  .pill-type.t-paper {{ background: #ECECEB; color: #0C0D10; }}
  .pill-type.t-noir  {{ background: #1E293B; color: #93C5FD; border: 1px solid rgba(96,165,250,0.45); }}
  .pill-type.t-3d    {{ background: rgba(245,158,11,0.18); color: #FBBF24; border: 1px solid rgba(245,158,11,0.45); }}
  .pill-type.t-vreal {{ background: rgba(16,185,129,0.18); color: #34D399; border: 1px solid rgba(16,185,129,0.45); }}
  .pill-type.t-vai   {{ background: rgba(192,132,252,0.18); color: #D8B4FE; border: 1px solid rgba(192,132,252,0.45); }}
  .pill-ok {{
    font-family: var(--font-mono, monospace); font-size: 10.5px; padding: 2px 7px; border-radius: 5px;
    background: rgba(34, 197, 94, 0.14); color: #4ade80; border: 1px solid rgba(34, 197, 94, 0.35);
  }}
  .scene-name {{ font-size: 15.5px; font-weight: 760; }}
  .scene-time {{ font-family: var(--font-mono, monospace); font-size: 11.5px; color: #9aa3b2; }}
  .trans-badge {{
    font-family: var(--font-mono, monospace); font-size: 11.5px; padding: 3px 10px; border-radius: 99px;
    border: 1px dashed {accent_hex}; color: {accent_hex}; white-space: nowrap;
  }}
  .scene-sub {{ font-size: 12.5px; color: #a7b0bf; }}

  /* Block A: Verbatim Scene Copy Callout */
  .script-box {{
    background: rgba(255, 255, 255, 0.035);
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-left: 3px solid {accent_hex};
    border-radius: 8px;
    padding: 10px 13px;
    display: flex; flex-direction: column; gap: 4px;
  }}
  .script-label {{
    font-family: var(--font-mono, monospace); font-size: 10.5px; font-weight: 700;
    color: {accent_hex}; letter-spacing: 0.06em; text-transform: uppercase;
  }}
  .script-text {{
    font-size: 14px; color: #f4f6fa; line-height: 1.62; white-space: pre-wrap;
  }}

  /* Block B: Per-Scene Asset Inventory Strip (🟢 ready / 🟡 to_generate / 🔵 to_fetch / 🟣 user_drop) */
  .scene-assets-wrap {{
    display: flex; flex-direction: column; gap: 7px;
    background: rgba(0, 0, 0, 0.22);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 9px;
    padding: 10px 12px;
  }}
  .scene-assets-head {{
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 6px;
  }}
  .scene-assets-grid {{
    display: grid; grid-template-columns: repeat(auto-fill, minmax(235px, 1fr)); gap: 9px;
  }}
  .ast-card {{
    background: #171c27; border: 1px solid rgba(255,255,255,0.10);
    border-left: 3.5px solid #9aa3b2; border-radius: 8px;
    padding: 8px 10px; display: flex; gap: 9px; align-items: flex-start;
  }}
  .ast-card.clickable {{ cursor: pointer; }}
  .ast-card.clickable:hover {{ border-color: {accent_hex}; }}
  .ast-card.st-ready {{ border-left-color: #22c55e; }}
  .ast-card.st-to_generate {{ border-left-color: #f59e0b; }}
  .ast-card.st-to_fetch {{ border-left-color: #38bdf8; }}
  .ast-card.st-user_drop {{ border-left-color: #c084fc; }}
  .ast-thumb {{
    width: 68px; height: 56px; border-radius: 5px; object-fit: contain;
    background: #ececeb; flex-shrink: 0; border: 1px solid rgba(255,255,255,0.14);
  }}
  .ast-info {{ display: flex; flex-direction: column; gap: 3px; min-width: 0; flex: 1; }}
  .ast-top {{ display: flex; align-items: center; gap: 5px; flex-wrap: wrap; }}
  .ast-badge {{
    font-family: var(--font-mono, monospace); font-size: 9.5px; font-weight: 700;
    padding: 1.5px 6px; border-radius: 4px;
  }}
  .ast-badge.st-ready {{ background: rgba(34,197,94,0.18); color: #4ade80; }}
  .ast-badge.st-to_generate {{ background: rgba(245,158,11,0.18); color: #fbbf24; }}
  .ast-badge.st-to_fetch {{ background: rgba(56,189,248,0.18); color: #38bdf8; }}
  .ast-badge.st-user_drop {{ background: rgba(192,132,252,0.18); color: #d8b4fe; }}
  .ast-kind {{ font-family: var(--font-mono, monospace); font-size: 10px; color: #9aa3b2; }}
  .ast-name {{ font-size: 12.5px; font-weight: 700; color: #f3f6fb; word-break: break-word; }}
  .ast-path {{ font-family: var(--font-mono, monospace); font-size: 10px; color: #7dd3fc; word-break: break-all; }}
  .ast-note {{ font-size: 11px; color: #a7b0bf; line-height: 1.38; }}

  /* Early 3D Modeling Blueprint & Video Background Card */
  .blueprint-box {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 10px;
    background: rgba(0, 0, 0, 0.24); border: 1px dashed rgba(255,255,255,0.22);
    border-radius: 9px; padding: 12px 14px;
  }}
  .bp-item {{ display: flex; flex-direction: column; gap: 4px; }}
  .bp-k {{ font-family: var(--font-mono, monospace); font-size: 10.5px; color: #9aa3b2; text-transform: uppercase; letter-spacing: 0.06em; }}
  .bp-v {{ font-size: 13px; color: #f1f4f9; }}
  .bp-v code {{ font-family: var(--font-mono, monospace); font-size: 11.5px; color: #7dd3fc; }}

  /* Side-by-Side AI First-Frame Ref Plate + Omni 1.2 Flash I2V Prompt */
  .ai-studio-grid {{
    grid-column: 1 / -1;
    display: grid; grid-template-columns: minmax(280px, 420px) 1fr; gap: 12px; align-items: stretch;
  }}
  @media (max-width: 860px) {{ .ai-studio-grid {{ grid-template-columns: 1fr; }} }}
  .ref-plate-card {{
    background: #0d1018; border: 1px solid rgba(192,132,252,0.45); border-radius: 8px;
    overflow: hidden; display: flex; flex-direction: column;
  }}
  .ref-plate-card.has-img {{ cursor: pointer; }}
  .ref-plate-card.has-img:hover {{ border-color: {accent_hex}; }}
  .ref-plate-img {{
    width: 100%; aspect-ratio: 16 / 9; background: #08090c;
    display: flex; align-items: center; justify-content: center; overflow: hidden;
  }}
  .ref-plate-img img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .ref-plate-cap {{ padding: 8px 10px; display: flex; flex-direction: column; gap: 3px; }}
  .style-lock-pill {{
    display: inline-block; align-self: flex-start;
    font-family: var(--font-mono, monospace); font-size: 10px; font-weight: 700;
    padding: 2px 7px; border-radius: 4px;
    background: rgba(192,132,252,0.20); color: #e9d5ff; border: 1px solid rgba(192,132,252,0.45);
  }}
  .prompt-box {{
    background: #0d1018; border: 1px solid rgba(192,132,252,0.40); border-radius: 8px;
    padding: 10px 12px; display: flex; flex-direction: column; gap: 7px;
  }}
  .prompt-box.full-span {{ grid-column: 1 / -1; }}
  .prompt-top {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap; }}
  .prompt-code {{
    font-family: var(--font-mono, monospace); font-size: 12px; color: #e9d5ff;
    white-space: pre-wrap; word-break: break-word; line-height: 1.55;
  }}
  .copy-btn {{
    appearance: none; border: 1px solid rgba(192,132,252,0.6); background: rgba(192,132,252,0.16);
    color: #f3e8ff; font-size: 11.5px; font-weight: 600; padding: 4px 10px; border-radius: 6px; cursor: pointer;
  }}
  .copy-btn:hover {{ background: rgba(192,132,252,0.32); }}
  .cand-list {{
    grid-column: 1 / -1; display: flex; flex-direction: column; gap: 5px;
    background: rgba(16,185,129,0.07); border: 1px solid rgba(16,185,129,0.28);
    border-radius: 8px; padding: 9px 11px;
  }}
  .cand-item {{ font-size: 12px; color: #d1fae5; display: flex; flex-wrap: wrap; gap: 8px; align-items: baseline; }}
  .cand-item code {{ font-family: var(--font-mono, monospace); font-size: 11px; color: #6ee7b7; }}

  /* Spacious Keyframe Grid & Compact Step-1 Beat Cards */
  .kf-strip {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(310px, 1fr)); gap: 12px; align-items: start; }}
  .kf-strip.compact-beats {{ grid-template-columns: repeat(auto-fill, minmax(265px, 1fr)); gap: 9px; }}
  .sb-wrap.phone-mode .kf-strip {{ display: flex; overflow-x: auto; gap: 14px; padding-bottom: 6px; }}
  .kf-card {{
    background: var(--secondary, #1a1f2b); border: 1px solid rgba(255,255,255,0.10);
    border-radius: 9px; overflow: hidden; cursor: pointer;
    transition: border-color 0.15s ease, transform 0.15s ease; display: flex; flex-direction: column;
  }}
  .sb-wrap.phone-mode .kf-card {{ flex: 0 0 390px; max-width: 100%; border: 2px solid {accent_hex}; }}
  .kf-card:hover {{ border-color: {accent_hex}; transform: translateY(-2px); }}
  .kf-bar {{
    display: flex; justify-content: space-between; align-items: center; gap: 6px;
    padding: 6px 9px; background: rgba(0, 0, 0, 0.30);
    border-bottom: 1px solid rgba(255,255,255,0.08);
    font-family: var(--font-mono, monospace); font-size: 11px; color: #9aa3b2;
  }}
  .kf-bar b {{ color: #fff; font-weight: 700; }}
  .kf-shot {{ color: #fbbf24; font-weight: 700; }}
  .kf-img-box {{ width: 100%; aspect-ratio: 16 / 9; background: #08090c; overflow: hidden; display: flex; align-items: center; justify-content: center; }}
  .kf-img-box img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .kf-placeholder {{
    padding: 14px; text-align: center; font-family: var(--font-mono, monospace);
    font-size: 11.5px; color: #9aa3b2; line-height: 1.5;
  }}
  .kf-body {{ padding: 9px 11px 11px; display: flex; flex-direction: column; gap: 4px; }}
  .kf-clause {{ font-size: 13px; font-weight: 680; color: #f6f8fc; }}
  .kf-motion {{ font-family: var(--font-mono, monospace); font-size: 11px; color: {accent_hex}; }}
  .kf-z {{ font-family: var(--font-mono, monospace); font-size: 10.5px; color: #93c5fd; }}
  .kf-props {{ font-size: 11px; color: #6ee7b7; }}
  .kf-tags {{ font-size: 11px; color: #9aa3b2; line-height: 1.35; }}

  .modal-bg {{
    display: none; position: fixed; inset: 0; background: rgba(6, 7, 10, 0.90);
    z-index: 99; align-items: center; justify-content: center; padding: 20px;
  }}
  .modal-bg.open {{ display: flex; }}
  .modal-box {{
    width: 100%; max-width: 1180px; background: #141821;
    border: 1.5px solid {accent_hex}; border-radius: 12px; overflow: hidden;
  }}
  .modal-box img {{ width: 100%; max-height: 640px; display: block; object-fit: contain; background: #08090c; }}
  .modal-info {{ padding: 14px 18px; display: flex; flex-direction: column; gap: 7px; }}
  .modal-top {{ display: flex; justify-content: space-between; align-items: center; }}
  .modal-close {{
    border: 1px solid rgba(255,255,255,0.22); background: #1e2433;
    color: #fff; font-size: 12.5px; padding: 4px 11px; border-radius: 6px; cursor: pointer;
  }}
</style>
</head>
<body>
<div class="sb-wrap" id="sbWrap">
  <div class="sb-header">
    <div class="sb-header-top">
      <div class="sb-title-block">
        <div class="sb-kicker">{kicker_txt}</div>
        <div class="sb-h1">{safe_title}</div>
        <div class="sb-meta">
          <span>{len(scenes_out)} 场景（一行一幕一形态）· {total_kf} 分镜节拍</span>
          <span class="swatch-row">色板: {swatch_html}</span>
          {asset_summary_html}
          {extra_meta}
        </div>
      </div>
      <div class="sb-controls">
        <button class="sb-btn active" data-filter="all" onclick="setFilter('all', this)">全部场景</button>
        <button class="sb-btn" data-filter="3d" onclick="setFilter('3d', this)">3D 建模</button>
        <button class="sb-btn" data-filter="2d_paper" onclick="setFilter('2d_paper', this)">浅色 2D</button>
        <button class="sb-btn" data-filter="2d_noir" onclick="setFilter('2d_noir', this)">深色 2D</button>
        <button class="sb-btn" data-filter="video_real" onclick="setFilter('video_real', this)">真实视频</button>
        <button class="sb-btn" data-filter="video_ai" onclick="setFilter('video_ai', this)">Flow AI 视频</button>
        <button class="sb-btn" id="btnPhone" onclick="togglePhone()">390px 手机实看</button>
      </div>
    </div>
    <div class="step-bar">
      <span class="{s1_cls}">{'✓ ' if stage == 'step2_visuals' else ''}STEP 1 · 架构拆分与素材盘点（零建模/零生图）</span>
      <span class="step-arrow">→</span>
      <span class="{s2_cls}">STEP 2 · 静态定妆、2D关键帧与AI首帧垫图确认</span>
      <span class="step-arrow">→</span>
      <span class="step-pill">STEP 3 · 3D 建模渲染、视频接入与成片交付</span>
    </div>
  </div>
  <div id="stdRoot"></div>
  <div id="ipRoot"></div>
  <div id="propsRoot"></div>
  <div id="rowsRoot"></div>
</div>
<div class="modal-bg" id="modalBg" onclick="if(event.target===this) closeModal()">
  <div class="modal-box">
    <img id="mImg" src="" alt="" />
    <div class="modal-info">
      <div class="modal-top">
        <span class="pill-id" id="mMeta"></span>
        <button class="modal-close" onclick="closeModal()">关闭 ✕</button>
      </div>
      <div class="sb-h1" id="mClause"></div>
      <div class="kf-motion" id="mMotion"></div>
      <div class="sb-meta" id="mDetail"></div>
    </div>
  </div>
</div>
<script>
const BOARD_STAGE = {_safe_json(stage)};
const STANDARDS = {_safe_json(standards)};
const CUSTOM_IP = {_safe_json(custom_ip_out)};
const PROPS_2D = {_safe_json(props_out)};
const SCENES = {_safe_json(scenes_out)};

function esc(v) {{
  return String(v ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}}

const ASSET_STATUS_META = {{
  ready:       {{ label: '🟢 已有现成',     cls: 'st-ready' }},
  to_generate: {{ label: '🟡 待 Step 2 生成', cls: 'st-to_generate' }},
  to_fetch:    {{ label: '🔵 待抓取 yt-dlp',  cls: 'st-to_fetch' }},
  user_drop:   {{ label: '🟣 待用户投放',    cls: 'st-user_drop' }},
}};

if (STANDARDS && STANDARDS.length) {{
  const el = document.getElementById('stdRoot');
  el.innerHTML = `
    <section class="std-panel">
      <div class="scene-left">
        <span class="pill-id">9-POINT PRO STANDARDS</span>
        <span class="scene-name">本片启用的专业动画与视听工业标准（开工前明示）</span>
      </div>
      <div class="std-chips">${{STANDARDS.map(s =>
        typeof s === 'string'
          ? `<span class="std-chip">${{esc(s)}}</span>`
          : `<span class="std-chip"><b>${{esc(s.category || '')}}</b>${{esc(s.detail || '')}}</span>`
      ).join('')}}</div>
    </section>
  `;
}}

if (CUSTOM_IP) {{
  const ipRoot = document.getElementById('ipRoot');
  let tiles = (CUSTOM_IP.poses || []).map((p, idx) => `
    <div class="ip-tile" onclick="openIpModal(${{idx}})">
      ${{p.img ? `<img src="${{p.img}}" alt="${{esc(p.name)}}" />` : '<div class="kf-placeholder">🟡 待 Step 2 生成<br/>定制 2×2 IP</div>'}}
      <div class="ip-cap"><b>${{esc(p.name)}}</b><span>${{esc(p.mouth)}}</span></div>
    </div>
  `).join('');
  if (CUSTOM_IP.qa_lipsync_img) {{
    tiles += `
      <div class="ip-tile" onclick="openRawModal('4-STATE LIP-SYNC QA', '定制 IP 自动嘴型校准 4 态复核', 'closed / small / open / wide_o', CUSTOM_IP.qa_lipsync_img)">
        <img src="${{CUSTOM_IP.qa_lipsync_img}}" alt="lip-sync QA" />
        <div class="ip-cap"><b>4 态嘴型复核</b><span>点击放大查对位</span></div>
      </div>
    `;
  }}
  ipRoot.innerHTML = `
    <section class="asset-panel">
      <div class="scene-head">
        <div class="scene-left">
          <span class="pill-id">CUSTOM IP</span>
          <span class="scene-name">本片专属定制 IP 姿势 & 自动嘴型校准</span>
        </div>
        <span class="pill-ok">${{(CUSTOM_IP.poses || []).length}} 个定制姿势 · 4 态口型自动校准</span>
      </div>
      <div class="scene-sub">${{esc(CUSTOM_IP.summary || '')}}</div>
      <div class="ip-grid">${{tiles}}</div>
    </section>
  `;
}}

if (PROPS_2D && PROPS_2D.length) {{
  const prRoot = document.getElementById('propsRoot');
  prRoot.innerHTML = `
    <section class="asset-panel">
      <div class="scene-head">
        <div class="scene-left">
          <span class="pill-id">2D VISUAL PROPS</span>
          <span class="scene-name">2D 场景视觉道具资产（告别纯文字+小图标）</span>
        </div>
        <span class="pill-ok">${{PROPS_2D.length}} 件视觉道具 · 前/中/后景分层</span>
      </div>
      <div class="ip-grid">${{PROPS_2D.map((p, idx) => `
        <div class="ip-tile" onclick="openPropModal(${{idx}})">
          ${{p.img ? `<img src="${{p.img}}" alt="${{esc(p.name)}}" />` : `<div class="kf-placeholder">🟡 待生成<br/>${{esc(p.name)}}</div>`}}
          <div class="ip-cap"><b>${{esc(p.name)}}</b><span>${{esc(p.layer)}} · ${{esc(p.role)}}</span></div>
        </div>
      `).join('')}}</div>
    </section>
  `;
}}

const TYPE_META = {{
  '2d_paper':    {{ label: '2.5D 浅色场景 · PAPER', cls: 't-paper', cam: '同色系一镜到底 · 景别推拉/视差（禁止切页）' }},
  '2d_noir':     {{ label: '2.5D 深色场景 · NOIR',  cls: 't-noir',  cam: '同色系一镜到底 · 景别推拉/视差（禁止切页）' }},
  '3d_plan':     {{ label: '3D 建模规划卡（审批后建模）', cls: 't-3d', cam: '前期仅占位确认 · 省 Token 不提前建模' }},
  '3d_rendered': {{ label: '3D 微体素实景',          cls: 't-3d',    cam: 'Blender 3D 连续一镜到底 · 0 遮挡射线通过' }},
  'video_real':  {{ label: '真实视频场景 (yt-dlp / 本地实拍)', cls: 't-vreal', cam: '真实视频底图 + 上层 2D 动态排版叠字' }},
  'video_ai':    {{ label: 'Flow AI 视频 (Omni 1.2 Flash 图生视频)', cls: 't-vai', cam: 'IP 手绘赛璐璐首帧垫图 + Omni 1.2 Flash I2V' }},
}};

const root = document.getElementById('rowsRoot');
SCENES.forEach((sc, si) => {{
  const tm = TYPE_META[sc.scene_type] || TYPE_META['2d_noir'];
  const row = document.createElement('section');
  row.className = `scene-row type-${{sc.scene_type}}${{sc.is_hook ? ' hook-row' : ''}}`;
  row.dataset.sceneType = sc.scene_type;

  const is3d = sc.scene_type === '3d_plan' || sc.scene_type === '3d_rendered';
  const hookLabel = sc.is_hook
    ? (is3d ? '🔥 HOOK 0-10s · 3D 高张力首帧即动' : 'HOOK 0-10s · 首帧即动')
    : '';

  // Block A: Verbatim Spoken Copy
  const scriptHtml = sc.script_text ? `
    <div class="script-box">
      <div class="script-label">本幕口播原文（逐字锁定）</div>
      <div class="script-text">${{esc(sc.script_text)}}</div>
    </div>
  ` : '';

  // Block B: Per-Scene Asset Inventory Strip (🟢 ready / 🟡 to_generate / 🔵 to_fetch / 🟣 user_drop)
  let assetsHtml = '';
  if (sc.assets && sc.assets.length) {{
    const cnt = {{ ready: 0, to_generate: 0, to_fetch: 0, user_drop: 0 }};
    sc.assets.forEach(a => {{ cnt[a.status] = (cnt[a.status] || 0) + 1; }});
    assetsHtml = `
      <div class="scene-assets-wrap">
        <div class="scene-assets-head">
          <span class="bp-k" style="color:#e2e8f0;">本幕素材盘点（共 ${{sc.assets.length}} 项 · 已有 vs 待生成 vs 待抓取/投放）</span>
          <div class="scene-left">
            ${{cnt.ready ? `<span class="inv-pill inv-ready">🟢 已有 ${{cnt.ready}}</span>` : ''}}
            ${{cnt.to_generate ? `<span class="inv-pill inv-gen">🟡 待生成 ${{cnt.to_generate}}</span>` : ''}}
            ${{cnt.to_fetch ? `<span class="inv-pill inv-fetch">🔵 待抓取 ${{cnt.to_fetch}}</span>` : ''}}
            ${{cnt.user_drop ? `<span class="inv-pill inv-drop">🟣 待投放 ${{cnt.user_drop}}</span>` : ''}}
          </div>
        </div>
        <div class="scene-assets-grid">
          ${{sc.assets.map((a, ai) => {{
            const sm = ASSET_STATUS_META[a.status] || ASSET_STATUS_META.to_generate;
            const clickAttr = a.img ? `onclick="openSceneAssetModal(${{si}}, ${{ai}})"` : '';
            return `
              <div class="ast-card ${{sm.cls}}${{a.img ? ' clickable' : ''}}" ${{clickAttr}}>
                ${{a.img ? `<img class="ast-thumb" src="${{a.img}}" alt="${{esc(a.name)}}" />` : ''}}
                <div class="ast-info">
                  <div class="ast-top">
                    <span class="ast-badge ${{sm.cls}}">${{sm.label}}</span>
                    <span class="ast-kind">${{esc(a.kind)}}</span>
                  </div>
                  <div class="ast-name">${{esc(a.name)}}</div>
                  ${{a.path ? `<div class="ast-path">${{esc(a.path)}}</div>` : ''}}
                  ${{a.note ? `<div class="ast-note">${{esc(a.note)}}</div>` : ''}}
                </div>
              </div>
            `;
          }}).join('')}}
        </div>
      </div>
    `;
  }}

  // Block C: 3D Blueprint & Video Plan (with 16:9 First-Frame Plate + Omni 1.2 Flash I2V Copyable Prompt!)
  let blueprintHtml = '';
  if (sc.plan_3d) {{
    const p = sc.plan_3d;
    const statusText = p.status_note || (
      BOARD_STAGE === 'step1_blueprint'
        ? '🟡 Step 1 仅确认架构与镜头规划；Step 2 过审后再启动 Blender 3D 建模（零浪费 Token）'
        : '✅ Step 2 规划占位，确认本版故事板后立即并行启动 Blender 3D 建模与 0 遮挡校验'
    );
    blueprintHtml += `
      <div class="blueprint-box">
        <div class="bp-item"><div class="bp-k">3D 空间世界与材质</div><div class="bp-v">${{esc(p.world || '')}}</div></div>
        <div class="bp-item"><div class="bp-k">核心物理道具与因果动作</div><div class="bp-v">${{esc(p.props || '')}}</div></div>
        <div class="bp-item"><div class="bp-k">镜头景别与运镜轨迹</div><div class="bp-v">${{esc(p.camera || '')}}</div></div>
        <div class="bp-item"><div class="bp-k">当前建模状态</div><div class="bp-v">${{esc(statusText)}}</div></div>
      </div>
    `;
  }}
  if (sc.video_plan) {{
    const v = sc.video_plan;
    const promptId = `prompt_${{si}}`;
    const isAi = sc.scene_type === 'video_ai';
    let aiStudioHtml = '';
    if (isAi || v.flow_prompt || v.ref_frame_img_uri) {{
      const refPlateHtml = isAi ? `
        <div class="ref-plate-card${{v.ref_frame_img_uri ? ' has-img' : ''}}" ${{v.ref_frame_img_uri ? `onclick="openRefPlateModal(${{si}})"` : ''}}>
          <div class="ref-plate-img">
            ${{v.ref_frame_img_uri
              ? `<img src="${{v.ref_frame_img_uri}}" alt="AI First-Frame Ref Plate" />`
              : `<div class="kf-placeholder">🟡 待 Step 2 生成 16:9 首帧垫图<br/>（锚定白毛 IP 手绘暗墨赛璐璐）<br/>${{esc(v.ref_frame_path_display || 'assets/video_ai/ref_frames/ai_01_first.png')}}</div>`
            }}
          </div>
          <div class="ref-plate-cap">
            <span class="style-lock-pill">${{esc(v.style_lock || '画风锁定：白毛 IP 手绘赛璐璐')}}</span>
            <div class="ast-path">${{esc(v.ref_frame_path_display || 'assets/video_ai/ref_frames/...')}}</div>
          </div>
        </div>
      ` : '';
      const promptBlockHtml = v.flow_prompt ? `
        <div class="prompt-box${{!isAi ? ' full-span' : ''}}">
          <div class="prompt-top">
            <span class="bp-k" style="color:#d8b4fe;">Flow · Omni 1.2 Flash 图生视频 (I2V) 可复制提示词</span>
            <button class="copy-btn" onclick="copyPrompt('${{promptId}}', this)">📋 复制提示词</button>
          </div>
          <div class="prompt-code" id="${{promptId}}">${{esc(v.flow_prompt)}}</div>
        </div>
      ` : '';
      if (isAi) {{
        aiStudioHtml = `<div class="ai-studio-grid">${{refPlateHtml}}${{promptBlockHtml}}</div>`;
      }} else {{
        aiStudioHtml = promptBlockHtml;
      }}
    }}

    const candHtml = (v.candidates && v.candidates.length) ? `
      <div class="cand-list">
        <div class="bp-k" style="color:#34d399;">yt-dlp 候选实拍视频（可直接抓取裁切）</div>
        ${{v.candidates.map(c => `
          <div class="cand-item">
            <b>${{esc(c.title || '')}}</b>
            ${{c.duration ? `<span>(${{esc(c.duration)}})</span>` : ''}}
            ${{c.url ? `<code>${{esc(c.url)}}</code>` : ''}}
            ${{c.note ? `<span>— ${{esc(c.note)}}</span>` : ''}}
          </div>
        `).join('')}}
      </div>
    ` : '';

    blueprintHtml += `
      <div class="blueprint-box">
        <div class="bp-item"><div class="bp-k">视频来源方式</div><div class="bp-v">${{esc(v.source_mode || sc.scene_type)}}</div></div>
        <div class="bp-item"><div class="bp-k">成片素材投放 / 抓取路径</div><div class="bp-v"><code>${{esc(v.target_path || (isAi ? 'assets/video_ai/ai_01.mp4' : 'assets/video_real/clip_01.mp4'))}}</code></div></div>
        <div class="bp-item"><div class="bp-k">检索词 / 参考链接 / 时长</div><div class="bp-v">${{esc(v.query_or_url || v.duration || '')}}</div></div>
        <div class="bp-item"><div class="bp-k">上层 2D 排版与叠字设计</div><div class="bp-v">${{esc(v.overlay_2d || '')}}</div></div>
        ${{candHtml}}
        ${{aiStudioHtml}}
      </div>
    `;
  }}

  // Block D: Keyframe Strip (Step 2 shows full 16:9 images; Step 1 renders sleek compact beat cards when no image yet)
  const hasAnyFrameImg = sc.frames.some(f => Boolean(f.img));
  const compactMode = (BOARD_STAGE === 'step1_blueprint') && !hasAnyFrameImg;
  const kfHtml = sc.frames.length ? `
    <div class="kf-strip${{compactMode ? ' compact-beats' : ''}}">
      ${{sc.frames.map((f, fi) => `
        <article class="kf-card" onclick="openModal(${{si}}, ${{fi}})">
          <div class="kf-bar">
            <b>${{esc(f.id)}}</b>
            ${{f.shot_size ? `<span class="kf-shot">${{esc(f.shot_size)}}</span>` : ''}}
            <span>${{esc(f.t)}}</span>
          </div>
          ${{!compactMode ? `
            <div class="kf-img-box">
              ${{f.img ? `<img src="${{f.img}}" alt="${{esc(f.id)}}" />` : `<div class="kf-placeholder">[${{esc(tm.label)}}]<br/>${{esc(f.clause || f.id)}}</div>`}}
            </div>
          ` : ''}}
          <div class="kf-body">
            <div class="kf-clause">${{esc(f.clause)}}</div>
            ${{f.motion ? `<div class="kf-motion">↗ ${{esc(f.motion)}}</div>` : ''}}
            ${{f.z_layers ? `<div class="kf-z">Z: ${{esc(f.z_layers)}}</div>` : ''}}
            ${{f.props ? `<div class="kf-props">道具: ${{esc(f.props)}}</div>` : ''}}
            <div class="kf-tags">${{f.dof ? '景深: ' + esc(f.dof) + '<br/>' : ''}}${{f.ip ? 'IP: ' + esc(f.ip) : ''}}</div>
          </div>
        </article>
      `).join('')}}
    </div>
  ` : '';

  row.innerHTML = `
    <div class="scene-head">
      <div class="scene-left">
        ${{hookLabel ? `<span class="pill-hook">${{hookLabel}}</span>` : ''}}
        <span class="pill-id">${{esc(sc.id)}}</span>
        <span class="pill-type ${{tm.cls}}">${{tm.label}}</span>
        <span class="scene-name">${{esc(sc.title)}}</span>
        <span class="scene-time">${{esc(sc.time)}}</span>
        <span class="pill-ok">${{esc(sc.camera_continuity || tm.cam)}}</span>
        ${{sc.sightline ? `<span class="pill-ok">${{esc(sc.sightline)}}</span>` : ''}}
      </div>
      <span class="trans-badge">跨幕出口: ${{esc(sc.transition_out)}}</span>
    </div>
    ${{sc.summary ? `<div class="scene-sub">${{esc(sc.summary)}}</div>` : ''}}
    ${{scriptHtml}}
    ${{assetsHtml}}
    ${{blueprintHtml}}
    ${{kfHtml}}
  `;
  root.appendChild(row);
}});

function setFilter(f, btn) {{
  document.querySelectorAll('.sb-btn[data-filter]').forEach(b => b.classList.remove('active'));
  if (btn) btn.classList.add('active');
  document.querySelectorAll('.scene-row').forEach(r => {{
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
  const txt = document.getElementById(id).textContent;
  if (navigator.clipboard) navigator.clipboard.writeText(txt);
  btn.textContent = '✅ 已复制';
  setTimeout(() => {{ btn.textContent = '📋 复制提示词'; }}, 1500);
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
  const sm = ASSET_STATUS_META[a.status] || ASSET_STATUS_META.to_generate;
  openRawModal(`${{sc.id}} · ${{sm.label}} · ${{a.kind}}`, a.name, a.path || '', a.img, a.note || '');
}}
function openRefPlateModal(si) {{
  const sc = SCENES[si], v = sc.video_plan || {{}};
  openRawModal(
    `${{sc.id}} · AI 首帧垫图 (16:9)`,
    v.ref_frame_path_display || 'AI First-Frame Conditioning Plate',
    v.style_lock || 'IP 手绘赛璐璐画风锁定',
    v.ref_frame_img_uri || '',
    v.flow_prompt || ''
  );
}}
function openModal(si, fi) {{
  const sc = SCENES[si], f = sc.frames[fi];
  openRawModal(
    `${{sc.id}} · ${{f.id}} (${{f.t}})${{f.shot_size ? ' · ' + f.shot_size : ''}}`,
    `逗号口播：「${{f.clause}}」`,
    `动效 / 运镜：${{f.motion}}   |   跨幕出口：${{sc.transition_out}}`,
    f.img,
    `${{f.z_layers ? 'Z层级：' + f.z_layers + '   ·   ' : ''}}${{f.props ? '视觉道具：' + f.props + '   ·   ' : ''}}${{f.dof ? '景深：' + f.dof : ''}}   ${{f.ip ? '·   IP：' + f.ip : ''}}`
  );
}}
function closeModal() {{ document.getElementById('modalBg').classList.remove('open'); }}
</script>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser(description="Build Visual-First full-screen browser storyboard HTML (v6.1.0).")
    ap.add_argument("--spec", required=True, help="JSON manifest describing Step 1 blueprint or Step 2 real visuals")
    ap.add_argument("--out", required=True, help="Output self-contained HTML path")
    ap.add_argument("--thumb-w", type=int, default=840, help="Thumbnail width px (default 840 for crisp full-screen browser view)")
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
