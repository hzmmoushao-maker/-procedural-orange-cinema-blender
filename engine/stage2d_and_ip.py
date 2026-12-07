"""Rich 6-Mode IP Compositor, 2D Screen/UI Texture Generators & Optical Whip Bridge (v2.0.0).

ZERO-PPT ARCHITECTURE:
  - Cheesy PowerPoint wipes (`iris_wipe`, `directional_wipe`) are REMOVED!
  - Use `draw_browser_card`, `draw_summary_card`, and `draw_pixel_grid_panel` to render
    razor-sharp 2D UI / document PNGs, then mount them INSIDE Blender's 3D camera space via
    `voxel_engine.place_2d_screen_in_3d()` so ONE real 3D camera flies continuously from
    3D world -> straight into 2D screen corridors -> straight back out into the next 3D world!
  - If two separately rendered Blender world files must meet, bridge them with
    `optical_whip_bridge()` (true motion-blurred camera whip-pan across 6-8 frames, never PPT!).
"""

import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw

from design_tokens import (
    ACCENTS,
    EMERGENCY_CRIMSON,
    SAFE_16X9,
    SURFACES,
    assert_glyphs_covered,
    hex_rgb,
    resolve_accent_rgb,
)
from pixel_cast_kit import (
    load_cn_font,
    load_en_font,
    load_hero_font,
    load_index_font,
    load_metric_font,
    load_mono_font,
    load_pill_font,
    load_prose_font,
)


def clamp01(x: float) -> float:
    return 0.0 if x <= 0.0 else (1.0 if x >= 1.0 else x)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def ease_expo(u: float, power: float = 4.2) -> float:
    u = clamp01(u)
    return 1.0 - (1.0 - u) ** power


def ease_sfs(u: float, steep: float = 3.6) -> float:
    u = clamp01(u)
    if u < 0.5:
        return 0.5 * ((2.0 * u) ** steep)
    return 1.0 - 0.5 * ((2.0 * (1.0 - u)) ** steep)


def ease_wave(u: float, overshoot: float = 0.075, freq: float = 1.9, decay: float = 6.0) -> float:
    u = clamp01(u)
    base = 1.0 - math.exp(-decay * u)
    ring = overshoot * math.exp(-decay * u) * math.sin(u * math.pi * 2.0 * freq)
    return 1.0 if u >= 0.995 else (base + ring)


class VideoTimelineReader:
    """Loads a rendered Blender MP4 (480p draft or 1080p master) and indexes by exact timestamp."""

    def __init__(self, video_path: Path, target_size: Tuple[int, int]):
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            raise FileNotFoundError(f"Cannot open video: {video_path}")
        self.src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        self.frames = []
        tw, th = target_size
        while True:
            ok, frm = cap.read()
            if not ok:
                break
            if (frm.shape[1], frm.shape[0]) != (tw, th):
                frm = cv2.resize(frm, (tw, th), interpolation=cv2.INTER_LINEAR)
            self.frames.append(frm)
        cap.release()
        if not self.frames:
            raise RuntimeError(f"Zero frames decoded from {video_path}")

    def at_time(self, local_t: float) -> np.ndarray:
        idx = int(round(max(0.0, local_t) * self.src_fps))
        idx = max(0, min(len(self.frames) - 1, idx))
        return self.frames[idx]


_FONTS = {}


def _f(key: str):
    if key not in _FONTS:
        sizes = {
            "tag_idx": (load_index_font, 40),
            "tag_hero": (load_hero_font, 36),
            "tag": (load_pill_font, 34),
            "cap": (load_pill_font, 38),
            "cap_en": (load_en_font, 20),
            "cnt_k": (load_mono_font, 15),
            "cnt_v": (load_metric_font, 72),
            "cnt_u": (load_hero_font, 30),
            "card_k": (load_mono_font, 15),
            "card_t": (load_hero_font, 38),
            "card_s": (load_prose_font, 22),
            "card_m": (load_mono_font, 18),
            "pix_sm": (load_mono_font, 16),
        }
        fn, sz = sizes[key]
        _FONTS[key] = fn(sz)
    return _FONTS[key]


