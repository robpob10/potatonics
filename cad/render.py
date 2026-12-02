"""Render every STL to a contact sheet and check meshes. Usage: python render.py"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

ROOT = Path(__file__).resolve().parent.parent
stls = sorted((ROOT / "stl").glob("*.stl"))
import json
order = [r[0] for r in json.load(open(ROOT / "renders" / "cube_parts.json"))["rows"]]
stls = sorted(stls, key=lambda p: order.index(p.stem) if p.stem in order else 99)

ok = True
cols = 6
rows = (len(stls) + cols - 1) // cols
fig = plt.figure(figsize=(cols * 4, rows * 3.6), dpi=110)
light = np.array([0.4, -0.5, 0.8]); light /= np.linalg.norm(light)
for i, path in enumerate(stls):
    m = trimesh.load_mesh(path)
    ext = m.extents
    fits = all(e <= 250.0 for e in ext)
    bodies = len(m.split(only_watertight=False))
    print(f"{path.stem:18s} watertight={m.is_watertight!s:5s} bodies={bodies} extents={np.round(ext,1)} fits180={fits}")
    ok &= m.is_watertight and fits and bodies == 1
    ax = fig.add_subplot(rows, cols, i + 1, projection="3d")
    tris = m.triangles
    shade = np.clip(m.face_normals @ light, 0, 1) * 0.65 + 0.3
    colors = np.c_[0.25 * shade, 0.45 * shade, 0.30 * shade + 0.05, np.ones_like(shade)]
    pc = Poly3DCollection(tris, facecolors=colors, edgecolor="none")
    ax.add_collection3d(pc)
    c = m.bounds.mean(axis=0); r = ext.max() / 2
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.view_init(elev=32, azim=-55)
    ax.set_box_aspect((1, 1, 1))
    ax.set_axis_off()
    ax.set_title(f"{path.stem}\n{ext[0]:.0f}×{ext[1]:.0f}×{ext[2]:.0f} mm", fontsize=8)
plt.tight_layout()
out = ROOT / "renders" / "all_parts.png"
out.parent.mkdir(exist_ok=True)
plt.savefig(out, facecolor="white")
print("wrote", out, "ALL OK" if ok else "PROBLEMS")
sys.exit(0 if ok else 1)
