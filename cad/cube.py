"""
Potatonics CUBE - fully printed 500 x 500 x ~1000 mm cabinet.

Run:  python cube.py   -> ../stl/*.stl, ../step/*.step, part table + filament estimate

Construction
  * 4 corner posts, each a stack of printed segments threaded on an M8 rod.
  * Walls are 3.6 mm printed panels sliding into grooves in the posts; two
    panels per side, joined by a half-lap. L and R panels are mirror pairs.
  * Tiers, bottom to top:  feet 20 | reservoir 150 | root chamber 160 |
    deck | grow x3 (220 each) | roof tiles.  Total ~1000 mm.
  * Front of the grow tiers is 6 magnetic lift-off doors.
  * Deck and roof are 4 identical quadrant tiles (rotate 90 deg each), half-lap
    seams so no light gets from the grow chamber into the root chamber. The
    plant-port flange clamps the 4 deck tiles together in the middle.
  * Reservoir + root chamber are lined with one black pond-liner sheet: the
    only waterproofing; nothing printed has to hold water.
  * Everything prints in black PETG; diamond Mylar film on the inside of the
    grow chamber (walls, doors, roof underside, deck top) does the reflecting.

All parts fit a 256 x 256 mm bed (Bambu A1 / P1S / X1 class).
"""
from __future__ import annotations

import math
from pathlib import Path

from build123d import Align, Box, Cylinder, Part, Pos, Rot, export_step, export_stl, Plane, mirror

import potatonics as pp

pp.STAND_H = 125.0          # manifold stand: sprayers ~7 cm above a 10 cm deep reservoir

# ------------------------------------------------------------------ params
W = 500.0                 # outer width/depth
POST = 40.0
ROD_D = 8.6               # M8 threaded rod clearance
ROD_POS = 24.0            # rod centre from the outer faces
PT = 3.0                  # panel thickness
OFF = 10.0                # panel outer face from the cube's outer face
GD = 8.0                  # groove depth into the post
GTOL = 0.3
LAP = 12.0
FOOT_H = 20.0
H_RES, H_ROOT, H_GROW = 150.0, 160.0, 220.0
DECK_T = 6.0
LEDGE_H, LEDGE_D = 6.0, 8.0
RIB_H = 10.0
MAG_D, MAG_H = 6.4, 3.2   # 6 x 3 mm magnets
BED = 250.0

PANEL_LEN = W - 2 * POST + 2 * GD        # 436
PANEL_W = PANEL_LEN / 2 + LAP / 2         # 224
INNER = W / 2 - OFF - PT                  # 236.4 centre to wall inner face
TILE = INNER - 0.4                        # 236
NOTCH = W / 2 - POST - 0.5                # post intrusion starts here (from centre)

# light strips: aluminium channel 17 x 8 mm
CH_W, CH_H = 17.5, 8.5
STRIP_Y = [29, 87, 145, 203]              # channel centre lines (mirrored to -y)
CLIP_X = 150.0
SENSOR_C = (130.0, 130.0)                 # sensor port centre, in tile-0 frame

OUT = Path(__file__).resolve().parent.parent


def box(x, y, z, cx=0, cy=0, z0=0):
    return Pos(cx, cy, z0) * Box(x, y, z, align=(Align.CENTER, Align.CENTER, Align.MIN))


def boxc(x0, x1, y0, y1, z0, z1):
    """Axis-aligned box from bounds."""
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=(Align.MIN, Align.MIN, Align.MIN))


def cyl(r, h, x=0, y=0, z=0):
    return Pos(x, y, z) * Cylinder(r, h, align=(Align.CENTER, Align.CENTER, Align.MIN))


