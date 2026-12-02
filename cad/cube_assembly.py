"""Full Potatonics CUBE assembly -> ../renders/cube_assembly.glb (mm, Z up, origin floor centre)."""
import math
import tempfile
from pathlib import Path

import numpy as np
import trimesh
from build123d import export_stl

import cube as cb
import potatonics as pp

OUT = Path(__file__).resolve().parent.parent / "renders"
scene = trimesh.Scene()
BLACK, WHITE, PINK = (44, 46, 48, 255), (44, 46, 48, 255), (255, 90, 200, 255)
HW = cb.W / 2
Z_RES, Z_ROOT, Z_GROW = cb.FOOT_H, cb.FOOT_H + cb.H_RES, cb.FOOT_H + cb.H_RES + cb.H_ROOT
DECK_TOP = Z_GROW
TOP = Z_GROW + 3 * cb.H_GROW


def add(name, mesh, rgba):
    mesh = mesh.copy()
    mesh.visual = trimesh.visual.ColorVisuals(mesh, face_colors=np.tile(np.array(rgba, np.uint8), (len(mesh.faces), 1)))
    scene.add_geometry(mesh, node_name=name, geom_name=name)


_cache = {}


def mesh_of(key, fn):
    if key not in _cache:
        with tempfile.NamedTemporaryFile(suffix=".stl", delete=False) as f:
            export_stl(fn(), f.name, tolerance=0.1, angular_tolerance=0.3)
            _cache[key] = trimesh.load_mesh(f.name)
    return _cache[key].copy()


T = lambda x=0, y=0, z=0: trimesh.transformations.translation_matrix((x, y, z))
R = lambda axis, deg: trimesh.transformations.rotation_matrix(math.radians(deg), axis)


def placed(key, fn, *mats):
    m = mesh_of(key, fn)
    for M in mats:
        m.apply_transform(M)
    return m


def cyl(r, p0, p1, n=16):
    return trimesh.creation.cylinder(radius=r, segment=[np.array(p0, float), np.array(p1, float)], sections=n)


def ell(c, r):
    m = trimesh.creation.icosphere(subdivisions=2)
    m.apply_scale(r)
    m.apply_translation(c)
    return m


def group(items):
    return trimesh.util.concatenate(items)


# ---------------------------------------------------------------- posts and feet
corner_rot = {(-1, -1): 0, (1, -1): 90, (1, 1): 180, (-1, 1): 270}
posts_b, posts_w, feet = [], [], []
for (sx, sy), rz in corner_rot.items():
    place = lambda m, z: (m.apply_transform(T(0, 0, z)), m.apply_transform(R((0, 0, 1), rz)) if False else None, m)
    M = lambda z: [T(-HW, -HW, z)]
    def put(key, fn, z):
        m = mesh_of(key, fn)
        m.apply_transform(T(-HW, -HW, z))
        m.apply_transform(R((0, 0, 1), rz))
        return m
    feet.append(put("foot", cb.post_foot, 0))
    posts_b.append(put("pres", lambda: cb.post_segment(cb.H_RES), Z_RES))
    posts_b.append(put("proot", lambda: cb.post_segment(cb.H_ROOT), Z_ROOT))
    for k in range(3):
        posts_w.append(put("pgrow", lambda: cb.post_segment(cb.H_GROW, magnets=True), Z_GROW + k * cb.H_GROW))
add("Post feet", group(feet), BLACK)
add("Corner posts (black)", group(posts_b), BLACK)
add("Corner posts (white)", group(posts_w), WHITE)
add("M8 rods", group([cyl(4, (sx * (HW - cb.ROD_POS), sy * (HW - cb.ROD_POS), 0), (sx * (HW - cb.ROD_POS), sy * (HW - cb.ROD_POS), TOP + 12), 10)
                      for sx in (-1, 1) for sy in (-1, 1)]), (150, 150, 150, 255))


# ---------------------------------------------------------------- walls
def wall_pair(keyL, fnL, keyR, fnR, z, side_rot):
    """Place an L/R pair on the back wall (y=+HW), then rotate to the side."""
    out = []
    for key, fn, x0 in ((keyL, fnL, -cb.PANEL_LEN / 2), (keyR, fnR, -cb.PANEL_LEN / 2 + cb.PANEL_W - cb.LAP)):
        if fn is None:
            continue
        m = mesh_of(key, fn)
        m.apply_transform(R((1, 0, 0), 90))                    # x along wall, y->z up, z(thickness)->-y
        m.apply_transform(T(x0, HW - cb.OFF, z))
        m.apply_transform(R((0, 0, 1), side_rot))
        out.append(m)
    return out


