"""Blender 4.5+ World-Scale Micro-Voxel Cinema Engine (v8.0.0 — Architectural Monochrome, Look-Kit Unity & Pure-Python Safe).

Architectural Guarantees:
  1. CURATED ZERO-SATURATION MONOCHROME & ARCHITECTURAL PALETTES (`PALETTES` + `create_look_kit()`):
     - Supports `"klein_gallery"` (Daylight Museum Architectural Neutral + `#0038FF`),
       `"klein_noir"` (Deep Obsidian Architectural Gallery + `#0038FF`), plus starter editorial palettes.
     - `hex_to_lin()` skips saturation clamping for curated focal accents (`#0038FF`, `#0A3BFF`,
       `#F25114`, `#E8551E`, `#E61E2A`) or when `preserve_accent=True`.
  2. SHADER-BASED DISTANCE-FADE FLOOR (`make_distance_fade_floor()`) & TACTILE ARCHIVE PAPER (`make_paper_prop()`):
     - Crisp world-space procedural grid + radial/View-Z smooth fade with zero volumetric slowdown
       and zero hard slab edges; matte-imperfection micro-noise roughness & bump on voxel shaders.
  3. LIGHT REFLECTION HYGIENE & UNIFIED VIEW TRANSFORMS:
     - Area/point lights hide from camera & glossy rays (`specular_factor <= 0.25`) to prevent
       white specular hotspots on dark floors; `create_look_kit()` unifies lighting, grading, and floor look.
  4. TRUE FILM CINEMATOGRAPHY (`CinemaDirectorRig` in `cinema_camera.py` + `WordTimeline` re-exports):
     - Pure-Python safe imports so palettes, look kits, splines, and word timelines test cleanly outside Blender.
"""

import math
import random
from pathlib import Path
from typing import Optional

try:
    import bpy
    import bmesh
    from mathutils import Vector
    HAS_BLENDER = True
except ImportError:
    bpy = None
    bmesh = None
    HAS_BLENDER = False

try:
    from .cinema_camera import (
        SHOT_FILL_3D,
        SPEED_CURVES,
        CinemaDirectorRig,
        WordTimeline,
        comma_push,
        cubic_bezier_ease,
        dramatic_s_surge,
        ease_in_out_cinema,
        ease_in_out_quint,
        ease_snap_settle,
        eval_pchip,
        fast_in_slow_out,
        fritsch_carlson_tangents,
        load_word_timeline,
        look_at_matrix_with_roll,
        overshoot_settle,
        sanitize_camera_curve,
        slow_in_fast_out,
        smoothstep,
        snappy_station_whip,
        weighted_steadicam,
    )
    from .word_cue import WordCueBinder, load_cue_binder
    if not HAS_BLENDER:
        from .cinema_camera import Vector
except ImportError:
    from cinema_camera import (
        SHOT_FILL_3D,
        SPEED_CURVES,
        CinemaDirectorRig,
        WordTimeline,
        comma_push,
        cubic_bezier_ease,
        dramatic_s_surge,
        ease_in_out_cinema,
        ease_in_out_quint,
        ease_snap_settle,
        eval_pchip,
        fast_in_slow_out,
        fritsch_carlson_tangents,
        load_word_timeline,
        look_at_matrix_with_roll,
        overshoot_settle,
        sanitize_camera_curve,
        slow_in_fast_out,
        smoothstep,
        snappy_station_whip,
        weighted_steadicam,
    )
    from word_cue import WordCueBinder, load_cue_binder
    if not HAS_BLENDER:
        from cinema_camera import Vector

# ---------------------------------------------------------------------------
# Curated Cinema Color Palettes (LOW-SAT / ZERO-SAT Neutrals + Sole Focal Accent)
# ---------------------------------------------------------------------------
CURATED_FOCAL_ACCENTS = frozenset({
    "#0038FF",
    "#0A3BFF",
    "#F25114",
    "#E8551E",
    "#E61E2A",
})

PALETTES = {
    "klein_gallery": {
        "bg": "#E6E6E4",
        "fog": "#E8E8E6",
        "ground_a": "#DCDCD9", "ground_b": "#D2D2CF", "grout": "#C6C6C3",
        "wall_a": "#EFEFED", "wall_b": "#E4E4E1",
        "wood_main": "#94969B", "wood_dark": "#42444A", "wood_light": "#C9CBCF",
        "slate_main": "#3E4147", "slate_dark": "#1E2024", "slate_light": "#D5D7DA",
        "accent": "#0038FF",       # Klein Blue (sole vivid focus accent)
        "accent_warm": "#D6D8DC",
        "signal_cool": "#8C9098",
        "sun": "#FAFAFA", "fill": "#F0F0EE",
    },
    "klein_noir": {
        # v8.2.0: Restored v7.0.0 Architectural Klein Blue 75/15/10 Palette (rich slate/silver tonal depth under AgX!)
        "bg": "#181C24",
        "fog": "#222834",
        "ground_a": "#2E333E", "ground_b": "#262B35", "grout": "#1C2028",
        "wall_a": "#3B4250", "wall_b": "#313744",
        "wood_main": "#6E737D", "wood_dark": "#3A3F4A", "wood_light": "#B8BEC8",
        "slate_main": "#4D5564", "slate_dark": "#232730", "slate_light": "#D4D8DF",
        "accent": "#0038FF",       # Klein Electric Blue (sole vivid focus accent)
        "accent_warm": "#D8DCE4",  # Neutral silver-white practical light (zero yellow/orange)
        "signal_cool": "#7E899E",
        "sun": "#F2F5FA", "fill": "#DCE4F2",
    },
    "klein_architecture": {
        "bg": "#181C24",
        "fog": "#222834",
        "ground_a": "#2E333E", "ground_b": "#262B35", "grout": "#1C2028",
        "wall_a": "#3B4250", "wall_b": "#313744",
        "wood_main": "#6E737D", "wood_dark": "#3A3F4A", "wood_light": "#B8BEC8",
        "slate_main": "#4D5564", "slate_dark": "#232730", "slate_light": "#D4D8DF",
        "accent": "#0038FF",       # Klein Electric Blue (sole vivid focus accent)
        "accent_warm": "#D8DCE4",
        "signal_cool": "#7E899E",
        "sun": "#F2F5FA", "fill": "#DCE4F2",
    },
    "editorial_daylight": {
        "bg": "#DDD5C7",
        "fog": "#DFD7C9",
        "ground_a": "#DCD3C2", "ground_b": "#D3C8B5", "grout": "#C6B9A3",
        "wall_a": "#E7DFD1", "wall_b": "#DDD4C4",
        "wood_main": "#9B734E", "wood_dark": "#6E4E33", "wood_light": "#B68B62",
        "slate_main": "#475061", "slate_dark": "#2C3342", "slate_light": "#B8C0CC",
        "accent": "#E8551E",       # Warm Blaze Orange (sole vivid focus accent)
        "accent_warm": "#C8A462",  # Muted Brushed Brass (metallic/matte secondary ONLY)
        "signal_cool": "#8A94A0",  # Low-sat Architectural Pewter Mist (NEVER neon cyan!)
        "sun": "#FFF4DE", "fill": "#D7E8F5",
    },
    "twilight_harbor": {
        "bg": "#2B3448",
        "fog": "#343F56",
        "ground_a": "#2E374B", "ground_b": "#364056", "grout": "#242C3D",
        "wall_a": "#3B4459", "wall_b": "#31394C",
        "wood_main": "#856245", "wood_dark": "#5B422E", "wood_light": "#9E7856",
        "slate_main": "#465066", "slate_dark": "#293040", "slate_light": "#8490A6",
        "accent": "#EB5B25",       # Disciplined Warm Orange (sole vivid accent)
        "accent_warm": "#CEAA68",  # Muted Warm Brass / Tungsten Practical
        "signal_cool": "#7D8898",  # Low-sat Cool Slate Mist (NEVER neon cyan!)
        "sun": "#C8D6EE", "fill": "#FFE0B8",
    },
    "slate_atelier": {
        "bg": "#323946",
        "fog": "#3A4250",
        "ground_a": "#3E4654", "ground_b": "#353C4A", "grout": "#2B313D",
        "wall_a": "#4A5363", "wall_b": "#404857",
        "wood_main": "#8F6A49", "wood_dark": "#634831", "wood_light": "#AB835E",
        "slate_main": "#566073", "slate_dark": "#363D4A", "slate_light": "#B8C0CC",
        "accent": "#EC5A24",
        "accent_warm": "#C8A360",
        "signal_cool": "#8E97A4",  # Low-sat Brushed Titanium Mist (NEVER neon cyan!)
        "sun": "#FFF0D8", "fill": "#CBD8E8",
    },
    "golden_campus": {
        "bg": "#DFCEB8",
        "fog": "#E2D2BC",
        "ground_a": "#D6C5AE", "ground_b": "#CCBA9F", "grout": "#BCA88B",
        "wall_a": "#E6D9C5", "wall_b": "#DBD0BC",
        "wood_main": "#9C6B43", "wood_dark": "#6E492B", "wood_light": "#B88459",
        "slate_main": "#525866", "slate_dark": "#333842", "slate_light": "#C4C9D1",
        "accent": "#E65420",
        "accent_warm": "#C9A15C",
        "signal_cool": "#8B9499",  # Low-sat Limestone Grey (NEVER neon cyan!)
        "sun": "#FFE4B5", "fill": "#D5E2EE",
    },
}


def resolve_palette(palette_or_name="editorial_daylight") -> dict:
    """Resolve a starter palette key OR merge a custom topic-native palette dict with defaults."""
    if isinstance(palette_or_name, dict):
        merged = dict(PALETTES["editorial_daylight"])
        merged.update(palette_or_name)
        return merged
    return PALETTES.get(str(palette_or_name), PALETTES["editorial_daylight"])


def create_look_kit(
    palette_name="editorial_daylight",
    accent_hex: Optional[str] = None,
    view_transform: Optional[str] = None,
    look: Optional[str] = None,
    exposure: Optional[float] = None,
    bg_strength: Optional[float] = None,
    bloom_threshold: float = 1.35,
    bloom_strength: float = 0.09,
    bloom_size: float = 0.32,
) -> dict:
    """Build a canonical `LOOK` dictionary so every 3D act shares identical lighting, grading, and floor discipline."""
    pal = dict(resolve_palette(palette_name))
    if accent_hex is not None:
        pal["accent"] = str(accent_hex)

    # v8.2.0: Universal filmic AgX - High Contrast across ALL architectural 3D worlds
    # (Restores v7.0.0 rich slate/silver/voxel tonal depth; avoids Standard pitch-black neon clipping!)
    is_dark_arch = isinstance(palette_name, str) and palette_name in ("klein_noir", "klein_architecture")
    eff_vt = view_transform if view_transform is not None else "AgX"
    eff_look = look if look is not None else "AgX - High Contrast"
    eff_exp = float(exposure) if exposure is not None else -0.08
    eff_bg_str = float(bg_strength) if bg_strength is not None else (0.22 if is_dark_arch else 0.24)

    return {
        "palette_name": palette_name if isinstance(palette_name, str) else "custom",
        "palette": pal,
        "accent_hex": pal["accent"],
        "bg_hex": pal["bg"],
        "fog_hex": pal["fog"],
        "floor_base_hex": pal["ground_a"],
        "floor_grid_hex": pal.get("grout", pal["ground_b"]),
        "floor_fade_hex": pal["bg"],
        "sun_hex": pal["sun"],
        "fill_hex": pal["fill"],
        "view_transform": eff_vt,
        "look": eff_look,
        "exposure": eff_exp,
        "bg_strength": eff_bg_str,
        "bloom_threshold": float(bloom_threshold),
        "bloom_strength": float(bloom_strength),
        "bloom_size": float(bloom_size),
    }


