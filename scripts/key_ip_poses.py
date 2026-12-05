#!/usr/bin/env python3
"""Clean Green-Screen Chroma-Key & Grid Splitter for Prop-Free IP Pose Sheets.

Takes a 2x2 or 4x2 chroma-green (#00FF00) pose sheet, splits cells cleanly,
removes green screen with HSV + aggressive spill suppression & 1px edge erosion
(ZERO green fringe!), trims transparent margins, and saves a QA contact sheet.
"""

import argparse
from pathlib import Path

import cv2
import numpy as np
from PIL import Image


def chroma_key_clean(bgr: np.ndarray) -> np.ndarray:
    """Return RGBA uint8 array with zero green fringe via HSV mask + green-spill clamp."""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    b, g, r = cv2.split(bgr.astype(np.float32))

    # Core green-screen matte (hue 35..95, saturated green dominant over R & B)
    green_dom = g - np.maximum(r, b)
    mask_bg = (hsv[:, :, 0] >= 35) & (hsv[:, :, 0] <= 95) & (hsv[:, :, 1] >= 55) & (green_dom > 18.0)

    # Flood-fill from outer border so green eyes/clothing inside closed outlines stay protected!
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

    # Exterior connected green + any interior bright chroma holes (green_dom > 55)
    bg_final = (mask_u8 == 128) | ((hsv[:, :, 0] >= 42) & (hsv[:, :, 0] <= 84) & (green_dom > 55.0))
    alpha = (~bg_final).astype(np.uint8) * 255

    # Soft 1px erosion + tiny feather to eliminate green halo edges
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    alpha = cv2.erode(alpha, kernel, iterations=1)
    alpha = cv2.GaussianBlur(alpha, (3, 3), 0.5)

    # Green spill desaturation on semi-transparent boundary pixels
    spill = (green_dom > 8.0) & (alpha > 0)
    g_clean = np.where(spill, np.minimum(g, np.maximum(r, b) + 4.0), g)

    rgba = np.dstack([
        np.clip(r, 0, 255).astype(np.uint8),
        np.clip(g_clean, 0, 255).astype(np.uint8),
        np.clip(b, 0, 255).astype(np.uint8),
        alpha,
    ])
    return rgba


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
        # Alternate dark/cream backgrounds so edge artifacts stand out immediately
        bg_c = (28, 32, 44) if (r + c) % 2 == 0 else (238, 232, 220)
        tile = Image.new("RGBA", (cell, cell), (*bg_c, 255))
        im = Image.open(fp).convert("RGBA")
        im.thumbnail((cell - 24, cell - 24), Image.Resampling.LANCZOS)
        tile.alpha_composite(im, ((cell - im.width) // 2, (cell - im.height) // 2))
        qa.paste(tile.convert("RGB"), (c * cell, r * cell))
    qa.save(out_path)
    print(f"QA_SHEET: {out_path}")


def main():
    ap = argparse.ArgumentParser(description="Chroma-key and split prop-free IP pose sheets.")
    ap.add_argument("--sheet", required=True, help="Input chroma-green pose sheet image")
    ap.add_argument("--names", required=True, help="Comma-separated output pose names (row-major)")
    ap.add_argument("--cols", type=int, default=2)
    ap.add_argument("--rows", type=int, default=2)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--qa-out", default=None, help="Optional QA contact sheet path")
    args = ap.parse_args()

    names = [n.strip() for n in args.names.split(",") if n.strip()]
    saved = split_and_key_sheet(Path(args.sheet), names, args.cols, args.rows, Path(args.out_dir))
    if args.qa_out:
        build_qa_sheet(saved, Path(args.qa_out))


if __name__ == "__main__":
    main()
