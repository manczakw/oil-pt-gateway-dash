> **Historical reference.** See the [design history](../README.md) for the original sources. Use the [current PCB guide](../../pcb/README.md) for new builds.

# SCHEM-17 · Sensor voltage and current checks

**26 December 2026 · Placement A, split supply · Calculated for bench testing**

Sensor[^source-1] · Watchdog[^source-2] · [J2 pinout](watchdog-and-wiring.md) · [Python 3 calculation](watchdog-margins.py)

**Vehicle use on hold.** See the [electrical safety review](safety/README.md) for the loaded startup calculation including both links, single-component false closures at zero pressure and a candidate hardware revision. Both variants still use the circuit evaluated below. Use an isolated receiver simulator during the [bench tests](safety/vehicle.md#bench-acceptance-sequence).

The [SCHEM-18 schematic](../../pcb/README.md) monitors the board end of J2.3. The [updated calculation](safety/watchdog-options.py) estimates +32.66 mV local restart margin under the same 50 mΩ link assumptions and a 0.50 mV board-loss allowance. At the lowest screened undervoltage threshold, just 3.50 mV remains for the combined harness feed and return drops. Measure at the sensor.

**Loaded restart remains marginal.** With the extended temperature screen, about **1.2 mV** remains after U3, R89 and [estimated copper loss](#routed-copper-estimate). The two zero-ohm links alone could use that up. A failed restart can keep the contact open even with healthy oil pressure. Verify cold start and hot restart under load in both builds. The [Bosch PST-F 1](https://www.bosch-motorsport.de/content/downloads/raceparts/Resources/pdf/Data%20Sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf) needs 4.75–5.25 V at its own terminals. The watchdog senses on the PCB.

**Temperature scope.** The [thermal simulation](thermal/README.md) gives 95.5 °C on Full and 89.6 °C on AnalogOnly for U13 at 16 V, 80 °C local ambient and reference cooling. The new reference covers these temperatures. The wider electrical screen exposes tighter startup and inhibit margins. It does not qualify the other components or the complete assembly.

## What changed

The earlier [sharing analysis](power-options.md) found that U14 could require 4.962 V even before leakage and thermal drift, while U1 could supply as little as 4.90 V. The [TPS7B83-Q1](https://www.ti.com/lit/ds/symlink/tps7b83-q1.pdf#page=4) provides a 4.95–5.05 V DC design range at its output under the data sheet's line, load and temperature conditions. The sensor, comparators and warning electronics use this rail. The MCU cannot grant permission to close the contact.

| Check | Nominal | Calculated range | Action |
|---|---:|---:|---|
| U3 UV rising | 4.606 V | 4.504–4.748 V | Enables the eFuse from SENSOR_FEED |
| U3 OV rising | 5.647 V | 5.522–5.821 V | Disconnects sensor power |
| U3 OV falling | 5.271 V | 5.100–5.372 V | Permits recovery at normal high supply |
| U14 UV falling | 4.827 V | 4.763–4.891 V | Inhibits the contact |
| U14 UV rising | 4.856 V | 4.792–4.920 V | Permits the delay once RAW_OK is high |
| U5C OV rising | 5.154 V | 5.066–5.242 V | Pulls RAW_OK low and opens the warning path |
| U5D total branch current | 5.26 mA | 3.786–6.777 mA | Inhibits below threshold |

Run `python3 watchdog-margins.py` from this folder to reproduce the endpoints. The calculation sweeps independent tolerances and signed input errors. It uses −40 to +125 °C, the extended U13 range, and a 100 °C maximum difference from 25 °C. These are engineering screens. Limits measured under different conditions, transient response, copper losses, ground shifts, noise, aging and wiring faults need separate tests.

### Supply and reference

- R6/R15/R24 are 34.8/2.26/10 kΩ, 0.1%. R6 and R15 are 25 ppm/°C, R24 is 10 ppm/°C. Both [TPS26625](https://www.ti.com/lit/ds/symlink/tps2662.pdf#page=6) divider inputs have a ±100 nA allowance. A normal 5.05 V feed now falls below the calculated minimum OV recovery. Higher disconnect voltage is the tradeoff. **U3 can leave the sensor powered above 5.25 V.** U5C inhibits the contact separately. Never test U3 overvoltage by driving the whole 5 V rail above the other ICs' ratings. Isolate the branch and use a dummy load.
- U14 senses through R74 in parallel with R110, 4.7 kΩ and 10 kΩ, over R75 at 1 kΩ. All three are 0.1%, 10 ppm/°C. [TPS389001](https://www.ti.com/lit/ds/symlink/tps3890.pdf#page=5) uses 1.150 and 1.157 V, each ±1%, and 100 nA sense allowance. D23 and D26 are [BAV199-Q](https://assets.nexperia.com/documents/data-sheet/BAV199-Q.pdf#page=4) dual series silicon parts. Use ±80 nA per midpoint based on the 75 V, 150 °C reverse limit. The opposing leakage currents subtract. Their forward drop exceeds the old Schottky drop. Verify negative harness transients and absolute pin limits on a protected fixture. These diodes alone cannot guarantee a −0.3 V clamp.
- R78/R79 are 30/20 kΩ and R80/R81 are now 1.00/4.70 kΩ. All four are 0.1%, 10 ppm/°C except R78 at 25 ppm/°C. With 2.10/10 kΩ the extended screen reached 5.255 V, above the sensor ceiling. The [LM2901B-Q1](https://www.ti.com/lit/ds/symlink/lm2901b-q1.pdf#page=7) screen includes ±5.5 mV offset and ±50 nA per input. The offset specification starts at 5 V. Characterize below 5 V. At the upper corner only about 8 mV separates inhibit from 5.25 V, before dynamic effects.
- [TI LM4050QAEM3-2.5/NOPB](https://www.ti.com/product/LM4050-N-Q1/part-details/LM4050QAEM3-2.5/NOPB) replaces the 85 °C part. U13.1 is the cathode, U13.2 the anode and [pin 3](https://www.ti.com/lit/ds/symlink/lm4050-n.pdf#page=3) returns directly to the anode. Use [15 mV initial and thermal error](https://www.ti.com/lit/ds/symlink/lm4050-n.pdf#page=7) plus 1.2 and 8 mV load changes, giving ±24.2 mV. With the temperature lead grounded through R4, 1.25 V assumed across D20 and 4.95 V at the feed, R71 at 820 Ω leaves about 387 µA before clamp losses, against 65 µA minimum. Measure actual hot current, leakage and injection. Stay below 15 mA. The NTC equation uses measured bias times Rntc / (R4 + Rntc) before ADC loading.

### Sensor overload setting

R34 is a fitted zero-ohm link. R85 at [261 kΩ](https://www.lcsc.com/product-detail/C273794.html) sets about **25.4 mA** using [TI equation 3](https://www.ti.com/lit/ds/symlink/tps2662.pdf#page=20), down from 51 mA. The 1% and 100 ppm/K screen gives 255.78–266.22 kΩ, inside the [267 kΩ maximum](https://www.ti.com/lit/ds/symlink/tps2662.pdf#page=6). A nominal 267 kΩ resistor could exceed it.

[TI's table](https://www.ti.com/lit/ds/symlink/tps2662.pdf#page=7) gives 20–32 mA at **267 kΩ, 24 V input and 1 V drop**. Scaling the upper point by 267/255.78 gives 33.4 mA. The [thermal study](thermal/README.md) rounds this to 34 mA for sensitivity only. Neither endpoint is guaranteed at 5 V with this resistor. C28 at 100 nF gives a nominal 0.487 V/ms ramp. Board C5+C8 at 1.1 µF adds about 0.54 mA to the assumed 15 mA. Measure harness and sensor inrush, minimum healthy current, fast trip, automatic retry, sensor brownout and sustained overload with a protected dummy load. A current-limited short heats U3 differently from a resistive load just below trip.

### Cable and board losses

- The U14 falling minimum leaves 13.5 mV above 4.75 V. This is the entire static budget between the sensed rail and the remote sensor including the return, contact resistance and ground offsets. At 12.5 mA it corresponds to 1.08 Ω for a simple loop before any reserve. Measure at Bosch pins 3 and 4 during dips. A poor return also corrupts the pressure reading.
- At startup 4.950 − 4.920366 = 29.63 mV is available. Assume 16 mA at R89, 15 mA through U3. R89 at 1.0035 Ω costs 16.06 mV. The [TPS2662 electrical table, page 7](https://www.ti.com/lit/ds/symlink/tps2662.pdf#page=7) gives 800 mΩ maximum over temperature at 25–800 mA, 7.5 kΩ ILIM and the table's supply conditions. Using it here costs another 12 mV. **This is an extrapolation** at 5 V, 15 mA and 261 kΩ ILIM. Only **1.578 mV** remains for R1, R37, traces, ground and supply disturbances together.

Reducing the shunt to 0.82 Ω (1%, 100 ppm/K) and changing R92 to 95.3 kΩ would save about 2.7 mV here. Repeating the U5D screen widens the trip range to 3.49–7.18 mA. Keep the 1 Ω part until actual healthy and fault currents are known. Lowering the U14 threshold would also spend the separate 13.5 mV sensor-end allowance.

### Routed copper estimate

**26 December 2026 · [Completed routing](routing-plan.md#completed-routing) · recalculated without teardrops, pending measurement.** The load copper downstream of R89 costs about **0.23–0.26 mV** in the startup example. Adding the U1 output, pre-shunt feed and voltage pickup gives **0.357–0.417 mV**. That leaves approximately **1.16–1.22 mV** of the 1.578 mV allowance for both zero-ohm links, local ground offsets and other disturbances. The U3 resistance extrapolation above still applies. The two scenarios illustrate sensitivity to terminal geometry. Actual results can fall outside this range.

| Front copper, excluding the components | Assumed current | Resistance, mΩ | Drop, µV |
|---|---:|---:|---:|
| U1.3 → R1.1 | 30.7 mA | 0.61–1.05 | 19–32 |
| R1.2 → R89.2 | 30.7 mA | 2.02–2.62 | 62–80 |
| R89.1 → U3.1 | 16 mA | 7.42–7.82 | 119–125 |
| U3.10 → R37.1 | 15 mA | 1.88–2.19 | 28–33 |
| R37.2 → J2.3 | 15 mA | 5.80–6.77 | 87–102 |
| J2.3 → R110.2 pickup | 1.8 mA | 23.61–24.80 | 42–45 |

The model used saved KiCad fills, pads, tracks, via rings and drilled holes. It solved a four-neighbor resistor grid at 12.5 µm pitch with 35 µm front copper and assumed hot resistivity 0.022 Ω·mm²/m, or 0.629 mΩ per square. Each row used two equipotential terminals, first whole lands and then central discs of radius up to 0.12 mm. A second run at 25 µm pitch changed the three-section totals by less than 4 µV. Full segment currents deliberately overestimate downstream demand where smaller branches split off. The pickup calculation uses 1.8 mA for the combined board loads on the common section, including the nominal 1.19 mA supervisor divider. It ends at R110, before the short parallel branch to R74. The front calculation excludes package and solder resistance, other layers, vertical plating and dynamics.

Separately, a 62.5 µm grid on the 15.2 µm In1 fill gave about **1.57 mΩ** between the three J2.6 via rings and the 19 U1 ground spreader rings, or **0.020 mV at 12.5 mA**. This assumes equipotential via groups and no other board current. The estimate omits barrels, local spreads, other returns and shared ground shifts. It cannot predict the offset between the sensor, R75 and U14.

Measure U1.3 to R1.1, both links, R89, U3 and J2.3 relative to the appropriate local grounds at hot restart. Log U14 SENSE and RESET along with the voltage at the Bosch terminals. Test with and without digital load steps. A 50 mΩ example at each link would consume another 2.29 mV at 30.7 and 15 mA respectively. Use a four-wire measurement on the fitted links at temperature. Even 10 mΩ each costs 0.46 mV before ground drop, inrush and noise. Do not claim a guaranteed restart.

## Current monitor and fault cases

The stiffer U14 divider draws about 1.19 mA instead of 0.118 mA at 5 V. R92/R93 are now 75/20 kΩ. The 526 mV threshold compensates for that extra branch current. The screen uses [INA180A4](https://www.ti.com/lit/ds/symlink/ina180.pdf#page=8) gain 200 ±1% plus 20 ppm/°C, an assumed ±1.1 mV input error and ±6.6 mV comparator error including bias. [R89](https://www.yageogroup.com/component-documentation/download/specsheet/RT0603BRD071RL) is 0.1%, 25 ppm/°C, R90–R92 are 1%, 100 ppm/°C and R93 is 0.1%, 10 ppm/°C. The [original current monitor study](../reviews/SCHEM-17-watchdog.md) explains the error assumptions. Bosch lists 12.5 mA without a guaranteed minimum. Require measured separation between maximum faulty current, actual trip and minimum healthy current.

**Analog-only assembly** leaves the display and digital supply unpopulated. On sheet 04 fit only R54, R3, D3, C9 and R72, R73, D21, C34. The first four preserve the pressure loading, filtering and clamp. The others preserve the 100 µA excitation divider and its filter and clamp. Keep the NTC bias R4 on sheet 02. The full assembly with U8 open and this analog-only assembly have the same nominal DC loads in the table. Removing all of 04 is a hypothetical comparison.

| Open pressure wire at 5 V | Full or specified analog-only | All of 04 removed |
|---|---:|---:|
| Pressure load | 13.33 kΩ | 40 kΩ |
| Estimated unloaded branch | 2.102 mA | 2.002 mA |
| Unloaded NTC wire bridged to pressure | 1.848 V | 2.237 V |
| 22 kΩ bridge to excitation | 1.887 V, 2.243 mA | 3.226 V, 2.082 mA |
| 2 kΩ bridge to excitation | 4.348 V, 2.428 mA | 4.762 V, 2.121 mA |
| Direct short to excitation | 5 V, 2.477 mA | 5 V, 2.127 mA |

These nominal calculations assume the sensor is disconnected, neglect clamp conduction, and include 343 µA U3 supply, 80 µA monitor bias and a conservative LED estimate. A direct short to ground gives zero pressure voltage. A sensor supply short instead exercises U3 current limit and U14 undervoltage. Check both cases with a current-limited fixture.

**A powered sensor with an open pressure lead can still hide low pressure.** The current monitor sees the powered sensor. A bridge into the nominal 1.053–4.651 V pressure window can look healthy. Test powered and disconnected faults separately, including the actual NTC resistance, MCU injection, repeated short pulses and cold starts. Observe RAW_OK, WATCHDOG_GATE, excitation and the loaded isolated contact together. Keep an independent warning path until these faults are covered.

[^source-1]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/02-sensor.kicad_sch`
[^source-2]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/03-watchdog.kicad_sch`
