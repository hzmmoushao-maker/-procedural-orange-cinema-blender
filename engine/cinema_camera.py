"""True Film Cinematography Camera Engine (v4.0.0 — CinemaDirectorRig: Comma-Beat Station-Hop, DOF & Parallax).

Replaces robotic point-to-point teleports, sluggish 5-8s sentence drifts, and repetitive left-right wobble with
REAL physical cinema camera grammar calibrated to high-retention short-form visual storytelling:
  1. EXACT CUBIC-BEZIER SPEED GRAPHS (AE / DaVinci / Maya Graph Editor curves):
     - `snappy_station_whip` (0.25-0.45s brisk station hop / curved whip with shutter motion blur!)
     - `comma_push`          (immediate crisp push-in landing on the stressed comma word -> silky alive drift)
     - `ease_in_out_cinema`  (先慢 → 丝滑加速 → 先快后慢温柔落定)
     - `slow_in_fast_out`    (先慢后快：蓄力推近 / 穿屏潜入 / 悬念递进)
     - `fast_in_slow_out`    (先快后慢：破门涌出 / 长尾定格余韵)
     - `dramatic_s_surge`    (极慢起步 → 中段爆发甩镜 → 极慢阻尼刹车)
     - `weighted_steadicam`  (电影斯坦尼康稳重滑轨)
     - `overshoot_settle`    (微过冲物理阻尼云台回弹)
  2. ONE-TAKE STATION-TO-STATION CONTINUITY (`add_station_hop`, `add_dolly_along_row`):
     Pre-stage the story's stations in ONE coherent 3D world so later props appear softly defocused in the
     background before their beat; hop crisply between comma-clause stations in 0.25-0.45s, then hold with
     motivated 1-1.5%/s forward/arc drift — ZERO sluggish dead air and ZERO aimless ping-pong!
  3. THREE-LAYER OPTICAL DEPTH & RACK FOCUS (`focus_dist`, `f/1.8-2.2`):
     Foreground bokeh occluder (<=15% edge) + razor-sharp midground hero + dim defocused background, with
     true decoupled Optical Rack Focus and genuine parallax shear past foreground pillars/frames!
  4. TRUE ORTHONORMAL CAMERA MATRIX WITH ROLL (NO rigid TRACK_TO roll-lock!):
     Enables subtle cinema drone/crane banking (±3°-5°) into curved arcs and Dutch tilt (+6°-8°) on climax.
"""

import json
import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import bpy
from mathutils import Matrix, Vector


# ---------------------------------------------------------------------------
# Exact Cubic-Bezier Speed-Graph Solver (Newton-Raphson, C-infinity smooth!)
# ---------------------------------------------------------------------------
def clamp01(x: float) -> float:
    return 0.0 if x <= 0.0 else (1.0 if x >= 1.0 else x)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def vlerp(a, b, t: float) -> Vector:
    return Vector(a).lerp(Vector(b), t)


def cubic_bezier_ease(u: float, x1: float, y1: float, x2: float, y2: float) -> float:
    """Solve standard CSS/AE cubic-bezier(x1, y1, x2, y2) for progression y(u)."""
    u = clamp01(u)
    if u <= 0.0:
        return 0.0
    if u >= 1.0:
        return 1.0

    # Solve B_x(s) = u for parameter s in [0, 1] via Newton-Raphson + bisection fallback
    cx = 3.0 * x1
    bx = 3.0 * (x2 - x1) - cx
    ax = 1.0 - cx - bx

    cy = 3.0 * y1
    by = 3.0 * (y2 - y1) - cy
    ay = 1.0 - cy - by

    s = u
    for _ in range(8):
        x = ((ax * s + bx) * s + cx) * s - u
        if abs(x) < 1e-6:
            break
        dx = (3.0 * ax * s + 2.0 * bx) * s + cx
        if abs(dx) < 1e-6:
            break
        s = clamp01(s - x / dx)
    else:
        lo, hi = 0.0, 1.0
        for _ in range(14):
            mid = 0.5 * (lo + hi)
            xm = ((ax * mid + bx) * mid + cx) * mid
            if xm < u:
                lo = mid
            else:
                hi = mid
        s = 0.5 * (lo + hi)

    return ((ay * s + by) * s + cy) * s


def ease_in_out_cinema(u: float) -> float:
    """先慢 → 丝滑中段推进 → 柔和减速落定 (Golden default for film crane/dolly/orbit)."""
    return cubic_bezier_ease(u, 0.44, 0.0, 0.56, 1.0)


def slow_in_fast_out(u: float) -> float:
    """先慢后快：蓄力凝聚 → 平滑加速冲入穿屏/门洞/高潮 (Zero sudden jump!)."""
    return cubic_bezier_ease(u, 0.68, 0.0, 0.90, 0.28)


def fast_in_slow_out(u: float) -> float:
    """先快后慢：果断破入 → 丝绒般超长尾减速滑行，让观众眼睛沉浸世界."""
    return cubic_bezier_ease(u, 0.12, 0.86, 0.22, 1.0)


def dramatic_s_surge(u: float) -> float:
    """极慢起步 → 中段爆发动态甩镜 → 极慢柔刹 (True physical inertia whip-arc)."""
    return cubic_bezier_ease(u, 0.80, 0.0, 0.18, 1.0)


