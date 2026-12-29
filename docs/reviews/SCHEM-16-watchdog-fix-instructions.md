> **Historical reference.** See the [design history](../README.md) for the original sources. Use the [current PCB guide](../../pcb/README.md) for new builds.

# Oil-pressure gateway · instructions for fixing the review findings

**Baseline:** commit `ea6ce2a`, SCHEM-16, 70 × 52 mm PCB. This is an implementation plan. The reviewed revision passed KiCad ERC, zone-refilled DRC and schematic parity. Its open issues concern operating margins, fault coverage and assembly.

| Finding | First action | Release criterion |
|---|---|---|
| U14 can hold off a healthy sensor after brownout | Establish the minimum excitation at J2/1 and worst harness drop before selecting R74 | Both undervoltage inequalities below have positive margin |
| U5B can reject a valid full-scale signal | Evaluate a one-resistor change at R76, from 33 kΩ to 31.6 kΩ | Valid full scale passes and a short to excitation inhibits across all corners |
| A resistive harness fault can mimic pressure | Reproduce it on a fixture and decide whether the one-sensor design must detect it | The claimed diagnostic coverage matches the measured behavior |
| Solder can wick into the thermal-pad vias | Choose the via and stencil process with the assembler | The assembly quote and fabrication notes specify the same process |

## 1. Set the sensor undervoltage window at U14

