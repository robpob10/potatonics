"""
Potatonics - parametric printed parts for a single-plant low-pressure
aeroponic potato system.

Units: mm.  Library: build123d (pip install build123d).
Run:   python potatonics.py            -> writes ../stl/*.stl and ../step/*.step

Every part fits in a 180 x 180 x 180 mm build volume (Bambu A1 mini and up).
Change the parameters in the PARAMS block to match the tote, hardware and
sensors you actually buy, then re-run.

Parts (print qty):
  lid_flange        x1  main plant port, bolts through a 110 mm hole in the tote lid
  sensor_flange     x1  same mount, carries 2x PG16 + 5x PG7 cable glands
  backing_ring      x2  clamps both flanges from under the lid (M4 nut traps)
  stem_collar       x1  holds a 2" neoprene collar the stem passes through
  hatch_frame       x1  light-labyrinth frame for the side inspection hatch
  hatch_backing     x1  inner clamp plate for the hatch (M4 nut traps)
  hatch_door        x1  magnetic door; carries the root-zone ESP32-CAM + 2 IR LEDs
  spray_spider      x1  4-way manifold; 360-degree micro-sprayers push straight in
  spider_stand      x1  tripod that holds the manifold above the solution
  enclosure_box     x1  electronics box, strap slots for a 16 mm tent pole
  enclosure_lid     x1
  loadcell_base     x4  (optional) feet for 50 kg half-bridge load cells
  loadcell_cap      x4  (optional)
  canopy_cam_mount  x1  clips to a 16 mm tent pole, holds an ESP32-CAM
"""
from __future__ import annotations

import math
from pathlib import Path

from build123d import (
    Align,
    Box,
    Cone,
    Cylinder,
    Part,
    Pos,
    Rot,
    export_step,
    export_stl,
)

# --------------------------------------------------------------------------
# PARAMS
# --------------------------------------------------------------------------
TOL = 0.3                 # general fit clearance
M4_CLEAR = 4.5            # M4 clearance hole
M4_NUT_AF = 7.0           # M4 nut across flats
M4_NUT_H = 3.4
M3_PILOT = 2.6            # self-tapping M3 into plastic

# Tote lid ports (both use one 110 mm hole saw)
PORT_HOLE = 110.0         # hole cut in the tote lid
LID_THICK = 3.0           # tote lid wall thickness (spigot length)
FLANGE_OD = 170.0
FLANGE_T = 4.0
PORT_BOLT_PCD = 142.0
PORT_BOLTS = 6

# Neoprene collar (standard 2" / 51 mm hydroponic collar)
NEOPRENE_D = 51.0
NEOPRENE_SQUEEZE = 1.0    # collar bore is this much smaller than the foam
COLLAR_H = 30.0
COLLAR_WALL = 3.0
COLLAR_FLANGE_D = 92.0
COLLAR_FLANGE_T = 3.0

# Cable glands on the sensor flange
PG16_HOLE = 22.8          # PG16 thread 22.5 mm, clamps 10-14 mm (pH / EC probes)
PG7_HOLE = 12.8           # PG7 thread 12.5 mm, clamps 3-6.5 mm (DS18B20, float switch)
PG16_POS = [(-22, -14), (22, -14)]
PG7_POS = [(0, -36), (-28, 22), (0, 30), (28, 22), (0, 6)]

# Side hatch (cut a 100 x 80 mm opening in the tote wall)
HATCH_W, HATCH_H = 100.0, 80.0
HATCH_FRAME_W, HATCH_FRAME_H = 160.0, 140.0
HATCH_T = 4.0
RIDGE_W, RIDGE_H = 3.0, 6.0
MAGNET_D, MAGNET_H = 6.0, 3.0  # 6 x 3 mm neodymium discs

# ESP32-CAM board (AI-Thinker) and IR LEDs
CAM_W, CAM_L, CAM_PCB_T = 27.0, 40.5, 1.6
IR_LED_D = 5.0

# Spray manifold
SPRAYER_BARB_D = 4.6      # socket for the sprayer's own barb (4/7 mm tube size)
SPRAYER_SOCKET_DEPTH = 10.0
ARMS = 4
ARM_R = 65.0              # centre to sprayer
ARM_OD, ARM_BORE = 10.0, 5.0
INLET_HOSE_ID = 12.0      # pump hose inner diameter (1/2" hose)

