# FULL Rev J · electrical simulator and excitation step study

**29 December 2026 · v0.6.0 · synthetic inputs only**

Open [the player](sim/README.md) and choose **Circuit**. The first test
pauses at 1.00 s. Pressure is fixed at **1.84 bar**, yet one burst reads
**1.78 bar** and LOW appears. At 1.02 s the reading is back at 1.84 bar.
The advisory stays on because clearing requires 500 ms at or above 2.00 bar.
The imposed rise to 2.20 bar at 3 s clears it at 3.52 s. The independent
pressure decision is outside this simulation.

## Reproduce the result

Run `make check-sim` from `firmware/`. The [test](tests/test_electrical.js)
checks the nine [circuit cases](sim/electrical.js) over 1,809 scans,
replays seeks and compares the following table against 36,000 step cases.
Run `make studies` for the separate [static pressure](PRESSURE.md) and
[NTC](NTC.md) calculations.

- Hold 1.84 bar and 100 °C. Step J2.3 from 4.80 to 5.20 V and back
  in **separate runs**. Start from a settled, warning-free burst.
  Shift each edge across one 20 ms period in 10 µs increments. Test the
  overlapping burst and the next two. Count LOW at the end of each run.
  The pressure cannot clear an entered warning at 1.84 bar.
- Each count is **out of 2,000 onset times** for that direction, without
  weighting or a frequency assumption. The minimum refers to any round
  on a rise. The maximum refers to the highest four-round mean on a fall.
  The overshoot can mask a short true pressure drop. Only the steady
  1.84 bar case is swept here.
