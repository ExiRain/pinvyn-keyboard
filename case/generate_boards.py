#!/usr/bin/env python3
"""Generates both v0.1 plates as FR4 boards (KiCad files) with logo and wiring labels.

The plates carry no circuit. They are ordered as ordinary 1.6 mm two-layer boards
because that is a cheap way to get an accurate plate, and the maker prints the
logo (top) and the wiring labels (underside) in the same job.

Outputs:
  case/fr4/pinvyn-v0.1-plate-<half>.kicad_pcb

Then, with KiCad's command line:
  kicad-cli pcb export gerbers / drill   (see case/README.md)
"""
import json
import math
import sys
from pathlib import Path

from shapely import affinity
from shapely.geometry import Polygon, box

import plate_geometry as g

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "case" / "fr4"
sys.path[:0] = [str(ROOT / "layout"), str(ROOT / "logo")]
import generate_wiring as wiring  # noqa: E402
import trace_logo  # noqa: E402

LAYERS = """  (layers
    (0 "F.Cu" signal) (31 "B.Cu" signal)
    (34 "B.Paste" user) (35 "F.Paste" user)
    (36 "B.SilkS" user "B.Silkscreen") (37 "F.SilkS" user "F.Silkscreen")
    (38 "B.Mask" user) (39 "F.Mask" user)
    (44 "Edge.Cuts" user) (45 "Margin" user)
    (46 "B.CrtYd" user) (47 "F.CrtYd" user) (48 "B.Fab" user) (49 "F.Fab" user)
  )
  (setup (pad_to_mask_clearance 0.05))
  (net 0 "")
"""
OX, OY = 30.0, 30.0        # keeps the board on the sheet
SHOW = {"Up": "UP", "Down": "DOWN", "Left": "LEFT", "Right": "RIGHT"}


def n(v):
    return f"{v:.4f}".rstrip("0").rstrip(".")


def line(a, b):
    return (f'  (gr_line (start {n(a[0] + OX)} {n(a[1] + OY)}) (end {n(b[0] + OX)} {n(b[1] + OY)}) '
            f'(stroke (width 0.1) (type solid)) (layer "Edge.Cuts"))')


def ring(coords):
    pts = list(coords)
    return [line(a, b) for a, b in zip(pts, pts[1:]) if math.dist(a, b) > 1e-6]


def text(s, x, y, layer, size=1.1, rot=0.0, bold=0.16):
    mirror = " (justify mirror)" if layer.startswith("B.") else ""
    s = s.replace("\\", "\\\\").replace('"', '\\"')
    return (f'  (gr_text "{s}" (at {n(x + OX)} {n(y + OY)} {n(rot)}) (layer "{layer}") '
            f'(effects (font (size {size} {size}) (thickness {bold})){mirror}))')


def pad(kind, i, x, y, drill, plated):
    if plated:
        size = drill + (0.8 if kind == "leg" else 0.5)
        body = f'(pad "1" thru_hole circle (at 0 0) (size {n(size)} {n(size)}) (drill {n(drill)}) (layers "*.Cu" "*.Mask"))'
    else:
        body = f'(pad "" np_thru_hole circle (at 0 0) (size {n(drill)} {n(drill)}) (drill {n(drill)}) (layers "*.Cu" "*.Mask"))'
    return (f'  (footprint "pinvyn:{kind.replace(" ", "_")}" (layer "F.Cu") (at {n(x + OX)} {n(y + OY)})\n'
            f'    (attr exclude_from_pos_files exclude_from_bom)\n'
            f'    (fp_text reference "H{i}" (at 0 0) (layer "F.Fab") hide (effects (font (size 1 1) (thickness 0.15))))\n'
            f'    (fp_text value "{kind}" (at 0 0) (layer "F.Fab") hide (effects (font (size 1 1) (thickness 0.15))))\n'
            f'    {body})')


def shapes(items, x, y, width, mirror=False):
    out = []
    for q in items:
        k = -width if mirror else width
        p = Polygon([(x + a * k, y + b * width) for a, b in q["outer"]],
                    [[(x + a * k, y + b * width) for a, b in h] for h in q["holes"]]).buffer(0)
        for piece in getattr(p, "geoms", [p]):
            out.append(piece)
    return out


def silk_poly(p, layer):
    """KiCad polygons have no holes, so a shape with holes is cut into pieces first."""
    if p.interiors:
        x = Polygon(p.interiors[0]).centroid.x
        x0, y0, x1, y1 = p.bounds
        parts = []
        for b in (box(x0 - 1, y0 - 1, x + 0.15, y1 + 1), box(x - 0.15, y0 - 1, x1 + 1, y1 + 1)):   # overlap, no seam
            q = p.intersection(b)
            parts += [r for r in getattr(q, "geoms", [q]) if r.geom_type == "Polygon" and r.area > 0.003]
        return [s for q in parts for s in silk_poly(q, layer)]
    pts = " ".join(f"(xy {n(a + OX)} {n(b + OY)})" for a, b in list(p.exterior.coords)[:-1])
    return [f'  (gr_poly (pts {pts}) (stroke (width 0) (type solid)) (fill solid) (layer "{layer}"))']