# Spider stand
STAND_H = 140.0           # floor to underside of manifold hub
STAND_FOOT_R = 70.0

# Electronics enclosure (inside dimensions)
BOX_IN_X, BOX_IN_Y, BOX_IN_Z = 150.0, 100.0, 45.0
BOX_WALL = 2.5
PERF_HOLE_SPACING = (84.0, 64.0)   # 90 x 70 mm perfboard, holes 3 mm in
TENT_POLE_D = 16.0

# Load cell (generic 50 kg half-bridge, 34 x 34 mm)
LC_SIZE = 34.5
LC_T = 7.5

OUT = Path(__file__).resolve().parent.parent


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def cyl(r, h, x=0, y=0, z=0):
    """Cylinder standing on z, base at z."""
    return Pos(x, y, z) * Cylinder(r, h, align=(Align.CENTER, Align.CENTER, Align.MIN))


def box(x, y, z, cx=0, cy=0, z0=0):
    return Pos(cx, cy, z0) * Box(x, y, z, align=(Align.CENTER, Align.CENTER, Align.MIN))


def hex_prism(af, h, x=0, y=0, z=0):
    """Hex nut trap: three rotated boxes give a hexagon of given across-flats."""
    side = af / math.sqrt(3)
    p = None
    for a in (0, 60, 120):
        b = Pos(x, y, z) * Rot(0, 0, a) * Box(side, af, h, align=(Align.CENTER, Align.CENTER, Align.MIN))
        p = b if p is None else p + b
    return p


def bolt_circle(pcd, n, start=0.0):
    for i in range(n):
        a = math.radians(start + 360 * i / n)
        yield pcd / 2 * math.cos(a), pcd / 2 * math.sin(a)


def ring(od, idia, h, z=0):
    return cyl(od / 2, h, z=z) - cyl(idia / 2, h + 2, z=z - 1)


# --------------------------------------------------------------------------
# Lid port family
# --------------------------------------------------------------------------
def port_flange_blank() -> Part:
    """Top plate with a spigot that centres it in the 110 mm hole.
    Modelled upside-down from use: plate on z=0..FLANGE_T, spigot above.
    Print orientation = this orientation (plate on the bed)."""
    plate = cyl(FLANGE_OD / 2, FLANGE_T)
    spigot = ring(PORT_HOLE - 1.0, PORT_HOLE - 9.0, LID_THICK, z=FLANGE_T)
    p = plate + spigot
    for x, y in bolt_circle(PORT_BOLT_PCD, PORT_BOLTS, 30):
        p -= cyl(M4_CLEAR / 2, 50, x, y, -1)
    return p


def lid_flange() -> Part:
    p = port_flange_blank()
    collar_od = NEOPRENE_D - NEOPRENE_SQUEEZE + 2 * COLLAR_WALL
    # through hole for collar tube + counterbore (top face = z=0 face) for its flange
    p -= cyl((collar_od + 2 * TOL) / 2, 50, z=-1)
    p -= cyl((COLLAR_FLANGE_D + 2 * TOL) / 2, COLLAR_FLANGE_T, z=-0.001)
    return p


def stem_collar() -> Part:
    bore = NEOPRENE_D - NEOPRENE_SQUEEZE
    od = bore + 2 * COLLAR_WALL
    tube = ring(od, bore, COLLAR_H, z=0)
    flange = ring(COLLAR_FLANGE_D, bore, COLLAR_FLANGE_T, z=0)
    # small inward lip at the bottom stops the foam being pushed through
    lip = ring(od, bore - 6, 1.6, z=COLLAR_H - 1.6)
    # 2 finger notches in the flange for lifting it out
    p = tube + flange + lip
    for x in (COLLAR_FLANGE_D / 2 - 3, -(COLLAR_FLANGE_D / 2 - 3)):
        p -= box(8, 14, 2, cx=x, z0=COLLAR_FLANGE_T - 1.2)
    return p


