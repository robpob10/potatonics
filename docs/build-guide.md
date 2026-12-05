# Potatonics: single-plant aeroponic potato build

_V0 build guide, updated on 2026-12-02. Nothing here has been built or tested yet: yields, prices and timings are estimates._

## Overview

One potato plant grows aeroponically in your dark room. Its roots and tubers live in a **solid black 42 L Really Useful Box**, misted from below. The leaves grow in **open air above the lid**, under a hanging LED lamp. The black box and its lid keep the root chamber dark. This is V0, the simplest version that grows a plant: there is no camera and no hatch, and you check pH and nutrient strength by hand. A timer plug runs the lamp. An ESP32 runs the pump, weighs the plant, sends water and pump alerts to your phone, and exposes an HTTP API for the software you'll write later.

**Key design decisions**

- **Bought box, holes in the lid.** The plant sits over a 51 mm hole in the centre of the lid, held by a neoprene collar. Every cable goes through a cable gland in its own small hole. You print the mister manifold and its stand, the electronics box, the plant scale and a float bracket: about 0.35 kg of filament, and every part fits a 220 mm printer bed.
- **Weighs the plant.** The collar sits in a printed cup that hangs from a load cell, so the whole plant is weighed before every mist burst. Late in the crop most of the gain is tubers, so the weight chart is your tuber gauge.
- **Open canopy.** There's no cabinet above the box. The leaves stay dry and cool in open air, and the plant can grow to full size without pruning. The catch is that the dark room becomes the light-proof enclosure, so it has to stay dark during the plant's night.
- **Low-pressure aeroponics.** Four sprayers on a printed manifold mist the roots for 60 seconds every 5 minutes. The stolons and tubers hang in dark, humid air above about 10 cm of solution.
- **Fails wet.** The pump runs through the relay's normally-closed contact, so a controller crash leaves it running rather than drying the roots.
- **Top up every 2–3 weeks.** Two float switches send a phone alert when about 1–2 weeks of water are left, and an urgent one when only a few days are left. There's no buzzer or light on the box.
- **Your own software later.** There's no Home Assistant: the ESP32 exposes a plain HTTP API, and alerts reach your phone through the free ntfy app. The mains lamp runs on an ordinary timer plug, so there's no mains wiring in the build.

**Expected yield.** NASA's hydroponic trials got 1.8–2.8 kg of tubers per plant in 112 days. Plan for about 0.7–1.5 kg (roughly 500–1,150 kcal) over 14–16 weeks, and treat the first crop as a calibration run.

## Parts list

Budget about £335 in total. Prices are what Amazon UK and other shops charged in December 2026; several items only come in multi-packs, so you get spares.

| Item | Qty | Approx. price | Notes |
| --- | --- | --- | --- |
| Really Useful Box 42 L, solid black (42BKR, 520 × 440 × 310 mm) | 1 | £24 | The root chamber. Opaque black lid and sides, flat lid |
| PLA or PETG filament | 0.35 kg | | For the printed parts |
| Full-spectrum LED grow lamp, about 100 W: Mars Hydro TS 600 | 1 | £50 | White light, so the plant is easy to judge by eye. Its reflector hood keeps more of the light on the plant |
| Clothes rail with a bottom shelf (110 × 40 × 150 cm) and a pair of rope ratchet hangers | 1 + 1 pair | £26 | The box sits on the shelf and the lamp hangs from the top bar. The ratchets let you raise the lamp as the plant grows |
| Mechanical 24-hour timer plug | 1 | £7.50 | Runs the lamp |
| 12 V brushless pump (800 L/h), misting nozzles with a single 4/7 mm barb, 12 mm ID hose, hose clips | 1 set | £42 |  |
| YF-S201 flow sensor and two 12 mm barb to ½" BSP female hose tails | 1 + 2 | £18 | Dead-pump alarm |
| Vertical float switches, M10 stem (ZP4510 type) | 2 (5-pack) | £13 | Two-stage water alerts |
| 10 kg bar load cell (80 × 12.7 × 12.7 mm) with HX711 amplifier, plus 4 M4 or M5 × 16 mm screws to match its threads | 1 | £10 | The plant scale |
| ESP32 DevKit v1, relay module with NC contact, 12 V 5 A supply, barrel-jack screw adapter, 5 V buck converter | 1 each | £48 |  |
| Breadboard, jumper wires and resistors (e.g. an ELEGOO starter kit) | 1 | £14 |  |
| Handheld pH / EC / temperature pen (e.g. VIVOSUN 4-in-1) | 1 | £20 | For checking the solution by hand at each top-up |
| 2" neoprene collars, PG7 cable glands | 1 set | £17 |  |
| Two-part hydroponic nutrient (Canna Aqua Vega A+B), pH down, pH buffer sachets | 1 set | £31 |  |
| Certified seed potatoes, early variety | 1 bag | £7 |  |
| 51 mm hole saw, step drill | 1 each | £14 | If you don't have them |

