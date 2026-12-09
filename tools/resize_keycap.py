"""Narrow KLP Lame Choc v1 keycaps to fit a tighter key pitch without touching the stem.

The keycap is resized with a smooth warp along X and Y instead of a uniform scale:

  - The stem legs and their root fillets (|x| <= 3.7, |y| <= 1.75) never move.
  - Between the stem and the skirt, the shift eases in, so the top surface stays smooth.
  - The skirt is shifted as a whole, so its wall keeps its original thickness.
  - The shift fades out toward the rounded corners. The original corners already sit
    inside the smaller outline, and they also hug the Choc v1 housing corners with
    almost no gap, so they are left where the original design put them.

The ease curve is t - sin(2*pi*t) / (2*pi), whose slope is zero at both ends.

The original files are two overlapping solids: the cap, and a stem insert (legs plus
a plate buried inside the cap). The output fuses them into one solid so print
services do not flag intersecting shells.

Some flat faces of the cap are long, thin triangle strips (up to 11.6 mm). The shift
changes along such a strip, so warping only its corners can flip a triangle over.
The cap shell is therefore split into edges of at most MAX_EDGE before warping. The
stem insert is not split, so its legs keep their original vertices.
"""
import argparse
import math
from pathlib import Path

import manifold3d as mf
import numpy as np
import pymeshfix
import trimesh

# Measured from the KLP Lame STLs (all variants share these, in mm).
STEM_HALF_X = 3.7  # stem legs reach |x| = 3.43, their root fillets 3.68
STEM_HALF_Y = 1.75  # stem legs reach |y| = 1.53, their root fillets 1.73
WALL_INNER_X = 7.4  # skirt inner face is at |x| = 7.47 to 7.84
WALL_INNER_Y = 6.9  # skirt inner face is at |y| = 6.97 to 7.34
MAX_EDGE = 0.25  # longest shell edge before warping


def ease(t):
    """Smooth 0..1 ramp with zero slope at both ends."""
    t = np.clip(t, 0.0, 1.0)
    return t - np.sin(2 * math.pi * t) / (2 * math.pi)


def outline_profile(vertices, axis, grid):
    """Largest |coordinate| on `axis` for each |other coordinate| in `grid`."""
    other = 1 - axis
    u = np.abs(vertices[:, other])
    w = np.abs(vertices[:, axis])
    step = grid[1] - grid[0]
    prof = np.zeros_like(grid)
    for i, g in enumerate(grid):
        band = w[np.abs(u - g) <= step]
        prof[i] = band.max() if len(band) else 0.0
    return prof


def corner_falloff(vertices, axis, target_half, shift, grid):
    """Fraction of the full shift needed at each |other coordinate| to fit `target_half`.

    It is 1 along the flat sides and drops to 0 at the corners, which are already
    inside the target outline. Smoothed, never below what the outline needs.
    """
    if shift <= 0:
        return np.zeros_like(grid)
    need = np.clip((outline_profile(vertices, axis, grid) - target_half) / shift, 0, 1)
    need = np.maximum.accumulate(need[::-1])[::-1]  # non-increasing toward the corner
    kernel = np.exp(-0.5 * (np.arange(-12, 13) * (grid[1] - grid[0]) / 0.25) ** 2)
    smooth = np.convolve(np.pad(need + 0.03, 12, mode="edge"), kernel / kernel.sum(), mode="valid")
    return np.clip(np.maximum(smooth, need), 0, 1)


def resize(mesh, width, depth):
    # Variants differ by up to 0.01 mm (Normal is 17.49 wide, Tilted 17.51), so measure.
    half_x, half_y = np.abs(mesh.vertices[:, :2]).max(axis=0)
    if width / 2 > half_x + 0.05 or depth / 2 > half_y + 0.05:
        raise ValueError("this tool only makes keycaps smaller")
    # A side already within the target (Normal is 16.49 deep for 16.5) stays as it is.
    shift_x = max(half_x - width / 2, 0.0)
    shift_y = max(half_y - depth / 2, 0.0)

    v = mesh.vertices
    grid = np.arange(0, 9.0, 0.05)
    fall_x = corner_falloff(v, 0, width / 2, shift_x, grid)  # indexed by |y|
    fall_y = corner_falloff(v, 1, depth / 2, shift_y, grid)  # indexed by |x|

    ax, ay = np.abs(v[:, 0]), np.abs(v[:, 1])
    dx = shift_x * ease((ax - STEM_HALF_X) / (WALL_INNER_X - STEM_HALF_X)) * np.interp(ay, grid, fall_x)
    dy = shift_y * ease((ay - STEM_HALF_Y) / (WALL_INNER_Y - STEM_HALF_Y)) * np.interp(ax, grid, fall_y)

    out = mesh.copy()
    out.vertices = np.column_stack([np.sign(v[:, 0]) * (ax - dx), np.sign(v[:, 1]) * (ay - dy), v[:, 2]])
    return out


def open_edges(faces):
    edges = np.sort(np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]]), axis=1)
    uniq, count = np.unique(edges, axis=0, return_counts=True)
    return uniq[count == 1]


