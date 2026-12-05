"""Composable 2D Craft Primitives, Multi-Pose Rhythmic IP Compositor & Speed-Ramped Wipes.

ANTI-TEMPLATE RULE:
Every helper here is an independent, composable 2D building block (browser frame, animated
highlighter, summary card, pixel mini-stage canvas, 2.5D camera transform, rhythmic IP host,
sharp pixel tags, and transitions). Compose FRESH 2D layouts tailored to each script's own
story rather than stamping the same 3-panel board onto every video!
"""

import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw

from pixel_cast_kit import load_cn_font, load_mono_font


def clamp01(x: float) -> float:
    return 0.0 if x <= 0.0 else (1.0 if x >= 1.0 else x)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def ease_expo(u: float, power: float = 3.2) -> float:
    u = clamp01(u)
    return 1.0 - (1.0 - u) ** power


def ease_sfs(u: float, steep: float = 3.0) -> float:
    u = clamp01(u)
    if u < 0.5:
        return 0.5 * ((2.0 * u) ** steep)
    return 1.0 - 0.5 * ((2.0 * (1.0 - u)) ** steep)


def ease_wave(u: float, overshoot: float = 0.075, freq: float = 1.9, decay: float = 6.0) -> float:
    u = clamp01(u)
    base = 1.0 - math.exp(-decay * u)
    ring = overshoot * math.exp(-decay * u) * math.sin(u * math.pi * 2.0 * freq)
    return 1.0 if u >= 0.995 else (base + ring)


# ---------------------------------------------------------------------------
# Timestamp-Locked Video Reader (Seamlessly Reads 480p@15fps Draft OR 1080p@30fps Master!)
# ---------------------------------------------------------------------------
class VideoTimelineReader:
    """Loads a Blender-rendered clip and returns exact frame at local time `lt` resized to (W, H)."""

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


