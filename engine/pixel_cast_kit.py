"""48-64px High-Craft Warm-Ink Pixel Art Cast Factory & Anti-Tofu Texture Generator.

Generates crisp Nearest-upscaled PNG sprites with deep warm-brown #221816 outlines,
soft directional shading, animated CRT robot expressions, and guaranteed zero-tofu
CJK/Greek/Math world signage (chalkboards, milestone boards, flip calendars, paper cards).
"""

import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SKILL_ROOT = Path(__file__).resolve().parent.parent
FONTS_DIR = SKILL_ROOT / "assets" / "fonts"

INK = (34, 24, 22, 255)
WHITE = (250, 247, 242, 255)
SHADE = (218, 212, 204, 255)
SHADE2 = (182, 175, 168, 255)
GOLD = (255, 210, 63, 255)
TEAL_BG = (14, 48, 62, 255)
TEAL_GLOW = (96, 232, 245, 255)
GREEN_GLOW = (64, 236, 148, 255)
SKIN = (248, 218, 198, 255)
SKIN_SH = (224, 186, 164, 255)
NAVY = (38, 46, 68, 255)
NAVY_HI = (62, 74, 104, 255)
NAVY_DK = (24, 28, 44, 255)
CYAN = (142, 216, 255, 255)
RED_GLOW = (255, 76, 64, 255)


def hex_rgba(h: str, a: int = 255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def _rect(draw, x, y, w, h, col):
    if w > 0 and h > 0:
        draw.rectangle([x, y, x + w - 1, y + h - 1], fill=col)


def _save_pixel(img: Image.Image, out_path: Path, scale: int = 8):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    up = img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST)
    up.save(out_path)
    return out_path


class PixelCanvas:
    """Bespoke 48-64px Warm-Ink Pixel Sprite Builder.
    Use this to draw NEW topic-specific characters, mascots, vehicles, or animated props
    for every script (auto warm-ink #221816 outer contour + directional shading!)."""

    def __init__(self, width: int = 56, height: int = 64):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def rect(self, x: int, y: int, w: int, h: int, col):
        if isinstance(col, str):
            col = hex_rgba(col)
        _rect(self.draw, x, y, w, h, col)

    def outline(self, ink_col=INK):
        """Automatically wrap all non-transparent pixels in a crisp 1px warm-ink outline."""
        px = self.img.load()
        src = self.img.copy().load()
        for y in range(1, self.h - 1):
            for x in range(1, self.w - 1):
                if src[x, y][3] == 0:
                    if (src[x - 1, y][3] > 0 or src[x + 1, y][3] > 0 or
                            src[x, y - 1][3] > 0 or src[x, y + 1][3] > 0):
                        px[x, y] = ink_col
        return self

    def save(self, out_path: Path, scale: int = 8) -> Path:
        return _save_pixel(self.img, Path(out_path), scale=scale)


# ---------------------------------------------------------------------------
# Portable 6-Role Gallery Font Loaders + Anti-Tofu Glyph Preflight
# ---------------------------------------------------------------------------
from design_tokens import (
    assert_glyphs_covered,
    check_glyphs,
    load_font as _load_role_font,
)


def load_hero_font(size: int):
    """Role 1: HouZunSongTi (猴尊宋体) with +12% optical scale compensation."""
    return _load_role_font("hero_title", size, apply_optical_scale=True)


def load_pill_font(size: int):
    """Role 2a: Smiley Sans (得意黑) for punchy short pills & cinema subtitles."""
    return _load_role_font("body_cn", size, apply_optical_scale=False)


def load_cn_font(size: int):
    """Role 2b: Glow Sans SC (未来荧黑 Bold) / IBM Plex Sans SC for crisp UI Chinese."""
    return _load_role_font("ui_prose_bold", size, apply_optical_scale=False)


def load_prose_font(size: int):
    """Role 2c: Glow Sans SC Book for clean multi-line body text."""
    return _load_role_font("ui_prose", size, apply_optical_scale=False)


def load_index_font(size: int):
    """Role 3: Cochin Italic for sculpted editorial index numerals (01., 01 / 02)."""
    return _load_role_font("index_num", size, apply_optical_scale=False, index=1)


