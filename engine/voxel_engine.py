"""Blender 4.5+ True Micro-Voxel Engine + Dual-Tier Renderer (480p Fast Draft -> 1080p Blender Master).

Core architecture:
  1. Single-Source Dual-Tier Pipeline (--tier draft | master | ultra):
     - 'draft'  (DEFAULT): 854x480 @ 15fps (frame_step=2), 4-sample flat/AO pixel-3D preview
                           (~0.12-0.19s/frame -> 60s rough cut in ~2 minutes!).
     - 'master' (FINAL):   1920x1080 @ 30fps (frame_step=1), EEVEE Next Raytracing GI + GTAO +
                           Compositor Optical BLOOM + Tilt-Shift DOF + Real Shutter Motion Blur
                           (16 samples x 2 motion steps — ZERO code rewrite from approved draft!).
     - 'ultra'  (HERO):    Same as 'master' at 24 samples x 4 motion steps.
  2. True Integer Micro-Voxel Grid (`VoxelGrid`):
     - Exposed-face culling + baked per-vertex MagicaVoxel corner crevice AO (`AO` attribute)
     - Subtle per-voxel organic color variation (zero flat smooth slabs)
     - 4 shared PBR/Emissive material slots (matte, metal, emit_soft, emit_hot)
  3. Non-Linear AE Speed-Graph Cinema Camera Engine:
     - expo_long_tail, slow_fast_slow, long_tail_wave, rush_accel + curved orbital arc bulges
"""

import math
import os
import random
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

# ---------------------------------------------------------------------------
# Dual-Tier Render Presets (Same Scene Source -> Fast 480p Draft OR 1080p Master!)
# ---------------------------------------------------------------------------
ASPECT_RESOLUTIONS = {
    "draft": {
        "16:9": (854, 480),
        "3:4":  (360, 480),
        "9:16": (270, 480),
        "1:1":  (480, 480),
    },
    "master": {
        "16:9": (1920, 1080),
        "3:4":  (1080, 1440),
        "9:16": (1080, 1920),
        "1:1":  (1080, 1080),
    },
    "ultra": {
        "16:9": (1920, 1080),
        "3:4":  (1080, 1440),
        "9:16": (1080, 1920),
        "1:1":  (1080, 1080),
    },
}

