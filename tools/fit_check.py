"""Place a keycap on a Choc v1 switch model and measure collisions at several travel depths.

The cap is seated so its underside (where the 3.8 mm stem legs start) rests on the
slider top. It is then pressed down by each travel value and
intersected with the switch housings. Slider collisions are ignored because the
model's slider has no leg holes.
"""
import argparse
from pathlib import Path

import numpy as np
import trimesh

LEG_LENGTH = 3.8


def load_cap(path):
    cap = trimesh.load_mesh(path)
    bodies = cap.split(only_watertight=False)
    if len(bodies) > 1:
        cap = trimesh.boolean.union(bodies, engine="manifold")
    return cap


def overlap(a, b):
    """Overlap volume outside the stem column, plus the lowest cap z where it happens.

    Pieces inside the stem column are the legs passing into the slider, which the
    model does not hollow out, so they are not real collisions.
    """
    try:
        hit = trimesh.boolean.intersection([a, b], engine="manifold")
    except Exception:
        return float("nan")
    if hit.is_empty:
        return 0.0
    vol = 0.0
    for piece in hit.split(only_watertight=False):
        cx, cy, _ = piece.bounds.mean(axis=0)
        if abs(cx) < 3.7 and abs(cy) < 1.8:
            continue
        vol += abs(piece.volume)
    return vol


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("parts", type=Path, help="directory with switch part STLs from wrl_to_parts.py")
    parser.add_argument("caps", nargs="+", type=Path)
    parser.add_argument("--travel", type=float, nargs="+", default=[0, 2.0, 2.5, 3.0, 3.5])
    args = parser.parse_args()

    top = trimesh.load_mesh(args.parts / "1_1_1.stl")
    bottom = trimesh.load_mesh(args.parts / "0.0980392_0.0980392_0.0980392.stl")
    slider = trimesh.load_mesh(args.parts / "0.533333_0.235294_0.stl")
    slider_top = slider.bounds[1][2]

    print("travel (mm):" + "".join(f"{t:>14.1f}" for t in args.travel))
    for path in args.caps:
        cap = load_cap(path)
        legs = cap.vertices[(np.abs(cap.vertices[:, 0]) < 3.6) & (np.abs(cap.vertices[:, 1]) < 1.7)]
        seat_z = legs[:, 2].min() + LEG_LENGTH
        row = []
        for t in args.travel:
            placed = cap.copy()
            placed.apply_translation([0, 0, slider_top - seat_z - t])
            row.append(f"{overlap(placed, top):6.2f}/{overlap(placed, bottom):<6.2f}")
        print(f"{path.name[:40]:40s}" + "".join(f"{r:>14s}" for r in row))
    print("cells are overlap volume in mm^3: top housing / bottom housing")


if __name__ == "__main__":
    main()