# ---------------------------------------------------------------------------
# Rich 6-Mode Multi-Pose IP Host Compositor
# ---------------------------------------------------------------------------
class MultiPoseIPHost:
    def __init__(self, ip_dir: Path, target_height_1080: int = 540, bpm: float = 128.0):
        self.ip_dir = Path(ip_dir)
        self.target_h = target_height_1080
        self.bpm = bpm
        self.cache: Dict[str, Image.Image] = {}

    def get_pose(self, pose_name: str, flip: bool = False) -> Optional[Image.Image]:
        key = f"{pose_name}_{'f' if flip else 'n'}"
        if key in self.cache:
            return self.cache[key]
        fp = self.ip_dir / f"{pose_name}.png"
        if not fp.exists():
            return None
        im = Image.open(fp).convert("RGBA")
        bbox = im.getbbox()
        if bbox:
            im = im.crop(bbox)
        sc = self.target_h / float(max(1, im.height))
        im = im.resize((max(4, int(round(im.width * sc))), self.target_h), Image.Resampling.LANCZOS)
        if flip:
            im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        self.cache[key] = im
        return im

    def composite_rich(self, canvas_1080: Image.Image, cues: List[dict], t: float) -> Tuple[str, Tuple[int, int]]:
        cur = cues[0]
        for c in cues:
            if t >= float(c["t0"]):
                cur = c
        t0 = float(cur["t0"])
        mode = cur.get("mode", "corner")
        caption = cur.get("caption", "")
        if mode == "hidden":
            return caption, (960, 540)
        im = self.get_pose(cur["pose"], flip=bool(cur.get("flip", False)))
        if im is None:
            return caption, (960, 540)

        since = max(0.0, t - t0)
        su = clamp01(since / 0.20)
        pe = ease_wave(su, overshoot=0.075, freq=1.9, decay=6.4)
        sx = lerp(1.11, 1.0, pe)
        sy = lerp(0.89, 1.0, pe)
        enter_y = lerp(38.0, 0.0, ease_expo(su, 3.6))
        bpm_bob = math.sin(t * (self.bpm / 60.0) * math.pi * 2.0) * 4.5

        dur = max(0.15, float(cur.get("dur", 1.1)))
        mu = clamp01(since / dur)
        base_scale = float(cur.get("scale", 1.0))
        rot_deg = float(cur.get("rotate_deg", 0.0))
        y_off = float(cur.get("y_offset", 14.0))

        if mode == "center_stage":
            base_scale = float(cur.get("scale", 1.10))
            base_x = float(cur.get("x", 960.0)) - im.width * 0.5 * base_scale
            enter_y = lerp(85.0, 0.0, ease_wave(su, overshoot=0.09, freq=1.8, decay=5.8))
        elif mode == "slide_track":
            base_x = lerp(float(cur.get("x0", 80.0)), float(cur.get("x1", 1320.0)), ease_sfs(mu, 3.2))
            enter_y = 0.0
        elif mode == "scale_push":
            base_scale = lerp(float(cur.get("scale0", 0.96)), float(cur.get("scale1", 1.22)), ease_expo(mu, 3.4))
            base_x = float(cur.get("x", 80.0))
        elif mode == "peek_edge":
            base_x = float(cur.get("x", 540.0))
            enter_y = lerp(110.0, 0.0, ease_wave(su, overshoot=0.08, freq=1.7, decay=6.0))
            rot_deg = float(cur.get("rotate_deg", -14.0))
        elif mode == "recoil_dodge":
            base_x = float(cur.get("x", 80.0))
            dt = t - float(cur.get("impact_t", t0 + 0.15))
            if 0.0 <= dt < 0.72:
                k = math.sin(clamp01(dt / 0.15) * math.pi * 0.5) * math.exp(-max(0.0, dt - 0.13) * 5.4)
                base_x += float(cur.get("recoil_dx", -95.0)) * k
                rot_deg += float(cur.get("recoil_rot", -11.0)) * k
                base_scale *= (1.0 - 0.10 * k)
        else:
            base_x = float(cur.get("x", 64.0))

        nw = max(4, int(round(im.width * sx * base_scale)))
        nh = max(4, int(round(im.height * sy * base_scale)))
        # ALWAYS resize RGBA sprites via PIL LANCZOS (NEVER cv2.INTER_AREA which causes dark edge fringes!)
        spr = im.resize((nw, nh), Image.Resampling.LANCZOS)
        if abs(rot_deg) > 0.25:
            spr = spr.rotate(rot_deg, expand=True, resample=Image.Resampling.BICUBIC)

        px = int(round(base_x + (im.width * base_scale - spr.width) * 0.5))
        py = int(round(float(cur["top_y"]) + enter_y + bpm_bob * 0.6)) if "top_y" in cur else int(round(1080 - spr.height + y_off + enter_y + bpm_bob))

        tmp = Image.new("RGBA", canvas_1080.size, (0, 0, 0, 0))
        tmp.paste(spr, (px, py))
        canvas_1080.alpha_composite(tmp)

        head_xy = (int(px + spr.width * 0.5), int(max(90, py + spr.height * 0.14)))
        vfx = cur.get("vfx")
        if vfx:
            draw_ip_emotion_vfx(
                canvas_1080,
                fx_kind=vfx.get("kind", "shock"),
                anchor_xy=(head_xy[0] + int(vfx.get("dx", 120)), head_xy[1] + int(vfx.get("dy", -20))),
                t=t, t0=t0 + float(vfx.get("dt", 0.05)), dur=float(vfx.get("dur", 1.2)), text=vfx.get("text", ""),
            )
        return caption, head_xy


