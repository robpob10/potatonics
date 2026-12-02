"""Concept render scene for the Really Useful Box build with an open canopy.

Writes two glTF binaries (exterior and cutaway) for the three.js render page.
The box, lamp, rail, plant and room are stand-in shapes; the mister spider,
stand and electronics box are the real print-kit STLs.

    python cad/setup_scene.py [out_dir]
"""
import math
import os
import sys

import numpy as np
import trimesh

TM = trimesh.transformations
OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/vtest"
KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "print-kit")


def T(x=0.0, y=0.0, z=0.0):
    return TM.translation_matrix((x, y, z))


def R(axis, deg, point=None):
    return TM.rotation_matrix(math.radians(deg), axis, point)


class Groups:
    """Meshes grouped by material name; colours are given in sRGB."""

    def __init__(self):
        self.g = {}

    def add(self, name, mesh, c=None):
        if isinstance(mesh, list):
            mesh = trimesh.util.concatenate(mesh)
        if c is not None:
            lin = (np.clip(np.array(c, float), 0, 1) ** 2.2 * 255).astype(np.uint8)
            mesh.visual = trimesh.visual.ColorVisuals(
                mesh, face_colors=np.tile([lin[0], lin[1], lin[2], 255], (len(mesh.faces), 1)))
        self.g.setdefault(name, []).append(mesh)

    def export(self, path):
        sc = trimesh.Scene()
        for k, ms in self.g.items():
            sc.add_geometry(trimesh.util.concatenate(ms) if len(ms) > 1 else ms[0],
                            geom_name=k, node_name=k)
        sc.export(path)


def box(sx, sy, sz, cx=0.0, cy=0.0, z0=0.0):
    return trimesh.creation.box((sx, sy, sz), transform=T(cx, cy, z0 + sz / 2))


def cyl(r, z0, z1, x=0.0, y=0.0, s=28):
    return trimesh.creation.cylinder(radius=r, height=z1 - z0, sections=s,
                                     transform=T(x, y, (z0 + z1) / 2))


def hull(pts):
    return trimesh.convex.convex_hull(np.array(pts, float))


def ball(r, p, sub=2):
    m = trimesh.creation.icosphere(subdivisions=sub, radius=r)
    m.apply_translation(p)
    return m


def chaikin(p, n):
    p = np.array(p, float)
    for _ in range(n):
        q = [p[0]]
        for a, b in zip(p[:-1], p[1:]):
            q += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
        q.append(p[-1])
        p = np.array(q)
    return p


def tube(pts, r, smooth=3, sections=10, joints=True):
    p = chaikin(pts, smooth)
    ms = []
    for a, b in zip(p[:-1], p[1:]):
        if np.linalg.norm(b - a) > 1e-6:
            ms.append(trimesh.creation.cylinder(radius=r, segment=[a, b], sections=sections))
    if joints:
        ms += [ball(r, q, 1) for q in p[1:-1]]
    return trimesh.util.concatenate(ms)


def along(p, t):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    s = t * d[-1]
    i = min(np.searchsorted(d, s), len(p) - 1)
    if i == 0:
        return p[0]
    f = (s - d[i - 1]) / max(d[i] - d[i - 1], 1e-9)
    return p[i - 1] + f * (p[i] - p[i - 1])


def load(name):
    return trimesh.load_mesh(os.path.join(KIT, name + ".stl"))


# ---------------------------------------------------------------- the box
BW, BD, BH, FLARE = 225.0, 185.0, 285.0, 30.0     # half-width / half-depth at the floor
TILT = math.degrees(math.atan(FLARE / BH))


def half(z, off=0.0):
    k = FLARE * z / BH
    return BW + k + off, BD + k + off


