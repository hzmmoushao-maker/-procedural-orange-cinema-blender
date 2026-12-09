"""True Film Cinematography Camera Engine (v8.0.0 — Fritsch-Carlson PCHIP One-Take, Hidden-Cut Bridges & Motion Audit).

Replaces sluggish crawls, clipped hero props, and Catmull-Rom overshoot with deterministic film
camera grammar calibrated to high-retention short-form visual storytelling:
  1. FRITSCH-CARLSON MONOTONE CUBIC PCHIP ENGINE (`add_continuous_flight`):
     - Zero overshoot into flat holds, zero stop-start boundary jerks, and 6-channel continuous
       interpolation (`pos`, `tgt`, `lens`, `focus_dist`, `fstop`, `roll`) across story stations.
  2. EXACT CUBIC-BEZIER SPEED GRAPHS + PURE-PYTHON WORD TIMELINE (`WordTimeline`):
     - `ease_in_out_quint`, `snappy_station_whip`, `comma_push`, `ease_in_out_cinema`,
       `slow_in_fast_out`, `fast_in_slow_out`, `dramatic_s_surge`, `weighted_steadicam`.
     - `sanitize_camera_curve()` prevents bounce/overshoot curves from shaking 3D camera rigs.
  3. BOUNDING-BOX AUTO-FRAMING, LIVE TRACKING & 5 EEVEE-NEXT HIDDEN-CUT BRIDGES:
     - `add_frame_subject`, `add_follow_object`, `audit_subject_framing` (scale-aware area floor),
       `add_hidden_cut_bridge` (`mist_card`, `occluder_wipe`, `tilt_black`, `push_into_plane`, `flash_white`),
       `audit_sightlines`, `audit_camera_motion`, `export_manifest`, and `render_approval_stills`.
"""

from bisect import bisect_right
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
from typing import Any, Dict, List, Optional, Tuple, Union

try:
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Matrix, Vector
    HAS_BLENDER = True
except ImportError:
    bpy = None
    world_to_camera_view = None
    HAS_BLENDER = False

    class Vector:
        """Lightweight 3D vector fallback for pure-Python math and unit testing outside Blender."""

        __slots__ = ("x", "y", "z")

        def __init__(self, coords=(0.0, 0.0, 0.0)):
            if isinstance(coords, Vector):
                self.x, self.y, self.z = coords.x, coords.y, coords.z
            else:
                it = list(coords)
                self.x = float(it[0]) if len(it) > 0 else 0.0
                self.y = float(it[1]) if len(it) > 1 else 0.0
                self.z = float(it[2]) if len(it) > 2 else 0.0

        def copy(self) -> "Vector":
            return Vector((self.x, self.y, self.z))

        def __iter__(self):
            yield self.x
            yield self.y
            yield self.z

        def __getitem__(self, idx: int) -> float:
            return (self.x, self.y, self.z)[idx]

        def __add__(self, other: "Vector") -> "Vector":
            o = Vector(other) if not isinstance(other, Vector) else other
            return Vector((self.x + o.x, self.y + o.y, self.z + o.z))

        def __sub__(self, other: "Vector") -> "Vector":
            o = Vector(other) if not isinstance(other, Vector) else other
            return Vector((self.x - o.x, self.y - o.y, self.z - o.z))

        def __neg__(self) -> "Vector":
            return Vector((-self.x, -self.y, -self.z))

        def __mul__(self, scalar: float) -> "Vector":
            s = float(scalar)
            return Vector((self.x * s, self.y * s, self.z * s))

        def __rmul__(self, scalar: float) -> "Vector":
            return self.__mul__(scalar)

        def __truediv__(self, scalar: float) -> "Vector":
            s = float(scalar)
            return Vector((self.x / s, self.y / s, self.z / s))

        def __repr__(self) -> str:
            return f"Vector(({self.x:.4f}, {self.y:.4f}, {self.z:.4f}))"

        @property
        def length(self) -> float:
            return math.sqrt(self.x * self.x + self.y * self.y + self.z * self.z)

        def dot(self, other: "Vector") -> float:
            return self.x * other.x + self.y * other.y + self.z * other.z

        def cross(self, other: "Vector") -> "Vector":
            return Vector((
                self.y * other.z - self.z * other.y,
                self.z * other.x - self.x * other.z,
                self.x * other.y - self.y * other.x,
            ))

        def normalize(self) -> "Vector":
            ln = self.length
            if ln > 1e-12:
                self.x /= ln
                self.y /= ln
                self.z /= ln
            return self

        def normalized(self) -> "Vector":
            ln = self.length
            return Vector((self.x / ln, self.y / ln, self.z / ln)) if ln > 1e-12 else Vector((0.0, 0.0, 0.0))

        def lerp(self, other: "Vector", t: float) -> "Vector":
            o = Vector(other) if not isinstance(other, Vector) else other
            return Vector((
                self.x + (o.x - self.x) * t,
                self.y + (o.y - self.y) * t,
                self.z + (o.z - self.z) * t,
            ))

    Matrix = Any


SHOT_FILL_3D = {
    "EXTREME_WIDE": 0.42,
    "WIDE": 0.56,
    "MEDIUM": 0.70,
    "MEDIUM_CLOSE": 0.80,
    "CLOSEUP": 0.90,
    "EXTREME_CLOSE": 0.98,
}


# ---------------------------------------------------------------------------
# Color & Scalar Math Helpers
# ---------------------------------------------------------------------------
def clamp01(x: float) -> float:
    return 0.0 if x <= 0.0 else (1.0 if x >= 1.0 else x)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def vlerp(a, b, t: float) -> Vector:
    return Vector(a).lerp(Vector(b), t)


def smoothstep(a: float, b: float, x: float) -> float:
    """C1-smooth Hermite step from 0 to 1 over [a, b]."""
    if abs(b - a) < 1e-12:
        return 0.0 if x < a else 1.0
    u = clamp01((x - a) / (b - a))
    return u * u * (3.0 - 2.0 * u)


def _hex_to_lin_rgb(hex_str: str) -> Tuple[float, float, float]:
    h = str(hex_str or "#08090C").strip().lstrip("#")
    if len(h) != 6:
        h = "08090C"
    rgb = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        rgb.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (rgb[0], rgb[1], rgb[2])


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


def cinema_glide(u: float) -> float:
    """v8.3.0 Silky Cinema Glide (0.42, 0.0, 0.30, 1.0): graceful ease-in -> fluid acceleration
    -> velvety long-tail deceleration (v_peak=2.37x, v(0)=0, v(1)=0 — NEVER whips!)."""
    return cubic_bezier_ease(u, 0.42, 0.0, 0.30, 1.0)


def ease_in_out_cinema(u: float) -> float:
    """Symmetric filmic S-curve (0.45, 0.0, 0.55, 1.0, v_peak=1.82x)."""
    return cubic_bezier_ease(u, 0.45, 0.0, 0.55, 1.0)


def ease_slow_to_fast(u: float) -> float:
    """Silky 先慢后快 acceleration (0.50, 0.0, 0.80, 0.54, v(0)=0, v(1)=2.30x) for portal entries."""
    return cubic_bezier_ease(u, 0.50, 0.0, 0.80, 0.54)


def ease_fast_to_slow(u: float) -> float:
    """Silky 先快后慢 deceleration (0.20, 0.46, 0.45, 1.0, v(0)=2.30x, v(1)=0) for emergence/settle."""
    return cubic_bezier_ease(u, 0.20, 0.46, 0.45, 1.0)


def ease_in_out_quint(u: float) -> float:
    """High-inertia S-curve (0.62, 0.0, 0.38, 1.0, v_peak=2.63x) with zero violent whip or overshoot."""
    return cubic_bezier_ease(u, 0.62, 0.0, 0.38, 1.0)


def slow_in_fast_out(u: float) -> float:
    """Deliberate slow lock-on accelerating cleanly through portals/reveals (controlled v(1)=2.30x)."""
    return cubic_bezier_ease(u, 0.50, 0.0, 0.80, 0.54)


def fast_in_slow_out(u: float) -> float:
    """Brisk arrival feathering smoothly into a long-tail deceleration glide (controlled v(0)=2.30x)."""
    return cubic_bezier_ease(u, 0.20, 0.46, 0.38, 1.0)


def dramatic_s_surge(u: float) -> float:
    """Energetic S-curve surge with smooth ease-in/ease-out (v_peak=2.79x, zero harsh snap)."""
    return cubic_bezier_ease(u, 0.60, 0.0, 0.32, 1.0)


def weighted_steadicam(u: float) -> float:
    """Weighted Steadicam dolly curve with natural takeoff and calm settle (v_peak=2.17x)."""
    return cubic_bezier_ease(u, 0.38, 0.0, 0.34, 1.0)


def overshoot_settle(u: float) -> float:
    """Damped spring-settle curve (reserved for props; redirected on camera rigs)."""
    u = clamp01(u)
    if u >= 0.998:
        return 1.0
    base = cubic_bezier_ease(u, 0.20, 0.90, 0.30, 1.0)
    ring = 0.042 * math.exp(-5.2 * u) * math.sin(u * math.pi * 2.2)
    return base + ring


def snappy_station_whip(u: float) -> float:
    """Crisp station transition with smooth acceleration & velvety brake (v_peak=2.82x)."""
    return cubic_bezier_ease(u, 0.56, 0.0, 0.28, 1.0)


def comma_push(u: float) -> float:
    """Clause-paced push with smooth entry and long calm tail (v_peak=2.34x, zero frame-1 pop)."""
    return cubic_bezier_ease(u, 0.28, 0.12, 0.24, 1.0)


def ease_snap_settle(u: float) -> float:
    """v8.3.0 Decisive Smooth-Transit & Lock curve (0.36, 0.0, 0.22, 1.0, v_peak=2.56x, v(0)=0, v(1)=0)."""
    return cubic_bezier_ease(u, 0.36, 0.0, 0.22, 1.0)


SPEED_CURVES = {
    "cinema_glide": cinema_glide,
    "ease_slow_to_fast": ease_slow_to_fast,
    "ease_fast_to_slow": ease_fast_to_slow,
    "snap_settle": ease_snap_settle,
    "ease_in_out_quint": ease_in_out_quint,
    "snappy_station_whip": snappy_station_whip,
    "comma_push": comma_push,
    "ease_in_out_cinema": ease_in_out_cinema,
    "slow_in_fast_out": slow_in_fast_out,
    "fast_in_slow_out": fast_in_slow_out,
    "dramatic_s_surge": dramatic_s_surge,
    "weighted_steadicam": weighted_steadicam,
    "overshoot_settle": overshoot_settle,
    "linear": clamp01,
}


def sanitize_camera_curve(name: str) -> str:
    """Redirect prop bounce curves (`overshoot_settle`, `anticipation_burst`) to `cinema_glide` on camera rigs."""
    n = str(name or "cinema_glide").strip()
    if n in ("overshoot_settle", "anticipation_burst") or n not in SPEED_CURVES:
        return "cinema_glide"
    return n


def eval_curve(name: str, u: float) -> float:
    fn = SPEED_CURVES.get(name, cinema_glide)
    return fn(clamp01(u))


eval_speed_curve = eval_curve


# ---------------------------------------------------------------------------
# Fritsch-Carlson Monotone Cubic Hermite (PCHIP) Interpolation Engine
# ---------------------------------------------------------------------------
def _edge_slope(h0: float, h1: float, d0: float, d1: float) -> float:
    """Shape-preserving three-point endpoint tangent for Fritsch-Carlson PCHIP."""
    if abs(d0) <= 1e-12:
        return 0.0
    d = ((2.0 * h0 + h1) * d0 - h0 * d1) / max(1e-12, h0 + h1)
    if d * d0 <= 0.0:
        return 0.0
    if (d0 * d1 <= 0.0) and (abs(d) > abs(3.0 * d0)):
        return 3.0 * d0
    return d


def fritsch_carlson_tangents(ts: List[float], ys: List[float]) -> List[float]:
    """Compute monotone shape-preserving PCHIP tangents (zero overshoot at holds/extrema)."""
    n = len(ts)
    if n != len(ys):
        raise ValueError(f"fritsch_carlson_tangents length mismatch: {n} vs {len(ys)}")
    if n == 0:
        return []
    if n == 1:
        return [0.0]
    if n == 2:
        h = float(ts[1]) - float(ts[0])
        slope = ((float(ys[1]) - float(ys[0])) / h) if h > 1e-12 else 0.0
        return [slope, slope]

    hs = [float(ts[k + 1]) - float(ts[k]) for k in range(n - 1)]
    ds = [
        ((float(ys[k + 1]) - float(ys[k])) / hs[k]) if hs[k] > 1e-12 else 0.0
        for k in range(n - 1)
    ]

    ms = [0.0] * n
    for k in range(1, n - 1):
        d_prev, d_curr = ds[k - 1], ds[k]
        if abs(d_prev) <= 1e-12 or abs(d_curr) <= 1e-12 or (d_prev * d_curr) <= 0.0:
            ms[k] = 0.0
        else:
            w1 = 2.0 * hs[k] + hs[k - 1]
            w2 = hs[k] + 2.0 * hs[k - 1]
            ms[k] = (w1 + w2) / (w1 / d_prev + w2 / d_curr)

    ms[0] = _edge_slope(hs[0], hs[1], ds[0], ds[1])
    ms[-1] = _edge_slope(hs[-1], hs[-2], ds[-1], ds[-2])
    return ms


