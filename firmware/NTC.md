# NTC pull-up study · FULL Rev J

**29 December 2026 · model only. Keep the 4.7 kΩ R4 for the first board.**
The [Bosch PST-F 1 sheet, p. 2](https://www.bosch-motorsport.de/content/downloads/raceparts/Resources/pdf/Data%20Sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf#page=2)
recommends 4.6 kΩ. At 115 °C that would change the local resolution from
0.514 to 0.504 °C per ADC count. A shared return raised by 9 mV can hide
more than 5 °C with either part. Measure the installed harness and loaded
reference before considering a different pull-up.

The [offline calculation](tools/ntc_study.py) needs Python 3 and its
standard library. Run from `firmware/`. The check exercises 11,406
temperature and resistor pairs in 0.1 °C steps, checks ADC monotonicity,
rounding, strict inverse bounds and round trips, then compares the tables
below. The CSV covers all 20 Bosch points and 115 °C for each pull-up.

```sh
python3 tools/ntc_study.py --check
python3 tools/ntc_study.py --csv
```

## From J2 to the ADC

The [Rev J board](../pcb/OIL-LINK.kicad_pcb), live schematic netlist and
[FULL BOM](../pcb/order/FULL-BOM.csv) give the following path.

- [Sheet 02](../pcb/02-bosch-and-harness.kicad_sch) biases J2.5 from
  U13 through R4. D6 provides harness ESD protection. Bosch pin 5 feeds
  the NTC and pin 4 returns via J2.6. The 5 V supply ratio applies to
  the pressure signal. The temperature calculation uses U13 at 2.5 V.
- [Sheet 04](../pcb/04-mcu-and-adc.kicad_sch) routes J2.5 through
  R57 (10 kΩ) to C11 (470 nF to ground) and D9 clamping to ground and
  U13. R44 (33 kΩ) then feeds U8.5 → U8.6 → R25 (0 Ω) → U4.8 (PA2/IN2).
  Ideally the series resistors drop no voltage after settling. The
  first-order time constant is `C11 × (R57 + R4 ∥ Rntc)`, about 4.76 ms
  at 115 °C and 6.70 ms at −40 °C with 4.7 kΩ. This excludes U8, sampling
  and cable capacitance. Bosch reports 9 s for 10–90% response in a
  20–100 °C oil step. Electrical filtering and thermal lag are distinct.
- [Sheet 03](../pcb/03-watchdog-and-ecu-switch.kicad_sch) uses that same
  reference for U5D's minimum-load threshold. R92/R93 (75 kΩ / 20 kΩ)
  draw 26.3 µA nominal. D3, D8, D9, D19, D21 and D23–D26 share the clamp
  rail. Changing R4 can affect both assembly variants and the independent
  watchdog. The firmware cannot read U13 directly.

## Fitted 4.7 kΩ and a synthetic harness

The model uses characteristic 2 of Bosch document 54249355, dated
27 January 2026. Between adjacent points it interpolates log resistance
linearly against reciprocal temperature in kelvin. The extra 115 °C row
is an estimate. Use `P` for the pull-up, `R` for NTC resistance, `L` for
signal lead resistance, `G` for loaded return voltage and `B` for bias.

```text
I = (B − G) / (P + R + L)
V = G + I × (R + L)
code = floor(4095 × V / 3.3 + 0.5)
Vq = 3.3 × code / 4095
R_est = P × (Vq − G) / (B − Vq) − L
```

The nominal columns use B = 2.500 V and G = L = 0. One count is
0.806 mV. °C/code is the inverse local slope before rounding, using the
hotter interval at shared knots. IN2 mV is before quantization. Decoded
temperatures come from the strict inverse curve applied to Vq. Extra
decimals expose modeling differences and imply no measurement accuracy.

The last two columns inject **+9 mV return and 0.6 Ω signal lead** from
the [synthetic calibration fixture](tests/test_calibration.c). Harness
decodes with both corrections set to zero. Corrected uses the exact
injected values. G already includes the return wire drop.

| °C | NTC Ω | IN2 mV | Code | °C/code | Decoded °C | Harness °C | Corrected °C |
|---:|---:|---:|---:|---:|---:|---:|---:|
| -40 | 44864.00 | 2262.93 | 2808 | 0.064 | -39.99 | OUT | -39.99 |
| -30 | 25524.00 | 2111.24 | 2620 | 0.045 | -30.01 | -30.10 | -30.02 |
| -20 | 15067.00 | 1905.57 | 2365 | 0.035 | -20.01 | -20.08 | -19.99 |
| -10 | 9195.00 | 1654.37 | 2053 | 0.030 | -10.00 | -10.12 | -10.01 |
| 0 | 5784.00 | 1379.24 | 1712 | 0.029 | -0.01 | -0.16 | -0.01 |
| 10 | 3740.00 | 1107.82 | 1375 | 0.031 | 9.99 | 9.80 | 10.00 |
| 20 | 2480.00 | 863.51 | 1072 | 0.036 | 19.98 | 19.73 | 20.00 |
| 30 | 1683.00 | 659.17 | 818 | 0.044 | 30.00 | 29.65 | 30.02 |
| 40 | 1167.00 | 497.27 | 617 | 0.056 | 40.00 | 39.49 | 40.02 |
| 50 | 824.00 | 372.92 | 463 | 0.075 | 49.98 | 49.24 | 49.97 |
| 60 | 594.00 | 280.51 | 348 | 0.101 | 60.01 | 59.00 | 60.03 |
| 70 | 434.90 | 211.74 | 263 | 0.136 | 69.97 | 68.62 | 70.04 |
| 80 | 323.40 | 160.95 | 200 | 0.185 | 79.95 | 77.97 | 79.91 |
| 90 | 244.00 | 123.38 | 153 | 0.249 | 90.03 | 87.38 | 90.02 |
| 100 | 186.60 | 95.47 | 118 | 0.334 | 100.16 | 96.33 | 99.86 |
| 110 | 144.50 | 74.57 | 93 | 0.446 | 109.79 | 105.22 | 109.88 |
| 115 | 127.75 | 66.16 | 82 | 0.514 | 115.05 | 109.79 | 115.18 |
| 120 | 113.30 | 58.85 | 73 | 0.591 | 120.01 | 114.03 | 120.18 |
| 130 | 89.90 | 46.92 | 58 | 0.764 | 130.17 | 121.83 | 129.66 |
| 140 | 71.90 | 37.67 | 47 | 0.995 | 139.74 | 130.17 | 140.13 |
| 150 | 58.10 | 30.53 | 38 | 1.284 | 149.85 | 137.81 | OUT |

OUT (blank in CSV) means the quantized estimate exceeds the Bosch curve
in either direction. No extrapolation. The [firmware](src/measure.c) uses
integer arithmetic, fitted interpolation weights and endpoint allowances
of two codes cold and one hot. This independent model excludes those
allowances, display rounding and the warning state machine. See
[calibration](CALIBRATION.md) for measured corrections.

At a true 120 °C, the stressed harness gives **114.03 °C** uncorrected.
A fresh 115 °C HOT advisory could be missed. Real return lift varies with
current and contact resistance. A fixed correction can only compensate
the operating point where it was measured.

## Pull-up comparison at 115 °C

The modeled NTC is 127.75 Ω. Each candidate assumes ideal 2.5 V regulation
and a decoder configured for its nominal resistance. The [profile tool](tools/calibrate.py)
accepts only 4,600–4,800 Ω. No candidate changes the shipped firmware.
Corners combine ±1% pull-up and ±0.5% bias independently with nominal
decoding, a room-temperature sensitivity test. The next two columns
inject just one harness error each. Powers are nominal `I²R` in each part.

| R4 Ω | Code | °C/code | Decoded °C | Corners °C | +9 mV °C | +0.6 Ω °C | NTC mW | R4 mW |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1000 | 351 | 0.132 | 115.06 | 114.40–115.59 | 113.76 | 114.79 | 0.628 | 4.914 |
| 2200 | 170 | 0.256 | 115.07 | 114.31–115.58 | 112.35 | 114.81 | 0.147 | 2.538 |
| 3300 | 116 | 0.369 | 114.86 | 114.49–115.60 | 111.36 | 114.86 | 0.068 | 1.755 |
| 4600 | 84 | 0.504 | 114.91 | 114.41–115.42 | 109.77 | 114.91 | 0.036 | 1.286 |
| 4700 | 82 | 0.514 | 115.05 | 114.54–115.57 | 109.79 | 115.05 | 0.034 | 1.260 |
| 10000 | 39 | 1.064 | 115.14 | 114.09–115.14 | 105.03 | 115.14 | 0.008 | 0.609 |

One code above or below 82 with the fitted pull-up decodes to 114.54
or 115.57 °C. Adding 0.6 Ω moves the ideal code from 82.09 to 82.47,
so the rounded result happens to stay the same here. Leakage matters too.
An illustrative +100 nA injected at D9 would raise the node about 1.01 mV
through `R57 + (P ∥ R)`. At PA2 the same current through R44 as well
would add about 4.31 mV. Neither is a measured leakage specification.
The [D9 datasheet, p. 2](https://www.onsemi.com/download/data-sheet/pdf/bat54slt1-d.pdf#page=2)
tests reverse leakage at 25 V. Check the actual bias and temperature.

## Reference, power and fault constraints

[U13 (LM4040C25FTA), p. 2](https://www.diodes.com/datasheet/download/LM4040.pdf#page=2)
specifies ±38 mV over −40 to +125 °C at 100 µA. For a sensitivity screen
add the two current-change limits of 1 and 8 mV, giving 2.453–2.547 V.
Use 68 µA minimum at the extended temperature limit and 15 mA maximum
recommended shunt current. PCB ambient and oil temperature are independent.

D20 and R71 (820 Ω) feed U13 from the [regulated 5 V rail](https://www.ti.com/lit/ds/symlink/tps7b83-q1.pdf).
**D20 source correction** — the sheet 02 datasheet field points to an
[MMBT5401 transistor](https://www.diodes.com/assets/Datasheets/ds30057.pdf).
Use the BOM's [BAV21W-7-F, DS12024 p. 2](https://www.diodes.com/datasheet/download/BAV19W-BAV21W.pdf#page=2).
Its 1.25 V test is at 200 mA. The following low-feed stress case assumes
that drop deliberately. The actual drop near 2 mA needs measurement.

- **Peak NTC** is `B²/(4P)` at R = P, conditional on regulation. Bosch
  gives no dissipation constant here, so temperature rise from
  self-heating remains unknown. **Cold source** at −40 °C sums R57,
  R44 and `P ∥ R`, before U8 resistance. Compare with
  [ST Table 60](https://www.st.com/resource/en/datasheet/stm32g031g8.pdf#page=80)
  at 12 bits, 160.5 cycles and 35 MHz. Verify dynamic settling with the
  actual 8 MHz ADC clock and C11.
- **Margin** starts with `(4.95 − 1.25 − 2.547) / (820 × 1.01)`.
  Subtract the R92/R93 load at their low tolerances (1% and 0.1%),
  `2.547 / (0.99P + R)` and the 68 µA reserve. Use R = 58.1 Ω at
  150 °C and R = 0 for a grounded wire. The result is available for
  leakage and other loads. A negative margin invalidates the assumed
  regulation for that case.
- **24 V** is a hypothetical positive cross on J2.5, arithmetic only.
  Assume U13 holds 2.453 V, zero drops across D20 and D9, +5.05 V feed,
  and R71, R4 and R57 at −1%. Sum feed and injection through R4 and
  R57 with no other loads or clamp events. R4 power is `(24 − 2.453)² /
  (0.99P)`. This overestimates these three currents under fixed assumptions.
  It cannot establish survival, fault duration or actual clamp voltage.
  Keep battery voltage off the sensor pins.

| R4 Ω | Peak NTC mW | Cold source kΩ | 150 °C margin µA | Short margin µA | 24 V sum mA | R4 at 24 V mW |
|---:|---:|---:|---:|---:|---:|---:|
| 1000 | 1.562 | 43.98 | -1133 | -1276 | 27.14 | 469.0 |
| 2200 | 0.710 | 45.10 | 158 | 128 | 15.27 | 213.2 |
| 3300 | 0.473 | 46.07 | 531 | 518 | 11.97 | 142.1 |
| 4600 | 0.340 | 47.17 | 745 | 738 | 10.11 | 101.9 |
| 4700 | 0.332 | 47.25 | 757 | 750 | 10.01 | 99.8 |
| 10000 | 0.156 | 51.18 | 1041 | 1040 | 7.55 | 46.9 |

The 1 kΩ case loses regulation in the low-feed screen. At 2.2 kΩ the
resolution near HOT roughly doubles, but the 24 V sum exceeds the
recommended current and grounded-wire margin shrinks to 128 µA. The
10 kΩ cold source exceeds the 50 kΩ comparison value. At 3.3 kΩ the
peak NTC power rises by about 42% and the return error still exceeds
3 °C. The [fitted Vishay 2010](https://www.vishay.com/docs/20035/dcrcwe3.pdf#page=1)
has a 0.75 W rating at 70 °C subject to film temperature and derating.
R4 dissipation alone cannot qualify the shared clamp path.

On the [isolated bench](../pcb/docs/bench-checks.md#bench-sequence),
check the loaded bias, R71 current, U5D threshold and contact state
with known resistances over the hot range. Compare actual lead and
return drops, raw IN2 and inferred temperatures against instruments.
Repeat with display activity and temperature changes before changing
hardware. No sensor accuracy, vehicle suitability or production approval
follows from this DC model.
