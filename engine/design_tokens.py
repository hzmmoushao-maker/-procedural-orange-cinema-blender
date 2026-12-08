"""16:9 Editorial Monochrome UI & Typography Design System (v2.0) — Single Source of Truth.

Orthogonal 2 x 2 Monochrome Architecture (ZERO Yellow / ZERO Gold / ZERO Warm Beige!):
  - Surfaces (`data-surface`):
      1. `paper` : Matte Silver-Grey Collage Grid (#ECECEB + 48px rgba(12,13,16,0.085) grid + #FFFFFF cards + #0C0D10 ink)
      2. `noir`  : Full-Bleed Crumpled Matte Black (#08090C + 0%-sat fine grain + #FFFFFF stark ink + ambient accent aura)
  - Switchable High-Voltage Accents (`data-accent`):
      1. `orange`: Pure Blaze Orange (#F25114) — Procedural Orange Cinema signature
      2. `klein` : Klein Electric Blue (#0038FF / #0A3BFF) — Editorial Gallery signature
  - Locked 6-Role Typography:
      hero_title (HouZunSongTi + opticalStroke), body_cn (Smiley Sans / Glow Sans SC),
      index_num (Cochin Italic), metric_num (DIN Condensed Bold),
      inline_en (Baskerville + 520px 6%-ink BG bleed), tag_mono (PT Mono).
  - Automated `assert_glyphs_covered()` fontTools preflight prevents □ tofu boxes.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple, Union
from urllib.parse import quote

from PIL import ImageFont

try:
    from fontTools.ttLib import TTFont
except ImportError:
    TTFont = None

SKILL_ROOT = Path(__file__).resolve().parent.parent
SKILL_FONTS = SKILL_ROOT / "assets" / "fonts"
USER_FONTS = Path.home() / "Library" / "Fonts"
SYS_FONTS = Path("/System/Library/Fonts")
SUPP_FONTS = SYS_FONTS / "Supplemental"

# ---------------------------------------------------------------------------
# 1. Locked 6-Role Font Registry (Local Mac Gallery Fonts + Portable Fallbacks)
# ---------------------------------------------------------------------------
FONT_PATHS: Dict[str, List[Path]] = {
    "hero_title": [
        USER_FONTS / "猴尊宋体(1).ttf",
        USER_FONTS / "猴尊宋体.ttf",
        SKILL_FONTS / "HouZunSongTi.ttf",
        SUPP_FONTS / "Songti.ttc",
        SKILL_FONTS / "DingTalkJinBuTi.ttf",
        SYS_FONTS / "PingFang.ttc",
    ],
    "body_cn": [
        USER_FONTS / "得意黑.otf",
        SKILL_FONTS / "SmileySans.otf",
        USER_FONTS / "未来荧黑-Bold.otf",
        SKILL_FONTS / "DingTalkJinBuTi.ttf",
        SYS_FONTS / "PingFang.ttc",
    ],
    "ui_prose_bold": [
        USER_FONTS / "未来荧黑-Bold.otf",
        USER_FONTS / "IBM_Plex_Sans_SC_zitidi.com.ttf",
        SYS_FONTS / "PingFang.ttc",
        SKILL_FONTS / "DingTalkJinBuTi.ttf",
    ],
    "ui_prose": [
        USER_FONTS / "未来荧黑-Book.otf",
        USER_FONTS / "IBM_Plex_Sans_SC_zitidi.com.ttf",
        SYS_FONTS / "PingFang.ttc",
        SKILL_FONTS / "DingTalkJinBuTi.ttf",
    ],
    "index_num": [
        SUPP_FONTS / "Cochin.ttc",
        SUPP_FONTS / "Baskerville.ttc",
        SKILL_FONTS / "Inter.ttf",
    ],
    "metric_num": [
        SUPP_FONTS / "DIN Condensed Bold.ttf",
        SUPP_FONTS / "DIN Alternate Bold.ttf",
        SKILL_FONTS / "Inter.ttf",
    ],
    "inline_en": [
        SUPP_FONTS / "Baskerville.ttc",
        SUPP_FONTS / "Cochin.ttc",
        SKILL_FONTS / "Inter.ttf",
    ],
    "tag_mono": [
        SUPP_FONTS / "PTMono.ttc",
        USER_FONTS / "Flynnmono-Normal.otf",
        SYS_FONTS / "Menlo.ttc",
        SKILL_FONTS / "Inter.ttf",
    ],
}

DISPLAY_OPTICAL_SCALE = 1.12  # Songti faces look ~12% visually smaller than Gothic/Sans


def resolve_font_path(role: str) -> Path:
    candidates = FONT_PATHS.get(role, FONT_PATHS["ui_prose"])
    for p in candidates:
        if p.exists():
            return p
    raise FileNotFoundError(f"No font file found for role '{role}': {candidates}")


def load_font(role: str, size: int, apply_optical_scale: bool = True, index: int = 0) -> ImageFont.FreeTypeFont:
    try:
        path = resolve_font_path(role)
        px = int(round(size * DISPLAY_OPTICAL_SCALE)) if (role == "hero_title" and apply_optical_scale) else int(size)
        if path.suffix.lower() == ".ttc":
            try:
                return ImageFont.truetype(str(path), px, index=index)
            except Exception:
                return ImageFont.truetype(str(path), px)
        return ImageFont.truetype(str(path), px)
    except Exception:
        return ImageFont.load_default()


def font_file_uri(role: str) -> str:
    return "file://" + quote(str(resolve_font_path(role)))


# ---------------------------------------------------------------------------
# 2. Automated Glyph Coverage Preflight (Eliminates □ Tofu Boxes Forever!)
# ---------------------------------------------------------------------------
_CMAP_CACHE: Dict[Path, set] = {}


def _get_cmap(font_path: Path) -> set:
    if font_path not in _CMAP_CACHE:
        if TTFont is None:
            return set()
        tt = TTFont(str(font_path), fontNumber=0) if font_path.suffix.lower() == ".ttc" else TTFont(str(font_path))
        _CMAP_CACHE[font_path] = set(tt.getBestCmap().keys())
        tt.close()
    return _CMAP_CACHE[font_path]


def check_glyphs(text: str, role: str = "hero_title") -> List[Tuple[str, str]]:
    if TTFont is None:
        return []
    cmap = _get_cmap(resolve_font_path(role))
    missing: List[Tuple[str, str]] = []
    seen = set()
    for ch in text:
        if ch.isspace() or ch in seen:
            continue
        seen.add(ch)
        if ord(ch) not in cmap:
            missing.append((ch, f"U+{ord(ch):04X}"))
    return missing


def assert_glyphs_covered(texts_by_role: Dict[str, Iterable[str]]) -> None:
    errors = []
    for role, texts in texts_by_role.items():
        combined = "".join(texts)
        miss = check_glyphs(combined, role=role)
        if miss:
            miss_str = ", ".join(f"'{c}' ({u})" for c, u in miss)
            errors.append(f"[{role}: {resolve_font_path(role).name}] missing: {miss_str}")
    if errors:
        raise ValueError("Glyph coverage check FAILED (would cause □ tofu boxes):\n  " + "\n  ".join(errors))


# ---------------------------------------------------------------------------
# 3. Orthogonal 2 x 2 Monochrome Palette (ZERO Yellow / ZERO Gold / ZERO Beige!)
# ---------------------------------------------------------------------------
SURFACES: Dict[str, Dict[str, str]] = {
    "paper": {
        "bg": "#ECECEB",
        "bg_spot_hi": "rgba(255, 255, 255, 0.62)",
        "bg_spot_edge": "rgba(190, 192, 198, 0.44)",
        "bg_grid": "rgba(12, 13, 16, 0.085)",
        "bg_bleed": "rgba(12, 13, 16, 0.058)",
        "surface": "#FFFFFF",
        "surface_2": "#E4E5E7",
        "surface_invert": "#0C0D10",
        "border": "rgba(12, 13, 16, 0.14)",
        "border_strong": "rgba(12, 13, 16, 0.28)",
        "text": "#0C0D10",
        "text_sub": "#525763",
        "text_dim": "#8C919C",
        "edge_idle": "#7B808C",
        "bar_muted": "rgba(12, 13, 16, 0.30)",
        "bar_faint": "rgba(12, 13, 16, 0.14)",
        "shadow_card": "0 18px 48px rgba(12, 13, 16, 0.08), 0 2px 8px rgba(12, 13, 16, 0.04)",
        "shadow_float": "0 30px 76px rgba(12, 13, 16, 0.15), 0 4px 14px rgba(12, 13, 16, 0.06)",
        "sub_bg": "rgba(12, 13, 16, 0.78)",
        "defocus_filter": "blur(6.5px) brightness(0.76) saturate(0)",
    },
    "noir": {
        "bg": "#08090C",
        "bg_spot_hi": "rgba(255, 255, 255, 0.035)",
        "bg_spot_edge": "rgba(0, 0, 0, 0.52)",
        "bg_grid": "rgba(255, 255, 255, 0.042)",
        "bg_bleed": "rgba(255, 255, 255, 0.042)",
        "surface": "#111318",
        "surface_2": "#191C24",
        "surface_invert": "#FFFFFF",
        "border": "rgba(255, 255, 255, 0.13)",
        "border_strong": "rgba(255, 255, 255, 0.26)",
        "text": "#FFFFFF",
        "text_sub": "#989EA9",
        "text_dim": "#5C626E",
        "edge_idle": "#5C626E",
        "bar_muted": "rgba(255, 255, 255, 0.34)",
        "bar_faint": "rgba(255, 255, 255, 0.14)",
        "shadow_card": "0 26px 64px rgba(0, 0, 0, 0.62), 0 0 0 1px rgba(255, 255, 255, 0.07)",
        "shadow_float": "0 38px 92px rgba(0, 0, 0, 0.78), 0 0 0 1px rgba(255, 255, 255, 0.12)",
        "sub_bg": "rgba(8, 9, 12, 0.58)",
        "defocus_filter": "blur(7.5px) brightness(0.48) saturate(0)",
    },
}

ACCENTS: Dict[str, Dict[str, str]] = {
    "orange": {
        "accent": "#F25114",
        "accent_poster": "#F25114",
        "accent_soft": "rgba(242, 81, 20, 0.11)",
        "accent_soft_noir": "rgba(242, 81, 20, 0.18)",
        "accent_glow": "rgba(242, 81, 20, 0.34)",
        "accent_aura_paper": "rgba(242, 81, 20, 0.055)",
        "accent_aura_noir": "rgba(242, 81, 20, 0.24)",
        "accent_ink": "#FFFFFF",
        "accent_label": "BLAZE ORANGE #F25114",
    },
    "klein": {
        "accent": "#0038FF",
        "accent_poster": "#0A3BFF",
        "accent_soft": "rgba(0, 56, 255, 0.10)",
        "accent_soft_noir": "rgba(0, 56, 255, 0.22)",
        "accent_glow": "rgba(0, 56, 255, 0.38)",
        "accent_aura_paper": "rgba(0, 56, 255, 0.075)",
        "accent_aura_noir": "rgba(0, 56, 255, 0.32)",
        "accent_ink": "#FFFFFF",
        "accent_label": "KLEIN BLUE #0038FF",
    },
}

EMERGENCY_CRIMSON = "#E61E2A"


def hex_rgb(hex_str: str) -> Tuple[int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def resolve_accent_rgb(accent: Union[str, Tuple[int, int, int]]) -> Tuple[int, int, int]:
    if isinstance(accent, str):
        if accent in ACCENTS:
            return hex_rgb(ACCENTS[accent]["accent"])
        if accent.startswith("#") and len(accent) >= 7:
            return hex_rgb(accent)
        return hex_rgb(ACCENTS["orange"]["accent"])
    return (int(accent[0]), int(accent[1]), int(accent[2]))


# ---------------------------------------------------------------------------
# 4. Locked 1920x1080 (16:9) Safe-Zone Contract (Zero Overlap Guarantee!)
# ---------------------------------------------------------------------------
CANVAS_W, CANVAS_H = 1920, 1080


@dataclass(frozen=True)
class Rect:
    x: int
    y: int
    w: int
    h: int


SAFE_16X9: Dict[str, Rect] = {
    "canvas": Rect(0, 0, 1920, 1080),
    "outer_margin": Rect(72, 44, 1776, 992),
    "top_tag_left": Rect(72, 42, 620, 88),
    "top_tag_right": Rect(1228, 42, 620, 88),
    "stage_full": Rect(88, 118, 1744, 800),
    "stage_ip_right": Rect(72, 110, 1300, 800),
    "stage_ip_left": Rect(548, 110, 1300, 800),
    # Generous Cinema-Host IP Proportions (v4.0.0: 58-68% screen height in 3D/mixed, up to 78% in 2D/2.5D!)
    "ip_bay_left": Rect(16, 360, 520, 720),
    "ip_bay_right": Rect(1384, 360, 520, 720),
    "ip_stage_half_left": Rect(40, 240, 880, 840),
    "ip_stage_half_right": Rect(1000, 240, 880, 840),
    "ip_stage_center": Rect(520, 240, 880, 840),
    # Mobile-First Bold Cinema Subtitle Zone (sits cleanly centered in front of lower torso hem!)
    "subtitle_zone": Rect(200, 932, 1520, 122),
}

# ---------------------------------------------------------------------------
# 4b. Mobile-First Self-Media Typography Floors at 1920x1080 (v4.0.0)
# Designed so EVERY readable word survives 6-inch phone screens (390px wide)!
# ---------------------------------------------------------------------------
MOBILE_TYPE_FLOOR_1080P: Dict[str, int] = {
    "hero_keyword_min": 96,   # 96-220px monumental focus word / key thesis
    "metric_num_min": 88,     # 88-180px DIN Condensed KPI / countdown / multiplier
    "section_title_min": 52,  # 52-76px top chapter / card header
    "subtitle_cn_min": 54,    # 54-62px bold bottom spoken caption (clear on 390px phone!)
    "card_title_min": 46,     # 46-64px punchy card headline (<= 10 chars)
    "card_body_min": 36,      # 36-46px short scannable phrase ONLY (ban dense micro-paragraphs!)
    "label_kicker_min": 26,   # 26-32px crisp coordinate/tag header (absolute minimum readable text!)
}

# ---------------------------------------------------------------------------
# 5. 2.5D Motion Physics & Focus Grammar Constants
# ---------------------------------------------------------------------------
MOTION_25D = {
    "ease_brake": "cubic-bezier(0.22, 0.90, 0.28, 1.00)",
    "ease_editorial": "cubic-bezier(0.70, 0.00, 0.30, 1.00)",
    "ease_cinema": "cubic-bezier(0.44, 0.00, 0.56, 1.00)",
    "ease_out": "cubic-bezier(0.16, 1.00, 0.30, 1.00)",
    "ease_back": "cubic-bezier(0.34, 1.38, 0.64, 1.00)",
    "ease_in": "cubic-bezier(0.55, 0.00, 0.90, 0.40)",
    "entry_blur_px": 14.0,
    "exit_blur_px": 11.0,
    "defocus_blur_px": 7.5,
    "photo_border_px": 10,
    "app_icon_radius_ratio": 0.225,
}

# ---------------------------------------------------------------------------
# 6. Monochrome Vector SVG Icon Set (1.75px stroke — ZERO System Emojis!)
# ---------------------------------------------------------------------------
ICON_SVG: Dict[str, str] = {
    "cpu": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><rect x="6" y="6" width="12" height="12" rx="2"/><rect x="9.5" y="9.5" width="5" height="5"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/></svg>',
    "file": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="8" y1="13" x2="16" y2="13"/><line x1="8" y1="17" x2="13" y2="17"/></svg>',
    "code": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/><line x1="14" y1="4" x2="10" y2="20"/></svg>',
    "slides": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="13" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/><line x1="7.5" y1="9.5" x2="16.5" y2="9.5"/><line x1="7.5" y1="13" x2="12.5" y2="13"/></svg>',
    "search": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"/><line x1="20" y1="20" x2="16.2" y2="16.2"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><polyline points="3 7 12 13 21 7"/></svg>',
    "chart": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><line x1="4" y1="20" x2="20" y2="20"/><rect x="6" y="12" width="3" height="8" rx="0.5"/><rect x="11" y="7" width="3" height="13" rx="0.5"/><rect x="16" y="4" width="3" height="16" rx="0.5"/></svg>',
    "zap": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><polygon points="13 2 4 14 11.5 14 10.5 22 20 10 12.5 10 13 2"/></svg>',
    "terminal": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="16" rx="2"/><polyline points="7 10 10 12.5 7 15"/><line x1="12" y1="15" x2="17" y2="15"/></svg>',
    "layers": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 3 21 8 12 13 3 8 12 3"/><polyline points="3 13 12 18 21 13"/><polyline points="3 17.5 12 22 21 17.5"/></svg>',
    "clock": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15.5 14"/></svg>',
}


def generate_css(out_path: Optional[Path] = None) -> str:
    """Emit unified CSS variables & atomic editorial classes (NO rigid slide templates!)."""
    css = f"""/* AUTO-GENERATED by engine/design_tokens.py — 16:9 Editorial Monochrome UI System v8.0.0 */
