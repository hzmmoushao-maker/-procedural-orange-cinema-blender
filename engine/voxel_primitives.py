"""Composable Micro-Voxel Architectural & Prop Primitives (Pure LEGO Bricks — ZERO Pre-Baked Scenes!).

ANTI-TEMPLATE RULE:
This module deliberately provides ONLY small, topic-agnostic micro-voxel building blocks
so every new script invents its own 100% original world, spatial layout, props, and visual
metaphors from scratch. Never copy-paste a previous film's city, room, or stage layout!

Primitives provided:
  - Architecture: vox_striped_wall, vox_cutaway_edge, vox_window, vox_staircase, vox_arch,
                  vox_pillar_row, vox_pedestal, vox_skyscraper, vox_pendant_lamp
  - Props & Nature: vox_desk, vox_bookshelf, vox_open_book, vox_console, vox_pipe_run,
                    vox_tree, vox_crate, vox_stepped_ramp, vox_ring_3d
"""

import math
import random

from voxel_engine import VoxelGrid, lerp


# ---------------------------------------------------------------------------
# Architectural Micro-Voxel Primitives
# ---------------------------------------------------------------------------
def vox_striped_wall(grid: VoxelGrid, axis: str, fixed_coord: int,
                     u0: int, u1: int, z0: int, z1: int,
                     col_a="#ECE5D7", col_b="#DFD7C6",
                     baseboard_hex="#7A5230", trim_z=None, trim_hex="#A47448",
                     cutout_boxes=None):
    """Build a vertical-ribbed micro-voxel wall along 'x' (fixed y) or 'y' (fixed x)
    with optional window/door cutouts (`[(u_min, u_max, z_min, z_max), ...]`)."""
    cutout_boxes = cutout_boxes or []
    trim_z = trim_z or []
    for u in range(min(u0, u1), max(u0, u1) + 1):
        stripe = col_a if (u % 2 == 0) else col_b
        for z in range(min(z0, z1), max(z0, z1) + 1):
            if any(cu0 <= u <= cu1 and cz0 <= z <= cz1 for (cu0, cu1, cz0, cz1) in cutout_boxes):
                continue
            if z in (z0, z0 + 1) and baseboard_hex:
                c = baseboard_hex
            elif z in trim_z and trim_hex:
                c = trim_hex
            else:
                c = stripe
            if axis == "x":
                grid.set(u, fixed_coord, z, c, "matte", jitter=0.014)
            else:
                grid.set(fixed_coord, u, z, c, "matte", jitter=0.014)


def vox_cutaway_edge(grid: VoxelGrid, x_pos: int, y0: int, y1: int, z_base: int,
                     z_max: int, slope: float = 0.9, wall_a="#EFEAE0", wall_b="#E4DDD0",
                     trim_z=None, trim_hex="#A47448", cap_hex="#F6F2EA"):
    """Build a stepped architectural dollhouse foreground cutaway wall edge."""
    for y in range(min(y0, y1), max(y0, y1) + 1):
        top_z = min(z_max, int(z_base + (y - min(y0, y1)) * slope))
        for z in range(1, top_z):
            c = trim_hex if (trim_z and z in trim_z) else (wall_a if y % 2 == 0 else wall_b)
            grid.set(x_pos, y, z, c, "matte", jitter=0.012)
            grid.set(x_pos + 1, y, z, wall_b, "matte", jitter=0.012)
        if top_z < z_max:
            grid.set(x_pos, y, top_z, cap_hex, "matte", jitter=0.008)
            grid.set(x_pos + 1, y, top_z, cap_hex, "matte", jitter=0.008)


def vox_window(grid: VoxelGrid, x0: int, x1: int, y_wall: int, z0: int, z1: int,
               frame_hex="#7A5230", mullion_hex="#8B5E38", glass_hex="#C4EAFF"):
    """Build a deep recessed sunlit/moonlit micro-voxel window with cross mullions."""
    grid.open_frame(x0, x1, y_wall - 1, z0, z1, frame_hex=frame_hex, depth=2)
    mx = (x0 + x1) // 2
    mz = (z0 + z1) // 2
    grid.box(mx, y_wall, z0 + 1, mx, y_wall + 1, z1 - 1, mullion_hex, "matte")
    grid.box(x0 + 1, y_wall, mz, x1 - 1, y_wall + 1, mz, mullion_hex, "matte")
    grid.box(x0 + 1, y_wall + 2, z0 + 1, x1 - 1, y_wall + 2, z1 - 1, glass_hex, "emit_soft", jitter=0.01)