def wall(side, z0=0.0, z1=BH, t=3.0, off=0.0):
    pts = []
    for z in (z0, z1):
        hx, hy = half(z, off)
        if side == "front":
            pts += [(-hx, -hy, z), (hx, -hy, z), (-hx, -hy + t, z), (hx, -hy + t, z)]
        elif side == "back":
            pts += [(-hx, hy, z), (hx, hy, z), (-hx, hy - t, z), (hx, hy - t, z)]
        elif side == "left":
            pts += [(-hx, -hy, z), (-hx, hy, z), (-hx + t, -hy, z), (-hx + t, hy, z)]
        else:
            pts += [(hx, -hy, z), (hx, hy, z), (hx - t, -hy, z), (hx - t, hy, z)]
    return hull(pts)


HATCH = False          # V0 has no camera hatch; set True to show the optional one (STLs in stl/)
GREY = (0.72, 0.73, 0.76)
CABLE = (0.07, 0.07, 0.08)
STEM = (0.30, 0.47, 0.20)


def storage_box(s, cut):
    sides = ["back", "left", "right"] + ([] if cut else ["front"])
    for sd in sides:
        s.add("box", wall(sd))
        s.add("box", wall(sd, 255, BH, t=8, off=5))
    fx, fy = half(0)
    s.add("box", box(2 * fx, 2 * fy, 4, 0, 0, 0))
    # lid: slab, raised rim, recessed flat panel
    s.add("box", box(528, 448, 5, 0, 0, BH))
    for sy in (-1, 1):
        s.add("box", box(528, 26, 13, 0, sy * 211, BH + 5))
    for sx in (-1, 1):
        s.add("box", box(26, 396, 13, sx * 251, 0, BH + 5))
        s.add("soft", box(13, 130, 42, sx * 268, 0, 262), (0.16, 0.16, 0.18))
    s.add("soft", cyl(27, BH + 3, BH + 12), (0.20, 0.20, 0.22))      # neoprene collar


def gland(s, x, y, d, z=BH + 5):
    s.add("soft", cyl(d * 0.78, z, z + 5, x, y, 6), GREY)
    s.add("soft", cyl(d * 0.50, z + 5, z + 13, x, y, 20), GREY)
    s.add("soft", cyl(d * 0.66, z + 13, z + 21, x, y, 6), GREY)
    return z + 21


def to_ebox(start, i):
    x, y, z = start
    o = (i - 3) * 4.5
    return [start, (x + 6, y - 6, z + 22), (232, -92 + o * 0.5, 328), (262, -104 + o * 0.3, 318),
            (280, -106 + o * 0.3, 296), (281, -106 + o * 0.3, 200), (278, -104 + o * 0.3, 80),
            (275, -92 + o, 48), (271, -62 + o, 44), (268, -42 + o, 70), (267, -42 + o, 106)]


def fittings(s, cut):
    starts = []
    for y in (-80, -40, 0, 40, 80):                        # PG7 glands
        starts.append((190, y, gland(s, 190, y, 12.5)))
    for i, st in enumerate(starts):
        s.add("soft", tube(to_ebox(st, i), 2.2, sections=8), CABLE)

    # electronics box on the right-hand end wall
    zc = 165.0
    wx = half(zc)[0]
    tilt = R((0, 1, 0), TILT, (wx, 0, zc))

    def mount(m, x0):
        m = m.copy()
        m.apply_transform(R((0, 0, 1), 90))
        m.apply_transform(R((0, 1, 0), 90))
        b = m.bounds
        m.apply_translation([x0 - b[0][0], -(b[0][1] + b[1][1]) / 2, zc - (b[0][2] + b[1][2]) / 2])
        m.apply_transform(tilt)
        return m

    eb = load("enclosure_box")
    depth = eb.extents[2]
    s.add("box", mount(eb, wx))
    s.add("box", mount(load("enclosure_lid"), wx + depth))
    face = wx + depth + 6
    led = ball(4.5, (face + 1, -56, zc - 44)); led.apply_transform(tilt)
    s.add("amber", led)
    btn = ball(6, (face, -36, zc - 44)); btn.apply_transform(tilt)
    s.add("soft", btn, (0.55, 0.56, 0.6))

    if HATCH and not cut:                                  # camera hatch in the front wall
        zc, wy = 180.0, -half(180.0)[1]
        tilt = R((1, 0, 0), TILT, (0, wy, zc))
        fr = trimesh.load_mesh(os.path.join(KIT, "..", "stl", "hatch_frame.stl")); fr.apply_transform(R((1, 0, 0), 90))
        b = fr.bounds
        fr.apply_translation([-(b[0][0] + b[1][0]) / 2, wy - b[1][1], zc - (b[0][2] + b[1][2]) / 2])
        fr.apply_transform(tilt)
        dr = trimesh.load_mesh(os.path.join(KIT, "..", "stl", "hatch_door.stl")); dr.apply_transform(R((1, 0, 0), -90))
        b = dr.bounds
        dr.apply_translation([-(b[0][0] + b[1][0]) / 2, wy - 14 - b[0][1], zc - (b[0][2] + b[1][2]) / 2])
        dr.apply_transform(tilt)
        s.add("box", fr)
        s.add("box", dr)


