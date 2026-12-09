"""Pack resized keycaps into sprue-connected sets for ordering at JLC3DP.

Follows the layout of the KLP Lame "Production" files, which people order from
JLC3DP: up to 9 caps per file in a 3 x 3 grid with 1.5 mm gaps, joined by small
connectors under the bottom edge of each skirt. The connectors are 3.0 x 1.5 mm in
section, the minimum JLC's connected-parts guide asks for (KLP's are 0.93 mm thick).
A connector reaches 0.13 mm up into the bottom of the skirt wall, from the cap's outer
edge to the wall's inner edge, so nothing is left inside the cap once it is cut off.
(KLP's connectors reach 0.43 mm past the wall into the cap; on 16 mm caps such a
leftover would overlap the switch housing.) The skirt's outer bottom edge is rounded,
so after a cut flush with the rim a lip up to 0.13 mm tall stays on that edge; sanding
the rim flat removes it.

Each file is fused into one solid, as JLC's connected-parts guide asks.
"""
import argparse
import math
from pathlib import Path

import manifold3d as mf
import numpy as np
import trimesh

GAP = 1.5  # between neighbouring caps
CONNECTOR_REACH = 0.7  # under each rim; the wall's inner face is 0.75 mm in from the cap edge
CONNECTOR_WIDTH = 3.0
CONNECTOR_BELOW_RIM = 1.37  # 1.5 mm thick in total
CONNECTOR_INTO_RIM = 0.13
COLUMNS = 3

# One list per file of (variant, count), chosen after the fit-test kit: Saddle caps on the home
# row and the rows below it, Saddle Tilted on the top and bottom letter rows, Saddle homing caps
# in three versions to compare (big dots, bar, shorter bar nearer the front edge), Thumb caps,
# and a file of plain Normal caps to try or swap in. 62 caps for the 42 keys of a moNa2.
FULL_SET = [
    [("Saddle_Tilted", 9)],
    [("Saddle_Tilted", 9)],
    [("Saddle", 9)],
    [("Saddle", 9)],
    [("Thumb", 9)],
    [("Saddle_Tilted", 2), ("Saddle_HomingDots", 2), ("Saddle_HomingBar", 2), ("Saddle_HomingBarLow", 2)],
    [("Normal", 9)],
]


def to_manifold(mesh):
    """Convert to manifold3d, failing loudly: an invalid mesh would otherwise turn empty."""
    man = mf.Manifold(mf.Mesh(vert_properties=np.asarray(mesh.vertices, dtype=np.float32),
                              tri_verts=np.asarray(mesh.faces, dtype=np.uint32)))
    if man.status() != mf.Error.NoError or man.is_empty():
        raise ValueError(f"mesh is not a closed solid: {man.status()}")
    return man


def rim_height(mesh):
    """Lowest point within 1 mm of the outline: the skirt bottom of a cap, the tab bottom of a coupon."""
    v = mesh.vertices
    lo, hi = mesh.bounds[0][:2], mesh.bounds[1][:2]
    edge = ((v[:, :2] < lo + 1.0) | (v[:, :2] > hi - 1.0)).any(axis=1)
    return v[edge, 2].min()


def connectors(cells, rim):
    """Connector boxes between grid neighbours, as (box, cell, neighbour).

    `cells` maps (row, col) to (x, y, half_width, half_depth). Each connector runs from
    CONNECTOR_REACH inside one cap's edge to CONNECTOR_REACH inside the other's, so caps
    of different sizes in one file are held equally well.
    """
    z0, z1 = rim - CONNECTOR_BELOW_RIM, rim + CONNECTOR_INTO_RIM
    boxes = []
    for (r, c), (x, y, hx, hy) in cells.items():
        if (r, c + 1) in cells:  # to the right
            x2, _, hx2, _ = cells[(r, c + 1)]
            a, b = x + hx - CONNECTOR_REACH, x2 - hx2 + CONNECTOR_REACH
            box = mf.Manifold.cube((b - a, CONNECTOR_WIDTH, z1 - z0), True)
            boxes.append((box.translate(((a + b) / 2, y, (z0 + z1) / 2)), (r, c), (r, c + 1)))
        if (r + 1, c) in cells:  # below
            _, y2, _, hy2 = cells[(r + 1, c)]
            a, b = y - hy + CONNECTOR_REACH, y2 + hy2 - CONNECTOR_REACH
            box = mf.Manifold.cube((CONNECTOR_WIDTH, a - b, z1 - z0), True)
            boxes.append((box.translate((x, (a + b) / 2, (z0 + z1) / 2)), (r, c), (r + 1, c)))
    return boxes


