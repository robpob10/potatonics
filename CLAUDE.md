# CLAUDE.md

Potatonics grows one potato plant aeroponically indoors: roots and tubers in a
dark misted box, leaves in open air under an LED panel, an ESP32 keeping it
alive. A hobby project aimed at calories per square metre. V0 is deliberately
the simplest build that grows a plant.

The owner is Rob, a software engineer (Python, Rust, infrastructure) who rarely
writes code by hand. Do the implementation and explain decisions briefly.

## Standing rules

- Push straight to `main`, always. No branches, no pull requests.
- Never commit `esphome/secrets.yaml`. Only `secrets.yaml.example` is tracked;
  `secrets.yaml` is git-ignored.
- Keep Rob's full name (and email) out of the repo; it may be public.
- Say what has and hasn't been built, printed, compiled or grown wherever results
  are claimed. Label estimates as estimates.
- The plant must never go dry. The pump runs through the relay's normally-closed
  contact, so the ESP32 energises the relay only to *stop* the pump; a crash,
  reboot or brown-out leaves it running. Any firmware change must keep that
  logic on the chip.
- Every printed part must fit a 220 × 220 mm bed (Flashforge) and print without
  supports.
- The design was cut back repeatedly. Don't re-add dropped features (camera,
  hatch, pH/EC probes, temperature/air sensors, buzzer, fan, smart plug,
  auto-dosing) unless Rob asks.
- Ask Rob before buying anything, before changing the plant's light-schedule
  logic, and before re-adding a dropped feature.

## Repo map

Everything V0 needs is under `print-kit/`, `esphome/potatonics.yaml`,
`cad/v0_kit.py` and `docs/`. The rest is earlier design history: keep it, don't
extend it.

| Path | What it is |
| --- | --- |
| `README.md` | Overview, status, HTTP interface, phone alerts, regeneration commands |
| `docs/build-guide.md` | The V0 build guide: parts, printing, assembly, wiring, firmware, grow protocol, risks |
| `docs/bench-test.md` | Desk test of the controller and sensors before the box is wet, with a results table |
| `docs/design-notes.md` | Why each choice was made; sizing rules; ideas parked for later |
| `print-kit/` | The seven V0 STLs, `kit.png`, `PRINT_KIT.md` (parts, slicer settings, plant scale, lid holes) |
| `cad/v0_kit.py` | Builds the V0 print kit, including the plant scale and float bracket. Sets `STAND_H = 120`. Load-cell hole pattern is in the `LC_*` constants |
| `cad/render_v0.py` | Checks every V0 mesh (watertight, one body, fits 220 mm), checks cup/base clearance, draws `kit.png` and `renders/plant_scale.png` |
| `cad/potatonics.py` | Parametric parts library (build123d): manifold, stand, electronics box, ports, hatch |
| `cad/setup_scene.py` | Builds the V0 concept render scene (glTF) |
| `esphome/potatonics.yaml` | Controller firmware: mist cycle, plant scale, ntfy phone alerts, HTTP API |
| `esphome/secrets.yaml.example` | Wi-Fi, OTA, web auth and ntfy topic placeholders |
| `esphome/potato-cam-*.yaml` | ESP32-CAM firmware, not used in V0 |
| `cad/cube*.py`, `cad/assembly.py`, `cad/render.py`, `stl/`, `step/`, `viewer/` | Earlier designs (printed cabinet, tote) |

## Regenerating and building

```bash
pip install build123d trimesh matplotlib scipy networkx
cd cad
python v0_kit.py      # V0 print kit -> ../print-kit
python render_v0.py   # checks it, redraws kit.png and renders/plant_scale.png; must print ALL OK
```

```bash
pip install esphome==2026.11.1   # or: uv tool install --python 3.12 esphome==2026.11.1
cd esphome
cp secrets.yaml.example secrets.yaml   # fill it in, never commit
esphome config potatonics.yaml
esphome compile potatonics.yaml
esphome run potatonics.yaml            # compile + flash (USB first time, OTA after)
```

ESPHome needs Python 3.11+. The first compile downloads the ESP-IDF toolchain
from `dl.espressif.com`.
