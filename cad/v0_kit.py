"""
Potatonics V0 print kit.

Builds every part V0 needs and writes the STLs (already in print orientation)
to ../print-kit, plus a contact sheet ../print-kit/kit.png and a cut-away of
the plant scale ../renders/plant_scale.png.

Parts (print qty):
  spray_spider   x1  four-arm mister manifold (from potatonics.py)
  spider_stand   x1  holds the manifold 12 cm off the floor
  enclosure_box  x1  electronics box
  enclosure_lid  x1
  weigh_base     x1  sits on the box lid: light-trap ring round the plant hole
                     plus the riser for the load cell's fixed end
  weigh_cup      x1  holds the 2" neoprene collar; hangs from the load cell's
                     free end, so the whole plant is weighed
  float_bracket  x1  stands on the box floor, holds the two float switches

Plant scale, side view (lid top at z = 0, plant hole on the left):

            cup + arm (hangs on the cell)        load cell 80 x 12.7 x 12.7
        |  ___________________ ======================================
        | |  collar  |  arm   |  free end           fixed end |riser|
        |_|__________|________|                               |     |
     skirt  wall  cup                                         |     |
     ____|___|_____|______________________________________ ___|_____|___
     plate (weigh_base) bolted on the lid ...............................
     ======lid====|  hole  |=============================================

Light has to pass under the skirt, up over the fixed ring wall, down past the
cup and under its rim before it reaches the hole, so print the cup and base in
an opaque dark filament (or tape any glow). The cup never touches the base:
3 mm gaps round the sides and 1.5 mm under the cup. Keep leaves, stakes and
cables off the base and the box, or they carry some of the plant's weight.

Units mm. Run: python v0_kit.py
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import potatonics as pp  # noqa: E402
from build123d import Align, Box, Pos, Rot, export_stl  # noqa: E402

pp.STAND_H = 120.0          # manifold 12 cm off the floor in the 42 L box
cyl, box, ring = pp.cyl, pp.box, pp.ring

# ---------------------------------------------------------------- load cell
LC_L, LC_W = 80.0, 12.7     # common 5 / 10 kg aluminium bar cell
LC_HOLE_EDGE = 5.0          # hole centre from each end
LC_HOLE_PITCH = 15.0        # two holes per end
LC_SCREW_CLR = 5.5          # clears M4 or M5 (cells vary: M4 one end, M5 the other)
LC_X0 = 40.0                # free end of the cell, from the plant-hole centre
LC_Z0 = 35.0                # underside of the cell

# ---------------------------------------------------------------- cup + trap
CUP_ID = 50.0               # 2" neoprene collar, lightly squeezed
CUP_WALL = 3.0
CUP_Z0 = 4.5                # 1.5 mm above the base plate
CUP_TOP = LC_Z0
SEAT_ID = 38.0              # collar seat; roots pass through this
PLATE_T = 3.0
PLATE_HOLE_D = 54.0         # at least the 51 mm lid hole
WALL_ID, WALL_OD, WALL_TOP = 62.0, 68.0, 14.0
SKIRT_ID, SKIRT_OD, SKIRT_Z0 = 74.0, 78.0, 6.0
FLANGE_T = 4.0
ARM_W, ARM_T = 16.0, 6.0
PLATE_R = 46.0
LID_BOLT_D = 4.5            # M4 through the lid (or use VHB tape and skip)

# ---------------------------------------------------------------- floats
FLOAT_THREAD_D = 10.5       # ZP4510 type, M10 stem
FLOAT_TABS = [(-17.0, 45.0), (17.0, 65.0)]   # (x, tab top z): switch points ~2 and ~4 cm


def lc_holes(end):
    """x positions of the cell's two holes at its free or fixed end."""
    if end == "free":
        a = LC_X0 + LC_HOLE_EDGE
    else:
        a = LC_X0 + LC_L - LC_HOLE_EDGE - LC_HOLE_PITCH
    return (a, a + LC_HOLE_PITCH)


def weigh_base():
    fixed = lc_holes("fixed")
    rx0, rx1 = LC_X0 + LC_L - 25.0, LC_X0 + LC_L
    # plate: disc round the hole plus a strap out to the riser
    p = cyl(PLATE_R, PLATE_T)
    p += box(rx1 + 6.0, 30.0, PLATE_T, cx=(rx1 + 6.0) / 2)
    p += box(rx1 - rx0 + 12.0, 44.0, PLATE_T, cx=(rx0 + rx1) / 2)
    p -= cyl(PLATE_HOLE_D / 2, PLATE_T + 1, z=-0.5)
    # fixed light-trap wall
    p += ring(WALL_OD, WALL_ID, WALL_TOP)
    # riser under the cell's fixed end
    p += box(rx1 - rx0, 20.0, LC_Z0, cx=(rx0 + rx1) / 2)
    for x in fixed:
        p -= cyl(LC_SCREW_CLR / 2, LC_Z0 + 1, x=x, z=-0.5)
        p -= cyl(5.5, LC_Z0 - 8.0, x=x, z=-0.5)        # screwdriver bore from below
    # access holes for the free-end screws (driven before fitting to the lid)
    for x in lc_holes("free"):
        p -= cyl(5.5, PLATE_T + 1, x=x, z=-0.5)
    # lid bolts
    for x, y in [(-34.0, 30.0), (-34.0, -30.0), (rx0 + 4.0, 17.0), (rx1 - 4.0, -17.0)]:
        p -= cyl(LID_BOLT_D / 2, PLATE_T + 1, x=x, y=y, z=-0.5)
    return p


