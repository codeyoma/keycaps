"""Render a before/after comparison image for one KLP Lame keycap."""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from shapely.geometry import MultiPoint

PITCH = 17.0
orig = trimesh.load_mesh(sys.argv[1])
variants = [(label, trimesh.load_mesh(p)) for label, p in zip(("16.5 mm", "16.0 mm"), sys.argv[2:4])]
out_path = sys.argv[4]

colors = {"original 17.5 mm": "#d62728", "16.5 mm": "#1f77b4", "16.0 mm": "#2ca02c"}
meshes = [("original 17.5 mm", orig)] + variants

fig = plt.figure(figsize=(13, 5))

# 1. Top view: three keys side by side at moNa2's 17 mm pitch.
ax = fig.add_subplot(1, 2, 1)
for label, m in meshes:
    hull = MultiPoint(m.vertices[:, :2]).convex_hull
    xs, ys = hull.exterior.xy
    for k in (-1, 0, 1):
        ax.plot(np.array(xs) + k * PITCH, ys, color=colors[label], lw=1.4, label=label if k == 0 else None)
for k in (-0.5, 0.5):
    ax.axvline(k * PITCH, color="gray", ls=":", lw=1)
ax.set_aspect("equal")
ax.set_title("Top view at 17 mm pitch (dotted = key boundary)")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3, fontsize=9)

# 2. Side cross-section through the stem (y = 0).
ax = fig.add_subplot(1, 2, 2)
for label, m in meshes:
    sec = m.section(plane_origin=[0, 0, 0], plane_normal=[0, 1, 0])
    for ent in sec.entities:
        pts = sec.vertices[ent.points]
        ax.plot(pts[:, 0], pts[:, 2], color=colors[label], lw=1.0)
ax.set_aspect("equal")
ax.set_xlabel("x (mm)")
ax.set_ylabel("z (mm)")
ax.set_title("Cross-section at y = 0 (stem legs overlap = unchanged)")

fig.tight_layout()
fig.savefig(out_path, dpi=130)
print("saved", out_path)