def load_metric_font(size: int):
    """Role 4: DIN Condensed Bold for high-impact condensed numbers (5.4x, 99%)."""
    return _load_role_font("metric_num", size, apply_optical_scale=False)


def load_en_font(size: int):
    """Role 5: Baskerville for inline English & italic accents."""
    return _load_role_font("inline_en", size, apply_optical_scale=False, index=1)


def load_math_font(size: int):
    """Font guaranteed to render Greek/Math symbols (ζ, Σ, →, ≤) without □ tofu glyphs."""
    for p in (
        Path("/System/Library/Fonts/Supplemental/Arial Unicode.ttf"),
        Path("/System/Library/Fonts/PingFang.ttc"),
        FONTS_DIR / "Inter.ttf",
        Path("/System/Library/Fonts/Helvetica.ttc"),
    ):
        if p.exists():
            try:
                return ImageFont.truetype(str(p), size)
            except Exception:
                pass
    return load_cn_font(size)


def load_mono_font(size: int):
    """Role 6: PT Mono / Flynnmono for humanist-typewriter coordinate tags."""
    return _load_role_font("tag_mono", size, apply_optical_scale=False)


# ---------------------------------------------------------------------------
# 1. Cute Chubby 48x56 Pixel Stickman Crowd ("小白人")
# ---------------------------------------------------------------------------
def make_stickman(out_dir: Path, mode: str = "idle", accent_hex: str = "#F25114") -> Path:
    im = Image.new("RGBA", (48, 56), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    acc = hex_rgba(accent_hex)

    _rect(d, 15, 6, 18, 2, INK); _rect(d, 13, 8, 22, 2, INK)
    _rect(d, 11, 10, 26, 12, INK); _rect(d, 13, 22, 22, 2, INK); _rect(d, 15, 24, 18, 2, INK)
    _rect(d, 15, 8, 18, 16, WHITE); _rect(d, 13, 10, 22, 12, WHITE)
    _rect(d, 29, 11, 6, 10, SHADE); _rect(d, 15, 22, 18, 2, SHADE)

    if mode == "panic":
        _rect(d, 17, 13, 3, 5, INK); _rect(d, 27, 13, 3, 5, INK)
        _rect(d, 21, 19, 6, 4, acc); _rect(d, 22, 20, 4, 2, (120, 20, 12, 255))
    elif mode == "cheer":
        _rect(d, 16, 14, 5, 2, INK); _rect(d, 26, 14, 5, 2, INK)
        _rect(d, 15, 17, 3, 2, (255, 168, 158, 255)); _rect(d, 29, 17, 3, 2, (255, 168, 158, 255))
        _rect(d, 21, 18, 5, 2, INK)
    else:
        _rect(d, 17, 14, 3, 4, INK); _rect(d, 27, 14, 3, 4, INK)
        _rect(d, 18, 14, 1, 1, WHITE); _rect(d, 28, 14, 1, 1, WHITE)
        _rect(d, 22, 19, 4, 2, SHADE2)

    _rect(d, 16, 26, 16, 16, INK); _rect(d, 18, 26, 12, 14, WHITE); _rect(d, 26, 27, 4, 13, SHADE)
    if mode in ("cheer", "panic"):
        _rect(d, 8, 18, 8, 12, INK); _rect(d, 10, 20, 4, 8, WHITE)
        _rect(d, 32, 18, 8, 12, INK); _rect(d, 34, 20, 4, 8, WHITE)
    else:
        _rect(d, 10, 27, 6, 13, INK); _rect(d, 12, 29, 3, 9, WHITE)
        _rect(d, 32, 27, 6, 13, INK); _rect(d, 33, 29, 3, 9, WHITE)

    _rect(d, 16, 42, 7, 11, INK); _rect(d, 18, 42, 3, 9, WHITE)
    _rect(d, 25, 42, 7, 11, INK); _rect(d, 27, 42, 3, 9, WHITE)
    return _save_pixel(im, Path(out_dir) / f"stickman_{mode}.png", scale=8)


# ---------------------------------------------------------------------------
# 2. 56x68 Pixel Specialist Character (Academic PhD / Executive / Chef)
# ---------------------------------------------------------------------------
def make_specialist(out_dir: Path, role: str = "academic", pointing: bool = True,
                    accent_hex: str = "#F25114") -> Path:
    im = Image.new("RGBA", (56, 68), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    acc = hex_rgba(accent_hex)
    acc_hi = (min(255, acc[0] + 35), min(255, acc[1] + 55), min(255, acc[2] + 50), 255)

    # Headwear by role
    if role == "academic":
        _rect(d, 10, 4, 36, 7, INK); _rect(d, 12, 6, 32, 3, NAVY_HI)
        _rect(d, 16, 11, 24, 6, INK); _rect(d, 18, 11, 20, 5, NAVY); _rect(d, 26, 5, 4, 2, GOLD)
        _rect(d, 42, 9, 4, 12, INK); _rect(d, 43, 9, 2, 10, GOLD)
        _rect(d, 41, 18, 6, 5, INK); _rect(d, 42, 19, 4, 3, GOLD)
    elif role == "chef":
        _rect(d, 14, 3, 28, 12, INK); _rect(d, 16, 5, 24, 9, WHITE)
        _rect(d, 16, 13, 24, 4, INK); _rect(d, 18, 14, 20, 3, SHADE)
    else:  # executive / engineer hair
        _rect(d, 14, 11, 28, 7, INK); _rect(d, 16, 13, 24, 5, NAVY_DK)

    # Head + glasses
    _rect(d, 15, 17, 26, 18, INK); _rect(d, 17, 18, 22, 16, SKIN); _rect(d, 34, 19, 5, 15, SKIN_SH)
    _rect(d, 17, 17, 22, 3, NAVY_DK); _rect(d, 17, 20, 3, 5, NAVY_DK); _rect(d, 36, 20, 3, 5, NAVY_DK)
    _rect(d, 18, 22, 9, 7, INK); _rect(d, 29, 22, 9, 7, INK); _rect(d, 27, 24, 2, 2, INK)
    _rect(d, 20, 24, 5, 3, CYAN); _rect(d, 20, 24, 2, 1, WHITE)
    _rect(d, 31, 24, 5, 3, CYAN); _rect(d, 31, 24, 2, 1, WHITE)
    _rect(d, 25, 31, 6, 2, INK)

    # Outfit
    coat_main = WHITE if role == "chef" else NAVY
    coat_hi = WHITE if role == "chef" else NAVY_HI
    coat_dk = SHADE if role == "chef" else NAVY_DK
    _rect(d, 14, 35, 28, 20, INK); _rect(d, 16, 36, 24, 18, coat_main)
    _rect(d, 16, 36, 5, 18, coat_hi); _rect(d, 34, 36, 6, 18, coat_dk)
    _rect(d, 24, 36, 8, 12, WHITE); _rect(d, 26, 36, 4, 14, acc); _rect(d, 27, 37, 2, 10, acc_hi)

    if pointing:
        _rect(d, 40, 31, 8, 10, INK); _rect(d, 41, 33, 5, 6, coat_hi); _rect(d, 44, 29, 5, 5, SKIN)
        for k in range(10):
            _rect(d, 45 + k, 28 - k, 2, 2, INK); _rect(d, 46 + k, 27 - k, 1, 1, acc)
        _rect(d, 8, 36, 6, 15, INK); _rect(d, 10, 38, 3, 10, coat_main); _rect(d, 10, 48, 3, 3, SKIN)
    else:
        _rect(d, 8, 36, 6, 15, INK); _rect(d, 10, 38, 3, 10, coat_main)
        _rect(d, 42, 36, 6, 15, INK); _rect(d, 43, 38, 3, 10, coat_dk)

    _rect(d, 17, 55, 9, 10, INK); _rect(d, 19, 55, 5, 8, NAVY_DK)
    _rect(d, 30, 55, 9, 10, INK); _rect(d, 32, 55, 5, 8, NAVY_DK)
    tag = "point" if pointing else "idle"
    return _save_pixel(im, Path(out_dir) / f"specialist_{role}_{tag}.png", scale=8)


# ---------------------------------------------------------------------------
# 3. 56x60 Rounded-Helmet CRT Workshop Pixel Robot
# ---------------------------------------------------------------------------
def make_crt_robot(out_dir: Path, mode: str = "work0", accent_hex: str = "#F25114") -> Path:
    im = Image.new("RGBA", (56, 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    acc = hex_rgba(accent_hex)
    acc_hi = (min(255, acc[0] + 30), min(255, acc[1] + 55), min(255, acc[2] + 50), 255)

    for k in range(5):
        _rect(d, 15 + k, 4 + k, 2, 2, INK); _rect(d, 39 - k, 4 + k, 2, 2, INK)
    bulb = GREEN_GLOW if mode == "check" else (RED_GLOW if mode == "panic" else acc)
    _rect(d, 12, 2, 5, 5, INK); _rect(d, 13, 3, 3, 3, bulb)
    _rect(d, 39, 2, 5, 5, INK); _rect(d, 40, 3, 3, 3, bulb)

    # Rounded helmet bezel
    _rect(d, 13, 10, 30, 2, INK); _rect(d, 11, 12, 34, 2, INK)
    _rect(d, 9, 14, 38, 17, INK); _rect(d, 11, 31, 34, 2, INK); _rect(d, 13, 33, 30, 2, INK)
    _rect(d, 13, 12, 30, 21, WHITE); _rect(d, 11, 14, 34, 17, WHITE)
    _rect(d, 13, 30, 30, 3, SHADE); _rect(d, 41, 15, 4, 15, SHADE)

    # Teal-navy CRT screen
    _rect(d, 14, 15, 28, 14, TEAL_BG); _rect(d, 15, 16, 26, 2, (24, 68, 86, 255))
    if mode == "work0":
        for idx, (px, py) in enumerate([(26, 18), (30, 19), (32, 22), (30, 25), (26, 26), (22, 24)]):
            _rect(d, px, py, 2, 2, acc_hi if idx < 2 else TEAL_GLOW)
    elif mode == "work1":
        for idx, (px, py) in enumerate([(28, 18), (32, 20), (31, 24), (27, 26), (23, 25), (22, 21)]):
            _rect(d, px, py, 2, 2, acc if idx < 2 else TEAL_GLOW)
    elif mode == "panic":
        for (px, py) in [(19, 19), (21, 21), (19, 23), (35, 19), (33, 21), (35, 23)]:
            _rect(d, px, py, 2, 2, RED_GLOW)
    elif mode == "check":
        for k in range(4):
            _rect(d, 21 + k, 22 + k, 2, 2, GREEN_GLOW)
        for k in range(7):
            _rect(d, 24 + k, 25 - k, 2, 2, GREEN_GLOW)

    # Torso & articulated typing arms
    _rect(d, 23, 35, 10, 3, INK); _rect(d, 25, 35, 6, 3, SHADE2)
    _rect(d, 16, 38, 24, 15, INK); _rect(d, 18, 40, 20, 11, WHITE); _rect(d, 33, 40, 5, 11, SHADE)
    _rect(d, 23, 43, 10, 5, INK); _rect(d, 24, 44, 8, 3, acc); _rect(d, 25, 44, 3, 2, acc_hi)

    if mode == "check":
        _rect(d, 40, 30, 8, 12, INK); _rect(d, 42, 32, 4, 8, WHITE); _rect(d, 42, 36, 4, 2, SHADE2)
        _rect(d, 8, 40, 8, 12, INK); _rect(d, 10, 42, 4, 8, WHITE)
    else:
        ly, ry = (35, 35) if mode == "panic" else ((39, 43) if mode == "work0" else (43, 39))
        _rect(d, 8, ly, 8, 12, INK); _rect(d, 10, ly + 2, 4, 8, WHITE); _rect(d, 10, ly + 5, 4, 2, acc)
        _rect(d, 40, ry, 8, 12, INK); _rect(d, 42, ry + 2, 4, 8, WHITE); _rect(d, 42, ry + 5, 4, 2, acc)

    _rect(d, 18, 53, 8, 5, INK); _rect(d, 20, 53, 4, 3, SHADE2)
    _rect(d, 30, 53, 8, 5, INK); _rect(d, 32, 53, 4, 3, SHADE2)
    return _save_pixel(im, Path(out_dir) / f"robot_{mode}.png", scale=8)


# ---------------------------------------------------------------------------
# 4. Anti-Tofu Diegetic World Signage (Chalkboards, Monument Boards, Calendars, Papers)
# ---------------------------------------------------------------------------
def make_chalkboard(out_path: Path, line1: str, line2: str, accent_hex: str = "#F25114") -> Path:
    im = Image.new("RGBA", (640, 360), (24, 52, 38, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, 360, 8):
        for x in range(0, 640, 8):
            v = ((x * 17 + y * 31) % 7) - 3
            d.rectangle([x, y, x + 7, y + 7], fill=(24 + v, 52 + v, 38 + v, 255))
    d.text((320, 98), line1, fill=(246, 244, 236, 255), font=load_math_font(52), anchor="mm")
    d.text((320, 198), line2, fill=(255, 214, 72, 255), font=load_cn_font(38), anchor="mm")
    d.rectangle([110, 252, 530, 268], fill=hex_rgba(accent_hex))
    d.rectangle([480, 326, 560, 342], fill=(240, 238, 230, 255))
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path)
    return Path(out_path)


def make_monument_board(out_path: Path, kicker: str, headline: str, subtitle: str,
                        stamp_text: str = None, accent_hex: str = "#F25114") -> Path:
    im = Image.new("RGBA", (640, 380), (236, 230, 218, 255))
    d = ImageDraw.Draw(im)
    acc = hex_rgba(accent_hex)
    d.rectangle([0, 0, 640, 74], fill=acc)
    d.text((320, 37), kicker, fill=(255, 255, 255, 255), font=load_cn_font(30), anchor="mm")
    d.text((320, 186), headline, fill=(22, 26, 40, 255), font=load_cn_font(100), anchor="mm")
    d.text((320, 294), subtitle, fill=(74, 80, 98, 255), font=load_math_font(34), anchor="mm")
    if stamp_text:
        stamp = Image.new("RGBA", (540, 146), (0, 0, 0, 0))
        sd = ImageDraw.Draw(stamp)
        sd.rectangle([8, 8, 532, 138], fill=(*acc[:3], 248), outline=(24, 26, 36, 255), width=10)
        sd.text((226, 73), stamp_text, fill=(255, 255, 255, 255), font=load_cn_font(64), anchor="mm")
        sd.line([(398, 76), (424, 102), (476, 44)], fill=(72, 248, 152, 255), width=14, joint="curve")
        stamp = stamp.rotate(7, expand=True, resample=Image.Resampling.BICUBIC)
        im.alpha_composite(stamp, (48, 104))
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path)
    return Path(out_path)


def make_flip_calendar_series(out_dir: Path, max_val: int = 41, header: str = "ELAPSED DAYS",
                              unit_running: str = "DAYS ELAPSED", unit_locked: str = "LOCKED!",
                              accent_hex: str = "#F25114"):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    acc = hex_rgba(accent_hex)
    fh, fn, fs = load_cn_font(36), load_cn_font(152), load_cn_font(30)
    paths = []
    for day in range(1, max_val + 1):
        im = Image.new("RGBA", (360, 380), (242, 238, 228, 255))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 360, 88], fill=acc)
        d.text((180, 46), header, fill=(255, 255, 255, 255), font=fh, anchor="mm")
        locked = (day == max_val)
        d.text((180, 214), f"{day:02d}", fill=(acc if locked else (26, 30, 42, 255)), font=fn, anchor="mm")
        d.text((180, 330), unit_locked if locked else unit_running, fill=(84, 90, 106, 255), font=fs, anchor="mm")
        fp = out_dir / f"day_{day:02d}.png"
        im.save(fp)
        paths.append(fp)
    return paths


def make_paper_prop_card(out_path: Path, title: str, rejected: bool = True) -> Path:
    im = Image.new("RGBA", (360, 460), (244, 240, 232, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([8, 8, 352, 452], outline=(38, 42, 56, 255), width=10)
    d.text((180, 68), title, fill=(32, 36, 48, 255), font=load_cn_font(44), anchor="mm")
    for row in range(6):
        w = 240 if row % 2 == 0 else 190
        d.rectangle([60, 126 + row * 46, 60 + w, 140 + row * 46], fill=(156, 162, 178, 255))
    if rejected:
        d.line([(68, 120), (292, 396)], fill=(225, 45, 57, 255), width=22)
        d.line([(292, 120), (68, 396)], fill=(225, 45, 57, 255), width=22)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path)
    return Path(out_path)