# ---------------------------------------------------------------------------
# Dual-Tier Render Presets (BOTH tiers are TRUE 30fps WITH Real Motion Blur!)
# ---------------------------------------------------------------------------
ASPECT_RESOLUTIONS = {
    "draft":  {"16:9": (854, 480),   "3:4": (360, 480),   "9:16": (270, 480),   "1:1": (480, 480)},
    "master": {"16:9": (1920, 1080), "3:4": (1080, 1440), "9:16": (1080, 1920), "1:1": (1080, 1080)},
    "ultra":  {"16:9": (1920, 1080), "3:4": (1080, 1440), "9:16": (1080, 1920), "1:1": (1080, 1080)},
}

TIER_CONFIGS = {
    "draft": {
        "frame_step": 1,          # TRUE 30fps even in 480p draft so whip-pans are 100% silky!
        "samples": 4,
        "raytracing": False,
        "gtao": False,
        "shadows": True,
        "shadow_rays": 1,
        "shadow_steps": 4,
        "motion_blur": True,      # REAL shutter motion blur even in 480p draft!
        "mb_steps": 2,
        "dof": True,              # REAL Tilt-Shift DOF even in 480p draft!
        "bloom": False,
        "crf": "MEDIUM",
        "preset": "REALTIME",
    },
    "master": {
        "frame_step": 1,
        "samples": 16,
        "raytracing": True,
        "gtao": True,
        "shadows": True,
        "shadow_rays": 2,
        "shadow_steps": 8,
        "motion_blur": True,
        "mb_steps": 2,
        "dof": True,
        "bloom": True,
        "crf": "HIGH",
        "preset": "GOOD",
    },
    "ultra": {
        "frame_step": 1,
        "samples": 24,
        "raytracing": True,
        "gtao": True,
        "shadows": True,
        "shadow_rays": 2,
        "shadow_steps": 8,
        "motion_blur": True,
        "mb_steps": 4,
        "dof": True,
        "bloom": True,
        "crf": "HIGH",
        "preset": "GOOD",
    },
}


# ---------------------------------------------------------------------------
# AE Speed-Graph Easing Curves (Snappy Whip + Long-Tail Physics)
# ---------------------------------------------------------------------------
def clamp01(x: float) -> float:
    return 0.0 if x <= 0.0 else (1.0 if x >= 1.0 else x)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def vlerp(a, b, t: float) -> Vector:
    return Vector(a).lerp(Vector(b), t)


def ease_expo_long_tail(u: float, power: float = 4.5) -> float:
    u = clamp01(u)
    return 1.0 - (1.0 - u) ** power


def ease_snap_whip(u: float, power: float = 5.4) -> float:
    """True AE Speed-Graph Whip: explosive initial surge + silky decaying long tail!"""
    u = clamp01(u)
    if u < 0.14:
        # Crisp brief anticipation ramp-in (prevents 1-frame snap click)
        k = u / 0.14
        return 0.12 * (k * k)
    k = (u - 0.14) / 0.86
    return 0.12 + 0.88 * (1.0 - (1.0 - k) ** power)


def ease_slow_fast_slow(u: float, steep: float = 4.0) -> float:
    u = clamp01(u)
    if u < 0.5:
        return 0.5 * ((2.0 * u) ** steep)
    return 1.0 - 0.5 * ((2.0 * (1.0 - u)) ** steep)


def ease_long_tail_wave(u: float, overshoot: float = 0.055, freq: float = 1.6, decay: float = 5.8) -> float:
    u = clamp01(u)
    base = 1.0 - math.exp(-decay * u)
    ring = overshoot * math.exp(-decay * u) * math.sin(u * math.pi * 2.0 * freq)
    return 1.0 if u >= 0.995 else (base + ring)


def ease_rush_accel(u: float, power: float = 3.0) -> float:
    return clamp01(u) ** power


CURVES = {
    "snap_whip": ease_snap_whip,
    "expo_long_tail": ease_expo_long_tail,
    "slow_fast_slow": ease_slow_fast_slow,
    "long_tail_wave": ease_long_tail_wave,
    "rush_accel": ease_rush_accel,
}


# ---------------------------------------------------------------------------
# Color Utilities (sRGB Hex -> Linear RGB with Gentle Saturation Clamp)
# ---------------------------------------------------------------------------
def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_lin(
    hex_str: str,
    jitter: float = 0.0,
    rng: random.Random = None,
    max_sat: float = 0.86,
    preserve_accent: bool = False,
):
    """Convert sRGB hex to Linear RGBA; skips saturation clamping for curated focal accents."""
    raw_hex = str(hex_str).strip()
    h = raw_hex.lstrip("#")
    norm_hex = "#" + h.upper()
    r, g, b = int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0

    # Preserve pure chroma on curated focal accents or when explicitly requested
    if not (preserve_accent or norm_hex in CURATED_FOCAL_ACCENTS):
        mx, mn = max(r, g, b), min(r, g, b)
        if mx > 1e-4:
            sat = (mx - mn) / mx
            if sat > max_sat:
                blend = (sat - max_sat) / sat
                luma = 0.299 * r + 0.587 * g + 0.114 * b
                r = lerp(r, luma, blend * 0.65)
                g = lerp(g, luma, blend * 0.65)
                b = lerp(b, luma, blend * 0.65)

    if jitter > 0.0 and rng is not None:
        dv = rng.uniform(-jitter, jitter)
        r = clamp01(r + dv)
        g = clamp01(g + dv * 0.96)
        b = clamp01(b + dv * 0.92)
    return (srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b), 1.0)


# ---------------------------------------------------------------------------
# Shared Voxel Materials (Tuned for Matte Tactility — Zero Plastic Glare!)
# ---------------------------------------------------------------------------
def build_voxel_materials(matte_imperfection: bool = True):
    """Build shared voxel shaders with optional 3D procedural roughness & bump tactility."""
    if not HAS_BLENDER:
        raise RuntimeError("build_voxel_materials requires Blender (bpy).")
    mats = {}

    def make_mat(name, roughness=0.76, metallic=0.03, emission_strength=0.0, spec=0.28, add_imperfection=False):
        if name in bpy.data.materials:
            return bpy.data.materials[name]
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()

        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = spec

        attr_col = nt.nodes.new("ShaderNodeAttribute")
        attr_col.attribute_name = "Col"
        attr_ao = nt.nodes.new("ShaderNodeAttribute")
        attr_ao.attribute_name = "AO"

        mix_ao = nt.nodes.new("ShaderNodeMix")
        mix_ao.data_type = "RGBA"
        mix_ao.blend_type = "MULTIPLY"
        mix_ao.inputs["Factor"].default_value = 0.90 if emission_strength == 0.0 else 0.22
        nt.links.new(attr_col.outputs["Color"], mix_ao.inputs["A"])
        nt.links.new(attr_ao.outputs["Color"], mix_ao.inputs["B"])

        nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
        if emission_strength > 0.0:
            nt.links.new(attr_col.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emission_strength
        elif add_imperfection:
            tc = nt.nodes.new("ShaderNodeTexCoord")
            noise = nt.nodes.new("ShaderNodeTexNoise")
            noise.noise_dimensions = "3D"
            noise.inputs["Scale"].default_value = 18.0
            noise.inputs["Detail"].default_value = 4.0
            nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.clamp = True
            mr.inputs["From Min"].default_value = 0.20
            mr.inputs["From Max"].default_value = 0.80
            mr.inputs["To Min"].default_value = max(0.05, roughness - 0.08)
            mr.inputs["To Max"].default_value = min(0.98, roughness + 0.08)
            nt.links.new(noise.outputs["Fac"], mr.inputs["Value"])
            nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = 0.05
            bump.inputs["Distance"].default_value = 0.012
            nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return mat

    mats["matte"] = make_mat(
        "VoxMatte", roughness=0.84, metallic=0.02, emission_strength=0.0, spec=0.14,
        add_imperfection=bool(matte_imperfection),
    )
    mats["metal"] = make_mat(
        "VoxMetal", roughness=0.30, metallic=0.85, emission_strength=0.0, spec=0.58,
        add_imperfection=bool(matte_imperfection),
    )
    mats["emit_soft"] = make_mat("VoxEmitSoft", roughness=0.48, metallic=0.0, emission_strength=0.60, spec=0.16)
    mats["emit_hot"] = make_mat("VoxEmitHot", roughness=0.40, metallic=0.0, emission_strength=1.15, spec=0.18)
    mats["glass_soft"] = make_mat("VoxGlassSoft", roughness=0.22, metallic=0.05, emission_strength=0.30, spec=0.45)
    return mats


# ---------------------------------------------------------------------------
# True Integer Micro-Voxel Grid -> Exposed-Face Mesh + Corner Crevice AO
# ---------------------------------------------------------------------------
FACE_DEFS = [
    ((1, 0, 0),  [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)], (0, 1, 0), (0, 0, 1)),
    ((-1, 0, 0), [(0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)], (0, -1, 0), (0, 0, 1)),
    ((0, 1, 0),  [(1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)], (-1, 0, 0), (0, 0, 1)),
    ((0, -1, 0), [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], (1, 0, 0), (0, 0, 1)),
    ((0, 0, 1),  [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)], (1, 0, 0), (0, 1, 0)),
    ((0, 0, -1), [(0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0)], (1, 0, 0), (0, -1, 0)),
]
CORNER_UV_SIGNS = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
AO_CURVE = (1.0, 0.72, 0.50, 0.32)
MAT_INDEX = {"matte": 0, "metal": 1, "emit_soft": 2, "emit_hot": 3, "glass_soft": 4}


