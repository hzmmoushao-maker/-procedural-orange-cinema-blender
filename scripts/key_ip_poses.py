#!/usr/bin/env python3
"""Clean Green-Screen Chroma-Key, Grid Splitter, Dual-Eye Anatomical Lip-Sync Calibrator
& Local-Skin Original-Mouth Eraser for IP Pose Sheets (v8.3.0).

Takes a 2x2 or 4x2 chroma-green (#00FF00) pose sheet, splits cells cleanly, removes green
screen with HSV + aggressive spill suppression & 1px edge erosion (ZERO green fringe!),
trims transparent margins, and (with `--auto-mouth`, default ON!):
  1. Detects the white-hair host's DUAL EYES (`blue_iris` -> `white_sclera` -> `blush_core`)
     inside the head region to recover exact `inter_eye_dist` (`D_eye`), face midline, and
     `head_roll` (completely immune to ears, neck shadows, props, and cool/warm lighting!).
  2. Locates the true drawn mouth BELOW the nose band (`v_h` nose-skip) and computes an
     anatomically proportionate `widthRatio` for transparent-background `mouth_*.png` sprites.
  3. Cleanly erases the original static drawn mouth using local-skin `cv2.inpaint` (default ON,
     opt-out via `--keep-original-mouth`) so warm-lit AND cool-lit faces NEVER suffer from
     hardcoded peach ovals or double-mouth bleed-through!
  4. Emits `<out_dir>/manifest.json`, `<out_dir>/manifest_browser.js`, and a 5-column zoomed
     diagnostic `qa_lipsync.png` (`DETECT + closed / small / open / wide_o`).
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw

SKILL_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MOUTHS_DIR = SKILL_ROOT / "assets" / "default_ip" / "mouths"
MOUTH_STATES = ("closed", "small", "open", "wide_o")
UPPER_LIP_RATIO = 0.25


def chroma_key_clean(bgr: np.ndarray) -> np.ndarray:
    """Return RGBA uint8 array with zero green fringe via HSV mask + green-spill clamp."""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    b, g, r = cv2.split(bgr.astype(np.float32))

    # Core green-screen matte (hue 35..95, saturated green dominant over R & B)
    green_dom = g - np.maximum(r, b)
    mask_bg = (hsv[:, :, 0] >= 35) & (hsv[:, :, 0] <= 95) & (hsv[:, :, 1] >= 55) & (green_dom > 18.0)

    # Flood-fill from outer border so green eyes/clothing inside closed outlines stay protected
    h, w = mask_bg.shape
    flood = np.zeros((h + 2, w + 2), dtype=np.uint8)
    mask_u8 = mask_bg.astype(np.uint8) * 255
    for x in range(w):
        if mask_u8[0, x] == 255:
            cv2.floodFill(mask_u8, flood, (x, 0), 128)
        if mask_u8[h - 1, x] == 255:
            cv2.floodFill(mask_u8, flood, (x, h - 1), 128)
    for y in range(h):
        if mask_u8[y, 0] == 255:
            cv2.floodFill(mask_u8, flood, (0, y), 128)
        if mask_u8[y, w - 1] == 255:
            cv2.floodFill(mask_u8, flood, (w - 1, y), 128)

    bg_final = (mask_u8 == 128) | ((hsv[:, :, 0] >= 42) & (hsv[:, :, 0] <= 84) & (green_dom > 55.0))
    alpha = (~bg_final).astype(np.uint8) * 255

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    alpha = cv2.erode(alpha, kernel, iterations=1)
    alpha = cv2.GaussianBlur(alpha, (3, 3), 0.5)

    spill = (green_dom > 8.0) & (alpha > 0)
    g_clean = np.where(spill, np.minimum(g, np.maximum(r, b) + 4.0), g)

    rgba = np.dstack([
        np.clip(r, 0, 255).astype(np.uint8),
        np.clip(g_clean, 0, 255).astype(np.uint8),
        np.clip(b, 0, 255).astype(np.uint8),
        alpha,
    ])
    return rgba


def _find_coarse_head_blush_box(rgba: np.ndarray) -> Optional[Tuple[int, int, int, int, float, float]]:
    """Locate the face's terracotta blush core in the upper head band to bound eye search
    strictly to the head (preventing white shirts or shiny props from masquerading as sclera)."""
    H, W = rgba.shape[:2]
    r = rgba[:, :, 0].astype(np.float32)
    g = rgba[:, :, 1].astype(np.float32)
    b = rgba[:, :, 2].astype(np.float32)
    valid = rgba[:, :, 3] > 200
    full_body = (H / float(max(1, W))) > 2.0
    y0_h = int(H * 0.05)
    y1_h = int(H * (0.28 if full_body else 0.48))

    blush = np.zeros((H, W), dtype=np.uint8)
    mask_b = (
        valid
        & (r >= 158) & (r <= 252)
        & (g >= 75) & (g <= 188)
        & (b >= 50) & (b <= 158)
        & ((r - b) >= 40)
        & ((r - g) >= 20)
    )
    blush[y0_h:y1_h, :] = mask_b[y0_h:y1_h, :].astype(np.uint8) * 255
    kx = max(7, W // (18 if full_body else 22))
    ky = max(5, H // 95)
    blush_c = cv2.morphologyEx(blush, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kx, ky)))
    n_lbl, _lbl, st, cen = cv2.connectedComponentsWithStats(blush_c)
    best_i, best_score = -1, -1.0
    for i in range(1, n_lbl):
        area = int(st[i, cv2.CC_STAT_AREA])
        bw_i, bh_i = int(st[i, cv2.CC_STAT_WIDTH]), int(st[i, cv2.CC_STAT_HEIGHT])
        if area < 20 or bw_i < bh_i * 0.85:
            continue
        cx_i, cy_i = float(cen[i][0]), float(cen[i][1])
        # Verify opaque face skin sits directly below the blush band (rejects ears/collars/hands!)
        sy0 = min(H - 1, int(st[i, cv2.CC_STAT_TOP] + bh_i))
        sy1 = min(H, sy0 + max(10, int(bw_i * 0.45)))
        sx0 = max(0, int(cx_i - bw_i * 0.35))
        sx1 = min(W, int(cx_i + bw_i * 0.35))
        skin_below = (
            float(np.mean(valid[sy0:sy1, sx0:sx1] & (r[sy0:sy1, sx0:sx1] > 180) & (g[sy0:sy1, sx0:sx1] > 140)))
            if sy1 > sy0 and sx1 > sx0
            else 0.0
        )
        if skin_below < 0.25:
            continue
        y_weight = 1.25 - 0.5 * (cy_i / float(max(1, y1_h)))
        sc = area * y_weight * (0.4 + skin_below)
        if sc > best_score:
            best_score = sc
            best_i = i
    if best_i < 0:
        return None
    bx0 = int(st[best_i, cv2.CC_STAT_LEFT])
    by0 = int(st[best_i, cv2.CC_STAT_TOP])
    bw = int(st[best_i, cv2.CC_STAT_WIDTH])
    bh = int(st[best_i, cv2.CC_STAT_HEIGHT])
    return (bx0, by0, bx0 + bw, by0 + bh, float(cen[best_i][0]), float(cen[best_i][1]))


def detect_eye_pair(
    rgba: np.ndarray,
) -> Tuple[Optional[Tuple[Tuple[float, float], Tuple[float, float], float, float]], str]:
    """Detect `(left_eye, right_eye, inter_eye_dist, head_roll_deg)` via 3-tier anatomical lock:
      1. `blue_iris`: signature pale sky-blue irises directly above nose-bridge blush
      2. `white_sclera`: pure neutral sclera whites for half-lidded/squinting poses
      3. `blush_core`: clean fallback derived from inner blush geometry
    """
    H, W = rgba.shape[:2]
    r = rgba[:, :, 0].astype(np.float32)
    g = rgba[:, :, 1].astype(np.float32)
    b = rgba[:, :, 2].astype(np.float32)
    valid = rgba[:, :, 3] > 200
    full_body = (H / float(max(1, W))) > 2.0
    y0_h = int(H * 0.05)
    y1_h = int(H * (0.28 if full_body else 0.48))

    head_box = _find_coarse_head_blush_box(rgba)
    if head_box is not None:
        hbx0, hby0, hbx1, hby1, hbcx, hbcy = head_box
        hbw = max(36, hbx1 - hbx0)
        hbh = max(12, hby1 - hby0)
        # Eyes sit directly above or overlapping the blush band (never below chin!)
        ex_min = max(0, int(hbcx - hbw * 0.84))
        ex_max = min(W, int(hbcx + hbw * 0.84))
        ey_min = max(y0_h, int(hby0 - hbw * 0.55))
        ey_max = min(y1_h, int(hby1 + hbh * 0.10))
        max_eye_dx = max(W * 0.14, hbw * 0.92)
    else:
        ex_min, ex_max, ey_min, ey_max = 0, W, y0_h, y1_h
        max_eye_dx = W * 0.42

    def score_pairs(mask_bin: np.ndarray, min_blush: float = 0.15):
        m = np.zeros((H, W), dtype=np.uint8)
        m[ey_min:ey_max, ex_min:ex_max] = mask_bin[ey_min:ey_max, ex_min:ex_max].astype(np.uint8) * 255
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
        n, _lbl, st, cen = cv2.connectedComponentsWithStats(m)
        blobs = []
        for i in range(1, n):
            area = int(st[i, cv2.CC_STAT_AREA])
            bw_i, bh_i = int(st[i, cv2.CC_STAT_WIDTH]), int(st[i, cv2.CC_STAT_HEIGHT])
            if area < max(10, int(W * H * 0.00008)):
                continue
            if max(bw_i, bh_i) > min(W * 0.22, max_eye_dx * 0.58):
                continue
            if bw_i > bh_i * 5.0 or bh_i > bw_i * 3.5:
                continue
            blobs.append((area, float(cen[i][0]), float(cen[i][1]), bw_i, bh_i))
        blobs.sort(reverse=True)
        best, best_sc = None, -1.0
        for i in range(min(12, len(blobs))):
            for j in range(i + 1, min(12, len(blobs))):
                a1, x1, y1, _w1, _h1 = blobs[i]
                a2, x2, y2, _w2, _h2 = blobs[j]
                dx = abs(x2 - x1)
                dy = abs(y2 - y1)
                if dx < max(16.0, W * 0.055) or dx > max_eye_dx:
                    continue
                if dy > dx * 0.40:
                    continue
                sim = min(a1, a2) / float(max(a1, a2))
                if sim < 0.25:
                    continue
                mx, my = int((x1 + x2) * 0.5), int((y1 + y2) * 0.5)
                rx0, rx1 = max(0, mx - int(dx * 0.55)), min(W, mx + int(dx * 0.55))
                ry0, ry1 = max(0, my + int(dx * 0.02)), min(H, my + int(dx * 0.50))
                if rx1 <= rx0 or ry1 <= ry0:
                    continue
                sr, sg, sb = r[ry0:ry1, rx0:rx1], g[ry0:ry1, rx0:rx1], b[ry0:ry1, rx0:rx1]
                bf = float(np.mean((sr - sb > 28) & (sr - sg > 14) & (sr > 150)))
                if bf < min_blush:
                    continue
                sy0, sy1 = min(H - 1, my + int(dx * 0.40)), min(H, my + int(dx * 1.15))
                sx0, sx1 = max(0, mx - int(dx * 0.45)), min(W, mx + int(dx * 0.45))
                skin_f = (
                    float(np.mean(valid[sy0:sy1, sx0:sx1] & (r[sy0:sy1, sx0:sx1] > 175) & (g[sy0:sy1, sx0:sx1] > 135)))
                    if sy1 > sy0 and sx1 > sx0
                    else 0.0
                )
                if skin_f < 0.30:
                    continue
                sc = (a1 + a2) * sim * (bf ** 1.3) * (0.5 + skin_f) * (1.0 - 0.5 * (dy / max(1.0, dx)))
                if sc > best_sc:
                    best_sc = sc
                    L, R = ((x1, y1), (x2, y2)) if x1 < x2 else ((x2, y2), (x1, y1))
                    best = (L, R, math.hypot(R[0] - L[0], R[1] - L[1]), math.degrees(math.atan2(R[1] - L[1], R[0] - L[0])))
        return best

    # Tier 1: Sky-blue iris pair
    iris_mask = valid & (b > r + 14) & (g > r + 4) & (b >= 115) & (r <= 215) & (b - r <= 125)
    pair = score_pairs(iris_mask, min_blush=0.15)
    if pair is not None:
        return pair, "blue_iris"

    # Tier 2: Crisp neutral white sclera pair (handles half-lidded/squinting eyes!)
    sclera_mask = valid & (r >= 205) & (g >= 205) & (b >= 205) & ((r - b) <= 10) & (np.abs(r - g) <= 12)
    pair = score_pairs(sclera_mask, min_blush=0.14)
    if pair is not None:
        return pair, "white_sclera"

    # Tier 3: Inner blush core fallback
    if head_box is not None:
        hbx0, _hby0, hbx1, _hby1, hbcx, hbcy = head_box
        D = max(24.0, (hbx1 - hbx0) * 0.48)
        return ((hbcx - D * 0.5, hbcy - D * 0.24), (hbcx + D * 0.5, hbcy - D * 0.24), D, 0.0), "blush_core"
    return None, "none"


def detect_mouth_anchor_detailed(
    rgba: np.ndarray,
) -> Tuple[Dict[str, float], str, Optional[Tuple], Optional[np.ndarray]]:
    """Return `(anchor_dict, detect_mode, eye_pair, filled_mouth_mask_u8)` using dual-eye
    anatomical coordinates with explicit nose-skip and grin-safe border filtering."""
    H, W = rgba.shape[:2]
    r = rgba[:, :, 0].astype(np.float32)
    g = rgba[:, :, 1].astype(np.float32)
    b = rgba[:, :, 2].astype(np.float32)
    valid = rgba[:, :, 3] > 200
    luma = 0.299 * r + 0.587 * g + 0.114 * b
    full_body = (H / float(max(1, W))) > 2.0

    pair, mode = detect_eye_pair(rgba)
    if pair is None:
        return (
            {
                "x": 0.5,
                "y": 0.224 if full_body else 0.35,
                "widthRatio": 0.09,
                "rotateDeg": 0.0,
            },
            "fallback",
            None,
            None,
        )

    (lx, ly), (rx, ry), D, roll = pair
    ex, ey = (lx + rx) * 0.5, (ly + ry) * 0.5
    rad = math.radians(roll)
    ux, uy = math.cos(rad), math.sin(rad)
    dx_n, dy_n = -math.sin(rad), math.cos(rad)

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rx_m = xx - ex
    ry_m = yy - ey
    u_h = (rx_m * ux + ry_m * uy) / max(1.0, D)
    v_h = (rx_m * dx_n + ry_m * dy_n) / max(1.0, D)

    # Search below eyes (`v_h >= 0.36`, wide `|u_h| <= 0.68`, down to `1.42` for jaw-drop open mouths!)
    roi_mask = valid & (np.abs(u_h) <= 0.68) & (v_h >= 0.36) & (v_h <= 1.42)
    # Only reject components touching the CHIN / NECK / OUTER-SIDE rim (NOT upper grin corners!)
    chin_outer_rim = valid & (
        ((v_h >= 1.34) & (v_h <= 1.44) & (np.abs(u_h) <= 0.70))
        | ((np.abs(u_h) >= 0.63) & (np.abs(u_h) <= 0.70) & (v_h >= 0.36) & (v_h <= 1.44))
    )
    # Exclude blush pixels at top of ROI (`v_h < 0.52`) so blush never bridges into mouth,
    # while ALLOWING crimson/coral tongue pixels inside open mouths lower down (`v_h >= 0.52`)!
    is_blush = (v_h < 0.54) & (r >= 168) & ((r - b) >= 40) & ((r - g) >= 20) & (g >= 90) & (luma >= 112)
    mouth_px = roi_mask & (~is_blush) & ((luma < 142) | ((r - g > 30) & (g < 165) & (r > 90)))

    ys_r, xs_r = np.where(roi_mask)
    if len(ys_r) < 10:
        w_ratio = max(0.060, min(0.200, (D * 0.52) / float(W)))
        return (
            {
                "x": round(float((ex + dx_n * D * 0.70) / float(W)), 4),
                "y": round(float((ey + dy_n * D * 0.70) / float(H)), 4),
                "widthRatio": round(float(w_ratio), 4),
                "rotateDeg": round(float(max(-14.0, min(14.0, roll))), 1),
            },
            mode,
            pair,
            None,
        )

    y0, y1 = int(ys_r.min()), int(ys_r.max()) + 1
    x0, x1 = int(xs_r.min()), int(xs_r.max()) + 1
    sub_m = mouth_px[y0:y1, x0:x1].astype(np.uint8) * 255
    sub_rim = chin_outer_rim[y0:y1, x0:x1]
    # Horizontally close tiny gaps along thin curved smiles (`ip_wallet_shield`, `shrug_both_hands`)
    sub_mc = cv2.morphologyEx(sub_m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 3)))
    n2, l2, st2, cen2 = cv2.connectedComponentsWithStats(sub_mc)

    cands = []
    frag_blobs = []
    for j in range(1, n2):
        area = int(st2[j, cv2.CC_STAT_AREA])
        if area < 4:
            continue
        comp = l2 == j
        # Reject chin outline / collar / side hair touching lower or outer ROI rim
        if np.any(comp & sub_rim):
            continue
        mw_l = int(st2[j, cv2.CC_STAT_WIDTH])
        mh_l = int(st2[j, cv2.CC_STAT_HEIGHT])
        cx_g = x0 + float(cen2[j][0])
        cy_g = y0 + float(cen2[j][1])
        u_c = ((cx_g - ex) * ux + (cy_g - ey) * uy) / max(1.0, D)
        v_c = ((cx_g - ex) * dx_n + (cy_g - ey) * dy_n) / max(1.0, D)
        # Explicitly skip tiny nose dots (`v_c < 0.64` and narrow `mw_l < 0.18*D`)
        if mw_l < D * 0.18 and v_c < 0.64:
            continue
        if abs(u_c) > 0.42 or v_c < 0.44 or v_c > 1.24:
            continue
        comp_u8 = comp.astype(np.uint8) * 255
        cnts, _ = cv2.findContours(comp_u8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(comp_u8, cnts, -1, 255, thickness=cv2.FILLED)
        full_m = np.zeros((H, W), dtype=np.uint8)
        full_m[y0:y1, x0:x1] = comp_u8
        frag_blobs.append((u_c, v_c, full_m))
        if mw_l < max(5, D * 0.13):
            continue
        top_g = y0 + int(st2[j, cv2.CC_STAT_TOP])
        v_pen = math.exp(-((v_c - 0.70) / 0.25) ** 2)
        u_pen = math.exp(-((u_c) / 0.26) ** 2)
        w_bonus = min(2.4, mw_l / max(1.0, D * 0.26))
        sc = (math.sqrt(area) * 0.45 + mw_l * 0.90) * w_bonus * v_pen * u_pen
        cands.append((sc, cx_g, top_g, mw_l, mh_l, full_m, u_c, v_c))

    cands.sort(key=lambda item: item[0], reverse=True)
    mouth_mask = None
    if cands:
        _, cx_g, top_g, mw_l, mh_l, mouth_mask, win_u, win_v = cands[0]
        # Merge any sibling smile fragments on the same horizontal mouth line (e.g. broken curve dimples!)
        merged = mouth_mask.copy()
        for fu, fv, fm in frag_blobs:
            if abs(fv - win_v) <= 0.18 and abs(fu - win_u) <= 0.48:
                merged = cv2.bitwise_or(merged, fm)
        mouth_mask = merged
        mys, mxs = np.where(mouth_mask > 0)
        if len(mxs) > 0:
            cx_g = float(mxs.min() + mxs.max()) * 0.5
            top_g = int(mys.min())
            mh_l = int(mys.max() - mys.min()) + 1
        ax = cx_g / float(W)
        ay = (top_g + min(mh_l * 0.20, D * 0.06)) / float(H)
    else:
        ax = (ex + dx_n * D * 0.70) / float(W)
        ay = (ey + dy_n * D * 0.70) / float(H)

    # Pure transparent mouth width (zero giant peach oval!): ~0.52 * D / W
    w_ratio = max(0.060, min(0.200, (D * 0.52) / float(W)))
    return (
        {
            "x": round(float(ax), 4),
            "y": round(float(ay), 4),
            "widthRatio": round(float(w_ratio), 4),
            "rotateDeg": round(float(max(-14.0, min(14.0, roll))), 1),
        },
        mode,
        pair,
        mouth_mask,
    )


def detect_mouth_anchor(rgba: np.ndarray) -> Dict[str, float]:
    """Auto-calibrate mouthAnchor `{x, y, widthRatio, rotateDeg}` on any white-hair IP pose PNG."""
    anc, _mode, _pair, _mask = detect_mouth_anchor_detailed(rgba)
    return anc


def _build_mouth_mask_around_anchor(rgba: np.ndarray, anc: Dict[str, float]) -> Optional[np.ndarray]:
    """Segment the original drawn mouth strictly inside a localized box around an explicit anchor
    (used when `--mouth-override` supplies exact coordinates so mouth erasure still works!)."""
    H, W = rgba.shape[:2]
    ax, ay = float(anc["x"]) * W, float(anc["y"]) * H
    mw = max(12.0, float(anc["widthRatio"]) * W)
    mh = mw * 0.75
    x0 = max(0, int(round(ax - mw * 0.62)))
    x1 = min(W, int(round(ax + mw * 0.62)))
    y0 = max(0, int(round(ay - mh * 0.32)))
    y1 = min(H, int(round(ay + mh * 0.92)))
    if x1 <= x0 + 4 or y1 <= y0 + 4:
        return None
    sub = rgba[y0:y1, x0:x1]
    r, g, b, a = sub[:, :, 0].astype(np.float32), sub[:, :, 1].astype(np.float32), sub[:, :, 2].astype(np.float32), sub[:, :, 3]
    luma = 0.299 * r + 0.587 * g + 0.114 * b
    m = ((a > 200) & ((luma < 148) | ((r - g > 30) & (g < 165) & (r > 90)))).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 3)))
    # Reject components touching the bottom border (chin outline!)
    n, lbl, st, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros_like(m)
    sh = y1 - y0
    for j in range(1, n):
        if int(st[j, cv2.CC_STAT_TOP]) + int(st[j, cv2.CC_STAT_HEIGHT]) >= sh - 1:
            continue
        if int(st[j, cv2.CC_STAT_AREA]) < 4:
            continue
        comp = (lbl == j).astype(np.uint8) * 255
        cnts, _ = cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(comp, cnts, -1, 255, thickness=cv2.FILLED)
        keep = cv2.bitwise_or(keep, comp)
    if int(np.sum(keep > 0)) < 4:
        return None
    full = np.zeros((H, W), dtype=np.uint8)
    full[y0:y1, x0:x1] = keep
    return full


def erase_original_mouth(
    rgba: np.ndarray,
    mouth_mask: Optional[np.ndarray],
    eye_pair: Optional[Tuple] = None,
) -> np.ndarray:
    """Cleanly remove the original static drawn mouth using local-skin `cv2.inpaint` (Telea)
    so BOTH warm-lit AND cool-blue-lit faces stay 100% seamless under transparent `mouth_*.png`!"""
    if mouth_mask is None or int(np.sum(mouth_mask > 0)) < 4:
        return rgba.copy()

    H, W = rgba.shape[:2]
    out = rgba.copy()
    alpha = out[:, :, 3]
    D = float(eye_pair[2]) if eye_pair is not None else max(40.0, W * 0.18)

    # Dilate slightly (3-5px scaled to head size) to wipe dark/pink anti-alias fringes of original mouth
    dil_r = max(3, min(6, int(round(D * 0.062))))
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (dil_r * 2 + 1, dil_r * 2 + 1))
    erase_m = cv2.dilate(mouth_mask, k, iterations=1)
    erase_m = np.where(alpha > 180, erase_m, 0).astype(np.uint8)
    if int(np.sum(erase_m > 0)) < 4:
        return out

    inner_face = cv2.erode((alpha > 200).astype(np.uint8) * 255, np.ones((5, 5), np.uint8))
    erase_m = cv2.bitwise_and(erase_m, inner_face)
    if int(np.sum(erase_m > 0)) < 4:
        return out

    bgr = cv2.cvtColor(out[:, :, :3], cv2.COLOR_RGB2BGR)
    inpainted_bgr = cv2.inpaint(bgr, erase_m, max(5, dil_r + 3), cv2.INPAINT_TELEA)
    inpainted_rgb = cv2.cvtColor(inpainted_bgr, cv2.COLOR_BGR2RGB)

    ring_outer = cv2.dilate(erase_m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)), iterations=1)
    ring = (ring_outer > 0) & (erase_m == 0) & (alpha > 200)
    ring_rgb = out[:, :, :3].astype(np.float32)
    ring_luma = 0.299 * ring_rgb[:, :, 0] + 0.587 * ring_rgb[:, :, 1] + 0.114 * ring_rgb[:, :, 2]
    ring_blush = (ring_rgb[:, :, 0] - ring_rgb[:, :, 2] >= 46) & (ring_rgb[:, :, 0] - ring_rgb[:, :, 1] >= 24)
    clean_skin = ring & (ring_luma >= 182) & (~ring_blush)

    if int(np.sum(clean_skin)) >= 12:
        med_skin = np.median(ring_rgb[clean_skin], axis=0)
        # Fully replace dark/crimson interior residuals with smooth local skin median!
        inp_f = inpainted_rgb.astype(np.float32)
        color_dist = np.linalg.norm(inp_f - med_skin[None, None, :], axis=2)
        resid_w = np.clip((color_dist - 4.0) / 22.0, 0.0, 0.98)[:, :, None]
        clean_fill = inp_f * (1.0 - resid_w) + med_skin[None, None, :] * resid_w
        inpainted_rgb = np.clip(clean_fill, 0, 255).astype(np.uint8)

    # Soft 1.2px feathered mask composite so edge transition is invisible
    soft_a = cv2.GaussianBlur(erase_m.astype(np.float32) / 255.0, (5, 5), 0.9)[:, :, None]
    blended = out[:, :, :3].astype(np.float32) * (1.0 - soft_a) + inpainted_rgb.astype(np.float32) * soft_a
    out[:, :, :3] = np.clip(blended, 0, 255).astype(np.uint8)
    return out


def _composite_mouth_preview(im: Image.Image, anc: Dict[str, float], mspr: Image.Image) -> Image.Image:
    rw, rh = im.size
    mw = max(4, int(round(rw * float(anc["widthRatio"]))))
    mh = max(4, int(round(mw * (mspr.height / float(max(1, mspr.width))))))
    m = mspr.resize((mw, mh), Image.Resampling.LANCZOS)
    ax, ay = rw * float(anc["x"]), rh * float(anc["y"])
    rot_deg = float(anc.get("rotateDeg", 0.0))
    dy_p = mh * (UPPER_LIP_RATIO - 0.5)
    if abs(rot_deg) > 0.05:
        m_rot = m.rotate(-rot_deg, expand=True, resample=Image.Resampling.BICUBIC)
        theta = math.radians(rot_deg)
        px = int(round(ax - (m_rot.width * 0.5 - dy_p * math.sin(theta))))
        py = int(round(ay - (m_rot.height * 0.5 + dy_p * math.cos(theta))))
        m_final = m_rot
    else:
        px = int(round(ax - mw * 0.5))
        py = int(round(ay - mh * UPPER_LIP_RATIO))
        m_final = m
    out = im.copy()
    layer = Image.new("RGBA", out.size, (0, 0, 0, 0))
    layer.paste(m_final, (px, py))
    out.alpha_composite(layer)
    return out


def _parse_overrides(raw_list: Optional[List[str]]) -> Dict[str, Dict[str, float]]:
    overrides: Dict[str, Dict[str, float]] = {}
    for raw in (raw_list or []):
        if ":" not in raw:
            continue
        name, vals = raw.split(":", 1)
        parts = [float(p.strip()) for p in vals.split(",") if p.strip()]
        if len(parts) >= 3:
            overrides[name.strip()] = {
                "x": round(parts[0], 4),
                "y": round(parts[1], 4),
                "widthRatio": round(parts[2], 4),
                "rotateDeg": round(parts[3], 1) if len(parts) >= 4 else 0.0,
            }
    return overrides


def write_custom_manifests(
    png_paths: List[Path],
    out_dir: Path,
    mouths_dir: Path = DEFAULT_MOUTHS_DIR,
    qa_lipsync_out: Optional[Path] = None,
    erase_mouth: bool = True,
    mouth_overrides: Optional[Dict[str, Dict[str, float]]] = None,
    skip_poses: Optional[set] = None,
) -> Dict[str, dict]:
    """Auto-calibrate `mouthAnchor` via dual-eye anatomical detection for every pose PNG,
    optionally cleanly erase the original static mouth (`erase_mouth=True`), write
    `manifest.json` + `manifest_browser.js`, and render a 5-column zoomed diagnostic
    `qa_lipsync.png` (`DETECT + closed / small / open / wide_o`)."""
    custom_poses: Dict[str, dict] = {}
    diag_records = []
    overrides = mouth_overrides or {}
    skip_set = skip_poses or {"pose_window_peek"}

    for fp in png_paths:
        orig_im = Image.open(fp).convert("RGBA")
        orig_rgba = np.asarray(orig_im)
        full_body = (orig_im.height / float(max(1, orig_im.width))) > 2.0

        if fp.stem in skip_set:
            custom_poses[fp.stem] = {
                "framing": "edge_peek",
                "mouthEnabled": False,
                "mouthAnchor": None,
                "autoCalibrated": False,
            }
            continue

        anc, mode, pair, mouth_mask = detect_mouth_anchor_detailed(orig_rgba)
        if fp.stem in overrides:
            anc = dict(overrides[fp.stem])
            mode = "override"
            mouth_mask = _build_mouth_mask_around_anchor(orig_rgba, anc)
        elif mouth_mask is None:
            mouth_mask = _build_mouth_mask_around_anchor(orig_rgba, anc)

        clean_im = orig_im
        if erase_mouth and mouth_mask is not None:
            clean_rgba = erase_original_mouth(orig_rgba, mouth_mask, eye_pair=pair)
            clean_im = Image.fromarray(clean_rgba, mode="RGBA")
            clean_im.save(fp)

        custom_poses[fp.stem] = {
            "framing": "full_body" if full_body else "upper_body",
            "mouthEnabled": True,
            "mouthAnchor": anc,
            "mouthErased": bool(erase_mouth and mouth_mask is not None),
            "detectMode": mode,
            "autoCalibrated": mode != "override",
        }
        diag_records.append((fp.stem, orig_im, clean_im, anc, mode, pair))
        print(
            f"AUTO_MOUTH [{mode:12s}]: {fp.stem} -> x={anc['x']}, y={anc['y']}, "
            f"w={anc['widthRatio']}, rot={anc['rotateDeg']} (erased={bool(erase_mouth and mouth_mask is not None)})"
        )

    manifest = {
        "character_id": "custom_script_ip_extension",
        "version": "8.3.0",
        "mouth_upper_lip_ratio": UPPER_LIP_RATIO,
        "custom_poses": custom_poses,
    }
    m_json = out_dir / "manifest.json"
    m_json.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    m_js = out_dir / "manifest_browser.js"
    m_js.write_text(
        "// Auto-generated custom IP lip-sync manifest (v8.3.0) for file:// 2.5D HTML stages\n"
        f"window.IP_CUSTOM_MANIFEST = {json.dumps(manifest, separators=(',', ':'), ensure_ascii=False)};\n",
        encoding="utf-8",
    )
    print(f"CUSTOM_MANIFEST_READY: {m_json} & {m_js}")

    # Render 5-column zoomed diagnostic lip-sync QA sheet: [DETECT | closed | small | open | wide_o]
    if qa_lipsync_out is not None and mouths_dir.exists() and diag_records:
        mouth_imgs = {}
        for st in MOUTH_STATES:
            mfp = mouths_dir / f"mouth_{st}.png"
            if mfp.exists():
                mouth_imgs[st] = Image.open(mfp).convert("RGBA")
        if len(mouth_imgs) == 4:
            cw, ch = 220, 220
            sheet = Image.new("RGB", (cw * 5, ch * len(diag_records)), (236, 236, 235))
            d = ImageDraw.Draw(sheet)
            for row, (stem, orig_im, clean_im, anc, mode, pair) in enumerate(diag_records):
                w, h = clean_im.size
                cy = int(h * anc["y"])
                cx = int(w * anc["x"])
                half = max(56, int(w * anc["widthRatio"] * 2.8))
                if pair is not None:
                    half = max(half, int(pair[2] * 1.35))
                x0, x1 = max(0, cx - half), min(w, cx + half)
                y0, y1 = max(0, cy - int(half * 1.25)), min(h, cy + int(half * 0.78))

                # Column 0: Original face with green eye crosses + red detected mouth anchor box
                det_im = orig_im.copy()
                dd = ImageDraw.Draw(det_im)
                if pair is not None:
                    (lx, ly), (rx, ry), _D, _roll = pair
                    for (px_e, py_e) in ((lx, ly), (rx, ry)):
                        dd.line([(px_e - 6, py_e), (px_e + 6, py_e)], fill=(0, 200, 40, 255), width=2)
                        dd.line([(px_e, py_e - 6), (px_e, py_e + 6)], fill=(0, 200, 40, 255), width=2)
                mw_px = w * anc["widthRatio"]
                dd.rectangle(
                    [cx - mw_px * 0.5, cy - mw_px * 0.18, cx + mw_px * 0.5, cy + mw_px * 0.55],
                    outline=(255, 25, 25, 255),
                    width=2,
                )
                dd.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(255, 25, 25, 255))

                cols_imgs = [("DETECT:" + mode, det_im)] + [
                    (st, _composite_mouth_preview(clean_im, anc, mouth_imgs[st])) for st in MOUTH_STATES
                ]
                for col, (lbl, comp) in enumerate(cols_imgs):
                    crop = comp.crop((x0, y0, max(x0 + 4, x1), max(y0 + 4, y1)))
                    crop.thumbnail((cw - 10, ch - 24), Image.Resampling.LANCZOS)
                    cell = Image.new("RGB", (cw, ch), (240, 240, 238))
                    cell.paste(crop, ((cw - crop.width) // 2, 20 + (ch - 24 - crop.height) // 2), crop)
                    sheet.paste(cell, (col * cw, row * ch))
                    d.text((col * cw + 6, row * ch + 4), f"{stem}:{lbl}", fill=(20, 20, 24))
            qa_lipsync_out.parent.mkdir(parents=True, exist_ok=True)
            sheet.save(qa_lipsync_out)
            print(f"QA_LIPSYNC_SHEET: {qa_lipsync_out}")

    return custom_poses


def split_and_key_sheet(sheet_path: Path, names: list, cols: int, rows: int, out_dir: Path, margin_px: int = 8):
    out_dir.mkdir(parents=True, exist_ok=True)
    bgr = cv2.imread(str(sheet_path))
    if bgr is None:
        raise FileNotFoundError(f"Cannot read sheet: {sheet_path}")
    H, W = bgr.shape[:2]
    cw, ch = W // cols, H // rows

    saved = []
    for idx, name in enumerate(names):
        if idx >= cols * rows:
            break
        r_i, c_i = divmod(idx, cols)
        y0, y1 = r_i * ch + margin_px, (r_i + 1) * ch - margin_px
        x0, x1 = c_i * cw + margin_px, (c_i + 1) * cw - margin_px
        cell = bgr[y0:y1, x0:x1]
        rgba = chroma_key_clean(cell)
        im = Image.fromarray(rgba)
        bbox = im.getbbox()
        if bbox:
            im = im.crop(bbox)
        out_fp = out_dir / f"{name}.png"
        im.save(out_fp)
        saved.append(out_fp)
        print(f"KEYED: {out_fp} ({im.size[0]}x{im.size[1]})")
    return saved


def build_qa_sheet(png_paths: list, out_path: Path):
    """Build a dark-and-light checkerboard QA sheet to spot any green fringe instantly."""
    if not png_paths:
        return
    cols = min(4, len(png_paths))
    rows = (len(png_paths) + cols - 1) // cols
    cell = 340
    qa = Image.new("RGB", (cols * cell, rows * cell), (32, 36, 48))
    for i, fp in enumerate(png_paths):
        r, c = divmod(i, cols)
        bg_c = (28, 32, 44) if (r + c) % 2 == 0 else (238, 232, 220)
        tile = Image.new("RGBA", (cell, cell), (*bg_c, 255))
        im = Image.open(fp).convert("RGBA")
        im.thumbnail((cell - 24, cell - 24), Image.Resampling.LANCZOS)
        tile.alpha_composite(im, ((cell - im.width) // 2, (cell - im.height) // 2))
        qa.paste(tile.convert("RGB"), (c * cell, r * cell))
    qa.save(out_path)
    print(f"QA_SHEET: {out_path}")


def main():
    ap = argparse.ArgumentParser(description="Chroma-key, split, dual-eye calibrate & clean-erase lip-sync for IP pose sheets.")
    ap.add_argument("--sheet", default=None, help="Input chroma-green pose sheet image")
    ap.add_argument("--names", default="", help="Comma-separated output pose names (row-major)")
    ap.add_argument("--cols", type=int, default=2)
    ap.add_argument("--rows", type=int, default=2)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--qa-out", default=None, help="Optional cutout QA contact sheet path")
    ap.add_argument("--qa-lipsync-out", default=None, help="Optional 5-column lip-sync QA sheet path (defaults to <out-dir>/qa_lipsync.png)")
    ap.add_argument("--calibrate-only", action="store_true", help="Skip keying and calibrate mouthAnchor on existing PNGs in --out-dir")
    ap.add_argument("--no-auto-mouth", action="store_true", help="Disable automatic mouthAnchor calibration")
    ap.add_argument("--keep-original-mouth", action="store_true", help="Skip local-skin erasure of the original drawn mouth")
    ap.add_argument("--mouth-override", action="append", default=[], help="Manual override `pose:x,y,widthRatio[,rotateDeg]` (repeatable)")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    if args.calibrate_only:
        saved = sorted(p for p in out_dir.glob("*.png") if not p.stem.startswith("qa_"))
    else:
        if not args.sheet or not args.names:
            ap.error("--sheet and --names are required unless --calibrate-only is set")
        names = [n.strip() for n in args.names.split(",") if n.strip()]
        saved = split_and_key_sheet(Path(args.sheet), names, args.cols, args.rows, out_dir)

    if args.qa_out:
        build_qa_sheet(saved, Path(args.qa_out))
    if not args.no_auto_mouth and saved:
        ls_qa = Path(args.qa_lipsync_out) if args.qa_lipsync_out else (out_dir / "qa_lipsync.png")
        write_custom_manifests(
            saved,
            out_dir,
            qa_lipsync_out=ls_qa,
            erase_mouth=(not args.keep_original_mouth),
            mouth_overrides=_parse_overrides(args.mouth_override),
        )


if __name__ == "__main__":
    main()