# ------------------------------------------------------------------ posts
def post_segment(h, magnets=False, ledge_top=False) -> Part:
    """Corner post segment. Local frame: outer faces at x=0 and y=0."""
    p = boxc(0, POST, 0, POST, 0, h)
    # groove for the wall running along +x (panel in y = OFF..OFF+PT)
    p -= boxc(POST - GD, POST + 1, OFF - GTOL, OFF + PT + GTOL, -1, h + 1)
    # groove for the wall running along +y
    p -= boxc(OFF - GTOL, OFF + PT + GTOL, POST - GD, POST + 1, -1, h + 1)
    p -= cyl(ROD_D / 2, h + 2, ROD_POS, ROD_POS, -1)
    if magnets:
        for z in (40, h - 40):
            p -= Pos(20, -0.01, z) * Rot(-90, 0, 0) * Cylinder(MAG_D / 2, MAG_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
            p -= Pos(-0.01, 20, z) * Rot(0, 90, 0) * Cylinder(MAG_D / 2, MAG_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return p


def post_foot() -> Part:
    p = boxc(0, POST, 0, POST, 0, FOOT_H)
    p -= cyl(ROD_D / 2, FOOT_H + 2, ROD_POS, ROD_POS, -1)
    p -= pp.hex_prism(13.0 + 0.6, 7.0, ROD_POS, ROD_POS, -0.01)        # M8 nut trap underneath
    p -= boxc(4, POST - 4, 4, POST - 4, -0.01, 1.5)                       # recess for a rubber pad
    return p


# ------------------------------------------------------------------ wall panels
def panel(h, side, ledge=False, ledge_depth_from_top=DECK_T) -> Part:
    """Wall panel lying flat: x along the wall, y up the wall, z = thickness
    (z=0 outer face). side 'L' carries the outer half of the lap on its right,
    side 'R' the inner half on its left."""
    p = boxc(0, PANEL_W, 0, h, 0, PT)
    if side == "L":
        p -= boxc(PANEL_W - LAP, PANEL_W + 1, -1, h + 1, PT / 2, PT + 1)
    else:
        p -= boxc(-1, LAP, -1, h + 1, -1, PT / 2)
    if ledge:
        y1 = h - ledge_depth_from_top
        x0, x1 = (GD + 0.5, PANEL_W - LAP) if side == "L" else (0, PANEL_W - GD - 0.5)
        p += boxc(x0, x1, y1 - LEDGE_H, y1, PT, PT + LEDGE_D)
    return p


def panel_hatch() -> Part:
    """Root-tier R panel with the hatch opening and its bolt holes."""
    p = panel(H_ROOT, "R", ledge=True)
    cx, cy = PANEL_W / 2, 75.0
    p -= box(pp.HATCH_W, pp.HATCH_H, 20, cx=cx, cy=cy, z0=-5)
    for x, y in pp.HATCH_BOLTS:
        p -= cyl(pp.M4_CLEAR / 2, 20, cx + x, cy + y, -5)
    return p


def panel_fan() -> Part:
    """Top grow-tier L panel with a 120 mm exhaust fan grille."""
    p = panel(H_GROW, "L", ledge=True)
    cx, cy = PANEL_W / 2 + 4, 140.0
    for r0, r1 in ((14, 26), (32, 44), (50, 57)):
        p -= cyl(r1, 20, cx, cy, -5) - cyl(r0, 22, cx, cy, -6)
    for a in (0, 60, 120):
        p += Pos(cx, cy, 0) * Rot(0, 0, a) * Box(118, 4, PT, align=(Align.CENTER, Align.CENTER, Align.MIN))
    p += cyl(14, PT, cx, cy)
    for dx in (-52.5, 52.5):
        for dy in (-52.5, 52.5):
            p -= cyl(2.2, 20, cx + dx, cy + dy, -5)
    return p


def door(side, vents=False) -> Part:
    """Magnetic lift-off door for the front of a grow tier (z=0 outer face)."""
    w, h = 248.0, H_GROW - 1.0
    p = boxc(0, w, 0, h, 0, PT)
    if side == "L":
        p -= boxc(w - LAP, w + 1, -1, h + 1, -1, PT / 2)       # keeps inner half
        mx, gx = 12.0, w - 48
    else:
        p -= boxc(-1, LAP, -1, h + 1, PT / 2, PT + 1)          # keeps outer half
        mx, gx = w - 12.0, 18
    for y in (40, h - 40 + 1):
        p -= cyl(MAG_D / 2, MAG_H + 0.01, mx, y, PT - MAG_H)
    p -= boxc(gx, gx + 30, h / 2 - 7, h / 2 + 7, -1, PT + 1)   # finger pull
    if vents:
        for i in range(5):
            p -= boxc(40, w - 60, 18 + i * 11, 24 + i * 11, -1, PT + 1)
    return p


# ------------------------------------------------------------------ deck / roof / floor tiles
def _tile_blank(t=DECK_T) -> Part:
    """Quadrant tile, tile-0 frame: occupies x,y in [0,TILE]. Half-lap seams:
    the y=0 edge grows a lower-half strip, the x=0 edge loses its lower half,
    so 4 copies rotated by 90 deg interlock."""
    p = boxc(0, TILE, 0, TILE, 0, t)
    p += boxc(0, TILE, -LAP / 2, 0, 0, t / 2)
    p -= boxc(-1, LAP / 2, -LAP, TILE + 1, -1, t / 2)
    p -= boxc(NOTCH, TILE + 1, NOTCH, TILE + 1, -1, t + 1)
    return p


def _ribs(t, keep_out, z0, h) -> Part:
    ribs = None
    for v in (40, 95, 150, 200):
        for r in (boxc(v - 1.2, v + 1.2, 12, TILE - 12, z0, z0 + h),
                  boxc(12, TILE - 12, v - 1.2, v + 1.2, z0, z0 + h)):
            ribs = r if ribs is None else ribs + r
    ribs -= boxc(NOTCH - 12, TILE + 1, NOTCH - 12, TILE + 1, z0 - 1, z0 + h + 1)
    for (x, y, r) in keep_out:
        ribs -= cyl(r, h + 2, x, y, z0 - 1)
    return ribs


def deck_tile(sensor=False) -> Part:
    """Deck tile printed top-face-down: z=0 is the top (light side)."""
    p = _tile_blank()
    keep = [(0, 0, 92)]
    p -= cyl(pp.PORT_HOLE / 2, 20, 0, 0, -1)
    for x, y in pp.bolt_circle(pp.PORT_BOLT_PCD, pp.PORT_BOLTS, 30):
        p -= cyl(pp.M4_CLEAR / 2, 20, x, y, -1)
    if sensor:
        sx, sy = SENSOR_C
        keep.append((sx, sy, 92))
        p -= cyl(pp.PORT_HOLE / 2, 20, sx, sy, -1)
        for x, y in pp.bolt_circle(pp.PORT_BOLT_PCD, pp.PORT_BOLTS, 30):
            p -= cyl(pp.M4_CLEAR / 2, 20, sx + x, sy + y, -1)
    p += _ribs(DECK_T, keep, DECK_T, RIB_H)
    p -= cyl(pp.PORT_HOLE / 2, 40, 0, 0, -1)
    return p


def roof_tile() -> Part:
    """Roof tile, printed underside-down (z=0 = underside, where the light
    channels clip on); stiffening ribs on top."""
    p = _tile_blank()
    for yy in STRIP_Y:
        for (x, y) in ((CLIP_X, yy), (yy, CLIP_X)):
            for d in (-14, 14):
                if x == CLIP_X:
                    p -= cyl(1.3, 20, x + d, y, -1)
                else:
                    p -= cyl(1.3, 20, x, y + d, -1)
    # cable pass-through for the strip leads
    p -= cyl(6.5, 20, 225 - 40, 40, -1)
    p += _ribs(DECK_T, [(185, 40, 12)], DECK_T, RIB_H)
    return p


def floor_tile() -> Part:
    """Floor tile: 4 mm plate on 16 mm ribs that stand on the floor.
    Modelled ribs-down so it prints plate-down after flipping."""
    t = 3.0
    p = boxc(0, TILE, 0, TILE, FOOT_H - t, FOOT_H)
    p -= boxc(NOTCH, TILE + 1, NOTCH, TILE + 1, -1, FOOT_H + 1)
    ribs = _ribs(t, [], 0, FOOT_H - t)
    ribs += boxc(0, TILE, 0, 3, 0, FOOT_H - t) + boxc(0, 3, 0, TILE, 0, FOOT_H - t)
    ribs -= boxc(NOTCH - 3, TILE + 1, NOTCH - 3, TILE + 1, -1, FOOT_H + 1)
    return p + ribs


# ------------------------------------------------------------------ small parts
def strip_clip() -> Part:
    """Snap clip for a 17 x 8 mm aluminium LED channel, two screw tabs."""
    base = box(CH_W + 4 + 28, 10, 2.5)
    for dx in (-14, 14):
        base -= cyl(1.7, 10, dx, 0, -1)
    walls = box(1.8, 10, CH_H + 1.5, cx=-(CH_W / 2 + 0.9), z0=2.5) + box(1.8, 10, CH_H + 1.5, cx=(CH_W / 2 + 0.9), z0=2.5)
    lips = box(2.6, 10, 1.2, cx=-(CH_W / 2 - 0.7), z0=2.5 + CH_H) + box(2.6, 10, 1.2, cx=(CH_W / 2 - 0.7), z0=2.5 + CH_H)
    return base + walls + lips


def cam_wall_mount() -> Part:
    """ESP32-CAM holder that screws to the inside of a grow panel."""
    t = 4.0
    plate = box(pp.CAM_W + 10, pp.CAM_L + 22, t)
    for dy in (-(pp.CAM_L / 2 + 6), pp.CAM_L / 2 + 6):
        plate -= cyl(1.7, 10, 0, dy, -1)
    p = plate
    for sx in (-1, 1):
        p += box(4.5, pp.CAM_L, 5, cx=sx * (pp.CAM_W / 2 + 2.25), z0=t)
        p += box(2.5, pp.CAM_L, 1.2, cx=sx * (pp.CAM_W / 2 - 0.5), z0=t + pp.CAM_PCB_T + 0.6 + 1)
        p -= box(3.2, pp.CAM_L - 6, 10, cx=sx * 11.43, z0=-1)
    p += box(pp.CAM_W + 10, 3, 6, cy=-(pp.CAM_L / 2 + 1.5), z0=t)
    return p


# ------------------------------------------------------------------ catalogue
PARTS = {
    # name: (builder, qty, colour, print note)
    "post_foot":            (post_foot, 4, "black", ""),
    "post_reservoir_150":   (lambda: post_segment(H_RES), 4, "black", ""),
    "post_root_160":        (lambda: post_segment(H_ROOT), 4, "black", ""),
    "post_grow_220":        (lambda: post_segment(H_GROW, magnets=True), 12, "black", ""),
    "panel_reservoir_L":    (lambda: panel(H_RES, "L"), 4, "black", ""),
    "panel_reservoir_R":    (lambda: panel(H_RES, "R"), 4, "black", ""),
    "panel_root_L":         (lambda: panel(H_ROOT, "L", ledge=True), 4, "black", ""),
    "panel_root_R":         (lambda: panel(H_ROOT, "R", ledge=True), 3, "black", ""),
    "panel_root_hatch_R":   (panel_hatch, 1, "black", "front right"),
    "panel_grow_L":         (lambda: panel(H_GROW, "L"), 6, "black", "tiers 1-2"),
    "panel_grow_R":         (lambda: panel(H_GROW, "R"), 6, "black", "tiers 1-2"),
    "panel_grow_top_L":     (lambda: panel(H_GROW, "L", ledge=True), 2, "black", "tier 3"),
    "panel_grow_top_fan_L": (panel_fan, 1, "black", "tier 3, back"),
    "panel_grow_top_R":     (lambda: panel(H_GROW, "R", ledge=True), 3, "black", "tier 3"),
    "door_L":               (lambda: door("L"), 2, "black", ""),
    "door_R":               (lambda: door("R"), 2, "black", ""),
    "door_vent_L":          (lambda: door("L", vents=True), 1, "black", "tier 1"),
    "door_vent_R":          (lambda: door("R", vents=True), 1, "black", "tier 1"),
    "deck_tile":            (deck_tile, 3, "black", ""),
    "deck_tile_sensor":     (lambda: deck_tile(sensor=True), 1, "black", ""),
    "roof_tile":            (roof_tile, 4, "black", ""),
    "floor_tile":           (floor_tile, 4, "black", ""),
    "strip_clip":           (strip_clip, 24, "black", "16 roof + 8 posts"),
    "cam_wall_mount":       (cam_wall_mount, 1, "black", ""),
    # reused from potatonics.py
    "lid_flange":           (pp.lid_flange, 1, "black", "plant port, on the deck"),
    "sensor_flange":        (pp.sensor_flange, 1, "black", ""),
    "backing_ring":         (pp.backing_ring, 2, "black", ""),
    "stem_collar":          (pp.stem_collar, 1, "black", ""),
    "hatch_frame":          (pp.hatch_frame, 1, "black", ""),
    "hatch_backing":        (pp.hatch_backing, 1, "black", ""),
    "hatch_door":           (pp.hatch_door, 1, "black", ""),
    "spray_spider":         (pp.spray_spider, 1, "black", "100% infill"),
    "spider_stand":         (pp.spider_stand, 1, "black", ""),
    "enclosure_box":        (pp.enclosure_box, 1, "black", ""),
    "enclosure_lid":        (pp.enclosure_lid, 1, "black", ""),
}

PRINT_ROT = {
    "spray_spider": Rot(180, 0, 0),
    "spider_stand": Rot(180, 0, 0),
    "floor_tile": Rot(180, 0, 0),
}


def grams(mesh_volume_cm3, area_cm2, shell_mm=1.2, infill=0.15, density=1.27):
    shell = min(mesh_volume_cm3, area_cm2 * shell_mm / 10)
    return density * (shell + infill * (mesh_volume_cm3 - shell))


def build_all():
    out = {}
    for name, (fn, qty, colour, note) in PARTS.items():
        part = fn()
        part = PRINT_ROT.get(name, Rot(0, 0, 0)) * part
        bb = part.bounding_box()
        part = Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * part
        out[name] = (part, qty, colour, note)
    return out


if __name__ == "__main__":
    import shutil
    import trimesh
    for d in ("stl", "step"):
        shutil.rmtree(OUT / d, ignore_errors=True)
        (OUT / d).mkdir(parents=True)
    rows, tot = [], {"black": 0.0, "white": 0.0}
    for name, (part, qty, colour, note) in build_all().items():
        bb = part.bounding_box()
        f = OUT / "stl" / f"{name}.stl"
        export_stl(part, str(f), tolerance=0.03, angular_tolerance=0.15)
        export_step(part, str(OUT / "step" / f"{name}.step"))
        m = trimesh.load_mesh(f)
        g = grams(m.volume / 1000, m.area / 100)
        tot[colour] += g * qty
        rows.append((name, qty, colour, bb.size.X, bb.size.Y, bb.size.Z, g, note))
        print(f"{name:22s} x{qty:<3d} {colour:5s} {bb.size.X:6.1f} x {bb.size.Y:6.1f} x {bb.size.Z:6.1f}  ~{g:5.0f} g each  {note}")
    T = tot['black'] + tot['white']
    print(f"\nFilament estimate (3 walls, 15% infill): {T/1000:.1f} kg black PETG; ~{T/25:.0f} h at 25 g/h")
    import json
    json.dump({"rows": rows, "totals_g": tot}, open(OUT / "renders" / "cube_parts.json", "w"), indent=1)
