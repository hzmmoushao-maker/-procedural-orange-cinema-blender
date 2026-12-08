#!/usr/bin/env python3
"""Stage 2 Full-Screen Browser Static Keyframe Storyboard Board Generator (v6.0.0 — 4-Scene Early-Gate Architecture).

Renders a spacious, full-screen browser-ready HTML storyboard BEFORE expensive 3D modeling or full video rendering:
  - Designed for FULL-SCREEN desktop browser review (`max-width: 1680px`, crisp typography, `--open` flag)
    AND inline preview (`390px` Smartphone Legibility toggle + Click-to-Zoom Lightbox)!
  - 4 Color-Coded Scene Families (immediately distinguishable at a glance!):
      1. `2d_paper`   — Light Silver-Grey Paper 2.5D (Same-color ONE-TAKE camera badge — ZERO PPT page swaps!)
      2. `2d_noir`    — Deep Matte Black Noir 2.5D (Same-color ONE-TAKE camera badge — ZERO PPT page swaps!)
      3. `3d_plan`    — Early 3D Modeling Blueprint Marker Card (approve BEFORE spending Blender modeling tokens!)
      4. `video_real` / `video_ai` — Real Footage (`yt-dlp` / local drop-in) & Gemini Ultra Flow / Omni 1.2 Flash
         AI Video Cards with ONE-CLICK COPYABLE PROMPTS + exact drop-in paths (`assets/video_real/` & `assets/video_ai/`)!
  - Top 9-Point Pro Animation Standards Panel (`production_standards`) + Custom IP 4-State Lip-Sync Strip (`custom_ip`)
    + 2D Visual Props Strip (`props_2d`) + Highlighted `0–10s` Hook Row (`is_hook: true`)!

Usage:
  python3 scripts/build_storyboard_board.py --spec build/storyboard_spec.json --out build/storyboard_board.html [--open]
"""
from __future__ import annotations

import argparse
import base64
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
    if not p.exists():
        return ""
    return encode_thumb(p, max_w=max_w)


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


