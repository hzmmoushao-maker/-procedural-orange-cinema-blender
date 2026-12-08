"""Blender 4.5+ World-Scale Micro-Voxel Cinema Engine (v3.5.0 — Physical-Material Anti-RGB Filmic + Cycles Metal GPU).

Architectural Guarantees Solving ALL Cinema & Visual Quality Failures:
  1. NO COLLAPSED FLOATING LEGO PLATES:
     `build_world_horizon()` builds a continuous 240m ground/water plane + 360-deg perimeter
     distant skyline/campus + crisp sky gradient + `clear_box` corridor guard.
  2. NO GARISH RAINBOW / DUAL-RGB GAMER NEON & NO WASHOUT WHITEWASH:
     Uses Blender 4.5 `AgX` + `AgX - High Contrast` filmic color management (`exposure=-0.08`,
     `bg_strength=0.24`), starter or custom 75/15/10 cinema palettes (`PALETTES` / `resolve_palette`),
     matte physical shaders first, and restrained emission (`emit_soft=0.60`, `emit_hot=1.15`, `glass_soft=0.30`).
  3. NO PPT 2D-TO-3D WIPES & NO GLARE-WASHED 2D SCREENS:
     `place_2d_screen_in_3d(..., anti_glare=True)` mounts 2D UI screens, chat windows, documents
     & charts directly inside Blender's 3D camera space with museum anti-glare shaders —
     enabling genuine Screen-Dive Portals and 3D UI Z-Corridors with ZERO double-lit haze!
  4. TRUE FILM CINEMATOGRAPHY (`CinemaDirectorRig` in `cinema_camera.py` — ZERO Left-Right Whip Spam!):
     Exact Cubic-Bezier Speed Graphs (`ease_in_out_cinema` 先慢后快再慢, `slow_in_fast_out` 先慢后快,
     `fast_in_slow_out` 先快后慢, `dramatic_s_surge`, `weighted_steadicam`, `overshoot_settle`),
     decoupled Optical Rack Focus, Polar Crane Orbits, Hitchcock Vertigo Dolly-Zoom,
     3-Point Steadicam Parallax Glides, and true Orthonormal Camera Roll / Banking!
  5. DUAL-ENGINE 30fps MOTION-BLURRED 480p DRAFT -> ONE-FLAG 1080p MASTER:
     `--tier draft` renders `854x480 @ 30fps` WITH real 2-step motion blur & DOF (~0.16s/f);
     `--tier master` upgrades ONE flag to `1920x1080 @ 30fps` EEVEE Next Raytracing GI + GTAO + tight
     BLOOM, or `--engine cycles` with Apple Silicon Metal GPU + OpenImageDenoise!
"""

import math
import random
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

from cinema_camera import (
    CinemaDirectorRig,
    SPEED_CURVES,
    comma_push,
    cubic_bezier_ease,
    dramatic_s_surge,
    ease_in_out_cinema,
    fast_in_slow_out,
    look_at_matrix_with_roll,
    overshoot_settle,
    slow_in_fast_out,
    snappy_station_whip,
    weighted_steadicam,
)