## Printing

PLA is fine for one crop. PETG copes better with constant damp and nutrient salts, so reprint the spray spider in PETG if it cracks. Print `weigh_cup` and `weigh_base` in an opaque dark colour, because together they form the light trap round the plant; any colour works for the rest. Every part fits a 220 × 220 mm bed, and every file is already in its print orientation, so no supports are needed. Expect about 0.35 kg and roughly 14 hours of printing.

| Part | Qty | What it does |
| --- | --- | --- |
| `spray_spider` | 1 | Four-arm mister manifold |
| `spider_stand` | 1 | Holds the manifold 12 cm off the floor |
| `enclosure_box`, `enclosure_lid` | 1 each | Electronics box |
| `weigh_base` | 1 | Sits on the lid: light-trap ring round the plant hole, and the riser for the load cell's fixed end |
| `weigh_cup` | 1 | Holds the neoprene collar and hangs from the load cell's free end, so the whole plant is weighed |
| `float_bracket` | 1 | Stands on the box floor and holds the two float switches at about 2 and 4 cm |

![The seven printed parts for V0](images/print-kit.png)

**Slicer settings** (Orca-Flashforge or FlashPrint)

- 0.2 mm layers, 4 walls, 5 top and bottom layers, 20% gyroid infill.
- PLA: nozzle about 210 °C, bed about 60 °C. PETG: nozzle about 240 °C, bed about 75 °C, part fan 30–50%, and a thin layer of glue stick on the PEI plate so the PETG doesn't tear its coating off.
- Print the spray spider at **100% infill** so it holds water pressure, upside down as exported. Blow through every arm afterwards.

## Assembly

1. **Light-check the box.** In the dark room, put a bright torch inside, close the lid and look for any glow through the walls and lid.
2. **Drill the lid.** Cut a 51 mm hole in the centre with a hole saw for the plant. At one end, about 15 cm from the centre, drill four 12.5 mm holes in a row for the PG7 glands (pump, flow sensor and the two float switches). A step drill cuts the thin plastic cleanly without cracking it.
3. **Fit the glands.** Each gland clamps onto the lid with its own locknut underneath. Blank off any you're not using yet.
4. **Plumbing.** Fit the pump on the floor, then the flow sensor with a hose tail screwed into each end, then the stand and manifold, then the four nozzles. With the lid off, run the pump and check that the spray reaches the underside of the lid.
5. **Float switches.** Screw each float switch through a tab of the float bracket and lock it with its nuts. Each float should close (read "water present") when lifted; if one reads the wrong way round, slide its float off and refit it upside down. Stand the bracket on the floor beside the pump: the upper switch trips at about 4 cm of water, the lower at about 2 cm. Keep the pump intake below the lower one.
6. **Plant scale.** Assemble it off the lid. Screw the load cell's fixed end (the end its cable leaves from) onto the riser of `weigh_base`, driving the screws up through the two bores underneath; the arrow on the cell points down. Hang `weigh_cup` under the cell's free end with two screws driven up through the access holes in the base plate. Then stand the base on the lid with the cup centred over the plant hole, mark its four bolt holes, drill them and bolt it down with M4 bolts and washers (or use VHB tape and skip the holes). The cup must swing freely without touching the base anywhere. Run the cell's cable to the electronics box.
7. **Electronics.** Strap the electronics box to the outside of the storage box, with its cable entries underneath. Leave about 40 cm of slack in each cable inside the box so you can lift the lid off, and a drip loop outside below the electronics box.
8. **Lamp.** Stand the box on the clothes rail's bottom shelf. Clip the two rope ratchets to the top bar about 25 cm apart, and hook both onto the lamp's hanging ring so they form a V, which stops the lamp spinning. Set the lamp's underside about 30 cm above where the top leaves will be. Tie its cable to an upright so it can't droop onto the plant. Plug it into the timer plug and set 16 hours on, starting at 00:30, so the plant's night covers the 4–7 pm price peak.
9. **Wet and light test.** Fill to 10 cm and run the pump on Continuous for 24 hours, checking for drips. Then repeat the torch test from step 1 with everything fitted, looking for any glow round the cup and the glands. Tape any gap with black tape.
10. **Zero the scale.** Put an empty neoprene collar in the cup and press "Zero plant scale" on the dashboard. Then stand a known weight in the cup (a full 1 L bottle weighed on a kitchen scale is ideal), enter its weight as "Scale calibration weight" and press "Calibrate plant scale". Take it out again.
11. **Plant.** Wrap the rooted shoot in that collar (see Grow protocol) and push the collar into the cup, with two or three bare nodes hanging into the box. If the plant needs a stake, fix it to the cup, never to the rail or the box, or the stake carries some of the plant's weight.

