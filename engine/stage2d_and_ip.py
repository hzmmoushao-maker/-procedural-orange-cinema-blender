"""2D Compositor, Warm Halftone Evidence Board, 2D Pixel Conveyor Stage, Multi-Pose IP & Wipes.

Works seamlessly in BOTH render tiers without changing choreography code:
  - 'draft'  (854x480 @ 15fps fast review — scales all 1920x1080 logical coordinates proportionally!)
  - 'master' (1920x1080 @ 30fps full cinema delivery)
"""

import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw

from pixel_cast_kit import hex_rgba, load_cn_font, load_mono_font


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
# Timestamp-Locked Video Reader (Reads 15fps 480p Draft OR 30fps 1080p Master!)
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
    """Preloads a folder of keyed PNG poses and renders rhythmic 128 BPM beat swaps."""

    def __init__(self, ip_dir: Path, target_height_1080: int = 560, bpm: float = 128.0):
        self.ip_dir = Path(ip_dir)
        self.target_h = target_height_1080
        self.bpm = bpm
        self.cache: Dict[str, Image.Image] = {}

    def get_pose(self, pose_name: str) -> Optional[Image.Image]:
        if pose_name in self.cache:
            return self.cache[pose_name]
        fp = self.ip_dir / f"{pose_name}.png"
        if not fp.exists():
            return None
        im = Image.open(fp).convert("RGBA")
        bbox = im.getbbox()
        if bbox:
            im = im.crop(bbox)
        sc = self.target_h / float(max(1, im.height))
        im = im.resize((max(4, int(round(im.width * sc))), self.target_h), Image.Resampling.LANCZOS)
        self.cache[pose_name] = im
        return im

    def composite(self, canvas_1080: Image.Image, schedule: List[Tuple[float, str, int, str]], t: float) -> str:
        """Schedule entry: (start_t, pose_name, x_pos_1080, caption_text). Returns active caption."""
        cur = schedule[0]
        for row in schedule:
            if t >= row[0]:
                cur = row
        t0, pose, base_x, caption = cur
        im = self.get_pose(pose)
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


# ---------------------------------------------------------------------------
# Unified Sharp Dark-Bordered Pixel Floating Tags & Bottom Caption Bar
# (ZERO rounded modern SaaS pills — matches micro-voxel pixel language!)
# ---------------------------------------------------------------------------
_FONTS = {}


def _f(key: str):
    if key not in _FONTS:
        if key == "tag":
            _FONTS[key] = load_cn_font(36)
        elif key == "cap":
            _FONTS[key] = load_cn_font(34)
        elif key == "cnt_k":
            _FONTS[key] = load_mono_font(18)
        elif key == "cnt_v":
            _FONTS[key] = load_mono_font(62)
        elif key == "cnt_u":
            _FONTS[key] = load_cn_font(34)
        elif key == "card_k":
            _FONTS[key] = load_mono_font(16)
        elif key == "card_t":
            _FONTS[key] = load_cn_font(42)
        elif key == "card_s":
            _FONTS[key] = load_cn_font(22)
        elif key == "card_m":
            _FONTS[key] = load_mono_font(20)
        elif key == "stamp":
            _FONTS[key] = load_cn_font(38)
        elif key == "pix_sm":
            _FONTS[key] = load_mono_font(18)
    return _FONTS[key]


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
# 2D Warm Halftone Paper Board + 2D Side-View Pixel Verifier Stage (Native Python!)
# ---------------------------------------------------------------------------
_HALFTONE_BG_CACHE: Optional[Image.Image] = None


def get_halftone_paper_bg() -> Image.Image:
    """Cached warm editorial halftone dot paper background (luma <= 245, zero clipping!)."""
    global _HALFTONE_BG_CACHE
    if _HALFTONE_BG_CACHE is not None:
        return _HALFTONE_BG_CACHE.copy()
    arr = np.full((1080, 1920, 3), (239, 234, 224), dtype=np.uint8)
    # Subtle warm dot grid every 18px
    arr[9::18, 9::18] = (218, 212, 200)
    arr[9::18, 10::18] = (224, 218, 206)
    arr[10::18, 9::18] = (224, 218, 206)
    _HALFTONE_BG_CACHE = Image.fromarray(arr).convert("RGBA")
    return _HALFTONE_BG_CACHE.copy()