def build_storyboard_html(spec: dict, base_dir: Path, thumb_w: int = 840, html_abs_path: str = "") -> str:
    title = spec.get("title", "Stage 2 · 浏览器全屏静态分镜故事板")
    accent_hex = spec.get("accent_hex", "#F25114")
    swatches = spec.get("swatches", ["#ECECEB", "#08090C", "#C8C3B9", accent_hex])
    badges = spec.get("badges", [])
    standards = spec.get("production_standards", [])  # Active subset of 9 pro animation standards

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
                "img": _resolve_img(str(po.get("image", "")), base_dir, max_w=420),
            })
        qa_uri = _resolve_img(str(custom_ip_raw.get("qa_lipsync_image", "")), base_dir, max_w=880)
        if poses_out or qa_uri:
            custom_ip_out = {
                "summary": custom_ip_raw.get("summary", "本片按文案新生成的定制 IP 动作与自动 4 态口型校准复核（点击放大）"),
                "poses": poses_out,
                "qa_lipsync_img": qa_uri,
            }

    # Optional 2D Visual Props inventory (anti-pure-text verification!)
    props_out = []
    for pr in spec.get("props_2d", []):
        props_out.append({
            "name": pr.get("name", "prop"),
            "role": pr.get("role", ""),
            "layer": pr.get("layer", "mid"),
            "img": _resolve_img(str(pr.get("image", "")), base_dir, max_w=360),
        })

    scenes_out = []
    total_kf = 0
    for sc in spec.get("scenes", []):
        st = _infer_scene_type(sc)
        frames_out = []
        for fr in sc.get("frames", []):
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
        scenes_out.append({
            "id": sc.get("id", f"SCENE {len(scenes_out) + 1:02d}"),
            "scene_type": st,
            "accent_tag": sc.get("tag", sc.get("kind", st.upper())),
            "is_hook": bool(sc.get("is_hook", False)),
            "title": sc.get("title", ""),
            "time": sc.get("time", ""),
            "camera_continuity": sc.get("camera_continuity", ""),
            "transition_out": sc.get("transition_out", "Cross-Scene Mask / Match Cut →"),
            "summary": sc.get("summary", ""),
            "sightline": sc.get("sightline", ""),
            # Early 3D Modeling Blueprint fields (when scene_type == '3d_plan')
            "plan_3d": sc.get("plan_3d") or None,
            # Video Background Scene fields (when scene_type in ('video_real', 'video_ai'))
            "video_plan": sc.get("video_plan") or None,
            "frames": frames_out,
        })

    swatch_html = "".join(f'<i class="swatch" style="background:{c}" title="{c}"></i>' for c in swatches)
    extra_meta = "".join(f"<span>{b}</span>" for b in badges)

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{title}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: var(--font-sans, -apple-system, BlinkMacSystemFont, "PingFang SC", "Helvetica Neue", sans-serif);
    color: var(--foreground, #eef0f4);
    background: var(--background, #0b0d12);
    line-height: 1.45;
    padding: 16px 20px 40px;
  }}
  .sb-wrap {{
    max-width: 1680px;
    margin: 0 auto;
    display: flex; flex-direction: column; gap: 16px; width: 100%;
  }}
  .sb-header {{
    background: var(--card, #141821);
    border: 1px solid var(--border, rgba(255,255,255,0.12));
    border-radius: var(--radius, 12px);
    padding: 16px 18px;
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px;
  }}
  .sb-title-block {{ display: flex; flex-direction: column; gap: 5px; }}
  .sb-kicker {{ font-family: var(--font-mono, ui-monospace, monospace); font-size: 11.5px; letter-spacing: 0.08em; color: {accent_hex}; font-weight: 700; }}
  .sb-h1 {{ font-size: 19px; font-weight: 750; color: var(--foreground, #fff); }}
  .sb-meta {{ font-size: 12.5px; color: var(--muted-foreground, #9aa3b2); display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }}
  .swatch-row {{ display: inline-flex; align-items: center; gap: 5px; }}
  .swatch {{ width: 12px; height: 12px; border-radius: 3px; border: 1px solid rgba(255,255,255,0.25); display: inline-block; }}
  .sb-controls {{ display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }}
  .sb-btn {{
    appearance: none; border: 1px solid var(--border, rgba(255,255,255,0.16));
    background: var(--secondary, #1d2230); color: var(--foreground, #eef0f4);
    font-size: 12px; font-weight: 600; padding: 6px 12px; border-radius: 7px; cursor: pointer;
    transition: all 0.16s ease;
  }}
  .sb-btn:hover {{ border-color: {accent_hex}; }}
  .sb-btn.active {{ background: {accent_hex}; border-color: {accent_hex}; color: #fff; }}

  /* Top Production Standards & Legend Bar */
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

  /* Asset Strips (Custom IP + 2D Visual Props) */
  .asset-panel {{
    background: var(--card, #141821);
    border: 1px solid color-mix(in srgb, {accent_hex} 35%, var(--border, rgba(255,255,255,0.12)));
    border-radius: 10px;
    padding: 12px 14px; display: flex; flex-direction: column; gap: 9px;
  }}
  .ip-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 10px; align-items: stretch; }}
  .ip-tile {{
    background: var(--secondary, #1a1f2b); border: 1px solid var(--border, rgba(255,255,255,0.10));
    border-radius: 8px; overflow: hidden; cursor: pointer; display: flex; flex-direction: column;
  }}
  .ip-tile:hover {{ border-color: {accent_hex}; }}
  .ip-tile img {{ width: 100%; height: 116px; object-fit: contain; background: #ececeb; display: block; }}
  .ip-tile .ip-cap {{ padding: 6px 8px; font-size: 11px; color: var(--foreground, #eef0f4); }}
  .ip-tile .ip-cap span {{ display: block; font-family: var(--font-mono, monospace); font-size: 10px; color: {accent_hex}; }}

  /* 4-Scene Color-Coded Row Themes */
  .scene-row {{
    background: var(--card, #141821);
    border: 1px solid var(--border, rgba(255,255,255,0.10));
    border-left: 5px solid var(--border, rgba(255,255,255,0.2));
    border-radius: 11px;
    padding: 14px 16px; display: flex; flex-direction: column; gap: 11px;
  }}
  .scene-row.type-2d_paper {{ border-left-color: #E5E7EB; background: linear-gradient(180deg, rgba(236,236,235,0.06), rgba(20,24,33,0.98) 90px); }}
  .scene-row.type-2d_noir  {{ border-left-color: #60A5FA; background: linear-gradient(180deg, rgba(59,130,246,0.07), rgba(16,19,26,0.99) 90px); }}
  .scene-row.type-3d_plan, .scene-row.type-3d_rendered {{ border-left-color: #F59E0B; background: linear-gradient(180deg, rgba(245,158,11,0.08), rgba(20,24,33,0.98) 90px); }}
  .scene-row.type-video_real {{ border-left-color: #10B981; background: linear-gradient(180deg, rgba(16,185,129,0.08), rgba(20,24,33,0.98) 90px); }}
  .scene-row.type-video_ai {{ border-left-color: #C084FC; background: linear-gradient(180deg, rgba(192,132,252,0.09), rgba(20,24,33,0.98) 90px); }}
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
    font-family: var(--font-mono, monospace); font-size: 11px; font-weight: 700; padding: 3px 8px;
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
  .scene-name {{ font-size: 15px; font-weight: 750; }}
  .scene-time {{ font-family: var(--font-mono, monospace); font-size: 11.5px; color: #9aa3b2; }}
  .trans-badge {{
    font-family: var(--font-mono, monospace); font-size: 11.5px; padding: 3px 10px; border-radius: 99px;
    border: 1px dashed {accent_hex}; color: {accent_hex}; white-space: nowrap;
  }}
  .scene-sub {{ font-size: 12.5px; color: #a7b0bf; }}

  /* Early 3D Modeling Blueprint Marker Card & Video Background Card */
  .blueprint-box {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 10px;
    background: rgba(0, 0, 0, 0.24); border: 1px dashed rgba(255,255,255,0.22);
    border-radius: 9px; padding: 12px 14px;
  }}
  .bp-item {{ display: flex; flex-direction: column; gap: 4px; }}
  .bp-k {{ font-family: var(--font-mono, monospace); font-size: 10.5px; color: #9aa3b2; text-transform: uppercase; letter-spacing: 0.06em; }}
  .bp-v {{ font-size: 13px; color: #f1f4f9; }}
  .prompt-box {{
    grid-column: 1 / -1;
    background: #0d1018; border: 1px solid rgba(192,132,252,0.40); border-radius: 8px;
    padding: 10px 12px; display: flex; flex-direction: column; gap: 7px;
  }}
  .prompt-top {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
  .prompt-code {{
    font-family: var(--font-mono, monospace); font-size: 12px; color: #e9d5ff;
    white-space: pre-wrap; word-break: break-word; line-height: 1.5;
  }}
  .copy-btn {{
    appearance: none; border: 1px solid rgba(192,132,252,0.6); background: rgba(192,132,252,0.16);
    color: #f3e8ff; font-size: 11.5px; font-weight: 600; padding: 4px 10px; border-radius: 6px; cursor: pointer;
  }}
  .copy-btn:hover {{ background: rgba(192,132,252,0.32); }}

  /* Spacious Keyframe Grid */
  .kf-strip {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(310px, 1fr)); gap: 12px; align-items: start; }}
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
    padding: 16px; text-align: center; font-family: var(--font-mono, monospace);
    font-size: 12px; color: #9aa3b2; line-height: 1.5;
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
  .modal-box img {{ width: 100%; max-height: 70vh; display: block; object-fit: contain; background: #08090c; }}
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
    <div class="sb-title-block">
      <div class="sb-kicker">STAGE 2 · 4-SCENE EARLY STORYBOARD GATE (v6.0.0 — 浏览器全屏审片版)</div>
      <div class="sb-h1">{title}</div>
      <div class="sb-meta">
        <span>{len(scenes_out)} 场景 · {total_kf} 关键帧/分镜卡</span>
        <span class="swatch-row">色板: {swatch_html}</span>
        {extra_meta}
      </div>
    </div>
    <div class="sb-controls">
      <button class="sb-btn active" data-filter="all" onclick="setFilter('all', this)">全部场景</button>
      <button class="sb-btn" data-filter="2d_paper" onclick="setFilter('2d_paper', this)">浅色 2D</button>
      <button class="sb-btn" data-filter="2d_noir" onclick="setFilter('2d_noir', this)">深色 2D</button>
      <button class="sb-btn" data-filter="3d" onclick="setFilter('3d', this)">3D 建模</button>
      <button class="sb-btn" data-filter="video" onclick="setFilter('video', this)">视频背景</button>
      <button class="sb-btn" id="btnPhone" onclick="togglePhone()">390px 手机实看</button>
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
const STANDARDS = {json.dumps(standards, ensure_ascii=False)};
const CUSTOM_IP = {json.dumps(custom_ip_out, ensure_ascii=False)};
const PROPS_2D = {json.dumps(props_out, ensure_ascii=False)};
const SCENES = {json.dumps(scenes_out, ensure_ascii=False)};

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
          ? `<span class="std-chip">${{s}}</span>`
          : `<span class="std-chip"><b>${{s.category || ''}}</b>${{s.detail || ''}}</span>`
      ).join('')}}</div>
    </section>
  `;
}}

if (CUSTOM_IP) {{
  const ipRoot = document.getElementById('ipRoot');
  let tiles = (CUSTOM_IP.poses || []).map((p, idx) => `
    <div class="ip-tile" onclick="openIpModal(${{idx}})">
      ${{p.img ? `<img src="${{p.img}}" alt="${{p.name}}" />` : '<div class="kf-placeholder">Custom Pose</div>'}}
      <div class="ip-cap"><b>${{p.name}}</b><span>${{p.mouth}}</span></div>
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
        <span class="pill-ok">${{(CUSTOM_IP.poses || []).length}} 个新生成姿势 · 4 态口型就绪</span>
      </div>
      <div class="scene-sub">${{CUSTOM_IP.summary || ''}}</div>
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
          ${{p.img ? `<img src="${{p.img}}" alt="${{p.name}}" />` : `<div class="kf-placeholder">${{p.name}}</div>`}}
          <div class="ip-cap"><b>${{p.name}}</b><span>${{p.layer}} · ${{p.role}}</span></div>
        </div>
      `).join('')}}</div>
    </section>
  `;
}}

const TYPE_META = {{
  '2d_paper':    {{ label: '2.5D 浅色场景 · PAPER', cls: 't-paper', cam: '同色系一镜到底 · 景别推拉/视差（禁止切页）' }},
  '2d_noir':     {{ label: '2.5D 深色场景 · NOIR',  cls: 't-noir',  cam: '同色系一镜到底 · 景别推拉/视差（禁止切页）' }},
  '3d_plan':     {{ label: '3D 建模规划卡（审批后建模）', cls: 't-3d', cam: 'Stage 2 仅占位确认 · 省 Token 不提前建模' }},
  '3d_rendered': {{ label: '3D 微体素实景',          cls: 't-3d',    cam: 'Blender 3D 连续一镜到底 · 0 遮挡射线通过' }},
  'video_real':  {{ label: '视频场景 · 真实素材 (yt-dlp/本地)', cls: 't-vreal', cam: '真实视频底图 + 上层 2D 动态排版叠字' }},
  'video_ai':    {{ label: '视频场景 · Flow AI 生成视频',      cls: 't-vai',   cam: 'Omni 1.2 Flash / Veo 生成底图 + 2D 排版/IP' }},
}};

const root = document.getElementById('rowsRoot');
SCENES.forEach((sc, si) => {{
  const tm = TYPE_META[sc.scene_type] || TYPE_META['2d_noir'];
  const row = document.createElement('section');
  row.className = `scene-row type-${{sc.scene_type}}${{sc.is_hook ? ' hook-row' : ''}}`;
  row.dataset.sceneType = sc.scene_type;

  let blueprintHtml = '';
  if (sc.plan_3d) {{
    const p = sc.plan_3d;
    blueprintHtml = `
      <div class="blueprint-box">
        <div class="bp-item"><div class="bp-k">3D 空间世界与材质</div><div class="bp-v">${{p.world || ''}}</div></div>
        <div class="bp-item"><div class="bp-k">核心物理道具与因果动作</div><div class="bp-v">${{p.props || ''}}</div></div>
        <div class="bp-item"><div class="bp-k">镜头景别与运镜轨迹</div><div class="bp-v">${{p.camera || ''}}</div></div>
        <div class="bp-item"><div class="bp-k">Stage 2 状态</div><div class="bp-v">✅ 仅规划占位，等你审批故事板后立即启动 Blender 3D 建模</div></div>
      </div>
    `;
  }}
  if (sc.video_plan) {{
    const v = sc.video_plan;
    const promptId = `prompt_${{si}}`;
    blueprintHtml += `
      <div class="blueprint-box">
        <div class="bp-item"><div class="bp-k">视频来源方式</div><div class="bp-v">${{v.source_mode || sc.scene_type}}</div></div>
        <div class="bp-item"><div class="bp-k">素材投放/抓取路径</div><div class="bp-v"><code>${{v.target_path || 'assets/video_real/clip_01.mp4'}}</code></div></div>
        <div class="bp-item"><div class="bp-k">检索词 / 参考链接 / 时长</div><div class="bp-v">${{v.query_or_url || v.duration || ''}}</div></div>
        <div class="bp-item"><div class="bp-k">上层 2D 排版与叠字设计</div><div class="bp-v">${{v.overlay_2d || ''}}</div></div>
        ${{v.flow_prompt ? `
          <div class="prompt-box">
            <div class="prompt-top">
              <span class="bp-k" style="color:#d8b4fe;">Flow / Omni 1.2 Flash 可直接复制视频提示词 ${{v.ref_image ? '· 参考图: ' + v.ref_image : ''}}</span>
              <button class="copy-btn" onclick="copyPrompt('${{promptId}}', this)">📋 复制提示词</button>
            </div>
            <div class="prompt-code" id="${{promptId}}">${{v.flow_prompt}}</div>
          </div>
        ` : ''}}
      </div>
    `;
  }}

  const kfHtml = sc.frames.length ? `
    <div class="kf-strip">
      ${{sc.frames.map((f, fi) => `
        <article class="kf-card" onclick="openModal(${{si}}, ${{fi}})">
          <div class="kf-bar">
            <b>${{f.id}}</b>
            ${{f.shot_size ? `<span class="kf-shot">${{f.shot_size}}</span>` : ''}}
            <span>${{f.t}}</span>
          </div>
          <div class="kf-img-box">
            ${{f.img ? `<img src="${{f.img}}" alt="${{f.id}}" />` : `<div class="kf-placeholder">[${{tm.label}}]<br/>${{f.clause || f.id}}</div>`}}
          </div>
          <div class="kf-body">
            <div class="kf-clause">${{f.clause}}</div>
            <div class="kf-motion">↗ ${{f.motion}}</div>
            ${{f.z_layers ? `<div class="kf-z">Z: ${{f.z_layers}}</div>` : ''}}
            ${{f.props ? `<div class="kf-props">道具: ${{f.props}}</div>` : ''}}
            <div class="kf-tags">${{f.dof ? '景深: ' + f.dof + '<br/>' : ''}}${{f.ip ? 'IP: ' + f.ip : ''}}</div>
          </div>
        </article>
      `).join('')}}
    </div>
  ` : '';

  row.innerHTML = `
    <div class="scene-head">
      <div class="scene-left">
        ${{sc.is_hook ? '<span class="pill-hook">HOOK 0-10s · 首帧即动</span>' : ''}}
        <span class="pill-id">${{sc.id}}</span>
        <span class="pill-type ${{tm.cls}}">${{tm.label}}</span>
        <span class="scene-name">${{sc.title}}</span>
        <span class="scene-time">${{sc.time}}</span>
        <span class="pill-ok">${{sc.camera_continuity || tm.cam}}</span>
        ${{sc.sightline ? `<span class="pill-ok">${{sc.sightline}}</span>` : ''}}
      </div>
      <span class="trans-badge">跨幕出口: ${{sc.transition_out}}</span>
    </div>
    ${{sc.summary ? `<div class="scene-sub">${{sc.summary}}</div>` : ''}}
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
    ap = argparse.ArgumentParser(description="Build Stage 2 full-screen browser storyboard HTML (v6.0.0).")
    ap.add_argument("--spec", required=True, help="JSON manifest describing 4-scene plan, custom IP, props & keyframes")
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
