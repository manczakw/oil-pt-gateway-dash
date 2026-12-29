# OIL LINK · OLED simulator v0.8.1

Play a six-second pressure drop, step through a warning or drive the
two sensor channels by hand. The preview below is the **Combined warnings**
scenario at 4× native size. It contains repeating 2 Hz flashes. For a
paused view, [open the offline player](#open-on-linux) and step by 20 ms.

![OLED shows LOW and HOT together, then pressure and temperature recovering](combined-warnings.gif)

## Explore the electrical tests

Choose **Circuit** for nine tests. **Excitation step** opens paused at
1.00 s. The first 1.78 bar measurement has already triggered LOW despite
a constant 1.84 bar input. Step forward 20 ms, or switch between the
Rev J filter and a trial capacitor at the same instant. Try a signal
delay of 0.4 ms. These two controls apply to the step and ripple tests.
The first choice is the fitted Rev J pair. Neither control changes U4.

The live graph shows the selected input, four-round mean, warning
extreme and displayed value. Gaps indicate invalid data. Click the
graph to seek or use the timeline. **ADC inputs** shows the last
round's IN0, IN6 and IN2 voltages estimated with the burst VDDA.
This 50 Hz plot cannot represent high-frequency waveforms. The browser
generates the selected synthetic trace in memory. It never collects
data from a board. See [model, results and limits](../ELECTRICAL.md).

In **Excitation step** or **Supply ripple**, select **Filter zoom · bar**.
The graph spans −2 to +8 ms relative to the selected scan. True is the
imposed pressure. Paired is the apparent pressure calculated from modeled
IN0 and IN6 with their acquisition skew. Sync uses simultaneous voltages.
LOW marks the entry threshold. These curves precede ADC rounding.
Use the main timeline to move the window.

Choose **Ground offset** and rewind to zero. A 9 mV return rise makes
120 °C look like 114 °C. Play past 1 s to see HOT when the offset is
removed. **Stuck signal** shows a plausible 5 bar even as the pressure
input goes to zero. Use **Inspect** with any test, then return to
**Circuit** to resume on the same scan.

## Compare warning styles

**Full flash** matches the default live dashboard. Each eligible LOW, HOT
or ERR warning reverses the whole image for 240 ms every 500 ms. The
readings keep updating. **Edge pulse** matches the optional
`dashboard-edge` image. It brightens the outside edges and reverses the
badges on the same schedule. **Compare** shows both on the same scan.
Use **1:1** for native pixels or expand for a larger view.

![Edge pulse at left and full flash at right with the same warning timing](compare.gif)

Both images use 12 × 20 numerals, three-pixel stems and a clear gap
between the rows. The bars remain in place. The percentages count
the white pixels in the most recent 128 × 64 frame, out of 8,192.

| Reading | Steady | Edge pulse | Full flash |
|---|---:|---:|---:|
| 3.4 bar, 98 °C | 1,566 | 1,566 | 1,566 |
| LOW at 1.1 bar, 98 °C | 1,644 | 2,390 | 6,548 |
| HOT at 3.4 bar, 120 °C | 1,898 | 2,630 | 6,294 |
| LOW + HOT at 1.1 bar, 120 °C | 1,976 | 2,742 | 6,216 |
| ERR on both rows | 1,312 | 2,000 | 6,880 |
| Pressure ERR, 1 °C | 1,109 | 1,809 | 7,083 |

[Layout tests](../tests/test_large.c) cover 77,749 combinations, allowing
badges to stay active throughout recovery. The largest edge pulse lights
3,204 pixels (39.1%). Full flash reaches 7,083 (86.5%) because the
sparsest warning frame becomes the brightest. See [OLED current checks](../PCB-SUGGESTIONS.md#4-oled-current-limit)
for the implications. Current and brightness require measurements.

## Open on Linux

Run these commands from `firmware/`. The standalone build needs Make,
Python 3, Clang with the wasm32 target and its matching LLD linker. The
Debian package names are `make python3 clang lld`.

```sh
make simulator
xdg-open build/simulator.html
```

Open that single HTML file directly in a modern browser with JavaScript
and WebAssembly enabled. All code, styling and icons are embedded. The
player works offline without an HTTP server, Arm toolchain, USB device or
PCB. It has no telemetry, storage or logging. The Nucleo is only an
external programmer for the future board.

## Try it

1. **Press Play.** At 1.20 s pressure falls from 3.4 to 1.1 bar. The
   screen flashes until LOW clears at 4.54 s. The number can be
   above 1.80 bar while the warning remains active.
2. **Choose Combined warnings.** Press **Jump to warning** to pause at
   1.20 s. The amber line marks time with any badge active. Select
   **0.25×** to study the pulses, starting at 1.20, 1.70, 2.20 s and
   every 0.50 s thereafter. LOW clears at 3.94 s. HOT keeps the pulses
   going until 5.48 s. The last pulse starts at 5.20 s.
3. **Choose Sensor faults.** Jump repeatedly to see one missing pressure
   signal, an open NTC and a low PA1. Only invalid readings get dashes.
4. **Choose Manual.** Change pressure, temperature or excitation. Use
   the switches to combine faults. While paused, new inputs take effect
   with the next step. Restore nominal inputs to start fresh.
5. **Compare inputs with the panel.** At 3.40 bar and 98 °C, move the
   supply from 4.80 to 5.20 V. The pressure ratio stays stable. At
   4.60 V only the pressure channel becomes invalid. A low PA1 invalidates
   both channels.

Use **Space** to play or pause and **R** to restart. The forward
step button or right arrow advances one 20 ms scan. Left arrow rewinds
one scan in a scenario. Sliders and buttons retain native keyboard
controls when focused. Dragging the timeline pauses playback. The loop
control repeats the current scenario. **1:1** shows 128 × 64 CSS pixels.
Expand hides the scenario list. Escape exits the expanded view. A hidden
tab pauses automatically. Reloading starts paused.

| Scenario | Duration | Warning intervals in simulated seconds |
|---|---:|---|
| Pressure loss | 6 s | LOW 1.20–4.54 |
| Overheating | 8 s | HOT 1.70–7.06 |
| Combined warnings | 6 s | LOW 1.20–3.94 and HOT 1.20–5.48 |
| Sensor faults | 8 s | ERR 1.00–2.60, 3.40–5.00 and 5.80–7.40 |
| Supply sweep | 6 s | Pressure ERR 2.42–4.50 |
| Cold start | 5 s | Steady LOW 0.00–1.92 |
| Normal drive | 8 s | None |
| Rounding | 6 s | LOW and HOT begin together at 2.00, last badge clears at 4.94 |

## Inspect a scan

Select **Inspect** during any scenario or manual test. You can keep
playing or use the timeline and step button. Return to the same mode
to keep the position. The panel shows the last round’s 12-bit ADC codes, the estimated
sensor rail, pressure voltage normalized to 5 V, NTC resistance and
the latest converted values, protected input and VDDA. The OLED row and the frame age refer to
the last redraw. Dashes in the inspector indicate unavailable results.
A fault can clear in the ADC conversion while ERR remains on screen
during recovery.

For **Rounding**, jump to the first warning and compare it with the
previous scan. The pressure and temperature digits stay fixed across
the transition. The converted values cross both thresholds.

| Time | Measured pressure | NTC code | Measured temperature | OLED | Badges |
|---|---:|---:|---:|---|---|
| 1.98 s | 1.84 bar | 83 | 114.5 °C | 1.8 bar, 115 °C | None |
| 2.00 s | 1.80 bar | 82 | 115.1 °C | 1.8 bar, 115 °C | LOW and HOT |

At 3.40 bar and 98 °C, try 4.800, 5.000 and 5.200 V in **Manual**.
IN0 moves from 1,108 to 1,154 to 1,200. IN6 moves from 2,383 to
2,482 to 2,581. The normalized voltage stays at 1.860 V and the
NTC stays at 125 counts (197.3 Ω). These are nominal simulated results.

## What runs

[Replay](replay.js) supplies invented, deliberately accelerated inputs
in bar, °C and volts. It interpolates analog quantities and steps fault
bits. Each preset starts from reset at the first scan after OLED startup.
Rewinding replays the scans from reset so filters, pulse timing and recovery
have the right history. The player runs a separate pass to find warning
intervals from the actual decisions. Manual mode retains only live state.

The [C bridge](core.c) creates ideal 12-bit samples using nominal
[Rev J dividers](../firmware.md#measurements), the Bosch pressure law,
a 2.5 V NTC bias and a 4.7 kΩ pull-up. It inverts the firmware's
[NTC curve](../src/measure.c) to get a resistance for each requested
temperature. This tests the display chain and cannot independently
validate the sensor curve. VDDA is 3.30 V with synthetic VREFINT counts
of 1,650 at 3.0 V and 1,500 at 3.3 V. The protected input is 14.4 V.
The pressure fault forces IN0 to zero, the open NTC drives IN2 to bias
and the supply fault asserts PA1. These are idealized fault stimuli.

Scenarios and Manual repeat identical settled inputs in all four rounds
of a [burst](../src/burst.c). Circuit supplies 20 individually synthesized
ADC codes per burst through the same bridge. The same [conversion](../src/measure.c),
[monitor](../src/monitor.c), [redraw rule](../src/frame.h) and
[renderer](../src/screen.c) compile for the browser and STM32. The
[canvas](app.js) expands the 1,024 visible page bytes into pixels.
It holds the last drawn frame between redraws. ADC quantization,
filtering and digit rounding can produce surprising results. For example,
after reset both 1.84 bar at 114.6 °C and 1.80 bar at 115.0 °C can
display 1.8 bar and 115 °C. Only the second case shows both badges.

The clock is simulated. Slow browser frames can stretch playback or
skip a visible intermediate frame. Use single steps to inspect timing.
Only Circuit injects modeled RC settling, noise or harness losses.
All modes exclude physical warm-up, MCU execution time, SPI transport, panel optics, current,
power sequencing, the hardware watchdog and contact state. The settings
are [provisional bench advisories](../WARNINGS.md). See the
[physical checks still required](../RELIABILITY.md#measurements-still-needed).

## Reproduce the checks

```sh
make test          # Native tests with a C compiler and Python 3
make check-sim     # Also needs Clang, LLD and Node.js 18 or later
make check-spi     # Also needs Arm GCC and Python Unicorn 2.1
node sim/preview.js  # Optional GIFs in build/ with ImageMagick 7
```

[Native checks](../tests/test_sim.c) compare all 1,024 bytes with the
renderer and check fault recovery, warning phases and normal cadence.
[WebAssembly checks](../tests/test_sim.js) verify the embedded module,
repack rendered pixels to compare with the existing reference checksums,
run 2,658 scans and seek across the warning edges. The GIF generator
uses the same WebAssembly and pixel mapping. Review
`build/combined-warnings.gif` and `build/compare.gif` before updating
the two illustrations above.

A separate v0.5.0 comparison replayed matching synthetic ADC codes in
the native bridge and the emulated Arm dashboard. All 98 SPI frame
payloads and the scan numbers of their transmissions matched over 427
scans. These included a supply sweep, simultaneous alerts, disconnected
signals, PA1 and cold start. This was an additional development check.
The [regular Arm smoke suite](../tests/smoke.py) runs with `make smoke`.

The [v0.8.1 comparison](../VERIFICATION.md#startup-acquisition-and-display)
automatically checks all nine nominal electrical cases against the
two linked dashboard images, including conversions between redraws.
