"""Check finished keycaps against the Kailh Choc v1 keycap stem spec.

Reference: KeyV2 (rsheldiii/KeyV2, src/settings.scad and src/stems/choc.scad) models
the Choc v1 stem as two 1.2 x 3.0 mm legs, 5.7 mm apart along X.

Checks per file:
  - each leg's footprint, center, and verticality against the spec
  - leg length below the cap underside
  - nothing but the legs below the underside inside the skirt (where the slider sits)
  - the underside is solid over the slider's top face, so the cap seats on it
  - the stem insert (legs + a plate embedded in the cap) overlaps the shell, so the
    legs are anchored inside the cap rather than just touching it
"""
import sys

import manifold3d as mf
import numpy as np
import trimesh
from shapely.geometry import box

SPEC_LEG = (1.2, 3.0)
SPEC_SPACING = 5.7
SLIDER_TOP = box(-5.17, -2.25, 5.17, 3.41)  # from the kiswitch Choc v1 model


def section_polys(mesh, z):
    """Filled cross-section polygons (holes respected) at height z, in mesh XY coordinates."""
    sec = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if sec is None:
        return []
    planar, T = sec.to_2D()
    return [trimesh.path.polygons.transform_polygon(p, T[[0, 1, 3]][:, [0, 1, 3]])
            for p in planar.polygons_full]


def to_manifold(mesh):
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(mesh.vertices, dtype=np.float32),
                               tri_verts=np.asarray(mesh.faces, dtype=np.uint32)))


for path in sys.argv[1:]:
    cap = trimesh.load_mesh(path)
    bodies = sorted(cap.split(only_watertight=False), key=lambda b: b.volume)
    insert, shell = bodies[0], bodies[-1]
    tip = insert.vertices[:, 2].min()
    seat = tip + 3.8
    problems = []

    # Legs: footprint mid-length (above the tip chamfer, below the root fillet) and at
    # the tip, and how far the center drifts between them.
    root = sorted((p for p in section_polys(cap, seat - 1.9) if p.area < 6), key=lambda p: p.centroid.x)
    tipsec = sorted((p for p in section_polys(cap, tip + 0.05) if p.area < 6), key=lambda p: p.centroid.x)
    if len(root) != 2 or len(tipsec) != 2:
        problems.append(f"expected 2 legs, found {len(root)} at root / {len(tipsec)} at tip")
        print(f"{path.rsplit('/', 1)[-1]}: " + "; ".join(problems))
        continue
    sizes = [(p.bounds[2] - p.bounds[0], p.bounds[3] - p.bounds[1]) for p in root]
    spacing = root[1].centroid.x - root[0].centroid.x
    drift = max(abs(a.centroid.x - b.centroid.x) + abs(a.centroid.y - b.centroid.y) for a, b in zip(root, tipsec))
    y_center = max(abs(p.centroid.y) for p in root)
    for w, l in sizes:
        if abs(w - SPEC_LEG[0]) > 0.05 or abs(l - SPEC_LEG[1]) > 0.05:
            problems.append(f"leg {w:.3f} x {l:.3f} differs from {SPEC_LEG}")
    if abs(spacing - SPEC_SPACING) > 0.01:
        problems.append(f"spacing {spacing:.3f}")
    if drift > 0.01 or y_center > 0.01:
        problems.append(f"legs not vertical/centered (drift {drift:.3f}, y {y_center:.3f})")

    # Below the underside, inside the skirt, only the legs may exist.
    stray = [p for p in section_polys(cap, seat - 0.05)
             if p.area < 6 and abs(abs(p.centroid.x) - SPEC_SPACING / 2) > 0.05]
    if stray:
        problems.append(f"{len(stray)} extra solids under the underside")

    # The underside must be solid over the whole slider top face.
    above = section_polys(shell, seat + 0.05)
    coverage = sum(p.intersection(SLIDER_TOP).area for p in above) / SLIDER_TOP.area
    if coverage < 0.999:
        problems.append(f"underside covers only {coverage:.1%} of the slider top")

    # The insert must fuse with the shell into one solid.
    if len(bodies) == 1:
        anchor = "single solid"
    else:
        a, b = to_manifold(shell), to_manifold(insert)
        fused = a + b
        embedded = a.volume() + b.volume() - fused.volume()
        if len(fused.decompose()) != 1 or embedded <= 0:
            problems.append("stem insert not anchored in the cap")
        anchor = f"insert embedded {embedded:.1f} mm^3"

    print(f"{path.rsplit('/', 1)[-1]}: legs {sizes[0][0]:.3f}x{sizes[0][1]:.3f} / {sizes[1][0]:.3f}x{sizes[1][1]:.3f} "
          f"mid-length, {tipsec[0].bounds[2]-tipsec[0].bounds[0]:.3f}x{tipsec[0].bounds[3]-tipsec[0].bounds[1]:.3f} at tip, "
          f"spacing {spacing:.3f}, length {seat - tip:.2f}, drift {drift:.4f}, "
          f"slider seat coverage {coverage:.0%}, {anchor}"
          + (f"  PROBLEMS: {'; '.join(problems)}" if problems else "  OK"))
