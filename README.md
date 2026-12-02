# Potatonics

Growing potatoes indoors without soil: one plant, misted roots in a dark box,
leaves in open air under an LED lamp, run by an ESP32. A hobby project aimed at
calories per square metre, not profit.

![Potatonics V0: a black storage box with the plant growing out of its lid, under a lamp hung from a clothes rail; below, the box cut away to show the mister, roots and tubers](renders/setup.png)

## Status

**Design only. Nothing has been built, printed or grown yet.**

- The printed parts are generated from code, and each mesh is a closed solid that
  fits a 220 mm bed. None has been through a printer.
- The firmware passes `esphome config`. It has not been compiled or flashed.
- Yields, costs and timings in the docs are estimates from published trials and
  shop listings, not measurements.

## V0: the simplest build

V0 is deliberately rudimentary: a bought box with holes drilled in the lid.

| | |
| --- | --- |
| Root chamber | Really Useful Box 42 L, solid black (520 × 440 × 310 mm) |
| Growing method | Low-pressure aeroponics: 4 sprayers mist the roots for 60 s every 5 min |
| Canopy | Open air, under a 100 W white LED panel hung from a clothes rail |
| Control | ESP32 (ESPHome): fail-wet pump cycle, lamp schedule via a smart plug, two-stage low-water alarm |
| By hand | pH and EC with handheld pens; top up every 2–3 weeks |
| Printed | 4 parts, about 0.25 kg of PETG, roughly 10 hours |
| Budget | About £320 to build, about £45 of electricity per crop |
| Expected yield | 0.7–1.5 kg of potatoes per crop (14–16 weeks) |

Left out of V0 on purpose: camera, inspection hatch, pH/EC probes, auto-dosing.

**Start here:**

1. [docs/build-guide.md](docs/build-guide.md): parts list with links, assembly,
   wiring, grow protocol, risks.
2. [print-kit/PRINT_KIT.md](print-kit/PRINT_KIT.md): the four STLs, slicer
   settings and the lid drilling table.
3. [esphome/potatonics.yaml](esphome/potatonics.yaml): the controller firmware.

## What's in the repo

| Path | What |
| --- | --- |
| `docs/build-guide.md` | The full V0 build guide |
| `docs/design-notes.md` | Why the design is the way it is, and the ideas parked for later |
| `print-kit/` | V0 print files: mister manifold, its stand, electronics box and lid |
| `esphome/potatonics.yaml` | Controller firmware (ESPHome) |
| `esphome/potato-cam-*.yaml` | ESP32-CAM firmware. Not used in V0 |
| `esphome/secrets.yaml.example` | Copy to `secrets.yaml` and fill in. `secrets.yaml` is git-ignored |
| `cad/potatonics.py` | Parametric parts library (build123d): manifold, stand, electronics box, ports, hatch |
| `cad/setup_scene.py` | Builds the V0 concept render scene |
| `cad/cube.py`, `cad/cube_assembly.py` | Earlier design: a fully printed 50 × 50 × 100 cm cabinet (113 parts) |
| `cad/assembly.py`, `cad/render.py` | Earlier tote assembly; STL checker and preview sheet |
| `stl/`, `step/` | Every generated part, including the earlier cabinet and the optional hatch and ports |
| `renders/` | Renders and glTF models |
| `viewer/` | Three.js viewer for the earlier cabinet design |

## Interface for your own software

The ESP32 runs the plant by itself. Anything else only reads data and changes
settings, so if that software crashes, the plant carries on.

Controller (`http://potatonics.local`, HTTP digest auth):

| Call | What |
| --- | --- |
| `GET /events` | Server-Sent Events stream of every state change |
| `GET /sensor/<name>` | e.g. `/sensor/Solution%20temperature`, `/sensor/Mist%20flow` |
| `GET /binary_sensor/<name>` | `Pump%20fault`, `Water%20low`, `Water%20critical`, `Pump%20running` |
| `POST /button/<name>/press` | `Mute%20water%20alarm`, `Test%20water%20alarm`, `Restart%20controller` |
| `POST /number/<name>/set?value=N` | `Mist%20on%20time`, `Mist%20off%20time`, `Light%20on%20at%20(hour)`, `Photoperiod` |
| `POST /select/Pump%20mode/set?option=...` | `Auto cycle`, `Continuous`, `Off (30 min maintenance)` |

The mains lamp is switched over Wi-Fi by a Shelly Plus Plug UK: set
`lamp_plug_url` in the firmware's substitutions to the plug's fixed address.

Water alarm: two float switches. When the upper one (about 4 cm, roughly 1–2
weeks left) drops, the front LED flashes slowly and the buzzer chirps every 2
hours. When the lower one (about 2 cm, a few days left) drops, the LED flashes
fast and it beeps every 10 minutes. There are no beeps during quiet hours
(22:00–08:00 by default). A short press of the front button mutes the beeps
until the next refill; hold it for 2 s to test.

## Regenerating things

```bash
pip install build123d trimesh matplotlib scipy networkx
cd cad
python potatonics.py      # tote parts -> ../stl, ../step
python cube.py            # earlier cabinet parts (clears and rewrites ../stl, ../step)
python render.py          # checks every STL, redraws ../renders/all_parts.png

pip install esphome
cd ../esphome && cp secrets.yaml.example secrets.yaml   # fill it in
esphome run potatonics.yaml
```

The V0 mister stand in `print-kit/` is exported with `STAND_H = 120` (the
library default is 140, for deeper boxes).