U14 senses board-side `+5V_SENSOR` through R74 (32.4 kΩ upper) and R75 (10.0 kΩ lower). The present nominal falling and rising thresholds are 4.876 V and 4.906 V. A healthy upstream supply is allowed to be as low as 4.900 V. The Bosch sensor requires at least 4.75 V across its own supply and return pins. These are three different measurement points. [TI TPS3890-Q1, Tables 1 and 7.5](https://www.ti.com/lit/ds/symlink/tps3890-q1.pdf) · [Bosch PST-F 1 electrical data](https://www.bosch-motorsport.de/products/sensors/pressure-and-temperature/pressure-sensor-combined-pst-f-1/)

1. Establish the minimum healthy voltage at J2/1 relative to board ground under maximum specified sensor load, temperature and upstream tolerance. Separately bound the drop from that measurement to the voltage **across the sensor pins**, including the return conductor and both connectors.
2. Keep R75 at 10.0 kΩ, 0.1%, and calculate R74 against both requirements. The **lowest falling trip** at J2/1 must exceed 4.75 V plus the worst harness drop and the required fault margin. The **highest rising trip** must be below the minimum healthy J2/1 voltage by the required recovery margin.
3. For each edge, start with `Vtrip = Vsense × (1 + R74/R75)`. TI lists 1.150 V falling and 1.157 V rising, with ±1% threshold accuracy. Use opposite resistor tolerance extremes for minimum and maximum. Budget differential temperature drift, SENSE current, D23 leakage and noise. A net sense-node leakage current of 100 nA changes the board-referred result by about 3.2 mV through R74.
4. **Do not release a nominal-only R74 swap.** For example, 31.9 kΩ / 10.0 kΩ, both 0.1%, gives a minimum falling trip of **4.763 V** and a maximum rising trip of **4.904 V** from IC accuracy and initial resistor tolerance alone. It already misses 4.900 V recovery. If no ratio fits the measured window, retain the present divider for characterization and evaluate a tighter-threshold, 5 V-powered supervisor or improve the guaranteed delivered supply. For a replacement supervisor verify its guaranteed thresholds, hysteresis, power-on behavior, open-drain polarity and release delay before selecting its divider. Recheck the existing upper excitation fault threshold and the sensor's 5.25 V ceiling if changing the supply.
5. Keep C38's release-delay function. Update the schematic notes, MPN and JLCPCB part field together after selecting the values. The original workbook matched **C26974, 1%**, at R74. The current 32.4 kΩ design calls for **C850960, 0.1%**. Any new resistance needs its own verified SKU. [Current R74 specification](https://www.lcsc.com/product-detail/C850960.html)

## 2. Move only the pressure-overrange threshold at U5B

Evaluate **R76 = 31.6 kΩ, 1%** in its existing 0402 footprint. R76 is the upper resistor from excitation to the reference on U5 pin 5. Keep R77 at 10 kΩ, R32 at 30 kΩ and R33 at 10 kΩ. R32/R33 also feed the low-pressure comparator on pin 7. Changing R76 alone preserves the nominal 1.38 bar low-pressure setting and requires no new placement. Source a part with the existing or better voltage, power and temperature ratings and check its actual assembly classification and price.

| R76 | Nominal high trip, as fraction of excitation | Initial resistor-only range |
|---|---:|---:|
| 33 kΩ, current | 93.02% | 90.85–95.25% |
| 31.6 kΩ, candidate | 96.15% | 93.93–98.44% |

The trip ratio is `[R77/(R76 + R77)] × [1 + R32/R33]`. The ranges use R32 at 0.1% and the other three resistors at 1%. At 5 V the candidate trips between **4.696 and 4.922 V** before IC, leakage and temperature errors. Its tight side is detection of a short to excitation, with only **78 mV** remaining at the upper corner.

Before approving the change, calculate both margins at minimum and maximum excitation. Include Bosch's temperature-dependent full-scale error, comparator input offset and bias, clamp leakage, resistor drift, signal loading, harness supply/return drops and measured noise. Refer comparator offset back to the sensor line by multiplying by approximately four. The lowest trip must exceed the highest valid output measured at J2/3. The highest trip must be below the lowest signal produced by the specified short at the sensor end. If either margin closes, tighten the divider tolerances and rerun both corners. Select the least expensive fitted combination that passes. [Bosch PST-F 1 datasheet](https://www.bosch-motorsport.de/content/downloads/raceparts/Resources/pdf/Data%20Sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf) · [TI LM2901B-Q1 electrical characteristics](https://www.ti.com/lit/ds/symlink/lm2901b-q1.pdf)

## 3. Handle the plausible harness fault explicitly

On a current-limited fixture, disconnect the sensor and bridge J2/1 to J2/3 through 22 kΩ. At 5 V, the approximately 13.3 kΩ pressure-input load gives **1.89 V**, equivalent to about **3.47 bar**. Record J2/3, the MCU reading when powered and the loaded J2/5–6 contact state. Repeat with the MCU and 3.3 V absent.

A static voltage window cannot distinguish that reading from real pressure. Keep one sensor. If detecting this fault is required in 5 V-only operation, treat that as a separate hardware design task. One candidate is a brief switched test load and a 5 V analog check of the resulting voltage change. First establish guaranteed sensor drive impedance, permissible loading and settling time, then demonstrate separation from the fault impedance over temperature. Hold the ECU contact in its defined fault state during an inconclusive test. If the behavior cannot be distinguished reliably, record the residual fault explicitly. In dual-rail mode the MCU can flag impossible voltage ratios, but another ADC reading of the same wire adds no independent evidence for this fault.

## 4. Close the layout and assembly findings

- Mark the **36 via centers in solder lands** on the assembly drawing. U1 and U2 each have sixteen 0.30 mm drills in tab pad 2. U3 has four in exposed pad 11. Obtain a price for filled, copper-capped vias in pad and confirm the stencil apertures with the assembler. If that process costs too much, move the open vias outside the paste-covered lands, preserve short copper paths to ground and repeat thermal and layout checks. Confirm first-article solder coverage and voiding against the assembler's agreed criteria.
- Generate Gerbers, plated and nonplated drills, BOM and component positions together from the final saved revision. The reviewed revision had an empty production directory. In the preview verify the 70 × 52 mm outline, four grounded M2.5 mounts, three top fiducials, connector pin 1, passive packages and DNP exclusions. Cross-check R74's approved SKU and D22's intended red indicator against the matched order.

## 5. Run the acceptance test in both power modes

Use one sensor or a ratiometric sensor emulator and a dummy load matching the intended ECU input. Measure the actual contact across J2/5–6. Capture board 5 V, J2/1, the sensor-end supply and J2/3. Start with the MCU absent, 3.3 V off and the debugger disconnected. Repeat with both rails on and log the MCU pressure and voltage channels.

| Stimulus | Required observation |
|---|---|
| Healthy minimum excitation, cold start and brownout recovery, pressure safely above trip | Contact releases from inhibit after the qualified delay, without chatter. Record rising and falling thresholds separately. |
| Pressure below the approved low trip, then slowly rising and falling | Contact inhibits below the limit and crosses within the approved vehicle-specific band in both directions. |
| Maximum valid signal at temperature, then signal hard-shorted to excitation at the sensor end | Valid full scale stays accepted. The short inhibits in both power modes. |
| Sensor open, signal short to return, excitation below and above its approved window | Contact stays in or returns to inhibit. With 3.3 V alive, check that firmware reports the appropriate fault. |
| Pressure held valid while 3.3 V is removed and restored | The 5 V watchdog retains control through both transitions. Scope contact voltage under load for transient false closure. |
| 22 kΩ bridge with sensor disconnected | Record the result against the diagnostic coverage decision in section 3. |

After implementing the accepted changes, run ERC, zone-refilled DRC and schematic parity. Export the netlist and verify U5 pins 4, 5 and 7, U14 RESET and the 5 V watchdog path through Q1/U6. Update the stale U5B open-connection notes in the project documentation once the netlist is checked. The baseline already connects U5 pin 5 to R76/R77. Save the measured thresholds, load, temperature, waveforms and assembly decision with the tested revision.