class VoxelGrid:
    """Integer 3D micro-voxel canvas compiling exposed quads with MagicaVoxel corner AO."""

    def __init__(self, voxel_size: float = 0.22, seed: int = 42):
        self.vs = voxel_size
        self.voxels = {}
        self.rng = random.Random(seed)

    def set(self, x: int, y: int, z: int, color_hex: str, mat: str = "matte", jitter: float = 0.025):
        self.voxels[(int(x), int(y), int(z))] = (hex_to_lin(color_hex, jitter, self.rng), MAT_INDEX[mat])

    def clear(self, x: int, y: int, z: int):
        self.voxels.pop((int(x), int(y), int(z)), None)

    def box(self, x0, y0, z0, x1, y1, z1, color_hex, mat="matte", jitter=0.025, hollow=False):
        ix0, ix1 = min(int(x0), int(x1)), max(int(x0), int(x1))
        iy0, iy1 = min(int(y0), int(y1)), max(int(y0), int(y1))
        iz0, iz1 = min(int(z0), int(z1)), max(int(z0), int(z1))
        for x in range(ix0, ix1 + 1):
            for y in range(iy0, iy1 + 1):
                for z in range(iz0, iz1 + 1):
                    if hollow and (ix0 < x < ix1) and (iy0 < y < iy1) and (iz0 < z < iz1):
                        continue
                    self.set(x, y, z, color_hex, mat, jitter)

    def open_frame(self, x0, x1, y_front, z0, z1, frame_hex, back_hex=None, depth=1):
        ix0, ix1 = min(int(x0), int(x1)), max(int(x0), int(x1))
        iz0, iz1 = min(int(z0), int(z1)), max(int(z0), int(z1))
        yf, yb = int(y_front), int(y_front) + int(depth)
        self.box(ix0, yf, iz0, ix1, yb, iz0, frame_hex, "matte")
        self.box(ix0, yf, iz1, ix1, yb, iz1, frame_hex, "matte")
        self.box(ix0, yf, iz0, ix0, yb, iz1, frame_hex, "matte")
        self.box(ix1, yf, iz0, ix1, yb, iz1, frame_hex, "matte")
        if back_hex:
            self.box(ix0 + 1, yb, iz0 + 1, ix1 - 1, yb, iz1 - 1, back_hex, "matte")

    def checker_floor(self, x0, y0, x1, y1, z, pal, mat="matte", tile=2, jitter=0.02):
        """Legacy voxel checkerboard floor helper.

        WARNING (Anti-Chessboard Rule): Avoid high-contrast alternating chessboards on cinema floors;
        for architectural scenes, prefer `make_distance_fade_floor(...)` or `speckled_floor(...)`.
        """
        for x in range(int(x0), int(x1) + 1):
            for y in range(int(y0), int(y1) + 1):
                self.set(x, y, z, pal[((x // tile) + (y // tile)) % len(pal)], mat, jitter)

    def speckled_floor(self, x0, y0, x1, y1, z, pal, grout_hex="#C8BCA6", tile=6, jitter=0.016):
        for x in range(int(x0), int(x1) + 1):
            for y in range(int(y0), int(y1) + 1):
                c = grout_hex if (tile > 0 and (x % tile == 0 or y % tile == 0)) else pal[self.rng.randrange(len(pal))]
                self.set(x, y, z, c, "matte", jitter)

    def catenary(self, x0, y0, z0, x1, y1, z1, color_hex="#EBC263", sag=4.0, mat="emit_soft"):
        steps = max(abs(x1 - x0), abs(y1 - y0)) * 2
        for s in range(steps + 1):
            u = s / float(max(1, steps))
            px = int(round(lerp(x0, x1, u)))
            py = int(round(lerp(y0, y1, u)))
            pz = int(round(lerp(z0, z1, u) - math.sin(u * math.pi) * sag))
            self.set(px, py, pz, color_hex, mat, jitter=0.01)

    def coin_pile(self, cx, cy, z_base, radius=5.0, peak_height=6, count=100, pal=("#E8BC4A", "#D4A032")):
        for _ in range(count):
            ang = self.rng.uniform(0, math.pi * 2)
            rad = self.rng.uniform(0.0, radius)
            vx = int(round(cx + math.cos(ang) * rad))
            vy = int(round(cy + math.sin(ang) * (rad * 0.55)))
            h = max(0, int(round(peak_height * (1.0 - rad / max(1.0, radius)))))
            for vz in range(int(z_base), int(z_base) + h + 1):
                m = "emit_soft" if self.rng.random() > 0.78 else "metal"
                self.set(vx, vy, vz, self.rng.choice(pal), m, jitter=0.03)

    def compile_object(self, name: str, mats: dict, location=(0, 0, 0)):
        mesh = bpy.data.meshes.new(name)
        bm = bmesh.new()
        col_layer = bm.loops.layers.color.new("Col")
        ao_layer = bm.loops.layers.color.new("AO")

        vs = self.vs
        vox = self.voxels
        occ = set(vox.keys())
        face_shade = {
            (0, 0, 1): 1.04, (0, 0, -1): 0.70,
            (1, 0, 0): 0.94, (-1, 0, 0): 0.86,
            (0, -1, 0): 0.97, (0, 1, 0): 0.82,
        }

        for (x, y, z), (rgba, mid) in vox.items():
            for (nx, ny, nz), corners, (ux, uy, uz), (vx, vy, vz) in FACE_DEFS:
                if (x + nx, y + ny, z + nz) in occ:
                    continue
                verts = [bm.verts.new(((x + cx) * vs, (y + cy) * vs, (z + cz) * vs)) for (cx, cy, cz) in corners]
                try:
                    face = bm.faces.new(verts)
                except ValueError:
                    continue
                face.material_index = mid

                fs = face_shade[(nx, ny, nz)]
                r, g, b, a = rgba
                fcol = (min(1.0, r * fs), min(1.0, g * fs), min(1.0, b * fs), a)
                for i, loop in enumerate(face.loops):
                    su, sv = CORNER_UV_SIGNS[i]
                    s1 = (x + nx + su * ux, y + ny + su * uy, z + nz + su * uz) in occ
                    s2 = (x + nx + sv * vx, y + ny + sv * vy, z + nz + sv * vz) in occ
                    cn = (x + nx + su * ux + sv * vx, y + ny + su * uy + sv * vy, z + nz + su * uz + sv * vz) in occ
                    occ_n = 3 if (s1 and s2) else (int(s1) + int(s2) + int(cn))
                    ao_v = AO_CURVE[occ_n]
                    loop[col_layer] = fcol
                    loop[ao_layer] = (ao_v, ao_v, ao_v, 1.0)

        bm.to_mesh(mesh)
        bm.free()
        for k in ("matte", "metal", "emit_soft", "emit_hot", "glass_soft"):
            if k in mats:
                mesh.materials.append(mats[k])

        obj = bpy.data.objects.new(name, mesh)
        obj.location = location
        bpy.context.collection.objects.link(obj)
        return obj


# ---------------------------------------------------------------------------
# MANDATORY WORLD-SCALE HORIZON ENGINE (Eliminates Collapsed Floating LEGO Slabs!)
# ---------------------------------------------------------------------------
def build_world_horizon(palette_name="editorial_daylight", kind: str = "city_horizon",
                        z_ground: float = -0.02, seed: int = 777, fog_density: float = 0.0085,
                        clear_radius: float = 16.0, center_xy=(0.0, 8.0),
                        clear_box=None):
    """Wrap the diorama in a vast 240m world-scale horizon + perimeter depth architecture +
    crisp sky-to-horizon gradient so the camera NEVER sees the edge of a tiny floating LEGO slab!
    Starter kinds: 'city_horizon' | 'sunlit_campus' | 'interior_hall' | 'ocean_harbor'
    (reusable anti-void scaffolds — NOT rigid templates; custom topics may pass a custom palette
    dict or construct bespoke terrain/architecture perimeters instead of forcing a preset).
    Optional `clear_box=(x0, x1, y0, y1)` keeps a deep 3D UI Z-corridor or crane path 100% unobstructed."""
    pal = resolve_palette(palette_name)
    rng = random.Random(seed)

    # 1. Vast 240m textured ground / reflective harbor surface extending cleanly to the horizon
    bpy.ops.mesh.primitive_plane_add(size=240.0, location=(0.0, 20.0, z_ground))
    gnd = bpy.context.active_object
    gnd.name = "WorldHorizonGround"
    gmat = bpy.data.materials.new("WorldHorizonGroundMat")
    gmat.use_nodes = True
    nt = gmat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    if kind == "ocean_harbor":
        bsdf.inputs["Base Color"].default_value = hex_to_lin(pal["ground_a"])
        bsdf.inputs["Roughness"].default_value = 0.16
        bsdf.inputs["Metallic"].default_value = 0.30
    else:
        # Procedural subtle voxel-tile checker across the 240m world floor!
        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        chk = nt.nodes.new("ShaderNodeTexChecker")
        chk.inputs["Scale"].default_value = 96.0
        chk.inputs["Color1"].default_value = hex_to_lin(pal["ground_a"])
        chk.inputs["Color2"].default_value = hex_to_lin(pal["ground_b"])
        nt.links.new(tex_coord.outputs["Object"], chk.inputs["Vector"])
        nt.links.new(chk.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.84
        bsdf.inputs["Metallic"].default_value = 0.02
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    gnd.data.materials.append(gmat)

    # 2. Dense Perimeter 360-degree Distant Voxel Architecture (fills EVERY frame edge while honoring clear_radius & clear_box!)
    mats = build_voxel_materials()
    bg_grid = VoxelGrid(voxel_size=1.0, seed=seed)
    cx0, cy0 = float(center_xy[0]), float(center_xy[1])
    min_r = max(14.0, float(clear_radius))
    max_r = min_r + 26.0

    def _blocked_by_clear_box(bx, by, bw, bd):
        if not clear_box:
            return False
        qx0, qx1, qy0, qy1 = clear_box
        return not (bx + bw < qx0 or bx > qx1 or by + bd < qy0 or by > qy1)

    if kind in ("city_horizon", "ocean_harbor"):
        for i in range(72):
            ang = (i / 72.0) * math.pi * 2.0 + rng.uniform(-0.03, 0.03)
            dist = rng.uniform(min_r, max_r)
            bx = int(round(cx0 + math.cos(ang) * dist))
            by = int(round(cy0 + math.sin(ang) * dist))
            bw = rng.randint(3, 7)
            bd = rng.randint(3, 7)
            if (by < -4 and abs(bx) < 14) or _blocked_by_clear_box(bx, by, bw, bd):
                continue
            bh = rng.randint(12, 32)
            bcol = pal["slate_dark"] if rng.random() > 0.45 else pal["slate_main"]
            bg_grid.box(bx, by, 0, bx + bw, by + bd, bh, bcol, "matte", jitter=0.025)
            for wz in range(3, bh - 1, 3):
                for wx in range(bx + 1, bx + bw, 2):
                    if rng.random() < 0.30:
                        bg_grid.set(wx, by, wz, pal["accent_warm"], "emit_soft", jitter=0.015)
        bg_grid.compile_object("WorldHorizonSkyline", mats)
    elif kind == "sunlit_campus":
        for i in range(68):
            ang = (i / 68.0) * math.pi * 2.0 + rng.uniform(-0.03, 0.03)
            dist = rng.uniform(min_r, max_r)
            bx = int(round(cx0 + math.cos(ang) * dist))
            by = int(round(cy0 + math.sin(ang) * dist))
            if (by < -4 and abs(bx) < 14) or _blocked_by_clear_box(bx - 2, by - 2, 10, 10):
                continue
            if i % 3 == 0:
                bg_grid.box(bx, by, 0, bx + 1, by + 1, 4, pal["wood_dark"], "matte")
                bg_grid.box(bx - 2, by - 2, 4, bx + 3, by + 3, 8, "#5F7E5B", "matte", jitter=0.035)
            else:
                bw, bd, bh = rng.randint(4, 8), rng.randint(4, 8), rng.randint(9, 22)
                bcol = pal["wall_a"] if i % 2 == 0 else pal["slate_light"]
                bg_grid.box(bx, by, 0, bx + bw, by + bd, bh, bcol, "matte", jitter=0.024)
                bg_grid.box(bx, by, bh + 1, bx + bw, by + bd, bh + 2, pal["wood_main"], "matte")
                for wz in range(3, bh - 1, 3):
                    for wx in range(bx + 1, bx + bw, 2):
                        if rng.random() < 0.45:
                            bg_grid.set(wx, by, wz, pal["slate_dark"], "matte", jitter=0.015)
        bg_grid.compile_object("WorldHorizonCampus", mats)
    elif kind == "interior_hall":
        # Striped expansive architectural studio hall shell (zero flat void walls!)
        for x in range(-34, 35):
            col = pal["wall_a"] if x % 2 == 0 else pal["wall_b"]
            bg_grid.box(x, 34, 0, x, 34, 32, col, "matte", jitter=0.015)
            bg_grid.box(x, -26, 0, x, -26, 32, col, "matte", jitter=0.015)
        for y in range(-26, 35):
            col = pal["wall_a"] if y % 2 == 0 else pal["wall_b"]
            bg_grid.box(-34, y, 0, -34, y, 32, col, "matte", jitter=0.015)
            bg_grid.box(34, y, 0, 34, y, 32, col, "matte", jitter=0.015)
        bg_grid.compile_object("WorldInteriorShell", mats)

    # 3. Crisp Vertical Sky-to-Horizon Gradient (NEVER attach infinite World Volume which turns sun muddy!)
    world = bpy.context.scene.world
    if world and world.use_nodes:
        wnt = world.node_tree
        bg_node = wnt.nodes.get("Background")
        if bg_node:
            tc = wnt.nodes.new("ShaderNodeTexCoord")
            sep = wnt.nodes.new("ShaderNodeSeparateXYZ")
            cr = wnt.nodes.new("ShaderNodeValToRGB")
            cr.color_ramp.elements[0].position = 0.0
            cr.color_ramp.elements[0].color = hex_to_lin(pal["fog"])
            cr.color_ramp.elements[1].position = 0.45
            cr.color_ramp.elements[1].color = hex_to_lin(pal["bg"])
            wnt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
            wnt.links.new(sep.outputs["Z"], cr.inputs["Fac"])
            wnt.links.new(cr.outputs["Color"], bg_node.inputs["Color"])
    return gnd


# ---------------------------------------------------------------------------
# Sculpted 3D Voxel Bitmap Font (A-Z, 0-9, $, +, %, V=Check, X=Cross)
# ---------------------------------------------------------------------------
GLYPHS_5X7 = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["00001", "00001", "00010", "10010", "10100", "01100", "01000"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "01010", "00100", "00100", "00100", "01010", "10001"],
    "Y": ["10001", "01010", "00100", "00100", "00100", "00100", "00100"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["10001", "10001", "10001", "11111", "00001", "00001", "00001"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "11110", "10001", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
    "$": ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    "%": ["11001", "11010", "00100", "00100", "01011", "10011", "00000"],
}


def stamp_3d_voxel_text(grid: VoxelGrid, text: str, ox: int, oy: int, oz: int,
                        color_hex: str, depth: int = 2, mat: str = "emit_soft",
                        border_hex: str = None, scale: int = 1):
    cur_x = ox
    for ch in text.upper():
        pat = GLYPHS_5X7.get(ch)
        if pat is None:
            cur_x += 3 * scale
            continue
        rows, cols = len(pat), len(pat[0])
        for r, line in enumerate(pat):
            for c, bit in enumerate(line):
                if bit == "1":
                    for sx in range(scale):
                        for sz in range(scale):
                            vx = cur_x + c * scale + sx
                            vz = oz + (rows - 1 - r) * scale + sz
                            for dy in range(depth):
                                grid.set(vx, oy + dy, vz, color_hex, mat, jitter=0.014)
                            if border_hex:
                                grid.set(vx, oy + depth, vz, border_hex, "matte", jitter=0.01)
        cur_x += (cols + 1) * scale


# ---------------------------------------------------------------------------
# Unified 3D-Space 2D Screen / UI Card / Document Engine (REPLACES PPT WIPES!)
# ---------------------------------------------------------------------------
def place_2d_screen_in_3d(name: str, img_path, width: float, height: float,
                          location=(0, 0, 0), rotation_euler=(0.0, 0.0, 0.0),
                          emit: float = 0.65, bezel_hex: str = "#222836", bezel_thick: float = 0.08,
                          anti_glare: bool = True):
    """Mount ANY crisp 2D UI window, chat panel, browser card, or paper document directly
    inside Blender's 3D camera space (Linear filtered for crisp HD typography, optional subtle
    dark bezel thickness). When `anti_glare=True`, uses museum anti-glare diffuse/specular
    attenuation + AgX-calibrated emission so screens never double-expose or catch milky glare."""
    img = bpy.data.images.load(str(img_path), check_existing=True)
    img.colorspace_settings.name = "sRGB"

    mat = bpy.data.materials.new(name=f"UI3D_{name}")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Linear"
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])

    if anti_glare:
        bsdf.inputs["Roughness"].default_value = 0.68
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.06
        if emit > 0.0:
            # Attenuate diffuse Base Color (tex * 0.14) to prevent double-exposure under Sun/Area lights
            mul = nt.nodes.new("ShaderNodeMix")
            mul.data_type = "RGBA"
            mul.blend_type = "MULTIPLY"
            mul.inputs["Factor"].default_value = 1.0
            nt.links.new(tex.outputs["Color"], mul.inputs["A"])
            mul.inputs["B"].default_value = (0.14, 0.14, 0.14, 1.0)
            nt.links.new(mul.outputs["Result"], bsdf.inputs["Base Color"])

            eff_emit = min(0.88, max(0.68, emit * 1.55)) if emit <= 0.70 else min(0.95, emit)
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = eff_emit
        else:
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        bsdf.inputs["Roughness"].default_value = 0.35
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.35
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        if emit > 0.0:
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # Center-anchored quad (-hw..+hw, -hh..+hh) so 3D camera diving straight to `location` frames it dead-center!
    mesh = bpy.data.meshes.new(f"MeshUI3D_{name}")
    hw, hh = width * 0.5, height * 0.5
    verts = [(-hw, 0, -hh), (hw, 0, -hh), (hw, 0, hh), (-hw, 0, hh)]
    mesh.from_pydata(verts, [], [(0, 1, 2, 3)])
    uv_layer = mesh.uv_layers.new(name="UVMap")
    for i, uv in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv_layer.data[i].uv = uv
    mesh.materials.append(mat)

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation_euler
    bpy.context.collection.objects.link(obj)

    if bezel_hex and bezel_thick > 0:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, bezel_thick * 0.6, 0.0))
        bez = bpy.context.active_object
        bez.name = f"{name}_Bezel"
        bez.scale = (width + bezel_thick * 1.4, bezel_thick, height + bezel_thick * 1.4)
        bmat = bpy.data.materials.new(f"Bez_{name}")
        bmat.use_nodes = True
        bmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = hex_to_lin(bezel_hex)
        bmat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.55
        bez.data.materials.append(bmat)
        bez.parent = obj
    return obj, tex


def place_animated_screen_in_3d(
    name: str,
    first_frame_png,
    frame_count: int,
    width: float,
    height: float,
    location=(0, 0, 0),
    rotation_euler=(0.0, 0.0, 0.0),
    start_frame: int = 1,
    frame_offset: int = 0,
    use_cyclic: bool = False,
    emit: float = 0.65,
    bezel_hex: str = "#222836",
    bezel_thick: float = 0.08,
    anti_glare: bool = True,
):
    """Mount a live 30fps PNG image sequence (e.g. kinetic typography plaque, animated terminal,
    or moving chart rendered via headless Chrome + `engine/kinetic_type.js`) onto a 3D monitor or
    signboard inside Blender! Eliminates frozen static PNG screens in 3D worlds."""
    obj, tex = place_2d_screen_in_3d(
        name=name,
        img_path=first_frame_png,
        width=width,
        height=height,
        location=location,
        rotation_euler=rotation_euler,
        emit=emit,
        bezel_hex=bezel_hex,
        bezel_thick=bezel_thick,
        anti_glare=anti_glare,
    )
    seq_img = bpy.data.images.load(str(first_frame_png), check_existing=False)
    seq_img.colorspace_settings.name = "sRGB"
    seq_img.source = "SEQUENCE"
    tex.image = seq_img
    tex.image_user.frame_duration = max(1, int(frame_count))
    tex.image_user.frame_start = int(start_frame)
    tex.image_user.frame_offset = int(frame_offset)
    tex.image_user.use_auto_refresh = True
    tex.image_user.use_cyclic = bool(use_cyclic)
    return obj, tex


# ---------------------------------------------------------------------------
# Crisp Pixel Sprite & 3D-World IP Helpers
# ---------------------------------------------------------------------------
def make_pixel_sprite_plane(name: str, img_path, width: float, height: float,
                            location=(0, 0, 0), rotation_euler=(0.0, 0.0, 0.0), emit: float = 0.06):
    img = bpy.data.images.load(str(img_path), check_existing=True)
    img.colorspace_settings.name = "sRGB"

    mat = bpy.data.materials.new(name=f"Spr_{name}")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.85
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.06
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Closest"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    if emit > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    mesh = bpy.data.meshes.new(f"Mesh_{name}")
    hw = width * 0.5
    verts = [(-hw, 0, 0), (hw, 0, 0), (hw, 0, height), (-hw, 0, height)]
    mesh.from_pydata(verts, [], [(0, 1, 2, 3)])
    uv_layer = mesh.uv_layers.new(name="UVMap")
    for i, uv in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv_layer.data[i].uv = uv
    mesh.materials.append(mat)

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation_euler
    bpy.context.collection.objects.link(obj)
    return obj, tex


def place_ip_in_3d_world(name: str, pose_png_path, height_m: float = 2.6,
                         location=(0.0, 0.0, 0.0), rotation_euler=(0.0, 0.0, 0.0),
                         emit: float = 0.08, face_camera=None):
    img = bpy.data.images.load(str(pose_png_path), check_existing=True)
    img.colorspace_settings.name = "sRGB"
    iw, ih = img.size[0] or 1, img.size[1] or 1
    width_m = height_m * (iw / float(ih))

    mat = bpy.data.materials.new(name=f"IP3D_{name}")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.05
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Linear"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    if emit > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    mesh = bpy.data.meshes.new(f"MeshIP3D_{name}")
    hw = width_m * 0.5
    verts = [(-hw, 0, 0), (hw, 0, 0), (hw, 0, height_m), (-hw, 0, height_m)]
    mesh.from_pydata(verts, [], [(0, 1, 2, 3)])
    uv_layer = mesh.uv_layers.new(name="UVMap")
    for i, uv in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv_layer.data[i].uv = uv
    mesh.materials.append(mat)

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation_euler
    bpy.context.collection.objects.link(obj)
    if face_camera is not None:
        cns = obj.constraints.new(type="LOCKED_TRACK")
        cns.target = face_camera
        cns.track_axis = "TRACK_NEGATIVE_Y"
        cns.lock_axis = "LOCK_Z"
    return obj, tex


def place_talking_ip_in_3d(
    name: str,
    pose_name: str = "front",
    lip_sync_path=None,
    ip_dir=None,
    seg_t0: float = 0.0,
    fps: int = 30,
    total_frames: int = 300,
    height_m: float = 2.1,
    location=(0.0, 0.0, 0.0),
    rotation_euler=(0.0, 0.0, 0.0),
    flip: bool = False,
    emit: float = 0.38,
    face_camera=None,
    cache_dir=None,
    ground_shadow: bool = True,
):
    """v8.3.0 True 3D World Talking IP Actor: places the white-hair IP physically INSIDE the
    Blender 3D architectural world with real 3D parallax, pillar/prop occlusion, optical DOF,
    contact ground shadow, and live 4-state audio-synced lip-sync (`closed`/`small`/`open`/`wide_o`)
    driven by `CONSTANT`-keyframed ShaderNodeMix selectors (100% deterministic under CLI render,
    and automatically bridges to system `python3` when Blender's bundled Python lacks Pillow!)."""
    import json
    import shutil
    import subprocess
    import tempfile

    MOUTH_STATES = ("closed", "small", "open", "wide_o")
    cdir = Path(cache_dir) if cache_dir is not None else (Path(tempfile.gettempdir()) / "v83_ip3d_cache")
    cdir.mkdir(parents=True, exist_ok=True)
    tag = f"{pose_name}_{'f' if flip else 'n'}"
    state_paths = [cdir / f"{tag}_m{idx}.png" for idx in range(4)]

    # Bake the 4 composite RGBA states (pose + transparent mouth) if not already cached
    if not all(p.exists() and p.stat().st_size > 128 for p in state_paths):
        try:
            from stage2d_and_ip import MultiPoseIPHost

            host = MultiPoseIPHost(
                ip_dir=Path(ip_dir) if ip_dir is not None else None,
                target_height_1080=960,
                fallback_default=True,
                lip_sync_path=None,
            )
            for idx, st in enumerate(MOUTH_STATES):
                im = host.get_pose(pose_name, flip=flip, mouth_state=st)
                if im is None:
                    raise FileNotFoundError(f"IP pose '{pose_name}' not found in {host.search_dirs}")
                im.save(state_paths[idx])
        except ImportError:
            # Blender's bundled Python lacks Pillow/OpenCV — bake cleanly via system python3!
            eng_dir = str(Path(__file__).resolve().parent)
            py_candidates = [
                "/Library/Frameworks/Python.framework/Versions/3.12/bin/python3",
                "/opt/homebrew/bin/python3",
                "/usr/local/bin/python3",
                shutil.which("python3") or "python3",
            ]
            sys_py = next((p for p in py_candidates if p and Path(p).exists() and "Blender.app" not in str(p)), "python3")
            helper = "\n".join([
                "import sys",
                "from pathlib import Path",
                f"sys.path.insert(0, {eng_dir!r})",
                "from stage2d_and_ip import MOUTH_STATES, MultiPoseIPHost",
                f"ip_dir = Path({str(ip_dir)!r}) if {ip_dir is not None!r} else None",
                "host = MultiPoseIPHost(ip_dir=ip_dir, target_height_1080=960, fallback_default=True)",
                f"cdir = Path({str(cdir)!r})",
                "cdir.mkdir(parents=True, exist_ok=True)",
                "for idx, st in enumerate(MOUTH_STATES):",
                f"    im = host.get_pose({pose_name!r}, flip={bool(flip)!r}, mouth_state=st)",
                "    assert im is not None, f'Pose not found in {host.search_dirs}'",
                f"    im.save(cdir / f'{tag}_m{{idx}}.png')",
            ])
            subprocess.run([sys_py, "-c", helper], check=True)

    # Pure-stdlib lipSync.json loader (zero PIL dependency inside Blender!)
    lip_fps = 30.0
    lip_codes = []
    if lip_sync_path is not None and Path(lip_sync_path).exists():
        try:
            ls_data = json.loads(Path(lip_sync_path).read_text(encoding="utf-8"))
            lip_fps = float(ls_data.get("fps", 30.0))
            raw_codes = ls_data.get("codes") or ls_data.get("states") or []
            for c in raw_codes:
                if isinstance(c, int):
                    lip_codes.append(max(0, min(3, c)))
                elif isinstance(c, str) and c in MOUTH_STATES:
                    lip_codes.append(MOUTH_STATES.index(c))
                else:
                    lip_codes.append(0)
        except Exception:
            lip_codes = []

    mat = bpy.data.materials.new(name=f"IP3DTalk_{name}")
    mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        try:
            mat.surface_render_method = "DITHERED"
        except Exception:
            pass
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.92
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.02

    tex_nodes = []
    iw, ih = 1, 1
    for idx, fp in enumerate(state_paths):
        img = bpy.data.images.load(str(fp), check_existing=False)
        img.colorspace_settings.name = "sRGB"
        if idx == 0:
            iw, ih = int(img.size[0] or 1), int(img.size[1] or 1)
        t_node = nt.nodes.new("ShaderNodeTexImage")
        t_node.image = img
        t_node.interpolation = "Linear"
        t_node.extension = "CLIP"
        tex_nodes.append(t_node)

    width_m = height_m * (iw / float(max(1, ih)))

    # Cascade 3 RGBA mix stages driven by CONSTANT-stepped Value selectors (s1=small, s2=open, s3=wide_o)
    def _mix_rgba(col_a, alp_a, col_b, alp_b, val_node):
        mc = nt.nodes.new("ShaderNodeMix")
        mc.data_type = "RGBA"
        mc.clamp_factor = True
        nt.links.new(val_node.outputs["Value"], mc.inputs["Factor"])
        nt.links.new(col_a, mc.inputs[6])
        nt.links.new(col_b, mc.inputs[7])

        ma = nt.nodes.new("ShaderNodeMix")
        ma.data_type = "FLOAT"
        ma.clamp_factor = True
        nt.links.new(val_node.outputs["Value"], ma.inputs["Factor"])
        nt.links.new(alp_a, ma.inputs[2])
        nt.links.new(alp_b, ma.inputs[3])
        return mc.outputs[2], ma.outputs[0]

    sel_nodes = []
    cur_c, cur_a = tex_nodes[0].outputs["Color"], tex_nodes[0].outputs["Alpha"]
    for idx in (1, 2, 3):
        vn = nt.nodes.new("ShaderNodeValue")
        vn.label = f"MouthSel_{idx}"
        vn.outputs["Value"].default_value = 0.0
        sel_nodes.append(vn)
        cur_c, cur_a = _mix_rgba(cur_c, cur_a, tex_nodes[idx].outputs["Color"], tex_nodes[idx].outputs["Alpha"], vn)

    nt.links.new(cur_c, bsdf.inputs["Base Color"])
    nt.links.new(cur_a, bsdf.inputs["Alpha"])
    if emit > 0.0:
        nt.links.new(cur_c, bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = float(emit)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # Keyframe mouth state transitions cleanly across 1..total_frames with CONSTANT interpolation!
    if lip_codes:
        prev_code = -1
        for f in range(1, int(total_frames) + 1):
            gt = float(seg_t0) + (f - 1) / float(max(1, fps))
            lidx = max(0, min(len(lip_codes) - 1, int(round(gt * lip_fps))))
            code = int(lip_codes[lidx])
            if code != prev_code or f == 1:
                for idx_s, vn in enumerate(sel_nodes, start=1):
                    vn.outputs["Value"].default_value = 1.0 if code == idx_s else 0.0
                    vn.outputs["Value"].keyframe_insert("default_value", frame=f)
                prev_code = code
        if nt.animation_data and nt.animation_data.action:
            for fc in nt.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"

    mesh = bpy.data.meshes.new(f"MeshIP3DTalk_{name}")
    hw = width_m * 0.5
    verts = [(-hw, 0.0, 0.0), (hw, 0.0, 0.0), (hw, 0.0, height_m), (-hw, 0.0, height_m)]
    mesh.from_pydata(verts, [], [(0, 1, 2, 3)])
    uv_layer = mesh.uv_layers.new(name="UVMap")
    for i, uv in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv_layer.data[i].uv = uv
    mesh.materials.append(mat)

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation_euler
    bpy.context.collection.objects.link(obj)

    if ground_shadow:
        # Subtle soft elliptical contact shadow parented to IP feet so it reads grounded on 3D floor!
        sm = bpy.data.meshes.new(f"MeshIPShadow_{name}")
        segs = 24
        rx, ry = width_m * 0.42, width_m * 0.16
        sverts = [(0.0, 0.0, 0.012)] + [
            (rx * math.cos(2 * math.pi * k / segs), ry * math.sin(2 * math.pi * k / segs), 0.012)
            for k in range(segs)
        ]
        sfaces = [(0, k + 1, (k + 1) % segs + 1) for k in range(segs)]
        sm.from_pydata(sverts, [], sfaces)
        smat = bpy.data.materials.new(name=f"IPShadowMat_{name}")
        smat.use_nodes = True
        if hasattr(smat, "surface_render_method"):
            try:
                smat.surface_render_method = "BLENDED"
            except Exception:
                pass
        snt = smat.node_tree
        snt.nodes.clear()
        sout = snt.nodes.new("ShaderNodeOutputMaterial")
        sbsdf = snt.nodes.new("ShaderNodeBsdfPrincipled")
        sbsdf.inputs["Base Color"].default_value = (0.01, 0.01, 0.015, 1.0)
        sbsdf.inputs["Roughness"].default_value = 1.0
        sbsdf.inputs["Alpha"].default_value = 0.42
        snt.links.new(sbsdf.outputs["BSDF"], sout.inputs["Surface"])
        sm.materials.append(smat)
        sobj = bpy.data.objects.new(f"{name}_GroundShadow", sm)
        sobj.parent = obj
        bpy.context.collection.objects.link(sobj)

    if face_camera is not None:
        cns = obj.constraints.new(type="LOCKED_TRACK")
        cns.target = face_camera
        cns.track_axis = "TRACK_NEGATIVE_Y"
        cns.lock_axis = "LOCK_Z"
    return obj, mat


def animate_3d_ip_motion(
    obj,
    waypoints: list,
    fps: int = 30,
    default_curve: str = "cinema_glide",
    hop_amp: float = 0.05,
):
    """Smoothly animate a 3D talking IP actor across timed world waypoints
    `[{"t": 0.0, "loc": (x,y,z), "scale": 1.0, "rot_z_deg": 0.0, "hop": True}, ...]`
    using silky monotonic cinema curves (zero linear robot slide!)."""
    if not waypoints:
        return
    from cinema_camera import eval_speed_curve

    wps = sorted(waypoints, key=lambda w: float(w["t"]))
    for i in range(len(wps) - 1):
        a, b = wps[i], wps[i + 1]
        t0, t1 = float(a["t"]), float(b["t"])
        f0 = max(1, int(round(t0 * fps)) + 1)
        f1 = max(f0, int(round(t1 * fps)) + 1)
        loc0 = Vector(a.get("loc", obj.location))
        loc1 = Vector(b.get("loc", loc0))
        sc0 = float(a.get("scale", 1.0))
        sc1 = float(b.get("scale", sc0))
        rz0 = math.radians(float(a.get("rot_z_deg", 0.0)))
        rz1 = math.radians(float(b.get("rot_z_deg", math.degrees(rz0))))
        curve = str(b.get("curve", default_curve))
        do_hop = bool(b.get("hop", (loc1 - loc0).length > 0.35))
        span = max(1, f1 - f0)
        for f in range(f0, f1 + 1):
            u = (f - f0) / float(span)
            e = eval_speed_curve(curve, u)
            p = loc0.lerp(loc1, e)
            if do_hop and hop_amp > 0.0:
                p = Vector((p.x, p.y, p.z + abs(math.sin(u * math.pi * 2.0)) * hop_amp * math.sin(u * math.pi)))
            s = lerp(sc0, sc1, e)
            obj.location = p
            obj.scale = (s, s, s)
            obj.rotation_euler[2] = lerp(rz0, rz1, e)
            obj.keyframe_insert("location", frame=f)
            obj.keyframe_insert("scale", frame=f)
            obj.keyframe_insert("rotation_euler", index=2, frame=f)


def animate_3d_ip_hop(obj, base_loc, f_start: int, f_end: int, fps: int = 30,
                      bpm: float = 128.0, hop_amp: float = 0.09, phase: float = 0.0):
    bx, by, bz = base_loc
    for f in range(f_start, f_end + 1):
        t = (f - 1) / float(fps)
        hop = abs(math.sin(t * (bpm / 60.0) * math.pi + phase)) * hop_amp
        obj.location = (bx, by, bz + hop)
        obj.keyframe_insert("location", frame=f)


def animate_3d_reveal(
    obj,
    f0: int,
    f1: int,
    style: str = "pop_up",
    drop_height: float = 1.4,
    base_loc=None,
    base_scale=None,
    hide_before: bool = True,
):
    """Animate any 3D voxel text, plaque, screen, or hero prop INTO the world on its exact spoken
    clause (`f0`..`f1`) instead of sitting pre-parked from frame 1!
    Styles:
      - 'pop_up'    : Crisp damped elastic overshoot pop (scale 0.02 -> 1.12 -> 1.0 + gentle 0.22m lift)
      - 'rise_in'   : Architectural expo-out emergence rising from `z - drop_height` -> `z`
      - 'drop_slam' : Heavy weighted drop from `z + drop_height` slamming into place with subtle squash"""
    f0 = int(f0)
    f1 = max(f0 + 1, int(f1))
    loc = Vector(base_loc) if base_loc is not None else obj.location.copy()
    sc = Vector(base_scale) if base_scale is not None else obj.scale.copy()

    if hide_before and f0 > 1:
        obj.location = loc
        obj.scale = (0.0001, 0.0001, 0.0001)
        obj.keyframe_insert("location", frame=1)
        obj.keyframe_insert("scale", frame=1)
        obj.keyframe_insert("location", frame=f0 - 1)
        obj.keyframe_insert("scale", frame=f0 - 1)

    span = float(max(1, f1 - f0))
    for f in range(f0, f1 + 1):
        u = clamp01((f - f0) / span)
        if style == "rise_in":
            e = ease_expo_long_tail(u, 4.2)
            cur_loc = Vector((loc.x, loc.y, loc.z - drop_height * (1.0 - e)))
            s = lerp(0.28, 1.0, e)
            cur_sc = Vector((sc.x * s, sc.y * s, sc.z * s))
        elif style == "drop_slam":
            if u < 0.58:
                k = clamp01(u / 0.58)
                e = k * k * k
                cur_loc = Vector((loc.x, loc.y, loc.z + drop_height * (1.0 - e)))
                s = lerp(0.55, 1.0, min(1.0, k * 1.4))
                cur_sc = Vector((sc.x * s, sc.y * s, sc.z * s))
            else:
                k = clamp01((u - 0.58) / 0.42)
                sq = math.sin(k * math.pi) * math.exp(-3.2 * k) * 0.14
                cur_loc = loc.copy()
                cur_sc = Vector((sc.x * (1.0 + sq), sc.y * (1.0 + sq * 0.5), sc.z * (1.0 - sq)))
        else:  # 'pop_up'
            e = ease_long_tail_wave(u, overshoot=0.12, freq=1.4, decay=5.2)
            s = max(0.01, e)
            cur_loc = Vector((loc.x, loc.y, loc.z - 0.22 * (1.0 - clamp01(ease_expo_long_tail(u, 3.8)))))
            cur_sc = Vector((sc.x * s, sc.y * s, sc.z * s))
        obj.location = cur_loc
        obj.scale = cur_sc
        obj.keyframe_insert("location", frame=f)
        obj.keyframe_insert("scale", frame=f)

    # Lock exact landing transform at f1
    obj.location = loc
    obj.scale = sc
    obj.keyframe_insert("location", frame=f1)
    obj.keyframe_insert("scale", frame=f1)
    return obj


# ---------------------------------------------------------------------------
# Shader-Based Distance-Fade Floor & Tactile Archive Paper Props (v8.0.0)
# ---------------------------------------------------------------------------
def make_distance_fade_floor(
    name: str = "DistanceFadeFloor",
    size: float = 240.0,
    z: float = 0.0,
    base_hex: str = "#14161A",
    grid_hex: str = "#262930",
    fade_hex: str = "#08090C",
    grid_spacing: float = 2.0,
    grid_width: float = 0.04,
    fade_start: float = 14.0,
    fade_end: float = 48.0,
    roughness: float = 0.88,
):
    """Build a vast single-quad architectural floor with a pure surface shader:
    crisp world-space grid hairlines + smooth radial/View-Z fade into `fade_hex`
    (zero volumetric fog overhead, zero hard floor slab edge)."""
    if not HAS_BLENDER:
        raise RuntimeError("make_distance_fade_floor requires Blender (bpy).")

    hs = float(size) * 0.5
    mesh = bpy.data.meshes.new(f"Mesh_{name}")
    mesh.from_pydata([(-hs, -hs, 0.0), (hs, -hs, 0.0), (hs, hs, 0.0), (-hs, hs, 0.0)], [], [(0, 1, 2, 3)])

    mat = bpy.data.materials.new(name=f"Mat_{name}")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = float(roughness)
    bsdf.inputs["Metallic"].default_value = 0.0

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    scale_node = nt.nodes.new("ShaderNodeVectorMath")
    scale_node.operation = "SCALE"
    scale_node.inputs["Scale"].default_value = 1.0 / max(1e-4, float(grid_spacing))
    nt.links.new(geom.outputs["Position"], scale_node.inputs["Vector"])

    frac_node = nt.nodes.new("ShaderNodeVectorMath")
    frac_node.operation = "FRACTION"
    nt.links.new(scale_node.outputs["Vector"], frac_node.inputs["Vector"])

    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(frac_node.outputs["Vector"], sep.inputs["Vector"])

    half_w_cell = min(0.45, max(1e-4, 0.5 * float(grid_width) / max(1e-4, float(grid_spacing))))

    def _axis_line(axis_out):
        sub = nt.nodes.new("ShaderNodeMath")
        sub.operation = "SUBTRACT"
        sub.inputs[1].default_value = 0.5
        nt.links.new(axis_out, sub.inputs[0])

        ab = nt.nodes.new("ShaderNodeMath")
        ab.operation = "ABSOLUTE"
        nt.links.new(sub.outputs["Value"], ab.inputs[0])

        dist_cell = nt.nodes.new("ShaderNodeMath")
        dist_cell.operation = "SUBTRACT"
        dist_cell.inputs[0].default_value = 0.5
        nt.links.new(ab.outputs["Value"], dist_cell.inputs[1])

        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.clamp = True
        mr.inputs["From Min"].default_value = half_w_cell * 0.65
        mr.inputs["From Max"].default_value = half_w_cell * 1.35
        mr.inputs["To Min"].default_value = 1.0
        mr.inputs["To Max"].default_value = 0.0
        nt.links.new(dist_cell.outputs["Value"], mr.inputs["Value"])
        return mr.outputs["Result"]

    line_x = _axis_line(sep.outputs["X"])
    line_y = _axis_line(sep.outputs["Y"])
    grid_mask = nt.nodes.new("ShaderNodeMath")
    grid_mask.operation = "MAXIMUM"
    nt.links.new(line_x, grid_mask.inputs[0])
    nt.links.new(line_y, grid_mask.inputs[1])

    cam_data = nt.nodes.new("ShaderNodeCameraData")
    mr_vz = nt.nodes.new("ShaderNodeMapRange")
    mr_vz.interpolation_type = "SMOOTHSTEP"
    mr_vz.clamp = True
    mr_vz.inputs["From Min"].default_value = float(fade_start)
    mr_vz.inputs["From Max"].default_value = max(float(fade_start) + 0.1, float(fade_end))
    mr_vz.inputs["To Min"].default_value = 0.0
    mr_vz.inputs["To Max"].default_value = 1.0
    nt.links.new(cam_data.outputs["View Z Depth"], mr_vz.inputs["Value"])

    mul_xy = nt.nodes.new("ShaderNodeVectorMath")
    mul_xy.operation = "MULTIPLY"
    mul_xy.inputs[1].default_value = (1.0, 1.0, 0.0)
    nt.links.new(geom.outputs["Position"], mul_xy.inputs[0])

    rad_len = nt.nodes.new("ShaderNodeVectorMath")
    rad_len.operation = "LENGTH"
    nt.links.new(mul_xy.outputs["Vector"], rad_len.inputs["Vector"])

    mr_rad = nt.nodes.new("ShaderNodeMapRange")
    mr_rad.interpolation_type = "SMOOTHSTEP"
    mr_rad.clamp = True
    mr_rad.inputs["From Min"].default_value = max(float(fade_start), float(size) * 0.20)
    mr_rad.inputs["From Max"].default_value = max(float(fade_end), float(size) * 0.44)
    mr_rad.inputs["To Min"].default_value = 0.0
    mr_rad.inputs["To Max"].default_value = 1.0
    nt.links.new(rad_len.outputs["Value"], mr_rad.inputs["Value"])

    fade_fac = nt.nodes.new("ShaderNodeMath")
    fade_fac.operation = "MAXIMUM"
    fade_fac.use_clamp = True
    nt.links.new(mr_vz.outputs["Result"], fade_fac.inputs[0])
    nt.links.new(mr_rad.outputs["Result"], fade_fac.inputs[1])

    mix_grid = nt.nodes.new("ShaderNodeMix")
    mix_grid.data_type = "RGBA"
    nt.links.new(grid_mask.outputs["Value"], mix_grid.inputs["Factor"])
    mix_grid.inputs["A"].default_value = hex_to_lin(base_hex)
    mix_grid.inputs["B"].default_value = hex_to_lin(grid_hex)

    mix_fade = nt.nodes.new("ShaderNodeMix")
    mix_fade.data_type = "RGBA"
    nt.links.new(fade_fac.outputs["Value"], mix_fade.inputs["Factor"])
    nt.links.new(mix_grid.outputs["Result"], mix_fade.inputs["A"])
    mix_fade.inputs["B"].default_value = hex_to_lin(fade_hex)
    nt.links.new(mix_fade.outputs["Result"], bsdf.inputs["Base Color"])

    if "Specular IOR Level" in bsdf.inputs:
        spec_mr = nt.nodes.new("ShaderNodeMapRange")
        spec_mr.clamp = True
        spec_mr.inputs["From Min"].default_value = 0.0
        spec_mr.inputs["From Max"].default_value = 1.0
        spec_mr.inputs["To Min"].default_value = 0.16
        spec_mr.inputs["To Max"].default_value = 0.0
        nt.links.new(fade_fac.outputs["Value"], spec_mr.inputs["Value"])
        nt.links.new(spec_mr.outputs["Result"], bsdf.inputs["Specular IOR Level"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mesh.materials.append(mat)

    obj = bpy.data.objects.new(name, mesh)
    obj.location = (0.0, 0.0, float(z))
    bpy.context.collection.objects.link(obj)
    return obj


def make_paper_prop(
    name: str,
    img_path,
    width: float = 2.4,
    height: float = 3.2,
    location=(0.0, 0.0, 0.0),
    rotation_euler=(0.0, 0.0, 0.0),
    bend: float = 0.05,
    torn_edge: bool = True,
    disp_mm: float = 1.2,
    desaturate: bool = False,
):
    """Build a subdivided tactile archival paper prop with natural curvature, <= 1.5mm safe
    micro-bump, optional random-walk torn alpha edge, and sRGB texture mapping."""
    if not HAS_BLENDER:
        raise RuntimeError("make_paper_prop requires Blender (bpy).")

    img = bpy.data.images.load(str(img_path), check_existing=True)
    img.colorspace_settings.name = "sRGB"

    safe_disp_m = min(1.5, max(0.0, float(disp_mm))) * 0.001
    nx, ny = 24, 32
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    grid_verts = []
    for j in range(ny + 1):
        v = j / float(ny)
        row = []
        for i in range(nx + 1):
            u = i / float(nx)
            sx = (u - 0.5) * float(width)
            sz = (v - 0.5) * float(height)
            curl = float(bend) * (math.sin(u * math.pi) * 0.65 + (v - 0.5) * (v - 0.5) * 1.4 - 0.35)
            micro = safe_disp_m * 0.45 * math.sin(u * 17.0 + v * 9.0) * math.cos(v * 21.0)
            row.append(bm.verts.new((sx, curl + micro, sz)))
        grid_verts.append(row)

    for j in range(ny):
        for i in range(nx):
            v00 = grid_verts[j][i]
            v10 = grid_verts[j][i + 1]
            v11 = grid_verts[j + 1][i + 1]
            v01 = grid_verts[j + 1][i]
            face = bm.faces.new((v00, v10, v11, v01))
            face.smooth = True
            uvs = (
                (i / float(nx), j / float(ny)),
                ((i + 1) / float(nx), j / float(ny)),
                ((i + 1) / float(nx), (j + 1) / float(ny)),
                (i / float(nx), (j + 1) / float(ny)),
            )
            for loop, uv_val in zip(face.loops, uvs):
                loop[uv_layer].uv = uv_val

    mesh = bpy.data.meshes.new(f"MeshPaper_{name}")
    bm.to_mesh(mesh)
    bm.free()

    mat = bpy.data.materials.new(name=f"Paper_{name}")
    mat.use_nodes = True
    if hasattr(mat, "surface_render_method") and torn_edge:
        try:
            mat.surface_render_method = "DITHERED"
        except Exception:
            pass

    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = 0.0
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.08

    tc = nt.nodes.new("ShaderNodeTexCoord")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Linear"
    nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])

    if desaturate:
        hs = nt.nodes.new("ShaderNodeHueSaturation")
        hs.inputs["Saturation"].default_value = 0.0
        nt.links.new(tex.outputs["Color"], hs.inputs["Color"])
        nt.links.new(hs.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

    fiber_noise = nt.nodes.new("ShaderNodeTexNoise")
    fiber_noise.inputs["Scale"].default_value = 42.0
    fiber_noise.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["UV"], fiber_noise.inputs["Vector"])

    rough_mr = nt.nodes.new("ShaderNodeMapRange")
    rough_mr.clamp = True
    rough_mr.inputs["From Min"].default_value = 0.25
    rough_mr.inputs["From Max"].default_value = 0.75
    rough_mr.inputs["To Min"].default_value = 0.80
    rough_mr.inputs["To Max"].default_value = 0.92
    nt.links.new(fiber_noise.outputs["Fac"], rough_mr.inputs["Value"])
    nt.links.new(rough_mr.outputs["Result"], bsdf.inputs["Roughness"])

    if safe_disp_m > 0.0:
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.06
        bump.inputs["Distance"].default_value = safe_disp_m
        nt.links.new(fiber_noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    if torn_edge:
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

        tear_noise = nt.nodes.new("ShaderNodeTexNoise")
        tear_noise.inputs["Scale"].default_value = 16.0
        tear_noise.inputs["Detail"].default_value = 6.0
        tear_noise.inputs["Roughness"].default_value = 0.68
        nt.links.new(tc.outputs["UV"], tear_noise.inputs["Vector"])

        tear_off = nt.nodes.new("ShaderNodeMapRange")
        tear_off.clamp = True
        tear_off.inputs["From Min"].default_value = 0.20
        tear_off.inputs["From Max"].default_value = 0.80
        tear_off.inputs["To Min"].default_value = -0.020
        tear_off.inputs["To Max"].default_value = 0.008
        nt.links.new(tear_noise.outputs["Fac"], tear_off.inputs["Value"])

        u_jitter = nt.nodes.new("ShaderNodeMath")
        u_jitter.operation = "ADD"
        nt.links.new(sep.outputs["X"], u_jitter.inputs[0])
        nt.links.new(tear_off.outputs["Result"], u_jitter.inputs[1])

        edge_mask = nt.nodes.new("ShaderNodeMapRange")
        edge_mask.clamp = True
        edge_mask.inputs["From Min"].default_value = 0.980
        edge_mask.inputs["From Max"].default_value = 0.988
        edge_mask.inputs["To Min"].default_value = 1.0
        edge_mask.inputs["To Max"].default_value = 0.0
        nt.links.new(u_jitter.outputs["Value"], edge_mask.inputs["Value"])

        alpha_mul = nt.nodes.new("ShaderNodeMath")
        alpha_mul.operation = "MULTIPLY"
        nt.links.new(tex.outputs["Alpha"], alpha_mul.inputs[0])
        nt.links.new(edge_mask.outputs["Result"], alpha_mul.inputs[1])
        nt.links.new(alpha_mul.outputs["Value"], bsdf.inputs["Alpha"])
    else:
        nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mesh.materials.append(mat)

    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation_euler
    bpy.context.collection.objects.link(obj)
    return obj


# ---------------------------------------------------------------------------
# Lighting Helpers (With Light Reflection Hygiene!)
# ---------------------------------------------------------------------------
def _apply_light_hygiene(lo, ld, hide_from_camera_and_glossy: bool) -> None:
    if not hide_from_camera_and_glossy:
        return
    if hasattr(lo, "visible_camera"):
        lo.visible_camera = False
    if hasattr(lo, "visible_glossy"):
        lo.visible_glossy = False
    if hasattr(ld, "specular_factor"):
        ld.specular_factor = min(float(getattr(ld, "specular_factor", 1.0)), 0.25)


def add_sun_light(
    name,
    energy,
    color_hex="#FFF4DE",
    rotation_deg=(46, 20, -35),
    angle_deg=9.0,
    hide_from_camera_and_glossy: bool = False,
):
    ld = bpy.data.lights.new(name=name, type="SUN")
    ld.energy = energy
    ld.color = hex_to_lin(color_hex)[:3]
    ld.angle = math.radians(angle_deg)
    lo = bpy.data.objects.new(name=name, object_data=ld)
    lo.rotation_euler = tuple(math.radians(a) for a in rotation_deg)
    _apply_light_hygiene(lo, ld, hide_from_camera_and_glossy)
    bpy.context.collection.objects.link(lo)
    return lo


def add_area_light(
    name,
    location,
    energy,
    color_hex,
    size=4.5,
    rotation_deg=(0, 0, 0),
    hide_from_camera_and_glossy: bool = True,
):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.energy = energy
    ld.size = size
    ld.color = hex_to_lin(color_hex)[:3]
    lo = bpy.data.objects.new(name=name, object_data=ld)
    lo.location = location
    lo.rotation_euler = tuple(math.radians(a) for a in rotation_deg)
    _apply_light_hygiene(lo, ld, hide_from_camera_and_glossy)
    bpy.context.collection.objects.link(lo)
    return lo


def add_point_light(
    name,
    location,
    energy,
    color_hex,
    radius=0.8,
    hide_from_camera_and_glossy: bool = True,
):
    ld = bpy.data.lights.new(name=name, type="POINT")
    ld.energy = energy
    ld.shadow_soft_size = radius
    ld.color = hex_to_lin(color_hex)[:3]
    lo = bpy.data.objects.new(name=name, object_data=ld)
    lo.location = location
    _apply_light_hygiene(lo, ld, hide_from_camera_and_glossy)
    bpy.context.collection.objects.link(lo)
    return lo


# ---------------------------------------------------------------------------
# Dual-Tier AgX/Standard EEVEE Next & Cycles Metal GPU Scene Configuration
# ---------------------------------------------------------------------------
def setup_eevee_tier(tier: str = "draft", aspect: str = "16:9", fps: int = 30,
                     palette_name="editorial_daylight",
                     bg_hex: str = None, bg_strength: Optional[float] = None,
                     bloom_threshold: Optional[float] = None, bloom_strength: Optional[float] = None,
                     bloom_size: Optional[float] = None,
                     engine: str = "eevee", cycles_samples: int = 32,
                     look: Optional[str] = None, exposure: Optional[float] = None,
                     view_transform: Optional[str] = None, look_kit: Optional[dict] = None):
    """Initialize a fresh Blender 4.5 scene with unified look-kit grading + 30fps motion blur in ALL tiers.
    Supports both `engine='eevee'` (EEVEE Next) and `engine='cycles'` (Apple Silicon Metal GPU + OIDN).
    `look_kit` from `create_look_kit()` unifies palette, view_transform, look, exposure, and bloom across acts."""
    if not HAS_BLENDER:
        raise RuntimeError("setup_eevee_tier requires Blender (bpy).")
    if tier not in TIER_CONFIGS:
        raise ValueError(f"Unknown tier '{tier}'. Choose from: {list(TIER_CONFIGS.keys())}")
    engine_norm = str(engine).lower().strip()
    if engine_norm not in ("eevee", "cycles"):
        raise ValueError(f"Unknown engine '{engine}'. Choose from: ['eevee', 'cycles']")

    cfg = TIER_CONFIGS[tier]
    if look_kit is not None:
        pal = resolve_palette(look_kit.get("palette") or look_kit.get("palette_name") or palette_name)
        eff_pal_name = look_kit.get("palette_name", palette_name if isinstance(palette_name, str) else "custom")
        eff_bg_hex = bg_hex or look_kit.get("bg_hex") or pal["bg"]
        eff_bg_str = float(look_kit.get("bg_strength", 0.24) if bg_strength is None else bg_strength)
        eff_bt = float(look_kit.get("bloom_threshold", 1.38) if bloom_threshold is None else bloom_threshold)
        eff_bs = float(look_kit.get("bloom_strength", 0.09) if bloom_strength is None else bloom_strength)
        eff_bz = float(look_kit.get("bloom_size", 0.34) if bloom_size is None else bloom_size)
        eff_vt = str(look_kit.get("view_transform", "AgX") if view_transform is None else view_transform)
        eff_look = str(look_kit.get("look", "AgX - High Contrast") if look is None else look)
        eff_exp = float(look_kit.get("exposure", -0.08) if exposure is None else exposure)
    else:
        pal = resolve_palette(palette_name)
        eff_pal_name = palette_name if isinstance(palette_name, str) else "custom"
        eff_bg_hex = bg_hex or pal["bg"]
        eff_bg_str = 0.24 if bg_strength is None else float(bg_strength)
        eff_bt = 1.38 if bloom_threshold is None else float(bloom_threshold)
        eff_bs = 0.09 if bloom_strength is None else float(bloom_strength)
        eff_bz = 0.34 if bloom_size is None else float(bloom_size)
        eff_vt = "AgX" if view_transform is None else str(view_transform)
        eff_look = "AgX - High Contrast" if look is None else str(look)
        eff_exp = -0.08 if exposure is None else float(exposure)

    res_w, res_h = ASPECT_RESOLUTIONS[tier].get(aspect, ASPECT_RESOLUTIONS[tier]["16:9"])

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.resolution_x = res_w
    scene.render.resolution_y = res_h
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.frame_step = cfg["frame_step"]
    scene.render.image_settings.file_format = "PNG"

    scene["render_tier"] = tier
    scene["render_engine"] = engine_norm
    scene["base_fps"] = fps
    scene["palette_name"] = eff_pal_name

    if engine_norm == "cycles":
        scene.render.engine = "CYCLES"
        try:
            prefs = bpy.context.preferences.addons["cycles"].preferences
            prefs.compute_device_type = "METAL"
            prefs.get_devices()
            for d in prefs.devices:
                d.use = (d.type == "METAL")
            scene.cycles.device = "GPU"
        except Exception:
            pass
        cy = scene.cycles
        cy.samples = max(16, cycles_samples // 2) if tier == "draft" else cycles_samples
        cy.use_adaptive_sampling = True
        cy.adaptive_threshold = 0.025
        cy.use_denoising = True
        cy.denoiser = "OPENIMAGEDENOISE"
        cy.max_bounces = 6
        cy.diffuse_bounces = 3
        cy.glossy_bounces = 2
        cy.transmission_bounces = 4
        cy.transparent_max_bounces = 8
        cy.caustics_reflective = False
        cy.caustics_refractive = False
    else:
        scene.render.engine = "BLENDER_EEVEE_NEXT"
        ee = scene.eevee
        ee.taa_render_samples = cfg["samples"]
        ee.use_raytracing = cfg["raytracing"]
        ee.use_gtao = cfg["gtao"]
        ee.gtao_distance = 1.6 if tier in ("master", "ultra") else 1.2
        ee.gtao_quality = 0.75 if tier in ("master", "ultra") else 0.5
        ee.use_shadows = cfg["shadows"]
        ee.shadow_ray_count = cfg["shadow_rays"]
        ee.shadow_step_count = cfg["shadow_steps"]
        ee.motion_blur_steps = cfg["mb_steps"]

    scene.render.use_motion_blur = cfg["motion_blur"]
    scene.render.motion_blur_shutter = 0.55
    if hasattr(scene.render, "motion_blur_position"):
        scene.render.motion_blur_position = "START"

    try:
        scene.view_settings.view_transform = eff_vt
        scene.view_settings.look = eff_look
    except Exception:
        pass
    scene.view_settings.exposure = eff_exp

    world = bpy.data.worlds.new("CinemaWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        r, g, b, _ = hex_to_lin(eff_bg_hex)
        bg.inputs["Color"].default_value = (r, g, b, 1.0)
        bg.inputs["Strength"].default_value = eff_bg_str

    scene.use_nodes = bool(cfg["bloom"])
    if cfg["bloom"]:
        cnt = scene.node_tree
        cnt.nodes.clear()
        rl = cnt.nodes.new("CompositorNodeRLayers")
        glare = cnt.nodes.new("CompositorNodeGlare")
        glare.glare_type = "BLOOM"  # Strictly BLOOM, never STREAKS
        glare.inputs["Threshold"].default_value = eff_bt
        glare.inputs["Strength"].default_value = eff_bs
        glare.inputs["Size"].default_value = eff_bz
        glare.inputs["Smoothness"].default_value = 0.25
        comp = cnt.nodes.new("CompositorNodeComposite")
        cnt.links.new(rl.outputs["Image"], glare.inputs["Image"])
        cnt.links.new(glare.outputs["Image"], comp.inputs["Image"])
    return scene


# ---------------------------------------------------------------------------
# Legacy Camera Wrappers (Superseded by `CinemaDirectorRig.add_continuous_flight()`)
# ---------------------------------------------------------------------------
def create_cinema_camera(name="CinemaCam", dof_fstop=2.2, tier=None):
    """Legacy basic camera helper; prefer `CinemaDirectorRig` for continuous PCHIP flights."""
    scene = bpy.context.scene
    eff_tier = tier or scene.get("render_tier", "draft")
    use_dof = TIER_CONFIGS.get(eff_tier, TIER_CONFIGS["draft"])["dof"]

    cam_data = bpy.data.cameras.new(name)
    cam_data.clip_start = 0.08
    cam_data.clip_end = 1500.0
    cam_data.dof.use_dof = use_dof
    cam_data.dof.aperture_fstop = dof_fstop
    cam_obj = bpy.data.objects.new(name, cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    target = bpy.data.objects.new(f"{name}_Target", None)
    bpy.context.collection.objects.link(target)
    cns = cam_obj.constraints.new(type="TRACK_TO")
    cns.target = target
    cns.track_axis = "TRACK_NEGATIVE_Z"
    cns.up_axis = "UP_Y"
    cam_data.dof.focus_object = target
    return cam_obj, target


def bake_cinema_beats(cam_obj, target_obj, beats, fps=30, total_frames=240,
                      impact_times=None, shake_amp=0.14):
    """Legacy beat-baking wrapper superseded by `CinemaDirectorRig.add_continuous_flight()`.

    Defaults to clean monotonic `slow_fast_slow` transitions and zero drift when unspecified."""
    impact_times = impact_times or []
    cam_data = cam_obj.data
    beats = sorted(beats, key=lambda b: float(b["t_arrive"]))

    yaws, pitches = [], []
    for b in beats:
        v = Vector(b["tgt"]) - Vector(b["pos"])
        yaws.append(math.degrees(math.atan2(v.x, v.y)))
        pitches.append(math.degrees(math.atan2(v.z, max(1e-4, math.hypot(v.x, v.y)))))
    if len(beats) >= 3:
        yaw_span = max(yaws) - min(yaws)
        pitch_span = max(pitches) - min(pitches)
        if yaw_span < 22.0 and pitch_span < 14.0:
            print(f"[CAMERA_WARNING] Monotonous frontal camera detected (yaw_span={yaw_span:.1f}deg, pitch_span={pitch_span:.1f}deg)! Add orbital yaw & elevation shifts!")

    def eval_beat_hold(b, t, t_next_transit_start):
        t0 = float(b["t_arrive"])
        span = max(0.25, t_next_transit_start - t0)
        u = clamp01((t - t0) / span)
        e = 1.0 - (1.0 - u) ** 1.65
        pos = Vector(b["pos"]) + Vector(b.get("drift_pos", (0.0, 0.0, 0.0))) * e
        tgt = Vector(b["tgt"]) + Vector(b.get("drift_tgt", (0.0, 0.0, 0.0))) * e
        lens = lerp(float(b.get("lens", 42.0)), float(b.get("drift_lens", b.get("lens", 42.0))), e)
        fstop = float(b.get("fstop", 2.2))
        return pos, tgt, lens, fstop

    for f in range(1, total_frames + 1):
        t = (f - 1) / float(fps)
        pos = tgt = None
        lens, fstop = 42.0, 2.2

        b0 = beats[0]
        if t < float(b0["t_arrive"]) and "start_pos" in b0:
            u = clamp01(t / max(0.05, float(b0["t_arrive"])))
            fn = CURVES.get(b0.get("curve", "slow_fast_slow"), ease_slow_fast_slow)
            e = fn(u)
            pos = vlerp(b0["start_pos"], b0["pos"], e) + Vector(b0.get("arc", (0, 0, 0))) * math.sin(e * math.pi)
            tgt = vlerp(b0.get("start_tgt", b0["tgt"]), b0["tgt"], e)
            lens = lerp(float(b0.get("start_lens", b0.get("lens", 42.0))), float(b0.get("lens", 42.0)), e)
            fstop = lerp(float(b0.get("start_fstop", 2.0)), float(b0.get("fstop", 2.2)), e)
        else:
            for idx, b in enumerate(beats):
                t_start_hold = float(b["t_arrive"])
                if idx + 1 < len(beats):
                    bn = beats[idx + 1]
                    tr_dur = float(bn.get("transit_dur", 0.46))
                    t_tr_start = max(t_start_hold + 0.05, float(bn["t_arrive"]) - tr_dur)
                    t_tr_end = float(bn["t_arrive"])
                else:
                    t_tr_start = total_frames / float(fps) + 10.0
                    t_tr_end = t_tr_start

                if t <= t_tr_start or idx == len(beats) - 1:
                    pos, tgt, lens, fstop = eval_beat_hold(b, t, t_tr_start)
                    break
                elif t_tr_start < t <= t_tr_end:
                    p_from, t_from, l_from, f_from = eval_beat_hold(b, t_tr_start, t_tr_start)
                    u = clamp01((t - t_tr_start) / max(0.05, t_tr_end - t_tr_start))
                    fn = CURVES.get(bn.get("curve", "slow_fast_slow"), ease_slow_fast_slow)
                    e = fn(u)
                    pos = vlerp(p_from, bn["pos"], e) + Vector(bn.get("arc", (0, 0, 0))) * math.sin(e * math.pi)
                    tgt = vlerp(t_from, bn["tgt"], e) + Vector(bn.get("tgt_arc", (0, 0, 0))) * math.sin(e * math.pi)
                    lens = lerp(l_from, float(bn.get("lens", l_from)), e)
                    fstop = lerp(f_from, float(bn.get("fstop", f_from)), e)
                    break

        for it in impact_times:
            dt = t - it
            if 0.0 <= dt < 0.26:
                dec = math.exp(-dt * 16.0) * shake_amp
                pos += Vector((math.sin(dt * 90.0) * dec, 0.0, math.cos(dt * 115.0) * dec * 0.8))

        cam_obj.location = pos
        target_obj.location = tgt
        cam_data.lens = lens
        cam_data.dof.aperture_fstop = fstop
        cam_obj.keyframe_insert(data_path="location", frame=f)
        target_obj.keyframe_insert(data_path="location", frame=f)
        cam_data.keyframe_insert(data_path="lens", frame=f)
        cam_data.dof.keyframe_insert(data_path="aperture_fstop", frame=f)


def bake_camera_shots(cam_obj, target_obj, shots, fps=30, total_frames=240, impact_times=None, shake_amp=0.14):
    """Legacy shot wrapper superseded by `CinemaDirectorRig.add_continuous_flight()`."""
    beats = []
    for idx, s in enumerate(shots):
        b = {
            "t_arrive": s["t0"] + min(0.55, (s["t1"] - s["t0"]) * 0.35) if idx > 0 else s["t0"] + min(0.75, (s["t1"] - s["t0"]) * 0.45),
            "transit_dur": min(0.52, max(0.32, (s["t1"] - s["t0"]) * 0.28)),
            "pos": s["pos1"], "tgt": s["tgt1"],
            "drift_pos": s.get("drift_pos", (0.0, 0.0, 0.0)),
            "arc": s.get("arc", (0, 0, 0)),
            "lens": s.get("lens1", 42.0), "fstop": s.get("fstop1", 2.2),
            "curve": s.get("curve", "slow_fast_slow"),
        }
        if idx == 0:
            b["start_pos"] = s["pos0"]
            b["start_tgt"] = s["tgt0"]
            b["start_lens"] = s.get("lens0", 42.0)
        beats.append(b)
    bake_cinema_beats(cam_obj, target_obj, beats, fps=fps, total_frames=total_frames, impact_times=impact_times, shake_amp=shake_amp)


def render_scene_output(scene, out_dir, stem: str, mode: str = "video", frames=None):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    tier = scene.get("render_tier", "draft")
    cfg = TIER_CONFIGS[tier]

    if mode == "stills":
        frames = frames or [1]
        saved = []
        for f in frames:
            scene.frame_set(int(f))
            fp = str(out_dir / f"{stem}_{tier}_f{int(f):04d}.png")
            scene.render.image_settings.file_format = "PNG"
            scene.render.filepath = fp
            bpy.ops.render.render(write_still=True)
            print(f"RENDERED_STILL: {fp}")
            saved.append(fp)
        return saved

    base_fps = int(scene.get("base_fps", 30))
    step = cfg["frame_step"]
    scene.frame_step = step
    scene.render.fps = max(1, base_fps // step)

    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = cfg["crf"]
    scene.render.ffmpeg.ffmpeg_preset = cfg["preset"]
    out_mp4 = str(out_dir / f"{stem}_{tier}.mp4")
    scene.render.filepath = out_mp4
    bpy.ops.render.render(animation=True)
    print(f"RENDERED_VIDEO: {out_mp4} (tier={tier}, {scene.render.resolution_x}x{scene.render.resolution_y}@{scene.render.fps}fps)")
    return out_mp4
