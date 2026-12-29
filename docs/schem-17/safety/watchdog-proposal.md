> **Historical reference.** See the [design history](../../README.md) for the original sources. Use the [current PCB guide](../../../pcb/README.md) for new builds.

# Superseded warning options · Historical comparison only

**26 December 2026 · Placement A · Archived proposal from `c52d40a`**

Both installation alternatives in the illustration were rejected. **Use [SCHEM-18](../../../pcb/README.md) and its [watchdog drawing](../../../pcb/03-watchdog-and-ecu-switch.kicad_sch).** The Bosch replaces F1. The emulator uses the original plug, one pressure wire and local supply sensing. The historical table's six-pin row applies to that parts estimate.

<details>
<summary>Archived comparison, assumptions and sources for the withdrawn configurations</summary>

![Two independent oil devices for the vehicle and two pressure paths from one Bosch for the bench](watchdog-concept.svg)

## Cost of the alternatives

USD for two boards' components and gateway-side cable ends, rounded after totaling. All priced quantities fit immediate LCSC stock at the check. No shopping import was changed.

| Configuration | Two Full | One of each | Two AnalogOnly |
|---|---:|---:|---:|
| Current board | $105.28 | $89.69 | $67.35 |
| Remove only the indicators and drivers | $101.50 | $85.91 | $63.77 |
| Revised electronics, six-pin J2, one pressure wire | $99.01 | $83.42 | $60.62 |
| **Revised electronics, eight-pin J2, two pressure wires** | **$99.70** | **$84.11** | **$61.31** |
| **Factory switch plus display-only gateway** | **$77.40** | — | — |

The eight-pin option saves $5.59 per Full pair before extra protection. About $3.78 of that saving comes from deleting the indicators. Compared with the six-pin proposal, the larger header, mate and extra ESD package add $0.69 per pair. This excludes the extra wires, sealed splices, final battery-short and negative-transient protection, mechanical fittings, sensor, display module, boards, stencil, labor, shipping and taxes. Pricing does not establish a lower installed cost.

### What the factory-switch option entails

