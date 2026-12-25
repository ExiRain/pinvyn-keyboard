#!/usr/bin/env python3
"""Generates the printed case plates of v0.1: two switch plates, two bottoms and a fit test.

Switch plate: 1.6 mm thick where the switches clip in, with ribs between the keys on the
underside. The ribs make the printed plate about as stiff as one made of circuit board
material; a flat printed sheet of 1.6 mm would bend about ten times as much.
Bottom: a closed sheet with the same outline and only the screw holes for the legs.

Every STL lies the way it is printed: flat face down, no supports. The switch plates
therefore lie on their top side, with the ribs up.

Outputs, next to this script:
  pinvyn-v0.1-plate-left.stl, pinvyn-v0.1-plate-right.stl
  pinvyn-v0.1-bottom-left.stl, pinvyn-v0.1-bottom-right.stl
  pinvyn-v0.1-coupon.stl   fit test with 14.0, 14.1 and 14.2 mm switch openings
  pinvyn-v0.1-bottom-left.dxf, pinvyn-v0.1-bottom-right.dxf   the bottoms for laser
      cutting from 1 to 2 mm sheet, if that is cheaper than printing
  pinvyn-v0.1-plate-left.dxf, pinvyn-v0.1-plate-right.dxf   flat plates for laser
      cutting (plastic only, the scroll wheel pins must not touch metal)

Needs: pip install shapely trimesh mapbox-earcut manifold3d ezdxf
"""
import argparse
from pathlib import Path

import ezdxf
import trimesh
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import generate_holder as gh
import plate_geometry as g

HERE = Path(__file__).resolve().parent

HOLE = 14.1          # switch opening; printed 14.0 mm openings tend to come out tight
RIB = 3.0            # rib height below the 1.6 mm plate; housings reach 5.0 mm below its top, wires stay lower
WIDTH = 1.8          # rib width: four lines of a 0.4 mm nozzle, so the slicer draws outlines only, which is fast
CROSS = {            # more ribs where no keys are: next to the controllers, between the wheels
    "left": [[(139.0, 26), (139.0, 64)], [(120, 45), (139.0, 45)], [(114, 96.5), (143.6, 104.4)]],
    "right": [[(26.0, 14), (26.0, 62)], [(26.0, 45), (58, 45)]],
}
CLIP = 7.8           # half the room every switch needs below the plate, for its clips
ROUND = 0.3          # added to the diameter of round holes
LEAD = (0.3, 0.4)    # openings are this much wider on the first 0.4 mm, because first layers spread
PIN_SLOT = (1.0, 0.7)   # half width and extra length of the slot for the three pins of a wheel encoder,
                        # so that soldering does not melt the plate
BOTTOM = 1.0         # thickness of the bottom; it only has to carry the legs, each has a rubber foot next to it
THIN = 0.6           # drop ribs thinner than twice this
CONTROLLER = {"left": (141.9, 15.6, 159.9, 49.0), "right": (5.3, 15.6, 23.3, 49.0)}
JACK = {"left": (145.2, 87.95, 157.3, 94.05), "right": (0.4, 49.75, 12.5, 55.85)}


def polygons(shape):
    return [p for p in getattr(shape, "geoms", [shape]) if p.geom_type == "Polygon" and p.area > 1e-6]


def slab(shape, z0, z1):
    parts = []
    for p in polygons(shape):
        m = trimesh.creation.extrude_polygon(p, z1 - z0)
        m.apply_translation((0, 0, z0))
        parts.append(m)
    return parts


def join(parts):
    return trimesh.boolean.union(parts, engine="manifold")


def openings(cuts, holes):
    """The openings of the flat plate, changed to what a filament printer needs."""
    out = [c.buffer(0.15, join_style=2) if c.area < 6 else c for c in cuts]       # small slots of the wheels
    pins = {}
    for kind, x, y, d, plated in holes:
        if plated:
            pins.setdefault(kind.rsplit(" ", 1)[0], []).append((x, y))
        else:
            out.append(Point(x, y).buffer((d + ROUND) / 2, 24))
    for p in pins.values():
        line = LineString([p[0], p[-1]])
        k = 1 + 2 * PIN_SLOT[1] / line.length
        out.append(affinity.scale(line, k, k, origin="centroid").buffer(PIN_SLOT[0], cap_style=2))
    return unary_union(out)


