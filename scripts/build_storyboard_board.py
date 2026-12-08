#!/usr/bin/env python3
"""Stage 2 Static Keyframe Storyboard Board Generator (v5.0.0 — Figma/AE Scene-Row × Keyframe Matrix).

Renders a self-contained, interactive HTML storyboard board BEFORE rendering a single second of video:
  - Horizontal Scene Rows bounded by transitions (covers BOTH 3D Blender `--mode stills` AND 2.5D Chrome keyframes)
  - External Figma artboard label bars ABOVE each thumbnail (zero pixel overlap on artwork)
  - Exact motion/camera terminology (`snappy_station_whip`, `in-out circ`, `match cut`, `rack focus`, `IP push`)
  - One-click `390px` Smartphone Legibility Audit toggle + Click-to-Zoom Lightbox inspector
  - Automatic 3D Sightline Raycast status badge + 2.5D Anti-Card-Spam ratio badge

Usage:
  python3 scripts/build_storyboard_board.py --spec storyboard_spec.json --out build/storyboard_board.html
"""
from __future__ import annotations

import argparse
import base64
import io
import json
from pathlib import Path
from PIL import Image


def encode_thumb(img_path: Path, max_w: int = 560, quality: int = 82) -> str:
    im = Image.open(img_path).convert("RGB")
    if im.width > max_w:
        th = max(1, int(round(im.height * (max_w / float(im.width)))))
        im = im.resize((max_w, th), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=quality, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_storyboard_html(spec: dict, base_dir: Path, thumb_w: int = 560) -> str:
    title = spec.get("title", "Stage 2 · 静态关键帧故事板")
    subtitle = spec.get("subtitle", "按转场分行 × 逗号关键帧矩阵（点击放大 · 一键切 390px 手机实看）")
    accent_hex = spec.get("accent_hex", "#F25114")
    swatches = spec.get("swatches", ["#ECECEB", "#08090C", "#C8C3B9", accent_hex])
    badges = spec.get("badges", [])
    scenes_out = []
    total_kf = 0

    for sc in spec.get("scenes", []):
        frames_out = []
        for fr in sc.get("frames", []):
            total_kf += 1
            raw_img = str(fr.get("image", ""))
            if raw_img.startswith("data:"):
                img_uri = raw_img
            else:
                p = Path(raw_img)
                if not p.is_absolute():
                    p = base_dir / p
                img_uri = encode_thumb(p, max_w=thumb_w)
            frames_out.append({
                "id": fr.get("id", f"KF {total_kf:02d}"),
                "t": fr.get("t", "00.0s"),
                "img": img_uri,
                "clause": fr.get("clause", ""),
                "motion": fr.get("motion", ""),
                "dof": fr.get("dof", ""),
                "ip": fr.get("ip", ""),
            })
        scenes_out.append({
            "id": sc.get("id", f"SCENE {len(scenes_out) + 1:02d}"),
            "accent_tag": sc.get("tag", sc.get("kind", "SCENE")),
            "title": sc.get("title", ""),
            "time": sc.get("time", ""),
            "transition_out": sc.get("transition_out", "8f Optical Whip →"),
            "summary": sc.get("summary", ""),
            "sightline": sc.get("sightline", ""),
            "frames": frames_out,
        })

    swatch_html = "".join(
        f'<i class="swatch" style="background:{c}" title="{c}"></i>' for c in swatches
    )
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
    font-family: var(--font-sans, -apple-system, BlinkMacSystemFont, "PingFang SC", sans-serif);
    color: var(--foreground, #eef0f4);
    line-height: 1.4;
  }}
  .sb-wrap {{ display: flex; flex-direction: column; gap: 14px; width: 100%; }}
  .sb-header {{
    background: var(--card, #14171f);
    border: 1px solid var(--border, rgba(255,255,255,0.12));
    border-radius: var(--radius, 10px);
    padding: 12px 14px;
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
  }}
  .sb-title-block {{ display: flex; flex-direction: column; gap: 4px; }}
  .sb-kicker {{ font-family: var(--font-mono, ui-monospace, monospace); font-size: 11px; letter-spacing: 0.08em; color: {accent_hex}; font-weight: 600; }}
  .sb-h1 {{ font-size: 15px; font-weight: 700; color: var(--foreground, #fff); }}
  .sb-meta {{ font-size: 12px; color: var(--muted-foreground, #9aa1ae); display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }}
  .swatch-row {{ display: inline-flex; align-items: center; gap: 5px; }}
  .swatch {{ width: 11px; height: 11px; border-radius: 3px; border: 1px solid rgba(255,255,255,0.22); display: inline-block; }}
  .sb-controls {{ display: flex; gap: 6px; align-items: center; }}
  .sb-btn {{
    appearance: none; border: 1px solid var(--border, rgba(255,255,255,0.16));
    background: var(--secondary, #1e222d); color: var(--foreground, #eef0f4);
    font-size: 12px; font-weight: 600; padding: 6px 11px; border-radius: 7px; cursor: pointer;
    transition: all 0.16s ease;
  }}
  .sb-btn.active {{ background: {accent_hex}; border-color: {accent_hex}; color: #fff; }}
  .scene-row {{
    background: var(--card, #14171f);
    border: 1px solid var(--border, rgba(255,255,255,0.10));
    border-radius: var(--radius, 10px);
    padding: 12px; display: flex; flex-direction: column; gap: 9px;
  }}
  .scene-head {{
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px;
    padding-bottom: 8px; border-bottom: 1px solid var(--border, rgba(255,255,255,0.08));
  }}
  .scene-left {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
  .pill-id {{
    font-family: var(--font-mono, monospace); font-size: 11px; font-weight: 700; padding: 2px 7px;
    border-radius: 5px; background: color-mix(in srgb, {accent_hex} 18%, transparent); color: {accent_hex}; border: 1px solid color-mix(in srgb, {accent_hex} 40%, transparent);
  }}
  .pill-kind {{
    font-size: 11px; font-weight: 600; padding: 2px 7px; border-radius: 5px;
    background: var(--secondary, rgba(255,255,255,0.07)); color: var(--foreground, #d8dce4);
  }}
  .pill-ok {{
    font-family: var(--font-mono, monospace); font-size: 10px; padding: 2px 6px; border-radius: 5px;
    background: rgba(34, 197, 94, 0.15); color: #4ade80; border: 1px solid rgba(34, 197, 94, 0.35);
  }}
  .scene-name {{ font-size: 13.5px; font-weight: 700; }}
  .scene-time {{ font-family: var(--font-mono, monospace); font-size: 11px; color: var(--muted-foreground, #9aa1ae); }}
  .trans-badge {{
    font-family: var(--font-mono, monospace); font-size: 11px; padding: 2px 8px; border-radius: 99px;
    border: 1px dashed {accent_hex}; color: {accent_hex}; white-space: nowrap;
  }}
  .scene-sub {{ font-size: 11.5px; color: var(--muted-foreground, #9aa1ae); margin-top: -3px; }}
  .kf-strip {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 8px; align-items: start; }}
  .sb-wrap.phone-mode .kf-strip {{ display: flex; overflow-x: auto; gap: 12px; padding-bottom: 4px; }}
  .kf-card {{
    background: var(--secondary, #1a1e28); border: 1px solid var(--border, rgba(255,255,255,0.09));
    border-radius: 8px; overflow: hidden; cursor: pointer;
    transition: border-color 0.15s ease, transform 0.15s ease; display: flex; flex-direction: column;
  }}
  .sb-wrap.phone-mode .kf-card {{ flex: 0 0 390px; max-width: 100%; border: 2px solid {accent_hex}; }}
  .kf-card:hover {{ border-color: {accent_hex}; transform: translateY(-1px); }}
  .kf-bar {{
    display: flex; justify-content: space-between; align-items: center;
    padding: 4px 7px; background: rgba(0, 0, 0, 0.25);
    border-bottom: 1px solid var(--border, rgba(255,255,255,0.07));
    font-family: var(--font-mono, monospace); font-size: 10px; color: var(--muted-foreground, #9aa1ae);
  }}
  .kf-bar b {{ color: var(--foreground, #eef0f4); font-weight: 700; }}
  .kf-img-box {{ width: 100%; aspect-ratio: 16 / 9; background: #08090c; overflow: hidden; }}
  .kf-img-box img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .kf-body {{ padding: 7px 8px 8px; display: flex; flex-direction: column; gap: 3px; }}
  .kf-clause {{ font-size: 11.5px; font-weight: 650; color: var(--foreground, #f2f4f8); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .kf-motion {{ font-family: var(--font-mono, monospace); font-size: 10px; color: {accent_hex}; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .kf-tags {{ font-size: 10px; color: var(--muted-foreground, #8e96a6); line-height: 1.3; }}
  .modal-bg {{
    display: none; position: fixed; inset: 0; background: rgba(6, 7, 10, 0.86);
    z-index: 99; align-items: center; justify-content: center; padding: 16px;
  }}
  .modal-bg.open {{ display: flex; }}
  .modal-box {{
    width: 100%; max-width: 680px; background: var(--card, #14171f);
    border: 1px solid {accent_hex}; border-radius: 12px; overflow: hidden;
  }}
  .modal-box img {{ width: 100%; display: block; aspect-ratio: 16 / 9; object-fit: cover; }}
  .modal-info {{ padding: 12px 14px; display: flex; flex-direction: column; gap: 6px; }}
  .modal-top {{ display: flex; justify-content: space-between; align-items: center; }}
  .modal-close {{
    border: 1px solid var(--border, rgba(255,255,255,0.2)); background: var(--secondary, #1e222d);
    color: var(--foreground, #fff); font-size: 12px; padding: 3px 9px; border-radius: 6px; cursor: pointer;
  }}
  @media (max-width: 560px) {{ .kf-strip {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
</style>
</head>
<body>
<div class="sb-wrap" id="sbWrap">
  <div class="sb-header">
    <div class="sb-title-block">
      <div class="sb-kicker">STAGE 2 · STATIC KEYFRAME STORYBOARD GATE</div>
      <div class="sb-h1">{title}</div>
      <div class="sb-meta">
        <span>{len(scenes_out)} 场景 · {total_kf} 关键帧</span>
        <span class="swatch-row">色板: {swatch_html}</span>
        {extra_meta}
      </div>
    </div>
    <div class="sb-controls">
      <button class="sb-btn active" id="btnGrid" onclick="setMode('grid')">故事板全景</button>
      <button class="sb-btn" id="btnPhone" onclick="setMode('phone')">390px 手机实看</button>
    </div>
  </div>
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
const SCENES = {json.dumps(scenes_out, ensure_ascii=False)};
const root = document.getElementById('rowsRoot');
SCENES.forEach((sc, si) => {{
  const row = document.createElement('section');
  row.className = 'scene-row';
  const cols = Math.min(4, Math.max(2, sc.frames.length));
  row.innerHTML = `
    <div class="scene-head">
      <div class="scene-left">
        <span class="pill-id">${{sc.id}}</span>
        <span class="pill-kind">${{sc.accent_tag}}</span>
        <span class="scene-name">${{sc.title}}</span>
        <span class="scene-time">${{sc.time}}</span>
        ${{sc.sightline ? `<span class="pill-ok">${{sc.sightline}}</span>` : ''}}
      </div>
      <span class="trans-badge">转场出口: ${{sc.transition_out}}</span>
    </div>
    ${{sc.summary ? `<div class="scene-sub">${{sc.summary}}</div>` : ''}}
    <div class="kf-strip" style="grid-template-columns: repeat(${{cols}}, minmax(0, 1fr));">
      ${{sc.frames.map((f, fi) => `
        <article class="kf-card" onclick="openModal(${{si}}, ${{fi}})">
          <div class="kf-bar"><b>${{f.id}}</b><span>${{f.t}}</span></div>
          <div class="kf-img-box"><img src="${{f.img}}" alt="${{f.id}}" /></div>
          <div class="kf-body">
            <div class="kf-clause">${{f.clause}}</div>
            <div class="kf-motion">↗ ${{f.motion}}</div>
            <div class="kf-tags">${{f.dof ? '景深: ' + f.dof + '<br/>' : ''}}${{f.ip ? 'IP: ' + f.ip : ''}}</div>
          </div>
        </article>
      `).join('')}}
    </div>
  `;
  root.appendChild(row);
}});
function setMode(m) {{
  const wrap = document.getElementById('sbWrap');
  wrap.classList.toggle('phone-mode', m === 'phone');
  document.getElementById('btnGrid').classList.toggle('active', m === 'grid');
  document.getElementById('btnPhone').classList.toggle('active', m === 'phone');
}}
function openModal(si, fi) {{
  const sc = SCENES[si], f = sc.frames[fi];
  document.getElementById('mImg').src = f.img;
  document.getElementById('mMeta').textContent = `${{sc.id}} · ${{f.id}} (${{f.t}}) · ${{sc.accent_tag}}`;
  document.getElementById('mClause').textContent = `逗号口播：「${{f.clause}}」`;
  document.getElementById('mMotion').textContent = `动效 / 运镜：${{f.motion}}   |   本幕出口：${{sc.transition_out}}`;
  document.getElementById('mDetail').textContent = `${{f.dof ? '空间景深：' + f.dof : ''}}   ${{f.ip ? '·   IP 调度：' + f.ip : ''}}`;
  document.getElementById('modalBg').classList.add('open');
}}
function closeModal() {{ document.getElementById('modalBg').classList.remove('open'); }}
</script>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser(description="Build Stage 2 interactive static keyframe storyboard HTML.")
    ap.add_argument("--spec", required=True, help="JSON manifest describing scenes and keyframe image paths")
    ap.add_argument("--out", required=True, help="Output self-contained HTML path")
    ap.add_argument("--thumb-w", type=int, default=560)
    args = ap.parse_args()

    spec_path = Path(args.spec)
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    html = build_storyboard_html(spec, base_dir=spec_path.parent, thumb_w=args.thumb_w)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html, encoding="utf-8")
    print(f"STORYBOARD_BOARD_READY: {out_path} ({out_path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
