"""Make the extra parts for the second fit-test kit.

Homing caps (from the resized Normal cap; for the full set, also from the Saddle cap):
  - HomingDots: three domed dots, 1.0 mm across and 0.3 mm tall, 2.0 mm apart.
  - HomingBar: one rounded bar, 5.0 mm long, 0.8 mm wide and 0.5 mm tall.
  - HomingBarLow (Saddle only): the same bar 4.0 mm long, 3.0 mm toward the front edge.
The original KLP Lame homing dots are 0.7 mm across and 0.1 mm tall, below the
0.8 mm minimum raised detail JLC3DP gives for resin.

Stem-fit coupons: the real Choc v1 legs of the resized Normal cap, with their width
and length changed by STEM_OFFSETS, under a small tab. The tab top has one groove per
coupon number (1 = thinnest legs, 3 = unchanged, 5 = thickest), so the coupons can be
told apart after the runners are cut off.
"""
import argparse
from pathlib import Path

import manifold3d as mf
import numpy as np
import trimesh

UNDERSIDE_Z = 3.3  # flat cap underside around the stem; the legs hang 3.8 mm below it
LEG_CENTER_X = 2.85  # legs are 5.7 mm apart
STEM_OFFSETS = [-0.10, -0.05, 0.0, 0.05, 0.10]  # change of leg width and length, in mm
TAB = (14.0, 8.0, 2.5)  # coupon tab size
NOTCH = (1.0, 1.0)  # groove width and depth; JLC's resin minimum for engraved detail is 0.8 mm


def to_manifold(mesh):
    """Convert to manifold3d, failing loudly: an invalid mesh would otherwise turn empty."""
    man = mf.Manifold(mf.Mesh(vert_properties=np.asarray(mesh.vertices, dtype=np.float32),
                              tri_verts=np.asarray(mesh.faces, dtype=np.uint32)))
    if man.status() != mf.Error.NoError or man.is_empty():
        raise ValueError(f"mesh is not a closed solid: {man.status()}")
    return man


def from_manifold(man):
    out = man.to_mesh()
    return trimesh.Trimesh(np.asarray(out.vert_properties)[:, :3], np.asarray(out.tri_verts), process=False)


def top_height(cap, x, y):
    """Height of the cap's top surface at (x, y)."""
    hits, _, _ = cap.ray.intersects_location([[x, y, 50.0]], [[0, 0, -1.0]], multiple_hits=False)
    return hits[0, 2]


def dome(cap, x, y, diameter, height):
    """Spherical dome standing `height` above the top surface, `diameter` across at the surface."""
    a = diameter / 2
    r = (a * a + height * height) / (2 * height)
    z = top_height(cap, x, y) + height - r
    return mf.Manifold.sphere(r, 48).translate((x, y, z))


def bar(cap, length, width, height, y=0.0, step=0.25):
    """Rounded bar along X at `y` (0 = cap centre, negative = toward the front), following the top surface."""
    # Spheres of radius width/2 sunk so their tops stand `height` above the surface.
    r = width / 2
    xs = np.linspace(-(length - width) / 2, (length - width) / 2,
                     int(np.ceil((length - width) / step)) + 1)
    balls = [mf.Manifold.sphere(r, 32).translate((x, y, top_height(cap, x, y) + height - r)) for x in xs]
    links = [mf.Manifold.batch_hull([a, b]) for a, b in zip(balls, balls[1:])]
    return mf.Manifold.batch_boolean(links, mf.OpType.Add)


def homing_caps(cap):
    base = to_manifold(cap)
    dots = [dome(cap, x, 0.0, 1.0, 0.3) for x in (-2.0, 0.0, 2.0)]
    return {
        "HomingDots": mf.Manifold.batch_boolean([base] + dots, mf.OpType.Add),
        "HomingBar": base + bar(cap, 5.0, 0.8, 0.5),
        "HomingBarLow": base + bar(cap, 4.0, 0.8, 0.5, y=-3.0),
    }