# ---------------------------------------------------------------------------
# Multi-Pose Prop-Free IP Host Loader & 128 BPM Animator
# ---------------------------------------------------------------------------
class MultiPoseIPHost:
    """Preloads keyed PNG poses and animates script-driven emotional pose swaps on beat."""

    def __init__(self, ip_dir: Path, target_height_1080: int = 560, bpm: float = 128.0):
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

    def composite(self, canvas_1080: Image.Image, schedule: List[tuple], t: float) -> str:
        """Schedule tuple: (start_t, pose_name, x_pos_1080, caption_text[, flip_bool])."""
        cur = schedule[0]
        for row in schedule:
            if t >= row[0]:
                cur = row
        t0, pose, base_x, caption = cur[0], cur[1], cur[2], cur[3]
        flip = bool(cur[4]) if len(cur) > 4 else False
        im = self.get_pose(pose, flip=flip)
        if im is None:
            return caption

        since = max(0.0, t - t0)
        su = clamp01(since / 0.22)
        pe = ease_wave(su, overshoot=0.07, freq=1.9, decay=6.2)
        sx = lerp(1.11, 1.0, pe)
        sy = lerp(0.89, 1.0, pe)
        enter_y = lerp(36.0, 0.0, ease_expo(su, 3.0))
        bpm_bob = math.sin(t * (self.bpm / 60.0) * math.pi * 2.0) * 5.0

        nw = max(4, int(round(im.width * sx)))
        nh = max(4, int(round(im.height * sy)))
        spr = im.resize((nw, nh), Image.Resampling.BILINEAR)
        px = int(round(base_x + (im.width - nw) * 0.5))
        py = int(round(1080 - nh + 14 + enter_y + bpm_bob))
        canvas_1080.alpha_composite(spr, (px, py))
        return caption

    def composite_rich(self, canvas_1080: Image.Image, cues: List[dict], t: float) -> Tuple[str, Tuple[int, int]]:
        """Rich 6-Mode IP x Scene Integration Engine!
        Each cue dict supports:
          - t0, pose, caption (required)
          - mode: 'corner' | 'center_stage' | 'slide_track' | 'scale_push' | 'peek_edge' | 'recoil_dodge'
          - x (or x0, x1 for slide_track), y_offset (default 14), scale (or scale0, scale1), flip (bool)
          - dur (for slide_track / scale_push transitions), rotate_deg (e.g. +-18 for peek_edge!)
          - impact_t (for recoil_dodge shock jolt!), recoil_dx (-90 left / +90 right)
          - vfx: optional dict {'kind': 'shock'|'idea'|'sweat'|'anger'|'sparkle'|'speech', 'text': ..., 'dt': 0.0}
        Returns (active_caption, head_anchor_xy_1080)."""
        cur = cues[0]
        for c in cues:
            if t >= float(c["t0"]):
                cur = c

        t0 = float(cur["t0"])
        mode = cur.get("mode", "corner")
        pose = cur["pose"]
        caption = cur.get("caption", "")
        flip = bool(cur.get("flip", False))
        im = self.get_pose(pose, flip=flip)
        if im is None:
            return caption, (960, 540)

        since = max(0.0, t - t0)
        su = clamp01(since / 0.22)
        pe = ease_wave(su, overshoot=0.075, freq=1.9, decay=6.2)
        sx = lerp(1.11, 1.0, pe)
        sy = lerp(0.89, 1.0, pe)
        enter_y = lerp(38.0, 0.0, ease_expo(su, 3.0))
        bpm_bob = math.sin(t * (self.bpm / 60.0) * math.pi * 2.0) * 5.0

        dur = max(0.15, float(cur.get("dur", 1.2)))
        mu = clamp01(since / dur)
        base_scale = float(cur.get("scale", 1.0))
        rot_deg = float(cur.get("rotate_deg", 0.0))
        y_off = float(cur.get("y_offset", 14.0))

        if mode == "center_stage":
            cx = float(cur.get("x", 960.0))
            base_x = cx - im.width * 0.5 * base_scale
            base_scale = float(cur.get("scale", 1.12))
            enter_y = lerp(85.0, 0.0, ease_wave(su, overshoot=0.09, freq=1.8, decay=5.8))
        elif mode == "slide_track":
            x0 = float(cur.get("x0", 80.0))
            x1 = float(cur.get("x1", 1320.0))
            base_x = lerp(x0, x1, ease_sfs(mu, 2.8))
            enter_y = 0.0
        elif mode == "scale_push":
            s0 = float(cur.get("scale0", 0.96))
            s1 = float(cur.get("scale1", 1.22))
            base_scale = lerp(s0, s1, ease_expo(mu, 2.8))
            base_x = float(cur.get("x", 80.0))
        elif mode == "peek_edge":
            base_x = float(cur.get("x", 540.0))
            enter_y = lerp(110.0, 0.0, ease_wave(su, overshoot=0.08, freq=1.7, decay=6.0))
            rot_deg = float(cur.get("rotate_deg", -14.0))
        elif mode == "recoil_dodge":
            base_x = float(cur.get("x", 80.0))
            imp_t = float(cur.get("impact_t", t0 + 0.15))
            dt = t - imp_t
            if 0.0 <= dt < 0.75:
                k = math.sin(clamp01(dt / 0.16) * math.pi * 0.5) * math.exp(-max(0.0, dt - 0.14) * 5.2)
                base_x += float(cur.get("recoil_dx", -95.0)) * k
                rot_deg += float(cur.get("recoil_rot", -11.0)) * k
                base_scale *= (1.0 - 0.10 * k)
        else:  # 'corner'
            base_x = float(cur.get("x", 64.0))

        nw = max(4, int(round(im.width * sx * base_scale)))
        nh = max(4, int(round(im.height * sy * base_scale)))
        spr = im.resize((nw, nh), Image.Resampling.BILINEAR)
        if abs(rot_deg) > 0.25:
            spr = spr.rotate(rot_deg, expand=True, resample=Image.Resampling.BICUBIC)

        px = int(round(base_x + (im.width * base_scale - spr.width) * 0.5))
        if "top_y" in cur:
            py = int(round(float(cur["top_y"]) + enter_y + bpm_bob * 0.6))
        else:
            py = int(round(1080 - spr.height + y_off + enter_y + bpm_bob))

        # Clamp gently so alpha_composite stays inside 1920x1080 safely even when peeking off-edge!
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
                t=t,
                t0=t0 + float(vfx.get("dt", 0.05)),
                dur=float(vfx.get("dur", 1.2)),
                text=vfx.get("text", ""),
            )
        return caption, head_xy


