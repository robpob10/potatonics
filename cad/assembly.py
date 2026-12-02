"""
Full Potatonics assembly for visualisation -> ../renders/assembly.glb

Real printed parts come from potatonics.py (use orientation); bought parts
(tote, pump, light, tent, plant) are simple stand-ins at their real sizes.
Units mm, origin = floor centre under the tote, Z up, X along the tote.
"""
import math
import tempfile
from pathlib import Path

import numpy as np
import trimesh
from build123d import Pos, Rot, Rectangle, extrude, export_stl

import potatonics as pp

OUT = Path(__file__).resolve().parent.parent / "renders"

# ----------------------------------------------------------------- sizes
TOTE_TOP = (600, 400)      # outside, at the rim
TOTE_H = 360
TOTE_WALL = 3
TAPER_DEG = 6.0            # walls lean out ~4 cm over the height
BOARD = (550, 380, 18)     # plywood on the load-cell feet
FEET_H = 22                # load-cell foot + cell + cap
BASE = FEET_H + BOARD[2]   # tote floor height
WATER_DEPTH = 120
LID_T = 4
PLANT_PORT = (0, 0)
SENSOR_PORT = (-180, 0)
HATCH_X, HATCH_ZC = 130, 210   # hatch centre: x along tote, height above tote floor
CANOPY_TOP = 600               # plant height above the lid (mature early variety)
LIGHT = (300, 267, 59)
LIGHT_GAP = 300                # light underside above canopy top
TENT = (700, 700, 1600)

scene = trimesh.Scene()


def add(name, mesh, rgba):
    mesh = mesh.copy()
    mesh.visual = trimesh.visual.ColorVisuals(mesh, face_colors=np.tile(np.array(rgba, dtype=np.uint8), (len(mesh.faces), 1)))
    scene.add_geometry(mesh, node_name=name, geom_name=name)


def b3d(part):
    with tempfile.NamedTemporaryFile(suffix=".stl", delete=False) as f:
        export_stl(part, f.name, tolerance=0.1, angular_tolerance=0.3)
        return trimesh.load_mesh(f.name)


def T(x=0, y=0, z=0):
    return trimesh.transformations.translation_matrix((x, y, z))


def R(axis, deg):
    return trimesh.transformations.rotation_matrix(math.radians(deg), axis)


def cyl(r, p0, p1, sections=24):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    return trimesh.creation.cylinder(radius=r, segment=[p0, p1], sections=sections)


def ellipsoid(c, r):
    m = trimesh.creation.icosphere(subdivisions=2)
    m.apply_scale(r)
    m.apply_translation(c)
    return m


# ----------------------------------------------------------------- base
feet = trimesh.util.concatenate([
    trimesh.creation.box((43, 43, FEET_H), transform=T(sx * 230, sy * 150, FEET_H / 2))
    for sx in (-1, 1) for sy in (-1, 1)])
add("Load-cell feet", feet, (120, 120, 115, 255))
add("Plywood board", trimesh.creation.box(BOARD, transform=T(0, 0, FEET_H + BOARD[2] / 2)), (196, 160, 112, 255))

# ----------------------------------------------------------------- tote
t = math.tan(math.radians(TAPER_DEG)) * TOTE_H
bx, by = TOTE_TOP[0] - 2 * t, TOTE_TOP[1] - 2 * t
outer = extrude(Rectangle(bx, by), amount=TOTE_H, taper=-TAPER_DEG)
inner = Pos(0, 0, TOTE_WALL) * extrude(Rectangle(bx - 2 * TOTE_WALL, by - 2 * TOTE_WALL), amount=TOTE_H, taper=-TAPER_DEG)
tote = b3d(outer - inner)
tote.apply_transform(T(0, 0, BASE))
add("Tote (black, opaque)", tote, (40, 42, 44, 255))

lid = trimesh.creation.box((TOTE_TOP[0] + 10, TOTE_TOP[1] + 10, LID_T))
for px, py in (PLANT_PORT, SENSOR_PORT):
    hole = cyl(55, (px, py, -5), (px, py, 5), 48)
    lid = lid.difference(hole) if lid.is_volume and hole.is_volume else lid
lid.apply_transform(T(0, 0, BASE + TOTE_H + LID_T / 2))
add("Tote lid", lid, (40, 42, 44, 255))
LID_TOP = BASE + TOTE_H + LID_T

water_w = (bx + 2 * math.tan(math.radians(TAPER_DEG)) * WATER_DEPTH / 2 - 10,
           by + 2 * math.tan(math.radians(TAPER_DEG)) * WATER_DEPTH / 2 - 10)
add("Nutrient solution (~20 L)", trimesh.creation.box((water_w[0], water_w[1], WATER_DEPTH - TOTE_WALL),
                                                     transform=T(0, 0, BASE + TOTE_WALL + (WATER_DEPTH - TOTE_WALL) / 2)),
    (60, 140, 210, 255))

# ----------------------------------------------------------------- printed parts (real CAD)
PRINT = (40, 40, 40, 255)
PRINT_HI = (30, 120, 90, 255)