- The [Bosch sheet](https://www.bosch-motorsport.de/content/downloads/raceparts/Resources/pdf/Data%20Sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf#page=1)
  gives separate pressure jump and turn-on specifications. Neither fixes
  the pressure-output delay after a small excitation step. The 0, 0.4 and
  0.8 ms pure delays are hypothetical sensitivity tests. These results
  cannot establish the best component choice without measuring the sensor.

| C9 / C34 nF | Delay ms | Rise LOW | Min bar | Fall LOW | Max mean bar |
|---|---:|---:|---:|---:|---:|
| 470 / 100 | 0.0 | 398 | 1.78 | 0 | 1.90 |
| 470 / 100 | 0.4 | 483 | 1.75 | 0 | 1.93 |
| 470 / 100 | 0.8 | 523 | 1.72 | 0 | 1.96 |
| 220 / 100 | 0.0 | 0 | 1.83 | 0 | 1.84 |
| 220 / 100 | 0.4 | 126 | 1.76 | 0 | 1.91 |
| 220 / 100 | 0.8 | 222 | 1.72 | 0 | 1.95 |
| 470 / 200 | 0.0 | 0 | 1.84 | 0 | 1.84 |
| 470 / 200 | 0.4 | 73 | 1.80 | 0 | 1.88 |
| 470 / 200 | 0.8 | 240 | 1.77 | 0 | 1.91 |

The [PCB suggestions](PCB-SUGGESTIONS.md) explain the tradeoffs. Keep the
minimum-of-four rule. Smoothing a crossing out of the warning path could
also hide a real pressure drop.

## Circuit assumptions

Use nominal [sheet 02](../pcb/02-bosch-and-harness.kicad_sch) and
[sheet 04](../pcb/04-mcu-and-adc.kicad_sch) values except where specified.
Treat J2.2 and J2.3 as stiff voltage sources. The other pressure branches
share the input and do not cascade into IN0. Each step uses the final
voltage plus the initial error multiplied by `exp(−elapsed / τ)`.
All preceding steps in the same trace have time to settle.

| Input | Settled value | Time constant |
|---|---|---|
| IN0 | J2.2 × R3 / (R54 + R3) | (10 kΩ ∥ 10 kΩ) × C9 = 2.350 ms |
| IN6 | J2.3 × R73 / (R72 + R73) | (30 kΩ ∥ 20 kΩ) × C34 = 1.200 ms |
| IN2 | Loaded NTC node at J2.5 | (R57 + R4 ∥ (NTC + lead)) × C11, 6.909 ms on open |
| IN11 | Protected input ÷ 11 | (100 kΩ ∥ 10 kΩ) × C16 ≈ 4.273 ms |

The 33 kΩ resistors sit after the filter capacitors. Assume negligible
loading there. For the ripple case, apply the steady sinusoidal gain
`1 / sqrt(1 + (ωτ)²)` and phase shift `−atan(ωτ)` independently.
Compute pressure signal, sensor supply, ground offset and NTC voltage
as in the [static](PRESSURE.md#transfer-and-input-assumptions) and
[temperature](NTC.md) studies. Use the Bosch 100 and 120 °C knots.
The sensor's pressure law during out-of-band cranking is just an imposed
stimulus. The firmware must reject out-of-band excitation.

Quantize to the nearest 12-bit code against 3.30 V VDDA unless varied.
Use VREFINT equivalent to a factory word of 1,650 at 3 V. Approximate
[aperture timing](RELIABILITY.md#acquisition) by 20 µs to IN0, then
22.4 µs each to IN6, IN2, IN11 and IN13. Repeat every 112 µs for four
rounds. Send all 20 codes in hardware order through the dashboard C code
with nominal calibration and PA1 and PA8 inactive. Pressure is normalized
per pair. Temperature uses the 2.50 V bias. Screen and warning logic
match the regular simulator. The full-length plots sample at 50 Hz and alias 127 Hz ripple.
For the two in-band supply tests the Filter zoom evaluates the analog
model every 50 µs from 2 ms before to 8 ms after the selected scan.
Paired is `10 × IN0(t) / IN6(t + 22.4 µs) − 1.25` in bar. Sync uses the
same time for both. The cursor marks the scan start. This is a continuous
input model sampled for plotting. Only the four quantized pairs feed
the monitor.

## Other cases worth inspecting

- **Supply ripple** applies ±200 mV at 127 Hz. Change the virtual filter
  or delay and compare the LOW interval. Frequency and amplitude are
  illustrative. No alternator or vehicle measurements were used.
- **Ground offset** removes a 9 mV return lift at 1 s. The oil remains
  at 120 °C while the estimate changes from 114.0 to 120.0 °C. HOT
  appears at 1.02 s. **Harness losses** retains the offset, adds
  14 mV feed loss, 1.2 mV signal loss and a 0.6 Ω NTC lead. J2.3 reaches
  4.760 V while the simulated remote sensor gets 4.737 V. The nominal
  build cannot infer the remote undervoltage or actual temperature.
- **Divider tolerance** uses R54/R3 of 10.1/9.9 kΩ and R72/R73 of
  29.7/20.2 kΩ. True 1.85 bar reads 1.78 bar. **ADC noise** adds
  repeatable integer offsets from −7 to +7 counts to all channels
  from 1.00 to 2.20 s. At 1.04 s the mean is above LOW while at least
  one round crosses. See the [ADC stress rationale](PRESSURE.md).
- **Loose NTC** opens the sensor twice, then lets the filter recover.
  **Stuck signal** holds J2.2 at 2.50 V from 1.00 to 2.80 s while
  pressure is zero. It still displays 5 bar. No software check can
  disambiguate a plausible fixed voltage from a genuine reading here.
- **Cranking sag** varies all three rails independently. At 1.02 s
  pressure is rejected and temperature remains available. These values
  assume uninterrupted CPU operation. Real regulator dynamics, startup,
  reset, loss of power and recovery require separate checks.

All cases exclude thermal lag, wire inductance, capacitor derating,
sensor and switch loading, leakage, MCU execution jitter, electrical
protection behavior and optical response. No calibration or board
measurements have been taken. No target logging is added.
