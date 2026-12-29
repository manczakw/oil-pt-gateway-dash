# OIL LINK v0.6.0 · static pressure error

**29 December 2026 · FULL Rev J · calculated examples only**

At a true **1.80 bar**, valid readings in the stress sweep span **1.58–2.04 bar**
with nominal firmware and **1.64–1.96 bar** after idealized calibration.
The [LOW advisory](WARNINGS.md) can remain off in either case. Calibration
corrects divider and wiring errors. The Bosch element still contributes
uncertainty, even with a perfect electrical measurement.

## What the MCU can report

Each cell gives **minimum–maximum valid bar · supply rejections / signal
rejections**. Only valid measurements contribute to the range. Subtract
the true pressure for signed error. The displayed digits round further.
The ideal ADC columns have **1,296** trials per cell. Stress includes those
trials and has **34,992** per cell. The grid weights corners equally,
including repeated divider ratios. Counts have no probability interpretation.

| True bar | Nominal, ideal | Calibrated, ideal | Nominal, stress | Calibrated, stress |
|---:|---:|---:|---:|---:|
| 0.00 | 0.00–0.17 · 216 / 438 | 0.00–0.12 · 0 / 432 | 0.00–0.20 · 3780 / 14203 | 0.00–0.16 · 432 / 15702 |
| 1.00 | 0.83–1.18 · 216 / 0 | 0.88–1.12 · 0 / 0 | 0.80–1.22 · 3780 / 0 | 0.84–1.16 · 432 / 0 |
| 1.40 | 1.22–1.59 · 216 / 0 | 1.28–1.52 · 0 / 0 | 1.19–1.63 · 3780 / 0 | 1.24–1.56 · 432 / 0 |
| 1.80 | 1.62–2.00 · 216 / 0 | 1.68–1.92 · 0 / 0 | 1.58–2.04 · 3780 / 0 | 1.64–1.96 · 432 / 0 |
| 2.00 | 1.81–2.20 · 216 / 0 | 1.88–2.12 · 0 / 0 | 1.77–2.24 · 3780 / 0 | 1.84–2.16 · 432 / 0 |
| 3.00 | 2.79–3.22 · 216 / 0 | 2.88–3.12 · 0 / 0 | 2.75–3.26 · 3780 / 0 | 2.83–3.17 · 432 / 0 |
| 5.00 | 4.74–5.26 · 216 / 0 | 4.88–5.12 · 0 / 0 | 4.69–5.31 · 3780 / 0 | 4.83–5.17 · 432 / 0 |
| 10.00 | 9.60–10.00 · 216 / 422 | 9.88–10.00 · 0 / 432 | 9.54–10.00 · 3780 / 13981 | 9.81–10.00 · 432 / 15397 |

- At 1.80 bar, 15,271 of 31,212 valid nominal stress results exceeded the
  LOW entry threshold. After calibration 16,608 of 34,560 exceeded it.
  The sets of valid trials differ. Neither count predicts field failure rates.
- At 1.40 bar every valid result was below LOW. At 2.00 bar a nominal
  reading could still enter LOW. Even calibrated readings may fall short
  of the 2.00 bar clearing threshold. These checks cover one settled sample,
  before [warning persistence and recovery](WARNINGS.md#display-behavior).
- At zero and full scale the sensor tolerance can put the signal outside
  the firmware's accepted span. The model leaves those voltages unclipped.
  A rejected pressure shows ERR. An actual sensor's endpoint behavior
  needs measurement. Simulated zero at key-on can give either LOW or ERR.

## Reproduce the study

From `firmware/`, run `python3 tools/pressure_study.py --check`. The
[script](tools/pressure_study.py) needs the Python standard library and
a Linux C11 compiler (`cc` or `HOSTCC`). It compiles [measure.c](src/measure.c)
in a temporary directory, invokes the actual conversion for each case and
checks this table. It also checks the zero-sensor-error subset with ideal
ADC and known corrections. All those readings must be valid within 0.01 bar.
No measured profile or hardware is used.

### Transfer and input assumptions

1. The [Bosch PST-F 1 sheet, page 1](https://www.bosch-motorsport.de/content/downloads/raceparts/Resources/pdf/Data%20Sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf#page=1)
   gives 0–10 bar relative, a 4.75–5.25 V supply, and ±1.2% full scale
   **at 0–100 °C**. Use pressure offsets of −0.12, 0 and +0.12 bar.
   The wider compensated temperature range gives no basis to extend this
   tolerance to 115 °C or cold starts below 0 °C.
2. With all voltages in the same units, sensor supply `Vs = J2.3 − F − G`
   and `J2.2 = Vs × (0.1 + 0.08 × (true_bar + offset_bar)) + G − P`.
   F is feed loss, G the lift at Bosch pin 4 and P signal lead loss.
   [J2.3](../pcb/docs/wiring.md#wiring) takes 4.80, 5.00 or 5.20 V.
   Use fixed (F, G, P) in mV of (0, 0, 0), (2.50, 2.50, 0.04) or
   (14, 9, 1.2). The middle example corresponds roughly to 0.20 Ω
   conductors at 12.5 mA supply and 0.20 mA signal current. The last is
   the [stressed calibration fixture](tests/test_calibration.c). These are
   illustrative voltage offsets. Actual current and drops vary with load.
3. [Sheet 04](../pcb/04-mcu-and-adc.kicad_sch) and the [board](../pcb/OIL-LINK.kicad_pcb)
   give IN0 a divider fraction `dp = R3 / (R54 + R3)` and IN6
   `de = R73 / (R72 + R73)`. Sweep the 16 independent ±1% corners of
   [R54/R3 and R72/R73](CALIBRATION.md#why-measure-both-dividers)
   (10/10 and 30/20 kΩ) from the [FULL BOM](../pcb/order/FULL-BOM.csv).
   Assume settled high-impedance inputs, PA1 high and U8 enabled.
4. The ideal ADC rounds `4095 × Vin / VDDA` at 3.15, 3.30 and 3.45 V.
   Model VREFINT by scaling a synthetic 1,650-count factory word at 3 V.
   Stress independently adds −7, 0 or +7 counts to IN0, IN6 and VREFINT
   after quantization. This choice takes its scale from the ±6.5 LSB
   characterization at 35 MHz in [ST DS12992, table 61](https://www.st.com/resource/en/datasheet/stm32g031g8.pdf#page=81).
   The board uses 8 MHz. These artificial errors persist across four
   identical rounds and do not establish an ADC or system accuracy limit.
5. Nominal firmware uses unity gains and no wire offsets. Calibrated
   firmware uses the exact simulated offsets and nearest integer gains
   `5000 / dp` and `4000 / de` in units of 0.0001. This assumes perfect
   parameter knowledge. The real [calibration](CALIBRATION.md) has meter,
   fit and drift errors. Static cases exclude leakage, clamp current,
   settling, ripple, temperature drift, harness changes and sensor ageing.

## What remains invisible

A stuck 2.50 V pressure wire at a 5.00 V supply reads 5.00 bar. At
4.760 V on J2.3 it reads 5.31 bar with nominal firmware. Losing 23 mV
on the supply and return places the sensor at 4.737 V, outside Bosch's
range. Only the matching correction rejects that case in this comparison.
U4 cannot observe the remote supply directly or verify contact closure.
Both pressure paths share one wire. Keep the independent hardware decision
and check the [isolated bench fixture](../pcb/docs/bench-checks.md) with
known signals, a metered harness and a separate pressure reference before
interpreting these advisories.
