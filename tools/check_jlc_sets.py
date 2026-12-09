"""Check sprue-connected keycap sets and render a height-map preview of each.

For every set: count the Choc v1 legs at mid-length, check their size and the 5.7 mm
spacing within each pair, and draw a top view colored by height.
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh

files = [Path(p) for p in sys.argv[1:-1]]
out_png = Path(sys.argv[-1])
fig, axes = plt.subplots(1, len(files), figsize=(3.6 * len(files), 3.8))
axes = np.atleast_1d(axes)
for ax, path in zip(axes, files):
    m = trimesh.load_mesh(path)
    tip = m.bounds[0][2]
    # Legs of the lowest caps start at the bottom; probe 1.9 mm above each cap's own tip
    # by taking all small sections between tip and tip + 2.5.
    legs = []
    for z in np.arange(tip + 1.5, tip + 2.6, 0.5):
        sec = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        planar, T = sec.to_2D()
        for p in planar.polygons_full:
            if 2.5 < p.area < 4.5:
                c = (T @ np.array([p.centroid.x, p.centroid.y, 0, 1]))[:2]
                legs.append((round(c[0], 2), round(c[1], 2), p.bounds[2] - p.bounds[0], p.bounds[3] - p.bounds[1]))
    uniq = {}
    for x, y, w, l in legs:
        uniq.setdefault((x, y), (w, l))
    xs = sorted(uniq)
    pairs = 0
    for (x, y) in xs:
        if any(abs(x2 - x - 5.7) < 0.01 and abs(y2 - y) < 0.01 for (x2, y2) in xs):
            pairs += 1
    dims = np.array([sorted(v) for v in uniq.values()])
    print(f"{path.name}: {len(uniq)} legs, {pairs} pairs at 5.70 mm, leg size "
          f"{dims[:, 0].min():.3f}-{dims[:, 0].max():.3f} x {dims[:, 1].min():.3f}-{dims[:, 1].max():.3f} mm, "
          f"solids={len(m.split(only_watertight=False))}, watertight={m.is_watertight}")

    lo, hi = m.bounds
    gx = np.arange(lo[0], hi[0], 0.35)
    gy = np.arange(lo[1], hi[1], 0.35)
    X, Y = np.meshgrid(gx, gy)
    origins = np.column_stack([X.ravel(), Y.ravel(), np.full(X.size, hi[2] + 5)])
    locs, idx, _ = m.ray.intersects_location(origins, np.tile([0, 0, -1], (len(origins), 1)), multiple_hits=False)
    Z = np.full(X.size, np.nan)
    Z[idx] = locs[:, 2]
    ax.imshow(Z.reshape(X.shape), origin="lower", extent=(lo[0], hi[0], lo[1], hi[1]), cmap="viridis")
    ax.set_title(path.stem.replace("_", " "), fontsize=8)
    ax.set_axis_off()
fig.tight_layout()
fig.savefig(out_png, dpi=110)
print("saved", out_png)