@font-face {{
  font-family: "HouZun";
  src: url("{font_file_uri('hero_title')}");
  font-weight: 100 900;
  font-style: normal;
}}
@font-face {{
  font-family: "SmileySans";
  src: url("{font_file_uri('body_cn')}");
  font-weight: 100 900;
  font-style: normal;
}}
@font-face {{
  font-family: "EditorialSans";
  src: url("{font_file_uri('ui_prose')}");
  font-weight: 400 500;
  font-style: normal;
}}
@font-face {{
  font-family: "EditorialSans";
  src: url("{font_file_uri('ui_prose_bold')}");
  font-weight: 600 900;
  font-style: normal;
}}
@font-face {{
  font-family: "DINCondBold";
  src: url("{font_file_uri('metric_num')}");
  font-weight: 100 900;
  font-style: normal;
}}

:root {{
  --font-hero: "HouZun", "Songti SC", serif;
  --font-pill: "SmileySans", "EditorialSans", "PingFang SC", sans-serif;
  --font-prose: "EditorialSans", "IBM Plex Sans SC", "PingFang SC", sans-serif;
  --font-index: "Cochin", "Baskerville", Georgia, serif;
  --font-metric: "DINCondBold", "DIN Condensed", "HouZun", "EditorialSans", sans-serif;
  --font-en: "Baskerville", Georgia, "Times New Roman", serif;
  --font-mono: "PT Mono", Menlo, monospace;

  --crimson: {EMERGENCY_CRIMSON};
  --ease-brake: {MOTION_25D['ease_brake']};
  --ease-editorial: {MOTION_25D['ease_editorial']};
  --ease-cinema: {MOTION_25D['ease_cinema']};
  --ease-out: {MOTION_25D['ease_out']};
  --ease-back: {MOTION_25D['ease_back']};
  --ease-in: {MOTION_25D['ease_in']};
  --radius-sm: 6px;
  --radius-md: 12px;
  --radius-lg: 18px;

  /* Mobile-First Self-Media Type Floors at 1920x1080 (legible on 390px phones!) */
  --fs-hero: {MOBILE_TYPE_FLOOR_1080P['hero_keyword_min']}px;
  --fs-metric: {MOBILE_TYPE_FLOOR_1080P['metric_num_min']}px;
  --fs-section: {MOBILE_TYPE_FLOOR_1080P['section_title_min']}px;
  --fs-subtitle: {MOBILE_TYPE_FLOOR_1080P['subtitle_cn_min']}px;
  --fs-card-title: {MOBILE_TYPE_FLOOR_1080P['card_title_min']}px;
  --fs-card-body: {MOBILE_TYPE_FLOOR_1080P['card_body_min']}px;
  --fs-label: {MOBILE_TYPE_FLOOR_1080P['label_kicker_min']}px;
}}
"""
    for s_name, toks in SURFACES.items():
        sel = f':root, [data-surface="{s_name}"]' if s_name == "paper" else f'[data-surface="{s_name}"]'
        lines = [f"  --{k.replace('_', '-')}: {v};" for k, v in toks.items()]
        css += f"\n{sel} {{\n" + "\n".join(lines) + "\n}\n"

    for a_name, toks in ACCENTS.items():
        sel = f':root, [data-accent="{a_name}"]' if a_name == "orange" else f'[data-accent="{a_name}"]'
        lines = [f"  --{k.replace('_', '-')}: {v};" for k, v in toks.items()]
        css += f"\n{sel} {{\n" + "\n".join(lines) + "\n}\n"

    css += """