# ---------------------------------------------------------------- the plant
def leaflet(L, W):
    m = trimesh.creation.icosphere(subdivisions=2, radius=1.0)
    v = m.vertices.copy()
    x = v[:, 0].copy()
    y = v[:, 1] * (W / 2) * (1.0 - 0.40 * np.clip(x, 0, 1) ** 2) * (1.0 - 0.15 * np.clip(-x, 0, 1) ** 2)
    xm = (x + 1) * L / 2
    z = v[:, 2] * 1.4 + 0.14 * np.abs(y) - 0.0035 * xm ** 2
    m.vertices = np.c_[xm, y, z]
    return m


def compound_leaf(rng, Lr, k, c):
    out = [(trimesh.creation.cylinder(radius=1.3 * k, segment=[(0, 0, 0), (Lr, 0, 0)], sections=6), STEM)]

    def tint():
        return tuple(np.clip(np.array(c) * rng.uniform(0.88, 1.12), 0, 1))

    for t, f in ((0.36, 0.68), (0.60, 0.84), (0.83, 0.95)):
        for sgn in (-1, 1):
            m = leaflet(54 * f * k, 32 * f * k)
            m.apply_transform(T(t * Lr, 0, 0) @ R((0, 0, 1), sgn * rng.uniform(55, 70))
                              @ R((1, 0, 0), sgn * rng.uniform(-12, 12)))
            out.append((m, tint()))
    m = leaflet(70 * k, 42 * k)
    m.apply_transform(T(Lr * 0.97, 0, 0))
    out.append((m, tint()))
    return out


def flower(rng):
    out = []
    for i in range(5):
        p = trimesh.creation.icosphere(subdivisions=1, radius=1.0)
        p.apply_scale([9.5, 6.5, 1.0])
        p.apply_transform(R((0, 0, 1), 72 * i) @ T(9, 0, 0) @ R((0, 1, 0), -14))
        out.append((p, (0.97, 0.94, 1.0)))
    out.append((ball(3.4, (0, 0, 2.5), 1), (0.98, 0.76, 0.10)))
    return out