# ---------------------------------------------------------------------------
# Starter 75/15/10 Cinema Color Palettes (LOW-SAT Architectural Neutrals + 1 Accent!)
# NOTE: Starter references ONLY — NOT mandatory templates! Any new topic may define its own
# custom low-saturation 75/15/10 palette dict matching its physical world and mood.
# ANTI-RGB RULE (v3.5.0): NEVER combine glowing red/orange (`accent`) with bright cyan/blue
# emissions on dark surfaces! `signal_cool` is intentionally calibrated to ultra-low-sat
# architectural mist/pewter (matte/metal accent ONLY — never neon blue RGB strips!).
# ---------------------------------------------------------------------------
PALETTES = {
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


def hex_to_lin(hex_str: str, jitter: float = 0.0, rng: random.Random = None, max_sat: float = 0.86):
    h = hex_str.lstrip("#")
    r, g, b = int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0
    # Softly tame extreme primary neon hexes (#00FFFF / #FFFF00 / #FF0000) so AgX stays rich & filmic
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
# Shared Voxel Materials (Tuned for AgX Cinema Harmony — Zero Plastic Glare!)
# ---------------------------------------------------------------------------
def build_voxel_materials():
    mats = {}

    def make_mat(name, roughness=0.76, metallic=0.03, emission_strength=0.0, spec=0.28):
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
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return mat

    mats["matte"] = make_mat("VoxMatte", roughness=0.84, metallic=0.02, emission_strength=0.0, spec=0.14)
    mats["metal"] = make_mat("VoxMetal", roughness=0.30, metallic=0.85, emission_strength=0.0, spec=0.58)
    # Anti-RGB calibrated emission (v3.5.0): subtle sculptural glow ONLY — never over-driven blood-red neon!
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
# Lighting Helpers
# ---------------------------------------------------------------------------
def add_sun_light(name, energy, color_hex="#FFF4DE", rotation_deg=(46, 20, -35), angle_deg=9.0):
    ld = bpy.data.lights.new(name=name, type="SUN")
    ld.energy = energy
    ld.color = hex_to_lin(color_hex)[:3]
    ld.angle = math.radians(angle_deg)
    lo = bpy.data.objects.new(name=name, object_data=ld)
    lo.rotation_euler = tuple(math.radians(a) for a in rotation_deg)
    bpy.context.collection.objects.link(lo)
    return lo


def add_area_light(name, location, energy, color_hex, size=4.5, rotation_deg=(0, 0, 0)):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.energy = energy
    ld.size = size
    ld.color = hex_to_lin(color_hex)[:3]
    lo = bpy.data.objects.new(name=name, object_data=ld)
    lo.location = location
    lo.rotation_euler = tuple(math.radians(a) for a in rotation_deg)
    bpy.context.collection.objects.link(lo)
    return lo


def add_point_light(name, location, energy, color_hex, radius=0.8):
    ld = bpy.data.lights.new(name=name, type="POINT")
    ld.energy = energy
    ld.shadow_soft_size = radius
    ld.color = hex_to_lin(color_hex)[:3]
    lo = bpy.data.objects.new(name=name, object_data=ld)
    lo.location = location
    bpy.context.collection.objects.link(lo)
    return lo


# ---------------------------------------------------------------------------
# Dual-Tier AgX EEVEE Next / Cycles Metal GPU Scene Configuration
# ---------------------------------------------------------------------------
def setup_eevee_tier(tier: str = "draft", aspect: str = "16:9", fps: int = 30,
                     palette_name="editorial_daylight",
                     bg_hex: str = None, bg_strength: float = 0.24,
                     bloom_threshold: float = 1.38, bloom_strength: float = 0.09,
                     bloom_size: float = 0.34,
                     engine: str = "eevee", cycles_samples: int = 32,
                     look: str = "AgX - High Contrast", exposure: float = -0.08):
    """Initialize a fresh Blender 4.5 scene with AgX cinema grading + 30fps motion blur in ALL tiers.
    Supports both `engine='eevee'` (EEVEE Next) and `engine='cycles'` (Apple Silicon Metal GPU + OIDN).
    `palette_name` accepts either a starter key in `PALETTES` or a bespoke custom palette dict."""
    if tier not in TIER_CONFIGS:
        raise ValueError(f"Unknown tier '{tier}'. Choose from: {list(TIER_CONFIGS.keys())}")
    engine_norm = str(engine).lower().strip()
    if engine_norm not in ("eevee", "cycles"):
        raise ValueError(f"Unknown engine '{engine}'. Choose from: ['eevee', 'cycles']")
    cfg = TIER_CONFIGS[tier]
    pal = resolve_palette(palette_name)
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
    scene["palette_name"] = palette_name if isinstance(palette_name, str) else "custom"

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
    # Prevent Frame-1 centered shutter from backward-sampling non-existent frame 0 on IMAGE SEQUENCE screens!
    if hasattr(scene.render, "motion_blur_position"):
        scene.render.motion_blur_position = "START"

    # Filmic AgX color management -> silky highlight rolloff, rich grounded blacks, ZERO garish neon clipping!
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = look
    except Exception:
        pass
    scene.view_settings.exposure = exposure

    world = bpy.data.worlds.new("CinemaWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        r, g, b, _ = hex_to_lin(bg_hex or pal["bg"])
        bg.inputs["Color"].default_value = (r, g, b, 1.0)
        bg.inputs["Strength"].default_value = bg_strength

    scene.use_nodes = bool(cfg["bloom"])
    if cfg["bloom"]:
        cnt = scene.node_tree
        cnt.nodes.clear()
        rl = cnt.nodes.new("CompositorNodeRLayers")
        glare = cnt.nodes.new("CompositorNodeGlare")
        glare.glare_type = "BLOOM"
        glare.inputs["Threshold"].default_value = bloom_threshold
        glare.inputs["Strength"].default_value = bloom_strength
        glare.inputs["Size"].default_value = bloom_size
        glare.inputs["Smoothness"].default_value = 0.25
        comp = cnt.nodes.new("CompositorNodeComposite")
        cnt.links.new(rl.outputs["Image"], glare.inputs["Image"])
        cnt.links.new(glare.outputs["Image"], comp.inputs["Image"])
    return scene


# ---------------------------------------------------------------------------
# TRUE AE SNAP-AND-TAIL CINEMA CAMERA ENGINE (Eliminates Glacial Crawling!)
# ---------------------------------------------------------------------------
def create_cinema_camera(name="CinemaCam", dof_fstop=2.2, tier=None):
    scene = bpy.context.scene
    eff_tier = tier or scene.get("render_tier", "draft")
    use_dof = TIER_CONFIGS.get(eff_tier, TIER_CONFIGS["draft"])["dof"]

    cam_data = bpy.data.cameras.new(name)
    cam_data.clip_start = 0.08
    cam_data.clip_end = 400.0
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
    """True AE Snap-and-Tail Cinema Camera Track!

    Each beat dict defines a dramatic spatial STATION (not a sluggish 4-second crawl):
      - t_arrive: timestamp when the snappy whip/dive ARRIVES at this beat's station
      - transit_dur: fast whip/dive/orbit duration leading INTO t_arrive (0.35 - 0.58s, default 0.48s!)
      - pos: (x, y, z) station camera position at arrival
      - tgt: (x, y, z) look-at hero focus position at arrival
      - drift_pos: (dx, dy, dz) silky long-tail continuous coast during the hold until the next whip!
      - drift_tgt: (dx, dy, dz) subtle target breathing during the hold
      - arc: (ax, ay, az) curved orbital bulge during the fast transit
      - lens: focal length (mm), fstop: DOF aperture
      - curve: 'snap_whip' (default!) | 'expo_long_tail' | 'slow_fast_slow'

    Result: Explosive 0.45s motion-blurred spatial whips/dives/orbits landing smoothly into
    a velvety long-tail glide — ZERO glacial crawling, ZERO static dead holds!
    """
    impact_times = impact_times or []
    cam_data = cam_obj.data
    beats = sorted(beats, key=lambda b: float(b["t_arrive"]))

    # Pre-check multi-axis camera angle diversity (warn loudly if stuck frontal!)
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
        # Smooth long-tail deceleration curve during hold (velocity starts higher right out of whip & coasts smoothly!)
        e = 1.0 - (1.0 - u) ** 1.65
        pos = Vector(b["pos"]) + Vector(b.get("drift_pos", (0.0, 0.0, 0.0))) * e
        tgt = Vector(b["tgt"]) + Vector(b.get("drift_tgt", (0.0, 0.0, 0.0))) * e
        lens = lerp(float(b.get("lens", 42.0)), float(b.get("drift_lens", b.get("lens", 42.0))), e)
        fstop = float(b.get("fstop", 2.2))
        return pos, tgt, lens, fstop

    for f in range(1, total_frames + 1):
        t = (f - 1) / float(fps)
        # Determine whether `t` is inside a beat's fast snap-transit OR its silky long-tail coast!
        pos = tgt = None
        lens, fstop = 42.0, 2.2

        # Check Beat 0 opening dive (if t < beats[0].t_arrive and beats[0] has 'start_pos')
        b0 = beats[0]
        if t < float(b0["t_arrive"]) and "start_pos" in b0:
            u = clamp01(t / max(0.05, float(b0["t_arrive"])))
            fn = CURVES.get(b0.get("curve", "snap_whip"), ease_snap_whip)
            e = fn(u)
            pos = vlerp(b0["start_pos"], b0["pos"], e) + Vector(b0.get("arc", (0, 0, 0))) * math.sin(e * math.pi)
            tgt = vlerp(b0.get("start_tgt", b0["tgt"]), b0["tgt"], e)
            lens = lerp(float(b0.get("start_lens", b0.get("lens", 42.0))), float(b0.get("lens", 42.0)), e)
            fstop = lerp(float(b0.get("start_fstop", 2.0)), float(b0.get("fstop", 2.2)), e)
        else:
            # Find which beat interval we are in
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
                    # EXPLOSIVE SNAP-TRANSIT FROM END OF BEAT `b` -> ARRIVAL OF BEAT `bn`!
                    p_from, t_from, l_from, f_from = eval_beat_hold(b, t_tr_start, t_tr_start)
                    u = clamp01((t - t_tr_start) / max(0.05, t_tr_end - t_tr_start))
                    fn = CURVES.get(bn.get("curve", "snap_whip"), ease_snap_whip)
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


# Backwards-compatible alias
def bake_camera_shots(cam_obj, target_obj, shots, fps=30, total_frames=240, impact_times=None, shake_amp=0.14):
    """Legacy shot wrapper; prefer `bake_cinema_beats()` for true AE Snap-and-Tail Whip physics!"""
    beats = []
    for idx, s in enumerate(shots):
        b = {
            "t_arrive": s["t0"] + min(0.55, (s["t1"] - s["t0"]) * 0.35) if idx > 0 else s["t0"] + min(0.75, (s["t1"] - s["t0"]) * 0.45),
            "transit_dur": min(0.52, max(0.32, (s["t1"] - s["t0"]) * 0.28)),
            "pos": s["pos1"], "tgt": s["tgt1"],
            "drift_pos": tuple((Vector(s["pos1"]) - Vector(s["pos0"])) * 0.08),
            "arc": s.get("arc", (0, 0, 0)),
            "lens": s.get("lens1", 42.0), "fstop": s.get("fstop1", 2.2),
            "curve": s.get("curve", "snap_whip"),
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
