"""Shared geometry of the Pinvyn v0.1 plates, read from the layout file.

Coordinates are millimetres in the layout's own axes: x to the right, y DOWN
(towards the user), seen from above. Every hole of both plates is defined here
once, so the FR4 boards, the DXF/STL files and the checks cannot disagree.
"""
import json
import math
from pathlib import Path

from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

LAYOUT = Path(__file__).resolve().parent.parent / "layout" / "pinvyn-v0.1-layout.json"

P = {
    "thickness": 1.6,      # FR4; MX switches clip into 1.5 mm +- 0.1
    "hole": 14.0,
    "margin": 4.0,         # plate edge beyond the outermost key cells
    "fill": 12.0,          # notches in the outline narrower than twice this get filled
    "ball_ring": 26.0,     # plate radius kept around the ball, before the margin
    "ball_opening": 18.5,  # radius; the ball is 17.0
    "pillar_reach": 21.4,  # the holder's three pillars pass through these slots when the ball sits high
    "pillar_half": 5.0,
    "pillar_angles": (30, 150, 270),   # counter-clockwise, seen from above
    "holder_angles": (37, 150, 270),   # its screws; the first is turned away from the Space stabilizer
    "holder_screw_r": 25.2,
    "ring_leg_r": 25.5,
    "m3": 3.2,
    "scroller": 19.0,      # footprint of one THQWGD001 scroll wheel module
}

# Cherry plate-mount opening for 2u, joined through the switch opening (x right, y down)
S = 11.9
STAB = [(S - 3.375, -2.3), (S - 3.375, -5.53), (S + 3.375, -5.53), (S + 3.375, -2.3), (S + 4.2, -2.3),
        (S + 4.2, 0.5), (S + 3.375, 0.5), (S + 3.375, 6.77), (S + 1.65, 6.77), (S + 1.65, 7.97),
        (S - 1.65, 7.97), (S - 1.65, 6.77), (S - 3.375, 6.77), (S - 3.375, 2.3),
        (-S + 3.375, 2.3), (-S + 3.375, 6.77), (-S + 1.65, 6.77), (-S + 1.65, 7.97), (-S - 1.65, 7.97),
        (-S - 1.65, 6.77), (-S - 3.375, 6.77), (-S - 3.375, 0.5), (-S - 4.2, 0.5), (-S - 4.2, -2.3),
        (-S - 3.375, -2.3), (-S - 3.375, -5.53), (-S + 3.375, -5.53), (-S + 3.375, -2.3)]

# M3 leg positions. Screw heads sit on top of the plate, so each centre stays at least 3.4 mm away from
# every keycap: a head is up to 6 mm wide, and a pressed cap comes down to about 2 mm above the plate.
LEGS = {
    "left": [(-1.4, 4.8), (6.45, 125.1), (69.25, 125.1), (62.0, 99.7), (110.5, 125.7), (117.5, 28.7),
             (143.6, 104.4), (141.25, 59.4)],
    "right": [(30.4, 29.1), (127.4, 17.1), (210.5, 7.05), (210.0, 122.8), (144.4, 108.6), (97.4, 98.6)],
}
LEG_EDGE = 4.4             # plate kept around every leg, measured from its centre
RING_LEGS = (210, 330)     # two more on the ball ring, between the holder screws
# The cable sockets hang under the plate at the centre edge. Glue alone could tear off when the cable is pulled,
# so a cable tie through two holes holds each of them: distance behind the socket's front, offset to each side, hole.
SOCKET = {"left": (157.3, 91.0), "right": (0.4, 52.8)}
TIE = (9.25, 4.8, 3.0)
# Logo on top: centre x, y and width. These are the largest spots no keycap, screw or display covers.
LOGO = {"left": (128.7, 39.0, 27.0), "right": (25.7, 42.2, 46.0)}
PIN_LIST = {"left": (129.5, 42.2), "right": (41.4, 43.6)}             # centre of the pin list on the underside


def load():
    data = json.loads(LAYOUT.read_text())
    return data["unit_mm"], data["halves"]


def place(shape, cx, cy, rot):
    """rot is clockwise as drawn, which is counter-clockwise maths with y down."""
    return affinity.translate(affinity.rotate(shape, rot, origin=(0, 0)), cx, cy)


def polar(c, r, deg):
    return c[0] + r * math.cos(math.radians(deg)), c[1] - r * math.sin(math.radians(deg))