def sensor_flange() -> Part:
    p = port_flange_blank()
    # gland holes inside the spigot bore (nuts sit inside the bore under the
    # plate). Layout keeps every nut (PG16 27 AF, PG7 19 AF) clear of its
    # neighbours and inside the 101 mm bore.
    #   PG16: pH probe, EC probe
    #   PG7 : solution DS18B20, chamber DS18B20, pump lead, flow sensor lead,
    #         float switch lead
    for x, y in PG16_POS:
        p -= cyl(PG16_HOLE / 2, 50, x, y, -1)
    for x, y in PG7_POS:
        p -= cyl(PG7_HOLE / 2, 50, x, y, -1)
    return p


def backing_ring() -> Part:
    p = ring(FLANGE_OD, PORT_HOLE + 1.0, FLANGE_T + 1)
    for x, y in bolt_circle(PORT_BOLT_PCD, PORT_BOLTS, 30):
        p -= cyl(M4_CLEAR / 2, 50, x, y, -1)
        p -= hex_prism(M4_NUT_AF + 2 * TOL, M4_NUT_H, x, y, FLANGE_T + 1 - M4_NUT_H)
    return p


# --------------------------------------------------------------------------
# Hatch
# --------------------------------------------------------------------------
HX, HY = HATCH_W / 2, HATCH_H / 2
# ridge offsets measured outward from the opening edge
RIDGE_A = 4.0      # frame inner ridge
RIDGE_C = 11.0     # door ridge (sits between A and B)
RIDGE_B = 18.0     # frame outer ridge
HATCH_BOLTS = [(76, 0), (-76, 0), (0, 66), (0, -66), (40, 66), (-40, 66), (40, -66), (-40, -66)]
MAGNETS = [(73, 61), (-73, 61), (73, -61), (-73, -61)]


def rect_ring(off, w, h, z0):
    outer = box(2 * (HX + off + w), 2 * (HY + off + w), h, z0=z0)
    inner = box(2 * (HX + off), 2 * (HY + off), h + 2, z0=z0 - 1)
    return outer - inner


def hatch_frame() -> Part:
    plate = box(HATCH_FRAME_W, HATCH_FRAME_H, HATCH_T) - box(HATCH_W, HATCH_H, 20, z0=-1)
    p = plate + rect_ring(RIDGE_A, RIDGE_W, RIDGE_H, HATCH_T) + rect_ring(RIDGE_B, RIDGE_W, RIDGE_H, HATCH_T)
    for x, y in MAGNETS:
        p += cyl(6, RIDGE_H, x, y, HATCH_T)
        p -= cyl((MAGNET_D + 0.4) / 2, MAGNET_H + 0.2, x, y, HATCH_T + RIDGE_H - MAGNET_H - 0.2 + 0.001)
    for x, y in HATCH_BOLTS:
        p -= cyl(M4_CLEAR / 2, 50, x, y, -1)
    return p


def hatch_backing() -> Part:
    p = box(HATCH_FRAME_W, HATCH_FRAME_H, HATCH_T + 1) - box(HATCH_W + 2, HATCH_H + 2, 20, z0=-1)
    for x, y in HATCH_BOLTS:
        p -= cyl(M4_CLEAR / 2, 50, x, y, -1)
        p -= hex_prism(M4_NUT_AF + 2 * TOL, M4_NUT_H, x, y, HATCH_T + 1 - M4_NUT_H)
    return p