def build_set(cap_paths, out_path):
    caps = [trimesh.load_mesh(p) for p in cap_paths]
    rims = [rim_height(c) for c in caps]
    rim = min(rims)
    pitch_x = max(c.extents[0] for c in caps) + GAP
    pitch_y = max(c.extents[1] for c in caps) + GAP
    cols = min(COLUMNS, len(caps))
    rows = math.ceil(len(caps) / cols)

    solids, cells = [], {}
    for i, (cap, cap_rim) in enumerate(zip(caps, rims)):
        r, c = divmod(i, cols)
        x, y = c * pitch_x, -r * pitch_y
        cells[(r, c)] = (x, y, cap.extents[0] / 2, cap.extents[1] / 2)
        # Line every cap's rim up at the same height so one connector fits all.
        solids.append(to_manifold(cap).translate((x, y, rim - cap_rim)))
    solids += [box for box, _, _ in connectors(cells, rim)]

    fused = mf.Manifold.batch_boolean(solids, mf.OpType.Add)
    out = fused.to_mesh()
    mesh = trimesh.Trimesh(np.asarray(out.vert_properties)[:, :3], np.asarray(out.tri_verts), process=False)
    mesh.apply_translation(-mesh.bounds[0])  # sit on the origin
    written = write_stl(mesh, out_path)
    return written, len(fused.decompose()), rows, cols


def write_stl(mesh, path):
    """Write an STL that stays watertight after float32 rounding (drops collapsed triangles)."""
    v32 = np.asarray(mesh.vertices, dtype=np.float32)
    uniq, inverse = np.unique(v32, axis=0, return_inverse=True)
    faces = inverse.reshape(-1)[mesh.faces]
    keep = (faces[:, 0] != faces[:, 1]) & (faces[:, 1] != faces[:, 2]) & (faces[:, 0] != faces[:, 2])
    clean = trimesh.Trimesh(uniq.astype(np.float64), faces[keep], process=False)
    clean.export(path)
    return clean


def expand(groups, cap_dir, size, extra_dir):
    """Cap files for the groups: resized caps from cap_dir, made variants (homing dots) from extra_dir."""
    paths = []
    for variant, count in groups:
        name = f"KLP_Lame_{variant}_{size}.stl"
        path = cap_dir / name if (cap_dir / name).exists() else extra_dir / name
        if not path.exists():
            raise FileNotFoundError(path)
        paths += [path] * count
    return paths


def label(groups):
    return "_".join(f"{v.replace('Normal_Homing', 'Homing').replace('Tilted_0.5up', 'Tilted05up').replace('_', '')}x{n}"
                    for v, n in groups)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--caps", type=Path, default=Path("keycaps/out"), help="folder with size subfolders")
    parser.add_argument("--size", default="16.5x16.5", help="cap size folder for the full set")
    parser.add_argument("--out", type=Path, default=Path("keycaps/jlc"))
    parser.add_argument("--set-name", default="full_set_saddle", help="folder name prefix for the full set")
    parser.add_argument("--test-kit", action="store_true", help="also build the small fit-test file")
    args = parser.parse_args()

    jobs = []
    if args.test_kit:
        # Extra parts come from make_test_variants.py.
        caps, extra = args.caps / "16.5x16.5", args.caps / "test_variants"
        test = [caps / "KLP_Lame_Normal_16.5x16.5.stl",
                args.caps / "16x16" / "KLP_Lame_Normal_16x16.stl",
                caps / "KLP_Lame_Tilted_16.5x16.5.stl",
                caps / "KLP_Lame_Thumb_16.5x16.5.stl",
                caps / "KLP_Lame_Saddle_16.5x16.5.stl",
                caps / "KLP_Lame_Normal_Homing_16.5x16.5.stl",
                extra / "KLP_Lame_Normal_HomingDots_16.5x16.5.stl",
                extra / "KLP_Lame_Normal_HomingBar_16.5x16.5.stl"]
        jobs.append((test, args.out / "0_test_kit" / "test_kit_v2_8caps.stl"))
        coupons = sorted(extra.glob("stem_fit_*.stl"))
        if not coupons:
            raise FileNotFoundError(extra / "stem_fit_*.stl")
        jobs.append((coupons, args.out / "0_test_kit" / "stem_fit_5.stl"))
    for i, groups in enumerate(FULL_SET, 1):
        paths = expand(groups, args.caps / args.size, args.size, args.caps / "test_variants")
        jobs.append((paths, args.out / f"{args.set_name}_{args.size}" / f"{i}_{label(groups)}.stl"))

    for paths, out_path in jobs:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        mesh, parts, rows, cols = build_set(paths, out_path)
        size = mesh.extents
        print(f"{out_path.relative_to(args.out)}: {len(paths)} caps in {rows}x{cols}, "
              f"{size[0]:.1f} x {size[1]:.1f} x {size[2]:.1f} mm, solids={parts}, "
              f"watertight={mesh.is_watertight}, volume={mesh.volume:.0f} mm^3")


if __name__ == "__main__":
    main()
