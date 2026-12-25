#!/usr/bin/env python3
"""Turns pinvyn-logo.png (red on white or transparent) into clean outlines.

Outputs, next to this script:
  pinvyn-logo.svg    vector version for any other use
  pinvyn-logo.json   the same outlines for case/generate_boards.py (total width = 1, centred, y down)

Needs: pip install numpy pillow opencv-python-headless shapely
"""
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from shapely.geometry import Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
UP = 8                      # contours are taken from an 8 times larger copy
TEXT = (505, 570)           # the lettering lies right of and below this pixel


def printable(items, gap=0.2, hair=0.15, res=100):
    """Takes the art in millimetres and makes it printable on a board.

    White lines narrower than `gap` would fill with ink, so they are widened along their centre line.
    Long hairs narrower than `hair` are thickened the same way. Corners and lettering are left alone.
    """
    art = unary_union(items)
    x0, y0, x1, y1 = art.buffer(1).bounds
    ink = np.zeros((int((y1 - y0) * res) + 1, int((x1 - x0) * res) + 1), np.uint8)
    for p in getattr(art, "geoms", [art]):
        rings = [np.round((np.array(r.coords) - (x0, y0)) * res * 16).astype(np.int32) for r in (p.exterior, *p.interiors)]
        cv2.fillPoly(ink, rings, 1, shift=4)
    disc = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * round(r * res) + 1,) * 2)

    def centre_lines(area, width, smallest):
        """Middle of every strip of `area` that is narrower than `width`, ignoring tiny corner bits."""
        thin = area & ~cv2.morphologyEx(area, cv2.MORPH_OPEN, disc(width / 2)) & 1
        count, label, stats, _ = cv2.connectedComponentsWithStats(thin)
        keep = np.isin(label, [i for i in range(1, count) if stats[i][4] >= smallest * res * res])
        depth = cv2.distanceTransform(area, cv2.DIST_L2, 5)
        return ((depth >= 0.93 * cv2.dilate(depth, disc(0.05))) & keep & (depth > 1)).astype(np.uint8)

    lines = centre_lines(1 - ink, gap, 0.03)
    hairs = centre_lines(ink, hair, 0.04)
    ink |= cv2.dilate(hairs, disc(hair / 2))
    ink &= 1 - cv2.dilate(lines, disc(gap / 2))
    ink = (cv2.GaussianBlur(ink.astype(np.float32), (0, 0), 1.6) > 0.5).astype(np.uint8)
    contours, tree = cv2.findContours(ink, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = []
    for i, c in enumerate(contours):
        if tree[0][i][3] != -1 or cv2.contourArea(c) < 0.04 * res * res:
            continue
        ring = lambda q: q[:, 0, :] / res + (x0, y0)
        p, j = Polygon(ring(c)).buffer(0), tree[0][i][2]
        while j != -1:
            if cv2.contourArea(contours[j]) > 0.01 * res * res:
                p = p.difference(Polygon(ring(contours[j])).buffer(0))
            j = tree[0][j][0]
        p = p.simplify(0.008)
        out += list(getattr(p, "geoms", [p]))
    return out


def outlines(mask):
    contours, tree = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = []
    for i, c in enumerate(contours):
        if tree[0][i][3] != -1 or len(c) < 4:
            continue
        p = Polygon((c[:, 0, :] + 0.5) / UP).buffer(0)
        j = tree[0][i][2]
        while j != -1:
            if len(contours[j]) > 3:
                p = p.difference(Polygon((contours[j][:, 0, :] + 0.5) / UP).buffer(0))
            j = tree[0][j][0]
        out.append(p)
    return unary_union(out).simplify(0.12)


def main():
    px = np.array(Image.open(HERE / "pinvyn-logo.png").convert("RGBA")).astype(np.float32) / 255
    rgb = px[..., :3] * px[..., 3:] + (1 - px[..., 3:])
    ink = np.clip(1 - (rgb[..., 1] + rgb[..., 2]) / 2, 0, 1) * (rgb[..., 0] > 0.5)
    big = cv2.resize(ink, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC)
    mask = (cv2.GaussianBlur(big, (0, 0), UP * 0.45) > 0.5).astype(np.uint8)
    count, labels, stats, centres = cv2.connectedComponentsWithStats(mask)
    part = {"feather": np.zeros_like(mask), "text": np.zeros_like(mask)}
    for i in range(1, count):
        if stats[i][4] >= 40 * UP * UP:
            is_text = centres[i][0] > TEXT[0] * UP and centres[i][1] > TEXT[1] * UP
            part["text" if is_text else "feather"][labels == i] = 1
    shape = {k: outlines(v) for k, v in part.items()}
    x0, y0, x1, y1 = unary_union(list(shape.values())).bounds
    k, cx, cy = 1 / (x1 - x0), (x0 + x1) / 2, (y0 + y1) / 2
    norm = lambda ring: [[round((x - cx) * k, 5), round((y - cy) * k, 5)] for x, y in ring.coords]
    data = {name: [{"outer": norm(p.exterior), "holes": [norm(h) for h in p.interiors]} for p in getattr(s, "geoms", [s])]
            for name, s in shape.items()}
    (HERE / "pinvyn-logo.json").write_text(json.dumps(data))
    path = "".join("M" + "L".join(f"{x - x0:.2f} {y - y0:.2f}" for x, y in r.coords[:-1]) + "Z"
                   for s in shape.values() for p in getattr(s, "geoms", [s]) for r in (p.exterior, *p.interiors))
    (HERE / "pinvyn-logo.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {x1 - x0:.1f} {y1 - y0:.1f}">'
        f'<path fill="#f00" fill-rule="evenodd" d="{path}"/></svg>\n')
    print({name: len(v) for name, v in data.items()}, "outlines, size", round(x1 - x0), "x", round(y1 - y0), "px")


if __name__ == "__main__":
    main()