def draw_ip_emotion_vfx(canvas: Image.Image, fx_kind: str, anchor_xy: Tuple[int, int],
                        t: float, t0: float, dur: float = 1.2, text: str = ""):
    if not (t0 <= t <= t0 + dur):
        return
    u = clamp01((t - t0) / 0.20)
    alpha = min(clamp01(u * 4.0), clamp01((t0 + dur - t) / 0.18))
    if alpha <= 0.02:
        return

    ax, ay = anchor_xy
    sc = lerp(0.55, 1.0, ease_wave(u, overshoot=0.14, freq=1.8, decay=5.5))
    im = Image.new("RGBA", (180, 120), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    if fx_kind == "shock":
        d.polygon([(36, 18), (64, 18), (58, 72), (42, 72)], fill=(232, 85, 30, 255), outline=(22, 18, 18, 255))
        d.rectangle([41, 82, 59, 100], fill=(232, 85, 30, 255), outline=(22, 18, 18, 255), width=3)
        d.text((112, 58), "?", fill=(232, 184, 76, 255), font=_f("cnt_v"), anchor="mm", stroke_width=5, stroke_fill=(22, 18, 18, 255))
    elif fx_kind == "idea":
        cx, cy = 90, 62
        for ang in (-140, -105, -75, -40, 0, 180):
            rad = math.radians(ang)
            d.line([(cx + math.cos(rad) * 34, cy + math.sin(rad) * 34),
                    (cx + math.cos(rad) * 48, cy + math.sin(rad) * 48)], fill=(235, 190, 72, 255), width=6)
        d.ellipse([cx - 24, cy - 26, cx + 24, cy + 20], fill=(242, 206, 98, 255), outline=(28, 22, 20, 255), width=5)
        d.rectangle([cx - 12, cy + 18, cx + 12, cy + 32], fill=(168, 178, 198, 255), outline=(28, 22, 20, 255), width=4)
    elif fx_kind == "sweat":
        cx, cy = 90, 42 + int((t - t0) * 38.0) % 28
        d.polygon([(cx, cy - 26), (cx + 18, cy + 6), (cx, cy + 24), (cx - 18, cy + 6)],
                  fill=(108, 188, 222, 255), outline=(26, 32, 48, 255))
        d.rectangle([cx - 6, cy - 4, cx - 1, cy + 6], fill=(245, 248, 252, 255))
    elif fx_kind == "anger":
        cx, cy = 90, 60
        for dx, dy in [(-14, -14), (14, -14), (-14, 14), (14, 14)]:
            d.line([(cx + dx, cy + dy // 2), (cx + dx // 2, cy + dy // 2), (cx + dx // 2, cy + dy)],
                   fill=(220, 56, 56, 255), width=7)
    elif fx_kind == "sparkle":
        for (sx, sy, sr) in [(60, 56, 22), (118, 36, 15), (126, 82, 12)]:
            p = sr * (0.85 + 0.25 * math.sin(t * 14.0 + sx))
            d.polygon([(sx, sy - p), (sx + p * 0.28, sy - p * 0.28), (sx + p, sy), (sx + p * 0.28, sy + p * 0.28),
                       (sx, sy + p), (sx - p * 0.28, sy + p * 0.28), (sx - p, sy), (sx - p * 0.28, sy - p * 0.28)],
                      fill=(235, 192, 78, 255), outline=(28, 22, 20, 255))
    elif fx_kind == "speech" and text:
        tb = d.textbbox((0, 0), text, font=_f("card_s"))
        bw, bh = max(120, tb[2] - tb[0] + 38), tb[3] - tb[1] + 28
        im = Image.new("RGBA", (bw + 14, bh + 22), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle([6, 6, bw + 6, bh + 6], fill=(16, 18, 26, 120))
        d.rectangle([0, 0, bw, bh], fill=(246, 241, 232, 255), outline=(24, 22, 24, 255), width=4)
        d.polygon([(22, bh - 2), (38, bh - 2), (18, bh + 18)], fill=(246, 241, 232, 255), outline=(24, 22, 24, 255))
        d.text((bw // 2, bh // 2), text, fill=(24, 26, 36, 255), font=_f("card_s"), anchor="mm")

    if abs(sc - 1.0) > 0.01:
        im = im.resize((max(4, int(im.width * sc)), max(4, int(im.height * sc))), Image.Resampling.BILINEAR)
    if alpha < 0.99:
        im.putalpha(im.split()[3].point(lambda p: int(p * alpha)))
    tmp = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    tmp.paste(im, (int(ax - im.width // 2), int(ay - im.height // 2)))
    canvas.alpha_composite(tmp)


def composite_depth_sandwich(bg_layer: Image.Image, ip_draw_fn, fg_occluder: Image.Image) -> Image.Image:
    out = bg_layer.convert("RGBA").copy()
    ip_draw_fn(out)
    out.alpha_composite(fg_occluder.convert("RGBA"))
    return out


# ---------------------------------------------------------------------------
# Editorial Monochrome Overlays: Frameless Section Tag, Metric Counter & Cinema Subtitle
# (ZERO clunky thick black boxes, ZERO yellow/gold, switchable orange/klein accent!)
# ---------------------------------------------------------------------------
def draw_frameless_tag(
    canvas: Image.Image,
    text: str,
    x: int = 72,
    y: int = 44,
    t: float = 0.0,
    t0: float = 0.0,
    t1: float = 999.0,
    index_str: str = "01.",
    surface: str = "noir",
    accent="orange",
    align: str = "left",
    backdrop_veil: bool = False,
):
    """Sculpted editorial section marker: Cochin Italic `01.` + HouZunSongTi label.
    - On clean 2.5D canvases (`backdrop_veil=False`, default): 100% frameless.
    - Over complex sunlit/wooden 3D voxel scenes (`backdrop_veil=True`): adds a refined
      translucent charcoal scrim with 1px hairline rim so text stays 100% crisp against
      rafters, windows, or warm highlights without looking like a chunky pixel box!"""
    if not (t0 <= t <= t1):
        return
    u = clamp01((t - t0) / 0.28)
    alpha = min(clamp01(u * 3.8), clamp01((t1 - t) / 0.20))
    if alpha <= 0.02:
        return

    acc_rgb = resolve_accent_rgb(accent)
    ink_rgb = (255, 255, 255) if (surface == "noir" or backdrop_veil) else (12, 13, 16)
    f_idx = _f("tag_idx")
    f_lbl = _f("tag_hero")
    tmp = ImageDraw.Draw(canvas)
    ib = tmp.textbbox((0, 0), index_str, font=f_idx) if index_str else (0, 0, 0, 0)
    lb = tmp.textbbox((0, 0), text, font=f_lbl)
    gap = 14 if index_str else 0
    iw = max(0, ib[2] - ib[0])
    lw = max(0, lb[2] - lb[0])
    pad_x = 22 if backdrop_veil else 10
    pad_y = 14 if backdrop_veil else 12
    tw = iw + gap + lw + pad_x * 2 + 4
    th = max(ib[3] - ib[1], lb[3] - lb[1]) + pad_y * 2

    tag = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(tag)
    if backdrop_veil:
        d.rounded_rectangle(
            [0, 0, tw - 1, th - 1],
            radius=8,
            fill=(10, 11, 15, 178),
            outline=(255, 255, 255, 34),
            width=1,
        )
    base_y = th // 2 + 1
    if surface == "noir" or backdrop_veil:
        if index_str:
            d.text((pad_x + 2, base_y + 2), index_str, fill=(0, 0, 0, 185), font=f_idx, anchor="lm")
        d.text((pad_x + iw + gap + 2, base_y + 2), text, fill=(0, 0, 0, 200), font=f_lbl, anchor="lm")
    if index_str:
        d.text((pad_x, base_y), index_str, fill=(*acc_rgb, 255), font=f_idx, anchor="lm")
    d.text((pad_x + iw + gap, base_y), text, fill=(*ink_rgb, 255), font=f_lbl, anchor="lm")

    dy = int(round(lerp(14.0, 0.0, ease_expo(u, 3.8))))
    if alpha < 0.99:
        tag.putalpha(tag.split()[3].point(lambda p: int(p * alpha)))
    px = x if align == "left" else (x - tw)
    canvas.alpha_composite(tag, (int(px), int(y + dy)))


def draw_pixel_tag(canvas: Image.Image, text: str, x: int, y: int, t: float, t0: float, t1: float,
                   accent="orange", text_col=None, check_icon=False, cross_icon=False, surface: str = "noir"):
    """Sleek 1px hairline monochrome editorial pill (backward-compatible signature; zero chunky box/yellow!)."""
    if not (t0 <= t <= t1):
        return
    u = clamp01((t - t0) / 0.24)
    alpha = min(clamp01(u * 4.0), clamp01((t1 - t) / 0.18))
    if alpha <= 0.02:
        return
    acc_rgb = resolve_accent_rgb(accent)
    if cross_icon:
        acc_rgb = hex_rgb(EMERGENCY_CRIMSON)
    is_dark = (surface == "noir")
    bg_rgba = (17, 19, 24, 218) if is_dark else (255, 255, 255, 238)
    border_rgba = (255, 255, 255, 42) if is_dark else (12, 13, 16, 46)
    fg_rgb = text_col if text_col is not None else ((255, 255, 255) if is_dark else (12, 13, 16))

    tmp = ImageDraw.Draw(canvas)
    tb = tmp.textbbox((0, 0), text, font=_f("tag"))
    extra_w = 34 if (check_icon or cross_icon) else 0
    bw, bh = tb[2] - tb[0] + 54 + extra_w, tb[3] - tb[1] + 24

    tag = Image.new("RGBA", (bw + 4, bh + 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(tag)
    d.rounded_rectangle([0, 0, bw - 1, bh - 1], radius=6, fill=bg_rgba, outline=border_rgba, width=1)
    d.rounded_rectangle([14, bh // 2 - 5, 24, bh // 2 + 5], radius=5, fill=(*acc_rgb, 255))
    d.text((34, bh // 2), text, fill=(*fg_rgb, 255), font=_f("tag"), anchor="lm")
    if check_icon:
        cx, cy = bw - 26, bh // 2
        d.line([(cx - 9, cy + 1), (cx - 2, cy + 8), (cx + 11, cy - 7)], fill=(*acc_rgb, 255), width=4)
    elif cross_icon:
        cx, cy = bw - 26, bh // 2
        d.line([(cx - 8, cy - 8), (cx + 8, cy + 8)], fill=(*acc_rgb, 255), width=4)
        d.line([(cx + 8, cy - 8), (cx - 8, cy + 8)], fill=(*acc_rgb, 255), width=4)

    dy = int(round(lerp(12.0, 0.0, ease_expo(u, 3.6))))
    if alpha < 0.99:
        tag.putalpha(tag.split()[3].point(lambda p: int(p * alpha)))
    canvas.alpha_composite(tag, (int(x - tag.width // 2), int(y - tag.height // 2 + dy)))


def draw_metric_counter(canvas: Image.Image, t: float, t0: float, t1: float,
                        kicker: str, target_val: int, unit_text: str,
                        ramp_dur: float = 1.65, accent="orange", right_x: int = 1848, top_y: int = 56,
                        surface: str = "noir"):
    """Editorial DIN Condensed Bold metric readout (1px hairline card, ZERO yellow/4px border!)."""
    if not (t0 <= t <= t1):
        return
    u = clamp01((t - t0) / 0.28)
    alpha = min(clamp01(u * 4.0), clamp01((t1 - t) / 0.18))
    if alpha <= 0.02:
        return
    acc_rgb = resolve_accent_rgb(accent)
    is_dark = (surface == "noir")
    bg_rgba = (17, 19, 24, 226) if is_dark else (255, 255, 255, 242)
    border_rgba = (255, 255, 255, 42) if is_dark else (12, 13, 16, 42)
    text_rgb = (255, 255, 255) if is_dark else (12, 13, 16)
    sub_rgb = (152, 158, 169) if is_dark else (82, 87, 99)

    val = int(round(target_val * ease_expo(clamp01((t - t0) / max(0.1, ramp_dur)), 3.4)))
    num_s = f"{val:,}"
    bw, bh = 460, 128
    card = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, bw - 1, bh - 1], radius=10, fill=bg_rgba, outline=border_rgba, width=1)
    d.rectangle([0, 16, 3, bh - 16], fill=(*acc_rgb, 255))
    d.text((28, 26), kicker.upper(), fill=(*sub_rgb, 255), font=_f("cnt_k"), anchor="lm")
    d.text((28, 82), num_s, fill=(*text_rgb, 255), font=_f("cnt_v"), anchor="lm")
    nb = d.textbbox((28, 82), num_s, font=_f("cnt_v"), anchor="lm")
    d.text((nb[2] + 14, 86), unit_text, fill=(*acc_rgb, 255), font=_f("cnt_u"), anchor="lm")
    if alpha < 0.99:
        card.putalpha(card.split()[3].point(lambda p: int(p * alpha)))
    dy = int(round(lerp(14.0, 0.0, ease_expo(u, 3.6))))
    canvas.alpha_composite(card, (right_x - card.width, top_y + dy))


def draw_bottom_caption(canvas: Image.Image, text: str, accent="orange", en_text: str = "", surface: str = "noir"):
    """Restrained translucent cinema subtitle locked inside SAFE_16X9['subtitle_zone'].
    Pure white Smiley Sans + soft drop shadow + translucent veil (ZERO thick box borders or triangles!)."""
    if not text:
        return
    W, H = canvas.size
    f_zh = _f("cap")
    f_en = _f("cap_en")
    tmp = ImageDraw.Draw(canvas)
    tb = tmp.textbbox((0, 0), text, font=f_zh)
    zw, zh = tb[2] - tb[0], tb[3] - tb[1]
    en_clean = en_text.strip()
    ew, eh = (0, 0)
    if en_clean:
        eb = tmp.textbbox((0, 0), en_clean, font=f_en)
        ew, eh = eb[2] - eb[0], eb[3] - eb[1]

    pad_x = 28
    pad_y = 12
    gap_y = 6 if en_clean else 0
    bw = min(SAFE_16X9["subtitle_zone"].w, max(zw, ew) + pad_x * 2)
    bh = zh + eh + gap_y + pad_y * 2 + 4
    x0 = (W - bw) // 2
    y0 = H - bh - 26

    veil_alpha = 152 if surface == "noir" else 196
    bar = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(bar)
    d.rounded_rectangle([0, 0, bw - 1, bh - 1], radius=5, fill=(10, 11, 15, veil_alpha))

    zh_y = pad_y + zh // 2 + 2
    d.text((bw // 2 + 2, zh_y + 2), text, fill=(0, 0, 0, 215), font=f_zh, anchor="mm")
    d.text((bw // 2, zh_y), text, fill=(255, 255, 255, 255), font=f_zh, anchor="mm")
    if en_clean:
        en_y = pad_y + zh + gap_y + eh // 2 + 4
        d.text((bw // 2 + 1, en_y + 1), en_clean, fill=(0, 0, 0, 190), font=f_en, anchor="mm")
        d.text((bw // 2, en_y), en_clean, fill=(235, 236, 240, 210), font=f_en, anchor="mm")
    canvas.alpha_composite(bar, (x0, y0))


# ---------------------------------------------------------------------------
# High-Res 2D Screen / Document Texture Builders (Mount INSIDE Blender 3D!)
# Pure 1px Hairline Editorial Surfaces — ZERO macOS Traffic-Light Dots!
# ---------------------------------------------------------------------------
def draw_browser_card(width: int, height: int, url_label: str, doc_img: Optional[Image.Image] = None,
                      highlights: Optional[List[dict]] = None, accent="orange", surface: str = "paper") -> Image.Image:
    acc_rgb = resolve_accent_rgb(accent)
    is_dark = (surface == "noir")
    bg_rgb = (17, 19, 24) if is_dark else (255, 255, 255)
    hdr_rgb = (12, 13, 16) if is_dark else (244, 244, 243)
    bdr_rgb = (48, 52, 62) if is_dark else (216, 218, 222)
    url_rgb = (176, 182, 194) if is_dark else (82, 87, 99)

    card = Image.new("RGBA", (width, height), (*bg_rgb, 255))
    d = ImageDraw.Draw(card)
    d.rectangle([0, 0, width - 1, height - 1], fill=(*bg_rgb, 255), outline=(*bdr_rgb, 255), width=2)
    d.rectangle([1, 1, width - 2, 46], fill=(*hdr_rgb, 255))
    d.line([(1, 46), (width - 2, 46)], fill=(*bdr_rgb, 255), width=1)
    # Minimalist PT Mono coordinate header — ZERO macOS red/yellow/green dots!
    d.rectangle([18, 19, 26, 27], fill=(*acc_rgb, 255))
    d.text((38, 23), f"SOURCE // {url_label}", fill=(*url_rgb, 255), font=_f("card_k"), anchor="lm")
    if doc_img is not None:
        inner = doc_img.convert("RGBA")
        sc = (width - 4) / float(max(1, inner.width))
        inner = inner.resize((width - 4, max(4, int(round(inner.height * sc)))), Image.Resampling.LANCZOS)
        card.paste(inner.crop((0, 0, width - 4, min(inner.height, height - 48))), (2, 47))
    for h in (highlights or []):
        prog = clamp01(float(h.get("progress", 0.0)))
        if prog <= 0.01:
            continue
        ow, oh = max(2, int(round(h["w"] * prog))), int(h.get("h", 36))
        hl = Image.new("RGBA", (ow, oh), h.get("color_rgba", (*acc_rgb, 56)))
        ImageDraw.Draw(hl).rectangle([0, oh - 4, ow, oh], fill=(*h.get("underline_rgb", acc_rgb), 255))
        card.alpha_composite(hl, (int(h["x"]), int(h["y"])))
    return card


def draw_summary_card(width: int, height: int, kicker: str, title: str, subtitle: str,
                      progress: Optional[float] = None, status_left: str = "", status_right: str = "",
                      bar_color="orange", surface: str = "paper") -> Image.Image:
    acc_rgb = resolve_accent_rgb(bar_color)
    is_dark = (surface == "noir")
    bg_rgb = (17, 19, 24) if is_dark else (255, 255, 255)
    bdr_rgb = (52, 56, 66) if is_dark else (212, 214, 218)
    ink_rgb = (255, 255, 255) if is_dark else (12, 13, 16)
    sub_rgb = (152, 158, 169) if is_dark else (82, 87, 99)
    track_rgb = (36, 40, 50) if is_dark else (228, 229, 231)

    card = Image.new("RGBA", (width, height), (*bg_rgb, 255))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, width - 1, height - 1], radius=12, fill=(*bg_rgb, 255), outline=(*bdr_rgb, 255), width=2)
    d.text((28, 30), kicker.upper(), fill=(*acc_rgb, 255), font=_f("card_k"), anchor="lm")
    d.text((28, 86), title, fill=(*ink_rgb, 255), font=_f("card_t"), anchor="lm")
    d.text((28, 136), subtitle, fill=(*sub_rgb, 255), font=_f("card_s"), anchor="lm")
    if progress is not None:
        p = clamp01(progress)
        d.rounded_rectangle([28, height - 62, width - 28, height - 52], radius=5, fill=(*track_rgb, 255))
        fill_w = max(8, int((width - 56) * p))
        d.rounded_rectangle([28, height - 62, 28 + fill_w, height - 52], radius=5, fill=(*acc_rgb, 255))
    if status_left:
        d.text((28, height - 26), status_left, fill=(*sub_rgb, 255), font=_f("card_m"), anchor="lm")
    if status_right:
        d.text((width - 28, height - 26), status_right, fill=(*acc_rgb, 255), font=_f("card_m"), anchor="rm")
    return card


def draw_pixel_grid_panel(w_px: int = 605, h_px: int = 227, bg_rgb=(26, 30, 42),
                          grid_rgb=(36, 42, 58), step: int = 24) -> Tuple[Image.Image, ImageDraw.ImageDraw]:
    im = Image.new("RGBA", (w_px, h_px), (*bg_rgb, 255))
    d = ImageDraw.Draw(im)
    for x in range(0, w_px, step):
        d.rectangle([x, 0, x + 1, h_px], fill=(*grid_rgb, 255))
    for y in range(0, h_px, step):
        d.rectangle([0, y, w_px, y + 1], fill=(*grid_rgb, 255))
    return im, d


# ---------------------------------------------------------------------------
# Optical Camera Whip-Pan Bridge (ONLY for joining two separate Blender world renders — ZERO PPT wipes!)
# ---------------------------------------------------------------------------
def optical_whip_bridge(img_a: np.ndarray, img_b: np.ndarray, u: float,
                        axis: str = "x", direction: int = -1) -> np.ndarray:
    """True fast optical camera whip-pan bridge (6-9 frames = 0.22-0.30s) with heavy
    directional shutter streak blur peaking mid-whip — feels like an in-camera whip pan,
    NEVER a PowerPoint circle/bar wipe!"""
    H, W = img_a.shape[:2]
    e = ease_sfs(u, 3.8)
    out = np.zeros_like(img_a)
    if axis == "x":
        shift = int(round(W * e))
        if direction < 0:
            if shift < W:
                out[:, :W - shift] = img_a[:, shift:]
            if shift > 0:
                out[:, W - shift:] = img_b[:, :shift]
        else:
            if shift < W:
                out[:, shift:] = img_a[:, :W - shift]
            if shift > 0:
                out[:, :shift] = img_b[:, W - shift:]
        k = int(round(math.sin(u * math.pi) * 44)) | 1
        if k >= 5:
            ker = np.zeros((1, k), dtype=np.float32)
            ker[0, :] = 1.0 / k
            out = cv2.filter2D(out, -1, ker)
    else:
        shift = int(round(H * e))
        if direction < 0:
            if shift < H:
                out[:H - shift, :] = img_a[shift:, :]
            if shift > 0:
                out[H - shift:, :] = img_b[:shift, :]
        else:
            if shift < H:
                out[shift:, :] = img_a[:H - shift, :]
            if shift > 0:
                out[:shift, :] = img_b[H - shift:, :]
        k = int(round(math.sin(u * math.pi) * 38)) | 1
        if k >= 5:
            ker = np.zeros((k, 1), dtype=np.float32)
            ker[:, 0] = 1.0 / k
            out = cv2.filter2D(out, -1, ker)
    return out