def draw_ip_emotion_vfx(canvas: Image.Image, fx_kind: str, anchor_xy: Tuple[int, int],
                        t: float, t0: float, dur: float = 1.2, text: str = ""):
    """Crisp manga/pixel reaction VFX anchored beside the IP host ('shock'|'idea'|'sweat'|'anger'|'sparkle'|'speech')."""
    if not (t0 <= t <= t0 + dur):
        return
    u = clamp01((t - t0) / 0.20)
    fade = clamp01((t0 + dur - t) / 0.18)
    alpha = min(clamp01(u * 4.0), fade)
    if alpha <= 0.02:
        return

    ax, ay = anchor_xy
    sc = lerp(0.55, 1.0, ease_wave(u, overshoot=0.14, freq=1.8, decay=5.5))
    bx, by = 180, 120
    im = Image.new("RGBA", (bx, by), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    if fx_kind == "shock":
        # Crisp bold orange/gold '!?' pixel burst
        d.polygon([(36, 18), (64, 18), (58, 72), (42, 72)], fill=(242, 81, 20, 255), outline=(22, 18, 18, 255))
        d.rectangle([41, 82, 59, 100], fill=(242, 81, 20, 255), outline=(22, 18, 18, 255), width=3)
        d.text((112, 58), "?", fill=(255, 214, 64, 255), font=_f("cnt_v"), anchor="mm", stroke_width=5, stroke_fill=(22, 18, 18, 255))
    elif fx_kind == "idea":
        # Glowing yellow pixel lightbulb + 5 crisp rays
        cx, cy = 90, 62
        for ang in (-140, -105, -75, -40, 0, 180):
            r1, r2 = 34, 48
            rad = math.radians(ang)
            d.line([(cx + math.cos(rad) * r1, cy + math.sin(rad) * r1),
                    (cx + math.cos(rad) * r2, cy + math.sin(rad) * r2)], fill=(255, 214, 64, 255), width=6)
        d.ellipse([cx - 24, cy - 26, cx + 24, cy + 20], fill=(255, 224, 92, 255), outline=(28, 22, 20, 255), width=5)
        d.rectangle([cx - 12, cy + 18, cx + 12, cy + 32], fill=(168, 178, 198, 255), outline=(28, 22, 20, 255), width=4)
    elif fx_kind == "sweat":
        drop_y = int((t - t0) * 38.0) % 28
        cx, cy = 90, 42 + drop_y
        d.polygon([(cx, cy - 26), (cx + 18, cy + 6), (cx, cy + 24), (cx - 18, cy + 6)],
                  fill=(110, 215, 255, 255), outline=(26, 32, 48, 255))
        d.rectangle([cx - 6, cy - 4, cx - 1, cy + 6], fill=(255, 255, 255, 255))
    elif fx_kind == "anger":
        cx, cy = 90, 60
        for dx, dy in [(-14, -14), (14, -14), (-14, 14), (14, 14)]:
            d.line([(cx + dx, cy + dy // 2), (cx + dx // 2, cy + dy // 2), (cx + dx // 2, cy + dy)],
                   fill=(235, 42, 54, 255), width=7)
    elif fx_kind == "sparkle":
        for (sx, sy, sr) in [(60, 56, 22), (118, 36, 15), (126, 82, 12)]:
            pulse = sr * (0.85 + 0.25 * math.sin(t * 14.0 + sx))
            d.polygon([(sx, sy - pulse), (sx + pulse * 0.28, sy - pulse * 0.28),
                       (sx + pulse, sy), (sx + pulse * 0.28, sy + pulse * 0.28),
                       (sx, sy + pulse), (sx - pulse * 0.28, sy + pulse * 0.28),
                       (sx - pulse, sy), (sx - pulse * 0.28, sy - pulse * 0.28)],
                      fill=(255, 218, 72, 255), outline=(28, 22, 20, 255))
    elif fx_kind == "speech" and text:
        tb = d.textbbox((0, 0), text, font=_f("card_s"))
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        bw, bh = max(120, tw + 38), th + 28
        im = Image.new("RGBA", (bw + 14, bh + 22), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle([6, 6, bw + 6, bh + 6], fill=(16, 18, 26, 120))
        d.rectangle([0, 0, bw, bh], fill=(252, 248, 240, 255), outline=(24, 22, 24, 255), width=4)
        d.polygon([(22, bh - 2), (38, bh - 2), (18, bh + 18)], fill=(252, 248, 240, 255), outline=(24, 22, 24, 255))
        d.text((bw // 2, bh // 2), text, fill=(24, 26, 36, 255), font=_f("card_s"), anchor="mm")

    if abs(sc - 1.0) > 0.01:
        im = im.resize((max(4, int(im.width * sc)), max(4, int(im.height * sc))), Image.Resampling.BILINEAR)
    if alpha < 0.99:
        im.putalpha(im.split()[3].point(lambda p: int(p * alpha)))
    tmp = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    tmp.paste(im, (int(ax - im.width // 2), int(ay - im.height // 2)))
    canvas.alpha_composite(tmp)


def composite_depth_sandwich(bg_layer: Image.Image, ip_draw_fn, fg_occluder: Image.Image) -> Image.Image:
    """Sandwich the IP host BETWEEN a background world and a foreground desk/cutaway/card occluder
    so the IP physically leans over tables, peeks over evidence cards, or ducks behind 3D/2D ledges!"""
    out = bg_layer.convert("RGBA").copy()
    ip_draw_fn(out)
    out.alpha_composite(fg_occluder.convert("RGBA"))
    return out


# ---------------------------------------------------------------------------
# Font Cache
# ---------------------------------------------------------------------------
_FONTS = {}


def _f(key: str):
    if key not in _FONTS:
        sizes = {
            "tag": (load_cn_font, 36), "cap": (load_cn_font, 34),
            "cnt_k": (load_mono_font, 18), "cnt_v": (load_mono_font, 62), "cnt_u": (load_cn_font, 34),
            "card_k": (load_mono_font, 16), "card_t": (load_cn_font, 42),
            "card_s": (load_cn_font, 22), "card_m": (load_mono_font, 20),
            "pix_sm": (load_mono_font, 18),
        }
        fn, sz = sizes[key]
        _FONTS[key] = fn(sz)
    return _FONTS[key]


# ---------------------------------------------------------------------------
# Sharp Pixel Floating Callouts, Metric Counter & Bottom Subtitle Bar
# (ZERO rounded modern SaaS pills — unified pixel-diorama visual grammar!)
# ---------------------------------------------------------------------------
def draw_pixel_tag(canvas: Image.Image, text: str, x: int, y: int, t: float, t0: float, t1: float,
                   accent=(242, 81, 20), text_col=(255, 224, 118), check_icon=False, cross_icon=False):
    if not (t0 <= t <= t1):
        return
    u = clamp01((t - t0) / 0.24)
    sc = lerp(0.76, 1.0, ease_wave(u, overshoot=0.07, freq=1.7, decay=6.0))
    alpha = min(clamp01(u * 4.5), clamp01((t1 - t) / 0.16))
    if alpha <= 0.02:
        return

    tmp = ImageDraw.Draw(canvas)
    tb = tmp.textbbox((0, 0), text, font=_f("tag"))
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    extra_w = 42 if (check_icon or cross_icon) else 0
    bw, bh = tw + 54 + extra_w, th + 30

    tag = Image.new("RGBA", (bw + 10, bh + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(tag)
    d.rectangle([8, 8, bw + 7, bh + 7], fill=(12, 14, 22, 155))
    d.rectangle([0, 0, bw - 1, bh - 1], fill=(22, 24, 34, 236), outline=(10, 12, 18, 255), width=3)
    d.rectangle([3, 3, 12, bh - 4], fill=(*accent, 255))
    d.text((28, bh // 2), text, fill=(*text_col, 255), font=_f("tag"), anchor="lm")

    if check_icon:
        cx, cy = bw - 36, bh // 2
        d.line([(cx - 12, cy + 2), (cx - 3, cy + 11), (cx + 15, cy - 10)], fill=(72, 248, 152, 255), width=6)
    elif cross_icon:
        cx, cy = bw - 34, bh // 2
        d.line([(cx - 10, cy - 10), (cx + 10, cy + 10)], fill=(255, 76, 76, 255), width=6)
        d.line([(cx + 10, cy - 10), (cx - 10, cy + 10)], fill=(255, 76, 76, 255), width=6)

    if abs(sc - 1.0) > 0.005:
        tag = tag.resize((max(4, int(tag.width * sc)), max(4, int(tag.height * sc))), Image.Resampling.BILINEAR)
    if alpha < 0.99:
        tag.putalpha(tag.split()[3].point(lambda p: int(p * alpha)))
    canvas.alpha_composite(tag, (int(x - tag.width // 2), int(y - tag.height // 2)))


def draw_metric_counter(canvas: Image.Image, t: float, t0: float, t1: float,
                        kicker: str, target_val: int, unit_text: str,
                        ramp_dur: float = 1.75, accent=(242, 81, 20), right_x: int = 1840, top_y: int = 64):
    if not (t0 <= t <= t1):
        return
    u = clamp01((t - t0) / 0.28)
    sc = lerp(0.76, 1.0, ease_wave(u, overshoot=0.07, freq=1.6, decay=5.8))
    val = int(round(target_val * ease_expo(clamp01((t - t0) / max(0.1, ramp_dur)), 3.2)))
    num_s = f"{val:,}"

    bw, bh = 560, 124
    card = Image.new("RGBA", (bw + 10, bh + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rectangle([8, 8, bw + 7, bh + 7], fill=(12, 14, 22, 165))
    d.rectangle([0, 0, bw - 1, bh - 1], fill=(20, 23, 34, 240), outline=(*accent, 255), width=4)
    d.rectangle([4, 4, 14, bh - 5], fill=(*accent, 255))
    d.text((32, 26), kicker, fill=(255, 214, 72, 255), font=_f("cnt_k"), anchor="lm")
    d.text((32, 78), num_s, fill=(*accent, 255), font=_f("cnt_v"), anchor="lm")
    nb = d.textbbox((32, 78), num_s, font=_f("cnt_v"), anchor="lm")
    d.text((nb[2] + 14, 84), unit_text, fill=(246, 244, 238, 255), font=_f("cnt_u"), anchor="lm")

    if abs(sc - 1.0) > 0.005:
        card = card.resize((max(4, int(card.width * sc)), max(4, int(card.height * sc))), Image.Resampling.BILINEAR)
    canvas.alpha_composite(card, (right_x - card.width, top_y))


def draw_bottom_caption(canvas: Image.Image, text: str, accent=(242, 81, 20)):
    if not text:
        return
    W, H = canvas.size
    tmp = ImageDraw.Draw(canvas)
    tb = tmp.textbbox((0, 0), text, font=_f("cap"))
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    bw, bh = tw + 78, th + 24
    x0, y0 = (W - bw) // 2, H - bh - 26

    bar = Image.new("RGBA", (bw + 6, bh + 6), (0, 0, 0, 0))
    d = ImageDraw.Draw(bar)
    d.rectangle([4, 4, bw + 3, bh + 3], fill=(8, 10, 16, 150))
    d.rectangle([0, 0, bw - 1, bh - 1], fill=(18, 22, 34, 234), outline=(48, 56, 78, 255), width=2)
    cy = bh // 2
    d.polygon([(22, cy - 10), (36, cy), (22, cy + 10)], fill=(*accent, 255))
    d.text((52, cy), text, fill=(248, 246, 242, 255), font=_f("cap"), anchor="lm")
    canvas.alpha_composite(bar, (x0, y0))


# ---------------------------------------------------------------------------
# Composable 2D Editorial & Pixel-Stage Building Blocks (Compose Freely Per Script!)
# ---------------------------------------------------------------------------
_BG_CACHE: Dict[tuple, Image.Image] = {}


def get_halftone_paper_bg(size=(1920, 1080), base_rgb=(239, 234, 224), dot_rgb=(218, 212, 200), spacing=18) -> Image.Image:
    """Warm editorial halftone dot paper backdrop (glare-safe luma <= 245)."""
    key = (size, base_rgb, dot_rgb, spacing)
    if key not in _BG_CACHE:
        w, h = size
        arr = np.full((h, w, 3), base_rgb, dtype=np.uint8)
        arr[spacing // 2::spacing, spacing // 2::spacing] = dot_rgb
        _BG_CACHE[key] = Image.fromarray(arr).convert("RGBA")
    return _BG_CACHE[key].copy()


def draw_browser_card(width: int, height: int, url_label: str, doc_img: Optional[Image.Image] = None,
                      highlights: Optional[List[dict]] = None, accent=(242, 81, 20)) -> Image.Image:
    """Composable primary-source browser evidence window with optional animated highlighter strips.
    Each highlight dict: {x, y, w, h, progress_0_1, color_rgba, underline_rgb}."""
    card = Image.new("RGBA", (width + 16, height + 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rectangle([10, 12, width + 10, height + 12], fill=(22, 22, 22, 38))
    d.rectangle([0, 0, width, height], fill=(244, 241, 234, 255), outline=(30, 32, 42, 255), width=3)
    d.rectangle([0, 0, width, 44], fill=(29, 31, 40, 255))
    for idx, c in enumerate([(242, 81, 20), (255, 210, 63), (46, 204, 113)]):
        d.ellipse([18 + idx * 22, 16, 30 + idx * 22, 28], fill=(*c, 255))
    d.text((98, 22), url_label, fill=(220, 224, 234, 255), font=_f("card_k"), anchor="lm")

    if doc_img is not None:
        inner = doc_img.convert("RGBA")
        sc = (width - 6) / float(max(1, inner.width))
        inner = inner.resize((width - 6, max(4, int(round(inner.height * sc)))), Image.Resampling.LANCZOS)
        crop = inner.crop((0, 0, width - 6, min(inner.height, height - 47)))
        card.paste(crop, (3, 44))

    for h in (highlights or []):
        prog = clamp01(float(h.get("progress", 0.0)))
        if prog <= 0.01:
            continue
        ow = max(2, int(round(h["w"] * prog)))
        oh = int(h.get("h", 36))
        hl = Image.new("RGBA", (ow, oh), h.get("color_rgba", (*accent, 78)))
        hd = ImageDraw.Draw(hl)
        hd.rectangle([0, oh - 5, ow, oh], fill=(*h.get("underline_rgb", accent), 255))
        card.alpha_composite(hl, (int(h["x"]), int(h["y"])))
    return card


def draw_summary_card(width: int, height: int, kicker: str, title: str, subtitle: str,
                      progress: Optional[float] = None, status_left: str = "", status_right: str = "",
                      bar_color=(242, 81, 20)) -> Image.Image:
    """Composable crisp paper editorial card (mount in foreground parallax so it NEVER clips)."""
    card = Image.new("RGBA", (width + 12, height + 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rectangle([8, 10, width + 8, height + 10], fill=(22, 22, 22, 42))
    d.rectangle([0, 0, width, height], fill=(244, 240, 232, 255), outline=(30, 32, 43, 255), width=3)
    d.rectangle([26, 24, 246, 54], fill=(30, 32, 43, 255))
    d.text((38, 39), kicker, fill=(255, 210, 63, 255), font=_f("card_k"), anchor="lm")
    d.text((26, 94), title, fill=(24, 26, 36, 255), font=_f("card_t"), anchor="lm")
    d.text((26, 142), subtitle, fill=(74, 79, 96, 255), font=_f("card_s"), anchor="lm")
    if progress is not None:
        p = clamp01(progress)
        d.rectangle([26, height - 70, width - 26, height - 50], fill=(228, 223, 210, 255), outline=(30, 32, 43, 255), width=2)
        d.rectangle([28, height - 68, 28 + int((width - 56) * p), height - 52], fill=(*bar_color, 255))
    if status_left:
        d.text((26, height - 28), status_left, fill=(30, 32, 43, 255), font=_f("card_m"), anchor="lm")
    if status_right:
        d.text((width - 26, height - 28), status_right, fill=(*bar_color, 255), font=_f("card_m"), anchor="rm")
    return card


def draw_pixel_grid_panel(w_px: int = 605, h_px: int = 227, bg_rgb=(24, 27, 40),
                          grid_rgb=(32, 36, 54), step: int = 24) -> Tuple[Image.Image, ImageDraw.ImageDraw]:
    """Blank dark blueprint pixel-art mini-stage canvas — draw bespoke 2D mechanical/diagram scenes per script!"""
    im = Image.new("RGBA", (w_px, h_px), (*bg_rgb, 255))
    d = ImageDraw.Draw(im)
    for x in range(0, w_px, step):
        d.rectangle([x, 0, x + 1, h_px], fill=(*grid_rgb, 255))
    for y in range(0, h_px, step):
        d.rectangle([0, y, w_px, y + 1], fill=(*grid_rgb, 255))
    return im, d


def apply_25d_camera(bg: Image.Image, layer: Image.Image, scale: float, tx: float, ty: float,
                     pivot: Tuple[float, float] = (1280.0, 540.0)) -> Image.Image:
    """Apply smooth 2.5D scale/pan transform around `pivot` onto a 1920x1080 background."""
    nw = max(4, int(round(layer.width * scale)))
    nh = max(4, int(round(layer.height * scale)))
    scaled = layer.resize((nw, nh), Image.Resampling.BILINEAR)
    ox = int(round(pivot[0] - pivot[0] * scale + tx))
    oy = int(round(pivot[1] - pivot[1] * scale + ty))
    bg.alpha_composite(scaled, (ox, oy))
    return bg


# ---------------------------------------------------------------------------
# Diverse Speed-Ramped Visual Transitions (ZERO Raw Hard Cuts!)
# ---------------------------------------------------------------------------
def mosaic_blend(img_a: np.ndarray, img_b: np.ndarray, u: float,
                 cols: int = 16, rows: int = 9, accent_bgr=(20, 81, 242)) -> np.ndarray:
    """Diagonal chunky pixel-block reveal wipe."""
    H, W = img_a.shape[:2]
    out = img_a.copy()
    cw, ch = W / cols, H / rows
    for r in range(rows):
        for c in range(cols):
            delay = (c / cols * 0.62 + r / rows * 0.38) * 0.58
            lu = clamp01((u - delay) / 0.42)
            x0, x1 = int(round(c * cw)), int(round((c + 1) * cw))
            y0, y1 = int(round(r * ch)), int(round((r + 1) * ch))
            if lu >= 0.62:
                out[y0:y1, x0:x1] = img_b[y0:y1, x0:x1]
            elif lu >= 0.22:
                out[y0:y1, x0:x1] = accent_bgr if ((r + c) % 3 == 0) else (44, 28, 22)
    return out


def directional_wipe(img_a: np.ndarray, img_b: np.ndarray, u: float,
                     accent_bgr=(20, 81, 242), direction: str = "left") -> np.ndarray:
    """Speed-ramped matte directional wipe with glowing Blaze-Orange leading edge."""
    H, W = img_a.shape[:2]
    e = ease_expo(u, 2.6) if u < 0.5 else (1.0 - (1.0 - u) ** 2.6)
    out = img_a.copy()
    if direction == "left":
        cut = int(round(W * (1.0 - e)))
        if cut < W:
            out[:, cut:] = img_b[:, cut:]
    else:
        cut = int(round(W * e))
        if cut > 0:
            out[:, :cut] = img_b[:, :cut]
    bar_w = max(6, int(round(W * 0.008)))
    bl, br = max(0, cut - bar_w), min(W, cut + bar_w)
    if br > bl and 0.02 < u < 0.98:
        out[:, bl:br] = accent_bgr
    return out


def iris_wipe(img_a: np.ndarray, img_b: np.ndarray, u: float,
              center_norm=(0.5, 0.5), accent_bgr=(20, 81, 242)) -> np.ndarray:
    """Expanding circular spotlight / portal iris reveal with orange halo ring."""
    H, W = img_a.shape[:2]
    e = ease_sfs(u, 2.8)
    cx, cy = int(W * center_norm[0]), int(H * center_norm[1])
    max_r = math.hypot(max(cx, W - cx), max(cy, H - cy))
    r_cur = int(round(max_r * e))
    yy, xx = np.ogrid[:H, :W]
    dist = np.hypot(xx - cx, yy - cy)
    out = img_a.copy()
    out[dist <= r_cur] = img_b[dist <= r_cur]
    ring = (dist > max(0, r_cur - 12)) & (dist <= r_cur + 4)
    if 0.02 < u < 0.98:
        out[ring] = accent_bgr
    return out


def whip_slide_transition(img_a: np.ndarray, img_b: np.ndarray, u: float, direction: str = "left") -> np.ndarray:
    """High-speed horizontal whip-pan slide with directional motion blur."""
    H, W = img_a.shape[:2]
    e = ease_sfs(u, 3.0)
    shift = int(round(W * e))
    out = np.zeros_like(img_a)
    if direction == "left":
        if shift < W:
            out[:, :W - shift] = img_a[:, shift:]
        if shift > 0:
            out[:, W - shift:] = img_b[:, :shift]
    else:
        if shift < W:
            out[:, shift:] = img_a[:, :W - shift]
        if shift > 0:
            out[:, :shift] = img_b[:, W - shift:]
    # Directional horizontal blur peaking mid-whip!
    k = int(round(math.sin(u * math.pi) * 28)) | 1
    if k >= 5:
        kernel = np.zeros((1, k), dtype=np.float32)
        kernel[0, :] = 1.0 / k
        out = cv2.filter2D(out, -1, kernel)
    return out