## Electronics and automation

The ESP32 runs the mist cycle on its own and exposes everything over a small HTTP API. Whatever you build later can only watch and tune it, so if your software crashes, the plant carries on.

```mermaid
flowchart LR
  S["Sensors<br/>Flow meter on the pump line<br/>2 float switches: water level<br/>Load cell: plant weight"] --> E["ESP32 controller<br/>runs the mist cycle<br/>pump fault, water alerts<br/>local web dashboard"]
  E --> R["Pump stop relay<br/>pump on its NC contact"] --> P["12 V pump<br/>4 mist sprayers"]
  E -- Wi-Fi --> N["Your phone (ntfy app)<br/>pump fault, top up,<br/>weekly weigh-in"]
  E <-- Wi-Fi --> W["Your software (later)<br/>reads data over HTTP/SSE<br/>history, tuning"]
  T["Timer plug"] --> L["Lamp"]
```

If the ESP32 dies, the relay drops out and the pump keeps running (fails wet).

**Fails wet.** The pump is wired through the relay's normally-closed contact, and the ESP32 energises the relay only to *stop* the pump between mist bursts. A crash, reboot or brown-out drops the relay out, and the pump runs continuously, which roots tolerate fine. A separate flow meter confirms that water is actually moving, which catches a jammed or burnt-out pump.

**Wiring (ESP32 DevKit v1)**

| GPIO | Connects to | Note |
| --- | --- | --- |
| 26 | Relay IN (high-trigger) | Pump +12 V runs through the relay's COM and NC |
| 27 | YF-S201 signal | Powered at 5 V, so use a resistor divider down to 3.3 V (for example 1 k on top, 2 k below) |
| 25 | Upper float to GND (low-ish) | Closed = water present; open = low or a broken wire |
| 19 | Lower float to GND (critical) | Same logic: open = nearly empty or a broken wire |
| 16 / 17 | HX711 DT / SCK | HX711 VCC to 3.3 V. Load cell: red E+, black E−, white A−, green A+ (swap A− and A+ if the weight reads negative) |
| 33 | Optional: MOSFET gate for a 12/24 V strip lamp | Not used in V0 |
| 14 | Optional: MOSFET gate for a white inspection LED | Not used in V0 |

The 12 V 5 A supply feeds the pump through the relay. A 5 V buck converter feeds the ESP32 and the flow sensor. The mains supply and the lamp's timer plug stay outside the box, so only 12 V goes near the water.

**Firmware.** Copy `secrets.yaml.example` to `secrets.yaml`, fill in your Wi-Fi and a long random ntfy topic, and subscribe to that topic in the ntfy app. Leave `lamp_plug_url` empty, because the timer plug runs the lamp. Then flash `esphome/potatonics.yaml` to the controller, and press "Test phone alert" on the dashboard at potatonics.local. Before anything goes in the box, work through [the bench test](bench-test.md): it checks that the relay fails wet, then each sensor and alert. ESPHome generates firmware from config, so treat it as a stopgap you can later replace with your own firmware in C++, MicroPython or Rust (esp-rs). If you do, keep the fail-wet pump logic on the chip. The controller exposes the mist on and off times, a pump mode (Auto, Continuous, or Off, which reverts to Auto after 30 minutes), a fault-flow threshold, and the plant scale's zero and calibration. Its light-schedule settings only matter if you later swap the timer plug for a Shelly smart plug.

**Calibration.** The controller has no pH or EC probes. Calibrate the handheld pen's pH in the buffer sachets before first use and then monthly; its EC reading is factory-set, which is close enough for V0. The plant scale is zeroed and calibrated once, before planting (assembly step 10).