def plant(s, rng, base=(0.0, 0.0, BH + 10)):
    base = np.array(base)
    dark, light = np.array((0.15, 0.36, 0.11)), np.array((0.33, 0.60, 0.18))
    n = 6
    for i in range(n + 1):
        centre = i == n
        az = 2 * math.pi * i / n + rng.uniform(-0.3, 0.3)
        H = 430 if centre else rng.uniform(330, 410)
        spread = 25 if centre else rng.uniform(150, 230)
        d = np.array([math.cos(az), math.sin(az), 0.0])
        pts = [base, base + d * spread * 0.12 + [0, 0, H * 0.3],
               base + d * spread * 0.5 + [0, 0, H * 0.68], base + d * spread + [0, 0, H]]
        p = chaikin(pts, 3)
        s.add("leaf", tube(pts, 4.2, sections=8), STEM)
        k = 13
        for j in range(k):
            t = 0.20 + 0.80 * j / (k - 1)
            pos = along(p, t)
            yaw = math.degrees(az) + (1 if j % 2 else -1) * rng.uniform(35, 85) + rng.uniform(-15, 15)
            pitch = rng.uniform(-22, 22) + 25 * t
            c = dark + (light - dark) * min(1.0, t * rng.uniform(0.8, 1.15))
            M = T(*pos) @ R((0, 0, 1), yaw) @ R((0, 1, 0), -pitch) @ R((1, 0, 0), rng.uniform(-38, 38))
            for m, col in compound_leaf(rng, rng.uniform(95, 135), 0.78 + 0.34 * t, c):
                m.apply_transform(M)
                s.add("leaf", m, col)
        if i in (0, 2, 4, 6):                              # a flower cluster on some stems
            tip = p[-1]
            for q in range(3):
                off = np.array([rng.uniform(-22, 22), rng.uniform(-22, 22), rng.uniform(38, 60)])
                s.add("leaf", tube([tip, tip + off * [0.4, 0.4, 0.7], tip + off], 1.0, smooth=1, sections=5, joints=False), STEM)
                M = T(*(tip + off)) @ R((1, 0, 0), rng.uniform(-25, 25)) @ R((0, 1, 0), rng.uniform(-25, 25))
                for m, col in flower(rng):
                    m.apply_transform(M)
                    s.add("leaf", m, col)


# ---------------------------------------------------------------- lamp and room
LZ = 1060.0            # lamp underside, about 30 cm above the top leaves
RAIL_H, RAIL_W = 1485.0, 820.0