def weighted_steadicam(u: float) -> float:
    """稳重电影斯坦尼康滑轨：起幅自然、中段沉稳均匀、落幅轻缓."""
    return cubic_bezier_ease(u, 0.26, 0.08, 0.28, 1.0)


def overshoot_settle(u: float) -> float:
    """物理阻尼微过冲回正（仅约 +4% 柔和云台惯性，绝不鬼畜乱抖）."""
    u = clamp01(u)
    if u >= 0.998:
        return 1.0
    base = cubic_bezier_ease(u, 0.20, 0.90, 0.30, 1.0)
    ring = 0.042 * math.exp(-5.2 * u) * math.sin(u * math.pi * 2.2)
    return base + ring


def snappy_station_whip(u: float) -> float:
    """干脆利落 0.25-0.45s 站点飞移曲线：迅捷加速带真实快门模糊，落点利落不拖泥带水."""
    return cubic_bezier_ease(u, 0.72, 0.0, 0.20, 1.0)


def comma_push(u: float) -> float:
    """逗号短句推进曲线：踩重音字果断推进，随即滑入丝滑长尾微漂移，彻底告别软弱慢飘."""
    return cubic_bezier_ease(u, 0.16, 0.88, 0.24, 1.0)


SPEED_CURVES = {
    "snappy_station_whip": snappy_station_whip,
    "comma_push": comma_push,
    "ease_in_out_cinema": ease_in_out_cinema,
    "slow_in_fast_out": slow_in_fast_out,
    "fast_in_slow_out": fast_in_slow_out,
    "dramatic_s_surge": dramatic_s_surge,
    "weighted_steadicam": weighted_steadicam,
    "overshoot_settle": overshoot_settle,
}


def eval_curve(name: str, u: float) -> float:
    fn = SPEED_CURVES.get(name, ease_in_out_cinema)
    return fn(clamp01(u))


# ---------------------------------------------------------------------------
# 3D Curve Math (Quadratic & Cubic Spatial Bezier + Spherical Polar Orbit)
# ---------------------------------------------------------------------------
def quad_bezier_3d(p0: Vector, p1: Vector, p2: Vector, t: float) -> Vector:
    mt = 1.0 - t
    return p0 * (mt * mt) + p1 * (2.0 * mt * t) + p2 * (t * t)


def cubic_bezier_3d(p0: Vector, p1: Vector, p2: Vector, p3: Vector, t: float) -> Vector:
    mt = 1.0 - t
    return (
        p0 * (mt * mt * mt)
        + p1 * (3.0 * mt * mt * t)
        + p2 * (3.0 * mt * t * t)
        + p3 * (t * t * t)
    )


def spherical_offset(radius: float, az_deg: float, el_deg: float) -> Vector:
    """Camera offset relative to orbit center.
    az_deg = 0 places camera on -Y looking toward +Y; +az rotates camera right (+X);
    el_deg > 0 elevates camera above center (+Z)."""
    az = math.radians(az_deg)
    el = math.radians(el_deg)
    horiz = radius * math.cos(el)
    return Vector((horiz * math.sin(az), -horiz * math.cos(az), radius * math.sin(el)))


# ---------------------------------------------------------------------------
# True Orthonormal Look-At Matrix With Cinema Roll (No Rigid TRACK_TO!)
# ---------------------------------------------------------------------------
def look_at_matrix_with_roll(pos: Vector, tgt: Vector, roll_deg: float = 0.0) -> Matrix:
    """Compute exact Blender camera world matrix looking from `pos` to `tgt` with `roll_deg`."""
    forward = (tgt - pos)
    if forward.length < 1e-5:
        forward = Vector((0.0, 1.0, 0.0))
    else:
        forward.normalize()

    world_up = Vector((0.0, 0.0, 1.0))
    if abs(forward.dot(world_up)) > 0.992:
        world_up = Vector((0.0, 1.0, 0.0))

    right = forward.cross(world_up).normalized()
    up = right.cross(forward).normalized()

    if abs(roll_deg) > 1e-4:
        r = math.radians(roll_deg)
        cr, sr = math.cos(r), math.sin(r)
        right_r = right * cr + up * sr
        up_r = -right * sr + up * cr
        right, up = right_r, up_r

    # Blender cameras look along local -Z, with +X right and +Y up
    rot = Matrix((
        (right.x, up.x, -forward.x, 0.0),
        (right.y, up.y, -forward.y, 0.0),
        (right.z, up.z, -forward.z, 0.0),
        (0.0,     0.0,  0.0,        1.0),
    ))
    mat = Matrix.Translation(pos) @ rot
    return mat