def weigh_cup():
    r_in = CUP_ID / 2
    r_out = r_in + CUP_WALL
    p = ring(2 * r_out, CUP_ID, CUP_TOP - CUP_Z0, z=CUP_Z0)
    # collar seat: flat 2 mm ring, then a 45 degree cone so it prints upside down
    from build123d import Cone
    cone_h = r_in - SEAT_ID / 2
    seat = cyl(r_in + 0.5, 2.0 + cone_h, z=CUP_Z0)
    seat -= cyl(SEAT_ID / 2, 2.6, z=CUP_Z0 - 0.5)
    seat -= Pos(0, 0, CUP_Z0 + 2.0) * Cone(SEAT_ID / 2, r_in + 0.01, cone_h + 0.01,
                                         align=(Align.CENTER, Align.CENTER, Align.MIN))
    p += seat
    # top flange and outer skirt
    p += ring(SKIRT_OD, 2 * r_out - 0.2, FLANGE_T, z=CUP_TOP - FLANGE_T)
    p += ring(SKIRT_OD, SKIRT_ID, CUP_TOP - SKIRT_Z0, z=SKIRT_Z0)
    # arm out to the cell's free end
    free = lc_holes("free")
    x0, x1 = r_out - 1.0, free[1] + 7.0
    p += box(x1 - x0, ARM_W, ARM_T, cx=(x0 + x1) / 2, z0=CUP_TOP - ARM_T)
    for x in free:
        p -= cyl(LC_SCREW_CLR / 2, ARM_T + 1, x=x, z=CUP_TOP - ARM_T - 0.5)
    return p


def float_bracket():
    p = box(90.0, 50.0, 3.0)                       # foot on the box floor
    p += box(80.0, 4.0, 72.0, cy=-23.0)            # upright at the back
    for x, z in FLOAT_TABS:
        tab = box(34.0, 26.0, 4.0, cx=x, cy=-8.0, z0=z - 4.0)
        # gussets on the outer edges, leaving 26 mm for the float to hang
        tab += box(4.0, 22.0, 12.0, cx=x - 15.0, cy=-10.0, z0=z - 16.0)
        tab += box(4.0, 22.0, 12.0, cx=x + 15.0, cy=-10.0, z0=z - 16.0)
        p += tab
        p -= cyl(FLOAT_THREAD_D / 2, 6.0, x=x, y=-6.0, z=z - 5.0)
    # cable tie slots in the upright
    for x in (-36.0, 0.0, 36.0):
        p -= box(4.0, 6.0, 8.0, cx=x, cy=-23.0, z0=60.0)
    return p


KIT = {
    "spray_spider": (pp.spray_spider, 1, Rot(180, 0, 0)),
    "spider_stand": (pp.spider_stand, 1, Rot(180, 0, 0)),
    "enclosure_box": (pp.enclosure_box, 1, Rot(0, 0, 0)),
    "enclosure_lid": (pp.enclosure_lid, 1, Rot(0, 0, 0)),
    "weigh_base": (weigh_base, 1, Rot(0, 0, 0)),
    "weigh_cup": (weigh_cup, 1, Rot(180, 0, 0)),
    "float_bracket": (float_bracket, 1, Rot(90, 0, 0)),
}


def build():
    out = {}
    for name, (fn, qty, rot) in KIT.items():
        part = rot * fn()
        bb = part.bounding_box()
        out[name] = (Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * part, qty)
    return out


if __name__ == "__main__":
    kit = HERE.parent / "print-kit"
    kit.mkdir(exist_ok=True)
    total = 0.0
    for name, (part, qty) in build().items():
        bb = part.bounding_box()
        export_stl(part, str(kit / f"{name}.stl"), tolerance=0.02, angular_tolerance=0.1)
        grams = part.volume / 1000 * 1.24 * 0.55 * qty   # PLA, ~55% of solid with 4 walls + 20% infill
        total += grams
        print(f"{name:14s} x{qty}  {bb.size.X:6.1f} x {bb.size.Y:6.1f} x {bb.size.Z:6.1f} mm  ~{grams:4.0f} g")
    print(f"total ~{total:.0f} g")
