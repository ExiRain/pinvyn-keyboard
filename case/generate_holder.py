#!/usr/bin/env python3
"""Generates the printed ball holder that hangs under the right plate.

One part holds the 34 mm ball, the lens and the PMW3610 sensor board. It joins
pointabella's "mount top static bearing 34mm" and "mount mid (pmw3610-siderakb)"
(see third_party/pointabella) and adds three columns that take M3 screws from
the top of the plate. The sensor board screws on from below with four M3x6
screws and stays open underneath, so its chip and wires have room. The board's
3.2 mm holes are made for M3; pointabella's thin locating rings are removed.

Outputs, next to this script:
  pinvyn-v0.1-ball-holder-<height>.stl   height = top of the ball above the plate top

Needs: pip install numpy trimesh manifold3d shapely
"""
import argparse
import math
from pathlib import Path

import trimesh

import plate_geometry as g

HERE = Path(__file__).resolve().parent
PARTS = HERE / "third_party" / "pointabella"

BALL_R = 17.0
BALL_ABOVE_BASE = 18.37    # ball centre above the base of the mount, on 2.5 mm ceramic balls (measured from the STL)
LENS_SHIFT = 0.15          # moves lens and board closer to the ball: 2.57 mm becomes 2.42 (the sensor wants 2.2 to 2.6)
BOARD_FACE = -4.59 + LENS_SHIFT   # where the sensor board touches, measured from that base
BOARD_T = 1.6
CHIP_BELOW_BOARD = 2.6     # room pointabella leaves for the chip and parts under the board
BOARD = (23.5, 31.5)
BOARD_SCREWS = [(x, y) for x in (-8.75, 8.75) for y in (-12.75, 12.75)]
OLD_HOLES = [(0, 11), (0, -11), (9.53, 5.5), (-9.53, 5.5), (9.53, -5.5), (-9.53, -5.5)]
COLUMN = (18.6, 28.8, 3.9)  # inner radius, outer radius, half width
M3_PILOT = 2.7             # an M3 screw cuts its own thread; turn it in slowly, resin is brittle
TURN = 180                 # an open side faces the second B key
PILLARS = (30, 150, 270)   # after that turn
POCKET = (17.21, 12.36)    # centre of the 2.5 mm ceramic ball pockets: radius, height above the base


def cyl(r, z0, z1, x=0.0, y=0.0):
    c = trimesh.creation.cylinder(radius=r, height=z1 - z0, sections=48)
    c.apply_translation((x, y, (z0 + z1) / 2))
    return c


def stack(ball_top):
    """Heights below the plate top (z = 0): ball centre, mount base, board faces, lowest point."""
    centre = ball_top - BALL_R
    base = centre - BALL_ABOVE_BASE
    face = base + BOARD_FACE
    return {"ball": centre, "base": base, "board_top": face, "board_bottom": face - BOARD_T,
            "lowest": face - BOARD_T - CHIP_BELOW_BOARD}


def build(ball_top):
    """The holder with the ball's axis at x = y = 0 and the plate top at z = 0."""
    z = stack(ball_top)
    turn = trimesh.transformations.rotation_matrix(math.radians(TURN), (0, 0, 1))
    up = trimesh.transformations.translation_matrix((0, 0, z["base"]))
    top = trimesh.load(PARTS / "mount-top-34mm.stl")
    mid = trimesh.load(PARTS / "mount-mid-siderakb.stl")
    for m in (top, mid):
        m.apply_transform(turn)
        m.apply_transform(up)
    mid.apply_translation((0, 0, LENS_SHIFT))
    add = [top, mid]
    b = z["base"]
    under = -g.P["thickness"]
    for x, y in OLD_HOLES:
        add.append(cyl(1.15, b - 2.2 + LENS_SHIFT, b + (1.3 if (x, y) in ((0, 11), (9.53, -5.5), (-9.53, -5.5)) else 0.0), x, y))
    for x, y in BOARD_SCREWS:
        add.append(cyl(1.2, b + BOARD_FACE, b - 0.5, x, y))
    # keep the columns away from the pockets, so the ceramic balls rest on pointabella's own seats
    relief = []
    for a in PILLARS:
        s = trimesh.creation.icosphere(subdivisions=4, radius=1.6)
        s.apply_translation((POCKET[0], 0, b + POCKET[1]))
        h = cyl(0.8, 0, 3.2)
        h.apply_transform(trimesh.transformations.rotation_matrix(math.radians(90 + 16.6), (0, 1, 0)))
        h.apply_translation((POCKET[0], 0, b + POCKET[1]))
        for m in (s, h):
            m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(a), (0, 0, 1)))
            relief.append(m)
    r0, r1, hw = COLUMN
    for a in g.P["holder_angles"]:
        c = trimesh.creation.box((r1 - r0, 2 * hw, under - b))
        c.apply_translation(((r0 + r1) / 2, 0, (under + b) / 2))
        c.apply_transform(trimesh.transformations.rotation_matrix(math.radians(a), (0, 0, 1)))
        add.append(trimesh.boolean.difference([c, *relief], engine="manifold"))
    body = trimesh.boolean.union(add, engine="manifold")
    cut = [trimesh.creation.icosphere(subdivisions=5, radius=BALL_R + 0.45)]
    cut[0].apply_translation((0, 0, z["ball"]))
    for a in g.P["holder_angles"]:
        r = g.P["holder_screw_r"]
        cut.append(cyl(M3_PILOT / 2, under - 8.0, under + 1, r * math.cos(math.radians(a)), r * math.sin(math.radians(a))))
    for x, y in BOARD_SCREWS:
        cut.append(cyl(M3_PILOT / 2, b - 6.0, b + BOARD_FACE + 4.7, x, y))
    rings = trimesh.creation.box((40, 40, 4))
    rings.apply_translation((0, 0, b + BOARD_FACE - 2))
    cut.append(rings)
    return trimesh.boolean.difference([body, *cut], engine="manifold"), z


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ball-top", type=float, nargs="*", default=[19.0, 24.0])
    for t in ap.parse_args().ball_top:
        m, z = build(t)
        name = f"pinvyn-v0.1-ball-holder-{t:g}mm.stl"
        m.export(HERE / name)
        print(name, "size", [round(float(v), 1) for v in m.extents], f"{m.volume / 1000:.1f} cm3",
              "watertight", m.is_watertight, "bodies", m.body_count, {k: round(v, 2) for k, v in z.items()})


if __name__ == "__main__":
    main()