def lamp(s):
    s.add("alu", box(320, 280, 5, 0, 0, LZ))
    for i in range(11):
        s.add("alu", box(2.5, 260, 16, -125 + i * 25, 0, LZ + 5))
    s.add("soft", box(150, 62, 34, 0, 0, LZ + 21), (0.09, 0.09, 0.10))
    s.add("glow", box(300, 260, 1.5, 0, 0, LZ - 1.5))
    top = (0, 0, LZ + 150)
    for sx in (-1, 1):
        for sy in (-1, 1):
            s.add("alu", trimesh.creation.cylinder(radius=1.0, segment=[(sx * 150, sy * 130, LZ + 5), top], sections=6))
    s.add("soft", box(14, 22, 40, 0, 0, LZ + 150), (0.10, 0.10, 0.10))
    for sx in (-1, 1):                                      # two rope ratchets up to the rail
        a, b = np.array((0, 0, LZ + 188.0)), np.array((sx * 130, 0, RAIL_H - 12))
        s.add("soft", trimesh.creation.cylinder(radius=1.8, segment=[a, b], sections=8), (0.10, 0.10, 0.10))
        m = (a + b) / 2
        s.add("soft", box(13, 18, 34, m[0], m[1], m[2] - 17), (0.85, 0.62, 0.10))
    # soft light cone, bright at the lamp and fading to nothing at the lid
    a, b, zt, zb = (150, 130), (410, 380), LZ - 2, BH + 20
    v = [(-a[0], -a[1], zt), (a[0], -a[1], zt), (a[0], a[1], zt), (-a[0], a[1], zt),
         (-b[0], -b[1], zb), (b[0], -b[1], zb), (b[0], b[1], zb), (-b[0], b[1], zb)]
    f = [(0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
    cone = trimesh.Trimesh(vertices=v, faces=f, process=False)
    cone.visual = trimesh.visual.ColorVisuals(cone, vertex_colors=[[17, 15, 12, 255]] * 4 + [[0, 0, 0, 255]] * 4)
    s.add("cone", cone)
    # mains cable to the smart plug
    s.add("soft", tube([(60, 0, LZ + 45), (170, 5, LZ + 95), (330, 5, LZ + 40), (392, 8, LZ - 40), (396, 14, 700),
                        (398, 40, 470), (412, 200, 360), (415, 345, 330), (415, 368, 350), (415, 368, 397)], 3.2), CABLE)


def rail(s):
    """Clothes rail standing over the box; the lamp hangs from its top bar."""
    c, r, hx = (0.93, 0.93, 0.90), 12.5, RAIL_W / 2

    def seg(a, b):
        return trimesh.creation.cylinder(radius=r, segment=[a, b], sections=20)

    for sx in (-1, 1):
        s.add("soft", seg((sx * hx, 0, 12), (sx * hx, 0, RAIL_H)), c)
        s.add("soft", seg((sx * hx, -220, 12), (sx * hx, 220, 12)), c)
        s.add("soft", ball(r, (sx * hx, 0, RAIL_H), 2), c)
    s.add("soft", seg((-hx, 0, RAIL_H), (hx, 0, RAIL_H)), c)
    s.add("soft", seg((-hx, 207, 12), (hx, 207, 12)), c)


def room(s):
    s.add("floor", box(6000, 6000, 10, 0, 0, -10))
    for y in range(-2900, 400, 130):
        s.add("soft", box(6000, 1.6, 0.5, 0, y, 0), (0.22, 0.15, 0.10))
    s.add("wall", box(6000, 10, 3400, 0, 405, 0))
    s.add("white", box(6000, 14, 95, 0, 393, 0))
    s.add("white", box(150, 8, 88, 450, 396, 380))
    s.add("white", box(54, 48, 54, 415, 368, 397))                      # smart plug
    s.add("led", ball(2.6, (415, 343, 440), 1))
    s.add("soft", box(46, 52, 62, 487, 366, 393), (0.07, 0.07, 0.08))   # 12 V supply
    s.add("soft", tube([(487, 366, 393), (487, 374, 200), (480, 382, 20), (430, 330, 5), (335, 150, 5),
                        (288, 45, 9), (273, 24, 60), (268, 22, 106)], 2.0, sections=8), CABLE)


# ---------------------------------------------------------------- inside the box
def inside(s, rng):
    pts = []
    for z in (4, 100):
        hx, hy = half(z, -3.5)
        pts += [(-hx, -hy, z), (hx, -hy, z), (-hx, hy, z), (hx, hy, z)]
    s.add("water", hull(pts))

    st = load("spider_stand"); st.apply_transform(R((1, 0, 0), 180))
    v = st.vertices
    top = v[v[:, 2] > v[:, 2].max() - 3]
    c = (top.min(0) + top.max(0)) / 2
    st.apply_translation([-c[0], -c[1], 4 - v[:, 2].min()])
    s.add("print", st)
    sp = load("spray_spider"); sp.apply_transform(R((1, 0, 0), 180))
    b = sp.bounds
    sp.apply_translation([-(b[0][0] + b[1][0]) / 2, -(b[0][1] + b[1][1]) / 2, 97 - b[0][2]])
    s.add("print", sp)
    v = sp.vertices
    rad = np.hypot(v[:, 0], v[:, 1])
    th0, rt, zt = math.atan2(v[rad.argmax(), 1], v[rad.argmax(), 0]), rad.max() - 5, v[:, 2].max()
    for k in range(4):
        th = th0 + k * math.pi / 2
        x, y = rt * math.cos(th), rt * math.sin(th)
        s.add("soft", cyl(4.5, zt - 2, zt + 11, x, y, 12), (0.92, 0.45, 0.10))
        n, r, h = 24, 85.0, BH - (zt + 11) - 2
        vs = [(x, y, zt + 11)] + [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), zt + 11 + h) for i in range(n)]
        s.add("spray", trimesh.Trimesh(vertices=vs, faces=[(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], process=False))

    # pump, flow sensor and hose
    s.add("soft", box(62, 50, 46, -120, 85, 4), (0.13, 0.13, 0.15))
    s.add("soft", box(34, 34, 34, -72, 52, 62), (0.10, 0.10, 0.11))
    s.add("soft", ball(5, (-72, 34, 80), 1), (0.95, 0.80, 0.15))
    s.add("soft", tube([(-120, 85, 50), (-118, 82, 74), (-90, 62, 80), (-55, 40, 76), (-22, 14, 64), (0, 0, 66), (0, 0, 98)], 7.5), (0.42, 0.50, 0.46))
    s.add("soft", tube([(190, 0, BH), (188, 10, 200), (120, 70, 120), (-60, 110, 70), (-110, 100, 52)], 2.0, sections=6), CABLE)
    s.add("soft", tube([(190, 40, BH), (186, 46, 210), (90, 80, 130), (-50, 66, 100), (-70, 56, 96)], 1.6, sections=6), CABLE)

    # float switch, temperature probes
    s.add("soft", tube([(190, 80, BH), (190, 80, 60)], 1.8, smooth=0, sections=6, joints=False), CABLE)
    s.add("soft", cyl(3, 14, 60, 190, 80, 10), (0.9, 0.9, 0.88))
    for z in (20, 40):
        s.add("soft", cyl(11, z, z + 13, 190, 80, 20), (0.93, 0.93, 0.9))
    for y, z in ((-80, 30), (-40, 185)):
        s.add("soft", tube([(190, y, BH), (190, y, z + 40)], 1.6, smooth=0, sections=6, joints=False), CABLE)
        s.add("alu", cyl(3, z, z + 40, 190, y, 10))

    # roots, stolons and tubers
    for i in range(46):
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(25, 175)
        zz = rng.uniform(104, 215)
        e = np.array([r * math.cos(a), r * math.sin(a) * 0.85, zz])
        m = np.array([e[0] * 0.55 + rng.uniform(-18, 18), e[1] * 0.55 + rng.uniform(-18, 18), 250 - rng.uniform(0, 30)])
        s.add("soft", tube([(rng.uniform(-12, 12), rng.uniform(-12, 12), BH), m, e], 1.2, smooth=2, sections=5, joints=False), (0.88, 0.84, 0.72))
    for a, r, zz, k in ((-2.5, 150, 205, 1.15), (-1.75, 95, 165, 1.0), (-1.05, 140, 215, 1.25), (-0.35, 110, 175, 0.9),
                        (0.7, 150, 200, 1.05), (2.3, 135, 190, 1.1), (3.3, 120, 225, 0.85), (-1.4, 165, 150, 0.8)):
        e = np.array([r * math.cos(a), r * math.sin(a) * 0.85, zz])
        s.add("soft", tube([(0, 0, BH - 4), (e[0] * 0.45, e[1] * 0.45, 262), e + [0, 0, 14 * k]], 2.2, sections=6), (0.90, 0.86, 0.74))
        tb = trimesh.creation.icosphere(subdivisions=3, radius=1.0)
        tb.apply_scale([30 * k, 22 * k, 19 * k])
        tb.apply_transform(T(*e) @ R((0, 0, 1), rng.uniform(0, 180)) @ R((1, 0, 0), rng.uniform(-20, 20)))
        s.add("soft", tb, tuple(np.array((0.86, 0.66, 0.34)) * rng.uniform(0.92, 1.06)))


def build(cut):
    rng = np.random.default_rng(11)
    s = Groups()
    room(s)
    storage_box(s, cut)
    fittings(s, cut)
    plant(s, rng)
    lamp(s)
    rail(s)
    if cut:
        inside(s, np.random.default_rng(5))
    return s


if __name__ == "__main__":
    for name, cut in (("setup_ext", False), ("setup_cut", True)):
        build(cut).export(os.path.join(OUT, name + ".glb"))
        print("wrote", name)