def placed(fn, *mats):
    m = b3d(fn())
    for M in mats:
        m.apply_transform(M)
    return m


for (px, py), fn, name in ((PLANT_PORT, pp.lid_flange, "Lid flange (printed)"),
                           (SENSOR_PORT, pp.sensor_flange, "Sensor flange (printed)")):
    add(name, placed(fn, R((1, 0, 0), 180), T(px, py, LID_TOP + pp.FLANGE_T)), PRINT_HI)
    add(name.replace("flange", "backing ring"), placed(pp.backing_ring, T(px, py, LID_TOP - LID_T - pp.FLANGE_T - 1 - 0.5)), PRINT_HI)
add("Stem collar (printed)", placed(pp.stem_collar, R((1, 0, 0), 180), T(*PLANT_PORT, LID_TOP + pp.FLANGE_T)), PRINT_HI)

# hatch on the -Y long wall
wall_y = -(by / 2 + math.tan(math.radians(TAPER_DEG)) * HATCH_ZC)
hz = BASE + HATCH_ZC
add("Hatch frame (printed)", placed(pp.hatch_frame, R((1, 0, 0), 90), T(HATCH_X, wall_y - 1, hz)), PRINT_HI)
add("Hatch door + root camera (printed)", placed(pp.hatch_door, R((1, 0, 0), -90), T(HATCH_X, wall_y - 1 - pp.HATCH_T - pp.RIDGE_H - pp.HATCH_T, hz)), PRINT_HI)

# spray manifold on its stand, stand rotated so the hose path is clear
add("Manifold stand (printed)", placed(pp.spider_stand, R((0, 0, 1), 60), T(0, 0, BASE + TOTE_WALL)), PRINT_HI)
hub_z = BASE + TOTE_WALL + pp.STAND_H - 3
add("Spray manifold (printed)", placed(pp.spray_spider, R((0, 0, 1), 45), T(0, 0, hub_z)), PRINT_HI)
spr = []
for i in range(4):
    a = math.radians(45 + 90 * i)
    x, y = pp.ARM_R * math.cos(a), pp.ARM_R * math.sin(a)
    spr.append(cyl(4, (x, y, hub_z + 30), (x, y, hub_z + 48)))
    spr.append(trimesh.creation.cone(9, 6, transform=T(x, y, hub_z + 48)))
add("Mist sprayers (x4)", trimesh.util.concatenate(spr), (220, 220, 220, 255))

# pump, hose, flow sensor
pump_x = 170
add("12 V pump", trimesh.creation.box((70, 50, 60), transform=T(pump_x, 0, BASE + TOTE_WALL + 30)), (25, 25, 25, 255))
hose_z = BASE + 95
barb_bottom = hub_z - 25
hose = trimesh.util.concatenate([
    cyl(8.5, (pump_x, 0, BASE + 63), (pump_x, 0, hose_z)),
    cyl(8.5, (pump_x, 0, hose_z), (0, 0, hose_z)),
    cyl(8.5, (0, 0, hose_z), (0, 0, barb_bottom + 5))])
add("Hose", hose, (200, 200, 190, 255))
add("Flow sensor", cyl(16, (95, 0, hose_z), (55, 0, hose_z)), (20, 20, 20, 255))

# probes and float switch through the sensor flange
sx, sy = SENSOR_PORT
probes = [cyl(6, (sx - 22, sy - 14, BASE + 60), (sx - 22, sy - 14, LID_TOP + 60)),
          cyl(6, (sx + 22, sy - 14, BASE + 60), (sx + 22, sy - 14, LID_TOP + 60)),
          cyl(3, (sx, sy + 30, BASE + 40), (sx, sy + 30, LID_TOP + 30)),
          cyl(3, (sx - 28, sy + 22, BASE + 250), (sx - 28, sy + 22, LID_TOP + 30)),
          cyl(1.5, (sx + 28, sy + 22, BASE + 75), (sx + 28, sy + 22, LID_TOP + 20)),
          ellipsoid((sx + 28, sy + 22, BASE + 70), (14, 9, 9))]
add("pH, EC, temperature probes, float switch", trimesh.util.concatenate(probes), (90, 90, 160, 255))

# ----------------------------------------------------------------- plant
stem_bottom = LID_TOP - 80
add("Stem", cyl(7, (0, 0, stem_bottom), (0, 0, LID_TOP + CANOPY_TOP - 40)), (70, 110, 40, 255))
def leaflet(c, length, width, yaw, pitch):
    m = trimesh.creation.icosphere(subdivisions=2)
    m.apply_scale((length / 2, width / 2, 3))
    m.apply_transform(R((0, 1, 0), pitch))
    m.apply_transform(R((0, 0, 1), math.degrees(yaw)))
    m.apply_translation(c)
    return m