def ball_centre(half, u):
    return next(((p["cx"] * u, p["cy"] * u) for p in half["parts"] if p["kind"] == "trackball"), None)


def scrollers(half, u):
    """Footprint origin and turn of each scroll wheel. The footprint's wheel axle runs along its x."""
    out = []
    for p in half["parts"]:
        if p["kind"].startswith("scroll"):
            turn = p["rot"] + (90 if p["kind"] == "scroll_h" else 0)
            out.append((p["label"], p["cx"] * u, p["cy"] * u, turn))
    return out


def plate(name, half, u):
    """Returns the outline, the free-form cutouts and the round holes of one half."""
    h = P["hole"] / 2
    areas, cuts, holes = [], [], []
    for k in half["keys"]:
        cx, cy = k["cx"] * u, k["cy"] * u
        areas.append(place(box(-k["w"] * u / 2, -u / 2, k["w"] * u / 2, u / 2), cx, cy, k["rot"]))
        cut = box(-h, -h, h, h)
        if k["w"] >= 2:
            cut = unary_union([cut, Polygon(STAB)])
        cuts.append(place(cut, cx, cy, k["rot"]))
    for p in half["parts"]:
        cx, cy, w, d = p["cx"] * u, p["cy"] * u, p["w"] * u, p["h"] * u
        if p["kind"] == "trackball":
            c = (cx, cy)
            areas.append(Point(c).buffer(P["ball_ring"], 64))
            opening = [Point(c).buffer(P["ball_opening"], 64)]
            for a in P["pillar_angles"]:
                slot = box(0, -P["pillar_half"], P["pillar_reach"], P["pillar_half"])
                opening.append(affinity.translate(affinity.rotate(slot, -a, origin=(0, 0)), *c))
            holes += [("ball holder", *polar(c, P["holder_screw_r"], a), P["m3"], False) for a in P["holder_angles"]]
            cuts.append(unary_union(opening).buffer(-0.8).buffer(0.8))
            holes += [("leg", *polar(c, P["ring_leg_r"], a), P["m3"], False) for a in RING_LEGS]
        else:
            areas.append(place(box(-w / 2, -d / 2, w / 2, d / 2), cx, cy, p["rot"]))
        if p["kind"] == "display":   # wires or header pins of the display, at its lower end
            cuts.append(box(cx - 7.25, cy + d / 2 - 3.6, cx + 7.25, cy + d / 2 - 0.4))
    s = P["scroller"] / 2
    for label, x, y, turn in scrollers(half, u):
        areas.append(place(box(-s, -s, s, s), x, y, turn))
        def at(px, py):
            q = place(Point(px, py), x, y, turn)
            return q.x, q.y
        holes += [(label + " screw", *at(7, sy), 2.2, False) for sy in (-5, 5)]
        holes += [(label + " " + n, *at(-4.9, sy), 1.0, True) for n, sy in (("A", 2.5), ("common", 0), ("B", -2.5))]
        for sy in (-4.8, 4.8):
            cuts.append(place(affinity.translate(box(-1.4, -0.7, 1.4, 0.7), -6.625, sy), x, y, turn))
    x, y = SOCKET[name]
    x += TIE[0] * (-1 if name == "left" else 1)
    holes += [("cable tie", x, y + s * TIE[1], TIE[2], False) for s in (-1, 1)]
    m = P["margin"]
    for x, y in LEGS[name]:
        holes.append(("leg", x, y, P["m3"], False))
        areas.append(Point(x, y).buffer(LEG_EDGE - m, 32))
    shape = unary_union(areas).buffer(m + P["fill"], join_style=1).buffer(-P["fill"], join_style=1)
    if shape.geom_type != "Polygon":
        shape = max(shape.geoms, key=lambda g: g.area)
    return Polygon(shape.exterior), cuts, holes


def solid_shape(outline, cuts, holes):
    round_holes = [Point(x, y).buffer(d / 2, 24) for _, x, y, d, _ in holes]
    return outline.difference(unary_union(cuts + round_holes))


def keepouts(half, u, below=True):
    """Space taken by switches and stabilizers, below or above the plate, per key label."""
    s = 7.2 if below else 7.9
    out = {}
    for k in half["keys"]:
        parts = [box(-s, -s, s, s)]
        if k["w"] >= 2:
            parts += [box(q * S - 4.4, -7.8, q * S + 4.4, 8.6) for q in (-1, 1)]
        out[k["label"]] = place(unary_union(parts), k["cx"] * u, k["cy"] * u, k["rot"])
    return out