def eval_pchip(ts: List[float], ys: List[float], ms: List[float], t: float) -> float:
    """Evaluate a Fritsch-Carlson PCHIP curve at time `t` with exact flat holds and clamped bounds."""
    n = len(ts)
    if n == 0:
        raise ValueError("eval_pchip received empty knot list")
    if n == 1 or t <= ts[0]:
        return float(ys[0])
    if t >= ts[-1]:
        return float(ys[-1])

    idx = bisect_right(ts, t) - 1
    idx = max(0, min(n - 2, idx))

    t0, t1 = float(ts[idx]), float(ts[idx + 1])
    y0, y1 = float(ys[idx]), float(ys[idx + 1])
    m0, m1 = float(ms[idx]), float(ms[idx + 1])

    if abs(y1 - y0) <= 1e-12 and abs(m0) <= 1e-12 and abs(m1) <= 1e-12:
        return y0
    h = t1 - t0
    if h <= 1e-12:
        return y1

    u = (t - t0) / h
    u2 = u * u
    u3 = u2 * u
    h00 = 2.0 * u3 - 3.0 * u2 + 1.0
    h10 = u3 - 2.0 * u2 + u
    h01 = -2.0 * u3 + 3.0 * u2
    h11 = u3 - u2
    val = h00 * y0 + h10 * h * m0 + h01 * y1 + h11 * h * m1
    lo, hi = (y0, y1) if y0 <= y1 else (y1, y0)
    return lo if val < lo else (hi if val > hi else val)


# ---------------------------------------------------------------------------
# Word-Locked Timeline Reader (Matches `engine/word_sync.js` Normalization)
# ---------------------------------------------------------------------------
_WORD_NORM_RE = re.compile(r"[\s，。！？、；：“”‘’\"'.,!?;:\-—–_()（）\[\]【】《》]")


def _norm_word_text(s: str) -> str:
    return _WORD_NORM_RE.sub("", str(s or "").lower())


def _extract_timeline_words(raw: Union[dict, list]) -> List[dict]:
    """Normalize `words`, `timeline`, `segments`, or `chunks` JSON structures into flat word entries."""
    if isinstance(raw, dict):
        if isinstance(raw.get("words"), list):
            return _extract_timeline_words(raw["words"])
        if "timeline" in raw:
            return _extract_timeline_words(raw["timeline"])
        if isinstance(raw.get("segments"), list):
            out: List[dict] = []
            for seg in raw["segments"]:
                seg_words = seg.get("words") if isinstance(seg, dict) else None
                if isinstance(seg_words, list) and seg_words:
                    out.extend(_extract_timeline_words(seg_words))
                elif isinstance(seg, dict):
                    txt = str(seg.get("text", "")).strip()
                    st = float(seg.get("start", 0.0) or 0.0)
                    en = float(seg.get("end", st + 0.5) or (st + 0.5))
                    chars = [c for c in txt if not c.isspace()]
                    n = max(1, len(chars))
                    for idx, ch in enumerate(chars):
                        out.append({
                            "word": ch,
                            "start": st + (en - st) * (idx / float(n)),
                            "end": st + (en - st) * ((idx + 1) / float(n)),
                        })
            return out
        if isinstance(raw.get("chunks"), list):
            return _extract_timeline_words(raw["chunks"])
        return []

    if not isinstance(raw, list):
        return []

    items: List[dict] = []
    for it in raw:
        if not isinstance(it, dict):
            continue
        if isinstance(it.get("words"), list) and "word" not in it:
            items.extend(_extract_timeline_words(it["words"]))
            continue
        txt = str(it.get("word") if it.get("word") is not None else it.get("text", "")).strip()
        if not txt:
            continue
        ts = it.get("timestamp")
        if isinstance(ts, (list, tuple)) and len(ts) >= 2:
            st = float(ts[0] if ts[0] is not None else 0.0)
            en = float(ts[1] if ts[1] is not None else (st + 0.2))
        else:
            st = float(it.get("start", 0.0) or 0.0)
            en = float(it.get("end", st + 0.2) or (st + 0.2))
        items.append({"word": txt, "start": st, "end": en})
    items.sort(key=lambda w: (w["start"], w["end"]))
    return items


class WordTimeline:
    """Pure-Python query helper for ASR word timestamps (`word_timeline.json`)."""

    def __init__(self, data: Union[dict, list]):
        self.words: List[dict] = _extract_timeline_words(data)

    def __len__(self) -> int:
        return len(self.words)

    @property
    def duration(self) -> float:
        return max((float(w["end"]) for w in self.words), default=0.0)

    def at(
        self,
        phrase: str,
        after: float = 0.0,
        before: float = 1e9,
        occurrence: int = 0,
        fallback: Optional[float] = None,
    ) -> dict:
        q = _norm_word_text(phrase)
        if q and self.words:
            filtered = []
            for w in self.words:
                ws = float(w.get("start", 0.0))
                if ws + 0.05 < after or ws - 0.05 > before:
                    continue
                wn = _norm_word_text(w.get("word", w.get("text", "")))
                if not wn:
                    continue
                filtered.append({
                    "n": wn,
                    "start": ws,
                    "end": float(w.get("end", ws + 0.2)),
                })

            joined_chars: List[str] = []
            char_to_word: List[int] = []
            for w_idx, fw in enumerate(filtered):
                for ch in fw["n"]:
                    joined_chars.append(ch)
                    char_to_word.append(w_idx)
            joined = "".join(joined_chars)

            search_from = 0
            hits = 0
            while search_from < len(joined):
                pos = joined.find(q, search_from)
                if pos < 0:
                    break
                w_start = filtered[char_to_word[pos]]
                w_end = filtered[char_to_word[min(len(char_to_word) - 1, pos + len(q) - 1)]]
                if hits == int(occurrence):
                    return {
                        "start": float(w_start["start"]),
                        "end": float(w_end["end"]),
                        "text": phrase,
                        "matched": True,
                    }
                hits += 1
                search_from = pos + 1

        fb = float(fallback) if fallback is not None else 0.0
        return {
            "start": fb,
            "end": fb + 0.5,
            "text": phrase,
            "matched": False,
        }

    def start(
        self,
        phrase: str,
        after: float = 0.0,
        before: float = 1e9,
        fallback: Optional[float] = None,
        occurrence: int = 0,
    ) -> float:
        return float(self.at(phrase, after=after, before=before, occurrence=occurrence, fallback=fallback)["start"])

    def end(
        self,
        phrase: str,
        after: float = 0.0,
        before: float = 1e9,
        fallback: Optional[float] = None,
        occurrence: int = 0,
    ) -> float:
        return float(self.at(phrase, after=after, before=before, occurrence=occurrence, fallback=fallback)["end"])