def draw_pixel_conveyor_stage(local_t: float, reject_local_t: float = 3.2, pass_local_t: float = 6.0,
                              scanner_label: str = "VERIFIER", accent=(242, 81, 20)) -> Image.Image:
    """Render a crisp 2D side-view pixel-art conveyor belt & verifier machine (1210x454)."""
    W, H = 605, 227
    im = Image.new("RGBA", (W, H), (24, 27, 40, 255))
    d = ImageDraw.Draw(im)

    # Pixel grid backdrop
    for x in range(0, W, 24):
        d.rectangle([x, 0, x + 1, H], fill=(32, 36, 54, 255))
    for y in range(0, H, 24):
        d.rectangle([0, y, W, y + 1], fill=(32, 36, 54, 255))

    rej_dt = local_t - reject_local_t
    pass_dt = local_t - pass_local_t
    is_rej = 0.0 <= rej_dt < 1.15
    is_pass = pass_dt >= 0.0

    # Conveyor belt base + rolling rollers
    d.rectangle([0, 166, W, 204], fill=(45, 50, 72, 255))
    d.rectangle([0, 162, W, 167], fill=(17, 19, 30, 255))
    d.rectangle([0, 202, W, 207], fill=(17, 19, 30, 255))
    shift = (local_t * 145.0) % 28.0
    for x in range(-28, W + 28, 28):
        rx = int(round(x + shift))
        d.rectangle([rx, 174, rx + 12, 196], fill=(83, 91, 122, 255))
        d.rectangle([rx + 3, 182, rx + 9, 188], fill=(*accent, 255))

    # Evenly spaced packets (136px gap — ZERO overlap!)
    f_sm = _f("pix_sm")
    for i in range(6):
        px = ((local_t * 145.0 + i * 136.0) % 816.0) - 96.0
        is_err = (i == 3 and (reject_local_t - 0.9) <= local_t < (reject_local_t + 1.4))
        dx, dy = px, 124.0
        if is_err and rej_dt >= 0.0:
            ru = clamp01(rej_dt / 0.65)
            dx = 248.0 - ru * 185.0
            dy = 124.0 - math.sin(ru * math.pi) * 95.0 - ru * 28.0
        passed = (dx > 296.0) and not is_err
        ix, iy = int(round(dx)), int(round(dy))
        d.rectangle([ix - 3, iy - 3, ix + 59, iy + 39], fill=(15, 17, 26, 255))
        fill_c = (225, 45, 57, 255) if is_err else ((*accent, 255) if (passed or is_pass) else (60, 68, 97, 255))
        d.rectangle([ix, iy, ix + 56, iy + 36], fill=fill_c)
        if is_err:
            d.text((ix + 28, iy + 18), "BUG!", fill=(255, 255, 255, 255), font=f_sm, anchor="mm")
        elif passed or is_pass:
            d.text((ix + 28, iy + 18), "OK", fill=(255, 255, 255, 255), font=f_sm, anchor="mm")
        else:
            d.rectangle([ix + 8, iy + 9, ix + 42, iy + 13], fill=(245, 245, 245, 255))
            d.rectangle([ix + 8, iy + 18, ix + 32, iy + 22], fill=(245, 245, 245, 255))
            d.rectangle([ix + 8, iy + 26, ix + 46, iy + 30], fill=(245, 245, 245, 255))

    # Central scanner gantry
    d.rectangle([240, 22, 354, 166], fill=(17, 20, 32, 255))
    d.rectangle([246, 28, 348, 82], fill=(42, 48, 69, 255))
    led_c = (225, 45, 57, 255) if is_rej else ((31, 168, 85, 255) if is_pass else (18, 22, 36, 255))
    d.rectangle([256, 36, 338, 72], fill=led_c)
    lbl = "REJECT!" if is_rej else ("0 ERR" if is_pass else scanner_label)
    d.text((297, 54), lbl, fill=(255, 255, 255, 255), font=f_sm, anchor="mm")

    # Laser beam
    lc = (225, 45, 57, 195) if is_rej else ((31, 168, 85, 185) if is_pass else (*accent, 185))
    d.rectangle([292, 82, 302, 164], fill=lc)
    d.rectangle([296, 82, 298, 164], fill=(255, 255, 255, 255))

    # Mechanical punch arm
    if 0.0 <= rej_dt < 0.75:
        ext = math.sin(clamp01(rej_dt / 0.35) * math.pi)
        arm_w = int(round(ext * 56))
        d.rectangle([242 - arm_w, 132, 242, 144], fill=(255, 210, 63, 255))
        d.rectangle([228 - arm_w, 122, 246 - arm_w, 154], fill=(225, 45, 57, 255))

    # Celebratory pixel confetti
    if is_pass:
        pu = clamp01(pass_dt / 1.2)
        for s in range(16):
            ang = (s / 16.0) * math.pi * 2.0
            rad = pu * (70.0 + (s % 3) * 35.0)
            sx = int(round(297 + math.cos(ang) * rad))
            sy = int(round(95 + math.sin(ang) * rad - pu * 22))
            scol = (*accent, 220) if (s % 2 == 0) else (255, 210, 63, 220)
            d.rectangle([sx, sy, sx + 8, sy + 8], fill=scol)

    return im.resize((1210, 454), Image.Resampling.NEAREST)


