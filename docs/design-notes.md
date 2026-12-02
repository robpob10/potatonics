# Design notes

How the design got to V0, the reasoning behind each choice, and the ideas parked
for later. Figures here are estimates, not measurements: nothing has been built
or grown yet.

## Goal

Grow potatoes indoors in a flat, in a room that can be kept dark, as a hobby
build with the software written later by hand. Potatoes were chosen for calorie
density. The long-term idea is a "fire and forget" unit that needs attention only
at planting and harvest, and that can be repeated to grow more.

## How the design evolved

1. **Tote and tent.** A storage tote as the root chamber inside a grow tent, with
   printed ports, a hatch and a camera.
2. **Fully printed cabinet, 50 × 50 × 100 cm.** 113 printed parts, about 12 kg of
   PETG and about 480 hours of printing, lined with mirror film and lit by
   red/blue LED strips. Still in `cad/cube.py` and `viewer/`. Dropped because the
   66 cm grow section was about twice the height a compact potato needs, and the
   print time was enormous.
3. **Open canopy.** Only the roots need a box. Leaving the leaves in open air cut
   the printing to a few fittings, removed the height limit and keeps the leaves
   dry. The cost is that some light spills past the plant, and the room itself
   has to stay dark during the plant's night.
4. **Bought box.** A 220 mm printer bed can't print a 50 cm box in one or two
   pieces, so the root chamber became a bought Really Useful Box 42 L in solid
   black, chosen for its opaque lid and flat lid panel.
5. **V0.** Plain holes in the lid, no hatch, no camera, no pH/EC probes. Four
   printed parts.

## Why each choice

- **Aeroponics rather than a nutrient bath.** Tubers are swollen stems. They need
  dark, humid air and rot if they sit submerged. Misting keeps them in air.
- **Fail-wet pump.** The pump is on the relay's normally-closed contact and the
  ESP32 energises the relay only to stop it. A crash leaves the pump running.
  Dry roots are the one failure that kills the plant quickly.
- **One long night.** A potato times tuber formation by its longest unbroken dark
  period. Light in the night, even briefly, can cancel the signal. Never run 24 h
  light, and never leave the light off for days.
- **Three light phases.** Long days (16–18 h) to grow stolons, 2–3 weeks of short
  days (11–12 h) to trigger tubers, then back up to 16 h to fill them.
- **White panel rather than red/blue strips.** The LED strips found don't state
  their efficiency, while a panel does, and white light makes the plant easy to
  judge by eye.
- **Lamp about 30 cm above the leaves.** With no reflective walls, light that
  spreads past the plant is wasted, so the lamp hangs low and is raised as the
  plant grows.
- **Timer plug for the lamp.** Keeps all mains wiring out of the build, and costs
  £7.50 instead of £19 for a Shelly smart plug. The firmware can still drive a
  Shelly later, for cheap-rate lighting.
- **Two float switches, alerts on the phone.** One warns with about 1–2 weeks of
  water left, the other with a few days left. A cut cable reads as low water, so
  it can't fail silently. The early buzzer, LED and mute button were dropped in
  favour of ntfy alerts that repeat while the water stays low.
- **Flow meter kept.** It is the only thing that notices a dead or dry-running
  pump, which is the one failure that kills the plant within hours.
- **Plant scale.** The collar sits in a cup that hangs from one bar load cell, so
  the ESP32 weighs the whole plant. Weighing the whole box was rejected: the
  15 L of water changes by kilos between top-ups and swamps the tubers. The plant
  is weighed just before each mist burst, so the water clinging to the roots is
  about the same each time. A light trap (skirt, ring wall, cup) keeps the root
  chamber dark without the cup touching anything.
- **No temperature or air sensors.** The handheld pen reads solution
  temperature, and nothing in V0 acted on the air sensor.
- **Handheld pH and EC pens.** Saves about £65 and two cables over fixed probes.
  The price is no logged history of pH or EC.

## Sizing rules of thumb

- Yield follows lit floor area. Plastic and print time follow wall area. Make a
  box wide rather than tall.
- One plant spreads to about 50–60 cm. Height needed is about 10 cm of solution,
  25–30 cm of root air and 30–35 cm of canopy plus the light gap.
- Estimated yield per crop: 30 × 30 cm about 0.3–0.6 kg; 50 × 50 cm about
  0.7–1.5 kg; 60 × 60 cm about 1–2 kg.
- Two plants in the 42 L box would give only about 10–30% more than one, because
  they share the same root space and the same light. For two plants, use the
  64 L box (71 × 44 cm) or two boxes.
- At garage scale the electricity costs far more than the potatoes are worth
  (very roughly £30–60 per kg). Commercial aeroponic potato growing is for seed
  minitubers, not food.

## Parked for later

- **Agile-tariff lighting.** Each afternoon, fetch the next day's half-hourly
  prices and set "Light on at" so the plant's night covers the most expensive
  hours. Keep the light in one block and move the start by no more than about 2
  hours a day. Scattering the cheapest slots through the day would break the
  long night.
- **Reflector screen.** Two or three panels of white foam board or diamond Mylar
  around the open sides, front left open for airflow. A white corner does much of
  the same job for free. Glass mirrors are worse than Mylar.
- **Camera hatch.** A light-tight magnetic hatch with an ESP32-CAM and IR LEDs
  for watching the roots. The parts are in `stl/` and the firmware in `esphome/`.
- **pH/EC probes and auto-dosing.** DFRobot probes on an ADS1115 with a signal
  isolator, then three peristaltic pumps for nutrient A, nutrient B and pH down.
- **Next crop from cuttings.** Potato stem cuttings root in 1–2 weeks, which
  avoids the 1–3 month dormancy of freshly harvested tubers.
- **Clay tuber tray.** NASA's trials used a thin layer of calcined clay around
  the stolons. Worth testing if tubers are slow to form.
- **Stackable units.** A hub (shared tank, dosing, mains top-up, one set of
  probes) feeding root boxes through a spine of feed, drain, power and data, each
  box topped up by a float valve and running its own mister.
- **Shelf rack.** A 120 × 60 × 180 cm steel rack with a hub on the bottom shelf
  and two grow tiers of two plants each, each lamp hung under the shelf above.
- **Light mast.** A pole bolted to the outside corner of a 50 cm root cube, with
  the lamp on a sliding arm, as a self-contained alternative to the clothes rail.
  Concept render in `renders/mast_cube.png`.
- **Desk pod.** A 21 cm root tub with a lid, printable in two pieces, for very
  roughly 150–300 g of potatoes per crop.