def holder_room(half, u):
    """Outline of the ball holder in the height of the ribs."""
    c = g.ball_centre(half, u)
    if c is None:
        return Polygon()
    m, _ = gh.build(19.0)
    cuts = []
    for z in (-1.7, -2.4, -3.2, -4.0, -4.6):
        s = m.section(plane_origin=(0, 0, z), plane_normal=(0, 0, 1))
        if s is not None:
            flat, to3d = s.to_2D()
            for p in flat.polygons_full:
                cuts.append(affinity.affine_transform(p, [to3d[0][0], to3d[0][1], to3d[1][0], to3d[1][1], to3d[0][3], to3d[1][3]]))
    return affinity.translate(affinity.scale(unary_union(cuts), 1, -1, origin=(0, 0)), *c).buffer(0.8)


def ribs(name, half, u, outline, opened, holes):
    """A frame around every key, a rim where no keys are, and the cross ribs."""
    w = WIDTH / 2
    cells, frames, room = [], [], [opened.buffer(1.0), holder_room(half, u), box(*CONTROLLER[name]).buffer(1), box(*JACK[name]).buffer(1)]
    for k in half["keys"]:
        at, x, y = (k["cx"] * u, k["cy"] * u, k["rot"]), k["w"] * u / 2, u / 2
        cells.append(g.place(box(-x, -y, x, y), *at))
        room.append(g.place(box(-CLIP, -CLIP, CLIP, CLIP), *at))
        if k["w"] >= 2:                         # leave the stabilizer housings and their wire alone
            inner, outer = box(-g.S - 5.2, -9.7, g.S + 5.2, 9.7), box(-g.S - 5.2 - WIDTH, -11.2, g.S + 5.2 + WIDTH, 11.2)
            room.append(g.place(inner, *at))
        else:
            inner, outer = box(-x + w, -y + w, x - w, y - w), box(-x - w, -y - w, x + w, y + w)
        frames.append(g.place(outer.difference(inner), *at))
    room += [g.place(box(-10, -10, 10, 10), x, y, t) for _, x, y, t in g.scrollers(half, u)]
    room += [Point(x, y).buffer(5.3) for kind, x, y, _, _ in holes if kind == "leg"]
    rim = outline.difference(outline.buffer(-WIDTH)).difference(unary_union(cells).buffer(g.P["margin"] + 0.2))
    cross = [LineString(c).buffer(w, cap_style=2) for c in CROSS[name]]
    r = unary_union([*frames, rim, *cross])
    r = r.buffer(1.2).buffer(-1.2).intersection(outline)        # close narrow gaps, so that all ribs hang together
    r = r.difference(unary_union(room)).buffer(-THIN).buffer(THIN)
    return unary_union([p for p in polygons(r) if p.area > 12])


def printed_plate(outline, opened, rib):
    """Lies on its top side. The layout's y axis points down, which is the view from below."""
    t = g.P["thickness"]
    first = outline.buffer(-LEAD[0], join_style=2).difference(opened.buffer(LEAD[0], join_style=2))
    return join(slab(first, 0, LEAD[1] + 0.01) + slab(outline.difference(opened), LEAD[1], t) + slab(rib, t - 0.2, t + RIB))


def printed_bottom(outline, holes):
    """Lies on its outside, seen from above."""
    flip = lambda s: affinity.scale(s, 1, -1, origin=(0, 0))
    legs = unary_union([Point(x, y).buffer((d + ROUND) / 2, 24) for kind, x, y, d, _ in holes if kind == "leg"])
    first = outline.buffer(-LEAD[0], join_style=2).difference(legs.buffer(LEAD[0]))
    return join(slab(flip(first), 0, LEAD[1] + 0.01) + slab(flip(outline.difference(legs)), LEAD[1], BOTTOM))