def vox_staircase(grid: VoxelGrid, x0: int, y0: int, z0: int, steps: int, width: int = 4,
                  direction: str = "+x", step_hex="#9E6B3E", rail_hex="#6D4524"):
    """Build a crisp micro-voxel staircase climbing along +x, -x, +y, or -y."""
    for s in range(steps):
        if direction == "+x":
            grid.box(x0 + s, y0, z0, x0 + s, y0 + width - 1, z0 + s, step_hex, "matte", jitter=0.02)
            grid.set(x0 + s, y0, z0 + s + 2, rail_hex, "matte")
            grid.set(x0 + s, y0 + width - 1, z0 + s + 2, rail_hex, "matte")
        elif direction == "-x":
            grid.box(x0 - s, y0, z0, x0 - s, y0 + width - 1, z0 + s, step_hex, "matte", jitter=0.02)
        elif direction == "+y":
            grid.box(x0, y0 + s, z0, x0 + width - 1, y0 + s, z0 + s, step_hex, "matte", jitter=0.02)
        else:
            grid.box(x0, y0 - s, z0, x0 + width - 1, y0 - s, z0 + s, step_hex, "matte", jitter=0.02)


def vox_arch(grid: VoxelGrid, cx: int, y0: int, y1: int, z_base: int, radius: int,
             thickness: int = 2, color_hex="#3E4A70", mat="matte"):
    """Build a semicircular micro-voxel bridge/portal arch facing -Y."""
    for dx in range(-radius - thickness, radius + thickness + 1):
        for dz in range(0, radius + thickness + 1):
            dist = math.hypot(dx, dz)
            if radius <= dist <= radius + thickness:
                grid.box(cx + dx, y0, z_base + dz, cx + dx, y1, z_base + dz, color_hex, mat, jitter=0.02)


def vox_pedestal(grid: VoxelGrid, cx: int, cy: int, z_base: int, hw: int, hd: int, tiers: int = 2,
                 body_hex="#313C5E", rim_hex="#F25114", rim_emit=True):
    """Build a stepped architectural showcase pedestal with optional glowing trim."""
    for t in range(tiers):
        w = max(1, hw - t)
        d = max(1, hd - t)
        grid.box(cx - w, cy - d, z_base + t, cx + w, cy + d, z_base + t, body_hex, "matte", jitter=0.025)
    if rim_hex:
        top_z = z_base + tiers - 1
        w = max(1, hw - tiers + 1)
        d = max(1, hd - tiers + 1)
        m = "emit_soft" if rim_emit else "matte"
        for x in range(cx - w, cx + w + 1):
            grid.set(x, cy - d, top_z, rim_hex, m, jitter=0.01)