BACK, LEFT, FRONT, RIGHT = 0, 90, 180, 270
blk, wht = [], []
for side in (BACK, LEFT, FRONT, RIGHT):
    blk += wall_pair("resL", lambda: cb.panel(cb.H_RES, "L"), "resR", lambda: cb.panel(cb.H_RES, "R"), Z_RES, side)
    rfn = (("hatchR", cb.panel_hatch) if side == FRONT else ("rootR", lambda: cb.panel(cb.H_ROOT, "R", ledge=True)))
    blk += wall_pair("rootL", lambda: cb.panel(cb.H_ROOT, "L", ledge=True), rfn[0], rfn[1], Z_ROOT, side)
    if side != FRONT:
        for k in range(2):
            wht += wall_pair("growL", lambda: cb.panel(cb.H_GROW, "L"), "growR", lambda: cb.panel(cb.H_GROW, "R"), Z_GROW + k * cb.H_GROW, side)
        lfn = ("fanL", cb.panel_fan) if side == BACK else ("topL", lambda: cb.panel(cb.H_GROW, "L", ledge=True))
        wht += wall_pair(lfn[0], lfn[1], "topR", lambda: cb.panel(cb.H_GROW, "R", ledge=True), Z_GROW + 2 * cb.H_GROW, side)
add("Wall panels (black)", group(blk), BLACK)
add("Wall panels (white)", group(wht), WHITE)

doors = []
for k in range(3):
    for key, fn, x0 in ((f"dL{k}", (lambda: cb.door("L", vents=True)) if k == 0 else (lambda: cb.door("L")), -242.0),
                        (f"dR{k}", (lambda: cb.door("R", vents=True)) if k == 0 else (lambda: cb.door("R")), -6.0)):
        m = mesh_of(key, fn)
        m.apply_transform(R((1, 0, 0), 90))
        m.apply_transform(T(x0, HW + cb.PT, Z_GROW + k * cb.H_GROW))
        m.apply_transform(R((0, 0, 1), FRONT))
        doors.append(m)
add("Doors (magnetic)", group(doors), WHITE)

# ---------------------------------------------------------------- deck, roof, floor
deck, roof, floor_ = [], [], []
sensor_xy = None
for k in range(4):
    sens = (k == 2)
    m = mesh_of("deckS" if sens else "deck", (lambda: cb.deck_tile(sensor=True)) if sens else cb.deck_tile)
    m.apply_transform(R((1, 0, 0), 180))
    m.apply_transform(T(0, 0, DECK_TOP))
    m.apply_transform(R((0, 0, 1), 90 * k))
    deck.append(m)
    if sens:
        p = np.array([cb.SENSOR_C[0], cb.SENSOR_C[1], 0, 1.0])
        p = R((0, 0, 1), 90 * k) @ (R((1, 0, 0), 180) @ p)
        sensor_xy = (p[0], p[1])
    r = mesh_of("roof", cb.roof_tile)
    r.apply_transform(T(0, 0, TOP - cb.DECK_T))
    r.apply_transform(R((0, 0, 1), 90 * k))
    roof.append(r)
    f = mesh_of("floor", cb.floor_tile)
    f.apply_transform(R((0, 0, 1), 90 * k))
    floor_.append(f)
add("Deck (light-tight)", group(deck), BLACK)
add("Roof tiles", group(roof), WHITE)
add("Floor tiles", group(floor_), BLACK)

# liner: 1 mm sheet lining reservoir + root chamber
li = cb.INNER - 0.6
liner = [trimesh.creation.box((2 * li, 2 * li, 1), transform=T(0, 0, Z_RES + 0.5))]
h = DECK_TOP - cb.DECK_T - Z_RES
for a in range(4):
    w = trimesh.creation.box((2 * li, 1, h), transform=T(0, li, Z_RES + h / 2))
    w.apply_transform(R((0, 0, 1), 90 * a))
    liner.append(w)
add("Pond liner (black)", group(liner), (20, 20, 22, 255))
add("Nutrient solution (~20 L)", trimesh.creation.box((2 * li - 4, 2 * li - 4, 100), transform=T(0, 0, Z_RES + 51)), (60, 140, 210, 255))

