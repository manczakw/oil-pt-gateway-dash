> **Historical reference.** See the [design history](../../README.md) for the original sources. Use the [current PCB guide](../../../pcb/README.md) for new builds.

# SCHEM-17 electrical safety review

**26 December 2026 · Placement A at `9cbe863` · Full and AnalogOnly · Bench only**

**Do not replace the Audi oil-pressure switch with this output.** A powered sensor and plausible signal voltage are insufficient to establish pressure. Two individual resistor failures also defeat the low-pressure check. Both builds share this weakness. Neither has a verified automotive temperature range.

**[SCHEM-18 watchdog](../../../pcb/README.md) · [Drawing](../../../pcb/03-watchdog-and-ecu-switch.kicad_sch).** The Bosch replaces F1 and the existing six-wire harness stays. Pressure A and B share the J2.2 terminal. The new circuit catches the two divider opens in the settled DC calculation, but a plausible wrong voltage can fool both checks. Bench validation remains open.

The comparisons below are historical SCHEM-17 calculations. The [withdrawn alternatives](watchdog-proposal.md) at commit `c52d40a` preceded the six-wire decision. Use [the current schematic](../../../pcb/OIL-LINK.kicad_sch) for further circuit work.

[Electrical calculations](check.py) · [Vehicle audit and test sequence](vehicle.md) · [Proposed packs](candidate-packs.csv) · [Live pinout](../watchdog-and-wiring.md#wiring) · [Current margins](../watchdog-margins.md)

## Why the warning can be wrong

The [Bosch PST-F 1 sheet, pp. 1–2](https://www.bosch-motorsport.de/content/downloads/raceparts/Resources/pdf/Data%20Sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf) lists engine-oil compatibility and explicitly calls for signal validation in safety-related use. At 5 V the nominal output is 0.5 V plus 0.4 V/bar. The [Audi A4 2.0 turbo service procedure](https://workshop-manuals.com/audi/a4_mk2/power_unit/4-cylinder_direct_petrol_injection_engine_%282.0_ltr._4-valve_turbo%29_mechanics/engine_lubrication/oil_filter_bracket_exploded_view/checking_oil_pressure_and_oil_pressure_switch/) describes an open stationary switch that closes at 1.2–1.6 bar. Use that only as a comparison pending the BGB VIN, installed switch and actual receiver. The allowable **falling** trip, hysteresis, warning delays and line diagnostics are unresolved.

The watchdog[^source-1] checks a pressure window, sensor voltage and **total** feed current. U5 sinks RAW_OK on a failed check. This interrupts Q4 immediately after detection and drives U14 MR. U14 separately controls Q1 after a delay. Q1 and Q4 are in series with the U6 LED. Neither needs firmware. Both respond to the same pressure decision.

Nominal DC counterexamples assume 5 V excitation, zero harness drop, valid supply and current, U8 disconnected, settled capacitors and no clamp conduction. A pass in this table means the circuit can command closure after the delay. Actual ECU recognition is a separate test.

| State at zero oil pressure | What the live circuit sees | Consequence |
|---|---|---|
| Intact Bosch | 0.500 V at J2.2, 0.125 V at PRESS_CMP | Below U5A's 0.263 V threshold. Inhibit expected. |
| **R26 open** | R27 discharges C12 to ground. 0.125 V lies between 0 and 1.163 V. | **One open component can cause a false healthy command.** |
| **R33 open** | R32 charges C33 toward the 0.500 V signal, inside the 0.263–1.163 V window. | **Another single open can cause the same error.** |
| Sensor still powered, only pressure lead open | R32/R33 and R54/R3 pull the line toward ground. | Inhibit expected after discharge. Check leakage. |
| Same open plus 22 kΩ to J2.3 | 1.887 V, equivalent to 3.47 bar. At 2 kΩ the result is 4.348 V or 9.62 bar. | Both pass. Current monitoring still sees the sensor. |
| Same open plus contact with NTC lead | 1.716 V at −40 °C oil, 1.155 V at 0 °C, 0.770 V at 20 °C | Passes in the two cold examples. Test at actual NTC resistance. |
| Powered sensor stuck at 2.5 V | Valid current and nominal 5 bar reading | Indistinguishable from real 5 bar using static voltage and current alone. |
| D5 short or OEM signal shorted directly to its return | Bypasses the entire output chain | A perfect detector could still leave a false closure. |
| Sensor unplugged with no injected current | About 2.10 mA overhead versus 3.79–6.78 mA calculated U5D trip | Nominal inhibit. Test shorts and return loss separately. |

The two pressure paths present 40 kΩ in parallel with 20 kΩ. A broken lead with a resistor to 5 V can therefore pass for roughly **1–50 kΩ**. A 2.2 kΩ pull-down would reject the 22 kΩ and cold NTC examples but accept a 2 kΩ bridge at 2.43 V. It would also ask the sensor for 2.38 mA instead of 0.34 mA at full scale. Bosch gives no output-drive guarantee here. Do not rely on that modification. A longer delay only rejects shorter faults. A comparator on a second divider could catch some local component failures. A second pressure measurement is needed for a believable stuck signal.

## Loaded startup

U1.3 → R1 → R89 → U3 → R37 → J2.3. U14 senses J2.3 relative to board GND. Insufficient startup margin normally **keeps the contact open**. Lowering its trip point creates a different risk by accepting an undervoltage at the remote sensor.

| DC screen | Live TPS389001 | Proposed window supervisor |
|---|---:|---:|
| Lowest falling inhibit | 4.7635 V | 4.7712 V |
| Highest rising release | 4.9204 V | 4.8960 V |
| Remaining feed plus return allowance to 4.75 V at trip | 13.50 mV | 21.23 mV |
| Restart after copper, ideal links | +1.16 mV | +23.60 mV |
| Restart with 10 mΩ per link | +0.70 mV | +23.12 mV |
| Restart with 50 mΩ per link | **−1.12 mV** | **+21.21 mV** |
| Same plus 5 mA extra on sensor branch | −10.64 mV | +11.70 mV |

Inputs come from the [U1 DC limit](https://www.ti.com/lit/ds/symlink/tps7b83-q1.pdf#page=4), [U14 limits](https://www.ti.com/lit/ds/symlink/tps3890.pdf#page=5) and [routed loss study](../watchdog-margins.md#routed-copper-estimate). The live case uses 4.950 V, 30.7/16/15 mA through R1/R89/U3, 1.0035 Ω shunt and 0.417 mV front loss. The candidate adds 1 mA to all three and uses 0.50 mV copper allowance pending a reroute. The 5 mA step is a sensitivity with fixed copper allowance. Neither includes ground shift, regulator transients, aging or measured inrush. Link values are examples. [TI's 0.8 Ω maximum for U3](https://www.ti.com/lit/ds/symlink/tps2662.pdf#page=7) is specified from 25 mA at 7.5 kΩ ILIM under different bias. Applying it here is an extrapolation.

- At 5 mV outbound and 20 mV return drop the Bosch could see **4.7385 V now or 4.7462 V proposed** at the lowest board trip. Even the proposed circuit needs a measured harness limit. The pressure calculation also shifts with ground. A 10 mV return rise alone moves the nominal trip from 1.382 to 1.362 bar.
- U3 nominally starts at 4.606 V with calculated rising range 4.504–4.748 V. Its 100 nF ramp gives 0.487 V/ms, about 10.3 ms to 5 V and 0.54 mA into 1.1 µF. With 75 nF effective C28 and the high current and gain limits this reaches 0.783 V/ms. Add the actual sensor and harness. The 25.4 mA current limit and 20 mA low comparison point are **not guaranteed inrush margins**. Test retry into partial shorts. Bosch's 2 ms response is a 10–90% figure.
- The current 18 nF CT charge estimate is 15.6–25.8 ms before capacitor error. MR must stay released and excitation valid. Below regulation, check actual drop, immediate inhibit, partial CT discharge, repeated starts and retained charge. The pressure RC alone adds about 1.49 ms for a stiff 4.5 to 0.5 V step before comparator and output delays.

## Candidate hardware changes

These are design proposals, **not fitted parts**. Keep the 1 Ω Kelvin shunt and U3. Preserve the independent Q4 path. Use only analog +5 V for all new logic.

1. **Increase startup margin.** Evaluate [TPS3703A4330DSER](https://www.ti.com/lit/ds/symlink/tps3703.pdf#page=6), a 3.3 V ±4% window supervisor, in place of U14. Use 1 kΩ from J2.3 to SENSE and (1 kΩ + 1 kΩ) ∥ 51 kΩ from SENSE to ground. The nominal monitored center is 5.015 V. Use 0.1%, 10 ppm/K for the three 1 kΩ parts and 1%, 100 ppm/K for 51 kΩ. Sweep ±0.7% thresholds, 0.3–0.8% hysteresis and ±1.58 µA sense plus protection allowance. TI gives 1.5 µA at 5 V and [prefers the 0.8 V version for external dividers](https://www.ti.com/lit/ds/symlink/tps3703.pdf#page=21). That 4% option showed zero immediate stock at [LCSC](https://www.lcsc.com/product-detail/C2866483.html). Verify the 3.3 V part's input loading and hysteresis on hardware.
2. **Rework the local protection and reset.** This is **not pin compatible**. The new pins 1–6 are SENSE, VDD, CT, RESET, GND, MR. Move the bypass and sense network. The present D23 upper clamp to 2.5 V would conduct at the new 3.3 V sense level. Require a separate low-leakage clamp with defined current sinking under battery shorts, including board-off, and verify both pin limits. Simply injecting into the 5 V rail risks back-power. The candidate OV trip can reach 5.262 V. Keep U5C's independent high inhibit and validate its [5.066–5.242 V screen](../watchdog-margins.md). Neither prevents U3 from powering a sensor above 5.25 V during a regulator fault.
3. **Keep the hardware delay.** Use 6.8 nF at CT, nominal 21.35 ms per [TI §9.1.2.2](https://www.ti.com/lit/ds/symlink/tps3703.pdf#page=19). The new MR needs ≤0.3 V. [U5 can specify 0.55 V low](https://www.ti.com/lit/ds/symlink/lm2901b-q1.pdf#page=7) at the table test point. Add an [SN74LVC1G17-Q1 Schmitt buffer](https://www.ti.com/lit/ds/symlink/sn74lvc1g17-q1.pdf#page=6) plus local 100 nF between RAW_OK and MR, leaving Q4 driven directly by RAW_OK. Its 0.1 V low rating at 100 µA covers the typical 100 kΩ MR pull-up load. Check the actual low, high, startup and digital-off state. Reset assertion must restart qualification. A stuck buffer must not bypass Q4.
4. **Tighten the pressure decision.** Keep R32 at 30 kΩ and make R33 30 kΩ precision. Set R26/R27 to 84.5/10 kΩ, R76/R77 to 11.3/10 kΩ. This doubles the comparator signal and reduces the input-referred effect of its offset. R26 needs 0805 in the sourced option. Recheck C33's time constant, now 1.5 ms, and the changed 15 kΩ harness load. Hold C12 and C33 changes until timing is measured.
5. **Reduce leakage.** Evaluate the existing [BAV199-Q](https://assets.nexperia.com/documents/data-sheet/BAV199-Q.pdf#page=4) family on D3, D8, D24 and D25. Its 80 nA limit at 75 V and 150 °C gives a useful screening value. Its higher forward drop can violate negative pin limits. Do not release that substitution without a harness transient solution. [BAT54S-Q](https://assets.nexperia.com/documents/data-sheet/BAT54S-Q.pdf#page=3) gives 2 µA at 25 V and 25 °C. That is neither a prediction at the divider voltage nor a hot guarantee. Opposing leakage currents subtract. About 11.6 µA net sinking at D8 alone would put a direct 5 V short at the nominal high threshold. About 14.6 µA at D24 alone could mask zero pressure.
6. **Remove temperature-limited indicators.** Omit D13–D16 and D22 with R39, R40, R41, R46, R83, R84, R86–R88 and Q2. Retain the functional gate pull-downs, including R82 and R95. Check signals on the fixture. The [vehicle audit](vehicle.md) explains why.

### Pressure error budget

The calculation sweeps independent resistor tolerance and drift through 100 K from 25 °C. It adds ±5.5 mV comparator offset and up to 50 nA per input, with two inputs loading PRESS_CMP. The [LM2901B-Q1 offset limit](https://www.ti.com/lit/ds/symlink/lm2901b-q1.pdf#page=7) starts at 5 V supply and a specified common mode. Characterize below 5 V and at the real input voltages. All rows assume a stiff source at 5 V with zero harness error.

| Screen | Low trip from electronics | Including ±0.12 bar example | Upper cutoff at J2.2 |
|---|---:|---:|---:|
| Live, ideal clamps | 1.216–1.553 bar | **1.096–1.673 bar** | 4.406–4.909 V |
| Live, ±2 µA net per midpoint for sensitivity | 0.884–1.900 bar | 0.764–2.020 bar | 4.286–5.032 V |
| Precision network, ±80 nA per midpoint | 1.327–1.465 bar | **1.207–1.585 bar** | 4.647–4.743 V |

Bosch specifies ±1.2% full scale only at 0–100 °C. Applying 1.2% to the 10 bar span is the ±0.12 bar example. Cold and hotter oil need measurements. The candidate's tiny margin against the provisional Audi band can disappear with cable offsets. It still accepts **2.027 V** on the 22 kΩ fault. Nominal no-sensor overhead rises from 2.102 to 2.727 mA, or 3.060 mA with a pressure-to-excitation short. Compare this with the existing minimum trip of 3.786 mA. Measure leakage, eFuse current, the [INA180A4](https://www.ti.com/lit/ds/symlink/ina180.pdf#page=8) offset and gain, and the real healthy minimum before deciding on R92. Bosch lists 12.5 mA with no guaranteed minimum.

### Optional second pressure check for the bench emulator

The precision changes leave a single decision path. To catch the two identified opens, add a second [LM2901B-Q1](https://www.ti.com/lit/ds/symlink/lm2901b-q1.pdf) package on analog +5 V with local 100 nF. Use two sections and bias the unused inputs to defined, unequal in-range levels. Give this pair its own 30/30 kΩ signal divider directly from J2.2, 84.5/10 and 11.3/10 kΩ references from J2.3, filters and clamps. Keep separate traces back to the connector. Do not share PRESS_CMP, C12, the ADC path or the first pair's references. Sink RAW_OK directly on either fault. The two windows must both agree before Q4 and the delayed Q1 can drive U6. Check one active sink against all pull-ups, including during brownout.

With one R26 or R33 open the intact window still rejects 0.500 V and 0.548 V in the nominal model. Verify each failure in either channel. Test trip spread, startup and release again. Signal loading becomes 12 kΩ. The calculated unloaded current at R89 rises to 3.014 mA, or **3.431 mA** for a pressure-to-excitation short, only 0.355 mA below the screened minimum trip. Recheck that margin, the extra comparator supply current through R1, filter timing and heat before selecting this option. The startup table evaluates the first proposal only.

**Remaining common faults.** A powered open plus 22 kΩ to excitation still looks like **3.16 bar**. A stuck 2.5 V still looks like 5 bar. Both comparators also share the supply, return, RAW_OK and contact path. The extra circuit is useful for developing the emulator. With F1 retained, spend the money on a sound pressure connection first.

## Component budget for two

| Pair | Live LCSC list | Changes 1–6 | Changes 1–6 plus second window |
|---|---:|---:|---:|
| Full | $105.28 | $101.17 | $104.55 |
| One of each | $89.69 | $85.58 | $88.96 |
| AnalogOnly | $67.35 | $62.25 | $65.63 |

These are **partial redesign budgets**. No allowance for the unresolved clamp, extra harness or plumbing, freight, tax, assembly, PCB or stencil. The [candidate pack record](candidate-packs.csv) uses the LCSC international public product listings checked on 26 December with USD price tiers, immediate stock, minimums and multiples. Only 11 [window supervisors](https://www.lcsc.com/product-detail/C2861205.html) showed immediate stock. The automotive version [C1850327](https://www.lcsc.com/product-detail/C1850327.html) showed none. The catalog version is a bench candidate. Refresh the quote after redesign. No order has been placed.

Reuse R75 and R80 packs for three divider resistors, the former R110 code for R77, the R78 pack for R33, and the existing bypass pack. Count a second ten-piece diode pack. The estimate conservatively retains a D23 package allowance. [Calculation](check.py) credits only packs eliminated from the [existing baskets](../lcsc-jlcpcb-2026-12-26.md). The optional duplicate costs $3.38 per pair using two more [U5 packages](https://www.lcsc.com/product-detail/C22427715.html) and five [10 kΩ precision resistors](https://www.lcsc.com/product-detail/C852332.html) at the original unit prices, with remaining parts taken from pack surplus. Board area and routing have not been checked. If both Full boards are monitoring only, omitting U6, Q3, D5, R5 and R7 from both saves another **$6.13** with no ECU output available. Keep those parts for bench comparison if testing the emulator.

## Evidence and scope

The owner requested review of the existing placement project only. This is the findings checkpoint for the same two bench variants and BGB installation. No electrical change or fabrication approval is implied. Local KiCad 10.0.8 matches the KiCad 10 file generation. ERC, refilled DRC and schematic parity reported zero issues. The variant checks confirmed 119 nets, 485 pin memberships and 176/96 fitted parts. KiCad checks connectivity. The calculations use Python 3.13.5. No vehicle, pressure rig, calibrated inrush trace, transient model or hot/cold hardware test was available.

From the placement directory run `python3 safety/check.py`, `python3 watchdog-margins.py` and `python3 verify-builds.py` with KiCad on PATH or KICAD_CLI set. The first script checks the parts snapshot, calculates the cases above and totals the hypothetical packs. Use the [thermal reproduction steps](../thermal/README.md#reproduction) then `python3 safety/locations.py "$work/board.json" "$work/current"` for the [land averages](lands.csv). The placement schematic, PCB, BOMs and shopping imports remain unchanged.

[^source-1]: [Recovery bundle](../../README.md#recover-earlier-files) · `0276140:archive/schem-17/03-watchdog.kicad_sch`
