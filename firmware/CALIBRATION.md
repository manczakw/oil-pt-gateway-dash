# OIL LINK v0.8.1 · calibrating a FULL Rev J board

**29 December 2026 · no board or harness measurements yet**

The default builds assume nominal divider ratios, a 2,500 mV reference,
a 4,700 Ω pull-up and zero harness compensation. A measured profile is an
explicit, separate build. No image learns a zero at startup, records samples
or changes the independent hardware pressure decision. Do not tune the
readout to make a warning disappear.

## Why measure both dividers

The [Rev J FULL BOM](../pcb/order/FULL-BOM.csv) uses ±1% parts for
[R54](https://yageogroup.com/component-documentation/download/specsheet/RC0805FR-0710KL),
[R3](https://yageogroup.com/component-documentation/download/specsheet/RC0402FR-0710KL),
[R72](https://yageogroup.com/component-documentation/download/specsheet/RC0805FR-0730KL)
and [R73](https://yageogroup.com/component-documentation/download/specsheet/RC0805FR-0720KL).
The two channels can have opposite errors. With actual pressure divider
fraction `dp = R3 / (R54 + R3)` and excitation divider fraction
`de = R73 / (R72 + R73)`, the uncalibrated pressure is approximately
`0.8 × dp / de × (true_bar + 1.25) − 1.25`.

The [corner test](tests/test_calibration.c) evaluates all 16 combinations.
At 1.80 bar, just the divider tolerances give **1.7336–1.8678 bar**.
They can even cause ERR at a true zero. The [PST-F 1 pressure tolerance](https://www.bosch-motorsport.de/content/downloads/raceparts/Resources/pdf/Data%20Sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf#page=1)
alone is ±0.12 bar at 0–100 °C. Component calibration cannot remove sensor
error, drift, electrical leakage, noise or filter lag. The [BGB warnings](WARNINGS.md)
remain provisional.

## Bench sequence

1. Complete [first-board checks](README.md#first-board) first. Use current
   limiting, the isolated receiver simulator and the nominal bench image.
   Keep the real sensor disconnected when injecting signals. Never connect
   the isolated pair at J2.1 and J2.4 to board ground. Keep U3 in circuit.
2. With the OLED off and supplies stable, apply a known midrange pressure
   **voltage** at J2.2. Measure C21, J2.2, J2.3 and the loaded U13 bias
   against board ground. Verify VREFINT-derived VDDA against C21. Resolve
   unexplained offsets, noise or supply faults before proceeding. Measure
   [R4](https://www.vishay.com/docs/20035/dcrcwe3.pdf#page=3) separately,
   unpowered and isolated from parallel paths. The
   [LM4040C25](https://www.diodes.com/datasheet/download/LM4040.pdf#page=2)
   has ±0.5% initial accuracy and also biases the clamp network.
3. At this same fixed operating point use [SWD](README.md#swd-observations)
   to read `bench.raw.pressure` (IN0) and `bench.raw.excitation` (IN6).
   These codes are the last round in each four-round burst. The converted
   values in `bench.latest` include all four rounds. Prefer stable raw
   code means from the external bench checks. The codes must
   correspond to the same meter readings. A single point corrects gain
   only. Independently check several other inputs before trusting it.
4. Run the offline tool from `firmware/`. Set the shell variables
   below to the actual measurements before running the command. The ADC
   inputs are codes. The pressure argument is a voltage in mV.

```sh
python3 tools/calibrate.py --vdda-mv "${C21_MV:?}" --pressure-mv "${J22_MV:?}" --in0 "${IN0:?}" \
    --excitation-mv "${J23_MV:?}" --in6 "${IN6:?}" --bias-mv "${U13_MV:?}" \
    --pullup-ohm "${R4_OHM:?}" && make calibrated
```

The [tool](tools/calibrate.py) accepts decimal meter voltages and mean codes
for the two dividers. U13 and R4 use whole mV and Ω. It calculates
`pressure_gain = 10000 × 4095 × J2.2 / (2 × IN0 × C21)` and
`excitation_gain = 10000 × 2 × 4095 × J2.3 / (5 × IN6 × C21)`.
Both gains round to the nearest integer, with 10,000 representing unity.
Their allowed range of 9,800–10,200 is an engineering check for this board.
An outlier warrants investigation.

The generated `build/calibration.h` contains only the correction constants.
It stays outside Git. Keep a separate record of which board, harness and
conditions they describe. An invalid invocation disables the previous
generated profile with a compiler error. Old ELF files can still exist.
Do not use stale images after a failed build. The nominal images always
ignore the generated header.

Use [the external programmer](ST-LINK.md) and `make flash-calibrated-bench`
only after reviewing the profile. Check `p *bench.cal`, `p bench.latest`
and `p bench.view`. Independently verify the 0, 1.8, 2, 5 and 10 bar
inputs with the correct ratiometric voltage at multiple supplies. Verify
NTC readings against precision resistors at 20, 100, 110 and 120 °C.
Check short, open, rail and PA1 faults. Repeat with the panel active after
its power checks. Leave the calibrated dashboard off until these pass.

## Optional harness corrections

The [wiring](../pcb/docs/wiring.md#wiring) shares Bosch pin 4 between
the pressure circuit and NTC. A raised return can make the NTC read cooler.
Only use these optional inputs with reproducible, independently measured
values. Use the same command with the optional arguments appended. Omitted
corrections are zero. The limits below are software input bounds.

| Argument | Measure under representative conditions | Allowed |
|---|---|---:|
| `--feed-uv` | J2.3 minus Bosch pin 3 under load | 0–20,000 µV |
| `--return-uv` | Bosch pin 4 minus J2.6 under load | 0–20,000 µV |
| `--pressure-uv` | Bosch pin 2 minus J2.2 under load | 0–5,000 µV |
| `--ntc-lead-deciohm` | Signal conductor J2.5 to Bosch pin 5 only, unplugged and unpowered | 0–10 tenths of an ohm |

The sum of feed and return drops is limited to 30,000 µV. Use consistent
voltage units in the following equations. F, G and P are the three measured
drops above. Rwire excludes the shared return, already represented by G.

- Estimated sensor supply is `Vs = V(J2.3) − F − G`.
- Relative pressure output is `Vo = V(J2.2) + P − G`.
- Sensor resistance is `R4 × (Vnode − G) / (Vbias − Vnode) − Rwire`.

`excitation_mv` is the checked board voltage. `sensor_mv` is the checked
estimate at the sensor. Both must pass the 4,750–5,250 mV screen before
pressure is available. The comparison precedes rounding for SWD.
The MCU cannot measure the far end. Voltage drops vary with load and
temperature. A fixed adjustment can introduce error after a harness
change. Recheck across the full range and leave unstable corrections at
zero. Never use a correction to excuse an out-of-spec supply.

## Reproducible evidence

Run `make check` for host sweeps, CLI tests and the three nominal images.
Run `make smoke` for linked-image execution. It also creates a synthetic
profile in a temporary directory, tests both calibrated images and verifies
that the nominal bench and dashboard binaries remain byte-identical.
The [work plan](PLAN.md) separates calculated performance from physical
accuracy. The profile only affects the display and SWD measurement path.
