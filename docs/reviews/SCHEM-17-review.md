> **Historical reference.** See the [design history](../README.md) for the original sources. Use the [current PCB guide](../../pcb/README.md) for new builds.

# SCHEM-17 schematic review · Audi A4 B7 BGB

**26 December 2026 · Placement A at `e889c5f` · Read-only review**

**Resolve false indications of adequate pressure before relying on the emulator.** The owner plans to replace the factory switch. A falsely closed contact can suppress the warning. Keep the factory warning independent until the bench tests and the specific vehicle interface are validated. The proposed checks below use a current-limited fixture, an isolated dummy receiver and a sensor simulator. No vehicle, bench or thermal results are claimed.

Live schematic[^source-1] · [Harness and connector choices](SCHEM-17-harness.md) · [Previous watchdog calculations](SCHEM-16-watchdog-fix-results.md)

## What was checked

KiCad 10.0.8 exported the A2 sheet, XML netlist and fitted BOM from the placement project. The full sheet and individual power, watchdog, interface and MCU blocks were inspected. The ERC and placement DRC reports showed zero violations under the project rules and zero schematic parity issues. The unrouted board still has **296 unconnected items**. There are 101 nets and 393 pin assignments. The exported BOM matched the committed one byte for byte. J4, R49 and R66 remain DNP.

For the next drawing edit, clarify J2/6 as the isolated switch return and change “LCD DISPLAY” to “SPI OLED”. See the harness map for end-to-end pin numbers.

U5 outputs 1, 2 and 14 connect through R63, R62 and R61. U14 pin 6 joins them via R42. Each can inhibit Q1 and the U6 LED. There is no direct MCU command on this gate. The open pressure lead case below shows why the analog measurement path still matters.

## 1. Can a fault look like adequate oil pressure?

At nominal 5 V excitation the valid range at `PRESS_CMP` is **0.263–1.163 V**. R32/R33 divide the sensor signal by four. R26/R27 set the low limit at 5/19 V. R76/R77 set the high limit at 5 × 10/43 V. The following calculations assume the supply interlocks have released, ideal DC inputs and negligible leakage.