def hatch_door() -> Part:
    """Modelled with the outer face on z=0 (print face down), inner side up."""
    dw, dh = HATCH_FRAME_W - 2, HATCH_FRAME_H - 2
    p = box(dw, dh, HATCH_T)
    # labyrinth ridge that drops between frame ridges A and B
    p += rect_ring(RIDGE_C, RIDGE_W, RIDGE_H - 1, HATCH_T)
    # magnet pockets in the inner face
    for x, y in MAGNETS:
        p -= cyl((MAGNET_D + 0.4) / 2, MAGNET_H + 0.2, x, y, HATCH_T - MAGNET_H - 0.2 + 0.001)
    # ESP32-CAM cradle: two slotted rails, board slides in, lens faces into the tote
    rail_len, rail_h = CAM_L + 4, 16.0
    for sx in (-1, 1):
        x = sx * (CAM_W / 2 + 1.5)
        rail = box(5, rail_len, rail_h, cx=x, z0=HATCH_T)
        slot = box(3.0, rail_len + 2, CAM_PCB_T + 0.5, cx=x - sx * 1.0, z0=HATCH_T + 11)
        p += rail - slot
    # end stop for the board
    p += box(CAM_W + 8, 3, rail_h, cy=-(rail_len / 2 + 1.5), z0=HATCH_T)
    # blind IR LED sockets (open toward the tote, closed to the outside so no
    # light gets in); leads run along a groove to the cable gland
    for x in (-32, 32):
        p += cyl(5, 12, x, 0, HATCH_T)
        p -= cyl((IR_LED_D + 0.2) / 2, HATCH_T + 12, x, 0, 1.5)
    # PG7 gland for the camera power cable
    p -= cyl(PG7_HOLE / 2, 30, 0, 28, -1)
    # grip tab on the outer face (z<0 side would need support, so put a recess instead)
    p -= box(40, 10, 1.6, cy=dh / 2 - 9, z0=-0.001)
    return p


# --------------------------------------------------------------------------
# Spray manifold + stand
# --------------------------------------------------------------------------
def male_barb(hose_id, length, z_top, rings=3):
    """Barb pointing down (-z) from z_top. Returns (solid, bore)."""
    r_shank = hose_id / 2 * 0.95
    r_ridge = hose_id / 2 * 1.15
    seg = length / rings
    p = cyl(r_shank, length, z=z_top - length)
    for i in range(rings):
        z_tip = z_top - length + i * seg
        p += Pos(0, 0, z_tip) * Cone(r_shank * 0.9, r_ridge, seg * 0.8,
                                     align=(Align.CENTER, Align.CENTER, Align.MIN))
    bore = cyl(hose_id / 2 * 0.6, length + 2, z=z_top - length - 1)
    return p, bore


def spray_spider() -> Part:
    """Use orientation: hub axis vertical, sprayers point up.
    Print it upside down (flat top on the bed) - see export orientation."""
    hub_h, hub_r = 30.0, 16.0
    arm_z = 20.0
    p = cyl(hub_r, hub_h)
    cavity = cyl(9, 18, z=6)
    bores = []
    for i in range(ARMS):
        a = 360 * i / ARMS
        arm = Pos(ARM_R / 2, 0, arm_z) * Rot(0, 90, 0) * Cylinder(ARM_OD / 2, ARM_R)
        boss = cyl(6.5, hub_h - (arm_z - ARM_OD / 2), ARM_R, 0, arm_z - ARM_OD / 2)
        # teardrop bore: apex toward -z (which is "up" when printed upside down)
        r = ARM_BORE / 2
        bore = Pos(ARM_R / 2 + 1, 0, arm_z) * Rot(0, 90, 0) * Cylinder(r, ARM_R + 2)
        bore += Pos(ARM_R / 2 + 1, 0, arm_z - r / math.sqrt(2)) * Rot(45, 0, 0) * Box(ARM_R + 2, r, r)
        socket = cyl(SPRAYER_BARB_D / 2, SPRAYER_SOCKET_DEPTH + 0.01, ARM_R, 0, hub_h - SPRAYER_SOCKET_DEPTH)
        drop = cyl(r, hub_h - SPRAYER_SOCKET_DEPTH - arm_z + 0.5, ARM_R, 0, arm_z)
        rot = Rot(0, 0, a)
        p += rot * (arm + boss)
        bores.append(rot * (bore + socket + drop))
    barb, barb_bore = male_barb(INLET_HOSE_ID, 25, 0.01)
    p += barb
    p -= cavity
    for b in bores:
        p -= b
    p -= barb_bore
    p -= cyl(INLET_HOSE_ID / 2 * 0.6, 8, z=-1)
    return p