# ---------------------------------------------------------------- ports, hatch, plumbing
FT = pp.FLANGE_T
ports = [placed("lid", pp.lid_flange, R((1, 0, 0), 180), T(0, 0, DECK_TOP + FT)),
         placed("ring", pp.backing_ring, T(0, 0, DECK_TOP - cb.DECK_T - FT - 1)),
         placed("collar", pp.stem_collar, R((1, 0, 0), 180), T(0, 0, DECK_TOP + FT)),
         placed("sens", pp.sensor_flange, R((1, 0, 0), 180), T(*sensor_xy, DECK_TOP + FT)),
         placed("ring", pp.backing_ring, T(*sensor_xy, DECK_TOP - cb.DECK_T - FT - 1))]
add("Plant + sensor ports (printed)", group(ports), BLACK)

hx_local = -cb.PANEL_LEN / 2 + cb.PANEL_W - cb.LAP + cb.PANEL_W / 2   # hatch centre on back-wall frame
hz = Z_ROOT + 75
wy = -(HW - cb.OFF)
hatch = [placed("hframe", pp.hatch_frame, R((1, 0, 0), 90), T(-hx_local, wy, hz)),
         placed("hdoor", pp.hatch_door, R((1, 0, 0), -90), T(-hx_local, wy - pp.HATCH_T - pp.RIDGE_H - pp.HATCH_T, hz))]
add("Hatch + root camera (printed)", group(hatch), BLACK)

add("Manifold stand (printed)", placed("stand", pp.spider_stand, R((0, 0, 1), 60), T(0, 0, Z_RES)), BLACK)
hub = Z_RES + pp.STAND_H - 3
add("Spray manifold (printed)", placed("spider", pp.spray_spider, R((0, 0, 1), 45), T(0, 0, hub)), BLACK)
spr = []
for i in range(4):
    a = math.radians(45 + 90 * i)
    x, y = pp.ARM_R * math.cos(a), pp.ARM_R * math.sin(a)
    spr += [cyl(4, (x, y, hub + 30), (x, y, hub + 46)), trimesh.creation.cone(9, 6, transform=T(x, y, hub + 46))]
add("Mist sprayers (x4)", group(spr), (220, 220, 220, 255))
add("12 V pump", trimesh.creation.box((70, 50, 60), transform=T(160, 60, Z_RES + 31)), (25, 25, 25, 255))
hz2 = Z_RES + 80
add("Hose + flow sensor", group([cyl(8.5, (160, 60, Z_RES + 62), (160, 60, hz2)), cyl(8.5, (160, 60, hz2), (0, 0, hz2)),
                                 cyl(8.5, (0, 0, hz2), (0, 0, hub - 20)), cyl(16, (100, 37.5, hz2), (60, 22.5, hz2))]), (190, 190, 180, 255))
sx, sy = sensor_xy
add("Probes + float switch", group([cyl(6, (sx - 22, sy, Z_RES + 40), (sx - 22, sy, DECK_TOP + 60)),
                                   cyl(6, (sx + 22, sy, Z_RES + 40), (sx + 22, sy, DECK_TOP + 60)),
                                   cyl(3, (sx, sy + 30, Z_RES + 30), (sx, sy + 30, DECK_TOP + 30)),
                                   ell((sx, sy - 34, Z_RES + 80), (14, 9, 9))]), (90, 90, 160, 255))

# ---------------------------------------------------------------- plant
CANOPY = DECK_TOP + 470
stem0 = DECK_TOP - 100
add("Stem", cyl(7, (0, 0, stem0), (0, 0, CANOPY - 30)), (70, 110, 40, 255))


def leaflet(c, length, width, yaw, pitch):
    m = trimesh.creation.icosphere(subdivisions=2)
    m.apply_scale((length / 2, width / 2, 3))
    m.apply_transform(R((0, 1, 0), pitch))
    m.apply_transform(R((0, 0, 1), math.degrees(yaw)))
    m.apply_translation(c)
    return m