# ---------------------------------------------------------------------------
# CinemaDirectorRig — True Film Shot Timeline & Optical Director
# ---------------------------------------------------------------------------
class CinemaDirectorRig:
    """Build a continuous, film-grade 3D camera choreography using real cinema shot archetypes,
    exact Cubic-Bezier speed graphs, independent Optical Rack Focus, Polar Orbits,
    Hitchcock Vertigo Dolly-Zoom, and expressive Camera Roll / Banking."""

    def __init__(self, name: str = "CinemaDirectorCam", dof_fstop: float = 2.2,
                 use_dof: bool = True, breath_amp: float = 0.018):
        scene = bpy.context.scene
        cam_data = bpy.data.cameras.new(name)
        cam_data.clip_start = 0.08
        cam_data.clip_end = 450.0
        cam_data.sensor_width = 36.0
        cam_data.dof.use_dof = use_dof
        cam_data.dof.aperture_fstop = dof_fstop
        cam_data.dof.focus_distance = 6.0

        cam_obj = bpy.data.objects.new(name, cam_data)
        cam_obj.rotation_mode = "QUATERNION"
        bpy.context.collection.objects.link(cam_obj)
        scene.camera = cam_obj

        self.cam_obj = cam_obj
        self.cam_data = cam_data
        self.breath_amp = breath_amp
        self.shots: List[dict] = []
        self._last_state: Optional[dict] = None
        self.sightline_issues: List[dict] = []

    def _default_start(self, fallback_pos, fallback_tgt, fallback_lens=38.0,
                       fallback_fstop=2.2, fallback_roll=0.0, fallback_focus=None):
        if self._last_state is not None:
            st = self._last_state
            return (
                st["pos"].copy(),
                st["tgt"].copy(),
                st["lens"],
                st["fstop"],
                st["roll"],
                st["focus_dist"],
            )
        p = Vector(fallback_pos)
        t = Vector(fallback_tgt)
        fd = fallback_focus if fallback_focus is not None else max(0.5, (t - p).length)
        return p, t, float(fallback_lens), float(fallback_fstop), float(fallback_roll), float(fd)

    def _register_shot(self, kind: str, t0: float, t1: float, curve: str, eval_fn):
        self.shots.append({
            "kind": kind,
            "t0": float(t0),
            "t1": float(t1),
            "curve": curve,
            "eval": eval_fn,
        })
        # Cache exact end-state so the next shot chains seamlessly with ZERO position teleport!
        self._last_state = eval_fn(1.0)
        return self

    # ------------------------------------------------------------------
    # ARCHETYPE 1: Optical Rack-Focus Steadicam Drift (真电影拉焦滑轨!)
    # ------------------------------------------------------------------
    def add_rack_focus_drift(
        self, t0: float, t1: float,
        pos0=None, pos1=None, tgt0=None, tgt1=None,
        focus_dist0: float = 2.6, focus_dist1: float = 6.8,
        lens0: float = 50.0, lens1: float = 44.0,
        fstop: float = 1.8, roll0: float = 0.0, roll1: float = 0.0,
        arc_mid=None, curve: str = "ease_in_out_cinema",
    ):
        """Silky low-speed Steadicam glide while shallow optical focus racks smoothly
        from foreground prop/character (`focus_dist0`) -> midground/background hero (`focus_dist1`)."""
        dp, dt, dl, df, dr, _ = self._default_start(pos0 or (0, -5, 2), tgt0 or (0, 2, 2), lens0, fstop, roll0)
        p0 = Vector(pos0) if pos0 is not None else dp
        p2 = Vector(pos1) if pos1 is not None else p0 + Vector((0.8, 0.4, 0.2))
        p1 = Vector(arc_mid) if arc_mid is not None else (p0 + p2) * 0.5
        g0 = Vector(tgt0) if tgt0 is not None else dt
        g1 = Vector(tgt1) if tgt1 is not None else g0

        def _eval(u: float) -> dict:
            e = eval_curve(curve, u)
            # Rack focus follows its own slightly delayed S-curve so eye first registers foreground!
            ef = eval_curve("ease_in_out_cinema", clamp01((u - 0.12) / 0.78))
            pos = quad_bezier_3d(p0, p1, p2, e)
            tgt = vlerp(g0, g1, e)
            return {
                "pos": pos, "tgt": tgt,
                "lens": lerp(lens0, lens1, e),
                "fstop": float(fstop),
                "roll": lerp(roll0, roll1, e),
                "focus_dist": lerp(focus_dist0, focus_dist1, ef),
            }

        return self._register_shot("rack_focus_drift", t0, t1, curve, _eval)

    # ------------------------------------------------------------------
    # ARCHETYPE 2: True Polar/Spherical Cinema Orbit Arc (真弧线环绕!)
    # ------------------------------------------------------------------
    def add_orbit_arc(
        self, t0: float, t1: float,
        center, r0: float, r1: float,
        az0_deg: float, az1_deg: float,
        el0_deg: float, el1_deg: float,
        center_end=None, lens0: float = 36.0, lens1: float = 36.0,
        fstop0: float = 2.2, fstop1: float = 2.4,
        bank_deg: float = 0.0, roll_end_deg: float = 0.0,
        curve: str = "ease_in_out_cinema",
    ):
        """True spherical circular/spiral camera orbit around `center` with smooth banking roll."""
        c0 = Vector(center)
        c1 = Vector(center_end) if center_end is not None else c0
        r_start = self._last_state["roll"] if self._last_state else 0.0

        def _eval(u: float) -> dict:
            e = eval_curve(curve, u)
            c = vlerp(c0, c1, e)
            rad = lerp(r0, r1, e)
            az = lerp(az0_deg, az1_deg, e)
            el = lerp(el0_deg, el1_deg, e)
            pos = c + spherical_offset(rad, az, el)
            # Smooth crane banking peaks mid-arc (sin(pi*e)) and settles cleanly at roll_end_deg!
            roll = lerp(r_start, roll_end_deg, e) + bank_deg * math.sin(e * math.pi)
            return {
                "pos": pos, "tgt": c,
                "lens": lerp(lens0, lens1, e),
                "fstop": lerp(fstop0, fstop1, e),
                "roll": roll,
                "focus_dist": max(0.5, (c - pos).length),
            }

        return self._register_shot("orbit_arc", t0, t1, curve, _eval)

    # ------------------------------------------------------------------
    # ARCHETYPE 3: 3D Bezier Jib Crane Reveal (电影大摇臂起幅揭秘!)
    # ------------------------------------------------------------------
    def add_crane_reveal(
        self, t0: float, t1: float,
        pos1, tgt1,
        pos0=None, tgt0=None, ctrl_pos=None,
        lens0: Optional[float] = None, lens1: float = 30.0,
        fstop0: float = 2.2, fstop1: float = 2.8,
        bank_deg: float = -3.0, roll_end_deg: float = 0.0,
        curve: str = "ease_in_out_cinema",
    ):
        """Curved 3D Technocrane sweep rising/pulling smoothly into a grand architectural reveal."""
        dp, dt, dl, df, dr, _ = self._default_start(pos0 or (0, -6, 2), tgt0 or (0, 6, 2), lens0 or 38.0, fstop0)
        p0 = Vector(pos0) if pos0 is not None else dp
        p2 = Vector(pos1)
        p1 = Vector(ctrl_pos) if ctrl_pos is not None else (p0 + p2) * 0.5 + Vector((0.0, 0.0, 1.8))
        g0 = Vector(tgt0) if tgt0 is not None else dt
        g1 = Vector(tgt1)
        l0 = float(lens0) if lens0 is not None else dl

        def _eval(u: float) -> dict:
            e = eval_curve(curve, u)
            pos = quad_bezier_3d(p0, p1, p2, e)
            tgt = vlerp(g0, g1, e)
            roll = lerp(dr, roll_end_deg, e) + bank_deg * math.sin(e * math.pi)
            return {
                "pos": pos, "tgt": tgt,
                "lens": lerp(l0, lens1, e),
                "fstop": lerp(fstop0, fstop1, e),
                "roll": roll,
                "focus_dist": max(0.5, (tgt - pos).length),
            }

        return self._register_shot("crane_reveal", t0, t1, curve, _eval)

    # ------------------------------------------------------------------
    # ARCHETYPE 4: Steadicam Parallax Gallery Glide (三点贝塞尔视差穿行!)
    # ------------------------------------------------------------------
    def add_steadicam_parallax(
        self, t0: float, t1: float,
        pos1, pos2, tgt1,
        pos0=None, tgt0=None, tgt_ctrl=None,
        lens0: Optional[float] = None, lens1: float = 34.0,
        fstop0: float = 2.2, fstop1: float = 2.0,
        bank_deg: float = 2.8, roll_end_deg: float = 0.0,
        focus_dist0: Optional[float] = None, focus_dist1: Optional[float] = None,
        curve: str = "weighted_steadicam",
    ):
        """Continuous curved 3D Bezier glide passing foreground props/windows for lush optical parallax."""
        dp, dt, dl, df, dr, dfoc = self._default_start(pos0 or (0, 0, 2), tgt0 or (0, 8, 2), lens0 or 32.0, fstop0)
        p0 = Vector(pos0) if pos0 is not None else dp
        p1 = Vector(pos1)
        p2 = Vector(pos2)
        g0 = Vector(tgt0) if tgt0 is not None else dt
        g2 = Vector(tgt1)
        g1 = Vector(tgt_ctrl) if tgt_ctrl is not None else (g0 + g2) * 0.5
        l0 = float(lens0) if lens0 is not None else dl

        def _eval(u: float) -> dict:
            e = eval_curve(curve, u)
            pos = quad_bezier_3d(p0, p1, p2, e)
            tgt = quad_bezier_3d(g0, g1, g2, e)
            roll = lerp(dr, roll_end_deg, e) + bank_deg * math.sin(e * math.pi)
            auto_d = max(0.5, (tgt - pos).length)
            fd = lerp(focus_dist0, focus_dist1, e) if (focus_dist0 is not None and focus_dist1 is not None) else auto_d
            return {
                "pos": pos, "tgt": tgt,
                "lens": lerp(l0, lens1, e),
                "fstop": lerp(fstop0, fstop1, e),
                "roll": roll,
                "focus_dist": fd,
            }

        return self._register_shot("steadicam_parallax", t0, t1, curve, _eval)

    # ------------------------------------------------------------------
    # ARCHETYPE 5: REAL HITCHCOCK VERTIGO DOLLY-ZOOM (希区柯克变焦!)
    # ------------------------------------------------------------------
    def add_dolly_zoom(
        self, t0: float, t1: float,
        hero_target, start_dir_vec=(0.0, -1.0, -0.06),
        dist0: float = 4.6, dist1: float = 9.4,
        base_lens: float = 28.0,
        fstop: float = 2.2,
        dutch_roll_deg: float = 6.5,
        curve: str = "slow_in_fast_out",
    ):
        """True physical Hitchcock Vertigo Dolly-Zoom!
        As camera physically dollies from `dist0` -> `dist1` along `start_dir_vec`, focal length
        scales by exact optical perspective `lens(t) = base_lens * (dist(t) / dist0)` so the
        hero subject holds exact frame scale while the entire 3D world compresses/warps around them!"""
        tgt = Vector(hero_target)
        axis = Vector(start_dir_vec).normalized()
        r_start = self._last_state["roll"] if self._last_state else 0.0

        def _eval(u: float) -> dict:
            e = eval_curve(curve, u)
            dist = lerp(dist0, dist1, e)
            pos = tgt + axis * dist
            # Exact Vertigo perspective lock: lens / dist = constant!
            lens = base_lens * (dist / max(0.5, dist0))
            roll = lerp(r_start, dutch_roll_deg, eval_curve("ease_in_out_cinema", u))
            return {
                "pos": pos, "tgt": tgt,
                "lens": lens,
                "fstop": float(fstop),
                "roll": roll,
                "focus_dist": max(0.5, dist),
            }

        return self._register_shot("dolly_zoom", t0, t1, curve, _eval)

    # ------------------------------------------------------------------
    # ARCHETYPE 6: Slow-In Fast-Out Portal Plunge (先慢后快蓄力穿屏/破门!)
    # ------------------------------------------------------------------
    def add_portal_plunge(
        self, t0: float, t1: float,
        through_pos, look_far,
        pos0=None, tgt0=None,
        lens0: Optional[float] = None, lens1: float = 24.0,
        fstop: float = 2.4, roll_end_deg: float = 0.0,
        curve: str = "slow_in_fast_out",
    ):
        """Deliberate slow lock-on smoothly accelerating straight THROUGH a 3D monitor/portal opening!"""
        dp, dt, dl, df, dr, _ = self._default_start(pos0 or (0, 0, 2.5), tgt0 or (0, 10, 2.5), lens0 or 36.0, fstop)
        p0 = Vector(pos0) if pos0 is not None else dp
        p1 = Vector(through_pos)
        g0 = Vector(tgt0) if tgt0 is not None else dt
        g1 = Vector(look_far)
        l0 = float(lens0) if lens0 is not None else dl

        def _eval(u: float) -> dict:
            e = eval_curve(curve, u)
            pos = vlerp(p0, p1, e)
            # Target aligns swiftly onto the portal corridor axis before camera enters
            et = eval_curve("ease_in_out_cinema", clamp01(u * 1.35))
            tgt = vlerp(g0, g1, et)
            return {
                "pos": pos, "tgt": tgt,
                "lens": lerp(l0, lens1, e),
                "fstop": float(fstop),
                "roll": lerp(dr, roll_end_deg, et),
                "focus_dist": max(0.5, (tgt - pos).length),
            }

        return self._register_shot("portal_plunge", t0, t1, curve, _eval)

    # ------------------------------------------------------------------
    # ARCHETYPE 7: Fast-In Slow-Out Portal Emergence (先快后慢破门长尾展镜!)
    # ------------------------------------------------------------------
    def add_match_emergence(
        self, t0: float, t1: float,
        portal_pos, settle_pos, tgt0, tgt1,
        ctrl_pos=None, lens0: float = 22.0, lens1: float = 30.0,
        fstop0: float = 2.6, fstop1: float = 2.5,
        bank_deg: float = -3.5, roll_end_deg: float = 0.0,
        curve: str = "fast_in_slow_out",
    ):
        """Emerges fast at matching portal velocity, then feathers into a lush long-tail deceleration!"""
        p0 = Vector(portal_pos)
        p2 = Vector(settle_pos)
        p1 = Vector(ctrl_pos) if ctrl_pos is not None else (p0 + p2) * 0.5 + Vector((0.0, 0.0, 0.8))
        g0 = Vector(tgt0)
        g1 = Vector(tgt1)

        def _eval(u: float) -> dict:
            e = eval_curve(curve, u)
            pos = quad_bezier_3d(p0, p1, p2, e)
            tgt = vlerp(g0, g1, e)
            roll = bank_deg * math.sin(e * math.pi) + lerp(0.0, roll_end_deg, e)
            return {
                "pos": pos, "tgt": tgt,
                "lens": lerp(lens0, lens1, e),
                "fstop": lerp(fstop0, fstop1, e),
                "roll": roll,
                "focus_dist": max(0.5, (tgt - pos).length),
            }

        return self._register_shot("match_emergence", t0, t1, curve, _eval)

    # ------------------------------------------------------------------
    # ARCHETYPE 8: Comma-Beat Station-to-Station Hop (一镜到底逗号级站点跃迁!)
    # ------------------------------------------------------------------
    def add_station_hop(
        self, t_move0: float, t_move1: float, t_hold_end: float,
        pos_station, tgt_station,
        drift_pos_delta=(0.0, 0.35, 0.0), drift_tgt_delta=(0.0, 0.0, 0.0),
        pos0=None, tgt0=None, arc_ctrl=None,
        lens_station: float = 42.0, lens_hold_end: Optional[float] = None,
        fstop: float = 2.0, bank_deg: float = -3.8, roll_end_deg: float = 0.0,
        focus_dist0: Optional[float] = None, focus_dist1: Optional[float] = None,
        move_curve: str = "snappy_station_whip", hold_curve: str = "comma_push",
    ):
        """High-energy one-take comma-clause cinema move:
        1) `t_move0 -> t_move1` (typically 0.25-0.45s): brisk curved 3D Bezier travel between
           spatial stations with shutter motion blur & physical crane banking (`snappy_station_whip`).
        2) `t_move1 -> t_hold_end` (typically 0.8-1.8s): motivated micro-push/drift (`comma_push`)
           while that comma-clause lands, with optional foreground->hero Optical Rack Focus!"""
        dp, dt, dl, df, dr, _ = self._default_start(pos0 or (0, -6, 2), tgt0 or (0, 2, 2), lens_station, fstop)
        p0 = Vector(pos0) if pos0 is not None else dp
        p_st = Vector(pos_station)
        p_ctrl = Vector(arc_ctrl) if arc_ctrl is not None else (p0 + p_st) * 0.5 + Vector((0.0, -0.4, 0.45))
        g0 = Vector(tgt0) if tgt0 is not None else dt
        g_st = Vector(tgt_station)
        l0 = dl

        def _eval_move(u: float) -> dict:
            e = eval_curve(move_curve, u)
            pos = quad_bezier_3d(p0, p_ctrl, p_st, e)
            tgt = vlerp(g0, g_st, e)
            roll = lerp(dr, roll_end_deg, e) + bank_deg * math.sin(e * math.pi)
            fd = max(0.5, (tgt - pos).length)
            return {
                "pos": pos, "tgt": tgt,
                "lens": lerp(l0, lens_station, e),
                "fstop": float(fstop),
                "roll": roll,
                "focus_dist": fd if focus_dist0 is None else lerp(fd, focus_dist0, e),
            }

        self._register_shot("station_hop_move", t_move0, t_move1, move_curve, _eval_move)

        if t_hold_end > t_move1 + 0.02:
            p_end = p_st + Vector(drift_pos_delta)
            g_end = g_st + Vector(drift_tgt_delta)
            l_end = float(lens_hold_end) if lens_hold_end is not None else float(lens_station + 2.5)

            def _eval_hold(u: float) -> dict:
                e = eval_curve(hold_curve, u)
                pos = vlerp(p_st, p_end, e)
                tgt = vlerp(g_st, g_end, e)
                auto_fd = max(0.5, (tgt - pos).length)
                if focus_dist0 is not None and focus_dist1 is not None:
                    ef = eval_curve("ease_in_out_cinema", clamp01((u - 0.08) / 0.80))
                    fd = lerp(focus_dist0, focus_dist1, ef)
                else:
                    fd = auto_fd
                return {
                    "pos": pos, "tgt": tgt,
                    "lens": lerp(lens_station, l_end, e),
                    "fstop": float(fstop),
                    "roll": float(roll_end_deg),
                    "focus_dist": fd,
                }

            self._register_shot("station_hop_hold", t_move1, t_hold_end, hold_curve, _eval_hold)
        return self

    # ------------------------------------------------------------------
    # ARCHETYPE 9: Continuous Dolly Along Row / Timeline (沿序列视差横移!)
    # ------------------------------------------------------------------
    def add_dolly_along_row(
        self, t0: float, t1: float,
        pos_start, pos_end, tgt_start, tgt_end,
        lens: float = 46.0, fstop: float = 1.9, roll_deg: float = -2.5,
        curve: str = "comma_push",
    ):
        """Glides cleanly along a sequence of props, cards, or timeline dates with shallow
        foreground/background bokeh and genuine horizontal/oblique parallax shear."""
        p0, p1 = Vector(pos_start), Vector(pos_end)
        g0, g1 = Vector(tgt_start), Vector(tgt_end)

        def _eval(u: float) -> dict:
            e = eval_curve(curve, u)
            pos = vlerp(p0, p1, e)
            tgt = vlerp(g0, g1, e)
            return {
                "pos": pos, "tgt": tgt,
                "lens": float(lens),
                "fstop": float(fstop),
                "roll": float(roll_deg),
                "focus_dist": max(0.5, (tgt - pos).length),
            }

        return self._register_shot("dolly_along_row", t0, t1, curve, _eval)

    # ------------------------------------------------------------------
    # 3D SIGHTLINE RAYCAST OCCLUSION AUDITOR (v5.0.0 — Zero Pillar/Wall Blocking!)
    # ------------------------------------------------------------------
    def _is_small_hero_self_hit(self, hit_obj, tgt: Vector, max_hero_dim: float = 4.5, pad: float = 0.28) -> bool:
        """Return True ONLY if `hit_obj` is a reasonably compact hero prop (<=4.5m across) whose
        world-space AABB encloses `tgt` — avoiding false positives when aiming at the center of a
        thick hero sculpture while STILL catching pillars inside a giant merged world room mesh."""
        if hit_obj is None or not getattr(hit_obj, "bound_box", None):
            return False
        mw = hit_obj.matrix_world
        corners = [mw @ Vector(c) for c in hit_obj.bound_box]
        xs = [p.x for p in corners]
        ys = [p.y for p in corners]
        zs = [p.z for p in corners]
        if max(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)) > max_hero_dim:
            return False
        return (
            (min(xs) - pad) <= tgt.x <= (max(xs) + pad)
            and (min(ys) - pad) <= tgt.y <= (max(ys) + pad)
            and (min(zs) - pad) <= tgt.z <= (max(zs) + pad)
        )

    def audit_sightlines(
        self,
        fps: int = 30,
        total_frames: int = 300,
        samples_per_shot: int = 5,
        min_clearance_ratio: float = 0.78,
        min_gap_m: float = 0.65,
        ray_spread_m: float = 0.18,
        min_blocked_rays: int = 4,
        ignore_prefixes: Tuple[str, ...] = ("WorldHorizon", "Floor", "Ground"),
        strict: bool = False,
        report_path=None,
    ) -> List[dict]:
        """Cast a 3x3 center-frame ray bundle from camera -> hero target across every baked shot.
        Catches foreground pillars, walls, and dividers blocking hero plaques/subjects BEFORE rendering!"""
        scene = bpy.context.scene
        issues: List[dict] = []
        n_samp = max(2, int(samples_per_shot))
        sample_us = [i / float(n_samp - 1) for i in range(n_samp)]
        total_bundles = 0

        for idx, s in enumerate(self.shots):
            # Portal plunges deliberately fly right into/through a monitor/portal frame
            if s["kind"] == "portal_plunge":
                continue
            for u in sample_us:
                t = lerp(s["t0"], s["t1"], u)
                frame = max(1, min(total_frames, int(round(t * fps)) + 1))
                scene.frame_set(frame)
                depsgraph = bpy.context.evaluated_depsgraph_get()

                st = s["eval"](u)
                pos = st["pos"]
                tgt = st["tgt"]
                roll = float(st.get("roll", 0.0))
                to_tgt = tgt - pos
                tgt_dist = to_tgt.length
                if tgt_dist < 0.35:
                    continue

                total_bundles += 1
                fwd = to_tgt / tgt_dist
                mat = look_at_matrix_with_roll(pos, tgt, roll_deg=roll)
                right = Vector((mat[0][0], mat[1][0], mat[2][0])).normalized()
                up = Vector((mat[0][1], mat[1][1], mat[2][1])).normalized()
                origin = pos + fwd * 0.12

                blocked_hits: List[Tuple[str, float]] = []
                for rx in (-1, 0, 1):
                    for ry in (-1, 0, 1):
                        aim = tgt + right * (rx * ray_spread_m) + up * (ry * ray_spread_m)
                        rvec = aim - origin
                        rlen = rvec.length
                        if rlen <= 0.15:
                            continue
                        rdir = rvec / rlen
                        max_block_dist = min(rlen * min_clearance_ratio, rlen - min_gap_m)
                        if max_block_dist <= 0.10:
                            continue
                        hit, hit_loc, _norm, _poly, hit_obj, _mat = scene.ray_cast(
                            depsgraph, origin, rdir, distance=max_block_dist
                        )
                        if not hit or hit_obj is None:
                            continue
                        if hit_obj.hide_render or hit_obj.name.startswith(ignore_prefixes):
                            continue
                        if self._is_small_hero_self_hit(hit_obj, tgt):
                            continue
                        blocked_hits.append((hit_obj.name, (hit_loc - pos).length))

                if len(blocked_hits) >= min_blocked_rays:
                    counts: Dict[str, int] = {}
                    for bname, _ in blocked_hits:
                        counts[bname] = counts.get(bname, 0) + 1
                    dominant = max(counts.items(), key=lambda kv: kv[1])[0]
                    min_dist = min(d for _, d in blocked_hits)
                    issue = {
                        "shot_index": idx,
                        "shot_kind": s["kind"],
                        "frame": frame,
                        "t": round(t, 3),
                        "u": round(u, 2),
                        "blocked_rays": len(blocked_hits),
                        "total_rays": 9,
                        "blocker": dominant,
                        "hit_dist": round(min_dist, 3),
                        "tgt_dist": round(tgt_dist, 3),
                        "clearance_ratio": round(min_dist / max(1e-4, tgt_dist), 3),
                        "cam_pos": [round(pos.x, 3), round(pos.y, 3), round(pos.z, 3)],
                        "cam_tgt": [round(tgt.x, 3), round(tgt.y, 3), round(tgt.z, 3)],
                    }
                    issues.append(issue)
                    print(
                        f"[SIGHTLINE_BLOCKED] shot#{idx} ({s['kind']}) f={frame} (t={t:.2f}s): "
                        f"{len(blocked_hits)}/9 center rays blocked by '{dominant}' at {min_dist:.2f}m "
                        f"(hero tgt at {tgt_dist:.2f}m)! Move camera or clear occluder before rendering!"
                    )

        scene.frame_set(1)
        self.sightline_issues = issues
        if report_path is not None:
            rp = Path(report_path)
            rp.parent.mkdir(parents=True, exist_ok=True)
            rp.write_text(
                json.dumps(
                    {
                        "total_shots": len(self.shots),
                        "total_bundles": total_bundles,
                        "blocked_count": len(issues),
                        "issues": issues,
                    },
                    indent=2,
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
        if not issues:
            print(
                f"[SIGHTLINE_PASS] 0 blocked center-frame shots across {len(self.shots)} shots "
                f"({total_bundles} ray-bundles verified)."
            )
        elif strict:
            raise RuntimeError(
                f"3D Sightline Raycast Audit FAILED: {len(issues)} blocked camera sightlines! "
                f"First blocker: '{issues[0]['blocker']}' at f={issues[0]['frame']} (t={issues[0]['t']}s)."
            )
        return issues

    # ------------------------------------------------------------------
    # BAKE CONTINUOUS TIMELINE WITH CINEMA BREATH, SIGHTLINE RAYCAST & DIRECTOR LINT
    # ------------------------------------------------------------------
    def bake(self, fps: int = 30, total_frames: int = 300,
             impact_times: Optional[List[float]] = None, shake_amp: float = 0.10,
             audit_sightlines: bool = True, strict_sightlines: bool = False,
             sightline_ignore_prefixes: Tuple[str, ...] = ("WorldHorizon", "Floor", "Ground"),
             sightline_report_path=None):
        if not self.shots:
            raise ValueError("CinemaDirectorRig has zero shots added!")

        self.shots.sort(key=lambda s: s["t0"])
        impact_times = impact_times or []

        # Director Craft & Comma-Pacing Self-Check Log
        archetypes = sorted(set(s["kind"] for s in self.shots))
        curves = sorted(set(s["curve"] for s in self.shots))
        total_s = total_frames / float(fps)
        avg_beat_s = total_s / max(1, len(self.shots))
        print(f"[CINEMA_RIG] Baked {len(self.shots)} shots ({total_s:.1f}s, avg={avg_beat_s:.2f}s/beat) | archetypes={archetypes} | curves={curves}")
        if total_s >= 6.0 and avg_beat_s > 2.8:
            print(f"[CINEMA_WARNING] Sluggish sentence-level pacing (avg={avg_beat_s:.2f}s/beat > 2.8s)! Break scripts by COMMA clauses (0.8-2.2s) using add_station_hop()!")
        if len(self.shots) >= 3 and len(archetypes) < 2:
            print("[CINEMA_WARNING] Single camera archetype repeated! Mix station_hop/crane/orbit/rack_focus/dolly_zoom/parallax!")
        if len(self.shots) >= 3 and len(curves) < 2:
            print("[CINEMA_WARNING] Single easing curve repeated! Mix snappy_station_whip / comma_push / ease_in_out_cinema / slow_in_fast_out / fast_in_slow_out!")

        for f in range(1, total_frames + 1):
            t = (f - 1) / float(fps)

            # Find active shot
            active = self.shots[0]
            for s in self.shots:
                if t >= s["t0"]:
                    active = s
            span = max(1e-4, active["t1"] - active["t0"])
            u = clamp01((t - active["t0"]) / span)
            st = active["eval"](u)

            pos = st["pos"].copy()
            tgt = st["tgt"].copy()
            lens = float(st["lens"])
            fstop = float(st["fstop"])
            roll = float(st["roll"])
            focus_dist = float(st["focus_dist"])

            # Subtle physical Steadicam micro-breath (weighty 0.42 Hz float, ZERO jittery wobble)
            if self.breath_amp > 0.0:
                pos.z += math.sin(t * 2.6) * self.breath_amp
                pos.x += math.cos(t * 1.9) * (self.breath_amp * 0.45)

            # Motivated impact micro-punch (tight exponential decay on exact beat hit)
            for it in impact_times:
                dt = t - it
                if 0.0 <= dt < 0.24:
                    dec = math.exp(-dt * 18.0) * shake_amp
                    pos.z += math.cos(dt * 85.0) * dec
                    pos.x += math.sin(dt * 72.0) * dec * 0.65

            mat = look_at_matrix_with_roll(pos, tgt, roll_deg=roll)
            loc, quat, _ = mat.decompose()

            self.cam_obj.location = loc
            self.cam_obj.rotation_quaternion = quat
            self.cam_data.lens = max(14.0, min(135.0, lens))
            self.cam_data.dof.aperture_fstop = max(1.2, min(11.0, fstop))
            self.cam_data.dof.focus_distance = max(0.35, focus_dist)

            self.cam_obj.keyframe_insert(data_path="location", frame=f)
            self.cam_obj.keyframe_insert(data_path="rotation_quaternion", frame=f)
            self.cam_data.keyframe_insert(data_path="lens", frame=f)
            self.cam_data.dof.keyframe_insert(data_path="aperture_fstop", frame=f)
            self.cam_data.dof.keyframe_insert(data_path="focus_distance", frame=f)

        if audit_sightlines:
            self.audit_sightlines(
                fps=fps,
                total_frames=total_frames,
                ignore_prefixes=sightline_ignore_prefixes,
                strict=strict_sightlines,
                report_path=sightline_report_path,
            )

        return self.cam_obj