def spider_stand() -> Part:
    """Modelled in use orientation; printed upside down (ring on the bed)."""
    ring_h = 10.0
    top = ring(46, INLET_HOSE_ID * 1.15 + 8, ring_h, z=STAND_H - ring_h)
    # 3 mm deep seat that locates the manifold hub (hub OD 32)
    top -= cyl(32.6 / 2, 3.01, z=STAND_H - 3)
    p = top
    for i in range(3):
        a = 120 * i
        x1, z1 = 17.0, STAND_H - ring_h / 2
        x0, z0 = STAND_FOOT_R, 4.0
        L = math.hypot(x1 - x0, z1 - z0)
        tilt = math.degrees(math.atan2(x1 - x0, z1 - z0))
        leg = Pos((x0 + x1) / 2, 0, (z0 + z1) / 2) * Rot(0, tilt, 0) * Box(10, 8, L)
        foot = cyl(9, 4, x0, 0, 0)
        p += Rot(0, 0, a) * (leg + foot)
    p -= cyl(200, 10, z=-10)  # flatten the floor contact
    return p


# --------------------------------------------------------------------------
# Electronics enclosure
# --------------------------------------------------------------------------
def enclosure_box() -> Part:
    ox, oy, oz = BOX_IN_X + 2 * BOX_WALL, BOX_IN_Y + 2 * BOX_WALL, BOX_IN_Z + BOX_WALL
    p = box(ox, oy, oz) - box(BOX_IN_X, BOX_IN_Y, BOX_IN_Z + 1, z0=BOX_WALL)
    # perfboard standoffs, board pushed toward -x end so modules fit at +x
    sx, sy = PERF_HOLE_SPACING
    bx = -BOX_IN_X / 2 + 50
    for dx in (-sx / 2, sx / 2):
        for dy in (-sy / 2, sy / 2):
            p += cyl(3.5, 6, bx + dx, dy, BOX_WALL)
            p -= cyl(M3_PILOT / 2, 10, bx + dx, dy, BOX_WALL + 0.5)
    # lid screw posts in the corners
    for cx in (-1, 1):
        for cy in (-1, 1):
            x, y = cx * (BOX_IN_X / 2 - 3.5), cy * (BOX_IN_Y / 2 - 3.5)
            p += cyl(4, BOX_IN_Z, x, y, BOX_WALL)
            p -= cyl(M3_PILOT / 2, 20, x, y, BOX_WALL + BOX_IN_Z - 15)
    # cable entries on the -x end wall (bottom when hung on the pole): 4x PG7 + DC jack
    zc = BOX_WALL + BOX_IN_Z / 2
    for y in (-36, -12, 12, 36):
        p -= Pos(-ox / 2, y, zc) * Rot(0, 90, 0) * Cylinder(PG7_HOLE / 2, 20)
    # DC barrel jack (panel mount, 11 mm) on the +x end
    p -= Pos(ox / 2, 0, zc) * Rot(0, 90, 0) * Cylinder(11.2 / 2, 20)
    # strap loops on both long walls: a 25 mm velcro strap threads through
    # each loop and round the tent pole behind the box
    for x in (-45, 45):
        for sy in (-1, 1):
            loop = box(34, 10, 20, cx=x, cy=sy * (oy / 2 + 4.0), z0=0)
            loop -= box(27, 3.5, 30, cx=x, cy=sy * (oy / 2 + 4.0), z0=-1)
            p += loop
    return p


def enclosure_lid() -> Part:
    ox, oy = BOX_IN_X + 2 * BOX_WALL, BOX_IN_Y + 2 * BOX_WALL
    p = box(ox, oy, 2.5)
    p += box(BOX_IN_X - 2 * TOL, BOX_IN_Y - 2 * TOL, 3, z0=2.5) - box(BOX_IN_X - 4, BOX_IN_Y - 4, 5, z0=2)
    for cx in (-1, 1):
        for cy in (-1, 1):
            x, y = cx * (BOX_IN_X / 2 - 3.5), cy * (BOX_IN_Y / 2 - 3.5)
            p -= cyl(3.4 / 2, 10, x, y, -1)
            p -= box(10, 10, 4, cx=x, cy=y, z0=2.5)  # clear the corner posts
    # vent slots
    for i in range(-5, 6):
        p -= box(3, 50, 10, cx=i * 9, z0=-1)
    return p


