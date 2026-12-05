# Bench test

Test every part of the controller on the desk, before anything goes in the box.
The order matters: power first, then the relay (the one thing that must never
fail dry), then each sensor, then everything together. Each step says what to do
and what you should see. If a step doesn't match, stop and fix it before moving
on.

**Status:** this plan has not been run yet. The firmware compiles with ESPHome
2026.11.1 but has never been flashed. Expected values come from the firmware and
the part listings, not from measurements.

## What you need

- Everything from the Control and Water groups of the parts list, the load cell
  and HX711, two float switches, Wago connectors and the breadboard kit.
- A bucket or washing-up bowl of water, a measuring jug (1 L or more) and a
  kitchen scale.
- A multimeter, for setting the buck converter and checking the relay contacts.
  It isn't on the shopping list, so check you have one before starting.
- A phone with the ntfy app.
- A laptop with ESPHome 2026.11.1 and the repo (`esphome/secrets.yaml` filled in:
  Wi-Fi, passwords and a long random `ntfy_topic`).

Never run the pump dry, not even for a few seconds. On the bench it always sits
in the bucket, fully under water.

## 1. Power

1. With nothing connected to its output, wire the 12 V supply to the LM2596 buck
   converter's input. Turn its trim screw until the output reads **5.0–5.1 V**
   on the multimeter. These modules often ship set much higher, which would kill
   the ESP32 and the flow sensor.
2. Unplug, then wire the buck converter's 5 V to the ESP32's VIN and GND.

**Expect:** the ESP32's red power LED lights. The output stays at 5.0–5.1 V with
the ESP32 connected.

## 2. Flash the firmware

1. The first time, flash over USB (the board is CH340-based; macOS has the
   driver built in):

   ```bash
   cd esphome
   esphome run potatonics.yaml
   ```

   Pick the `/dev/cu.usbserial-…` or `/dev/cu.wchusbserial-…` port when asked.
   Later updates can go over Wi-Fi (OTA).
2. Watch the log it prints after flashing.

**Expect:** the log shows the Wi-Fi connecting and an IP address, and soon after
`Boot: pump defaults to running until the cycle takes over`. Open
<http://potatonics.local>, log in with `web_username` and `web_password`, and the
dashboard lists Mist flow, Plant weight, Water low, Water critical, Pump running,
Pump fault and the controls.

**If not:** no serial port means a charge-only USB cable. No Wi-Fi means
connecting to the "Potatonics Fallback" access point (password
`fallback_password`) and setting Wi-Fi there.

## 3. Phone alerts

1. In the ntfy app, subscribe to your `ntfy_topic` on ntfy.sh.
2. Press **Test phone alert** on the dashboard.

**Expect:** within a few seconds, a notification titled "Potatonics: test" saying
"Phone alerts are working." Every later alert depends on this one working.

## 4. Relay fails wet (the critical test)

The pump runs through the relay's **COM** and **NC** (normally closed) contacts.
The ESP32 drives GPIO26 high only to *stop* the pump. Test the contacts with the
multimeter on continuity (beep) between COM and NC, pump not yet connected.

1. **Check the trigger type.** Wire relay VCC to 5 V, GND to GND and IN to
   GPIO26. If the module has an H/L jumper, set it to **H** (high trigger).
2. **ESP32 unpowered:** COM–NC beeps (closed).
3. Power on and set **Pump mode** to **Off (30 min maintenance)**.
   **Expect:** the relay clicks, its LED lights, COM–NC opens. "Pump running"
   shows off.
4. Set **Pump mode** to **Continuous**.
   **Expect:** the relay drops out, COM–NC closes. "Pump running" shows on.
5. Set **Mist on time** to 10 s and **Mist off time** to 15 s, then **Pump mode**
   to **Auto cycle**.
   **Expect:** COM–NC closed for 10 s, open for 15 s, repeating. "Pump running"
   follows it.
