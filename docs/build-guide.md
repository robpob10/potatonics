# Potato Pod — single-plant aeroponic potato build

_V0 build guide, exported on 2026-12-02. Nothing here has been built or tested yet: yields, prices and timings are estimates._

## Overview

One potato plant grows aeroponically in your dark room. Its roots and tubers live in a **solid black 42 L Really Useful Box**, misted from below. The leaves grow in **open air above the lid**, under a hanging LED lamp. The black box and its lid keep the root chamber dark. This is V0, the simplest version that grows a plant: there is no camera and no hatch, and you check pH and nutrient strength by hand. An ESP32 runs the pump, the lamp schedule and a water alarm by itself, and exposes an HTTP API for the software you'll write later.

**Key design decisions**

- **Bought box, holes in the lid.** The plant goes into a 51 mm hole in the centre of the lid, held by a neoprene collar. Every cable goes through a cable gland in its own small hole. You print only the mister manifold, its stand and the electronics box: about 0.25 kg of PETG, and every part fits a 220 mm printer bed.
- **Open canopy.** There's no cabinet above the box. The leaves stay dry and cool in open air, and the plant can grow to full size without pruning. The catch is that the dark room becomes the light-proof enclosure, so it has to stay dark during the plant's night.
- **Low-pressure aeroponics.** Four sprayers on a printed manifold mist the roots for 60 seconds every 5 minutes. The stolons and tubers hang in dark, humid air above about 10 cm of solution.
- **Fails wet.** The pump runs through the relay's normally-closed contact, so a controller crash leaves it running rather than drying the roots.
- **Top up every 2–3 weeks.** Two float switches drive a warning that flashes and beeps when about 1–2 weeks of water are left, and more urgently when only a few days are left.
- **Your own software later.** There's no Home Assistant: the ESP32 exposes a plain HTTP API, and the mains lamp is switched over Wi-Fi by a smart plug, so there's no mains wiring in the build.

**Expected yield.** NASA's hydroponic trials got 1.8–2.8 kg of tubers per plant in 112 days. Plan for about 0.7–1.5 kg (roughly 500–1,150 kcal) over 14–16 weeks, and treat the first crop as a calibration run.

## Parts list

Budget about £320 in total. Prices are approximate.

