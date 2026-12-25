#!/usr/bin/env python3
"""Draws both halves in real size on two A4 pages, to judge the layout before ordering.

Print at 100 % ("actual size", not "fit to page"), check the ruler, cut out the
halves and put your hands on them.

Output: layout/pinvyn-v0.1-paper-test.pdf
Needs: pip install cairocffi shapely
"""
import math
import sys
from pathlib import Path

import cairocffi as cairo

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "case"))
import plate_geometry as g  # noqa: E402

PAGE = (297.0, 210.0)
MM = 72 / 25.4
INK, GREY, RED = (0.10, 0.10, 0.12), (0.62, 0.62, 0.66), (0.75, 0.10, 0.12)


def text(c, s, x, y, size, colour=INK, centre=True, bold=False):
    c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    e = c.text_extents(s)
    c.move_to(x - e[2] / 2 - e[0] if centre else x, y - e[3] / 2 - e[1] if centre else y)
    c.set_source_rgb(*colour)
    c.show_text(s)
    c.new_path()


def block(c, w, h, r=1.6):
    c.new_sub_path()
    for x, y, a in ((w / 2 - r, -h / 2 + r, -90), (w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180)):
        c.arc(x, y, r, math.radians(a), math.radians(a + 90))
    c.close_path()


def page(c, name, half, u):
    outline, _, holes = g.plate(name, half, u)
    x0, y0, x1, y1 = outline.bounds
    text(c, f"Pinvyn v0.1, {name} half, real size", 12, 14, 5.0, centre=False, bold=True)
    text(c, "Print at 100 % (actual size). This line must measure exactly 100 mm:", 12, 20.5, 3.3, centre=False)
    c.set_source_rgb(*INK)
    c.set_line_width(0.3)
    c.move_to(12, 26); c.line_to(112, 26)
    for i in range(11):
        c.move_to(12 + 10 * i, 24.4 if i % 5 == 0 else 25.1); c.line_to(12 + 10 * i, 27.6 if i % 5 == 0 else 26.9)
    c.stroke()
    c.save()
    c.translate((PAGE[0] - (x1 - x0)) / 2 - x0, 34 + (PAGE[1] - 44 - (y1 - y0)) / 2 - y0)
    for i, (x, y) in enumerate(outline.exterior.coords):
        (c.move_to if i == 0 else c.line_to)(x, y)
    c.close_path()
    c.set_source_rgb(0.97, 0.97, 0.975); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(0.35); c.stroke()
    for kind, x, y, d, _ in holes:
        if kind == "leg":
            c.new_sub_path(); c.arc(x, y, d / 2, 0, 2 * math.pi)
    c.set_source_rgb(*GREY); c.set_line_width(0.2); c.stroke()
    for k in half["keys"]:
        c.save()
        c.translate(k["cx"] * u, k["cy"] * u)
        c.rotate(math.radians(k["rot"]))
        block(c, k["w"] * u - 1.0, u - 1.0)
        c.set_source_rgb(1, 1, 1); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(0.3); c.stroke()
        text(c, k["label"], 0, 0, 3.6 if len(k["label"]) > 2 else 4.6)
        c.restore()
    for p in half["parts"]:
        c.save()
        c.translate(p["cx"] * u, p["cy"] * u)
        if p["kind"] == "trackball":
            c.new_path()
            c.arc(0, 0, 17.0, 0, 2 * math.pi)
            c.set_source_rgb(0.98, 0.90, 0.90); c.fill_preserve()
            c.set_source_rgb(*RED); c.set_line_width(0.5); c.stroke()
            text(c, "ball", 0, -2.2, 4.2, RED)
            text(c, "34 mm", 0, 3.6, 3.4, RED)
        else:
            c.rotate(math.radians(p["rot"]))
            wheel = p["kind"].startswith("scroll")
            w, h = (p["w"] * u, p["h"] * u)
            block(c, w, h)
            c.set_source_rgb(*((0.98, 0.90, 0.90) if wheel else (0.90, 0.92, 0.94))); c.fill_preserve()
            c.set_source_rgb(*(RED if wheel else GREY)); c.set_line_width(0.4); c.stroke()
            if h > 1.6 * w:
                c.rotate(-math.pi / 2)
            text(c, p["label"], 0, 0, 2.8, RED if wheel else INK)
        c.restore()
    c.restore()
    c.show_page()


def main():
    out = HERE / "pinvyn-v0.1-paper-test.pdf"
    surface = cairo.PDFSurface(str(out), PAGE[0] * MM, PAGE[1] * MM)
    c = cairo.Context(surface)
    c.scale(MM, MM)
    u, halves = g.load()
    for name in ("left", "right"):
        page(c, name, halves[name], u)
    surface.finish()
    print("wrote", out.name)


if __name__ == "__main__":
    main()