/* Atomic Editorial Primitives (Style & Physics ONLY — never rigid page templates!) */
.ed-surface-paper { background: var(--bg); color: var(--text); font-family: var(--font-prose); }
.ed-grid-paper {
  background-image:
    linear-gradient(to right, var(--bg-grid) 1px, transparent 1px),
    linear-gradient(to bottom, var(--bg-grid) 1px, transparent 1px);
  background-size: 48px 48px;
}
.ed-grid-noir {
  background-image:
    linear-gradient(to right, var(--bg-grid) 1px, transparent 1px),
    linear-gradient(to bottom, var(--bg-grid) 1px, transparent 1px);
  background-size: 64px 64px;
}
.ed-bleed-word {
  font-family: var(--font-en);
  font-weight: 700;
  font-size: 480px;
  line-height: 0.85;
  color: var(--bg-bleed);
  white-space: nowrap;
  pointer-events: none;
  user-select: none;
}
.ed-hero-key {
  font-family: var(--font-hero);
  font-synthesis: none;
  line-height: 1.06;
  letter-spacing: 0.08em;
  color: var(--text);
  -webkit-text-stroke: 0.40px currentColor;
  paint-order: stroke fill;
}
.ed-metric-unit {
  font-family: var(--font-hero);
  font-weight: 400;
  font-synthesis: none;
}
.ed-video-hero-plate {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 18px;
  padding: 40px 56px;
  border-radius: var(--radius-md);
  background: rgba(8, 9, 12, 0.72);
  border: 1px solid rgba(255, 255, 255, 0.14);
  box-shadow: 0 30px 76px rgba(0, 0, 0, 0.65);
  color: #FFFFFF;
  font-synthesis: none;
}
.ed-video-hero-plate::before {
  content: "";
  display: block;
  width: 72px;
  height: 4px;
  background: var(--accent);
  border-radius: 2px;
}
.ed-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-card);
}
.ed-card-active {
  background: var(--surface);
  border: 1.5px solid var(--accent);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-float), 0 0 0 4px var(--accent-soft);
}
.ed-focus-dim {
  filter: var(--defocus-filter);
  transform: scale(0.965);
  opacity: 0.74;
}
.ed-fall-away {
  filter: grayscale(1) brightness(0.90);
  opacity: 0.54;
  transform: translateY(30px) rotate(-5.5deg);
}
.ed-photo-mat {
  background: #FFFFFF;
  padding: 10px 10px 14px;
  border-radius: 0;
  box-shadow: 0 28px 68px rgba(0, 0, 0, 0.50);
}
.ed-stamp-paper {
  display: inline-block;
  border: 4px solid var(--crimson);
  color: var(--crimson);
  padding: 8px 26px;
  font-family: var(--font-hero);
  font-size: 40px;
  letter-spacing: 0.14em;
  transform: rotate(-10deg);
  mix-blend-mode: multiply;
}
.ed-accent-pill {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  width: max-content;
  white-space: nowrap;
  background: var(--accent);
  color: var(--accent-ink);
  font-family: var(--font-pill);
  font-size: 26px;
  letter-spacing: 0.05em;
  padding: 8px 20px;
  border-radius: 6px;
}

