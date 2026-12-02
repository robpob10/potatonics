# Potatonics V0: print kit

V0 is the simplest build that grows a plant: a **Really Useful Box 42 L, solid
black** (42BKR, external 520 × 440 × 310 mm, internal 405 × 365 × 280 mm) with
plain holes in its flat lid. There is no camera and no hatch; you tilt the lid up
to look at the roots. Every part fits a 220 × 220 mm bed (Flashforge Adventurer
5M / 5M Pro / AD5X).

## Parts

| File | Qty | What it does | Approx. |
| --- | --- | --- | --- |
| `spray_spider.stl` | 1 | 4-arm mister manifold | 45 g |
| `spider_stand.stl` | 1 | Holds the manifold 12 cm off the floor | 30 g |
| `enclosure_box.stl` | 1 | Electronics box | 140 g |
| `enclosure_lid.stl` | 1 | Electronics box lid | 55 g |

Total: about 0.25 kg of PETG and roughly 10 hours of printing. Any small plastic
project box can stand in for the electronics box, which leaves two parts.

`spider_stand.stl` here is exported with `STAND_H = 120`; the default in
`cad/potatonics.py` is 140 for deeper boxes. The optional camera hatch from
earlier versions is still in `stl/` (`hatch_frame`, `hatch_backing`, `hatch_door`).

## Print settings (Orca-Flashforge / FlashPrint)

- PETG, any colour: nothing printed has to block light in V0.
- 0.2 mm layers, 4 walls, 5 top/bottom layers, 20% gyroid infill.
- Nozzle about 240 °C, bed about 75 °C, part fan 30–50%.
- Wipe a thin layer of glue stick on the PEI plate. PETG can bond so well to bare
  PEI that it tears the coating off.
- `spray_spider`: **100% infill** so it holds water pressure; print as exported
  (upside down, flat top on the bed). Blow through every arm after printing.
- Every STL is already in its print orientation: no supports needed.

## Holes in the lid

Measure from the lid's centre. Use a step drill for the gland holes: it cuts
thin polypropylene cleanly without cracking it.

| Hole | Size | Where | For |
| --- | --- | --- | --- |
| Plant | 51 mm (2" hole saw) | Centre of the lid | The 2" neoprene collar, pushed straight in |
| 5 × PG7 | 12.5 mm | One end, in a row about 15 cm from centre | 2 temperature probes, pump, flow sensor, float switch |

Each gland clamps onto the lid with its own locknut. Put the locknut on the
underside, and fit any unused gland with a blanking plug.

## Buy

- Really Useful Box 42 L, solid black, with lid
- 2" (51 mm) neoprene collar
- Cable glands: 5 × PG7
- Handheld pH and EC pens, for checking the solution at each top-up
- 4 × micro sprayers with 4/7 mm barbs, 12 mm (½") hose, small pump
- Black foil tape, for any light leak
- Tools: 51 mm hole saw, step drill

## Light test

Before planting, put a bright torch inside the closed box in a dark room and look
for any glow, especially round the collar and the gland holes. Tape any gap with
black foil tape.