| Item | Qty | Approx. price | Notes |
| --- | --- | --- | --- |
| [Really Useful Box 42 L, solid black](https://www.staples.co.uk/office-supplies-and-stationery/office-basics-and-stationery/storage-boxes/really-useful-42l-recycled-plastic-storage-box-black-42black-r/) (42BKR, 520 × 440 × 310 mm) | 1 | £15–45 | The root chamber. Opaque black lid and sides, flat lid. Price varies a lot by seller |
| Black PETG filament | 0.25 kg | £5 | For the printed parts |
| Full-spectrum LED grow lamp, about 100 W: [Mars Hydro TS 600](https://marshydroled.co.uk/collections/led-grow-light/) | 1 | £55 | White light, so the plant is easy to judge by eye. Its reflector hood keeps more of the light on the plant |
| Clothes rail about 80 cm wide and 150 cm tall (e.g. [Habitat Arnie](https://www.argos.co.uk/product/7145243), rated for 20 kg) and a pair of [rope ratchet hangers](https://www.growell.co.uk/products/exolux-pro-rope-ratchet-heavy-duty-hangers) | 1 + 1 pair | £35 | The rail stands over the box and the lamp hangs from its top bar. The ratchets let you raise the lamp as the plant grows |
| Smart plug with a local HTTP API (Shelly Plus Plug UK) | 1 | £22 | The ESP32 switches the lamp through it |
| 12 V brushless pump (600–800 L/h), 4 micro-sprayers, ½" hose, jubilee clips | 1 set | £30 |  |
| YF-S201 flow sensor, two-level float switch, piezo buzzer, amber 5 mm LED, push button | 1 each | £18 | Dead-pump alarm and two-stage water alarm |
| ESP32 DevKit v1, relay module with NC contact, 12 V 5 A supply, 5 V buck converter | 1 each | £35 |  |
| Handheld pH and EC pens (a budget pair, e.g. VIVOSUN pH & TDS meter combo) | 1 set | £23 | For checking the solution by hand at each top-up. A single combined pen such as the Aqua Master P110 Pro is about £70 and holds calibration better |
| DS18B20 waterproof temperature probes, SHT31 air sensor | 2 + 1 | £15 | Solution and root-chamber temperature; air by the canopy |
| 2" neoprene collar, cable glands (5 × PG7), black foil tape | 1 set | £10 |  |
| Two-part hydroponic nutrient, pH down, pH 4.00 / 7.00 buffers, 1.413 mS/cm EC standard | 1 set | £40 |  |
| Certified seed potatoes, early variety | 1 bag | £5 |  |

## Printing

Print in PETG, which copes with constant damp and nutrient salts. Any colour works, because nothing printed has to block light. Every part fits a 220 × 220 mm bed, and every file is already in its print orientation, so no supports are needed. Expect about 0.25 kg and roughly 10 hours of printing.

| Part | Qty | What it does |
| --- | --- | --- |
| `spray_spider` | 1 | Four-arm mister manifold |
| `spider_stand` | 1 | Holds the manifold 12 cm off the floor |
| `enclosure_box`, `enclosure_lid` | 1 each | Electronics box |

![The four printed parts for V0: mister manifold, stand, electronics box and lid](images/print-kit.png)

**Slicer settings** (Orca-Flashforge or FlashPrint)

- 0.2 mm layers, 4 walls, 5 top and bottom layers, 20% gyroid infill.
- Nozzle about 240 °C, bed about 75 °C, part fan 30–50%.
- Wipe a thin layer of glue stick on the PEI plate. PETG can bond so well to bare PEI that it tears the coating off.
- Print the spray spider at **100% infill** so it holds water pressure, upside down as exported. Blow through every arm afterwards.

## Assembly

1. **Light-check the box.** In the dark room, put a bright torch inside, close the lid and look for any glow through the walls and lid.
2. **Drill the lid.** Cut a 51 mm hole in the centre with a hole saw for the plant. At one end, about 15 cm from the centre, drill five 12.5 mm holes in a row for the PG7 glands (two temperature probes, pump, flow sensor, float switch). A step drill cuts the thin plastic cleanly without cracking it.
3. **Fit the glands.** Each gland clamps onto the lid with its own locknut underneath. Blank off any you're not using yet.
4. **Plumbing.** Fit the pump on the floor, then the flow sensor, then the stand and manifold, then the sprayers. With the lid off, run the pump and check that the spray reaches the underside of the lid.
5. **Water alarm.** Hang the two-level float switch by its cable through a PG7 gland, with the upper float about 4 cm above the floor and the lower float about 2 cm up. Keep the pump intake below the lower float.
6. **Electronics.** Strap the electronics box to the outside of the storage box, with its cable entries underneath. Leave about 40 cm of slack in each cable inside the box so you can lift the lid off, and a drip loop outside below the electronics box.
7. **Lamp.** Stand the clothes rail over the box, with the box between its feet. Clip the two rope ratchets to the top bar about 25 cm apart, and hook both onto the lamp's hanging ring so they form a V, which stops the lamp spinning. Set the lamp's underside about 30 cm above where the top leaves will be. Tie its cable to an upright so it can't droop onto the plant. Plug it into the smart plug, give the plug a fixed IP address in your router, and put that address in `lamp_plug_url` in the firmware.
8. **Wet and light test.** Fill to 10 cm and run the pump on Continuous for 24 hours, checking for drips. Then repeat the torch test from step 1 with everything fitted, looking for any glow round the collar and the glands. Tape any gap with black foil tape.
9. **Plant.** Wrap the rooted shoot in the neoprene collar (see Grow protocol) and push the collar into the plant hole, with two or three bare nodes hanging inside.

## Electronics and automation

The ESP32 runs the mist cycle on its own and exposes everything over a small HTTP API. Whatever you build later can only watch and tune it, so if your software crashes, the plant carries on.

```mermaid
flowchart LR
  S["Sensors<br/>2× DS18B20: solution, chamber<br/>SHT31: air by the canopy<br/>Flow meter on the pump line<br/>2 float switches: water alarm"] --> E["ESP32 controller<br/>runs the mist cycle<br/>pump fault, water alarm<br/>local web dashboard"]
  E --> R["Pump stop relay<br/>pump on its NC contact"] --> P["12 V pump<br/>4 mist sprayers"]
  E <-- Wi-Fi --> W["Your software (later)<br/>reads data over HTTP/SSE<br/>alerts, history, tuning"]
  E -- Wi-Fi --> L["Lamp on a smart plug<br/>switched on schedule"]
```

If the ESP32 dies, the relay drops out and the pump keeps running (fails wet).

**Fails wet.** The pump is wired through the relay's normally-closed contact, and the ESP32 energises the relay only to *stop* the pump between mist bursts. A crash, reboot or brown-out drops the relay out, and the pump runs continuously, which roots tolerate fine. A separate flow meter confirms that water is actually moving, which catches a jammed or burnt-out pump.

**Wiring (ESP32 DevKit v1)**

| GPIO | Connects to | Note |
| --- | --- | --- |
| 21 / 22 | I²C SDA / SCL: SHT31 (0x44) | 3.3 V; the SHT31 sits beside the canopy, out of direct lamp light |
| 4 | 1-Wire: both DS18B20s | 4.7 kΩ pull-up to 3.3 V |
| 26 | Relay IN (high-trigger) | Pump +12 V runs through the relay's COM and NC |
| 27 | YF-S201 signal | Powered at 5 V, so use a 10 k / 20 k divider down to 3.3 V |
| 25 | Upper float to GND (low-ish) | Closed = water present; open = low or a broken wire |
| 19 | Lower float to GND (critical) | Same logic: open = nearly empty or a broken wire |
| 18 | Piezo buzzer + | Passive piezo, − to GND. Chirps every 2 h when low-ish, beeps every 10 min when critical, silent in quiet hours (22:00–08:00 by default) |
| 23 | Warning LED | Amber LED + 220 Ω to GND, on the front, facing the room. Slow flash = top up this week, fast flash = top up now |
| 13 | Front button to GND | Short press mutes the beeps until the next refill; hold 2 s to test the alarm |
| 33 | Optional: MOSFET gate for a 12/24 V strip lamp | Not needed with a mains lamp, which the ESP32 switches over Wi-Fi through the smart plug |
| 14 | Optional: MOSFET gate for a white inspection LED | Not needed with an open canopy |
| 32 | Optional: fan PWM (4-pin 12 V fan, blue wire) | A small fan breezing over the canopy firms up stems and keeps leaves dry |

The 12 V 5 A supply feeds the pump through the relay, plus the optional fan. A 5 V buck converter feeds the ESP32 and the sensor boards. The mains supply and the lamp's smart plug stay outside the box, so only 12 V goes near the water.

**Firmware.** Copy `secrets.yaml.example` to `secrets.yaml` and set `lamp_plug_url` to the smart plug's address. Then flash `esphome/potato-pod.yaml` to the controller. ESPHome generates firmware from config, so treat it as a stopgap you can later replace with your own firmware in C++, MicroPython or Rust (esp-rs). If you do, keep the fail-wet pump logic on the chip. The controller exposes the mist on and off times, a pump mode (Auto, Continuous, or Off, which reverts to Auto after 30 minutes) and a fault-flow threshold. It also exposes the light schedule, an on time and the photoperiod, which switch the lamp's plug. The schedule runs on the chip's own clock, so the plant's day survives Wi-Fi outages. The water alarm's quiet hours are settable too. It also serves a dashboard at potato-pod.local.

**Calibration.** The controller has no pH or EC probes, so nothing on it needs calibrating. Calibrate the handheld pens instead: the pH pen in the 7.00 and 4.00 buffers, and the EC pen in the 1.413 mS/cm standard, before the first use and then monthly.

**Interface for your software.** It's plain HTTP with digest auth:

| Call | Returns or does |
| --- | --- |
| `GET /events` | Server-Sent Events stream of every state change: the easiest way to log everything |
| `GET /sensor/<name>` | One reading as JSON, e.g. `/sensor/Solution%20temperature`, `/sensor/Mist%20flow` |
| `GET /binary_sensor/<name>` | `Pump%20fault`, `Water%20low, Water%20critical`, `Pump%20running` |
| POST /button/\<name>/press | Mute%20water%20alarm or Test%20water%20alarm |
| `POST /number/<name>/set?value=N` | Change `Mist%20on%20time` or `Mist%20off%20time` |
| `POST /select/Pump%20mode/set?option=...` | `Auto cycle`, `Continuous` or `Off (30 min maintenance)` |

**Until then.** The controller runs the lamp and pump by itself, and beeps and flashes when the water is low. It sends pump-fault, low-water and warm-solution alerts to your phone through the free ntfy app. A natural first feature for your software is cheap-rate lighting: fetch the next day's half-hourly electricity prices, then set the lamp's on time so the plant's night covers the most expensive hours. Keep the light in one block, and move the start by no more than about 2 hours from one day to the next.

## Grow protocol

Expect about 14–16 weeks from chitting to harvest with an early variety. Set each stage's mist timings on the controller's dashboard (potato-pod.local), and reach the EC target by dosing nutrient and checking with the handheld pen.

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

The schedule starts at 00:30 so most light falls on cheap overnight hours. For each phase, change the photoperiod on the controller's dashboard and the brightness by the lamp's height or dimmer, or later from your own software.

**Lamp.** A full-spectrum white panel of about 100 W covers the canopy comfortably. Keep its underside about 30 cm above the top leaves, and pull it up on the ratchets as the plant grows. Hanging it low matters with an open canopy, because light that spreads past the plant is wasted. If the top leaves bleach or curl, raise it by 10 cm. The smart plug only switches the lamp on and off, so for the rooting stage hang it about 60 cm up, or turn it down if your lamp has a dimmer. The room itself must stay dark during the plant's night, because switching the room light on then can delay tubers. Pick the on time so the plant's night falls when nobody needs that room.

**Temperature.** Keep the solution and root chamber at 16–20 °C. NASA got its best potato yields at 16 °C, and warm root zones cut tuber set and invite root rot. A London flat in winter is close to ideal. Summer is the hard season.

**Reservoir.** About 10 cm of solution (roughly 15 L) lasts 2–4 weeks, less at peak. When the LED flashes slowly and the box chirps, top up with plain water within the week, then re-check EC. Replace all the solution every 2–3 weeks anyway, and clean the sprayers at each change, because salts slowly block them.

**Harvest.** Aeroponics lets you pick in rounds. From about week 10, tilt the lid up at one end for a minute, take tubers larger than a hen's egg, and leave the small ones to keep growing. Harvest the rest when the foliage has died back. Discard any tuber with green skin, because the green marks solanine, which is toxic.

## Risks and troubleshooting

The one failure that kills the plant fast is a dry root chamber. Most of the automation exists to stop that.

| Risk | Sign | Guard or fix |
| --- | --- | --- |
| Pump stops | "Pump fault" alert: commanded on, no flow | The relay fails wet, so a controller crash leaves the pump running. A power cut still stops everything: a 12 V mini UPS (~£25) gives hours of cover |
| Sprayer blocked | Dry patch on the roots; flow drops | Soak sprayers in vinegar at each solution change. Keep spares |
| Root rot | Brown, slimy, smelly roots | Keep the solution below 20 °C. Drain, wipe the box, cut off rotten roots, refill with fresh solution |
| Green tubers or algae | Green on tubers or the box walls | A light leak: redo the torch test, tape the gap. Never eat green tubers |
| pH drift | Pen readings drift, or disagree with the buffers | Recalibrate the pens monthly. Store the pH pen the way its instructions say: most need the tip kept wet |
| Leggy plant, no tubers by week 8 | Tall stems, no stolon tips | Lower the EC a step and try 12 h days for 2–3 weeks |
| Water and electricity |  | Only 12 V goes near the water. Keep the mains supply and the lamp's plug outside the box, use drip loops on every cable, and use an RCD-protected socket |
| Humidity in the flat | Condensation on windows | At peak the plant transpires up to a litre a day, all of it into the room. Ventilate the room |

**Running cost.** A 100 W lamp for 16 hours a day uses about 1.6 kWh a day, roughly 170 kWh over a crop. That's about £45 at the current price cap, and less on an overnight cheap rate. The pump adds a few percent, and the filament costs about £5.