/* v5.0.0 Anti-Card-Spam Frameless Editorial Primitives (>=70% of 2.5D beats MUST use these instead of boxed .ed-card!) */
.ed-bare-stage {
  position: relative;
  width: 100%;
  height: 100%;
  background: transparent;
  border: none;
  box-shadow: none;
  padding: 72px 88px;
  box-sizing: border-box;
}
.ed-split-duel {
  position: relative;
  display: grid;
  grid-template-columns: 1fr 1fr;
  width: 100%;
  height: 100%;
  overflow: hidden;
}
.ed-split-duel > .duel-left {
  background: var(--bg);
  color: var(--text);
  padding: 96px 72px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}
.ed-split-duel > .duel-right {
  background: var(--surface-invert);
  color: var(--bg);
  padding: 96px 72px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}
.ed-stat-takeover {
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 20px;
  background: transparent;
  border: none;
  box-shadow: none;
}
.ed-stat-takeover .stat-rule {
  width: 100%;
  height: 2px;
  background: var(--border-strong);
}
.ed-stat-takeover .stat-figure {
  font-family: var(--font-metric);
  font-size: 196px;
  line-height: 0.90;
  letter-spacing: 0.02em;
  color: var(--accent);
}
.ed-highlight-bar {
  position: relative;
  display: inline-block;
  padding: 2px 14px;
  isolation: isolate;
}
.ed-highlight-bar > .hl-sweep {
  position: absolute;
  inset: 0;
  background: var(--accent);
  z-index: -1;
  transform-origin: left center;
}
.ed-diagram-bare {
  position: relative;
  background: transparent;
  border: none;
  box-shadow: none;
}
.ed-curtain-panel {
  position: absolute;
  inset: 0;
  background: var(--bg);
  color: var(--text);
  border-top: 3px solid var(--accent);
  box-shadow: 0 -24px 64px rgba(0, 0, 0, 0.35);
  will-change: transform;
}
"""
    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(css, encoding="utf-8")
    return css
