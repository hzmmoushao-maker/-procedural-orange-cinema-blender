"""48-64px Warm-Ink Pixel Sprite Canvas & 6-Role Gallery Font Loaders (ZERO Pre-Baked Characters/Props!).

ANTI-TEMPLATE RULE:
This module intentionally ships ZERO hardcoded characters, chalkboards, calendars, or prop cards
so every new film invents 100% original topic-native sprites with `PixelCanvas` and crisp 1px
editorial screens with `design_tokens.py` + `stage2d_and_ip.py`.
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SKILL_ROOT = Path(__file__).resolve().parent.parent
FONTS_DIR = SKILL_ROOT / "assets" / "fonts"

INK = (34, 24, 22, 255)
WHITE = (250, 247, 242, 255)
SHADE = (218, 212, 204, 255)
SHADE2 = (182, 175, 168, 255)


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

