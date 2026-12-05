"""Reusable Micro-Voxel Architectural World Kits for Blender 4.5+.

Topic-agnostic, plug-and-play diorama building blocks:
  1. build_harbor_night_metropolis()   — Reflective harbor island, LED boardwalk, glowing golden catenary
                                         cables, stepped night skyscrapers, West Plaza, Center Landmark, East Citadel
  2. build_isometric_cutaway_studio()  — 45° architectural dollhouse cutaway: striped walls, foreground cutaway edge,
                                         speckled tile floor, sunlit window, mezzanine loft, bookshelf, open 3D book,
                                         open-front chalkboard & wall display frames, pendant lamps
  3. build_stepped_conveyor_chute()    — Iconic stepped steel-and-silver micro-voxel roller conveyor chute
  4. build_workstation_row()           — Detailed micro-voxel operator consoles with glowing recessed panels & keyboards
  5. build_erupting_monolith_modules() — Architectural stepped micro-voxel skyscraper modules ready to erupt skyward
"""

import math
import random

from voxel_engine import VoxelGrid, add_reflective_water, stamp_3d_voxel_text


def build_harbor_night_metropolis(
    city: VoxelGrid,
    seed: int = 101,
    accent_hex: str = "#F25114",
    gold_hex: str = "#FFD54F",
    cyan_hex: str = "#8FE8FF",
    crown_text: str = "$1M",
    east_text: str = "AI",
    include_water: bool = True,
):
    """Build a complete micro-voxel night harbor metropolis island with West/Center/East landmarks."""
    rng = random.Random(seed)
    if include_water:
        add_reflective_water()

    # Main harbor island promenade slab + glowing cyan boardwalk trim
    city.checker_floor(-42, -6, 42, 22, 0, ["#1A2238", "#202A45"], tile=3, jitter=0.02)
    city.checker_floor(-40, -4, 40, 20, 1, ["#242E4A", "#2A3554"], tile=2, jitter=0.024)
    for x in range(-40, 41):
        city.set(x, -4, 1, cyan_hex, "emit_soft", jitter=0.01)
        city.set(x, 20, 1, "#5CC2E8", "emit_soft", jitter=0.01)
    for y in range(-4, 21):
        city.set(-40, y, 1, cyan_hex, "emit_soft", jitter=0.01)
        city.set(40, y, 1, cyan_hex, "emit_soft", jitter=0.01)

    # Central glowing dashed avenue
    for x in range(-32, 33):
        city.set(x, 6, 1, "#161C2E", "matte", jitter=0.015)
        city.set(x, 7, 1, "#161C2E", "matte", jitter=0.015)
        if x % 4 == 0:
            city.set(x, 6, 1, gold_hex, "emit_soft", jitter=0.01)

    # Center Stepped Monument Pedestal
    city.box(-10, 1, 2, 10, 10, 3, "#313C5E", "matte", jitter=0.025)
    city.box(-9, 2, 4, 9, 9, 4, "#3E4A70", "matte", jitter=0.025)
    city.box(-9, 4, 5, 9, 8, 17, "#1B2236", "matte", jitter=0.02)
    for z in range(5, 18):
        city.set(-9, 4, z, accent_hex, "emit_hot", jitter=0.01)
        city.set(9, 4, z, accent_hex, "emit_hot", jitter=0.01)
    city.box(-10, 3, 18, 10, 9, 19, accent_hex, "emit_soft", jitter=0.015)
    city.box(-8, 4, 20, 8, 8, 20, "#242D46", "matte", jitter=0.02)
    if crown_text:
        ox = -(len(crown_text) * 6 - 1) // 2
        stamp_3d_voxel_text(city, crown_text, ox=ox, oy=5, oz=21, color_hex=gold_hex, depth=2, mat="emit_hot", border_hex="#8A5E08")

    # West Golden Stepped Plaza (for crowd / human protagonist group)
    city.box(-35, 0, 2, -17, 13, 3, "#C8951E", "metal", jitter=0.03)
    city.box(-34, 1, 4, -18, 12, 4, "#F5BE32", "metal", jitter=0.025)
    for x in range(-35, -16):
        city.set(x, 0, 2, "#FFE066", "emit_soft", jitter=0.01)

    # East Neon Citadel (3 Terraced Server/Tech Skyscrapers + Glowing Coin Mound)
    city.box(17, 0, 2, 36, 13, 3, "#9E300B", "matte", jitter=0.02)
    city.box(18, 1, 4, 35, 12, 4, accent_hex, "emit_soft", jitter=0.015)
    for rx0, rx1, rh in [(20, 24, 18), (25, 29, 24), (30, 34, 19)]:
        city.box(rx0, 4, 5, rx1, 11, rh, "#151A29", "matte", jitter=0.02)
        city.box(rx0 + 1, 5, rh + 1, rx1 - 1, 10, rh + 2, "#242C44", "matte")
        for z in range(7, rh - 1, 3):
            for x in range(rx0 + 1, rx1):
                city.set(x, 4, z, "#FF9A44" if (z % 6 == 1) else accent_hex, "emit_hot", jitter=0.01)
        city.set((rx0 + rx1) // 2, 7, rh + 3, "#5EEAFF", "emit_hot")
        city.set((rx0 + rx1) // 2, 7, rh + 4, accent_hex, "emit_hot")
    if east_text:
        stamp_3d_voxel_text(city, east_text, ox=22, oy=7, oz=27, color_hex="#62F2FF", depth=2, mat="emit_hot", border_hex="#152036")
    city.coin_pile(26, 2, 5, radius=5.0, peak_height=5, count=105)

    # Overhead Monorail Gantry (pillars cleanly outside plazas at x = +-36!)
    for x in range(-35, 36):
        city.set(x, 3, 29, "#5E6B8E", "metal", jitter=0.02)
        city.set(x, 3, 30, "#7C8BB3", "metal", jitter=0.02)
        if x % 3 == 0:
            city.set(x, 2, 29, gold_hex, "emit_soft", jitter=0.01)
    for px in (-36, 36):
        city.box(px, 3, 1, px + 1, 4, 29, "#374263", "matte", jitter=0.02)

    # Glowing Golden Catenary Power Cables Across Skyline
    city.catenary(-48, 22, 26, -16, 20, 22, color_hex=gold_hex, sag=4.0)
    city.catenary(-16, 20, 22, 16, 20, 24, color_hex=gold_hex, sag=3.5)
    city.catenary(16, 20, 24, 48, 22, 28, color_hex=gold_hex, sag=4.2)

    # Surrounding 20 Stepped Micro-Voxel Skyscrapers (gives rich Tilt-Shift bokeh horizon!)
    bldg_spots = [
        (-46, -24, 8, 8, 26), (46, -22, 8, 8, 24),
        (-52, 8, 10, 10, 32), (-46, 26, 9, 9, 40), (-34, 28, 10, 9, 36),
        (-22, 29, 9, 9, 44), (-10, 30, 10, 10, 38), (2, 32, 11, 10, 48),
        (15, 29, 9, 9, 42), (27, 28, 10, 9, 36), (39, 26, 10, 10, 44),
        (50, 10, 9, 9, 34), (-58, 22, 10, 10, 28), (56, 22, 10, 10, 32),
        (-48, 44, 11, 10, 52), (-32, 46, 10, 10, 58), (-14, 48, 12, 10, 50),
        (6, 48, 11, 10, 62), (24, 46, 11, 10, 54), (44, 44, 10, 10, 48),
    ]
    win_pal = ["#FFE066", "#FFD04A", "#FFA63B", "#7BE4FF"]
    for (bx, by, bw, bd, bh) in bldg_spots:
        base_col = rng.choice(["#171E33", "#1C243D", "#141A2D", "#1E2845"])
        city.box(bx, by, 0, bx + bw, by + bd, bh, base_col, "matte", jitter=0.022)
        if bh > 30:
            city.box(bx + 2, by + 2, bh + 1, bx + bw - 2, by + bd - 2, bh + 5, "#232D4B", "matte", jitter=0.02)
            city.set(bx + bw // 2, by + bd // 2, bh + 6, accent_hex, "emit_hot")
        for wz in range(4, bh - 2, 3):
            for wx in range(bx + 1, bx + bw, 2):
                if rng.random() < 0.42:
                    city.set(wx, by, wz, rng.choice(win_pal), "emit_soft", jitter=0.015)
            for wy in range(by + 1, by + bd, 2):
                if rng.random() < 0.30:
                    wc = rng.choice(win_pal)
                    city.set(bx, wy, wz, wc, "emit_soft", jitter=0.015)
                    city.set(bx + bw, wy, wz, wc, "emit_soft", jitter=0.015)


def build_isometric_cutaway_studio(
    lab: VoxelGrid,
    seed: int = 202,
    wall_height: int = 78,
    accent_hex: str = "#F25114",
    include_bookshelf: bool = True,
    include_open_book: bool = True,
    include_window: bool = True,
):
    """Build a sunlit 45° architectural dollhouse cutaway two-story micro-voxel studio."""
    rng = random.Random(seed)

    # Speckled warm sandy-cream micro-voxel floor
    lab.speckled_floor(0, 0, 84, 56, 0, ["#EAE0CE", "#E4D8C4", "#DFD2BC", "#EFE6D6"], grout_hex="#D6C8B0", tile=6)

    # Striped vertical-ribbed cream back wall + oak trim + cornice + sunlit window recess
    for x in range(0, 85):
        stripe = "#ECE5D7" if (x % 2 == 0) else "#DFD7C6"
        for z in range(1, wall_height + 1):
            if include_window and 66 <= x <= 78 and 22 <= z <= 36:
                continue
            c = "#7A5230" if z in (1, 2) else ("#A47448" if z in (20, 21) else ("#8E5E34" if z in (56, 57) else stripe))
            lab.set(x, 55, z, c, "matte", jitter=0.014)
            lab.set(x, 56, z, "#D2C8B6", "matte", jitter=0.01)

    # Right & Left rear architectural walls
    for y in range(0, 56):
        stripe = "#E6DEC9" if (y % 2 == 0) else "#DAD0BC"
        for z in range(1, wall_height + 1):
            c = "#7A5230" if z in (1, 2) else ("#A47448" if z in (20, 21) else ("#8E5E34" if z in (56, 57) else stripe))
            lab.set(84, y, z, c, "matte", jitter=0.014)
    for y in range(24, 56):
        stripe = "#E3DAC8" if (y % 2 == 0) else "#D6CCB9"
        for z in range(1, wall_height + 1):
            c = "#7A5230" if z in (1, 2) else ("#A47448" if z in (20, 21) else ("#8E5E34" if z in (56, 57) else stripe))
            lab.set(1, y, z, c, "matte", jitter=0.014)

    # Left-front stepped dollhouse cutaway wall (positioned cleanly at x=2..3 so upstairs hero stays unobstructed!)
    for y in range(6, 25):
        max_z = int(11 + (y - 6) * 0.95)
        for z in range(1, min(27, max_z)):
            c = "#A47448" if z in (10, 11) else ("#EFEAE0" if (y % 2 == 0) else "#E4DDD0")
            lab.set(2, y, z, c, "matte", jitter=0.012)
            lab.set(3, y, z, "#D8CFC0", "matte", jitter=0.012)
        if max_z < 27:
            lab.set(2, y, max_z, "#F6F2EA", "matte", jitter=0.008)
            lab.set(3, y, max_z, "#F6F2EA", "matte", jitter=0.008)

    # Recessed sunlit window with oak mullions
    if include_window:
        lab.open_frame(65, 79, 54, 21, 37, frame_hex="#7A5230", depth=2)
        lab.box(72, 55, 22, 72, 56, 36, "#8B5E38", "matte")
        lab.box(66, 55, 29, 78, 56, 29, "#8B5E38", "matte")
        lab.box(66, 57, 22, 78, 57, 36, "#C4EAFF", "emit_soft", jitter=0.01)

    # Upstairs wooden mezzanine loft with grain planks, timber columns & carved balustrades
    for x in range(6, 33):
        plank = "#9E6B3E" if (x % 3 == 0) else ("#AD794B" if (x % 3 == 1) else "#8E5E34")
        for y in range(26, 53):
            lab.set(x, y, 18, "#6E4624", "matte", jitter=0.02)
            lab.set(x, y, 19, plank, "matte", jitter=0.024)
    for px in (7, 31):
        for py in (27, 51):
            lab.box(px, py, 1, px + 1, py + 1, 18, "#694222", "matte", jitter=0.02)
    for x in range(8, 33):
        lab.set(x, 26, 24, "#865730", "matte", jitter=0.02)
        if x % 3 == 0:
            lab.box(x, 26, 20, x, 26, 23, "#6D4524", "matte", jitter=0.02)
    for y in range(27, 52):
        if 31 <= y <= 38:
            continue
        lab.set(32, y, 24, "#865730", "matte", jitter=0.02)
        if y % 3 == 0:
            lab.box(32, y, 20, 32, y, 23, "#6D4524", "matte", jitter=0.02)

    # Packed colorful micro-voxel bookshelf
    if include_bookshelf:
        lab.box(2, 36, 20, 6, 52, 40, "#6E4624", "matte", jitter=0.02)
        book_pal = [accent_hex, "#28395C", "#FFD23F", "#3891A6", "#E8DFCE", "#D44032"]
        for sz in (21, 26, 31, 36):
            lab.box(2, 36, sz, 7, 52, sz, "#9E6B3E", "matte")
            for by in range(37, 51, 2):
                bh = rng.choice([2, 3, 3, 4])
                lab.box(3, by, sz + 1, 6, by + 1, sz + bh, rng.choice(book_pal), "matte", jitter=0.024)

    # Upstairs oak lecture desk + sculpted stepped open 3D book with ribbon bookmark
    if include_open_book:
        for lx in (19, 29):
            for ly in (29, 35):
                lab.box(lx, ly, 20, lx, ly, 23, "#6B4323", "matte")
        lab.box(18, 28, 24, 30, 36, 24, "#9A673B", "matte", jitter=0.024)
        lab.box(20, 29, 22, 28, 34, 23, "#7B4F2B", "matte", jitter=0.02)
        lab.set(24, 28, 22, "#FFD23F", "metal")
        lab.box(20, 30, 25, 23, 34, 25, "#F2EFE8", "matte", jitter=0.01)
        lab.box(25, 30, 25, 28, 34, 25, "#F2EFE8", "matte", jitter=0.01)
        lab.box(21, 30, 26, 23, 34, 26, "#FAF7F0", "matte", jitter=0.01)
        lab.box(25, 30, 26, 27, 34, 26, "#FAF7F0", "matte", jitter=0.01)
        lab.box(24, 30, 25, 24, 34, 25, "#B03028", "matte")
        lab.set(24, 29, 25, accent_hex, "emit_soft")

    # Open-front chalkboard frame (left-upper back wall) & open-front wall display/calendar frame (center-right)
    lab.open_frame(11, 30, 53, 25, 38, frame_hex="#7D522E", back_hex="#1B362A", depth=1)
    lab.open_frame(45, 60, 53, 22, 39, frame_hex="#242A3A", back_hex="#E8E2D4", depth=1)
    lab.box(48, 53, 40, 49, 54, 40, "#FFD23F", "metal")
    lab.box(56, 53, 40, 57, 54, 40, "#FFD23F", "metal")

    # Hanging studio pendant lamps
    for lx in (20, 46, 70):
        lab.box(lx, 26, 48, lx, 26, 56, "#242A38", "matte")
        lab.box(lx - 2, 24, 46, lx + 2, 28, 47, "#2A3042", "matte")
        lab.box(lx - 1, 25, 45, lx + 1, 27, 45, "#FFE59E", "emit_hot")


def build_stepped_conveyor_chute(lab: VoxelGrid, x0=31, length=25, y_center=34, z_top=19, slope=0.56):
    """Build an iconic stepped steel-and-silver micro-voxel roller conveyor chute."""
    for step in range(length):
        cx = x0 + step
        cz = int(round(z_top - step * slope))
        lab.set(cx, y_center - 3, cz, "#525C75", "metal", jitter=0.02)
        lab.set(cx, y_center - 3, cz + 1, "#6C7896", "metal", jitter=0.02)
        lab.set(cx, y_center + 3, cz, "#525C75", "metal", jitter=0.02)
        lab.set(cx, y_center + 3, cz + 1, "#6C7896", "metal", jitter=0.02)
        rcol = "#B6C0D4" if (step % 2 == 0) else "#8C97B0"
        lab.box(cx, y_center - 2, cz, cx, y_center + 2, cz, rcol, "metal", jitter=0.018)
        if step in (8, 16, length - 1):
            lab.box(cx, y_center - 3, 1, cx, y_center - 3, cz - 1, "#454D63", "matte")
            lab.box(cx, y_center + 3, 1, cx, y_center + 3, cz - 1, "#454D63", "matte")


def build_workstation_row(lab: VoxelGrid, xs=(28, 41, 54, 67), y_front=12,
                          panel_hex="#5CEBFF", key_hex="#F25114"):
    """Build sculpted charcoal + light-gray micro-voxel operator consoles with glowing front panels."""
    for sx in xs:
        lab.box(sx - 4, y_front, 1, sx + 4, y_front + 6, 6, "#464F66", "matte", jitter=0.022)
        lab.box(sx - 4, y_front, 7, sx + 4, y_front + 6, 7, "#CFD5E0", "matte", jitter=0.018)
        lab.box(sx - 2, y_front, 3, sx + 2, y_front, 4, panel_hex, "emit_soft", jitter=0.01)
        lab.box(sx - 3, y_front + 2, 8, sx + 1, y_front + 4, 8, "#1E2230", "matte", jitter=0.015)
        lab.box(sx - 2, y_front + 3, 8, sx, y_front + 3, 8, key_hex, "emit_hot", jitter=0.01)
        lab.box(sx + 2, y_front + 1, 8, sx + 3, y_front + 3, 8, "#D49B5A", "matte", jitter=0.02)
        lab.set(sx + 3, y_front + 5, 8, key_hex, "matte")


def build_erupting_monolith_modules(mats, vs: float, world_xy, num_modules: int = 14,
                                    accent_hex: str = "#F25114", data_hex: str = "#62F2FF", seed: int = 900):
    """Build interlocking architectural obsidian + glowing data-window skyscraper modules."""
    rng = random.Random(seed)
    modules = []
    for m_idx in range(num_modules):
        tg = VoxelGrid(voxel_size=vs, seed=seed + m_idx)
        hw = 7 if m_idx < num_modules - 4 else (6 if m_idx < num_modules - 2 else 5)
        hd = 6 if m_idx < num_modules - 4 else 5
        for z in range(0, 5):
            is_band = (z == 4) or (m_idx % 3 == 0 and z == 2)
            base_c = accent_hex if is_band else ("#1C2234" if z % 2 == 0 else "#252E46")
            base_m = "emit_soft" if is_band else "matte"
            tg.box(-hw, -hd, z, hw, hd, z, base_c, base_m, jitter=0.018, hollow=True)
            if not is_band:
                for wx in range(-hw + 2, hw - 1, 2):
                    if rng.random() < 0.65:
                        tg.set(wx, -hd, z, data_hex if rng.random() > 0.4 else "#FF9234", "emit_hot", jitter=0.01)
                for wy in range(-hd + 2, hd - 1, 2):
                    if rng.random() < 0.55:
                        wc = data_hex if rng.random() > 0.45 else accent_hex
                        tg.set(-hw, wy, z, wc, "emit_hot", jitter=0.01)
                        tg.set(hw, wy, z, wc, "emit_hot", jitter=0.01)
        if m_idx == num_modules - 1:
            tg.box(-3, -3, 5, 3, 3, 8, accent_hex, "emit_hot")
            tg.box(-1, -1, 9, 1, 1, 14, "#FFD23F", "emit_hot")
        tobj = tg.compile_object(f"MonolithMod_{m_idx:02d}", mats, location=(world_xy[0], world_xy[1], -8.0))
        modules.append(tobj)
    return modules