**Interface for your software.** It's plain HTTP with digest auth:

| Call | Returns or does |
| --- | --- |
| `GET /events` | Server-Sent Events stream of every state change: the easiest way to log everything |
| `GET /sensor/<name>` | One reading as JSON, e.g. `/sensor/Plant%20weight`, `/sensor/Mist%20flow` |
| `GET /binary_sensor/<name>` | `Pump%20fault`, `Water%20low, Water%20critical`, `Pump%20running` |
| `POST /button/<name>/press` | `Test%20phone%20alert`, `Zero%20plant%20scale`, `Calibrate%20plant%20scale` |
| `POST /number/<name>/set?value=N` | Change `Mist%20on%20time` or `Mist%20off%20time` |
| `POST /select/Pump%20mode/set?option=...` | `Auto cycle`, `Continuous` or `Off (30 min maintenance)` |

**Until then.** The controller runs the pump by itself and sends alerts to your phone through the free ntfy app: pump fault (urgent), top up this week (repeated daily while low), top up now (repeated every 3 hours while critical), and a weekly weigh-in every Sunday at noon. A natural first feature for your software is cheap-rate lighting: swap the timer plug for a Shelly Plus Plug UK, fetch the next day's half-hourly electricity prices, then set the lamp's on time so the plant's night covers the most expensive hours. Keep the light in one block, and move the start by no more than about 2 hours from one day to the next.

## Grow protocol

Expect about 14–16 weeks from chitting to harvest with an early variety. Set each stage's mist timings on the controller's dashboard (potatonics.local), and reach the EC target by dosing nutrient and checking with the handheld pen.

**Variety and seed.** Buy certified seed potatoes of an early variety such as Rocket, Swift or Charlotte. Earlies tuberise quickly and finish in about 14 weeks. The open canopy has no height limit, but a compact variety stays within the lamp's footprint. Don't use supermarket potatoes: they may be treated to stop sprouting and can carry disease.

**Start (weeks −4 to 0).** Chit the seed tubers in an egg box on a cool, bright windowsill until they have short, sturdy green sprouts. Pot one tuber in damp perlite under the grow light. When the shoots reach about 15 cm and have roots at their base, gently break off the strongest rooted shoot. Wash its roots, strip the leaves from the lower 5 cm, and wrap the stem in the neoprene collar. Two or three bare nodes should hang inside the chamber, because stolons and tubers grow from those nodes. Keep the mother tuber as a source of spare shoots.

**Stage targets**

| Stage | Weeks after transplant | Light | EC (mS/cm) | Mist on / off (s) | What to look for |
| --- | --- | --- | --- | --- | --- |
| 1 Rooting | 0–2 | 16 h at about 50% | 0.8 | 60 / 120 | White root tips in the chamber |
| 2 Stolon growth | 2–5 | 16–18 h at 100% | 1.4 | 45 / 180 | Fast leaf growth; many white stolons when you tilt the lid up |
| 3 Induction | 5–7 (2–3 weeks) | 11–12 h at 100%, total darkness the rest | 1.0–1.2 | 30 / 240 | Stolon tips hook and swell. Nights cool (14–16 °C) if possible |
| 4 Bulking | 7–14 | Step up 13 → 14 → 16 h over a week, at 100% | 1.6–1.8 | 30 / 180 | Tubers growing. Water use peaks |
| 5 Ripening | last 2 | 14 h | 1.0 | 30 / 300 | Foliage yellows and dies back |

