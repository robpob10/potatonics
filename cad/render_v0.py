"""Check and draw the V0 print kit. Run after v0_kit.py.

Writes ../print-kit/kit.png (every part, print orientation) and
../renders/plant_scale.png (the plant scale assembled on the lid, cut in half).
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import v0_kit as vk  # noqa: E402
from build123d import Pos, export_stl  # noqa: E402

LIGHT = np.array([0.4, -0.5, 0.8]) / np.linalg.norm([0.4, -0.5, 0.8])


def draw(ax, m, rgb, alpha=1.0):
    shade = np.clip(m.face_normals @ LIGHT, 0, 1) * 0.6 + 0.35
    cols = np.c_[np.outer(shade, rgb), np.full(len(shade), alpha)]
    ax.add_collection3d(Poly3DCollection(m.triangles, facecolors=np.clip(cols, 0, 1), edgecolor="none"))


def to_mesh(shape, tmp):
    export_stl(shape, str(tmp), tolerance=0.05, angular_tolerance=0.15)
    return trimesh.load_mesh(tmp)


ok = True
names = list(vk.KIT)
fig = plt.figure(figsize=(16, 8.4), dpi=110)
for i, name in enumerate(names):
    m = trimesh.load_mesh(ROOT / "print-kit" / f"{name}.stl")
    bodies = len(m.split(only_watertight=False))
    fits = all(e <= 220 for e in m.extents)
    print(f"{name:14s} watertight={m.is_watertight} bodies={bodies} extents={np.round(m.extents, 1)} fits220={fits}")
    ok &= m.is_watertight and bodies == 1 and fits
    ax = fig.add_subplot(2, 4, i + 1, projection="3d")
    draw(ax, m, (0.30, 0.50, 0.36))
    c = m.bounds.mean(axis=0); r = m.extents.max() / 2
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.view_init(elev=30, azim=-55); ax.set_box_aspect((1, 1, 1)); ax.set_axis_off()
    ax.set_title(name.replace("_", " "), fontsize=12)
fig.suptitle("Potatonics V0 print kit (print orientation)", fontsize=15)
fig.tight_layout()
fig.savefig(ROOT / "print-kit" / "kit.png")

# ---- the plant scale on the lid, cut through the middle
base, cup = vk.weigh_base(), vk.weigh_cup()
clash = (base & cup).volume if hasattr(base & cup, "volume") else 0.0
gap = base.distance_to(cup)
print(f"cup/base overlap {clash:.3f} mm3, smallest gap {gap:.2f} mm")
ok &= clash < 1e-6 and gap >= 1.4

tmp = Path("/tmp/_v0_tmp.stl")
cell = Pos(vk.LC_X0 + vk.LC_L / 2, 0, vk.LC_Z0) * vk.Box(vk.LC_L, vk.LC_W, vk.LC_W, align=(vk.Align.CENTER, vk.Align.CENTER, vk.Align.MIN))
lid = vk.box(260, 130, 3, cx=40, z0=-3) - vk.cyl(25.5, 5, z=-4)
collar = vk.ring(vk.CUP_ID, 12, 25, z=vk.CUP_Z0 + 2 + (vk.CUP_ID - vk.SEAT_ID) / 2 - 2)
stem = vk.cyl(5, 120, z=-40)
parts = [(lid, (0.12, 0.12, 0.13)), (base, (0.30, 0.50, 0.36)), (cup, (0.85, 0.55, 0.25)),
         (cell, (0.75, 0.76, 0.80)), (collar, (0.10, 0.10, 0.10)), (stem, (0.35, 0.60, 0.25))]
fig, ax = plt.subplots(figsize=(13, 6.2), dpi=120)
for shp, rgb in parts:
    m = to_mesh(shp, tmp)
    sec = m.section(plane_origin=[0, 0.01, 0], plane_normal=[0, 1, 0])
    if sec is None:
        continue
    for loop in sec.discrete:
        ax.fill(loop[:, 0], loop[:, 2], color=rgb, ec="k", lw=0.4)
ax.set_aspect("equal"); ax.set_xlim(-60, 135); ax.set_ylim(-48, 70)
ax.set_xlabel("mm from the centre of the plant hole"); ax.set_ylabel("mm above the lid")
ax.grid(alpha=0.25)
ax.set_title("Plant scale, section through the middle. Black: lid and neoprene collar. Green: weigh_base.\n"
             "Orange: weigh_cup (hangs only from the load cell). Grey: load cell. Light has to snake under "
             "the skirt, over the wall and under the cup.", fontsize=10)
fig.tight_layout()
fig.savefig(ROOT / "renders" / "plant_scale.png")
print("ALL OK" if ok else "PROBLEMS")
