#!/usr/bin/env python3
"""Generates the printed legs that tilt both halves: outer edge low, centre edge high.

The bottom cover lies flat on the desk and the switch plate above it leans outwards by
TILT degrees. Cover and plate are the same board, so a leg joins the same hole in both.
Each leg therefore leans by half the angle, and both of its ends are cut so that they sit
flat on the boards. Every leg has its own length.

The eight legs of a half come out as one comb, numbered by the notches on their side.
Cut them off the bar and sand the stubs.

Outputs: pinvyn-v0.1-legs-left.stl, pinvyn-v0.1-legs-right.stl
Needs: pip install trimesh shapely mapbox-earcut manifold3d numpy
"""
import argparse
import math
from pathlib import Path

import numpy as np
import trimesh

import plate_geometry as g

HERE = Path(__file__).resolve().parent
TILT = 5.0                  # degrees
OUTER = 12.0                # room between the boards at the outermost legs; switch pins need 6.7
RADIUS = 4.0
PILOT = 2.7                 # an M3x6 screw cuts its own thread from each end
PILOT_DEPTH = 6.0
PITCH = 12.5                # distance between legs on the comb


def rot(deg, axis=(0, 1, 0)):
    return trimesh.transformations.rotation_matrix(math.radians(deg), axis)


def legs(name, tilt=TILT, outer=OUTER):
    """Number, plate position and length of every leg, from the outer edge towards the centre."""
    u, halves = g.load()
    _, _, holes = g.plate(name, halves[name], u)
    spots = [(x, y) for kind, x, y, _, _ in holes if kind == "leg"]
    side = 1 if name == "left" else -1          # the outer edge is at small x on the left half
    spots.sort(key=lambda p: side * p[0])
    edge = side * spots[0][0]
    k = 2 * math.sin(math.radians(tilt / 2))
    return [(i, x, y, outer + (side * x - edge) * k) for i, (x, y) in enumerate(spots, 1)], side


def leg(length, side, number, tilt=TILT):
    """Upright leg, centred at the origin. The centre of the keyboard lies towards +x on the left half."""
    m = trimesh.creation.cylinder(radius=RADIUS, height=length + 4, sections=96)
    cut = []
    for end in (1, -1):
        # the end faces open towards the centre: there the boards are further apart
        r = rot(-end * side * tilt / 2)
        wedge = trimesh.creation.box((30, 30, 10))
        wedge.apply_translation((0, 0, end * 5))
        hole = trimesh.creation.cylinder(radius=PILOT / 2, height=PILOT_DEPTH * 2, sections=48)
        for part in (wedge, hole):
            part.apply_transform(r)
            part.apply_translation((0, 0, end * length / 2))
            cut.append(part)
    for i in range(number):                     # count the notches on the side that faces the centre
        n = trimesh.creation.box((1.6, 8.0, 0.9))
        n.apply_translation((side * RADIUS, 0, (i - (number - 1) / 2) * 1.9))
        cut.append(n)
    return trimesh.boolean.difference([m, *cut], engine="manifold")


def comb(name, tilt=TILT, outer=OUTER):
    items, side = legs(name, tilt, outer)
    parts = []
    for i, _, _, length in items:
        m = leg(length, side, i, tilt)
        m.apply_translation((0, 0, length / 2))
        m.apply_transform(rot(-side * tilt / 2))         # lower end flat on the print bed
        m.apply_transform(rot(90 * side, (0, 0, 1)))     # notches to the front of the comb
        m.apply_translation(((i - 4.5) * PITCH, 0, 0))
        parts.append(m)
    bar = trimesh.creation.box((7 * PITCH, 2.0, 2.0))
    bar.apply_translation((0, -RADIUS + 0.4, OUTER / 2 + 1.5))
    parts.append(bar)
    return trimesh.boolean.union(parts, engine="manifold"), items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tilt", type=float, default=TILT)
    ap.add_argument("--outer", type=float, default=OUTER)
    a = ap.parse_args()
    for name in ("left", "right"):
        m, items = comb(name, a.tilt, a.outer)
        m.export(HERE / f"pinvyn-v0.1-legs-{name}.stl")
        print(name, [f"{i}: ({x:g}, {y:g}) {length:.1f} mm" for i, x, y, length in items],
              "size", [round(float(v), 1) for v in m.extents], f"{m.volume / 1000:.1f} cm3",
              "watertight", m.is_watertight, "bodies", m.body_count)


if __name__ == "__main__":
    main()