def load_word_timeline(path: Union[str, Path]) -> WordTimeline:
    """Load `word_timeline.json` (or `word_timeline.js`) into a `WordTimeline`."""
    p = Path(path)
    text = p.read_text(encoding="utf-8").strip()
    if p.suffix.lower() == ".js" or text.startswith("//") or "WORD_TIMELINE" in text[:120]:
        idx = text.find("{")
        ridx = text.rfind("}")
        if idx >= 0 and ridx > idx:
            text = text[idx:ridx + 1]
    return WordTimeline(json.loads(text))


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
    """Build a continuous, film-grade 3D camera choreography using Fritsch-Carlson PCHIP splines,
    exact Cubic-Bezier speed graphs, independent Optical Rack Focus, Polar Orbits,
    Hitchcock Vertigo Dolly-Zoom, and 5 EEVEE-Next Hidden-Cut Bridges."""

    def __init__(self, name: str = "CinemaDirectorCam", dof_fstop: float = 2.2,
                 use_dof: bool = True, breath_amp: float = 0.0):
        if not HAS_BLENDER:
            raise RuntimeError("CinemaDirectorRig requires Blender (bpy) to construct scene cameras.")
        scene = bpy.context.scene
        cam_data = bpy.data.cameras.new(name)
        cam_data.clip_start = 0.08
        cam_data.clip_end = 1500.0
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
        self.breath_amp = float(breath_amp)
        self.shots: List[dict] = []
        self._last_state: Optional[dict] = None
        self.sightline_issues: List[dict] = []
        self.framed_subjects: List[dict] = []
        self.framing_issues: List[dict] = []
        self.cut_events: List[dict] = []
        self.motion_issues: List[dict] = []
        self._baked_samples: List[dict] = []
        self._last_impact_times: List[float] = []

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

    @staticmethod
    def _blend_from_prev_state(prev_st: Optional[dict], cur_st: dict, u: float,
                               blend_u_end: float) -> dict:
        if prev_st is None or blend_u_end <= 1e-6 or u >= blend_u_end:
            return cur_st
        w = smoothstep(0.0, blend_u_end, u)
        return {
            "pos": vlerp(prev_st["pos"], cur_st["pos"], w),
            "tgt": vlerp(prev_st["tgt"], cur_st["tgt"], w),
            "lens": lerp(float(prev_st["lens"]), float(cur_st["lens"]), w),
            "fstop": lerp(float(prev_st["fstop"]), float(cur_st["fstop"]), w),
            "roll": lerp(float(prev_st["roll"]), float(cur_st["roll"]), w),
            "focus_dist": lerp(float(prev_st["focus_dist"]), float(cur_st["focus_dist"]), w),
        }

    def _register_shot(self, kind: str, t0: float, t1: float, curve: str, eval_fn, **extra):
        clean_curve = sanitize_camera_curve(curve)
        shot_rec = {
            "kind": kind,
            "t0": float(t0),
            "t1": float(t1),
            "curve": clean_curve,
            "eval": eval_fn,
            "prev_kind": self.shots[-1]["kind"] if self.shots else None,
        }
        shot_rec.update(extra)
        self.shots.append(shot_rec)
        # Cache exact end-state so the next shot chains seamlessly with ZERO position teleport!
        self._last_state = eval_fn(1.0)
        return self

    # ------------------------------------------------------------------
    # ARCHETYPE 1: Optical Rack-Focus Steadicam Drift
    # ------------------------------------------------------------------
    def add_rack_focus_drift(
        self, t0: float, t1: float,
        pos0=None, pos1=None, tgt0=None, tgt1=None,
        focus_dist0: float = 2.6, focus_dist1: float = 6.8,
        lens0: Optional[float] = None, lens1: float = 44.0,
        fstop: float = 1.8, roll0: Optional[float] = None, roll1: float = 0.0,
        arc_mid=None, curve: str = "ease_in_out_cinema",
    ):
        """Silky low-speed Steadicam glide while shallow optical focus racks smoothly
        from foreground prop (`focus_dist0`) -> midground/background hero (`focus_dist1`)."""
        clean_curve = sanitize_camera_curve(curve)
        dp, dt, dl, df, dr, _ = self._default_start(
            pos0 or (0, -5, 2), tgt0 or (0, 2, 2),
            50.0 if lens0 is None else lens0,
            fstop,
            0.0 if roll0 is None else roll0,
        )
        p0 = Vector(pos0) if pos0 is not None else dp
        p2 = Vector(pos1) if pos1 is not None else p0 + Vector((0.8, 0.4, 0.2))
        p1 = Vector(arc_mid) if arc_mid is not None else (p0 + p2) * 0.5
        g0 = Vector(tgt0) if tgt0 is not None else dt
        g1 = Vector(tgt1) if tgt1 is not None else g0
        l0 = float(lens0) if lens0 is not None else dl
        r0 = float(roll0) if roll0 is not None else dr

        def _eval(u: float) -> dict:
            e = eval_curve(clean_curve, u)
            ef = eval_curve("ease_in_out_cinema", clamp01((u - 0.12) / 0.78))
            pos = quad_bezier_3d(p0, p1, p2, e)
            tgt = vlerp(g0, g1, e)
            return {
                "pos": pos, "tgt": tgt,
                "lens": lerp(l0, lens1, e),
                "fstop": float(fstop),
                "roll": lerp(r0, roll1, e),
                "focus_dist": lerp(focus_dist0, focus_dist1, ef),
            }

        return self._register_shot("rack_focus_drift", t0, t1, clean_curve, _eval)

    # ------------------------------------------------------------------
    # ARCHETYPE 2: True Polar/Spherical Cinema Orbit Arc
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
        blend_from_prev_s: float = 0.0,
    ):
        """True spherical circular/spiral camera orbit around `center`."""
        clean_curve = sanitize_camera_curve(curve)
        c0 = Vector(center)
        c1 = Vector(center_end) if center_end is not None else c0
        prev_st = self._last_state
        r_start = prev_st["roll"] if prev_st else 0.0
        dur = max(1e-4, float(t1) - float(t0))
        blend_u_end = clamp01(float(blend_from_prev_s) / dur) if blend_from_prev_s > 0.0 else 0.0

        def _eval(u: float) -> dict:
            e = eval_curve(clean_curve, u)
            c = vlerp(c0, c1, e)
            rad = lerp(r0, r1, e)
            az = lerp(az0_deg, az1_deg, e)
            el = lerp(el0_deg, el1_deg, e)
            pos = c + spherical_offset(rad, az, el)
            roll = lerp(r_start, roll_end_deg, e) + bank_deg * math.sin(e * math.pi)
            cur = {
                "pos": pos, "tgt": c,
                "lens": lerp(lens0, lens1, e),
                "fstop": lerp(fstop0, fstop1, e),
                "roll": roll,
                "focus_dist": max(0.5, (c - pos).length),
            }
            return self._blend_from_prev_state(prev_st, cur, u, blend_u_end)

        return self._register_shot("orbit_arc", t0, t1, clean_curve, _eval)

    # ------------------------------------------------------------------
    # ARCHETYPE 3: 3D Bezier Jib Crane Reveal
    # ------------------------------------------------------------------
    def add_crane_reveal(
        self, t0: float, t1: float,
        pos1, tgt1,
        pos0=None, tgt0=None, ctrl_pos=None,
        lens0: Optional[float] = None, lens1: float = 30.0,
        fstop0: float = 2.2, fstop1: float = 2.8,
        bank_deg: float = 0.0, roll_end_deg: float = 0.0,
        curve: str = "ease_in_out_cinema",
        blend_from_prev_s: float = 0.0,
    ):
        """Curved 3D Technocrane sweep rising/pulling smoothly into an architectural reveal."""
        clean_curve = sanitize_camera_curve(curve)
        prev_st = self._last_state
        dp, dt, dl, df, dr, _ = self._default_start(pos0 or (0, -6, 2), tgt0 or (0, 6, 2), lens0 or 38.0, fstop0)
        p0 = Vector(pos0) if pos0 is not None else dp
        p2 = Vector(pos1)
        p1 = Vector(ctrl_pos) if ctrl_pos is not None else (p0 + p2) * 0.5 + Vector((0.0, 0.0, 1.8))
        g0 = Vector(tgt0) if tgt0 is not None else dt
        g1 = Vector(tgt1)
        l0 = float(lens0) if lens0 is not None else dl
        dur = max(1e-4, float(t1) - float(t0))
        blend_u_end = clamp01(float(blend_from_prev_s) / dur) if blend_from_prev_s > 0.0 else 0.0

        def _eval(u: float) -> dict:
            e = eval_curve(clean_curve, u)
            pos = quad_bezier_3d(p0, p1, p2, e)
            tgt = vlerp(g0, g1, e)
            roll = lerp(dr, roll_end_deg, e) + bank_deg * math.sin(e * math.pi)
            cur = {
                "pos": pos, "tgt": tgt,
                "lens": lerp(l0, lens1, e),
                "fstop": lerp(fstop0, fstop1, e),
                "roll": roll,
                "focus_dist": max(0.5, (tgt - pos).length),
            }
            return self._blend_from_prev_state(prev_st, cur, u, blend_u_end)

        return self._register_shot("crane_reveal", t0, t1, clean_curve, _eval)

    # ------------------------------------------------------------------
    # ARCHETYPE 4: Steadicam Parallax Gallery Glide
    # ------------------------------------------------------------------
    def add_steadicam_parallax(
        self, t0: float, t1: float,
        pos1, pos2, tgt1,
        pos0=None, tgt0=None, tgt_ctrl=None,
        lens0: Optional[float] = None, lens1: float = 34.0,
        fstop0: float = 2.2, fstop1: float = 2.0,
        bank_deg: float = 0.0, roll_end_deg: float = 0.0,
        focus_dist0: Optional[float] = None, focus_dist1: Optional[float] = None,
        curve: str = "weighted_steadicam",
        blend_from_prev_s: float = 0.0,
    ):
        """Continuous curved 3D Bezier glide passing foreground props for optical parallax."""
        clean_curve = sanitize_camera_curve(curve)
        prev_st = self._last_state
        dp, dt, dl, df, dr, dfoc = self._default_start(pos0 or (0, 0, 2), tgt0 or (0, 8, 2), lens0 or 32.0, fstop0)
        p0 = Vector(pos0) if pos0 is not None else dp
        p1 = Vector(pos1)
        p2 = Vector(pos2)
        g0 = Vector(tgt0) if tgt0 is not None else dt
        g2 = Vector(tgt1)
        g1 = Vector(tgt_ctrl) if tgt_ctrl is not None else (g0 + g2) * 0.5
        l0 = float(lens0) if lens0 is not None else dl
        dur = max(1e-4, float(t1) - float(t0))
        blend_u_end = clamp01(float(blend_from_prev_s) / dur) if blend_from_prev_s > 0.0 else 0.0

        def _eval(u: float) -> dict:
            e = eval_curve(clean_curve, u)
            pos = quad_bezier_3d(p0, p1, p2, e)
            tgt = quad_bezier_3d(g0, g1, g2, e)
            roll = lerp(dr, roll_end_deg, e) + bank_deg * math.sin(e * math.pi)
            auto_d = max(0.5, (tgt - pos).length)
            fd = lerp(focus_dist0, focus_dist1, e) if (focus_dist0 is not None and focus_dist1 is not None) else auto_d
            cur = {
                "pos": pos, "tgt": tgt,
                "lens": lerp(l0, lens1, e),
                "fstop": lerp(fstop0, fstop1, e),
                "roll": roll,
                "focus_dist": fd,
            }
            return self._blend_from_prev_state(prev_st, cur, u, blend_u_end)

        return self._register_shot("steadicam_parallax", t0, t1, clean_curve, _eval)

    # ------------------------------------------------------------------
    # ARCHETYPE 5: REAL HITCHCOCK VERTIGO DOLLY-ZOOM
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
        """True physical Vertigo Dolly-Zoom preserving hero scale while perspective compresses."""
        clean_curve = sanitize_camera_curve(curve)
        tgt = Vector(hero_target)
        axis = Vector(start_dir_vec).normalized()
        r_start = self._last_state["roll"] if self._last_state else 0.0

        def _eval(u: float) -> dict:
            e = eval_curve(clean_curve, u)
            dist = lerp(dist0, dist1, e)
            pos = tgt + axis * dist
            lens = base_lens * (dist / max(0.5, dist0))
            roll = lerp(r_start, dutch_roll_deg, eval_curve("ease_in_out_cinema", u))
            return {
                "pos": pos, "tgt": tgt,
                "lens": lens,
                "fstop": float(fstop),
                "roll": roll,
                "focus_dist": max(0.5, dist),
            }

        return self._register_shot("dolly_zoom", t0, t1, clean_curve, _eval, is_monotonic=True)

    # ------------------------------------------------------------------
    # ARCHETYPE 6: Slow-In Fast-Out Portal Plunge
    # ------------------------------------------------------------------
    def add_portal_plunge(
        self, t0: float, t1: float,
        through_pos, look_far,
        pos0=None, tgt0=None,
        lens0: Optional[float] = None, lens1: float = 24.0,
        fstop: float = 2.4, roll_end_deg: float = 0.0,
        curve: str = "slow_in_fast_out",
    ):
        """Deliberate slow lock-on smoothly accelerating through a 3D portal opening."""
        clean_curve = sanitize_camera_curve(curve)
        dp, dt, dl, df, dr, _ = self._default_start(pos0 or (0, 0, 2.5), tgt0 or (0, 10, 2.5), lens0 or 36.0, fstop)
        p0 = Vector(pos0) if pos0 is not None else dp
        p1 = Vector(through_pos)
        g0 = Vector(tgt0) if tgt0 is not None else dt
        g1 = Vector(look_far)
        l0 = float(lens0) if lens0 is not None else dl

        def _eval(u: float) -> dict:
            e = eval_curve(clean_curve, u)
            pos = vlerp(p0, p1, e)
            et = eval_curve("ease_in_out_cinema", clamp01(u * 1.35))
            tgt = vlerp(g0, g1, et)
            return {
                "pos": pos, "tgt": tgt,
                "lens": lerp(l0, lens1, e),
                "fstop": float(fstop),
                "roll": lerp(dr, roll_end_deg, et),
                "focus_dist": max(0.5, (tgt - pos).length),
            }

        return self._register_shot("portal_plunge", t0, t1, clean_curve, _eval, is_monotonic=True)

    # ------------------------------------------------------------------
    # ARCHETYPE 7: Fast-In Slow-Out Portal Emergence
    # ------------------------------------------------------------------
    def add_match_emergence(
        self, t0: float, t1: float,
        portal_pos, settle_pos, tgt0, tgt1,
        ctrl_pos=None, lens0: float = 22.0, lens1: float = 30.0,
        fstop0: float = 2.6, fstop1: float = 2.5,
        bank_deg: float = 0.0, roll_end_deg: float = 0.0,
        curve: str = "fast_in_slow_out",
    ):
        """Emerges fast at matching portal velocity, then feathers into a long-tail deceleration."""
        clean_curve = sanitize_camera_curve(curve)
        p0 = Vector(portal_pos)
        p2 = Vector(settle_pos)
        p1 = Vector(ctrl_pos) if ctrl_pos is not None else (p0 + p2) * 0.5 + Vector((0.0, 0.0, 0.8))
        g0 = Vector(tgt0)
        g1 = Vector(tgt1)

        def _eval(u: float) -> dict:
            e = eval_curve(clean_curve, u)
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

        return self._register_shot("match_emergence", t0, t1, clean_curve, _eval)

    # ------------------------------------------------------------------
    # ARCHETYPE 8: Station-to-Station Hop (Straight Chord Default)
    # ------------------------------------------------------------------
    def add_station_hop(
        self, t_move0: float, t_move1: float, t_hold_end: float,
        pos_station, tgt_station,
        drift_pos_delta=(0.0, 0.0, 0.0), drift_tgt_delta=(0.0, 0.0, 0.0),
        pos0=None, tgt0=None, arc_ctrl=None, arc_lift: float = 0.0,
        lens_station: float = 42.0, lens_hold_end: Optional[float] = None,
        fstop: float = 2.0, bank_deg: float = 0.0, roll_end_deg: float = 0.0,
        focus_dist0: Optional[float] = None, focus_dist1: Optional[float] = None,
        move_curve: str = "snappy_station_whip", hold_curve: str = "comma_push",
    ):
        """Station transition + calm hold with zero forced lateral/vertical wobble."""
        clean_move_curve = sanitize_camera_curve(move_curve)
        clean_hold_curve = sanitize_camera_curve(hold_curve)
        dp, dt, dl, df, dr, _ = self._default_start(pos0 or (0, -6, 2), tgt0 or (0, 2, 2), lens_station, fstop)
        p0 = Vector(pos0) if pos0 is not None else dp
        p_st = Vector(pos_station)
        has_arc = (arc_ctrl is not None) or (abs(float(arc_lift)) > 1e-6)
        if arc_ctrl is not None:
            p_ctrl = Vector(arc_ctrl)
        elif abs(float(arc_lift)) > 1e-6:
            p_ctrl = (p0 + p_st) * 0.5 + Vector((0.0, 0.0, float(arc_lift)))
        else:
            p_ctrl = (p0 + p_st) * 0.5
        g0 = Vector(tgt0) if tgt0 is not None else dt
        g_st = Vector(tgt_station)
        l0 = dl

        def _eval_move(u: float) -> dict:
            e = eval_curve(clean_move_curve, u)
            pos = quad_bezier_3d(p0, p_ctrl, p_st, e) if has_arc else vlerp(p0, p_st, e)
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

        self._register_shot(
            "station_hop_move", t_move0, t_move1, clean_move_curve, _eval_move,
            is_monotonic=(not has_arc),
        )

        if t_hold_end > t_move1 + 0.02:
            p_end = p_st + Vector(drift_pos_delta)
            g_end = g_st + Vector(drift_tgt_delta)
            l_end = float(lens_hold_end) if lens_hold_end is not None else float(lens_station)

            def _eval_hold(u: float) -> dict:
                e = eval_curve(clean_hold_curve, u)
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

            self._register_shot(
                "station_hop_hold", t_move1, t_hold_end, clean_hold_curve, _eval_hold,
                is_monotonic=True,
            )
        return self

    # ------------------------------------------------------------------
    # ARCHETYPE 9: Continuous Dolly Along Row / Timeline
    # ------------------------------------------------------------------
    def add_dolly_along_row(
        self, t0: float, t1: float,
        pos_start, pos_end, tgt_start, tgt_end,
        lens: float = 46.0, fstop: float = 1.9, roll_deg: float = 0.0,
        curve: str = "comma_push",
        blend_from_prev_s: float = 0.0,
    ):
        """Glides cleanly along a sequence of props or cards with optical parallax shear."""
        clean_curve = sanitize_camera_curve(curve)
        prev_st = self._last_state
        p0, p1 = Vector(pos_start), Vector(pos_end)
        g0, g1 = Vector(tgt_start), Vector(tgt_end)
        dur = max(1e-4, float(t1) - float(t0))
        blend_u_end = clamp01(float(blend_from_prev_s) / dur) if blend_from_prev_s > 0.0 else 0.0

        def _eval(u: float) -> dict:
            e = eval_curve(clean_curve, u)
            pos = vlerp(p0, p1, e)
            tgt = vlerp(g0, g1, e)
            cur = {
                "pos": pos, "tgt": tgt,
                "lens": float(lens),
                "fstop": float(fstop),
                "roll": float(roll_deg),
                "focus_dist": max(0.5, (tgt - pos).length),
            }
            return self._blend_from_prev_state(prev_st, cur, u, blend_u_end)

        return self._register_shot("dolly_along_row", t0, t1, clean_curve, _eval, is_monotonic=True)

    # ------------------------------------------------------------------
    # ARCHETYPE 10: Bounding-Box Auto-Framing (`add_frame_subject`)
    # ------------------------------------------------------------------
    def _resolve_subject_names(self, subject) -> List[str]:
        items = subject if isinstance(subject, (list, tuple)) else [subject]
        names: List[str] = []
        for it in items:
            if isinstance(it, str):
                if it in bpy.data.objects:
                    names.append(it)
                else:
                    raise KeyError(f"CinemaDirectorRig: 3D subject '{it}' not found in bpy.data.objects")
            elif hasattr(it, "name"):
                names.append(it.name)
        if not names:
            raise ValueError("CinemaDirectorRig: empty subject passed to framing helper")
        return names

    def _eval_subject_bbox(self, names: List[str], frame: Optional[int] = None) -> Tuple[Vector, Vector, List[Vector]]:
        scene = bpy.context.scene
        prev_frame = scene.frame_current
        if frame is not None:
            scene.frame_set(int(frame))
        depsgraph = bpy.context.evaluated_depsgraph_get()
        corners: List[Vector] = []
        for nm in names:
            obj = bpy.data.objects.get(nm)
            if obj is None:
                continue
            eval_obj = obj.evaluated_get(depsgraph)
            mw = eval_obj.matrix_world
            if getattr(eval_obj, "bound_box", None):
                for c in eval_obj.bound_box:
                    corners.append(mw @ Vector(c))
            else:
                corners.append(mw.translation.copy())
        if frame is not None:
            scene.frame_set(prev_frame)
        if not corners:
            return Vector((0.0, 0.0, 0.0)), Vector((1.0, 1.0, 1.0)), []
        xs = [p.x for p in corners]
        ys = [p.y for p in corners]
        zs = [p.z for p in corners]
        lo = Vector((min(xs), min(ys), min(zs)))
        hi = Vector((max(xs), max(ys), max(zs)))
        return (lo + hi) * 0.5, (hi - lo), corners

    def _compute_framed_pose(
        self,
        center: Vector,
        size: Vector,
        shot_size: str = "MEDIUM_CLOSE",
        az_deg: float = 0.0,
        el_deg: float = 10.0,
        lens: float = 44.0,
        subtitle_safe_v: float = 0.18,
    ) -> Tuple[Vector, Vector]:
        """Compute exact pinhole camera `(pos, tgt)` framing `(center, size)` cleanly above subtitles."""
        fill = SHOT_FILL_3D.get(str(shot_size).upper(), 0.70)
        sensor_w = float(self.cam_data.sensor_width or 36.0)
        sensor_h = sensor_w / (16.0 / 9.0)
        az = math.radians(az_deg)
        el = math.radians(el_deg)

        w_proj = abs(size.x * math.cos(az)) + abs(size.y * math.sin(az))
        depth_proj = abs(size.x * math.sin(az)) + abs(size.y * math.cos(az))
        h_proj = size.z * math.cos(el) + depth_proj * math.sin(abs(el))

        usable_h = max(0.45, 1.0 - subtitle_safe_v - 0.10)
        usable_w = 0.88
        d_v = (max(0.25, h_proj) / (fill * usable_h)) * (lens / sensor_h)
        d_h = (max(0.25, w_proj) / (fill * usable_w)) * (lens / sensor_w)
        dist = max(1.15, d_v, d_h) + depth_proj * 0.36

        v_center = 0.50 + 0.5 * max(0.0, subtitle_safe_v - 0.04)
        half_h_at_d = 0.5 * dist * (sensor_h / lens)
        z_shift = (v_center - 0.50) * 2.0 * half_h_at_d
        tgt = Vector((center.x, center.y, center.z - z_shift))
        pos = tgt + spherical_offset(dist, az_deg, el_deg)
        return pos, tgt

    def add_frame_subject(
        self,
        t_move0: float,
        t_move1: float,
        subject,
        t_hold_end: Optional[float] = None,
        shot_size: str = "MEDIUM_CLOSE",
        az_deg: float = 0.0,
        el_deg: float = 10.0,
        lens: float = 44.0,
        lens_hold_end: Optional[float] = None,
        fstop: float = 2.0,
        subtitle_safe_v: float = 0.18,
        drift_az_deg: float = 0.0,
        drift_dist_scale: float = 1.0,
        bank_deg: float = 0.0,
        move_curve: str = "ease_in_out_quint",
        hold_curve: str = "comma_push",
        fps: int = 30,
        eval_frame: Optional[int] = None,
    ):
        """Auto-frame any 3D hero object from its evaluated world-space bounding box."""
        names = self._resolve_subject_names(subject)
        sample_f = eval_frame if eval_frame is not None else max(1, int(round(t_move1 * fps)) + 1)
        center, size, _ = self._eval_subject_bbox(names, frame=sample_f)
        pos_st, tgt_st = self._compute_framed_pose(
            center, size, shot_size=shot_size, az_deg=az_deg, el_deg=el_deg,
            lens=lens, subtitle_safe_v=subtitle_safe_v,
        )
        end_t = float(t_hold_end) if (t_hold_end is not None and t_hold_end > t_move1 + 0.02) else float(t_move1)

        if abs(float(drift_az_deg)) < 1e-6 and abs(float(drift_dist_scale) - 1.0) < 1e-6:
            drift_delta = Vector((0.0, 0.0, 0.0))
        else:
            rel = pos_st - tgt_st
            dist0 = max(1.0, rel.length)
            pos_hold_end = tgt_st + spherical_offset(dist0 * drift_dist_scale, az_deg + drift_az_deg, el_deg)
            drift_delta = pos_hold_end - pos_st

        self.add_station_hop(
            t_move0, t_move1, end_t,
            pos_station=pos_st,
            tgt_station=tgt_st,
            drift_pos_delta=drift_delta,
            lens_station=lens,
            lens_hold_end=lens if lens_hold_end is None else float(lens_hold_end),
            fstop=fstop,
            bank_deg=bank_deg,
            move_curve=move_curve,
            hold_curve=hold_curve,
        )
        self.framed_subjects.append({
            "t0": float(t_move1),
            "t1": end_t,
            "names": names,
            "shot_size": shot_size,
            "subtitle_safe_v": subtitle_safe_v,
        })
        return self

    # ------------------------------------------------------------------
    # ARCHETYPE 11: Dynamic Frame-by-Frame Object Tracker
    # ------------------------------------------------------------------
    def add_follow_object(
        self,
        t0: float,
        t1: float,
        subject,
        shot_size: str = "MEDIUM_CLOSE",
        az0_deg: float = 0.0,
        az1_deg: float = 12.0,
        el0_deg: float = 14.0,
        el1_deg: float = 10.0,
        lens0: float = 42.0,
        lens1: float = 48.0,
        fstop: float = 1.9,
        subtitle_safe_v: float = 0.18,
        roll_deg: float = 0.0,
        curve: str = "comma_push",
        fps: int = 30,
    ):
        """Continuously tracks a moving 3D hero object frame-by-frame with C1 smoothstep entry blend."""
        clean_curve = sanitize_camera_curve(curve)
        names = self._resolve_subject_names(subject)
        prev_st = self._last_state

        def _eval(u: float, frame: Optional[int] = None) -> dict:
            e = eval_curve(clean_curve, u)
            f_eval = frame if frame is not None else max(1, int(round(lerp(t0, t1, u) * fps)) + 1)
            center, size, _ = self._eval_subject_bbox(names, frame=f_eval)
            az = lerp(az0_deg, az1_deg, e)
            el = lerp(el0_deg, el1_deg, e)
            lens = lerp(lens0, lens1, e)
            pos_track, tgt_track = self._compute_framed_pose(
                center, size, shot_size=shot_size, az_deg=az, el_deg=el,
                lens=lens, subtitle_safe_v=subtitle_safe_v,
            )
            cur = {
                "pos": pos_track,
                "tgt": tgt_track,
                "lens": float(lens),
                "fstop": float(fstop),
                "roll": float(roll_deg) * math.sin(e * math.pi),
                "focus_dist": max(0.5, (center - pos_track).length),
            }
            return self._blend_from_prev_state(prev_st, cur, u, 0.28)

        self.shots.append({
            "kind": "follow_object",
            "t0": float(t0),
            "t1": float(t1),
            "curve": clean_curve,
            "eval": _eval,
            "dynamic_frame": True,
            "prev_kind": self.shots[-1]["kind"] if self.shots else None,
        })
        self._last_state = _eval(1.0, frame=max(1, int(round(t1 * fps)) + 1))
        self.framed_subjects.append({
            "t0": float(lerp(t0, t1, 0.25)),
            "t1": float(t1),
            "names": names,
            "shot_size": shot_size,
            "subtitle_safe_v": subtitle_safe_v,
        })
        return self

    # ------------------------------------------------------------------
    # ARCHETYPE 12 (v8.0.0): Fritsch-Carlson PCHIP Continuous One-Take Flight
    # ------------------------------------------------------------------
    def add_continuous_flight(
        self,
        waypoints: List[dict],
        fps: int = 30,
        default_lens: float = 44.0,
        default_fstop: float = 2.0,
        default_curve: str = "ease_in_out_cinema",
    ):
        """Build a 6-channel (pos, tgt, lens, focus_dist, fstop, roll) Fritsch-Carlson PCHIP
        continuous camera flight across arbitrary waypoints with mathematically zero overshoot.
        v8.2.0: Uses filmic `ease_in_out_cinema` by default (with per-waypoint `curve` support for
        `snap_settle`, `snappy_station_whip`, `comma_push`, `dramatic_s_surge`, `pchip`, etc.)."""
        if not waypoints:
            raise ValueError("add_continuous_flight requires at least one waypoint")

        def_curve_norm = "pchip" if str(default_curve or "").lower() == "pchip" else sanitize_camera_curve(default_curve)

        knots: List[dict] = []
        for idx, wp in enumerate(waypoints):
            t_wp = float(wp["t"])
            if knots and t_wp < knots[-1]["t"] - 1e-6:
                raise ValueError(
                    f"add_continuous_flight waypoints must be chronological: "
                    f"wp[{idx}].t={t_wp} < prev={knots[-1]['t']}"
                )
            lens = float(wp.get("lens", default_lens))
            fstop = float(wp.get("fstop", default_fstop))
            roll = float(wp.get("roll", 0.0))
            wp_curve_raw = wp.get("curve", def_curve_norm)
            wp_curve = "pchip" if str(wp_curve_raw or "").lower() == "pchip" else sanitize_camera_curve(str(wp_curve_raw))
            allow_slow = bool(wp.get("allow_slow_reveal", False))

            if "subject" in wp and wp["subject"] is not None:
                names = self._resolve_subject_names(wp["subject"])
                eval_f = wp.get("eval_frame")
                sample_f = int(eval_f) if eval_f is not None else max(1, int(round(t_wp * fps)) + 1)
                center, size, _ = self._eval_subject_bbox(names, frame=sample_f)
                shot_size = wp.get("shot_size", "MEDIUM_CLOSE")
                az_deg = float(wp.get("az_deg", 0.0))
                el_deg = float(wp.get("el_deg", 10.0))
                sub_safe = float(wp.get("subtitle_safe_v", 0.18))
                pos_auto, tgt_auto = self._compute_framed_pose(
                    center, size, shot_size=shot_size, az_deg=az_deg, el_deg=el_deg,
                    lens=lens, subtitle_safe_v=sub_safe,
                )
                pos = Vector(wp["pos"]) if wp.get("pos") is not None else pos_auto
                tgt = Vector(wp["tgt"]) if wp.get("tgt") is not None else tgt_auto
                t_hold = wp.get("hold_until")
                hold_end = float(t_hold) if (t_hold is not None and float(t_hold) > t_wp + 1e-4) else t_wp
                self.framed_subjects.append({
                    "t0": t_wp,
                    "t1": hold_end,
                    "names": names,
                    "shot_size": shot_size,
                    "subtitle_safe_v": sub_safe,
                })
            else:
                if wp.get("pos") is not None:
                    pos = Vector(wp["pos"])
                elif idx == 0 and self._last_state is not None:
                    pos = self._last_state["pos"].copy()
                else:
                    raise KeyError(f"Waypoint #{idx} requires either 'subject' or explicit 'pos'")

                if wp.get("tgt") is not None:
                    tgt = Vector(wp["tgt"])
                elif idx == 0 and self._last_state is not None:
                    tgt = self._last_state["tgt"].copy()
                else:
                    raise KeyError(f"Waypoint #{idx} requires either 'subject' or explicit 'tgt'")

            focus_dist = (
                float(wp["focus_dist"])
                if wp.get("focus_dist") is not None
                else max(0.5, (tgt - pos).length)
            )
            st = {
                "t": t_wp,
                "pos": pos,
                "tgt": tgt,
                "lens": lens,
                "focus_dist": focus_dist,
                "fstop": fstop,
                "roll": roll,
                "curve": wp_curve,
                "allow_slow_reveal": allow_slow,
                "is_hold_end": False,
            }

            if knots and abs(t_wp - knots[-1]["t"]) <= 1e-6:
                t_wp = knots[-1]["t"] + 1e-4
                st["t"] = t_wp
            knots.append(st)

            hold_until = wp.get("hold_until")
            if hold_until is not None and float(hold_until) > t_wp + 1e-4:
                hold_st = dict(st)
                hold_st["pos"] = pos.copy()
                hold_st["tgt"] = tgt.copy()
                hold_st["t"] = float(hold_until)
                hold_st["curve"] = "pchip"
                hold_st["is_hold_end"] = True
                knots.append(hold_st)

        if len(knots) == 1:
            end_st = dict(knots[0])
            end_st["pos"] = knots[0]["pos"].copy()
            end_st["tgt"] = knots[0]["tgt"].copy()
            end_st["t"] = knots[0]["t"] + 0.04
            end_st["curve"] = "pchip"
            end_st["is_hold_end"] = True
            knots.append(end_st)

        ts = [k["t"] for k in knots]
        channels = {
            "px": [k["pos"].x for k in knots],
            "py": [k["pos"].y for k in knots],
            "pz": [k["pos"].z for k in knots],
            "tx": [k["tgt"].x for k in knots],
            "ty": [k["tgt"].y for k in knots],
            "tz": [k["tgt"].z for k in knots],
            "lens": [k["lens"] for k in knots],
            "focus_dist": [k["focus_dist"] for k in knots],
            "fstop": [k["fstop"] for k in knots],
            "roll": [k["roll"] for k in knots],
        }
        tangents = {k: fritsch_carlson_tangents(ts, ys) for k, ys in channels.items()}
        t_start, t_end = ts[0], ts[-1]

        def _warp_time_monotone(t_q: float) -> float:
            if t_q <= ts[0]:
                return ts[0]
            if t_q >= ts[-1]:
                return ts[-1]
            # Locate active interval [ts[i], ts[i+1]]
            lo, hi = 0, len(ts) - 1
            while hi - lo > 1:
                mid = (lo + hi) // 2
                if ts[mid] <= t_q:
                    lo = mid
                else:
                    hi = mid
            ta, tb = ts[lo], ts[lo + 1]
            dt = tb - ta
            if dt <= 1e-6:
                return t_q
            kb = knots[lo + 1]
            if kb.get("is_hold_end"):
                return t_q
            c_name = str(kb.get("curve", "pchip"))
            if c_name == "pchip":
                return t_q
            u_leg = clamp01((t_q - ta) / dt)
            e_leg = eval_curve(c_name, u_leg)
            return ta + e_leg * dt

        def _eval(u: float) -> dict:
            t_raw = lerp(t_start, t_end, clamp01(u))
            t_q = _warp_time_monotone(t_raw)
            pos_v = Vector((
                eval_pchip(ts, channels["px"], tangents["px"], t_q),
                eval_pchip(ts, channels["py"], tangents["py"], t_q),
                eval_pchip(ts, channels["pz"], tangents["pz"], t_q),
            ))
            tgt_v = Vector((
                eval_pchip(ts, channels["tx"], tangents["tx"], t_q),
                eval_pchip(ts, channels["ty"], tangents["ty"], t_q),
                eval_pchip(ts, channels["tz"], tangents["tz"], t_q),
            ))
            return {
                "pos": pos_v,
                "tgt": tgt_v,
                "lens": eval_pchip(ts, channels["lens"], tangents["lens"], t_q),
                "focus_dist": eval_pchip(ts, channels["focus_dist"], tangents["focus_dist"], t_q),
                "fstop": eval_pchip(ts, channels["fstop"], tangents["fstop"], t_q),
                "roll": eval_pchip(ts, channels["roll"], tangents["roll"], t_q),
            }

        return self._register_shot(
            "continuous_flight", t_start, t_end, "pchip_monotone", _eval,
            pchip_knots=knots,
        )

    def add_snap_reframe(
        self,
        t0: float,
        t1: float,
        *,
        subject=None,
        pos=None,
        tgt=None,
        shot_size: str = "MEDIUM_CLOSE",
        az_deg: float = 0.0,
        el_deg: float = 10.0,
        lens: float = 42.0,
        fstop: float = 2.2,
        roll: float = 0.0,
        hold_until: Optional[float] = None,
        curve: str = "snap_settle",
        fps: int = 30,
        subtitle_safe_v: float = 0.18,
    ):
        """v8.1.0 Crisp Snap-Transit & Lock primitive (recommended 0.40s-0.85s move + rock-steady hold).
        Starts cleanly from previous rig pose and snaps directly to `subject` or `(pos, tgt)` with
        zero overshoot, zero drift, and crisp `snap_settle` acceleration."""
        if self._last_state is None:
            raise RuntimeError("add_snap_reframe requires an existing starting pose (call after an initial shot/waypoint)")
        wp0 = {
            "t": float(t0),
            "pos": self._last_state["pos"].copy(),
            "tgt": self._last_state["tgt"].copy(),
            "lens": float(self._last_state["lens"]),
            "fstop": float(self._last_state["fstop"]),
            "roll": float(self._last_state["roll"]),
        }
        wp1 = {
            "t": float(t1),
            "lens": float(lens),
            "fstop": float(fstop),
            "roll": float(roll),
            "curve": sanitize_camera_curve(curve),
            "subtitle_safe_v": float(subtitle_safe_v),
        }
        if subject is not None:
            wp1["subject"] = subject
            wp1["shot_size"] = shot_size
            wp1["az_deg"] = float(az_deg)
            wp1["el_deg"] = float(el_deg)
        if pos is not None:
            wp1["pos"] = pos
        if tgt is not None:
            wp1["tgt"] = tgt
        if hold_until is not None and float(hold_until) > float(t1) + 1e-4:
            wp1["hold_until"] = float(hold_until)
        return self.add_continuous_flight([wp0, wp1], fps=fps, default_lens=lens, default_fstop=fstop, default_curve=curve)

    # ------------------------------------------------------------------
    # EEVEE-NEXT HIDDEN-CUT BRIDGES (5 Seamless Cross-World Cover Transitions)
    # ------------------------------------------------------------------
    def _key_visibility_window(self, obj, f_start: int, f_end: int) -> None:
        obj.hide_render = True
        obj.hide_viewport = True
        if f_start > 1:
            obj.keyframe_insert("hide_render", frame=1)
            obj.keyframe_insert("hide_viewport", frame=1)
            obj.keyframe_insert("hide_render", frame=f_start - 1)
            obj.keyframe_insert("hide_viewport", frame=f_start - 1)
        obj.hide_render = False
        obj.hide_viewport = False
        obj.keyframe_insert("hide_render", frame=f_start)
        obj.keyframe_insert("hide_viewport", frame=f_start)
        obj.keyframe_insert("hide_render", frame=f_end)
        obj.keyframe_insert("hide_viewport", frame=f_end)
        obj.hide_render = True
        obj.hide_viewport = True
        obj.keyframe_insert("hide_render", frame=f_end + 1)
        obj.keyframe_insert("hide_viewport", frame=f_end + 1)

    def _build_mist_card_stack(self, idx: int, f_start: int, f_cut: int, f_end: int, color_hex: str) -> None:
        """Build 3 camera-parented zero-volume alpha mist cards (Noise -> ColorRamp -> View Z Depth)."""
        rgb = _hex_to_lin_rgb(color_hex)
        depths = (-0.85, -1.35, -1.95)
        for layer_i, z_local in enumerate(depths):
            name = f"_HiddenCut_MistCard_{idx}_{layer_i}"
            mesh = bpy.data.meshes.new(f"Mesh_{name}")
            hw, hh = 2.6 + layer_i * 0.6, 1.7 + layer_i * 0.4
            mesh.from_pydata([(-hw, -hh, 0.0), (hw, -hh, 0.0), (hw, hh, 0.0), (-hw, hh, 0.0)], [], [(0, 1, 2, 3)])

            mat = bpy.data.materials.new(f"Mat_{name}")
            mat.use_nodes = True
            if hasattr(mat, "surface_render_method"):
                try:
                    mat.surface_render_method = "BLENDED"
                except Exception:
                    pass
            elif hasattr(mat, "blend_method"):
                mat.blend_method = "BLEND"

            nt = mat.node_tree
            nt.nodes.clear()
            out = nt.nodes.new("ShaderNodeOutputMaterial")
            bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
            bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
            bsdf.inputs["Roughness"].default_value = 1.0
            if "Specular IOR Level" in bsdf.inputs:
                bsdf.inputs["Specular IOR Level"].default_value = 0.0
            if "Emission Color" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
                bsdf.inputs["Emission Strength"].default_value = 0.14

            tc = nt.nodes.new("ShaderNodeTexCoord")
            noise = nt.nodes.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value = 2.4 + layer_i * 0.85
            noise.inputs["Detail"].default_value = 4.0
            noise.inputs["Roughness"].default_value = 0.58
            nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

            ramp = nt.nodes.new("ShaderNodeValToRGB")
            ramp.color_ramp.elements[0].position = 0.25
            ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
            ramp.color_ramp.elements[1].position = 0.72
            ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
            nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])

            cam_data = nt.nodes.new("ShaderNodeCameraData")
            vz_map = nt.nodes.new("ShaderNodeMapRange")
            vz_map.clamp = True
            vz_map.inputs["From Min"].default_value = 0.25
            vz_map.inputs["From Max"].default_value = 0.65
            vz_map.inputs["To Min"].default_value = 0.0
            vz_map.inputs["To Max"].default_value = 1.0
            nt.links.new(cam_data.outputs["View Z Depth"], vz_map.inputs["Value"])

            mul_vz = nt.nodes.new("ShaderNodeMath")
            mul_vz.operation = "MULTIPLY"
            nt.links.new(ramp.outputs["Color"], mul_vz.inputs[0])
            nt.links.new(vz_map.outputs["Result"], mul_vz.inputs[1])

            mist_fade_val = nt.nodes.new("ShaderNodeValue")
            mist_fade_val.name = "MistFade"
            mul_fade = nt.nodes.new("ShaderNodeMath")
            mul_fade.operation = "MULTIPLY"
            nt.links.new(mul_vz.outputs["Value"], mul_fade.inputs[0])
            nt.links.new(mist_fade_val.outputs["Value"], mul_fade.inputs[1])

            cover_peak_val = nt.nodes.new("ShaderNodeValue")
            cover_peak_val.name = "CoverPeak"
            alpha_max = nt.nodes.new("ShaderNodeMath")
            alpha_max.operation = "MAXIMUM"
            alpha_max.use_clamp = True
            nt.links.new(mul_fade.outputs["Value"], alpha_max.inputs[0])
            nt.links.new(cover_peak_val.outputs["Value"], alpha_max.inputs[1])

            nt.links.new(alpha_max.outputs["Value"], bsdf.inputs["Alpha"])
            nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
            mesh.materials.append(mat)

            obj = bpy.data.objects.new(name, mesh)
            obj.parent = self.cam_obj
            obj.location = (0.0, 0.0, z_local)
            bpy.context.collection.objects.link(obj)
            self._key_visibility_window(obj, f_start, f_end)

            span_f = max(1, f_end - f_start)
            for f in range(max(1, f_start - 1), f_end + 2):
                if f < f_start or f > f_end:
                    mf, cp = 0.0, 0.0
                else:
                    u = clamp01((f - f_start) / float(span_f))
                    mf = math.sin(u * math.pi)
                    dist_norm = abs(f - f_cut) / max(1.0, 0.35 * span_f)
                    cp = 1.0 if f == f_cut else (smoothstep(1.0, 0.0, dist_norm) * 0.72 if layer_i == 0 else 0.0)
                mist_fade_val.outputs[0].default_value = mf
                mist_fade_val.outputs[0].keyframe_insert("default_value", frame=f)
                cover_peak_val.outputs[0].default_value = cp
                cover_peak_val.outputs[0].keyframe_insert("default_value", frame=f)

    def _build_occluder_wipe_slab(self, idx: int, f_start: int, f_cut: int, f_end: int, color_hex: str) -> None:
        """Build a camera-parented matte occluder slab sweeping across near-plane (z_cam - 0.55m)."""
        name = f"_HiddenCut_Occluder_{idx}"
        rgb = _hex_to_lin_rgb(color_hex)
        mesh = bpy.data.meshes.new(f"Mesh_{name}")
        hw, hh, hd = 1.2, 1.1, 0.04
        verts = [
            (-hw, -hh, -hd), (hw, -hh, -hd), (hw, hh, -hd), (-hw, hh, -hd),
            (-hw, -hh, hd), (hw, -hh, hd), (hw, hh, hd), (-hw, hh, hd),
        ]
        faces = [
            (0, 1, 2, 3), (7, 6, 5, 4),
            (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0),
        ]
        mesh.from_pydata(verts, [], faces)

        mat = bpy.data.materials.new(f"Mat_{name}")
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf is not None:
            bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
            bsdf.inputs["Roughness"].default_value = 0.92
            if "Specular IOR Level" in bsdf.inputs:
                bsdf.inputs["Specular IOR Level"].default_value = 0.05
        mesh.materials.append(mat)

        obj = bpy.data.objects.new(name, mesh)
        obj.parent = self.cam_obj
        obj.location = (-2.8, 0.0, -0.55)
        bpy.context.collection.objects.link(obj)
        self._key_visibility_window(obj, f_start, f_end)

        for f in range(f_start, f_end + 1):
            if f <= f_cut:
                u_half = clamp01((f - f_start) / max(1.0, float(f_cut - f_start)))
                x_pos = lerp(-2.8, 0.0, ease_in_out_cinema(u_half))
            else:
                u_half = clamp01((f - f_cut) / max(1.0, float(f_end - f_cut)))
                x_pos = lerp(0.0, 2.8, ease_in_out_cinema(u_half))
            obj.location = (x_pos, 0.0, -0.55)
            obj.keyframe_insert("location", frame=f)

    def _build_flash_cover_card(self, idx: int, f_start: int, f_cut: int, f_end: int, color_hex: str) -> None:
        """Build a light 1-3 frame emissive optical cover card for flash_white bridges."""
        name = f"_HiddenCut_Flash_{idx}"
        rgb = _hex_to_lin_rgb(color_hex if color_hex != "#08090C" else "#FFFFFF")
        mesh = bpy.data.meshes.new(f"Mesh_{name}")
        mesh.from_pydata([(-2.2, -1.4, 0.0), (2.2, -1.4, 0.0), (2.2, 1.4, 0.0), (-2.2, 1.4, 0.0)], [], [(0, 1, 2, 3)])
        mat = bpy.data.materials.new(f"Mat_{name}")
        mat.use_nodes = True
        if hasattr(mat, "surface_render_method"):
            try:
                mat.surface_render_method = "BLENDED"
            except Exception:
                pass
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (rgb[0], rgb[1], rgb[2], 1.0)
            bsdf.inputs["Emission Strength"].default_value = 2.2
        alpha_val = nt.nodes.new("ShaderNodeValue")
        nt.links.new(alpha_val.outputs["Value"], bsdf.inputs["Alpha"])
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        mesh.materials.append(mat)

        obj = bpy.data.objects.new(name, mesh)
        obj.parent = self.cam_obj
        obj.location = (0.0, 0.0, -0.45)
        bpy.context.collection.objects.link(obj)
        f0 = max(1, f_cut - 1)
        f1 = max(f_cut + 1, f0 + 2)
        self._key_visibility_window(obj, f0, f1)
        for f in range(max(1, f0 - 1), f1 + 2):
            alpha_val.outputs[0].default_value = 1.0 if f == f_cut else (0.35 if f0 <= f <= f1 else 0.0)
            alpha_val.outputs[0].keyframe_insert("default_value", frame=f)

    def add_hidden_cut_bridge(
        self,
        t_cut: float,
        kind: str = "occluder_wipe",
        dur: float = 0.35,
        color_hex: str = "#08090C",
        reset_continuity: bool = True,
        fps: int = 30,
        scope: str = "cross_world",
    ):
        """Insert a 100%-screen EEVEE-Next cover transition at `t_cut` and optionally reset rig continuity.
        v8.1.0: `scope='cross_world'` ONLY (for jumping between genuinely different worlds/eras).
        NEVER use `mist_card` or blackout cuts to jump between adjacent beats inside the SAME 3D set;
        connect beats in the same world with continuous spatial camera flight instead!"""
        valid_kinds = ("mist_card", "occluder_wipe", "tilt_black", "push_into_plane", "flash_white")
        k_norm = str(kind).strip().lower()
        if k_norm not in valid_kinds:
            raise ValueError(f"Unknown hidden-cut bridge kind '{kind}'. Supported: {valid_kinds}")
        scope_norm = str(scope or "cross_world").strip().lower()
        if scope_norm == "same_world":
            print(
                f"[CINEMA_WARNING] add_hidden_cut_bridge({t_cut:.2f}s, kind={k_norm!r}, scope='same_world'): "
                f"Same-world blackout/cover cuts break one-take continuity — use continuous spatial flight instead!"
            )

        t_c = float(t_cut)
        d = max(0.06, float(dur))
        f_cut = max(1, int(round(t_c * fps)) + 1)
        half_f = max(1, int(round(0.5 * d * fps)))
        f_start = max(1, f_cut - half_f)
        f_end = max(f_cut + half_f, f_start + 2)
        idx = len(self.cut_events) + 1

        if k_norm == "mist_card":
            self._build_mist_card_stack(idx, f_start, f_cut, f_end, color_hex)
        elif k_norm == "occluder_wipe":
            self._build_occluder_wipe_slab(idx, f_start, f_cut, f_end, color_hex)
        elif k_norm == "flash_white":
            self._build_flash_cover_card(idx, f_start, f_cut, f_end, color_hex)

        self.cut_events.append({
            "t": round(t_c, 4),
            "frame": int(f_cut),
            "kind": k_norm,
            "dur": round(d, 4),
            "color_hex": str(color_hex),
            "scope": scope_norm,
        })
        if reset_continuity:
            self._last_state = None
        return self

    # ------------------------------------------------------------------
    # 3D SUBJECT FRUSTUM FRAMING AUDITOR
    # ------------------------------------------------------------------
    def audit_subject_framing(
        self,
        subject_schedule: Optional[List[dict]] = None,
        fps: int = 30,
        total_frames: int = 300,
        samples_per_entry: int = 4,
        subtitle_safe_v: float = 0.14,
        min_in_frame_frac: float = 0.80,
        min_area_pct: float = 2.0,
        strict: bool = False,
        report_path=None,
    ) -> List[dict]:
        """Project all 8 world-space bounding-box corners of scheduled hero objects to catch
        clipped, off-screen, subtitle-buried, or distant tiny hero plaques before rendering."""
        scene = bpy.context.scene
        entries: List[dict] = list(self.framed_subjects)
        for item in (subject_schedule or []):
            if isinstance(item, dict):
                names = self._resolve_subject_names(item.get("subject") or item.get("names"))
                entries.append({
                    "t0": float(item["t0"]),
                    "t1": float(item["t1"]),
                    "names": names,
                    "shot_size": item.get("shot_size", ""),
                    "subtitle_safe_v": float(item.get("subtitle_safe_v", subtitle_safe_v)),
                })
            elif isinstance(item, (list, tuple)) and len(item) >= 3:
                entries.append({
                    "t0": float(item[0]),
                    "t1": float(item[1]),
                    "names": self._resolve_subject_names(item[2]),
                    "shot_size": "",
                    "subtitle_safe_v": subtitle_safe_v,
                })

        issues: List[dict] = []
        checks_run = 0
        n_samp = max(2, int(samples_per_entry))

        for entry in entries:
            t0, t1 = entry["t0"], max(entry["t0"], entry["t1"])
            sub_v = float(entry.get("subtitle_safe_v", subtitle_safe_v))
            shot_sz = str(entry.get("shot_size", "")).upper()
            if shot_sz in ("CLOSEUP", "EXTREME_CLOSE"):
                req_area_pct = max(float(min_area_pct), 7.0)
            elif shot_sz == "MEDIUM_CLOSE":
                req_area_pct = max(float(min_area_pct), 4.5)
            else:
                req_area_pct = float(min_area_pct)

            names = entry["names"]
            max_allowed_f = int(total_frames)
            for ev in self.cut_events:
                t_c = float(ev["t"])
                if t0 + 1e-4 < t_c <= t1 + 1e-4:
                    max_allowed_f = min(max_allowed_f, max(1, int(ev["frame"]) - 1))
            eff_t1 = min(t1, (max_allowed_f - 1) / float(max(1, fps))) if max_allowed_f < total_frames else t1
            eff_t1 = max(t0, eff_t1)
            us = [0.5] if (eff_t1 - t0) < 0.04 else [i / float(n_samp - 1) for i in range(n_samp)]
            for u in us:
                t = lerp(t0, eff_t1, u)
                f = max(1, min(max_allowed_f, int(round(t * fps)) + 1))
                scene.frame_set(f)
                bpy.context.view_layer.update()
                _, _, corners = self._eval_subject_bbox(names, frame=None)
                if not corners:
                    continue
                checks_run += 1
                ndc = [world_to_camera_view(scene, self.cam_obj, c) for c in corners]
                depths = [p.z for p in ndc]
                if max(depths) <= 0.10:
                    issue = {
                        "subjects": names, "frame": f, "t": round(t, 2),
                        "reason": "behind_camera", "in_frame_pct": 0.0, "area_pct": 0.0,
                    }
                    issues.append(issue)
                    print(f"[FRAMING_BLOCKED] {names} f={f} (t={t:.2f}s): behind camera!")
                    continue

                u_min = min(p.x for p in ndc)
                u_max = max(p.x for p in ndc)
                v_min = min(p.y for p in ndc)
                v_max = max(p.y for p in ndc)
                box_w = max(1e-5, u_max - u_min)
                box_h = max(1e-5, v_max - v_min)
                proj_area = box_w * box_h

                ix0, ix1 = max(0.0, u_min), min(1.0, u_max)
                iy0, iy1 = max(sub_v, v_min), min(1.0, v_max)
                inter_area = max(0.0, ix1 - ix0) * max(0.0, iy1 - iy0)
                in_frame_frac = inter_area / proj_area
                area_pct = 100.0 * inter_area

                reasons = []
                if in_frame_frac < min_in_frame_frac:
                    if v_min < sub_v:
                        reasons.append(f"bottom_clipped_or_in_subtitle(v_min={v_min:.2f}<{sub_v:.2f})")
                    if u_min < 0.0 or u_max > 1.0 or v_max > 1.0:
                        reasons.append(f"edge_clipped(u=[{u_min:.2f},{u_max:.2f}],v=[{v_min:.2f},{v_max:.2f}])")
                    if not reasons:
                        reasons.append(f"in_frame={in_frame_frac*100:.1f}%<{min_in_frame_frac*100:.0f}%")
                if area_pct < req_area_pct:
                    reasons.append(f"too_small(area={area_pct:.1f}%<{req_area_pct:.1f}%)")

                if reasons:
                    issue = {
                        "subjects": names,
                        "frame": f,
                        "t": round(t, 2),
                        "u_range": [round(u_min, 3), round(u_max, 3)],
                        "v_range": [round(v_min, 3), round(v_max, 3)],
                        "in_frame_pct": round(in_frame_frac * 100.0, 1),
                        "area_pct": round(area_pct, 1),
                        "reason": "; ".join(reasons),
                    }
                    issues.append(issue)
                    print(
                        f"[FRAMING_BLOCKED] {names} f={f} (t={t:.2f}s): {issue['reason']} "
                        f"(in_frame={issue['in_frame_pct']}%, area={issue['area_pct']}%)"
                    )

        scene.frame_set(1)
        self.framing_issues = issues
        if report_path is not None:
            rp = Path(report_path)
            rp.parent.mkdir(parents=True, exist_ok=True)
            rp.write_text(
                json.dumps(
                    {
                        "entries": len(entries),
                        "checks_run": checks_run,
                        "issue_count": len(issues),
                        "issues": issues,
                    },
                    indent=2,
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
        if not issues:
            print(f"[FRAMING_PASS] 0 clipped/off-screen hero subjects across {checks_run} frustum checks.")
        elif strict:
            raise RuntimeError(
                f"3D Subject Frustum Framing Audit FAILED: {len(issues)} clipped/misframed shots! "
                f"First: {issues[0]['subjects']} at f={issues[0]['frame']} ({issues[0]['reason']})."
            )
        return issues

    # ------------------------------------------------------------------
    # 3D SIGHTLINE RAYCAST OCCLUSION AUDITOR
    # ------------------------------------------------------------------
    def _is_small_hero_self_hit(self, hit_obj, tgt: Vector, max_hero_dim: float = 4.5, pad: float = 0.28) -> bool:
        """Return True only when a compact hero prop (<=4.5m across) encloses `tgt`."""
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
        camera_body_clearance_m: float = 0.35,
        ignore_prefixes: Tuple[str, ...] = ("WorldHorizon", "Floor", "Ground", "_HiddenCut_"),
        strict: bool = False,
        report_path=None,
    ) -> List[dict]:
        """Cast a 3x3 center-frame ray bundle AND a 0.35m camera-body collision probe across every shot
        (densely sampled every <=0.35s on long flights so mid-flight mesh clipping is never missed)."""
        scene = bpy.context.scene
        issues: List[dict] = []
        n_samp = max(2, int(samples_per_shot))
        body_r = max(0.0, float(camera_body_clearance_m))
        total_bundles = 0

        for idx, s in enumerate(self.shots):
            if s["kind"] == "portal_plunge":
                continue
            shot_dur = max(0.0, float(s["t1"]) - float(s["t0"]))
            n_shot_samp = max(n_samp, min(90, int(math.ceil(shot_dur / 0.35)) + 1))
            sample_us = [i / float(n_shot_samp - 1) for i in range(n_shot_samp)]
            for u in sample_us:
                t = lerp(s["t0"], s["t1"], u)
                frame = max(1, min(total_frames, int(round(t * fps)) + 1))
                if self._is_in_cut_window(frame, fps):
                    continue
                scene.frame_set(frame)
                depsgraph = bpy.context.evaluated_depsgraph_get()

                st = s["eval"](u, frame=frame) if s.get("dynamic_frame") else s["eval"](u)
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

                # 1. Camera-body collision clearance check (catches fly-through clipping into walls/steles!)
                if body_r > 0.05:
                    probe_dirs = (
                        (Vector((1.0, 0.0, 0.0)), body_r),
                        (Vector((-1.0, 0.0, 0.0)), body_r),
                        (Vector((0.0, 1.0, 0.0)), body_r),
                        (Vector((0.0, -1.0, 0.0)), body_r),
                        (Vector((0.0, 0.0, 1.0)), body_r),
                        (Vector((0.0, 0.0, -1.0)), min(0.22, body_r)),
                        (fwd, body_r),
                        (-fwd, body_r),
                    )
                    closest_body_hit = None
                    for pdir, pdist in probe_dirs:
                        bhit, bloc, _bnorm, _bpoly, bobj, _bmat = scene.ray_cast(
                            depsgraph, pos, pdir, distance=pdist
                        )
                        if not bhit or bobj is None:
                            continue
                        if bobj.hide_render or bobj.name.startswith("_HiddenCut_") or bobj.name.startswith(ignore_prefixes):
                            continue
                        b_d = (bloc - pos).length
                        if closest_body_hit is None or b_d < closest_body_hit[1]:
                            closest_body_hit = (bobj.name, b_d)
                    if closest_body_hit is not None:
                        bname, bdist = closest_body_hit
                        issue = {
                            "type": "camera_body_collision",
                            "shot_index": idx,
                            "shot_kind": s["kind"],
                            "frame": frame,
                            "t": round(t, 3),
                            "u": round(u, 2),
                            "blocked_rays": 9,
                            "total_rays": 9,
                            "blocker": bname,
                            "hit_dist": round(bdist, 3),
                            "tgt_dist": round(tgt_dist, 3),
                            "clearance_ratio": 0.0,
                            "cam_pos": [round(pos.x, 3), round(pos.y, 3), round(pos.z, 3)],
                            "cam_tgt": [round(tgt.x, 3), round(tgt.y, 3), round(tgt.z, 3)],
                        }
                        issues.append(issue)
                        print(
                            f"[SIGHTLINE_BLOCKED] shot#{idx} ({s['kind']}) f={frame} (t={t:.2f}s): "
                            f"CAMERA BODY COLLISION within {bdist:.2f}m (< {body_r:.2f}m) of '{bname}'! "
                            f"Lift/arc camera path clear of geometry before rendering!"
                        )
                        continue

                # 2. 3x3 center-frame ray bundle from camera -> hero target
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
                        if hit_obj.hide_render or hit_obj.name.startswith("_HiddenCut_") or hit_obj.name.startswith(ignore_prefixes):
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
    # 3D PRE-RENDER MOTION SMOOTHNESS GATE (v8.0.0)
    # ------------------------------------------------------------------
    def _sample_active_shot_at_frame(self, f: int, fps: int) -> dict:
        t = (f - 1) / float(fps)
        active_idx = 0
        active = self.shots[0]
        for idx, s in enumerate(self.shots):
            if t >= s["t0"]:
                active_idx = idx
                active = s
        span = max(1e-4, active["t1"] - active["t0"])
        u = clamp01((t - active["t0"]) / span)
        st = active["eval"](u, frame=f) if active.get("dynamic_frame") else active["eval"](u)
        return {
            "f": f,
            "t": t,
            "shot_idx": active_idx,
            "shot_kind": active["kind"],
            "prev_kind": active.get("prev_kind"),
            "curve": active["curve"],
            "is_monotonic": bool(active.get("is_monotonic", False)),
            "pos": st["pos"].copy(),
            "tgt": st["tgt"].copy(),
            "lens": float(st["lens"]),
            "fstop": float(st["fstop"]),
            "roll": float(st["roll"]),
            "focus_dist": float(st["focus_dist"]),
        }

    def _is_in_cut_window(self, frame: int, fps: int) -> bool:
        for ev in self.cut_events:
            fc = int(ev["frame"])
            half_f = max(2, int(round(0.5 * float(ev.get("dur", 0.35)) * fps)) + 1)
            if abs(frame - fc) <= half_f:
                return True
        return False

    def _is_in_impact_window(self, t: float, impact_times: List[float]) -> bool:
        return any(0.0 <= (t - float(it)) <= 0.28 for it in impact_times)

    def audit_camera_motion(
        self,
        fps: int = 30,
        total_frames: int = 300,
        max_step_jump_m: float = 1.4,
        max_unmotivated_roll_deg: float = 5.0,
        strict: bool = False,
        report_path=None,
    ) -> List[dict]:
        """Audit baked camera trajectory for:
        (a) unexpected position teleports outside registered `cut_events`,
        (b) intra-shot velocity sign reversals or overshoot on PCHIP/monotonic shots,
        (c) unmotivated roll > `max_unmotivated_roll_deg` outside intentional `dolly_zoom`."""
        if not self.shots:
            self.motion_issues = []
            return []

        if self._baked_samples and len(self._baked_samples) == total_frames:
            samples = self._baked_samples
        else:
            samples = []
            for f in range(1, total_frames + 1):
                s = self._sample_active_shot_at_frame(f, fps)
                s["raw_pos"] = s["pos"].copy()
                samples.append(s)

        issues: List[dict] = []

        # (a) Unexpected position teleports outside cut_events & (c) unmotivated roll
        for i, cur in enumerate(samples):
            f = cur["f"]
            t = cur["t"]
            if i > 0:
                prev = samples[i - 1]
                if not (self._is_in_cut_window(f, fps) or self._is_in_cut_window(prev["f"], fps)):
                    step_m = (cur["pos"] - prev["pos"]).length
                    if step_m > float(max_step_jump_m):
                        issues.append({
                            "type": "position_teleport",
                            "frame": f,
                            "t": round(t, 3),
                            "shot_index": cur["shot_idx"],
                            "shot_kind": cur["shot_kind"],
                            "step_m": round(step_m, 4),
                            "limit_m": float(max_step_jump_m),
                            "reason": f"unexpected teleport {step_m:.2f}m > {max_step_jump_m:.2f}m without cut_event",
                        })

            abs_roll = abs(float(cur["roll"]))
            if abs_roll > float(max_unmotivated_roll_deg) and cur["shot_kind"] != "dolly_zoom":
                in_dolly_handoff = (
                    cur.get("prev_kind") == "dolly_zoom"
                    and i > 0
                    and abs_roll <= abs(float(samples[i - 1]["roll"])) + 1e-3
                )
                if not in_dolly_handoff:
                    issues.append({
                        "type": "unmotivated_roll",
                        "frame": f,
                        "t": round(t, 3),
                        "shot_index": cur["shot_idx"],
                        "shot_kind": cur["shot_kind"],
                        "roll_deg": round(float(cur["roll"]), 3),
                        "limit_deg": float(max_unmotivated_roll_deg),
                        "reason": f"unmotivated roll {cur['roll']:.2f}deg > {max_unmotivated_roll_deg:.1f}deg",
                    })

        # (b) Intra-shot velocity sign reversals / overshoot on PCHIP & monotonic shots
        tol = 2e-3
        for idx, s in enumerate(self.shots):
            if s["kind"] == "continuous_flight" and s.get("pchip_knots"):
                knots = s["pchip_knots"]
                shot_samples = [sm for sm in samples if sm["shot_idx"] == idx]
                for k in range(len(knots) - 1):
                    ka, kb = knots[k], knots[k + 1]
                    ta, tb = float(ka["t"]), float(kb["t"])
                    seg = [
                        sm for sm in shot_samples
                        if (ta - 1e-6) <= sm["t"] <= (tb + 1e-6)
                        and not self._is_in_impact_window(sm["t"], self._last_impact_times)
                    ]
                    if len(seg) < 2:
                        continue
                    for axis in ("x", "y", "z"):
                        va = float(getattr(ka["pos"], axis))
                        vb = float(getattr(kb["pos"], axis))
                        lo, hi = min(va, vb), max(va, vb)
                        vals = [float(getattr(sm["raw_pos"], axis)) for sm in seg]
                        if min(vals) < lo - tol or max(vals) > hi + tol:
                            issues.append({
                                "type": "pchip_overshoot",
                                "frame": seg[0]["f"],
                                "t": round(ta, 3),
                                "shot_index": idx,
                                "axis": axis,
                                "reason": f"PCHIP overshoot on {axis} in [{ta:.2f}, {tb:.2f}]s",
                            })
                            break
                        span_ax = vb - va
                        if abs(span_ax) > 1e-3:
                            sgn = 1.0 if span_ax > 0.0 else -1.0
                            for j in range(1, len(vals)):
                                dv = (vals[j] - vals[j - 1]) * sgn
                                if dv < -tol:
                                    issues.append({
                                        "type": "velocity_reversal",
                                        "frame": seg[j]["f"],
                                        "t": round(seg[j]["t"], 3),
                                        "shot_index": idx,
                                        "axis": axis,
                                        "reason": f"velocity sign reversal on {axis} at f={seg[j]['f']}",
                                    })
                                    break
            elif s.get("is_monotonic") or s["curve"] == "pchip_monotone":
                shot_samples = [
                    sm for sm in samples
                    if sm["shot_idx"] == idx
                    and not self._is_in_impact_window(sm["t"], self._last_impact_times)
                    and not self._is_in_cut_window(sm["f"], fps)
                ]
                if len(shot_samples) >= 3:
                    for axis in ("x", "y", "z"):
                        vals = [float(getattr(sm["raw_pos"], axis)) for sm in shot_samples]
                        va, vb = vals[0], vals[-1]
                        lo, hi = min(va, vb), max(va, vb)
                        if min(vals) < lo - tol or max(vals) > hi + tol:
                            issues.append({
                                "type": "monotonic_overshoot",
                                "frame": shot_samples[0]["f"],
                                "t": round(shot_samples[0]["t"], 3),
                                "shot_index": idx,
                                "shot_kind": s["kind"],
                                "axis": axis,
                                "reason": f"overshoot on {axis} inside {s['kind']} ({s['curve']})",
                            })
                            break
                        span_ax = vb - va
                        if abs(span_ax) > 1e-3:
                            sgn = 1.0 if span_ax > 0.0 else -1.0
                            for j in range(1, len(vals)):
                                if (vals[j] - vals[j - 1]) * sgn < -tol:
                                    issues.append({
                                        "type": "velocity_reversal",
                                        "frame": shot_samples[j]["f"],
                                        "t": round(shot_samples[j]["t"], 3),
                                        "shot_index": idx,
                                        "shot_kind": s["kind"],
                                        "axis": axis,
                                        "reason": f"velocity sign reversal on {axis} inside {s['kind']}",
                                    })
                                    break

        # (d) Same-world blackout cut check + v8.3.0 Beat-Locked Pacing Advisory (anti-sluggish-drone-crawl!)
        for ev in self.cut_events:
            if str(ev.get("scope", "cross_world")).lower() == "same_world":
                issues.append({
                    "type": "same_world_blackout_cut",
                    "frame": int(ev.get("frame", 1)),
                    "t": round(float(ev.get("t", 0.0)), 3),
                    "shot_index": -1,
                    "kind": ev.get("kind"),
                    "reason": f"same-world hidden cut ({ev.get('kind')}) breaks continuous spatial camera — connect stations via continuous flight",
                })

        # Flag ultra-long (>3.8s) drone-slow single shots (<1.15 m/s AND <16 deg sweep AND <12% lens change)
        # so 3D scenes maintain decisive beat-locked 1.5-2.6s phrasing instead of 5-second sleepwalking pushes!
        sluggish_warnings = []
        for idx, s in enumerate(self.shots):
            sdur = float(s["t1"]) - float(s["t0"])
            if sdur <= 3.8 or s["kind"] in ("continuous_flight", "follow_object") or s.get("allow_slow_reveal"):
                continue
            shot_sm = [sm for sm in samples if sm["shot_idx"] == idx]
            if len(shot_sm) < 4:
                continue
            path_len = sum((shot_sm[k]["raw_pos"] - shot_sm[k - 1]["raw_pos"]).length for k in range(1, len(shot_sm)))
            avg_spd = path_len / max(0.1, sdur)
            v0 = (shot_sm[0]["tgt"] - shot_sm[0]["raw_pos"]).normalized()
            v1 = (shot_sm[-1]["tgt"] - shot_sm[-1]["raw_pos"]).normalized()
            ang_deg = math.degrees(math.acos(max(-1.0, min(1.0, float(v0.dot(v1))))))
            l0, l1 = float(shot_sm[0]["lens"]), float(shot_sm[-1]["lens"])
            lens_pct = abs(l1 - l0) / max(1.0, l0)
            if avg_spd < 1.15 and ang_deg < 16.0 and lens_pct < 0.12:
                sluggish_warnings.append({
                    "shot_index": idx,
                    "shot_kind": s["kind"],
                    "dur_s": round(sdur, 2),
                    "avg_mps": round(avg_spd, 2),
                    "ang_deg": round(ang_deg, 1),
                    "reason": f"{s['kind']} stretches {sdur:.2f}s at glacial {avg_spd:.2f}m/s ({ang_deg:.1f}deg) — break into decisive 1.5-2.6s beat-locked cadence!",
                })
        for sw in sluggish_warnings:
            print(f"[PACING_ADVISORY] shot#{sw['shot_index']} ({sw['shot_kind']}): {sw['reason']}")

        self.motion_issues = issues
        if report_path is not None:
            rp = Path(report_path)
            rp.parent.mkdir(parents=True, exist_ok=True)
            rp.write_text(
                json.dumps(
                    {"total_frames": total_frames, "issue_count": len(issues), "issues": issues},
                    indent=2,
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
        if not issues:
            print(f"[MOTION_PASS] 0 teleports/overshoots/unmotivated-rolls/same-world-cuts across {total_frames} frames.")
        else:
            for iss in issues[:6]:
                print(f"[MOTION_BLOCKED] f={iss['frame']} (t={iss['t']:.2f}s) [{iss['type']}]: {iss['reason']}")
            if strict:
                raise RuntimeError(
                    f"3D Camera Motion Audit FAILED ({len(issues)} issues): {issues[0]['reason']}"
                )
        return issues

    # ------------------------------------------------------------------
    # BAKE CONTINUOUS TIMELINE
    # ------------------------------------------------------------------
    def bake(self, fps: int = 30, total_frames: int = 300,
             impact_times: Optional[List[float]] = None, shake_amp: float = 0.10,
             audit_sightlines: bool = True, strict_sightlines: bool = False,
             sightline_ignore_prefixes: Tuple[str, ...] = ("WorldHorizon", "Floor", "Ground", "_HiddenCut_"),
             sightline_report_path=None,
             audit_framing: bool = True, strict_framing: Optional[bool] = None,
             subject_schedule: Optional[List[dict]] = None,
             framing_report_path=None,
             audit_motion: bool = True, strict_motion: bool = False,
             motion_report_path=None):
        if not self.shots:
            raise ValueError("CinemaDirectorRig has zero shots added!")

        self.shots.sort(key=lambda s: s["t0"])
        for i, s in enumerate(self.shots):
            s["prev_kind"] = self.shots[i - 1]["kind"] if i > 0 else None
        impact_times = list(impact_times or [])
        self._last_impact_times = impact_times

        archetypes = sorted(set(s["kind"] for s in self.shots))
        curves = sorted(set(s["curve"] for s in self.shots))
        total_s = total_frames / float(fps)
        avg_beat_s = total_s / max(1, len(self.shots))
        print(f"[CINEMA_RIG] Baked {len(self.shots)} shots ({total_s:.1f}s, avg={avg_beat_s:.2f}s/beat) | archetypes={archetypes} | curves={curves}")
        if "continuous_flight" not in archetypes:
            if len(self.shots) >= 3 and len(archetypes) < 2:
                print("[CINEMA_WARNING] Single camera archetype repeated! Mix continuous_flight/frame_subject/follow_object/crane/orbit/rack_focus/dolly_zoom/parallax!")
            if len(self.shots) >= 3 and len(curves) < 2:
                print("[CINEMA_WARNING] Single easing curve repeated! Mix curves or use add_continuous_flight()!")

        raw_samples = [self._sample_active_shot_at_frame(f, fps) for f in range(1, total_frames + 1)]
        baked_samples: List[dict] = []

        for idx, s in enumerate(raw_samples):
            t = s["t"]
            f = s["f"]
            raw_pos = s["pos"].copy()
            pos = s["pos"].copy()
            tgt = s["tgt"].copy()
            lens = s["lens"]
            fstop = s["fstop"]
            roll = s["roll"]
            focus_dist = s["focus_dist"]

            # Distance/lens-normalized multi-sine operator breath (disabled when breath_amp == 0.0)
            if self.breath_amp > 0.0:
                if idx > 0 and not (self._is_in_cut_window(f, fps) or self._is_in_cut_window(f - 1, fps)):
                    vel_mps = (raw_pos - raw_samples[idx - 1]["pos"]).length * float(fps)
                else:
                    vel_mps = 0.0
                vel_atten = 1.0 - smoothstep(0.4, 1.2, vel_mps)
                target_dist = max(0.3, (tgt - pos).length)
                norm_scale = min(1.5, (target_dist / 4.5) * (35.0 / max(18.0, lens)))
                amp = self.breath_amp * norm_scale * vel_atten
                if amp > 1e-7:
                    dx = (0.50 * math.sin(t * 1.45) + 0.32 * math.cos(t * 2.33) + 0.18 * math.sin(t * 3.71 + 0.7)) * (amp * 0.55)
                    dy = (0.45 * math.cos(t * 1.45 + 1.1) + 0.35 * math.sin(t * 2.33 + 0.4) + 0.20 * math.cos(t * 3.71)) * (amp * 0.35)
                    dz = (0.52 * math.cos(t * 1.45 + 0.3) + 0.30 * math.sin(t * 2.33 + 1.9) + 0.18 * math.cos(t * 3.71 + 2.1)) * amp
                    pos += Vector((dx, dy, dz))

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

            rec = dict(s)
            rec["raw_pos"] = raw_pos
            rec["pos"] = pos
            baked_samples.append(rec)

        self._baked_samples = baked_samples

        if audit_motion:
            self.audit_camera_motion(
                fps=fps,
                total_frames=total_frames,
                strict=strict_motion,
                report_path=motion_report_path,
            )

        if audit_sightlines:
            self.audit_sightlines(
                fps=fps,
                total_frames=total_frames,
                ignore_prefixes=sightline_ignore_prefixes,
                strict=strict_sightlines,
                report_path=sightline_report_path,
            )

        if audit_framing and (self.framed_subjects or subject_schedule):
            strict_f = strict_sightlines if strict_framing is None else bool(strict_framing)
            self.audit_subject_framing(
                subject_schedule=subject_schedule,
                fps=fps,
                total_frames=total_frames,
                strict=strict_f,
                report_path=framing_report_path,
            )

        return self.cam_obj

    # ------------------------------------------------------------------
    # 3D-TO-2D PIN SCREEN MANIFEST EXPORT (v8.0.0)
    # ------------------------------------------------------------------
    def export_manifest(
        self,
        out_json_path: Union[str, Path],
        pin_objects: Optional[List[Union[str, Any]]] = None,
        fps: int = 30,
        total_frames: int = 300,
    ) -> dict:
        """Export cut events, impact timestamps, shot summary, and per-frame 2D screen pins."""
        scene = bpy.context.scene
        prev_frame = scene.frame_current
        pin_names = self._resolve_subject_names(pin_objects) if pin_objects else []
        pins: Dict[str, List[dict]] = {nm: [] for nm in pin_names}

        if pin_names:
            for f in range(1, int(total_frames) + 1):
                t = (f - 1) / float(fps)
                scene.frame_set(f)
                bpy.context.view_layer.update()
                depsgraph = bpy.context.evaluated_depsgraph_get()
                for nm in pin_names:
                    obj = bpy.data.objects.get(nm)
                    if obj is None:
                        continue
                    eval_obj = obj.evaluated_get(depsgraph)
                    world_pt = eval_obj.matrix_world.translation.copy()
                    ndc = world_to_camera_view(scene, self.cam_obj, world_pt)
                    u, v, depth = float(ndc.x), float(ndc.y), float(ndc.z)
                    vis = bool(depth > float(self.cam_data.clip_start) and (0.0 <= u <= 1.0) and (0.0 <= v <= 1.0))
                    pins[nm].append({
                        "f": f,
                        "t": round(t, 4),
                        "u": round(u, 5),
                        "v": round(v, 5),
                        "depth": round(depth, 4),
                        "visible": vis,
                    })
            scene.frame_set(prev_frame)

        manifest = {
            "fps": int(fps),
            "total_frames": int(total_frames),
            "resolution": [int(scene.render.resolution_x), int(scene.render.resolution_y)],
            "cut_events": list(self.cut_events),
            "impact_times": [round(float(x), 4) for x in self._last_impact_times],
            "shots": [
                {
                    "index": i,
                    "kind": s["kind"],
                    "t0": round(float(s["t0"]), 4),
                    "t1": round(float(s["t1"]), 4),
                    "curve": s["curve"],
                }
                for i, s in enumerate(self.shots)
            ],
            "pins": pins,
        }
        out_p = Path(out_json_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[MANIFEST_READY] {out_p} ({len(self.cut_events)} cuts, {len(pin_names)} pins, {len(self.shots)} shots)")
        return manifest

    # ------------------------------------------------------------------
    # 50% APPROVAL STILLS CONTACT SHEET (v8.0.0)
    # ------------------------------------------------------------------
    @staticmethod
    def _compose_contact_sheet_with_pil(manifest: dict, out_sheet_path: Path) -> bool:
        try:
            from PIL import Image, ImageDraw, ImageFont
        except ImportError:
            return False

        tiles = manifest.get("tiles", [])
        if not tiles:
            return False
        n = len(tiles)
        cols = 1 if n == 1 else (2 if n <= 4 else (3 if n <= 9 else 4))
        rows = (n + cols - 1) // cols

        first_img = Image.open(tiles[0]["path"])
        tw, th = first_img.size
        first_img.close()

        pad = 16
        header_h = 56
        caption_h = 34
        cell_w = tw
        cell_h = th + caption_h
        sheet_w = pad + cols * (cell_w + pad)
        sheet_h = header_h + pad + rows * (cell_h + pad)

        canvas = Image.new("RGB", (sheet_w, sheet_h), (14, 16, 20))
        draw = ImageDraw.Draw(canvas)
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 16)
            font_hdr = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 20)
        except Exception:
            font = ImageFont.load_default()
            font_hdr = font

        hdr = (
            f"APPROVAL STILLS ({manifest['scale_pct']}%) | {n} tiles | "
            f"avg {manifest['avg_s_per_frame']:.2f} s/f | total {manifest['total_render_s']:.2f}s"
        )
        draw.rectangle([0, 0, sheet_w, header_h], fill=(22, 25, 32))
        draw.text((pad, 16), hdr, fill=(240, 242, 246), font=font_hdr)

        for idx, tile in enumerate(tiles):
            r, c = divmod(idx, cols)
            x0 = pad + c * (cell_w + pad)
            y0 = header_h + pad + r * (cell_h + pad)
            with Image.open(tile["path"]) as im:
                if im.size != (tw, th):
                    im = im.resize((tw, th))
                canvas.paste(im.convert("RGB"), (x0, y0))
            draw.rectangle([x0, y0 + th, x0 + cell_w, y0 + cell_h], fill=(24, 27, 34))
            txt = (
                f"#{tile['index']:02d} | f{tile['frame']:04d} | {tile['t']:.2f}s | "
                f"{tile['label']} | {tile['render_s']:.2f} s/f"
            )
            draw.text((x0 + 8, y0 + th + 8), txt, fill=(225, 229, 236), font=font)

        canvas.save(out_sheet_path)
        return True

    def render_approval_stills(
        self,
        frames: List[int],
        out_sheet_path: Union[str, Path],
        scale_pct: int = 50,
        labels: Optional[List[str]] = None,
        fps: Optional[int] = None,
    ) -> dict:
        """Render keyframe approval stills at `scale_pct%`, time each frame, and compose a numbered sheet."""
        if not frames:
            raise ValueError("render_approval_stills requires at least one frame index")
        scene = bpy.context.scene
        prev_pct = scene.render.resolution_percentage
        prev_fmt = scene.render.image_settings.file_format
        prev_fp = scene.render.filepath
        prev_frame = scene.frame_current
        eff_fps = int(fps or scene.render.fps or 30)

        out_sheet = Path(out_sheet_path)
        out_sheet.parent.mkdir(parents=True, exist_ok=True)
        tiles_dir = out_sheet.parent / f"{out_sheet.stem}_tiles"
        tiles_dir.mkdir(parents=True, exist_ok=True)

        scene.render.resolution_percentage = int(scale_pct)
        scene.render.image_settings.file_format = "PNG"

        tiles: List[dict] = []
        try:
            for idx, f in enumerate(frames):
                f_int = int(f)
                scene.frame_set(f_int)
                tile_fp = tiles_dir / f"tile_{idx + 1:02d}_f{f_int:04d}.png"
                scene.render.filepath = str(tile_fp)
                t0 = time.perf_counter()
                bpy.ops.render.render(write_still=True)
                dt = time.perf_counter() - t0
                lbl = str(labels[idx]) if (labels and idx < len(labels)) else f"Frame {f_int}"
                tiles.append({
                    "index": idx + 1,
                    "frame": f_int,
                    "t": round((f_int - 1) / float(eff_fps), 3),
                    "label": lbl,
                    "render_s": round(dt, 3),
                    "path": str(tile_fp),
                })
        finally:
            scene.render.resolution_percentage = prev_pct
            scene.render.image_settings.file_format = prev_fmt
            scene.render.filepath = prev_fp
            scene.frame_set(prev_frame)

        total_s = sum(t["render_s"] for t in tiles)
        avg_s = total_s / max(1, len(tiles))
        manifest = {
            "scale_pct": int(scale_pct),
            "fps": eff_fps,
            "total_render_s": round(total_s, 3),
            "avg_s_per_frame": round(avg_s, 3),
            "tiles": tiles,
        }
        manifest_path = out_sheet.with_suffix(".json")
        manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

        sheet_ok = self._compose_contact_sheet_with_pil(manifest, out_sheet)
        if not sheet_ok:
            py_exe = shutil.which("python3") or sys.executable
            if py_exe and Path(py_exe) != Path(sys.executable):
                helper = (
                    "import json, sys\n"
                    "from pathlib import Path\n"
                    "sys.path.insert(0, str(Path(sys.argv[1]).resolve()))\n"
                    "from cinema_camera import CinemaDirectorRig\n"
                    "m = json.loads(Path(sys.argv[2]).read_text(encoding='utf-8'))\n"
                    "ok = CinemaDirectorRig._compose_contact_sheet_with_pil(m, Path(sys.argv[3]))\n"
                    "sys.exit(0 if ok else 1)\n"
                )
                try:
                    res = subprocess.run(
                        [py_exe, "-c", helper, str(Path(__file__).resolve().parent), str(manifest_path), str(out_sheet)],
                        capture_output=True, text=True, timeout=30,
                    )
                    sheet_ok = (res.returncode == 0 and out_sheet.exists())
                except Exception:
                    sheet_ok = False

        print(
            f"[APPROVAL_STILLS] {len(tiles)} tiles @ {scale_pct}% | avg={avg_s:.2f}s/f | "
            f"sheet={out_sheet if sheet_ok else 'PIL_UNAVAILABLE (tiles+JSON saved)'}"
        )
        return {
            "sheet_path": str(out_sheet) if sheet_ok else None,
            "manifest_path": str(manifest_path),
            "tiles": tiles,
            "total_render_s": round(total_s, 3),
            "avg_s_per_frame": round(avg_s, 3),
        }