br, lv = [], []
for k in range(12):
    f = k / 11
    z0 = DECK_TOP + 60 + (CANOPY - DECK_TOP - 130) * f
    yaw = k * 2.4
    L = 165 - 60 * f
    d = np.array((math.cos(yaw), math.sin(yaw), 0.35 + 0.4 * f))
    d /= np.linalg.norm(d)
    p0, p1 = np.array((0, 0, z0)), np.array((0, 0, z0)) + d * L
    br.append(cyl(3, p0, p1, 8))
    lv.append(leaflet(p1 + d * 28, 70, 40, yaw, -12))
    side = np.array((-math.sin(yaw), math.cos(yaw), 0))
    for j, t in enumerate((0.45, 0.7, 0.9)):
        q = p0 + d * L * t
        s = 48 + 14 * j
        for g in (-1, 1):
            lv.append(leaflet(q + side * g * s * 0.55 + np.array((0, 0, -5)), s, s * 0.55, yaw + g * 1.2, 10))
add("Branches", group(br), (80, 120, 45, 255))
add("Leaves", group(lv), (110, 160, 60, 255))
net = []
for v in np.linspace(-220, 220, 9):
    net += [cyl(1, (v, -225, DECK_TOP + 260), (v, 225, DECK_TOP + 260), 6), cyl(1, (-225, v, DECK_TOP + 260), (225, v, DECK_TOP + 260), 6)]
add("Training net", group(net), (200, 200, 200, 255))

roots, sto, tub = [], [], []
for k in range(14):
    a = k * 2.2
    r1 = 40 + 30 * (k % 4)
    roots.append(cyl(1.6, (10 * math.cos(a), 10 * math.sin(a), stem0), (r1 * math.cos(a), r1 * math.sin(a), stem0 - 90 - 12 * (k % 4)), 8))
add("Roots", group(roots), (235, 230, 215, 255))
for z, a, L, s in [(DECK_TOP - 25, 0.3, 140, 34), (DECK_TOP - 45, 2.0, 160, 28), (DECK_TOP - 60, 3.6, 130, 38), (DECK_TOP - 35, 5.0, 150, 22), (DECK_TOP - 75, 1.1, 110, 16)]:
    xe, ye = L * math.cos(a), L * math.sin(a)
    sto.append(cyl(3, (0, 0, z), (xe, ye, z - 20), 8))
    tub.append(ell((xe, ye, z - 20), (s, s * 0.8, s * 0.75)))
add("Stolons", group(sto), (230, 225, 205, 255))
add("Tubers", group(tub), (205, 160, 90, 255))

# ---------------------------------------------------------------- lights, fan, electronics, camera
LZ = TOP - cb.DECK_T - cb.CH_H - 2.5
strips = []
for yy in cb.STRIP_Y:
    for sgn in (-1, 1):
        strips.append(trimesh.creation.box((420, cb.CH_W, cb.CH_H), transform=T(0, sgn * yy, LZ + cb.CH_H / 2)))
for sx2 in (-1, 1):
    for sy2 in (-1, 1):
        strips.append(trimesh.creation.box((cb.CH_W, cb.CH_W, 560), transform=T(sx2 * 200, sy2 * 200, DECK_TOP + 60 + 280)))
add("Pink LED strips (light)", group(strips), PINK)
add("Exhaust fan", trimesh.creation.box((120, 25, 120), transform=T(-cb.PANEL_LEN / 2 + cb.PANEL_W / 2 + 4, HW - cb.OFF + 12.5, Z_GROW + 2 * cb.H_GROW + 140)), (30, 30, 30, 255))
add("Electronics box (printed)", placed("enc", pp.enclosure_box, R((0, 1, 0), 90), T(HW - cb.OFF + 10, 0, 520)), BLACK)
add("Canopy camera", placed("cam", cb.cam_wall_mount, R((1, 0, 0), 90), R((0, 0, 1), 225), T(-150, 205, TOP - 120)), WHITE)

OUT.mkdir(exist_ok=True)
scene.export(OUT / "cube_assembly.glb")
print("bounds", np.round(scene.bounds, 0).tolist())
print("deck top", DECK_TOP, "top", TOP, "light plane", LZ, "canopy", CANOPY, "sensor", np.round(sensor_xy, 0), "hub", hub)
for n, g in scene.geometry.items():
    print(f"  {n:34s} z {g.bounds[0][2]:6.0f}..{g.bounds[1][2]:6.0f} x {g.bounds[0][0]:5.0f}..{g.bounds[1][0]:5.0f} y {g.bounds[0][1]:5.0f}..{g.bounds[1][1]:5.0f}")