def thicken_legs(stem, offset):
    """Move the leg faces outward by offset / 2 each, so width and length change by `offset`.

    The shift is full on the leg faces and their root fillets and fades to zero along
    the flat underside between the legs, so nothing folds over.
    """
    v = stem.vertices.copy()
    below = v[:, 2] < UNDERSIDE_Z + 1e-4
    x, y = v[below, 0], v[below, 1]
    cx = np.where(x >= 0, LEG_CENTER_X, -LEG_CENTER_X)
    dx = offset / 2 * np.clip((x - cx) / 0.3, -1, 1) * np.clip(np.abs(x) / 1.8, 0, 1)
    dy = offset / 2 * np.clip(y / 1.0, -1, 1)
    v[below, 0] += dx
    v[below, 1] += dy
    return trimesh.Trimesh(v, stem.faces, process=False)


def stem_coupon(cap, number, offset):
    # The legs and root fillets, plus 0.3 mm of the cap above the underside to fuse into the tab.
    box = mf.Manifold.cube((9.0, 5.0, UNDERSIDE_Z + 0.3 + 1.0)).translate((-4.5, -2.5, -1.0))
    stem = thicken_legs(from_manifold(to_manifold(cap) ^ box), offset)
    tx, ty, tz = TAB
    tab = mf.Manifold.cube((tx, ty, tz)).translate((-tx / 2, -ty / 2, UNDERSIDE_Z))
    # Grooves across the top, toward one long edge, so the underside stays a full seat.
    nw, nd = NOTCH
    for i in range(number):
        x = (i - (number - 1) / 2) * 2 * nw
        tab -= mf.Manifold.cube((nw, ty / 2, nd + 1.0)).translate((x - nw / 2, 0.0, UNDERSIDE_Z + tz - nd))
    return tab + to_manifold(stem)


def write_stl(man, path):
    """Write an STL that stays watertight after float32 rounding (drops collapsed triangles)."""
    mesh = from_manifold(man)
    v32 = np.asarray(mesh.vertices, dtype=np.float32)
    uniq, inverse = np.unique(v32, axis=0, return_inverse=True)
    faces = inverse.reshape(-1)[mesh.faces]
    keep = (faces[:, 0] != faces[:, 1]) & (faces[:, 1] != faces[:, 2]) & (faces[:, 0] != faces[:, 2])
    clean = trimesh.Trimesh(uniq.astype(np.float64), faces[keep], process=False)
    clean.export(path)
    return clean


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--cap", type=Path, default=Path("keycaps/out/16.5x16.5/KLP_Lame_Normal_16.5x16.5.stl"))
    parser.add_argument("--saddle-cap", type=Path,
                        default=Path("keycaps/out/16.5x16.5/KLP_Lame_Saddle_16.5x16.5.stl"))
    parser.add_argument("--out", type=Path, default=Path("keycaps/out/test_variants"))
    args = parser.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    cap = trimesh.load_mesh(args.cap)
    parts = {f"KLP_Lame_Normal_{name}_16.5x16.5.stl": man for name, man in homing_caps(cap).items()
             if name != "HomingBarLow"}
    # The full set's homing caps: Saddle, like the rest of the home row, with the dots the test kit picked
    saddle = trimesh.load_mesh(args.saddle_cap)
    parts.update({f"KLP_Lame_Saddle_{name}_16.5x16.5.stl": man for name, man in homing_caps(saddle).items()})
    for number, offset in enumerate(STEM_OFFSETS, 1):
        parts[f"stem_fit_{number}_{offset:+.2f}.stl"] = stem_coupon(cap, number, offset)
    for name, man in parts.items():
        written = write_stl(man, args.out / name)
        size = written.extents
        print(f"{name}: {size[0]:.2f} x {size[1]:.2f} x {size[2]:.2f} mm, "
              f"solids={len(written.split(only_watertight=False))}, watertight={written.is_watertight}")


if __name__ == "__main__":
    main()