def zip_crack(body, weld=1e-4, on_line=1e-3):
    """Close a zero-width crack: weld its near-duplicate vertices, then split each open edge
    at the open vertices of the other side that lie on it (T-junctions).

    KLP_Lame_Saddle_Tilted has such a crack across the front of its top surface: its two
    sides follow the same line, but some of their vertices differ by a few micrometres and
    others sit part way along the opposite edge. Returns None if the crack does not close.
    """
    v, f = body.vertices.copy(), body.faces.copy()
    # Weld open vertices closer than `weld` to each other.
    ends = np.unique(open_edges(f))
    target = np.arange(len(v))
    for i in ends:
        for j in ends:
            if j > i and target[j] == j and np.linalg.norm(v[i] - v[j]) < weld:
                target[j] = target[i]
    f = target[f]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
    for _ in range(50):
        edges = open_edges(f)
        if len(edges) == 0:
            mesh = trimesh.Trimesh(v, f, process=False)
            mesh.remove_unreferenced_vertices()
            return mesh if mesh.is_watertight else None
        ends = np.unique(edges)
        changed = False
        for a, b in edges:
            d = v[b] - v[a]
            t = (v[ends] - v[a]) @ d / (d @ d)
            off = np.linalg.norm(v[a] + np.outer(t, d) - v[ends], axis=1)
            inside = (t > 1e-6) & (t < 1 - 1e-6) & (off < on_line)
            if not inside.any():
                continue
            points = ends[inside][np.argsort(t[inside])]
            # The face that holds edge a-b, in its own winding order
            k = np.flatnonzero(((f == a) | (f == b)).sum(axis=1) == 2)[0]
            tri = list(f[k])
            while not (tri[0] in (a, b) and tri[1] in (a, b)):
                tri = tri[1:] + tri[:1]
            first, second, apex = tri
            chain = [first] + list(points if first == a else points[::-1]) + [second]
            fan = np.array([[chain[i], chain[i + 1], apex] for i in range(len(chain) - 1)])
            f = np.vstack([np.delete(f, k, axis=0), fan])
            changed = True
            break
        if not changed:
            return None
    return None


def close_cracks(mesh):
    """Repair bodies that are not closed solids (KLP_Lame_Saddle_Tilted ships with a crack).

    A crack is zipped shut along its own line when possible, which leaves the surface as
    it was. MeshFix is the fallback; it fills the crack with thin triangles whose heights
    wander by about 0.01 mm, which 3D viewers show as a zigzag smudge.
    """
    bodies = mesh.split(only_watertight=False)
    fixed = []
    for body in bodies:
        if not body.is_watertight:
            zipped = zip_crack(body)
            if zipped is not None:
                body = zipped
            else:
                v, f = pymeshfix.clean_from_arrays(np.ascontiguousarray(body.vertices, dtype=np.float64),
                                                   np.ascontiguousarray(body.faces, dtype=np.int32))
                body = trimesh.Trimesh(v, f)
        fixed.append(body)
    return trimesh.util.concatenate(fixed)


def to_manifold(mesh):
    """Convert to manifold3d, failing loudly: an invalid mesh would otherwise turn empty."""
    man = mf.Manifold(mf.Mesh(vert_properties=np.asarray(mesh.vertices, dtype=np.float32),
                              tri_verts=np.asarray(mesh.faces, dtype=np.uint32)))
    if man.status() != mf.Error.NoError or man.is_empty():
        raise ValueError(f"mesh is not a closed solid: {man.status()}")
    return man


def from_manifold(man):
    out = man.to_mesh()
    # process=False: tolerance merging would collapse tiny edges and break the solid.
    return trimesh.Trimesh(np.asarray(out.vert_properties)[:, :3], np.asarray(out.tri_verts), process=False)


def refine_shell(mesh):
    """Split the largest solid (the cap shell) into edges no longer than MAX_EDGE."""
    bodies = sorted(mesh.split(only_watertight=False), key=lambda b: b.volume)
    shell = from_manifold(to_manifold(bodies[-1]).refine_to_length(MAX_EDGE))
    return trimesh.util.concatenate(bodies[:-1] + [shell])


def merge_bodies(mesh):
    """Fuse all solids of a mesh into one with an exact boolean union."""
    parts = [to_manifold(b) for b in mesh.split(only_watertight=False)]
    return from_manifold(mf.Manifold.batch_boolean(parts, mf.OpType.Add))


def write_stl(mesh, path):
    """Write an STL that stays watertight after float32 rounding.

    Rounding to float32 can merge two vertices of a tiny triangle; such collapsed
    triangles are dropped. Returns the mesh as written.
    """
    v32 = np.asarray(mesh.vertices, dtype=np.float32)
    uniq, inverse = np.unique(v32, axis=0, return_inverse=True)
    faces = inverse.reshape(-1)[mesh.faces]
    keep = (faces[:, 0] != faces[:, 1]) & (faces[:, 1] != faces[:, 2]) & (faces[:, 0] != faces[:, 2])
    clean = trimesh.Trimesh(uniq.astype(np.float64), faces[keep], process=False)
    clean.export(path)
    return clean


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("inputs", nargs="+", type=Path, help="KLP Lame STL files")
    parser.add_argument("--width", type=float, default=16.5, help="target X size in mm (original 17.5)")
    parser.add_argument("--depth", type=float, default=16.5, help="target Y size in mm (original 16.5)")
    parser.add_argument("--out", type=Path, required=True, help="output directory")
    args = parser.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    for path in args.inputs:
        mesh = trimesh.load_mesh(path)
        if not mesh.is_watertight:
            mesh = close_cracks(mesh)
        resized = merge_bodies(resize(refine_shell(mesh), args.width, args.depth))
        name = f"{path.stem}_{args.width:g}x{args.depth:g}.stl"
        written = write_stl(resized, args.out / name)
        size = written.bounds[1] - written.bounds[0]
        bodies = len(written.split(only_watertight=False))
        print(f"{name}: {size[0]:.2f} x {size[1]:.2f} x {size[2]:.2f} mm, "
              f"solids={bodies}, watertight={written.is_watertight}")


if __name__ == "__main__":
    main()