6. **Crash test.** During an open (pump stopped) phase, press
   **Restart controller**.
   **Expect:** the relay drops out at once (COM–NC closed) and stays closed
   through the reboot. Once it has booted, the 10 / 15 s cycle resumes.
7. **Power-loss test.** During an open phase, pull the ESP32's power.
   **Expect:** COM–NC closes at once.

**Stop if:** the relay clicks with GPIO26 low, or COM–NC is open while the ESP32
is off or rebooting. That's a low-trigger module, or the wrong contact, and it
would fail **dry**. Fix the jumper or wiring before going further. If the relay
doesn't click at all with GPIO26 high, the module may not trigger from 3.3 V:
try the second module, and don't buy anything without deciding together first.

Leave the 10 / 15 s timings set for the next steps.

## 5. Pump and flow sensor

1. Wire the pump's +12 V through relay COM → NC, and its 0 V straight to the
   supply.
2. Put the pump in the bucket. Run the 12 mm hose from it through the YF-S201
   (arrow pointing away from the pump) and back into the bucket. Clip every joint.
3. Wire the flow sensor: red to 5 V, black to GND, yellow through the divider
   (1 k from the sensor to GPIO27, 2 k from GPIO27 to GND).
4. Set **Pump mode** to **Continuous**.

**Expect:** the pump runs, and **Mist flow** reads a steady value within 10–20 s
(it updates every 10 s). On the bench, with no nozzles, expect several L/min;
once the four nozzles are fitted it will be much lower. Write both numbers in the
results table at the end.

**Calibrate the flow reading** (optional, but it makes the fault threshold
meaningful):

1. Point the return hose into the empty measuring jug for exactly 60 s, then
   measure the water.
2. Compare that with the average **Mist flow** over the same minute. If they
   differ by more than about 10%, change `flow_lpm_per_ppm` in
   `potatonics.yaml` to `old value × measured ÷ shown`, and reflash.

**Cycle check:** set **Pump mode** back to **Auto cycle** (10 / 15 s).
**Expect:** the pump runs 10 s and stops 15 s, over and over. Mist flow rises and
falls with it, lagging by up to 10 s.

## 6. Pump fault alert

1. Set **Pump mode** to **Continuous**, pump running and Mist flow steady.
2. Pull the flow sensor's yellow wire out of its Wago connector. Leave the pump
   running in the water.

**Expect:** Mist flow drops to 0 within 10 s. "Pump fault" turns on 15–25 s after
you pull the wire (two 10 s flow readings with the pump running and no flow),
and an **urgent** "Potatonics: PUMP FAULT" notification arrives. Reconnect the
wire: within 10–20 s Mist flow returns and Pump fault clears.

3. Repeat in **Auto cycle** with the short bursts of grow stages 3–5: Mist on
   time 30 s, Mist off time 30 s. Pull the wire during an off phase.

**Expect:** the fault turns on 15–25 s into the next burst, with the same
notification. It clears during the first burst after you reconnect.

Then set **Pump fault flow threshold** to about half the flow you'll measure with
the nozzles fitted (default 0.5 L/min). The check needs mist bursts of at least
10 s; with 5 s bursts it can't tell a dead pump from a working one.

## 7. Float switches

1. Wire the upper float between GPIO25 and GND, the lower between GPIO19 and GND
   (Wago connectors, as in the box).
2. Hold both floats lifted (the "water present" position) for a minute.
   **Expect:** "Water low" and "Water critical" both off. If one reads on while
   lifted, slide its float off and refit it upside down.
3. Let the **upper** float drop and wait.
   **Expect:** "Water low" turns on after 60 s, and a "Potatonics: top up this
   week" notification arrives.
4. Lift it again.
   **Expect:** "Water low" clears after 30 s.
5. Repeat with the **lower** float.
   **Expect:** "Water critical" after 60 s, with a **high** priority "Potatonics:
   TOP UP NOW" notification.
