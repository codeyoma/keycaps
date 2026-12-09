"""Convert a KiCad VRML switch model into one STL per material, in millimetres."""
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import trimesh

INCH_TENTH = 2.54  # KiCad VRML units are 0.1 inch

text = Path(sys.argv[1]).read_text()
out_dir = Path(sys.argv[2])
out_dir.mkdir(parents=True, exist_ok=True)

parts = defaultdict(list)
for block in re.split(r"\nShape\s*\{", text)[1:]:
    mat = re.search(r"material\s+(?:DEF|USE)\s+(\S+)", block) or re.search(
        r"material\s+Material\s*\{\s*diffuseColor\s+([\d.]+ [\d.]+ [\d.]+)", block)
    pts = re.search(r"point\s*\[([^\]]*)\]", block)
    idx = re.search(r"coordIndex\s*\[([^\]]*)\]", block)
    if not (mat and pts and idx):
        continue
    v = np.array(pts.group(1).replace(",", " ").split(), dtype=float).reshape(-1, 3) * INCH_TENTH
    flat = np.array(idx.group(1).replace(",", " ").split(), dtype=int)
    faces, cur = [], []
    for i in flat:
        if i == -1:
            for k in range(1, len(cur) - 1):
                faces.append((cur[0], cur[k], cur[k + 1]))
            cur = []
        else:
            cur.append(i)
    parts[mat.group(1).replace(" ", "_")].append(trimesh.Trimesh(v, np.array(faces), process=True))

for name, meshes in parts.items():
    m = trimesh.util.concatenate(meshes)
    lo, hi = m.bounds
    print(f"{name:20s} shapes={len(meshes):3d} x {lo[0]:7.2f}..{hi[0]:6.2f} y {lo[1]:7.2f}..{hi[1]:6.2f} z {lo[2]:6.2f}..{hi[2]:6.2f}")
    m.export(out_dir / f"{name}.stl")
