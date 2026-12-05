# Potatonics

Growing potatoes indoors without soil: one plant, misted roots in a dark box,
leaves in open air under an LED lamp, run by an ESP32. A hobby project aimed at
calories per square metre, not profit.

![Potatonics V0: a black storage box with the plant growing out of its lid, under a lamp hung from a clothes rail; below, the box cut away to show the mister, roots and tubers](renders/setup.png)

## Status

**Design only. Nothing has been built, printed or grown yet.**

- The printed parts are generated from code, and each mesh is a closed solid that
  fits a 220 mm bed. None has been through a printer.
- The firmware compiles with ESPHome 2026.11.1. It has not been flashed or run
  on hardware.
- Yields, costs and timings in the docs are estimates from published trials and
  shop listings, not measurements.

## V0: the simplest build

V0 is deliberately rudimentary: a bought box with holes drilled in the lid.

| | |
| --- | --- |
| Root chamber | Really Useful Box 42 L, solid black (520 × 440 × 310 mm) |
| Growing method | Low-pressure aeroponics: 4 sprayers mist the roots for 60 s every 5 min |
| Canopy | Open air, under a 100 W white LED panel hung from a clothes rail |
| Control | ESP32 (ESPHome): fail-wet pump cycle, dead-pump and two-stage low-water alerts to your phone, plant scale |
| Lamp | Mechanical timer plug, 16 h on from 00:30 |
| By hand | pH, EC and solution temperature with a handheld pen; top up every 2–3 weeks |
| Printed | 7 parts, about 0.35 kg of PLA or PETG, roughly 14 hours |
| Budget | About £335 to build, about £45 of electricity per crop |
| Expected yield | 0.7–1.5 kg of potatoes per crop (14–16 weeks) |

Left out of V0 on purpose: camera, inspection hatch, pH/EC probes, temperature
sensors, auto-dosing, buzzer, smart plug.

The plant hangs from a load cell, so the ESP32 weighs it before every mist burst
and sends a weekly weigh-in to your phone. Late in the crop most of the gain is
tubers.

**Start here:**

1. [docs/build-guide.md](docs/build-guide.md): parts list with links, assembly,
   wiring, grow protocol, risks.
2. [print-kit/PRINT_KIT.md](print-kit/PRINT_KIT.md): the seven STLs, slicer
   settings, the plant scale and the lid drilling table.
3. [esphome/potatonics.yaml](esphome/potatonics.yaml): the controller firmware.

## What's in the repo

| Path | What |
| --- | --- |
| `docs/build-guide.md` | The full V0 build guide |
| `docs/bench-test.md` | Step-by-step desk test of the controller, relay, pump, sensors and alerts before the box is wet |
| `docs/design-notes.md` | Why the design is the way it is, and the ideas parked for later |
| `print-kit/` | V0 print files: mister manifold and stand, electronics box and lid, plant scale, float bracket |
| `esphome/potatonics.yaml` | Controller firmware (ESPHome) |
| `esphome/potato-cam-*.yaml` | ESP32-CAM firmware. Not used in V0 |
| `esphome/secrets.yaml.example` | Copy to `secrets.yaml` and fill in. `secrets.yaml` is git-ignored |
| `cad/v0_kit.py` | Builds the V0 print kit, including the plant scale and float bracket |
| `cad/render_v0.py` | Checks the V0 meshes and draws `print-kit/kit.png` and `renders/plant_scale.png` |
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
| `GET /sensor/<name>` | e.g. `/sensor/Plant%20weight`, `/sensor/Plant%20weight%20gain%20(24%20h)`, `/sensor/Mist%20flow` |
| `GET /binary_sensor/<name>` | `Pump%20fault`, `Water%20low`, `Water%20critical`, `Pump%20running` |
| `POST /button/<name>/press` | `Test%20phone%20alert`, `Zero%20plant%20scale`, `Calibrate%20plant%20scale`, `Restart%20controller` |
| `POST /number/<name>/set?value=N` | `Mist%20on%20time`, `Mist%20off%20time`, `Scale%20calibration%20weight` |
| `POST /select/Pump%20mode/set?option=...` | `Auto cycle`, `Continuous`, `Off (30 min maintenance)` |

Phone alerts go through the free ntfy app (set `ntfy_topic` in `secrets.yaml`):

- **Pump fault** (urgent): the pump is commanded on but the flow meter sees no flow.
- **Top up this week**: the upper float (about 4 cm, roughly 1–2 weeks left) has
  dropped. Repeated daily until you top up.
- **Top up now**: the lower float (about 2 cm, a few days left) has dropped.
  Repeated every 3 hours.
- **Weekly weigh-in**: plant weight and gain, Sundays at noon.

The lamp runs on a timer plug in V0. The light-schedule settings in the firmware
only act if you add a Shelly Plus Plug UK and set `lamp_plug_url`.

## Regenerating things

```bash
pip install build123d trimesh matplotlib scipy networkx
cd cad
python v0_kit.py          # V0 print kit -> ../print-kit
python render_v0.py       # checks it, redraws kit.png and renders/plant_scale.png
python potatonics.py      # tote parts -> ../stl, ../step
python cube.py            # earlier cabinet parts (clears and rewrites ../stl, ../step)
python render.py          # checks every STL, redraws ../renders/all_parts.png

pip install esphome
cd ../esphome && cp secrets.yaml.example secrets.yaml   # fill it in
esphome run potatonics.yaml
```

`v0_kit.py` exports the mister stand with `STAND_H = 120` (the library default
is 140, for deeper boxes).
