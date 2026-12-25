#!/usr/bin/env python3
"""Packs everything a print shop needs into pinvyn-v0.1-order-files.zip.

Each file name starts with the quantity, and every part lies the way it prints best.
Needs: pip install numpy trimesh. Run the generate_*.py scripts first.
"""
import argparse
import io
import zipfile
from pathlib import Path

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
WHEEL = "third_party/thqwgd001/THQWGD001_"
PARTS = [  # name in the zip, source, turn around x in degrees
    ("0-test-piece-print-first", "pinvyn-v0.1-coupon.stl", 0),
    ("1x-plate-left", "pinvyn-v0.1-plate-left.stl", 0),
    ("1x-plate-right", "pinvyn-v0.1-plate-right.stl", 0),
    ("1x-bottom-left", "pinvyn-v0.1-bottom-left.stl", 0),
    ("1x-bottom-right", "pinvyn-v0.1-bottom-right.stl", 0),
    ("1x-legs-left", "pinvyn-v0.1-legs-left.stl", 0),
    ("1x-legs-right", "pinvyn-v0.1-legs-right.stl", 0),
    ("1x-battery-tray", "pinvyn-v0.1-battery-tray.stl", 0),
    ("1x-small-ball-holder", "pinvyn-v0.1-ball-holder-19mm.stl", 0),
    ("2x-small-wheel-base", WHEEL + "base.stl", 0),
    ("2x-small-wheel-cover", WHEEL + "cover.stl", 0),
    ("2x-small-wheel-shaft", WHEEL + "shaft.stl", 0),
    ("2x-small-wheel", WHEEL + "wheel_curve.stl", 90),
]
LICENCES = {
    "ball-holder-pointabella-CERN-OHL-P.txt": "third_party/pointabella/LICENSE",
    "ball-holder-pointabella.md": "third_party/pointabella/README.md",
    "scroll-wheel-THQWGD001.md": "third_party/thqwgd001/README.md",
}


OTHERS = {
    "parts-overview.png": "pinvyn-v0.1-parts.png",
    "bottoms-for-laser-cutting/bottom-left.dxf": "pinvyn-v0.1-bottom-left.dxf",
    "bottoms-for-laser-cutting/bottom-right.dxf": "pinvyn-v0.1-bottom-right.dxf",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=HERE / "pinvyn-v0.1-order-files.zip")
    out = ap.parse_args().out
    top = out.stem
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(HERE / "print-settings.txt", f"{top}/print-settings.txt")
        for name, source, turn in PARTS:
            m = trimesh.load(HERE / source)
            m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(turn), (1, 0, 0)))
            low, high = m.bounds
            m.apply_translation((-(low[0] + high[0]) / 2, -(low[1] + high[1]) / 2, -low[2]))
            data = io.BytesIO()
            m.export(data, file_type="stl")
            z.writestr(f"{top}/{name}.stl", data.getvalue())
            print(f"{name}: {m.extents[0]:.0f} x {m.extents[1]:.0f} x {m.extents[2]:.1f} mm, watertight={m.is_watertight}")
        for name, source in OTHERS.items():
            z.write(HERE / source, f"{top}/{name}")
        for name, source in LICENCES.items():
            z.write(HERE / source, f"{top}/licences/{name}")


if __name__ == "__main__":
    main()