def coupon(u):
    """Three switch openings (14.0, 14.1, 14.2: one, two, three notches) and one for a 2u stabilizer."""
    cut, room = [], []
    for i, size in enumerate((14.0, 14.1, 14.2)):
        cut.append(affinity.translate(box(-size / 2, -size / 2, size / 2, size / 2), (i + 0.5) * u, 0.5 * u))
        room.append(affinity.translate(box(-u / 2, -u / 2, u / 2, u / 2).buffer(-WIDTH / 2, join_style=2), (i + 0.5) * u, 0.5 * u))
    h = HOLE / 2
    cut.append(affinity.translate(unary_union([box(-h, -h, h, h), Polygon(g.STAB)]), 1.5 * u, 1.5 * u))
    room.append(affinity.translate(box(-g.S - 5.2, -9.7, g.S + 5.2, 9.7), 1.5 * u, 1.5 * u + 0.5))
    body = box(0, 0, 3 * u, 2 * u).buffer(1.5, join_style=2)
    marks = [box((i + 0.5) * u + (j - i / 2) * 3 - 0.75, -2, (i + 0.5) * u + (j - i / 2) * 3 + 0.75, -0.8)
             for i in range(3) for j in range(i + 1)]
    body, opened = body.difference(unary_union(marks)), unary_union(cut)
    return printed_plate(body, opened, body.difference(unary_union(room + [opened])).buffer(-THIN).buffer(THIN))


def dxf(path, outline, cuts, holes):
    doc = ezdxf.new("R2010", units=ezdxf.units.MM)
    msp = doc.modelspace()
    shape = outline
    for c in cuts:
        shape = shape.difference(c)
    shape = shape.simplify(0.004)
    for r in (shape.exterior, *shape.interiors):
        msp.add_lwpolyline([(x, -y) for x, y in list(r.coords)[:-1]], close=True)
    for _, x, y, d, _ in holes:
        msp.add_circle((x, -y), d / 2)
    doc.saveas(path)


def build(name, half, u, hole=HOLE):
    """The printed switch plate and bottom of one half, and the 2D shapes they come from."""
    flat, g.P["hole"] = g.P["hole"], hole
    try:
        outline, cuts, holes = g.plate(name, half, u)
    finally:
        g.P["hole"] = flat
    opened = openings(cuts, holes)
    rib = ribs(name, half, u, outline, opened, holes)
    return printed_plate(outline, opened, rib), printed_bottom(outline, holes), (outline, opened, rib, holes)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hole", type=float, default=HOLE, help="switch opening, if the coupon shows that another size fits better")
    args = ap.parse_args()
    u, halves = g.load()
    for name, half in halves.items():
        outline, cuts, holes = g.plate(name, half, u)
        dxf(HERE / f"pinvyn-v0.1-plate-{name}.dxf", outline, cuts, holes)
        dxf(HERE / f"pinvyn-v0.1-bottom-{name}.dxf", outline, [], [(k, x, y, 3.4, p) for k, x, y, _, p in holes if k == "leg"])
        plate, bottom, _ = build(name, half, u, args.hole)
        for kind, m in (("plate", plate), ("bottom", bottom)):
            m.export(HERE / f"pinvyn-v0.1-{kind}-{name}.stl")
            print(f"{kind}-{name}: {m.extents[0]:.1f} x {m.extents[1]:.1f} x {m.extents[2]:.1f} mm, "
                  f"{m.volume / 1000:.1f} cm3, watertight={m.is_watertight}, bodies={m.body_count}")
    m = coupon(u)
    m.export(HERE / "pinvyn-v0.1-coupon.stl")
    print(f"coupon: {m.extents[0]:.1f} x {m.extents[1]:.1f} x {m.extents[2]:.1f} mm, watertight={m.is_watertight}, bodies={m.body_count}")


if __name__ == "__main__":
    main()