- Leave the OEM contact, its return and the original receiver connected as Audi intended. Never parallel a simulated closure across that circuit. The [A4 turbo engine service diagram](https://workshop-manuals.com/audi/a4_mk2/power_unit/4-cylinder_direct_petrol_injection_engine_%282.0_ltr._4-valve_turbo%29_mechanics/engine_lubrication/oil_filter_bracket_exploded_view/) shows a 1.4 bar switch and a ground wire. Verify the actual BGB installation, switch, threads, seat and wiring by VIN. The [related test procedure](https://workshop-manuals.com/audi/a4_mk2/power_unit/4-cylinder_direct_petrol_injection_engine_%282.0_ltr._4-valve_turbo%29_mechanics/engine_lubrication/oil_filter_bracket_exploded_view/checking_oil_pressure_and_oil_pressure_switch/) gives a rising 1.2–1.6 bar band. Falling pressure and the receiver's diagnostic logic remain unmeasured.
- I could not verify a spare BGB oil port or a ready-to-fit adapter. A supported, oil-rated manifold is a possibility. [WOBO TM3-M10](https://wobo.pl/adaptery-czujnikow/1491-trojnik-montazowy-y-m10x1.html) listed at 49.90 zł has an M10×1 outlet and a 1/8-27 NPT branch. [Raceworks RWF-925-02-M10BK](https://raceworks.com.au/fittings/adapters/metric/metric-bosch-sensor-adapter-fittings/) is a Bosch sensor adapter candidate. The [Bosch sensor](https://www.bosch-motorsport.de/content/downloads/raceparts/Resources/pdf/Data%20Sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf) requires a cone seal. Matching pitch alone is insufficient. Verify both interfaces, pressure, hot oil, vibration, physical support and clearance. A common blocked port or leak can defeat both devices. A long dead-end branch may give poor oil-temperature readings.
- Delete the watchdog sheet functions, D5, U15 and its C39. Replace R89 with copper while retaining the sensor eFuse and protected supply. Keep U13, the NTC bias and ADC input networks. Keep J2's six positions, omit both isolated wires and leave those cavities unused. Remove the indicator branches listed in the [original review](README.md#candidate-hardware-changes). This model retains 114 Full placements and has no emulation output or useful AnalogOnly configuration. Recheck the changed analog load, clamp behavior and display heat before use.

## Electronic design for the bench

The single-wire version takes A and B from the same J2 pad and monitors voltage locally. The rejected eight-pin experiment splits the pressure signal into **two conductors at the Bosch end** using a suitable sealed splice. Run them separately where possible. Terminate each on its own board divider. A second splice at the sensor supply provides a high-impedance sense lead. Use approved splices and terminal sizes. Do not double-crimp conductors into a contact specified for one.

| Function | Proposed device | LCSC immediate stock | USD each |
|---|---|---:|---:|
| Supply window, replaces U14's voltage function and U5C's old high limit | [TI TPS3702CX50DDCR](https://www.lcsc.com/product-detail/C2068033.html) | 174 | $2.1620 |
| Extra low-pressure threshold and delay, replaces U14 timing | [onsemi NCV308SNADJT1G](https://www.lcsc.com/product-detail/C556462.html) | 2,322 | $0.5253 |
| Two pressure thresholds, overrange and current check | [TI LM2901BQDRQ1](https://www.lcsc.com/product-detail/C22427715.html) | 89 | $1.3683 |
| Eight-pin right-angle SMT header | [Molex 43045-0809](https://www.lcsc.com/product-detail/C240838.html) | 5,330 | $1.5515 |
| Matching housing | [Molex 43025-0800](https://www.lcsc.com/product-detail/C127351.html) | 16,545 | $0.1295, buy 5 |
| Existing terminals | [Molex 43030-0038](https://www.lcsc.com/product-detail/C259772.html) | 74,400 | $0.0426, buy 100 |

The new supervisor pair costs $2.6873 per board against $3.4915 for the existing U14 alone. The TI window monitor is a catalog part. The [onsemi ordering table, p. 9](https://www.onsemi.com/pdf/datasheet/ncp308-d.pdf#page=9) explicitly lists the **NCV** adjustable version with marking VDJ. The similar NCP308SNADJT1G is in the discontinued section. Confirm the exact ordered device and revision. The separate [NCV308 sheet](https://www.onsemi.com/pdf/datasheet/ncv308-d.pdf#page=5) describes the adjustable option but lists only fixed options in its own order table. Use the more conservative ±2.8% threshold screen.

### Proposed wiring and decisions

All values below are candidates. Reference numbers describe changes from the live watchdog[^source-1]. Neither supervisor is a pin-for-pin replacement. Power all decision devices from analog +5 V with local 100 nF bypass capacitors.

| Path | Connections and nominal function |
|---|---|
| Sensor feed | Keep U1 → R1 → Kelvin shunt R89 → U3 → R37 → Bosch pin 3. Pin 4 returns separately to system GND. Keep U15 and the U5D 5.26 mA nominal current threshold for characterization. Sensor-current limits remain uncertain. |
| Supply check | [TPS3702, pp. 3–6 and 21](https://www.ti.com/lit/ds/symlink/tps3702.pdf#page=21). Pins 5 and 4 to +5 V, pin 2 to ground. SET high selects 4.80–5.20 V. Pins 1 and 6 are active-low open drains on RAW_OK. Take pin 3 through a provisional 1 kΩ R75 from the positive sense wire at Bosch pin 3. Bias the wire low through 100 kΩ on the connector side of R75. An open lead should inhibit. Remove R74 and move D23 away from this input. The old 2.5 V clamp would conduct. |
| Pressure A | Sensor pin 2 → wire A → R32/R33 at 30/30 kΩ, C33 100 nF to ground. U5.7 compares this midpoint against U5.6 from R26/R27 at 84.5/10 kΩ. U5.4 compares the same midpoint against U5.5 from R76/R77 at 11.3/10 kΩ. Keep the separate R54/R3 measurement divider on A. |
| Pressure B | Sensor pin 2 → wire B → R80/R81 at 34.8/24.9 kΩ. U5.9 takes this midpoint. U5.8 takes a new low reference from R78 at 10 kΩ over R79 ∥ R110 at 1 kΩ ∥ 30 kΩ. Use separate 100 nF capacitors on the signal and reference. D23 now protects B, D26 its reference. All three pressure references follow the **local** sensor supply. Avoid coupling B into the ADC mux. |
| Immediate inhibit | Wire the four U5 open collectors and both TPS3702 outputs to RAW_OK. A detected fault pulls low and removes Q4 drive without the release delay. Keep R94/R95 at 10/100 kΩ. Hardwire the paths now occupied by R61–R63 and R42. |
| Extra pressure check and release | [NCV308, pp. 2–5](https://www.onsemi.com/pdf/datasheet/ncv308-d.pdf#page=2) pins 6/2 to +5 V/GND, 5 to the B midpoint, 3 to RAW_OK. Leave CT pin 4 open for a nominal 20 ms delay, remove C38. Pin 1 drives Q1 with R14 at 11.3 kΩ and R82 at 100 kΩ. Both MR high and B above the 405 mV threshold must persist. This extra check has its own internal reference. It shares B's signal divider. |
| Contact | Both Q1 and Q4 must conduct for R7 → U6 LED → Q4 → Q1 → ground. Keep U6, Q3, R5, D5 and the isolated return for fixture comparison only. Keep R66 unpopulated. Measure terminal voltage, polarity, diagnostics and leakage with a representative isolated receiver. [Previous output risks](vehicle.md#electrical-risks-and-decisions) still apply. |

Retain 0.1% resistors in both pressure decision networks. Use 10 ppm/K for 10 kΩ and 1 kΩ, 25 ppm/K for the other decision resistors. R26 grows to 0805. Budget [BAV199-Q](https://assets.nexperia.com/documents/data-sheet/BAV199-Q.pdf#page=4) on D3, D8 and D23–D26 for low leakage. Reuse D7's spare channel on the new pressure wire and budget an additional PESD2CAN for the voltage sense wire. None of these provisions qualifies the circuit for positive or negative battery faults.

**Connector fit needs a layout decision.** The eight positions carry sensor power, ground, pressure A, pressure B, NTC, supply sense and the isolated pair. This is a signal list, with no assigned cavity numbers. [Molex drawing SD-43045-004](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/430/43045/430450209_sd.pdf) gives nail spans of 11.20, 17.20 and 20.20 mm for two, six and eight positions. At the locked Y locations of 61.00 and 76.25 mm, the present 1.05 mm pad gap becomes **0.45 mm of overlap**. Review J1/J2, H1, D5, U6, plug clearance and the isolation boundary together. No anchor was moved. Use a breakout for the first fixture.

### What the calculations show

| Check | Result and limit |
|---|---|
| Restart | With U1 at 4.95 V, 30.7/16/15 mA at R1/R89/U3, two 50 mΩ links and the earlier 0.8 Ω U3 extrapolation, the live screen gives **−1.12 mV**. With 0.50 mV board loss in the proposal it gives **+32.66 mV** locally or **+30.15 mV** sensing remotely with a 0.20 Ω feed. Another 5 mA leaves +19.63 mV remotely. These steady-state margins exclude inrush, ground noise and dropout. |
| Actual voltage at the sensor | The screen uses the larger of ±0.9% of 5 V or the specific trip point, 0.8% maximum hysteresis and ±1.5 µA through 1 kΩ. The falling UV limit can be as low as 4.7535 V. Remote positive sense still leaves **only 3.50 mV** for return lift and error. At 12.5 mA and 0.20 Ω per leg, the Bosch sees 4.7510 V remotely versus 4.7485 V locally. At 0.30 Ω return even remote sensing fails. Worst screened OV is 5.2483 V, only 1.70 mV below 5.25 V. Verify at the Bosch pins. |
| Pressure | At 5 V, 0.5 V + 0.4 V/bar, A and B together give nominal 1.396 bar. The [LM2901B-Q1](https://www.ti.com/lit/ds/symlink/lm2901b-q1.pdf#page=7) screen gives **1.208–1.585 bar** with the illustrative ±0.12 bar sensor error, before harness error. Bosch quotes its pressure tolerance only at 0–100 °C. U5 offset limits also require specific bias and supply conditions. Confirm the actual rising and falling trips. |
| Harness sensitivity | At 5 V with 2.5 mV loss in each leg the pressure estimate becomes 1.205–1.581 bar. Raising just the return drop to 10 mV gives **1.190–1.567 bar**. This misses even the provisional comparison band. The extra voltage sense wire cannot correct ground error. |
| Secondary threshold | B's additional NCV check alone falls at 0.935–1.007 V referred to the input. It catches zero pressure if U5 fails to inhibit. It cannot maintain the complete 1.4 bar characteristic by itself. A/B filtering is about 1.50/1.45 ms before propagation. Recheck dropout, chatter, delay rearming and brief valid pulses. |
| Logic | MR requires low ≤0.3 VDD, high ≥0.7 VDD. At 4.95 V these are 1.485 and 3.465 V. Compare U5's 0.55 V low at the specified test point, nominal 4.50 V pull-up divider output ignoring the internal MR pull-up, and roughly 0.55 mA sink current including the typical MR pull-up. Verify across temperature, unpowered rails and broken links. |
| Current | Nominal open-sensor estimate is 1.37 mA plus about 0.05 mA if the remote sense bias is still connected. The [3.79–6.78 mA detection range](../watchdog-margins.md) still needs measured minimum healthy current. Combined nominal pressure load is 11.99 kΩ, about 0.375 mA at 4.5 V. Verify sensor output drive. |

### Fault coverage at zero pressure

The DC examples assume the Bosch is powered with a stiff 0.500 V output, settled capacitors and valid supply and current. A veto means the logic should deny the command. No physical contact was tested.

| Injected fault | Expected result |
|---|---|
| R26 or R33 open, or equivalent single divider fault on B | The other pressure check vetoes. Evaluated at 0.548 V as well, the high zero-pressure example. |
| One pressure wire open after the splice, with 22 kΩ or 2 kΩ to excitation on the board side of the break | The damaged input can show a valid voltage. The other wire still carries zero pressure and vetoes. The same applies to a single broken branch touching the NTC at the two cold examples. |
| Break between Bosch and splice, then 22 kΩ or 2 kΩ to excitation on the joined leads | **False healthy remains possible.** Both channels see an apparent 3.16 or 9.46 bar. The six-pin concept has this weakness along its entire pressure wire. |
| Both inputs connected to the same stuck 2.5 V output | **False healthy remains possible at an apparent 5 bar.** No voltage-window IC can distinguish these readings from real pressure. |
| Pressure short to excitation on an intact harness | A upper check should veto a full 5 V signal. Characterize partial shorts, source impedance and clamp currents. |
| D5 or the receiving wires shorted together | **False closure bypasses the electronics.** Also test lost ground, shared supply faults, a short on RAW_OK, the MCU driving against A, and the analog-only build. |

**Before connecting a vehicle**, keep the original warning independent. Validate the [bench sequence](vehicle.md#bench-acceptance-sequence) and close the [electrical and thermal findings](vehicle.md). In particular the TPS3702 SENSE pin permits 6.5 V in operation and 7 V absolute maximum. The 1 kΩ provision and 24 V ESD array cannot protect against sustained battery contact. Select and test a separate low-leakage clamp or protected input with the board powered and off. Even a few microamps matter here. Verify negative transients on the pressure inputs, contact voltage and current, inrush, ground shifts and case temperatures. The earlier heat map describes the existing board only.

## Why these parts

- A [TPS3700 dual comparator](https://www.ti.com/lit/ds/symlink/tps3700.pdf#page=6) costs $1.53 with 8,552 listed. Its 387 mV lowest falling and 404 mV highest rising limits cannot meet both requirements using a fixed divider. Even ideal resistors giving a 4.75 V minimum trip could require 4.96 V at restart, above U1's 4.95 V floor. As a pressure detector it still needs external dividers and its threshold references a fixed voltage while Bosch tracks excitation.
- The [earlier divided TPS3703 option](README.md#candidate-hardware-changes) needs a buffer and a new sense network. The stock check found 11 catalog devices and no automotive units. A second quad package on one signal still accepts the same bridged wire. The proposed two-wire approach addresses the cable as well.
- A [Toshiba TLP3107A](https://toshiba.semicon-storage.com/info/TLP3107A_datasheet_en_20230524.pdf?did=67919&prodName=TLP3107A#page=3) could simplify the contact. At $4.44 each and −20 to +85 °C recommended conditions, I would hold it until we measure the actual receiver. Its absolute temperature limits are wider. The present R7 also cannot guarantee the recommended LED drive.

## Reproduction and scope

This proposal compared alternatives to [SCHEM-17](README.md) before the six-wire installation was confirmed. No PCB was produced for the alternatives.

The [LCSC snapshot](watchdog-prices.csv) records manufacturer models, international immediate stock, minimums, multiples and USD tiers through 200 pieces. Public product pages were checked on 26 December 2026. C25105 and C307331 displayed EUR locally. Their USD tier data matched the earlier same-day USD records. No stock reservation. Check stock again before ordering.

The comparison and corresponding Python code are preserved together at `c52d40a`. The current [calculation](watchdog-options.py) now checks SCHEM-17 and the six-wire SCHEM-18 configuration only.

</details>

[^source-1]: [Recovery bundle](../../README.md#recover-earlier-files) · `0276140:archive/schem-17/03-watchdog.kicad_sch`