6. **Broken-wire test.** With a float lifted, pull one of its wires from the Wago.
   **Expect:** the same alert as low water, after 60 s.

The repeat reminders (daily while low, every 3 h while critical) can be checked
by leaving the lower float down for 3 h, if you want to.

## 8. Plant scale

Weighing happens only on a schedule. In **Continuous** mode the scale is read
once a minute, which is easiest for testing. In Auto cycle it's read 3 s before
each burst, and only when Mist off time is 30 s or more. Readings pass through a
median of 3, so allow about 3 minutes after each change.

1. Wire the HX711: VCC to **3.3 V**, GND, DT to GPIO16, SCK to GPIO17. Load cell:
   red E+, black E−, white A−, green A+.
2. Clamp the cell's fixed end (the cable end) to the edge of the desk, with its
   arrow pointing down and the free end overhanging. If `weigh_base` and
   `weigh_cup` are printed, use them instead, with an empty collar in the cup.
3. Set **Pump mode** to **Continuous**. With nothing on the cell (or just the
   empty collar in the cup), press **Zero plant scale**.
4. Weigh a full 1 L bottle on the kitchen scale. Enter that weight as
   **Scale calibration weight**, hang or stand the bottle on the free end, and
   press **Calibrate plant scale**.

**Expect:** the log shows `Calibrated: 0.00xxxx g per count` (a typical 10 kg
cell gives about 0.005). Within about 3 minutes, **Plant weight** reads the
bottle's weight to within about 1%.

- `Calibration weight barely registers` in the log: the weight isn't on the free
  end, or the cell is wired wrong.
- A negative weight: swap white and green (A− and A+), then zero and calibrate
  again.

5. Remove the bottle. **Expect:** Plant weight returns to 0 ± 10 g.
6. Weigh something else on the kitchen scale (a bag of rice) and put it on.
   **Expect:** within about 2% of the kitchen scale.
7. Press **Restart controller**. **Expect:** after the reboot, the same object
   reads the same. Zero and calibration survive a restart.
8. **Drift (optional).** Leave the bottle on for a few hours and note Plant
   weight now and then. A slow creep of a few grams is normal; tens of grams an
   hour points to a loose screw or a strained cable.

Calibrate again on the real cup and collar once the scale is on the lid
(assembly step 10).

## 9. Soak test

1. Connect everything at once, as it will be in the box: relay and pump in the
   bucket, flow sensor, both floats lifted, load cell with a weight on it.
2. Set **Mist on time** 60 s, **Mist off time** 240 s, **Pump mode** Auto cycle.
3. Leave it for at least 2 hours, and overnight if you can.

**Expect:**

- The pump runs 60 s every 5 min.
- Mist flow appears during each burst.
- Plant weight updates once per cycle and holds steady.
- **Uptime** keeps rising (no resets).
- No alerts arrive.

## 10. Before it goes in the box

- [ ] Mist on time 60 s, Mist off time 240 s, Pump mode **Auto cycle**
      (or the stage 1 settings, 60 / 120 s, once a plant is in).
- [ ] Pump fault flow threshold set from the measured flow with nozzles.
- [ ] Scale zeroed and calibrated on the lid with an empty collar.
- [ ] `esphome/secrets.yaml` backed up somewhere safe, and not committed.

## Results

Fill this in as you go. The numbers feed back into the firmware and build guide.

| Measurement | Value | Date |
| --- | --- | --- |
| Buck converter output (V) | | |
| Relay trigger type (H / L jumper) | | |
| Flow, bench, no nozzles (L/min) | | |
| Flow, four nozzles fitted (L/min) | | |
| Flow check: jug vs Mist flow (L in 60 s) | | |
| `flow_lpm_per_ppm` (if changed) | | |
| Pump fault flow threshold (L/min) | | |
| Scale: g per count | | |
| Scale: error on second object (%) | | |
| Scale drift over a few hours (g) | | |
| Soak test duration, resets seen | | |