These EC figures sit around the 1.2–1.7 mS/cm range that aeroponic potato research treats as normal. In that work, lower EC gave earlier tubers but less leafy growth ([Chang et al., 2011](https://agris.fao.org/search/ru/records/65df94b80f3e94b9e5da0f11)). Keep the pH at **5.8–6.2**. Check pH and EC with the pens at every top-up, and about once a week in between.

**Light: three phases.** Use long days to grow many stolons, then 2–3 weeks of short days to trigger tubers on them all at once, then long days again to fill them. In trials, long days early increased the number of stolon branches and potential tubers, while long days later gave bigger tubers ([Bintje study](https://library.wur.nl/ojs/index.php/njas/article/download/16693/16107/17814)). Short days cut stolon number but raised tubers per plant ([photoperiod trial](https://www.pakbs.org/pjbot/papers/1497348043.pdf)).

Rules for the light schedule:

- **Short-day phase:** run the light at full power, so the plant gets roughly the same total light per day.
- **Darkness:** keep the dark period completely dark, because a few minutes of light at night can cancel the tuber signal.
- **Coming out of short days:** ease back to long days over a week rather than jumping straight back.
- **Never** run 24 h light, and never switch the light off for days.
- **Variety matters:** varieties differ in how strongly they respond to day length, so treat the first crop as the experiment and log what you see when you tilt the lid up.

The schedule starts at 00:30 so most light falls on cheap overnight hours. For each phase, move the timer plug's pins (keep the 00:30 start and move the off time) and set the brightness by the lamp's height or dimmer.

**Lamp.** A full-spectrum white panel of about 100 W covers the canopy comfortably. Keep its underside about 30 cm above the top leaves, and pull it up on the ratchets as the plant grows. Hanging it low matters with an open canopy, because light that spreads past the plant is wasted. If the top leaves bleach or curl, raise it by 10 cm. The timer plug only switches the lamp on and off, so for the rooting stage hang it about 60 cm up, or turn it down if your lamp has a dimmer. The room itself must stay dark during the plant's night, because switching the room light on then can delay tubers. Pick the on time so the plant's night falls when nobody needs that room.

**Temperature.** Keep the solution and root chamber at 16–20 °C. NASA got its best potato yields at 16 °C, and warm root zones cut tuber set and invite root rot. A London flat in winter is close to ideal. Summer is the hard season. Check the solution temperature with the pen at each top-up.

**Reservoir.** About 10 cm of solution (roughly 15 L) lasts 2–4 weeks, less at peak. When your phone says "top up this week", top up with plain water within the week, then re-check EC. Replace all the solution every 2–3 weeks anyway, and clean the sprayers at each change, because salts slowly block them.

**Reading the plant scale.** The scale weighs the whole plant (leaves, stems, roots and tubers) just before each mist burst, when the roots have dripped for the same few minutes every time. For the first 6–8 weeks the gain is mostly leaves and roots. Once tubers set, most new weight goes into them, so a rising daily gain late in the crop is the tubers bulking; when it flattens off, they're close to done. Treat it as a trend, not an exact tuber weight: the scale can drift a few grams over months, and it can't be re-zeroed with the plant in. Read it from the dashboard, or from the weekly weigh-in on your phone. Picking tubers drops the weight, so note what you took.

**Harvest.** Aeroponics lets you pick in rounds. From about week 10, tilt the lid up at one end for a minute, take tubers larger than a hen's egg, and leave the small ones to keep growing. Harvest the rest when the foliage has died back. Discard any tuber with green skin, because the green marks solanine, which is toxic.

## Risks and troubleshooting

The one failure that kills the plant fast is a dry root chamber. Most of the automation exists to stop that.

| Risk | Sign | Guard or fix |
| --- | --- | --- |
| Pump stops | "Pump fault" alert: commanded on, no flow | The relay fails wet, so a controller crash leaves the pump running. The flow meter also catches a pump running dry. A power cut still stops everything: a 12 V mini UPS (~£25) gives hours of cover |
| Sprayer blocked | Dry patch on the roots; flow drops | Soak sprayers in vinegar at each solution change. Keep spares |
| Root rot | Brown, slimy, smelly roots | Keep the solution below 20 °C. Drain, wipe the box, cut off rotten roots, refill with fresh solution |
| Green tubers or algae | Green on tubers or the box walls | A light leak: redo the torch test, tape the gap. Never eat green tubers |
| Scale reading jumps | Plant weight changes by tens of grams with no reason | Something is touching the cup or the plant: a leaf on the rail, a stake, a cable, the cup rubbing on the base. Free it. A slow drift of a few grams over weeks is normal |
| pH drift | Pen readings drift, or disagree with the buffers | Recalibrate the pens monthly. Store the pH pen the way its instructions say: most need the tip kept wet |
| Leggy plant, no tubers by week 8 | Tall stems, no stolon tips | Lower the EC a step and try 12 h days for 2–3 weeks |
| Water and electricity |  | Only 12 V goes near the water. Keep the mains supply and the lamp's timer plug outside the box, use drip loops on every cable, and use an RCD-protected socket |
| Humidity in the flat | Condensation on windows | At peak the plant transpires up to a litre a day, all of it into the room. Ventilate the room |

**Running cost.** A 100 W lamp for 16 hours a day uses about 1.6 kWh a day, roughly 170 kWh over a crop. That's about £45 at the current price cap, and less on an overnight cheap rate. The pump adds a few percent.