| Test case | Predicted mechanism and result | Decision or check |
|---|---|---|
| Sensor disconnected at the far end, pressure and temperature wires shorted together | R4 feeds the pressure load from the 2.5 V reference. The load is (30 + 10) kΩ in parallel with (10 + 10) kΩ, or 13.33 kΩ. J2/3 reaches **1.848 V**, equivalent to **3.37 bar**, and U5 sees 0.462 V. | A sustained false closure is plausible. Record J2/5–6 under load. Review independent sensor-presence detection and separate the pressure and NTC conductors where practical. |
| Sensor disconnected, 22 kΩ leakage from excitation to pressure | The same load gives 1.887 V or **3.47 bar**. This earlier fault still applies. | Test with the MCU unpowered and running. A plausible pressure value alone cannot validate a connected sensor. |
| Open pressure wire plus PA0 driven high with U8 enabled | The [TMUX1511](https://www.ti.com/lit/ds/symlink/tmux1511.pdf) conducts in both directions. PA0 can drive R17 → U8 → R35 → R54 → R32/R33. For example, 2.5 V at D3 pin 3 produces 2.0 V on J2/3 and **0.50 V** at U5. | Compare PB4 low and high with controlled injection at the ADC side. This combined fault differs from a CPU stall with an analog input. Evaluate one-way sensing or higher R35 with ADC acquisition and leakage checks. |
| Simulated zero pressure suddenly shorted to excitation, then restored | With a stiff source, (R32 ∥ R33) × C33 = 0.75 ms. The filtered signal passes through the valid range for **1.82 ms** on entry and **1.51 ms** on clearing. U14 delays excitation recovery only. | Scope the loaded contact and gate. Decide how long pressure must be continuously valid before closure and how quickly low pressure must open the contact. No pulse was measured. |

For the transient calculation the sensor ratios at the two thresholds are L = 4/19 and H = 40/43. The step runs from 0.1 to 1.0 times excitation. The dwell times are τ × ln[(1 − L)/(1 − H)] and τ × ln[(H − 0.1)/(L − 0.1)]. Drive a simulator with the actual sensor disconnected. Repeat under slow ramps and ripple because U5A has no dedicated hysteresis network. A delay alone cannot reject either sustained bridge.

## 2. Does the contact reproduce the BGB switch?

The [A4 engine table](https://workshop-manuals.com/audi/a4_mk2/power_unit/4-cylinder_direct_petrol_injection_engine_%282.0_ltr._4-valve_turbo%29_mechanics/technical_data/technical_data/engine_data/) includes BGB. The [F1 workshop procedure](https://workshop-manuals.com/audi/a4_mk2/power_unit/4-cylinder_direct_petrol_injection_engine_%282.0_ltr._4-valve_turbo%29_mechanics/engine_lubrication/oil_filter_bracket_exploded_view/checking_oil_pressure_and_oil_pressure_switch/) describes an open switch with the engine stopped and closure at **1.2–1.6 bar rising**, nominal 1.4 bar. The [bracket drawing](https://workshop-manuals.com/audi/a4_mk2/power_unit/4-cylinder_direct_petrol_injection_engine_%282.0_ltr._4-valve_turbo%29_mechanics/engine_lubrication/oil_filter_bracket_exploded_view/) identifies a switch earth wire. The [wiring index, diagram 078/15, p. 818](https://dms.kfz-verlag.de/pub/more_downloads/en-ebook-audi-a4-8e-0382.pdf#page=15) groups the switch with the instrument cluster. Confirm the fitted part, wire count, receiver and return on this car. The net name `ECU_SWITCH_SIGNAL` alone cannot identify the receiver.

- **Trip point.** The ideal 1.38 bar threshold fits the rising range. At 5.000 V, the input ratio at trip is [R27/(R26 + R27) ± 0.0055/5] × (1 + R32/R33). With independent initial ±0.1% R26/R32 and ±1% R27/R33, the [LM2901B-Q1 §5.7](https://www.ti.com/lit/ds/symlink/lm2901b-q1.pdf) offset screen gives **1.278–1.487 bar**. Allowing ±1.2% of the [Bosch 10 bar span](https://www.bosch-motorsport.de/content/downloads/raceparts/Resources/pdf/Data%20Sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf) over 0–100 °C widens this to **1.158–1.607 bar**. The previous conservative ±1.2% of excitation interpretation gives 1.128–1.637 bar. Neither includes harness error, bias, leakage or resistor drift. The comparator offset limit used requires a supply of at least 5 V. Measure closure and release against a calibrated pressure source.
- **High-pressure cutoff.** At initial resistor tolerances the R76/R77 threshold spans 90.85–95.25% of excitation referred to the signal. Margin above 90% full scale is small. Test legitimate full scale and a sensor-end excitation short. Retain the earlier rejection of a 31.6 kΩ ±1% R76-only swap pending a new calculation.
- **Closed voltage.** Current flows from J2/5 through Q3, R5 and U6 to J2/6. R5 alone drops 0.85 V at 1.25 mA or 1.36 V at 2 mA. [Vishay U6, p. 3](https://www.vishay.com/docs/84433/voma617a.pdf) specifies up to 0.4 V saturation at 5 mA LED current and 1.25 mA collector current under its test conditions. [Q3](https://www.infineon.com/assets/row/public/documents/24/49/infineon-bss159n-ds-en.pdf) also affects the result. Measure original polarity, open voltage, closed current, accepted low level, diagnostic pulses and timing. Reproduce the load on the bench before connecting the gateway.

## 3. Will the sensor supply start and recover?

| Circuit | Calculated result | What to verify |
|---|---|---|
| [U3 TPS26625, §§7.5 and 9.3.2](https://www.ti.com/lit/ds/symlink/tps2662.pdf) | R6/R15/R24 = 33/1.5/10 kΩ. Nominal UV startup 4.64 V. Overvoltage disconnect at 1.20 × 4.45 = **5.340 V**, reconnect below 1.12 × 4.45 = **4.984 V** typical. Returning to 5.000 V after a trip can leave the sensor off. | Test U3 separately with a dummy load and isolated supply, including recovery to 4.90/5.00/5.10 V. Avoid overdriving the shared rail. Monitor FLT, +5V_SENSOR and the contact. |
| [U14 TPS389001DSET, pp. 3 and 5](https://www.ti.com/lit/ds/symlink/tps3890.pdf) | R74/R75 = 32.4/10.0 kΩ. The 1.150/1.157 V thresholds, ±1% IC error and ±0.1% resistors give **4.820 V minimum falling and 4.962 V maximum rising**. [U1](https://www.onsemi.com/pdf/datasheet/ncv4274c-d.pdf) can be as low as 4.900 V before losses. | Measure both supply ends under load and during crank. Distinguish U3 off from U14 holding the contact open. Review the delivered voltage window before changing the divider. |
| U5C high limit | (2.5 × R81/(R80 + R81) ± 0.0055) × (1 + R78/R79) gives **5.081–5.252 V** with ideal reference, ±0.1% R80 and ±1% R78/R79/R81. This overlaps 5.10 V normal high and the 5.25 V sensor ceiling. | Include [U13 reference error and temperature range](https://www.ti.com/lit/ds/symlink/lm4040.pdf), diode leakage and drift. U5C inhibits the switch. U3 alone controls sensor power. |

U3 screening with independent ±1% resistors, ±100 nA input leakage and TI threshold limits gives 5.164–5.566 V disconnect and 4.769–5.137 V reconnect, excluding drift. For OVP threshold V, define leakage into the pins as positive. The corresponding input is V + (V/R24 + Iovp) × (R6 + R15) + Iuvlo × R6. The Bosch normal supply window is **4.75–5.25 V at the sensor**. These screens provide no guarantee of operation throughout it.

## 4. Remaining power, monitoring and display checks

- **Input and thermal.** See the [branch fuse and cranking plan](SCHEM-17-harness.md#branch-protection-and-cranking). Verify D1 transient energy, D2 drop and the U1 input waveform on the actual feed. U3 RTN, GND and EP share board ground. Credit D2 for upstream reverse protection and review negative transients on the long sensor cable separately. Keep the ECU return isolated.
- **Regulator capacitors.** At 25 °C typical DC bias curves suggest about 10–11 µF for [C2 at 5 V](https://www.micros.com.pl/mediaserver/K5SU_22_10xm_MURATA_0001.pdf#page=3), 6.3 µF for [C6 at 3.3 V](https://datasheet.octopart.com/GRM188Z71A106KA73D-Murata-datasheet-140705911.pdf#page=3) and 3.3 µF each for [C24 and C15 at 3.3 V](https://atta.szlcsc.com/upload/public/pdf/source/20201110/C913474_4DF5AD40636EBA2467CAA7A6A4C37EEF.pdf#page=3). Evaluate total effective capacitance with R1/R16 populated and U10 off, ESR and temperature against the onsemi curves. Check load steps and reserve room for rework. Stability is unproven.
- **MCU.** [STM32G031 tables 12, 13 and 60](https://www.st.com/resource/en/datasheet/stm32g031g8.pdf) support PA0 pressure, PA2 NTC, PA6 excitation and PB7 post-D2 voltage. Use transmit-only SPI1 on PA5/PA7 and retain PB4 as analog enable. Keep PA0/PA2/PA6/PB7 analog. Check ADC settling after enabling U8. Start testing with 79.5 cycles or longer at 35 MHz. J4 needs a programming fixture and a target voltage reference.
- **Calibration.** After settling with valid excitation, nominal bar = (0.8 × PA0 code / PA6 code − 0.1) / 0.08. Independent ±1% divider errors alone yield 9.755–10.250 bar at 10 bar. Pressure and excitation filters have different nominal time constants of 2.35 and 1.20 ms. Reject ramp samples. Calibrate R4's 4.7 kΩ bias from the actual 2.5 V node and use the Bosch NTC table. Check R57 and clamp leakage at temperature.
- **OLED.** Follow the [crossed J3 cable map](SCHEM-17-harness.md#continuity-before-power). R52 defaults U10 on. R48 sets about 100 mA typical. [TI table 8-1](https://www.ti.com/lit/ds/symlink/tps22950-q1.pdf) shows FLT can remain inactive during current limiting. Keep all five logic lines high impedance when the OLED is unpowered. Check startup, reset, full-white load, unexpected power loss and fault backfeed. Review hardware isolation if firmware cannot guarantee this. J3 and SWD are low-voltage interfaces.

## Bench sequence

1. Establish the original switch requirements and test the isolated output on a matching dummy load. Verify harness continuity against both remote devices.
2. With the sensor simulator, capture J2/1, J2/3, `PRESS_CMP`, `WATCHDOG_GATE` and **loaded J2/5–6** through the fault cases above. Repeat with MCU supply absent, MCU running and MCU stalled. Include slow sensor-ground loss, open leads, supply dips and reset transitions.
3. Use the results to review sensor validation, fault release and re-enable timing, supply margins and output topology before routing. Repeat KiCad checks after any approved changes. No manufacturing or vehicle release follows from this review.

[^source-1]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/oil-pressure-gateway-placement.kicad_sch`