def label_spot(shape, k, u, w, h):
    """First free place next to a key where a w x h label fits on the plate."""
    cx, cy = k["cx"] * u, k["cy"] * u
    for dx, dy, r in ((0, 9.5, 0), (0, -9.5, 0), (9.5, 0, 90), (-9.5, 0, 90), (0, 8.4, 0), (0, -8.4, 0), (8.6, 0, 90),
                      (-8.6, 0, 90)):
        for slide in (0, -3, 3, -5, 5):
            a, b = (dx + slide, dy) if r == 0 else (dx, dy + slide)
            t = affinity.rotate(affinity.translate(box(-w / 2, -h / 2, w / 2, h / 2), 0, 0), r, origin=(0, 0))
            t = g.place(affinity.translate(t, a, b), cx, cy, k["rot"])
            if shape.buffer(-0.25).contains(t):
                return t.centroid.x, t.centroid.y, r - k["rot"], t
    return None


def pin_lines(name):
    p = wiring.PINS[name]
    short = lambda s: s.split(" ")[0].replace("P", "").replace(".", "")
    rows = "  ".join(f"R{i} {short(s)}" for i, s in enumerate(p["rows"]))
    cols = [f"C{i} {short(s)}" for i, s in enumerate(p["cols"])]
    other = {a: short(s) for a, s in p["other"]}
    out = []
    r = rows.split("  ")
    out += ["  ".join(r[i:i + 2]) for i in range(0, len(r), 2)]
    out += ["  ".join(cols[i:i + 2]) for i in range(0, len(cols), 2)]
    if name == "left":
        out += [f"LINK TX {other['Link TX, to right RX']} RX {other['Link RX, from right TX']}",
                f"SCRL V {other['Scroll V, A']} {other['Scroll V, B']}",
                f"SCRL H {other['Scroll H, A']} {other['Scroll H, B']}",
                f"LCD {other['Display MOSI']} {other['Display SCK']} {other['Display CS']}"]
    else:
        out += [f"LINK TX {other['Link TX, to left RX']} RX {other['Link RX, from left TX']}",
                f"BALL CLK {other['Sensor SCLK']} DAT {other['Sensor SDIO']}",
                f"CS {other['Sensor NCS']} MOT {other['Sensor MOTION']}"]
    return out


def build(name, half, u, logo):
    outline, cuts, holes = g.plate(name, half, u)
    shape = g.solid_shape(outline, cuts, holes)
    edge = outline
    for c in cuts:
        edge = edge.difference(c)
    edge = edge.simplify(0.004)
    assert edge.geom_type == "Polygon", name
    out = ["(kicad_pcb (version 20221018) (generator pinvyn)", "  (general (thickness 1.6))", '  (paper "A3")', LAYERS]
    out += ring(edge.exterior.coords)
    for r in edge.interiors:
        out += ring(r.coords)
    for i, (kind, x, y, d, plated) in enumerate(holes, 1):
        out.append(pad(kind, i, x, y, d, plated or kind == "leg"))
    taken = []
    missing = []
    for k in half["keys"]:
        s = f'{SHOW.get(k["label"], k["label"])} R{k["row"]}C{k["col"]}'
        spot = label_spot(shape.difference(g.unary_union(taken)) if taken else shape, k, u, len(s) * 1.05 + 0.4, 1.7)
        if spot is None:
            missing.append(k["label"])
            continue
        x, y, r, t = spot
        taken.append(t)
        out.append(text(s, x, y, "B.SilkS", rot=r))
    lx, ly = g.PIN_LIST[name]
    rows = pin_lines(name)
    for i, s in enumerate(rows):
        out.append(text(s, lx, ly + (i - (len(rows) - 1) / 2) * 1.95, "B.SilkS", size=1.15))
    lx, ly, width = g.LOGO[name]
    # the halves carry a pair of wings; the name appears once, exactly as drawn
    art = trace_logo.printable(shapes(logo["feather"], lx, ly, width, mirror=name == "right"))
    if name == "left":
        art += shapes(logo["text"], lx, ly, width)
    free = shape.buffer(-0.3)
    for p in art:
        assert free.contains(p), (name, "logo leaves the plate")
        out += silk_poly(p, "F.SilkS")
    out.append(")")
    OUT.mkdir(exist_ok=True)
    path = OUT / f"pinvyn-v0.1-plate-{name}.kicad_pcb"
    path.write_text("\n".join(out) + "\n")
    x0, y0, x1, y1 = outline.bounds
    print(f"{path.name}: {x1 - x0:.1f} x {y1 - y0:.1f} mm, {len(cuts)} cutouts, {len(holes)} drilled holes, "
          f"labels missing for: {missing or 'none'}")


def main():
    u, halves = g.load()
    logo = json.loads((ROOT / "logo" / "pinvyn-logo.json").read_text())
    for name, half in halves.items():
        build(name, half, u, logo)


if __name__ == "__main__":
    main()
