#!/usr/bin/env python3
"""Generates the tray that carries the battery between the plates of the left half.

The bottom cover is a copy of the switch plate, so it has open holes. A soft LiPo cell
must not lie over their edges, and the sandwich has no side walls. The tray gives it a
solid floor and sides. It is glued or taped onto the bottom cover.

Output: pinvyn-v0.1-battery-tray.stl
Needs: pip install trimesh shapely mapbox-earcut manifold3d
"""
from pathlib import Path

import trimesh
from shapely.geometry import box

CELL = (50.5, 34.0, 5.7)    # Akyga LP573450
PLAY = (2.5, 1.5)           # extra length and width: soft cells swell a little, and foam tape needs room
DEPTH = 7.0                 # inner height, a bit more than the cell
FLOOR = WALL = 1.6
WIRES = 8.0                 # opening for the wires at one short end
GRIP = 16.0                 # opening in one long side, to lift the cell out
PLACE = (118.5, 92.0)       # centre on the left half, layout axes: the spot with the most room below the switch pins
TURN = 90                   # degrees, seen from above: the wire opening faces the back edge, the grip the centre edge


def rounded(w, d, r):
    return box(-w / 2 + r, -d / 2 + r, w / 2 - r, d / 2 - r).buffer(r, 16)


def slab(shape, z0, z1):
    m = trimesh.creation.extrude_polygon(shape, z1 - z0)
    m.apply_translation((0, 0, z0))
    return m


def build():
    w, d = CELL[0] + PLAY[0], CELL[1] + PLAY[1]
    top = FLOOR + DEPTH
    body = slab(rounded(w + 2 * WALL, d + 2 * WALL, 3.0), 0, top)
    room = slab(rounded(w, d, 1.4), FLOOR, top + 1)
    wires = slab(box(w / 2 - 1, -WIRES / 2, w / 2 + WALL + 1, WIRES / 2), FLOOR + 1.0, top + 1)
    grip = slab(box(-GRIP / 2, -d / 2 - WALL - 1, GRIP / 2, -d / 2 + 1), FLOOR + 2.5, top + 1)
    return trimesh.boolean.difference([body, room, wires, grip], engine="manifold")


if __name__ == "__main__":
    m = build()
    name = "pinvyn-v0.1-battery-tray.stl"
    m.export(Path(__file__).resolve().parent / name)
    print(name, "size", [round(float(v), 1) for v in m.extents], f"{m.volume / 1000:.1f} cm3", "watertight", m.is_watertight)
