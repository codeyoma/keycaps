"""Final checks for finished keycaps: stem identity, size, and thinnest skirt wall.

Usage: final_check.py ORIGINAL FINISHED [FINISHED ...]
"""
import sys

import numpy as np
import trimesh
from shapely.geometry import Polygon


def stem_insert(mesh):
    bodies = sorted(mesh.split(only_watertight=False), key=lambda b: b.volume)
    return bodies[0]


def leg_vertices(mesh):
    """Unique float32 vertices of the stem legs (the insert minus its plate)."""
    insert = stem_insert(mesh)
    v = np.asarray(insert.vertices, dtype=np.float32)
    top = insert.vertices[:, 2].min() + 3.8
    # Strictly below the underside, so a merged cap's underside vertices are not counted.
    v = v[(np.abs(v[:, 0]) <= 3.6) & (np.abs(v[:, 1]) <= 1.7) & (v[:, 2] < top - 1e-4)]
    return np.unique(v, axis=0)


def thinnest_wall(mesh, z_lo, z_hi):
    """Smallest distance between the skirt's outer and inner outline over a height range."""
    best = (np.inf, None)
    for z in np.arange(z_lo, z_hi, 0.05):
        sec = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        if sec is None:
            continue
        rings = sorted((Polygon(sec.vertices[e.points][:, :2]) for e in sec.entities if len(e.points) > 3),
                       key=lambda p: -abs(p.area))
        if len(rings) < 2:
            continue
        outer, inner = rings[0], rings[1]
        if not outer.contains(inner.representative_point()):
            continue
        d = outer.exterior.distance(inner.exterior)
        if d < best[0]:
            best = (d, z)
    return best


orig = trimesh.load_mesh(sys.argv[1])
orig_stem = leg_vertices(orig)
legs_top = stem_insert(orig).vertices[:, 2].min() + 3.8
w0, z0 = thinnest_wall(orig, orig.bounds[0][2] + 1.85, legs_top - 0.05)
print(f"{sys.argv[1].rsplit('/', 1)[-1]}: thinnest skirt wall {w0:.2f} mm (at z {z0:.2f})")
for path in sys.argv[2:]:
    m = trimesh.load_mesh(path)
    size = m.bounds[1] - m.bounds[0]
    same = np.array_equal(leg_vertices(m), orig_stem)
    w, z = thinnest_wall(m, orig.bounds[0][2] + 1.85, legs_top - 0.05)
    print(f"  {path.rsplit('/', 1)[-1]}: size {size[0]:.2f} x {size[1]:.2f} x {size[2]:.2f}, "
          f"stem identical={same}, watertight={m.is_watertight}, thinnest skirt wall {w:.2f} mm (at z {z:.2f})")