# --------------------------------------------------------------------------
# Load cell feet (optional)
# --------------------------------------------------------------------------
def loadcell_base() -> Part:
    s = LC_SIZE + 8
    p = box(s, s, 8)
    p -= box(LC_SIZE + 2 * TOL, LC_SIZE + 2 * TOL, 3, z0=5.001)   # outer frame seat
    p -= box(24, 14, 6, z0=2.001)                                  # centre beam flex gap
    p -= box(6, s, 3, cx=0, cy=s / 2, z0=5.001)                   # wire exit
    return p


def loadcell_cap() -> Part:
    p = box(LC_SIZE + 8, LC_SIZE + 8, 4)                           # wide pad under the board
    p += box(8, 8, 3, z0=4)                                        # presses on the centre beam only
    return p


# --------------------------------------------------------------------------
# Canopy camera mount
# --------------------------------------------------------------------------
def canopy_cam_mount() -> Part:
    """Snap clip for a vertical tent pole; the board sits face-out on a
    vertical plate (lens on the front of the board), header pins pass through
    two slots in the plate. Printed as modelled (clip axis vertical)."""
    t = 4.0
    clip = ring(TENT_POLE_D + 2 * t, TENT_POLE_D + 0.2, 20)
    clip -= box(TENT_POLE_D * 0.8, 20, 30, cx=0, cy=TENT_POLE_D / 2 + 6, z0=-1)
    arm = box(8, 26, 20, cy=-(TENT_POLE_D / 2 + t + 11))
    py = -(TENT_POLE_D / 2 + t + 24)          # plate centre (y)
    H = CAM_L + 6
    plate = box(CAM_W + 10, 4, H, cy=py)
    shelf = box(CAM_W + 10, 4, 3, cy=py - 4)  # board stands on this
    p = clip + arm + plate + shelf
    front = py - 2                              # plate front face
    for sx in (-1, 1):
        x = sx * (CAM_W / 2 + 2.25)
        wall = box(4.5, 5, H, cx=x, cy=front - 2.5)
        lip = box(2.5, 1.2, H, cx=sx * (CAM_W / 2 - 0.5), cy=front - CAM_PCB_T - 0.35 - 0.6)
        p += wall + lip
        # header pin clearance slots (rows are 22.86 mm apart)
        p -= box(3.2, 10, CAM_L, cx=sx * 11.43, cy=py, z0=3)
    return p


PARTS = {
    "lid_flange": (lid_flange, 1),
    "sensor_flange": (sensor_flange, 1),
    "backing_ring": (backing_ring, 2),
    "stem_collar": (stem_collar, 1),
    "hatch_frame": (hatch_frame, 1),
    "hatch_backing": (hatch_backing, 1),
    "hatch_door": (hatch_door, 1),
    "spray_spider": (spray_spider, 1),
    "spider_stand": (spider_stand, 1),
    "enclosure_box": (enclosure_box, 1),
    "enclosure_lid": (enclosure_lid, 1),
    "loadcell_base": (loadcell_base, 4),
    "loadcell_cap": (loadcell_cap, 4),
    "canopy_cam_mount": (canopy_cam_mount, 1),
}

# rotations applied before export so each STL is in its print orientation
PRINT_ROT = {
    "spray_spider": Rot(180, 0, 0),
    "spider_stand": Rot(180, 0, 0),
    "loadcell_cap": Rot(0, 0, 0),
}


def build_all():
    out = {}
    for name, (fn, qty) in PARTS.items():
        part = fn()
        part = PRINT_ROT.get(name, Rot(0, 0, 0)) * part
        bb = part.bounding_box()
        part = Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * part
        out[name] = (part, qty)
    return out


if __name__ == "__main__":
    (OUT / "stl").mkdir(parents=True, exist_ok=True)
    (OUT / "step").mkdir(parents=True, exist_ok=True)
    for name, (part, qty) in build_all().items():
        bb = part.bounding_box()
        export_stl(part, str(OUT / "stl" / f"{name}.stl"), tolerance=0.02, angular_tolerance=0.1)
        export_step(part, str(OUT / "step" / f"{name}.step"))
        print(f"{name:18s} x{qty}  {bb.size.X:6.1f} x {bb.size.Y:6.1f} x {bb.size.Z:6.1f} mm  "
              f"vol {part.volume/1000:7.1f} cm3")