TIER_CONFIGS = {
    "draft": {
        "frame_step": 2,          # 15fps preview (2x fewer frames, exact wall-clock sync!)
        "samples": 4,
        "raytracing": False,
        "gtao": False,
        "shadows": True,
        "shadow_rays": 1,
        "shadow_steps": 4,
        "motion_blur": False,
        "mb_steps": 1,
        "dof": False,
        "bloom": False,
        "crf": "MEDIUM",
        "preset": "REALTIME",
    },
    "master": {
        "frame_step": 1,          # True 30fps cinema master!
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
# AE Speed-Graph Easing Curves
# ---------------------------------------------------------------------------
def clamp01(x: float) -> float:
    return 0.0 if x <= 0.0 else (1.0 if x >= 1.0 else x)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def vlerp(a, b, t: float) -> Vector:
    return Vector(a).lerp(Vector(b), t)


def ease_expo_long_tail(u: float, power: float = 3.2) -> float:
    u = clamp01(u)
    return 1.0 - (1.0 - u) ** power


def ease_slow_fast_slow(u: float, steep: float = 3.2) -> float:
    u = clamp01(u)
    if u < 0.5:
        return 0.5 * ((2.0 * u) ** steep)
    return 1.0 - 0.5 * ((2.0 * (1.0 - u)) ** steep)


def ease_long_tail_wave(u: float, overshoot: float = 0.06, freq: float = 1.6, decay: float = 5.5) -> float:
    u = clamp01(u)
    base = 1.0 - math.exp(-decay * u)
    ring = overshoot * math.exp(-decay * u) * math.sin(u * math.pi * 2.0 * freq)
    return clamp01(base + ring) if u >= 0.995 else (base + ring)


def ease_rush_accel(u: float, power: float = 2.6) -> float:
    return clamp01(u) ** power


CURVES = {
    "expo_long_tail": ease_expo_long_tail,
    "slow_fast_slow": ease_slow_fast_slow,
    "long_tail_wave": ease_long_tail_wave,
    "rush_accel": ease_rush_accel,
}


# ---------------------------------------------------------------------------
# Color Utilities (sRGB Hex -> Linear RGB)
# ---------------------------------------------------------------------------
def srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_lin(hex_str: str, jitter: float = 0.0, rng: random.Random = None):
    h = hex_str.lstrip("#")
    r = int(h[0:2], 16) / 255.0
    g = int(h[2:4], 16) / 255.0
    b = int(h[4:6], 16) / 255.0
    if jitter > 0.0 and rng is not None:
        dv = rng.uniform(-jitter, jitter)
        r = clamp01(r + dv)
        g = clamp01(g + dv * 0.95)
        b = clamp01(b + dv * 0.90)
    return (srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b), 1.0)


# ---------------------------------------------------------------------------
# Shared Voxel PBR & Emissive Materials (Baked Vertex Color x Voxel AO)
# ---------------------------------------------------------------------------
def build_voxel_materials():
    """Create 4 vertex-color + baked-AO materials shared across all VoxelGrid meshes."""
    mats = {}

    def make_mat(name, roughness=0.72, metallic=0.04, emission_strength=0.0, spec=0.32):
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
        mix_ao.inputs["Factor"].default_value = 0.88 if emission_strength == 0.0 else 0.18
        nt.links.new(attr_col.outputs["Color"], mix_ao.inputs["A"])
        nt.links.new(attr_ao.outputs["Color"], mix_ao.inputs["B"])

        nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
        if emission_strength > 0.0:
            nt.links.new(attr_col.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emission_strength
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return mat

    mats["matte"] = make_mat("VoxMatte", roughness=0.74, metallic=0.03, emission_strength=0.0, spec=0.30)
    mats["metal"] = make_mat("VoxMetal", roughness=0.28, metallic=0.86, emission_strength=0.0, spec=0.65)
    mats["emit_soft"] = make_mat("VoxEmitSoft", roughness=0.40, metallic=0.0, emission_strength=2.6, spec=0.20)
    mats["emit_hot"] = make_mat("VoxEmitHot", roughness=0.35, metallic=0.0, emission_strength=5.2, spec=0.20)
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
AO_CURVE = (1.0, 0.74, 0.52, 0.34)
MAT_INDEX = {"matte": 0, "metal": 1, "emit_soft": 2, "emit_hot": 3}


class VoxelGrid:
    """Integer 3D micro-voxel canvas compiling exposed quads with MagicaVoxel corner AO."""

    def __init__(self, voxel_size: float = 0.22, seed: int = 42):
        self.vs = voxel_size
        self.voxels = {}
        self.rng = random.Random(seed)

    def set(self, x: int, y: int, z: int, color_hex: str, mat: str = "matte", jitter: float = 0.028):
        self.voxels[(int(x), int(y), int(z))] = (hex_to_lin(color_hex, jitter, self.rng), MAT_INDEX[mat])

    def clear(self, x: int, y: int, z: int):
        self.voxels.pop((int(x), int(y), int(z)), None)

    def box(self, x0, y0, z0, x1, y1, z1, color_hex, mat="matte", jitter=0.028, hollow=False):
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
        """Build 4 outer border rails + solid recessed backing (NEVER occludes front texture!)."""
        ix0, ix1 = min(int(x0), int(x1)), max(int(x0), int(x1))
        iz0, iz1 = min(int(z0), int(z1)), max(int(z0), int(z1))
        yf, yb = int(y_front), int(y_front) + int(depth)
        self.box(ix0, yf, iz0, ix1, yb, iz0, frame_hex, "matte")
        self.box(ix0, yf, iz1, ix1, yb, iz1, frame_hex, "matte")
        self.box(ix0, yf, iz0, ix0, yb, iz1, frame_hex, "matte")
        self.box(ix1, yf, iz0, ix1, yb, iz1, frame_hex, "matte")
        if back_hex:
            self.box(ix0 + 1, yb, iz0 + 1, ix1 - 1, yb, iz1 - 1, back_hex, "matte")

    def checker_floor(self, x0, y0, x1, y1, z, pal, mat="matte", tile=2, jitter=0.022):
        for x in range(int(x0), int(x1) + 1):
            for y in range(int(y0), int(y1) + 1):
                idx = ((x // tile) + (y // tile)) % len(pal)
                self.set(x, y, z, pal[idx], mat, jitter)

    def speckled_floor(self, x0, y0, x1, y1, z, pal, grout_hex="#D6C8B0", tile=6, jitter=0.018):
        """Organic warm sandy pixel-tile floor (matches high-craft diorama interiors)."""
        for x in range(int(x0), int(x1) + 1):
            for y in range(int(y0), int(y1) + 1):
                c = grout_hex if (tile > 0 and (x % tile == 0 or y % tile == 0)) else pal[self.rng.randrange(len(pal))]
                self.set(x, y, z, c, "matte", jitter)

    def catenary(self, x0, y0, z0, x1, y1, z1, color_hex="#FFD54F", sag=4.0, mat="emit_hot"):
        """Suspended glowing voxel power cable drooping naturally between two towers."""
        steps = max(abs(x1 - x0), abs(y1 - y0)) * 2
        for s in range(steps + 1):
            u = s / float(max(1, steps))
            px = int(round(lerp(x0, x1, u)))
            py = int(round(lerp(y0, y1, u)))
            pz = int(round(lerp(z0, z1, u) - math.sin(u * math.pi) * sag))
            self.set(px, py, pz, color_hex, mat, jitter=0.01)

    def coin_pile(self, cx, cy, z_base, radius=5.0, peak_height=6, count=100, pal=("#FFD23F", "#FFB01F")):
        """Sculpted gleaming metallic/glowing voxel gold coin mound."""
        for _ in range(count):
            ang = self.rng.uniform(0, math.pi * 2)
            rad = self.rng.uniform(0.0, radius)
            vx = int(round(cx + math.cos(ang) * rad))
            vy = int(round(cy + math.sin(ang) * (rad * 0.55)))
            h = max(0, int(round(peak_height * (1.0 - rad / max(1.0, radius)))))
            for vz in range(int(z_base), int(z_base) + h + 1):
                m = "emit_soft" if self.rng.random() > 0.72 else "metal"
                self.set(vx, vy, vz, self.rng.choice(pal), m, jitter=0.035)

    def compile_object(self, name: str, mats: dict, location=(0, 0, 0)):
        mesh = bpy.data.meshes.new(name)
        bm = bmesh.new()
        col_layer = bm.loops.layers.color.new("Col")
        ao_layer = bm.loops.layers.color.new("AO")

        vs = self.vs
        vox = self.voxels
        occ = set(vox.keys())

        face_shade = {
            (0, 0, 1): 1.04,
            (0, 0, -1): 0.72,
            (1, 0, 0): 0.94,
            (-1, 0, 0): 0.88,
            (0, -1, 0): 0.97,
            (0, 1, 0): 0.84,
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
        for k in ("matte", "metal", "emit_soft", "emit_hot"):
            mesh.materials.append(mats[k])

        obj = bpy.data.objects.new(name, mesh)
        obj.location = location
        bpy.context.collection.objects.link(obj)
        return obj


# ---------------------------------------------------------------------------
# Sculpted 3D Voxel Bitmap Font (A-Z, 0-9, $, +, %, Checkmark V, Cross X)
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
    "V": ["00001", "00001", "00010", "10010", "10100", "01100", "01000"],  # Checkmark!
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
                        color_hex: str, depth: int = 2, mat: str = "emit_hot",
                        border_hex: str = None, scale: int = 1):
    """Stamp genuine 3D sculpted voxel letters facing -Y (toward camera)."""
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
# Crisp Nearest-Filtered Pixel Sprite & Display Plane (Vertical XZ, Z=0 Bottom)
# ---------------------------------------------------------------------------
def make_pixel_sprite_plane(name: str, img_path, width: float, height: float,
                            location=(0, 0, 0), rotation_euler=(0.0, 0.0, 0.0),
                            emit: float = 0.08):
    """Create a razor-sharp Nearest-filtered pixel-art character or sign plane standing upright."""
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
        bsdf.inputs["Specular IOR Level"].default_value = 0.08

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
    """Place a keyed 2D IP character PNG directly INSIDE the 3D Blender micro-voxel world
    with real 3D lighting, shadows, Tilt-Shift DOF, and optional smooth Z-axis camera tracking
    so orbital camera moves never turn the 2D IP paper-thin!"""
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
    tex.interpolation = "Linear"  # Smooth crisp HD line-art IP inside 3D voxel world!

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
    """Subtle rhythmic 128 BPM vertical groove for an IP actor standing inside a 3D diorama."""
    bx, by, bz = base_loc
    for f in range(f_start, f_end + 1):
        t = (f - 1) / float(fps)
        hop = abs(math.sin(t * (bpm / 60.0) * math.pi + phase)) * hop_amp
        obj.location = (bx, by, bz + hop)
        obj.keyframe_insert("location", frame=f)


# ---------------------------------------------------------------------------
# Lighting & Reflective Surface Helpers
# ---------------------------------------------------------------------------
def add_sun_light(name, energy, color_hex="#FFF5E0", rotation_deg=(46, 20, -35), angle_deg=9.0):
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


def add_reflective_water(name="HarborWater", size=120.0, location=(0, 8.0, 0.02),
                         color_hex="#0B142B", roughness=0.14, metallic=0.35):
    bpy.ops.mesh.primitive_plane_add(size=size, location=location)
    water = bpy.context.active_object
    water.name = name
    wmat = bpy.data.materials.new(f"{name}Mat")
    wmat.use_nodes = True
    bsdf = wmat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = hex_to_lin(color_hex)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.85
    water.data.materials.append(wmat)
    return water


# ---------------------------------------------------------------------------
# Dual-Tier EEVEE Next Scene Configuration (--tier draft | master | ultra)
# ---------------------------------------------------------------------------
def setup_eevee_tier(tier: str = "draft", aspect: str = "16:9", fps: int = 30,
                     bg_hex: str = "#090E1D", bg_strength: float = 0.42,
                     bloom_threshold: float = 0.82, bloom_strength: float = 0.36,
                     bloom_size: float = 0.72):
    """Initialize a fresh Blender scene configured cleanly for either:
       - 'draft'  (default 480p @ 15fps ordinary pixel-3D rapid preview)
       - 'master' (1080p @ 30fps full EEVEE Next raytracing + Bloom + DOF + Motion Blur)
       - 'ultra'  (1080p @ 30fps 24-sample x 4-step hero showreel render)
    """
    if tier not in TIER_CONFIGS:
        raise ValueError(f"Unknown tier '{tier}'. Choose from: {list(TIER_CONFIGS.keys())}")
    cfg = TIER_CONFIGS[tier]
    res_w, res_h = ASPECT_RESOLUTIONS[tier].get(aspect, ASPECT_RESOLUTIONS[tier]["16:9"])

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = res_w
    scene.render.resolution_y = res_h
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.frame_step = cfg["frame_step"]
    scene.render.image_settings.file_format = "PNG"

    # Store tier metadata on scene for downstream camera & render helpers
    scene["render_tier"] = tier
    scene["base_fps"] = fps

    ee = scene.eevee
    ee.taa_render_samples = cfg["samples"]
    ee.use_raytracing = cfg["raytracing"]
    ee.use_gtao = cfg["gtao"]
    ee.gtao_distance = 1.2
    ee.gtao_quality = 0.5
    ee.use_shadows = cfg["shadows"]
    ee.shadow_ray_count = cfg["shadow_rays"]
    ee.shadow_step_count = cfg["shadow_steps"]

    scene.render.use_motion_blur = cfg["motion_blur"]
    scene.render.motion_blur_shutter = 0.50
    ee.motion_blur_steps = cfg["mb_steps"]

    try:
        scene.view_settings.view_transform = "Standard"
        scene.view_settings.look = "None"
    except Exception:
        pass
    scene.view_settings.exposure = 0.05

    world = bpy.data.worlds.new("DioramaWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        r, g, b, _ = hex_to_lin(bg_hex)
        bg.inputs["Color"].default_value = (r, g, b, 1.0)
        bg.inputs["Strength"].default_value = bg_strength

    # Optical BLOOM Glare enabled cleanly in master/ultra, bypassed in 480p fast draft!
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
# Cinema Camera Track Engine (Curved Arcs + Tilt-Shift DOF + Impact Shake)
# ---------------------------------------------------------------------------
def create_cinema_camera(name="CinemaCam", dof_fstop=2.2, tier=None):
    scene = bpy.context.scene
    eff_tier = tier or scene.get("render_tier", "draft")
    use_dof = TIER_CONFIGS.get(eff_tier, TIER_CONFIGS["draft"])["dof"]

    cam_data = bpy.data.cameras.new(name)
    cam_data.clip_start = 0.1
    cam_data.clip_end = 300.0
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


def bake_camera_shots(cam_obj, target_obj, shots, fps=30, total_frames=240,
                      impact_times=None, shake_amp=0.14):
    """Evaluate C1-continuous AE Speed-Graph camera shots onto per-frame keyframes."""
    impact_times = impact_times or []
    cam_data = cam_obj.data

    for f in range(1, total_frames + 1):
        t = (f - 1) / float(fps)
        sh = shots[-1]
        for s in shots:
            if s["t0"] <= t <= s["t1"] + 1e-6:
                sh = s
                break
        dur = max(1e-4, sh["t1"] - sh["t0"])
        u = clamp01((t - sh["t0"]) / dur)
        fn = CURVES.get(sh.get("curve", "slow_fast_slow"), ease_slow_fast_slow)
        e = fn(u, power=sh["power"]) if "power" in sh else fn(u)

        pos = vlerp(sh["pos0"], sh["pos1"], e)
        if "arc" in sh:
            pos = pos + Vector(sh["arc"]) * math.sin(e * math.pi)

        tgt = vlerp(sh["tgt0"], sh["tgt1"], e)
        if "tgt_arc" in sh:
            tgt = tgt + Vector(sh["tgt_arc"]) * math.sin(e * math.pi)

        lens = lerp(sh.get("lens0", 42.0), sh.get("lens1", 42.0), e)
        fstop = lerp(sh.get("fstop0", 2.2), sh.get("fstop1", 2.2), e)

        for it in impact_times:
            dt = t - it
            if 0.0 <= dt < 0.28:
                dec = math.exp(-dt * 15.0) * shake_amp
                pos += Vector((math.sin(dt * 85.0) * dec, 0.0, math.cos(dt * 110.0) * dec * 0.8))

        cam_obj.location = pos
        target_obj.location = tgt
        cam_data.lens = lens
        cam_data.dof.aperture_fstop = fstop

        cam_obj.keyframe_insert(data_path="location", frame=f)
        target_obj.keyframe_insert(data_path="location", frame=f)
        cam_data.keyframe_insert(data_path="lens", frame=f)
        cam_data.dof.keyframe_insert(data_path="aperture_fstop", frame=f)


def render_scene_output(scene, out_dir, stem: str, mode: str = "video", frames=None):
    """Unified output renderer supporting stills (look-dev check) and dual-tier video."""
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

    # Video output: note that when frame_step=2 (draft 480p), we set output fps = base_fps // 2
    # so the MP4 playback duration matches exact real time 1:1 with VO & BGM!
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