branches, leaves = [], []
for k in range(11):
    frac = k / 10
    z0 = LID_TOP + 90 + (CANOPY_TOP - 190) * frac
    yaw = k * 2.4
    L = 230 - 110 * frac                    # lower branches longer
    rise = 0.55 + 0.35 * frac
    p0 = np.array((0, 0, z0))
    d = np.array((math.cos(yaw), math.sin(yaw), rise))
    d /= np.linalg.norm(d)
    p1 = p0 + d * L
    branches.append(cyl(3, p0, p1, 8))
    # compound leaf: a terminal leaflet plus pairs along the branch
    leaves.append(leaflet(p1 + d * 30, 75, 42, yaw, -15))
    side = np.array((-math.sin(yaw), math.cos(yaw), 0))
    for j, t in enumerate((0.45, 0.7, 0.9)):
        q = p0 + d * L * t
        size = 50 + 15 * j
        for sgn in (-1, 1):
            leaves.append(leaflet(q + side * sgn * (size * 0.55) + np.array((0, 0, -6)), size, size * 0.55,
                                  yaw + sgn * 1.2, 10))
add("Branches", trimesh.util.concatenate(branches), (80, 120, 45, 255))
add("Leaves", trimesh.util.concatenate(leaves), (110, 160, 60, 255))

roots, stolons, tubers = [], [], []
for k in range(14):
    a = k * 2.2
    r0 = 10 + 8 * (k % 3)
    x0, y0, z0 = r0 * math.cos(a), r0 * math.sin(a), stem_bottom
    x1, y1 = (40 + 30 * (k % 4)) * math.cos(a), (40 + 30 * (k % 4)) * math.sin(a)
    roots.append(cyl(1.6, (x0, y0, z0), (x1, y1, z0 - 120 - 15 * (k % 5)), 8))
add("Roots", trimesh.util.concatenate(roots), (235, 230, 215, 255))
for k, (z, a, L, size) in enumerate([(LID_TOP - 20, 0.3, 150, 34), (LID_TOP - 35, 2.0, 170, 28), (LID_TOP - 50, 3.6, 130, 38),
                                      (LID_TOP - 30, 5.0, 160, 22), (LID_TOP - 60, 1.1, 110, 16)]):
    xe, ye = L * math.cos(a), L * math.sin(a)
    stolons.append(cyl(3, (0, 0, z), (xe, ye, z - 25), 8))
    tubers.append(ellipsoid((xe, ye, z - 25), (size, size * 0.8, size * 0.75)))
add("Stolons", trimesh.util.concatenate(stolons), (230, 225, 205, 255))
add("Tubers", trimesh.util.concatenate(tubers), (205, 160, 90, 255))

# ----------------------------------------------------------------- light, tent, electronics, camera
light_z = LID_TOP + CANOPY_TOP + LIGHT_GAP
add("Grow light (SF1000, 100 W)", trimesh.creation.box(LIGHT, transform=T(0, 0, light_z + LIGHT[2] / 2)), (30, 30, 32, 255))
add("LED face", trimesh.creation.box((LIGHT[0] - 20, LIGHT[1] - 20, 2), transform=T(0, 0, light_z - 1)), (250, 245, 230, 255))
ropes = [cyl(1.5, (sx2 * 120, sy2 * 100, light_z + LIGHT[2]), (sx2 * 120, sy2 * 100, TENT[2] - 10), 6)
         for sx2 in (-1, 1) for sy2 in (-1, 1)]
add("Hanging ropes", trimesh.util.concatenate(ropes), (150, 150, 150, 255))

tx, ty, tz = TENT[0] / 2, TENT[1] / 2, TENT[2]
poles = []
for cx in (-tx, tx):
    for cy in (-ty, ty):
        poles.append(cyl(8, (cx, cy, 0), (cx, cy, tz), 12))
for z in (8, tz):
    for (a, b) in [((-tx, -ty), (tx, -ty)), ((tx, -ty), (tx, ty)), ((tx, ty), (-tx, ty)), ((-tx, ty), (-tx, -ty))]:
        poles.append(cyl(8, (*a, z), (*b, z), 12))
add("Tent frame 70 x 70 x 160 cm (optional)", trimesh.util.concatenate(poles), (170, 170, 175, 255))

add("Electronics box (printed)", placed(pp.enclosure_box, R((1, 0, 0), -90), R((0, 0, 1), 90), T(-tx + 56, ty - 80, 900)), PRINT_HI)
add("Canopy camera (printed mount)", placed(pp.canopy_cam_mount, R((0, 0, 1), 315), T(tx, ty, LID_TOP + 520)), PRINT_HI)

OUT.mkdir(exist_ok=True)
scene.export(OUT / "assembly.glb")
b = scene.bounds
print("bounds (mm):", np.round(b, 0).tolist())
print("lid top", LID_TOP, "canopy top", LID_TOP + CANOPY_TOP, "light underside", light_z, "light top", light_z + LIGHT[2])
print("tote base", round(bx), round(by), "hatch wall y", round(wall_y), "hub z", hub_z, "sprayer tips", hub_z + 54)
print("nodes:", len(scene.graph.nodes_geometry), "size KB", (OUT / "assembly.glb").stat().st_size // 1024)