def vox_skyscraper(grid: VoxelGrid, x0: int, y0: int, z0: int, w: int, d: int, h: int,
                   body_hex="#182036", accent_hex="#F25114",
                   win_pal=("#E5D5B8", "#C8D0DC", "#E0B97A"), win_density: float = 0.40,
                   setback: bool = True, seed: int = 1):
    """Build one detailed micro-voxel skyscraper with stepped roof setback & glowing windows."""
    rng = random.Random(seed)
    grid.box(x0, y0, z0, x0 + w, y0 + d, z0 + h, body_hex, "matte", jitter=0.022)
    if setback and h >= 18 and w >= 5 and d >= 5:
        grid.box(x0 + 1, y0 + 1, z0 + h + 1, x0 + w - 1, y0 + d - 1, z0 + h + 4, "#242F4E", "matte")
        grid.set(x0 + w // 2, y0 + d // 2, z0 + h + 5, accent_hex, "emit_hot")
    for wz in range(z0 + 3, z0 + h - 1, 3):
        for wx in range(x0 + 1, x0 + w, 2):
            if rng.random() < win_density:
                grid.set(wx, y0, wz, rng.choice(win_pal), "emit_soft", jitter=0.015)
        for wy in range(y0 + 1, y0 + d, 2):
            if rng.random() < win_density * 0.75:
                wc = rng.choice(win_pal)
                grid.set(x0, wy, wz, wc, "emit_soft", jitter=0.015)
                grid.set(x0 + w, wy, wz, wc, "emit_soft", jitter=0.015)


def vox_pendant_lamp(grid: VoxelGrid, cx: int, cy: int, z_bulb: int, z_ceil: int,
                     shade_hex="#262C3E", bulb_hex="#FFE59E"):
    """Build a hanging studio pendant lamp with glowing warm bulb."""
    grid.box(cx, cy, z_bulb + 2, cx, cy, z_ceil, shade_hex, "matte")
    grid.box(cx - 2, cy - 2, z_bulb + 1, cx + 2, cy + 2, z_bulb + 2, shade_hex, "matte")
    grid.box(cx - 1, cy - 1, z_bulb, cx + 1, cy + 1, z_bulb, bulb_hex, "emit_hot")


# ---------------------------------------------------------------------------
# Composable Props, Furniture, Nature & Mechanical Primitives
# ---------------------------------------------------------------------------
def vox_desk(grid: VoxelGrid, cx: int, cy: int, z_floor: int, hw: int = 5, hd: int = 3,
             height: int = 5, wood_hex="#9A673B", leg_hex="#6B4323", knob_hex="#B89B6A"):
    """Build a carved oak micro-voxel desk with legs, drawer body, and brass knob."""
    for lx in (cx - hw + 1, cx + hw - 1):
        for ly in (cy - hd + 1, cy + hd - 1):
            grid.box(lx, ly, z_floor, lx, ly, z_floor + height - 2, leg_hex, "matte")
    grid.box(cx - hw, cy - hd, z_floor + height - 1, cx + hw, cy + hd, z_floor + height - 1, wood_hex, "matte", jitter=0.024)
    grid.box(cx - hw + 2, cy - hd + 1, z_floor + height - 3, cx + hw - 2, cy + hd - 1, z_floor + height - 2, "#7B4F2B", "matte")
    if knob_hex:
        grid.set(cx, cy - hd, z_floor + height - 3, knob_hex, "metal")


def vox_open_book(grid: VoxelGrid, cx: int, cy: int, z_surface: int,
                  page_hex="#F4F0E8", spine_hex="#B03028", ribbon_hex="#F25114"):
    """Build a sculpted open 3D micro-voxel book with curved stepped pages & ribbon bookmark."""
    grid.box(cx - 4, cy - 2, z_surface, cx - 1, cy + 2, z_surface, page_hex, "matte", jitter=0.01)
    grid.box(cx + 1, cy - 2, z_surface, cx + 4, cy + 2, z_surface, page_hex, "matte", jitter=0.01)
    grid.box(cx - 3, cy - 2, z_surface + 1, cx - 1, cy + 2, z_surface + 1, "#FAF7F0", "matte", jitter=0.01)
    grid.box(cx + 1, cy - 2, z_surface + 1, cx + 3, cy + 2, z_surface + 1, "#FAF7F0", "matte", jitter=0.01)
    grid.box(cx, cy - 2, z_surface, cx, cy + 2, z_surface, spine_hex, "matte")
    if ribbon_hex:
        grid.set(cx, cy - 3, z_surface, ribbon_hex, "emit_soft")


def vox_bookshelf(grid: VoxelGrid, x0: int, y0: int, y1: int, z0: int, shelves: int = 4,
                  depth: int = 4, wood_hex="#6E4624", plank_hex="#9E6B3E",
                  book_pal=("#6F655A", "#4A5262", "#8E7E6C", "#5E6973", "#D8CFC0"), seed: int = 11):
    """Build a micro-voxel bookcase filled with multi-height muted neutral voxel volumes."""
    rng = random.Random(seed)
    top_z = z0 + shelves * 5
    grid.box(x0, y0, z0, x0 + depth, y1, top_z, wood_hex, "matte", jitter=0.02)
    for s in range(shelves):
        sz = z0 + 1 + s * 5
        grid.box(x0, y0, sz, x0 + depth + 1, y1, sz, plank_hex, "matte")
        for by in range(y0 + 1, y1 - 1, 2):
            bh = rng.choice([2, 3, 3, 4])
            grid.box(x0 + 1, by, sz + 1, x0 + depth, by + 1, sz + bh, rng.choice(book_pal), "matte", jitter=0.024)


def vox_console(grid: VoxelGrid, cx: int, y_front: int, z_floor: int = 1,
                body_hex="#464F66", top_hex="#CFD5E0", panel_hex="#9DB4C0", accent_hex="#F25114"):
    """Build a single sculpted micro-voxel operator console with glowing front display & keyboard."""
    grid.box(cx - 4, y_front, z_floor, cx + 4, y_front + 6, z_floor + 5, body_hex, "matte", jitter=0.022)
    grid.box(cx - 4, y_front, z_floor + 6, cx + 4, y_front + 6, z_floor + 6, top_hex, "matte", jitter=0.018)
    grid.box(cx - 2, y_front, z_floor + 2, cx + 2, y_front, z_floor + 3, panel_hex, "emit_soft", jitter=0.01)
    grid.box(cx - 3, y_front + 2, z_floor + 7, cx + 1, y_front + 4, z_floor + 7, "#1E2230", "matte")
    grid.box(cx - 2, y_front + 3, z_floor + 7, cx, y_front + 3, z_floor + 7, accent_hex, "emit_hot")


def vox_stepped_ramp(grid: VoxelGrid, x0: int, length: int, y_center: int, z_top: int,
                     slope: float = 0.55, half_width: int = 2,
                     rail_hex="#5A6682", rung_a="#B6C0D4", rung_b="#8C97B0"):
    """Build a stepped steel-and-silver micro-voxel inclined conveyor / slide."""
    for step in range(length):
        cx = x0 + step
        cz = int(round(z_top - step * slope))
        for ry in (y_center - half_width - 1, y_center + half_width + 1):
            grid.set(cx, ry, cz, rail_hex, "metal", jitter=0.02)
            grid.set(cx, ry, cz + 1, "#707E9E", "metal", jitter=0.02)
        grid.box(cx, y_center - half_width, cz, cx, y_center + half_width, cz,
                 rung_a if step % 2 == 0 else rung_b, "metal", jitter=0.018)
        if step > 0 and (step % 8 == 0 or step == length - 1) and cz > 1:
            grid.box(cx, y_center - half_width - 1, 1, cx, y_center - half_width - 1, cz - 1, "#454D63", "matte")
            grid.box(cx, y_center + half_width + 1, 1, cx, y_center + half_width + 1, cz - 1, "#454D63", "matte")


def vox_pipe_run(grid: VoxelGrid, p0, p1, color_hex="#687898", mat="metal", glow_every: int = 0, glow_hex="#F25114"):
    """Build an industrial micro-voxel pipe or conduit connecting two 3D integer coordinates."""
    steps = max(abs(p1[0] - p0[0]), abs(p1[1] - p0[1]), abs(p1[2] - p0[2]), 1)
    for s in range(steps + 1):
        u = s / float(steps)
        x = int(round(lerp(p0[0], p1[0], u)))
        y = int(round(lerp(p0[1], p1[1], u)))
        z = int(round(lerp(p0[2], p1[2], u)))
        if glow_every > 0 and s % glow_every == 0:
            grid.set(x, y, z, glow_hex, "emit_hot", jitter=0.01)
        else:
            grid.set(x, y, z, color_hex, mat, jitter=0.02)


def vox_tree(grid: VoxelGrid, cx: int, cy: int, z_ground: int, trunk_h: int = 5,
             trunk_hex="#7A5230", leaf_pal=("#3E9A54", "#4CB565", "#2F7D43"), seed: int = 3):
    """Build a cute stylized micro-voxel tree for outdoor parks, campuses, or nature explainers."""
    rng = random.Random(seed)
    grid.box(cx, cy, z_ground, cx + 1, cy + 1, z_ground + trunk_h, trunk_hex, "matte", jitter=0.025)
    cz = z_ground + trunk_h + 2
    for dx in range(-3, 5):
        for dy in range(-3, 5):
            for dz in range(-2, 4):
                if (dx - 0.5) ** 2 + (dy - 0.5) ** 2 + (dz * 1.15) ** 2 <= 10.5:
                    grid.set(cx + dx, cy + dy, cz + dz, rng.choice(leaf_pal), "matte", jitter=0.03)


def vox_ring_3d(mats: dict, vs: float, radius_vox: int = 8, color_hex="#F25114",
                hi_hex="#FF9A44", location=(0, 0, 0), name="VoxelShockRing"):
    """Compile a standalone glowing 3D micro-voxel shockwave / portal ring object."""
    g = VoxelGrid(voxel_size=vs, seed=404)
    for deg in range(0, 360, 6):
        rad = math.radians(deg)
        rx = int(round(math.cos(rad) * radius_vox))
        ry = int(round(math.sin(rad) * radius_vox))
        g.set(rx, ry, 0, color_hex, "emit_hot", jitter=0.01)
        g.set(rx, ry, 1, hi_hex, "emit_hot", jitter=0.01)
    return g.compile_object(name, mats, location=location)