def render_evidence_board_frame(
    local_t: float,
    dur: float,
    doc_img: Optional[Image.Image],
    url_label: str = "primary-source.org · Verification Log",
    card_kicker: str = "VERIFICATION CHECK",
    card_title: str = "形式化核心校验",
    card_sub: str = "逐行验证 · 零容错",
    reject_local_t: float = 3.2,
    pass_local_t: float = 6.0,
    accent=(242, 81, 20),
) -> Image.Image:
    """Render a complete 1920x1080 2.5D animated warm halftone evidence board frame with
    unclipped foreground summary card + 3-stage push/crane/pullback camera choreography."""
    bg = get_halftone_paper_bg()
    stage = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))

    # 1. Upper-Right Primary Source Browser Card (610, 56, 1210x470)
    card_w, card_h = 1210, 470
    bcard = Image.new("RGBA", (card_w + 16, card_h + 16), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bcard)
    bd.rectangle([10, 12, card_w + 10, card_h + 12], fill=(22, 22, 22, 38))
    bd.rectangle([0, 0, card_w, card_h], fill=(244, 241, 234, 255), outline=(30, 32, 42, 255), width=3)
    bd.rectangle([0, 0, card_w, 44], fill=(29, 31, 40, 255))
    for idx, c in enumerate([(242, 81, 20), (255, 210, 63), (46, 204, 113)]):
        bd.ellipse([18 + idx * 22, 16, 30 + idx * 22, 28], fill=(*c, 255))
    bd.text((98, 22), url_label, fill=(220, 224, 234, 255), font=_f("card_k"), anchor="lm")

    if doc_img is not None:
        inner = doc_img.convert("RGBA")
        sc = (card_w - 6) / float(max(1, inner.width))
        inner = inner.resize((card_w - 6, max(4, int(round(inner.height * sc)))), Image.Resampling.LANCZOS)
        crop_inner = inner.crop((0, 0, card_w - 6, min(inner.height, card_h - 47)))
        bcard.paste(crop_inner, (3, 44))
    # Animated Blaze-Orange & Gold dual highlighter sweep!
    hl1 = ease_expo(clamp01((local_t - 0.8) / 0.85))
    if hl1 > 0.01:
        ow = int(round(650 * hl1))
        hl = Image.new("RGBA", (ow, 38), (*accent, 78))
        hd = ImageDraw.Draw(hl)
        hd.rectangle([0, 33, ow, 38], fill=(*accent, 255))
        bcard.alpha_composite(hl, (96, 174))
    hl2 = ease_expo(clamp01((local_t - (pass_local_t - 1.3)) / 0.75))
    if hl2 > 0.01:
        ow2 = int(round(480 * hl2))
        hl = Image.new("RGBA", (ow2, 32), (255, 210, 63, 108))
        hd = ImageDraw.Draw(hl)
        hd.rectangle([0, 28, ow2, 32], fill=(*accent, 255))
        bcard.alpha_composite(hl, (148, 360))
    stage.alpha_composite(bcard, (610, 56))

    # 2. Lower-Right 2D Side-View Pixel Verifier Machine (610, 558, 1210x454)
    pv = draw_pixel_conveyor_stage(local_t, reject_local_t, pass_local_t, accent=accent)
    stage.alpha_composite(pv, (610, 558))

    # Apply 3-stage motivated 2.5D camera transform onto `stage` (origin 68% x 50% -> ZERO static stall!)
    if local_t < 2.0:
        e = ease_sfs(clamp01(local_t / 2.0))
        cam_sc, cam_tx, cam_ty = lerp(0.96, 1.14, e), lerp(20, -18, e), lerp(16, 86, e)
    elif local_t < 4.25:
        e = ease_sfs(clamp01((local_t - 2.0) / 2.25))
        cam_sc, cam_tx, cam_ty = lerp(1.14, 1.21, e), lerp(-18, -24, e), lerp(86, -116, e)
    else:
        e = ease_expo(clamp01((local_t - 4.25) / max(0.5, dur - 4.25)), 2.4)
        cam_sc, cam_tx, cam_ty = lerp(1.21, 1.00, e), lerp(-24, 0, e), lerp(-116, 0, e)

    # Transform right-side stage smoothly around (1305, 540)
    nw, nh = int(round(1920 * cam_sc)), int(round(1080 * cam_sc))
    scaled = stage.resize((nw, nh), Image.Resampling.BILINEAR)
    ox = int(round(1305 - 1305 * cam_sc + cam_tx))
    oy = int(round(540 - 540 * cam_sc + cam_ty))
    bg.alpha_composite(scaled, (ox, oy))

    # 3. Unclipped Foreground Parallax Summary Card (left=66, top=56 — NEVER clips during zoom!)
    lcard = Image.new("RGBA", (508, 256), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lcard)
    ld.rectangle([8, 10, 504, 252], fill=(22, 22, 22, 42))
    ld.rectangle([0, 0, 496, 242], fill=(244, 240, 232, 255), outline=(30, 32, 43, 255), width=3)
    ld.rectangle([26, 24, 246, 54], fill=(30, 32, 43, 255))
    ld.text((38, 39), card_kicker, fill=(255, 210, 63, 255), font=_f("card_k"), anchor="lm")
    ld.text((26, 94), card_title, fill=(24, 26, 36, 255), font=_f("card_t"), anchor="lm")
    ld.text((26, 142), card_sub, fill=(74, 79, 96, 255), font=_f("card_s"), anchor="lm")
    # Live progress bar
    prog = 1.0 if local_t >= pass_local_t else (0.48 if reject_local_t <= local_t < reject_local_t + 1.25 else clamp01(local_t / max(0.5, pass_local_t)))
    bar_c = (225, 45, 57, 255) if (reject_local_t <= local_t < reject_local_t + 1.25) else ((31, 168, 85, 255) if local_t >= pass_local_t else (*accent, 255))
    ld.rectangle([26, 172, 468, 192], fill=(228, 223, 210, 255), outline=(30, 32, 43, 255), width=2)
    ld.rectangle([28, 174, 28 + int(438 * prog), 190], fill=bar_c)
    status_txt = "0 ERR · PASSED" if local_t >= pass_local_t else ("STRICT REJECT" if (reject_local_t <= local_t < reject_local_t + 1.25) else f"{int(prog * 100)}% SCANNING...")
    ld.text((26, 214), "STATUS", fill=(30, 32, 43, 255), font=_f("card_m"), anchor="lm")
    ld.text((468, 214), status_txt, fill=bar_c, font=_f("card_m"), anchor="rm")
    bg.alpha_composite(lcard, (66, 56))
    return bg


# ---------------------------------------------------------------------------
# Speed-Ramped Visual Transitions (ZERO Raw Hard Cuts!)
# ---------------------------------------------------------------------------
def mosaic_blend(img_a: np.ndarray, img_b: np.ndarray, u: float,
                 cols: int = 16, rows: int = 9, accent_bgr=(20, 81, 242)) -> np.ndarray:
    """Signature diagonal chunky pixel-block reveal wipe."""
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
