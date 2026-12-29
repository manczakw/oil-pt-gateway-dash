> **Historical reference.** See the [design history](../README.md) for the original sources. Use the [current PCB guide](../../pcb/README.md) for new builds.

# Oil pressure / temperature gateway: schematic and purchasing review

**Verdict: do not order this revision for vehicle installation.** SCHEM-06 has confirmed electrical and footprint faults. It implements an ECU switch emulator; it does not preserve the older architecture with independent OEM switches. The PCB file is empty. Keep the OEM warning circuits independent on both cars for the first monitor prototype.

Before ordering, correct the seven ESD footprints, remove the overloaded R49, redesign the NTC battery-fault return and rail clamps, remove the BAT_DIV mux bypass, and resolve the comparator/MCU contention. Upgrade the exposed capacitors and validate regulator stability. Procurement also remains incomplete: 31 of 48 fitted MPNs have verified physical LCSC stock, eight have zero stock, and nine lack a verified exact LCSC match.

Recommended direction: retain the MCU, automotive LDOs, sensor eFuse and display switch, subject to the checks below. Add real sensor-supply measurement and a protected NTC bias. Use the stocked resistor substitutions in the CSV. Treat both proposed corrected baskets as **priced portions of a redesign**, not complete approved BOMs. Optional savings include bare test pads and removing status LEDs after their usefulness is measured.

## Scope and evidence

Reviewed 2026-11-22. Purchasing recheck: 19:25 UTC, approximately 20:25 CET, Europe/Warsaw; individual UTC timestamps appear in the CSV. Prices are USD. All KiCad design files were kept read-only.

| Item | Observed state |
|---|---|
| Git | `733df28166774cbf611e25af58f22c3e2e7c5881`, “Finish sch, file cleanup” |
| Active files | `oil-pressure-gateway-pcb.kicad_pro`, `.kicad_sch`, `.kicad_pcb`; `.kicad_prl` is local UI state |
| Schematic | One A2 sheet, SCHEM-06, dated 2026-11-08, KiCad 10; no child sheets |
| Worktree before review | Design tracked files clean. Untracked `libraries/`, review prompt, parent handoff and `gateway-components/` existed already |
| Libraries | Embedded symbol definitions permit connectivity analysis. `libraries/GatewaySchematic.kicad_sym` and `.pretty` exist. The reviewed snapshot lacks one referenced footprint library and both project library tables. |
| PCB | 79-byte empty board; no placed footprints, outline, routing or meaningful DRC/layout review possible |
| Firmware | None in this project to establish ADC settings, boot options, fault handling or display behavior |
| BOM/netlist | Reconstructed from actual placed symbols, cross-checked with exported netlist: 126 physical references, 125 fitted, 48 fitted MPNs plus one DNP MPN, 85 nets |

Local `kicad-cli` was unavailable. The connected KiCad service ran ERC and exported the netlist to temporary review data. ERC reported **166 violations: 7 errors and 159 warnings**. The service returned only the first 30 details, so the whole warning set was not individually classified. Visible warnings include unresolved library references. The seven errors are undriven power symbols: GND, BAT_FUSED, VBAT_PROT, +5V, +5V_SENSOR, +3V3 and DISPLAY_3V3. Supply paths through passive zero-ohm links explain some of these. Add power flags only after verifying each actual source. There are no explicit ERC exclusions; some rule severities are reduced or ignored, including four-way junction and single-global-label checks. ERC does not catch the electrical faults below.

Actual main chain: J1 BAT_FUSED, D1 shunt TVS, D2 series reverse diode, VBAT_PROT, U1 5 V LDO, U2 3.3 V LDO. U3 is supplied by **regulated +5V**, not battery. U3 supplies J2 sensor power. U10 supplies J3 display power from 3.3 V. U12/U13 shunt the main 5 V/3.3 V rails. Pressure and NTC pass through U8; battery sensing is accidentally wired around its switch. U5 drives Q1 and U6 to close an isolated ECU signal-return connection. The old STM6905 supervisor, TLV1701 comparator, 2N7002AK-Q and fault-protected mux are not fitted.

## Findings requiring action

All references below are on root sheet 1. “Blocker” means resolve before ordering this design. “High” means resolve or explicitly constrain the prototype before harness connection.

| ID / severity | References and nets | Evidence and consequence | Smallest practical correction |
|---|---|---|---|
| F01 Blocker | D6,D7,D10,D11,D12,D17,D18 | MPN `ESD2CAN24DBZRQ1` uses SOT-23 DBZ. The assigned footprint is `SC70-3`. Seven parts cannot use the specified land pattern. Datasheet property points to a different XL device. | Use the correct SOT-23 footprint, or DCK SC70 variant after verifying pads. Both exact variants currently have zero LCSC stock. Correct datasheet metadata. |
| F02 Blocker | R49, U10 VOUT | R49 is 100 Ω permanently across 3.3 V: 33 mA, 108.9 mW. The 0402 resistor is rated 62.5 mW at 70°C and less when hot. | DNP R49. U10 already has switched output discharge. Recalculate display load/inrush without the permanent bleed. |
| F03 Blocker | R4,R57,D9, PST_F1_TEMP_NTC,+3V3 | R4 directly returns a harness battery fault into +3V3, bypassing the 10 kΩ ADC resistor and U8. At 24 V: 6.27 mA through R4 plus 2.04 mA through D9; R4 dissipates 130 mW. | Move NTC bias to a protected, current-limited reference path with reverse isolation. Keep the ADC supply/reference relationship known. A diode added blindly changes calibration. |
| F04 Blocker | U12,U13,R10–R13,+5V,+3V3 | Nominal shunt setpoints 5.158 V and 3.398 V overlap regulator tolerance at component corners. LDO source capability greatly exceeds shunt current rating; no current-limiting feed exists. | Use a separately current-limited clamp rail or properly rated overvoltage architecture. Do not simply remove shunts while leaving harness clamp currents on MCU VDD. |
| F05 Blocker | U8 pins8/9,R53,R60,BAT_DIV | Both switch terminals and MCU PB7 share BAT_DIV. The exported netlist confirms a direct short around channel 3. | Rename MCU-side net, e.g. SW_BAT, and connect only U8 drain9 and R60 there. Check netlist after edit. |
| F06 Blocker for emulator | U5,R62,Q1,PRESS_OK,PB0 | Push-pull comparator directly connects through 0 Ω to MCU. Firmware cannot pull this low as a safe veto without fighting U5. Driving high can also defeat comparator intent. | Remove R62 output contention. Add a separate default-off enable in series with the optocoupler LED or a hardware AND function. For initial prototype, disconnect J2/5–6 from the car and retain OEM switches. |
| F07 Blocker | C1,VBAT_PROT; C5,+5V_SENSOR | C1 is 25 V, downstream of a 24 V TVS whose rated clamp is about 38.9 V. C5 is 10 V and directly exposed to a sensor-supply wire shorted to battery. | C1: 100 nF 100 V X7R 0603 candidate below. C5: select a capacitor rated for the agreed fault envelope, preferably ≥50 V with verified effective capacitance. Protect the sensor itself from overvoltage. |
| F08 High | D10–D12,D17,D18; display/SWD/NRST | 24 V standoff protection does not limit directly connected 3.3 V logic to safe levels. Display lines have only 33 Ω series resistance. | Select low-capacitance low-voltage ESD protection using actual clamp voltage at test current; add appropriate series impedance or protected buffers for battery miswiring. Keep 24 V devices only where sustained battery tolerance is needed. |
| F09 High | U3/R6/R15/R24 | Worst corner UV rising reaches about 4.905 V including resistor tolerance and input leakage, overlapping a 4.900 V low 5 V rail. OVP can permit sensor voltage outside Bosch normal range. | Recenter UV/OV windows using guaranteed limits and measured harness loss. Check startup at both temperature extremes and low regulator output. |
| F10 High | U3 RTN5/GND6/EP11 | All three are shorted to board GND. TI explicitly warns that shorting RTN and GND disables reverse-input protection and can damage the part under reverse input. | Implement the intended RTN topology or explicitly rely on upstream protection and remove the unsupported reverse-input claim. Verify every return path before splitting grounds. |
| F11 High | R5,U6,D5,ECU_SWITCH_SIGNAL | An asserted output connected to 14.4 V through 100 Ω would demand 144 mA and 2.07 W in R5 if saturated. U6 collector absolute maximum is 50 mA. | Establish ECU bias/current, then design a current-limited fault-tolerant isolated output. D5 cannot solve sustained short-to-battery while U6 is on. |
| F12 High | U1/U2,C2/C6 | Nominal 22 µF/10 µF MLCC values do not establish minimum biased capacitance or stable ESR over temperature. There is no PCB copper to establish thermal performance. | Check exact capacitor DC-bias data against LDO stability curves; add the required capacitance/ESR and thermal copper, then measure load steps. |
| F13 High | Sensor rail, U4 ADC | No sensor 5 V measurement exists. Pressure is ratiometric to the sensor supply, but firmware cannot currently measure that denominator. | Use spare U8 channel4 and PA6/ADC_IN6 with a protected sensor-supply divider, or add an equivalent dedicated sense path. |
| F14 High | U5, U10, R51, R52, reset | Sensor and display default enabled. No external supervisor or hardware rail-valid gate inhibits ECU “pressure OK.” Loss of 3.3 V can leave the 5 V comparator operating. | Hardware default-off emulator enable based on valid rails and watchdog; configure MCU BOR and display sequencing. Wire sensor shutdown to MCU if low standby is required. |
| F15 High | C1,C3,C8,C10,C13,C14,C17,C18,C21,C25,C28,C29,C32,C33 | These exact Samsung parts are X5R, despite generic schematic text. They do not establish a 125°C board. Connector, optocoupler and OLED have separate lower limits. | Define actual enclosure temperature; retain only within ratings, or replace with qualified X7R parts. Do not infer system rating from MCU suffix. |
| F16 High | Libraries, connectors, all footprints | The missing library prevents reproducing all footprints from the reviewed project. No completed PCB or mating-face harness drawing exists. | Bundle pinned libraries/tables, verify pin1 orientation against drawings and physical mates, and review a routed board before fabrication. |

F01 package evidence: [TI ESD2CAN24-Q1 pin configuration and package options](https://www.ti.com/lit/ds/symlink/esd2can24-q1.pdf). F02/F03 resistor limits: [Bourns CR electrical characteristics and derating](https://www.bourns.com/docs/product-datasheets/cr.pdf). Exact semiconductor sources are linked in the relevant analysis below.

## Sensor and harness

Bosch identifies **0261.544.01F** explicitly in the PST-F 1 documentation. This is exact-suffix evidence. Pressure is gauge pressure, 0–10 bar, with `Vout/Vs = 0.1 + 0.08 Pbar`. Supply is 4.75–5.25 V. Listed supply current is 12.5 mA; the public sheet does not establish a complete guaranteed startup/minimum/maximum current envelope. The quoted pressure accuracy is ±1.2% full scale over 0–100°C. Published overvoltage figures are 16 V, or 18 V for one hour; these are not normal operating voltages. Pressure response and power-on times are approximately 0.8 ms and 2 ms. [Bosch exact product data](https://www.bosch-motorsport.com/products/sensors/pressure-and-temperature/pressure-sensor-combined-pst-f-1/).

| Board J2 | Function | Bosch sensor connector cavity |
|---|---|---|
| 1 | +5V_SENSOR | 3 |
| 2 | Sensor ground | 4 |
| 3 | Pressure | 2 |
| 4 | NTC | 5 |
| 5 | ECU switch signal | Not a sensor cavity |
| 6 | ECU switch return | Not a sensor cavity |

Use the manufacturer mating-face drawing; do not translate this table into a left-to-right wire order. Connector family is trapezoid, Bosch mating item **F02U.B00.751-01**. Exact included terminals, seals, wire range and assembly tooling were not established. The mechanical interface is M10×1 with a sealing cone, 24 Nm tightening torque and 27 mm hex. An arbitrary M10×1 adapter with a washer or thread tape is not an established substitute. Preserve the atmospheric reference opening. No verified source requires a universal horizontal or 45° mounting angle. Obtain installation approval for the selected adapter, oil-port location, connector exposure and vibration. The published compensated temperature range is −40…150°C, with a limited 160°C exposure allowance. Published operating vibration values vary by frequency; the separate high-acceleration qualification test is not a continuous-use rating. IP/moisture performance of the assembled third-party harness remains unverified. [Bosch mechanical, electrical and NTC data](https://www.bosch-motorsport.com/content/downloads/Raceparts/Resources/pdf/Data%20Sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf).

No guaranteed output-load specification was found. The pressure output sees 25 kΩ from R54+R3 in parallel with 40 kΩ from R32+R33: **15.385 kΩ**, about 307 µA at 4.725 V. Verify this with Bosch or a pressure calibrator. Do not infer drive capability from a nominal voltage-output description.

J1/J2/J3 are Molex Micro-Lock Plus 505567-0271/-0671/-0771. Proposed mates are 5055650201/0601/0701, with **5054311000** tin contacts: AWG26–30, insulation diameter 0.78–1.02 mm. Fifteen contacts fill the three board-side harness plugs; add spares separately. These are unsealed cabin connectors, not an engine-bay sealing solution. Published connector operating limit is −40…105°C, with 1.5 A/contact and 30 mating cycles under specified conditions. Verify derating, crimp pull strength and strain relief. No ground-first hot-plug behavior is established. [Molex terminal specification](https://www.molex.com/en-us/products/part-detail/5054311000), [housing/mating information](https://www.molex.com/en-us/products/part-detail/5055650701), [header specification](https://www.molex.com/en-us/products/part-detail/5055670771?display=pdf).

## Power calculations and margins

### Battery input and heat

BAT_FUSED is only a net name: no on-board fuse establishes protection. Specify an external fuse close to the source and verify the wire, connector, TVS and fuse time-current coordination. D1 is before D2, so reverse battery is blocked by D2 while the bidirectional TVS stays inactive at ordinary −12/−14 V. A sustained input above TVS breakdown must clear the fuse without destroying the TVS or connector. Neither TVS peak power nor AEC qualification proves this.

D1's approximately 38.9 V rated clamp is a test-point value, not a guaranteed maximum for every automotive waveform or layout. U1 has a 40 V operating and 60 V transient input rating; therefore it is incorrect to call 38.9 V alone an absolute-maximum violation of U1. C1 is the definite voltage-rating failure. Additional lead inductance, TVS tolerance and source impedance still require measurement. [Liown exact SM8S series sheet referenced by D1](https://www.liownsemi.com/upload/file/contents/2025/05/68244d88655e6.pdf), [onsemi NCV4274C input ratings and thermal data](https://www.onsemi.com/pdf/datasheet/ncv4274c-d.pdf).

For an illustrative 100 mA total 5 V load and 0.5 V D2 drop, U1 dissipates `(14.4−0.5−5)×0.1 = 0.89 W`; at 24 V it dissipates 1.85 W. At 85°C ambient and a 150°C junction ceiling, those require effective thermal resistance below 73 and 35°C/W respectively, before design margin. U2 adds `1.7×I3V3`. Current limiting and thermal shutdown are not operating thermal margins. At 125°C ambient U1's permissible rise is only 25°C. The selected MCU's junction ceiling is lower still.

Cranking below the LDO headroom makes sensor readings invalid; the eFuse does not boost voltage. Use measured rail validity, invalidate displayed pressure, and keep emulator disabled during recovery. For regulator stability, inspect NCV4274C output-capacitance/ESR figures for both variants. Exact effective C2/C6 values, ESR at cold/hot, and stability with the shunts were not verified. PDF graph retrieval was blocked, so this review does not claim that the fitted ceramics are stable or definitely unstable.

With an ignition-switched source removed, standby is dominated by leakage and external backfeed paths. With permanent battery power, the sensor remains enabled through R51 and consumes its operating current; display defaults on through R52 and R49 adds 33 mA. MCU sleep alone cannot yield low system standby. Set a measured key-off budget, such as ≤100 µA for a future permanently powered redesign; the present circuit is not shown to meet it.

### TPS26625 sensor eFuse

R6=300 kΩ, R15=17.4 kΩ and R24=86.6 kΩ form a **three-resistor ladder**. R6 is on +5V, not VBAT. With a total 404 kΩ:

| Threshold | Nominal calculation | Nominal | Corner envelope* |
|---|---|---:|---:|
| UV rising | 1.20×404/104 | 4.662 V | 4.462–4.905 V |
| UV falling | 1.10×404/104 | 4.273 V | 4.118–4.531 V |
| OV rising | 1.20×404/86.6 | 5.598 V | 5.358–5.892 V |
| OV falling | 1.12×404/86.6 | 5.225 V | 4.945–5.441 V |

*Calculated by enumerating each resistor at ±1%, threshold limits and independent ±100 nA input leakage. Temperature coefficient and aging of the resistors are not included; these widen the envelope. Nominal UV hysteresis is 0.388 V and OV hysteresis 0.373 V. Independent endpoint envelopes should not be subtracted to infer guaranteed hysteresis on one device.*

R34=130 kΩ gives `ILIM = 6.636/130 = 51.05 mA` typical. Do not apply a headline ±5% accuracy to this low setting: datasheet tabulated low-current limits differ, and no guaranteed 51 mA endpoint was established. The sensor's listed 12.5 mA leaves ample nominal steady-load headroom, but its maximum/startup draw remains a gap. At 12.5 mA the eFuse's 0.8 Ω maximum on resistance contributes 10 mV drop before the harness. This matters at a sensor minimum supply of 4.75 V.

C28=100 nF gives about 0.487 V/ms nominal output ramp from typical 1.98 µA and gain 24.6: approximately 10.3 ms to 5 V, plus startup delay. Output capacitor charging consumes about 0.54 mA for nominal C5+C8=1.1 µF; add cable and sensor capacitance. Power-good/fault debounce is approximately 58 ms from the stated capacitor equation. These are typical timing calculations, not guaranteed pass bands. Test short-circuit thermal cycling, UV/OV recovery and repeated reconnects. U3 shutdown is only pulled high; it is not connected to MCU firmware control. [TI TPS2662, electrical tables and §9.3 operating functions](https://www.ti.com/lit/ds/symlink/tps2662.pdf).

Reverse-output blocking can limit current from a battery-driven sensor wire into +5V, but does not lower that wire's voltage or protect C5 and the Bosch sensor. Datasheet reverse leakage can reach 102 µA under its specified OUT=24 V, IN=0 V condition. Separately, tying RTN to GND compromises reverse-input protection as described in F10; do not conflate these two protection mechanisms.

### Display switch and rail clamps

For U10, R48=10 kΩ gives `ILIM = 1.18×10^−1.072 = 0.100 A` typical. R49 alone consumes one third of this. A 50 mA display plus 33 mA bleed leaves only about 17 mA typical inrush margin. Actual minimum limit and maximum display startup current must be measured/checked. U10's FLT reports the conditions defined by the device, not a general rail-valid signal; do not assume it immediately flags every current-limited state. [TPS22950-Q1 electrical characteristics, §8.3 and application equation](https://www.ti.com/lit/ds/symlink/tps22950-q1.pdf).

U12 and U13 use `Vref(1+Rtop/Rbottom) + Iref Rtop`. Ignoring Iref initially gives 5.1584 V and 3.3976 V. With Vref=1.221 V and adverse 1% resistor ratios, their low thresholds are about 5.003 V and 3.3035 V. Compare LDO upper outputs 5.10 V and 3.366 V. This admits normal-operation contention, not only a rare transient. TLV431 recommended cathode current is at most 15 mA and absolute maximum is 20 mA, whereas the LDO can source hundreds of milliamps. Voltage dependence, reference current and capacitive stability also need inclusion. [TLV431B-Q1 §§5.3–5.7 and shunt application circuit](https://www.ti.com/lit/ds/symlink/tlv431b-q1.pdf).

## Analog measurement

### Pressure

R54=10 kΩ and R3=15 kΩ give gain 0.6 and Thevenin resistance 6 kΩ. C9=470 nF gives τ=2.820 ms, cutoff=56.44 Hz and 10–90% rise time=6.20 ms. R35=330 Ω is **after** C9 and the clamp; it does not change the DC divider or materially limit external clamp current. At nominal 5 V sensor supply, ADC input is 0.300–2.700 V. Across Bosch supply limits and 1% divider corners, it is approximately 0.2827–2.8576 V, excluding sensor accuracy and loading. This fits the normal ADC range.

For a 12-bit, 3.3 V ADC, one code is 0.8057 mV, equivalent to **0.003357 bar** at nominal scaling. Divider gain corners are 0.59518 and 0.60478. Their full-scale pressure effect is about ±0.090 bar. A 5% sensor-supply error interpreted as fixed 5 V gives up to ±0.5625 bar at 10 bar. Independent ±2% sensor and ADC rails can contribute roughly −0.441/+0.459 bar at full scale before divider, sensor and ADC errors. Bosch's ±0.12 bar pressure accuracy is already larger than a few ADC codes. A 0.01 bar display digit is not a 0.01 bar accuracy claim.

Correct conversion is `P = ((Vadc/k)/Vsensor − 0.1)/0.08`. Measuring VREFINT helps estimate MCU ADC reference; it cannot reconstruct the remote sensor supply. Add a divided sense of +5V_SENSOR, preferably accounting for harness drop, and calibrate both divider gains. Two-point electrical calibration removes much of the resistor/ADC gain and offset error, not sensor temperature drift or unknown ground offsets.

### NTC

R4=3.3 kΩ biases the sensor NTC from +3V3. There is **no lower divider resistor after R57**. ADC gain is unity, not 0.6. Normal DC is `Vntc = V3V3×Rntc/(3300+Rntc)`. Because bias and ADC reference share the rail, the resistance calculation `Rntc=3300×code/(4096−code)` is ratiometric, subject to ADC errors and leakage. Use the Bosch lookup table with interpolation; a single guessed beta value is not an exact curve.

| Temperature | Nominal NTC | ADC voltage at 3.3 V | Approx. °C/code* | NTC dissipation |
|---:|---:|---:|---:|---:|
| −40°C | 44,864 Ω | 3.074 V | 0.053 | 0.211 mW |
| 0°C | 5,784 Ω | 2.101 V | 0.024 | 0.763 mW |
| 20°C | 2,480 Ω | 1.416 V | 0.025 | 0.808 mW |
| 80°C | 323.4 Ω | 0.2945 V | 0.103 | 0.268 mW |
| 100°C | 186.6 Ω | 0.1766 V | 0.182 | 0.167 mW |
| 120°C | 113.3 Ω | 0.1095 V | 0.316 | 0.106 mW |
| 150°C | 58.1 Ω | 0.0571 V | 0.607 | 0.056 mW |

*Finite differences from the nominal Bosch 10°C table, not sensor accuracy. Four ADC codes correspond to about 0.73°C at 100°C and 2.43°C at 150°C. The STM32 ADC table's ±4 LSB figure has specific test conditions, including 25°C; it is not a blanket full-temperature system guarantee. NTC curve tolerance and dissipation constant were not established, so absolute temperature accuracy/self-heating in °C cannot be certified.*

R57 plus the parallel bias/NTC resistance gives about 10.06–13.07 kΩ over −40…150°C; open sensor gives 13.3 kΩ. C11 cutoff is about 25.5–33.7 Hz, with open-sensor τ=6.251 ms. Sensor thermal response in oil is about 9 s, much slower than this filter. Peak NTC power with a 3.3 kΩ pull-up is `3.3²/(4×3300)=0.825 mW`; using 5 V with the same resistor raises this to 1.894 mW and needs ADC scaling. Bosch's recommended 4.6 kΩ bias is another option, but changes sensitivity and fault current. Keep the 3.3 V ratiometric concept while protecting its feed.

Open NTC approaches full-scale; short approaches zero. At 150°C valid nominal voltage is only 57 mV, so do not set a broad low-code fault threshold that rejects hot oil. Calibrate valid range plus sensor/ADC tolerance, then use persistence and separate electrical fault flags. Sensor-ground loss must invalidate both channels even when one reading looks plausible.

### Battery and acquisition

R18=100 kΩ/R19=10 kΩ give 1/11 gain, 9.091 kΩ source resistance and C16 cutoff=37.25 Hz. τ=4.273 ms and 10–90% response=9.39 ms. At 14.4/24 V on VBAT_PROT, ADC voltages are 1.309/2.182 V. One ADC code corresponds to 8.86 mV at VBAT_PROT. Divider tolerance alone contributes roughly ±1.82%, or ±0.26 V at 14.4 V. This input measures battery **after D2**, so the diode's variable drop must not be silently treated as raw battery voltage.

The 0805 top resistor's 150 V working-voltage rating is adequate for a verified ≈39 V clamped envelope, but pulse energy and creepage still require checking. At 38.9 V with the divider unclamped, R18 dissipates about 12.5 mW. Two series 49.9 kΩ resistors could divide voltage/pulse stress and spread heat, but add a footprint and ratio change: total99.8 kΩ gives gain0.091075 instead of0.090909. Choose the stack only against a defined pulse profile; it does not solve VDD backfeed or BAT_DIV's bypass.

Configure PA0/ADC_IN0, PA2/ADC_IN2 and **PB7/ADC_IN11** as analog. PB7 is valid on the exact UFQFPN28 package. PA6/ADC_IN6 is free. A first-order 12-bit half-code settling estimate is `ln(8192)×Rsource×Csample`. With 5 pF typical sample capacitance and 13.63 kΩ, this is about 0.614 µs before internal switch resistance and worst-case capacitance. Start with 160.5 ADC cycles at a 16 MHz ADC clock (10.03 µs), discard the first sample after mux/rail switching, and verify against the datasheet acquisition table. The 470 nF local reservoirs greatly reduce charge kickback but require several RC time constants after a real input change. Do not sample rapidly and mistake a stale RC voltage for valid restored pressure. [STM32G031 DS12992, pin table and ADC electrical/acquisition tables](https://www.st.com/resource/en/datasheet/stm32g031g8.pdf).

### Leakage and clamp choice

Net leakage of 1 µA at the pressure clamp changes the input by about 6 mV, or **0.025 bar**. At 100°C NTC, 1 µA through about10.18 kΩ produces roughly 2.3°C error using the local slope. Thus even microampere leakage matters more than nominal ADC resolution. Measure the complete leakage budget at the actual reverse bias, temperature and humidity; include both clamp legs, mux, ADC and board contamination.

BAT54S-QR is a series dual, pins1/2/3 matching the ground/positive-rail/midpoint arrangement. Its 25°C maximum forward drop is 0.32 V at 1 mA, and reverse leakage is specified at a different, much higher reverse test voltage. This does not guarantee a 3.62 V clamp at every current or temperature. Cold increases forward voltage; hot increases leakage. [Nexperia BAT54S-Q characteristics and curves](https://assets.nexperia.com/documents/data-sheet/BAT54S-Q.pdf).

`BAS70-04,215` is pin-compatible SOT-23, with lower specified reverse leakage at its test condition, but 0.41 V maximum at 1 mA. It worsens clamp headroom; it is not an unconditional improvement. `PMEG2010ER,115` offers low forward drop but is a single SOD123W rectifier with much larger leakage specification and a different footprint. It is inappropriate as a blind precision-ADC substitute. Neither candidate's hot curve was visually verified at the calculated bias, so no numeric hot-leakage guarantee is invented. [BAS70-04 table7](https://assets.nexperia.com/documents/data-sheet/BAS70-04.pdf), [PMEG2010ER characteristics](https://assets.nexperia.com/documents/data-sheet/PMEG2010ER.pdf). Prefer solving clamp-rail and isolation architecture before selecting a diode solely on typical VF.

R35/R44/R53 provide ADC/mux damping and limit current into downstream internal structures. A ferrite can improve RF attenuation but has low DC resistance and cannot replace a fault-limiting resistor. Place the capacitor/clamp close to the protected node with a short return. Verify ferrite-plus-capacitor resonance if one is added.

## Protection and fault matrix

The following arithmetic uses a **fixed illustrative 3.62 V clamp** and a held 3.3 V rail. It is not proof the fitted network holds those voltages. For pressure, diode current is `(Vfault−3.62)/10k − 3.62/15k`; for NTC it is `(Vfault−3.62)/10k`, plus direct R4 current `(Vfault−3.3)/3.3k`.

| Positive fault | Pressure upper diode | NTC upper diode | NTC direct R4 | Combined 3.3 V current* | R4 power | Each R54/R57 power |
|---:|---:|---:|---:|---:|---:|---:|
| 14.4 V | 0.837 mA | 1.078 mA | 3.364 mA | 5.278 mA | 37.3 mW | 11.6 mW |
| 24 V | 1.797 mA | 2.038 mA | 6.273 mA | 10.107 mA | 129.8 mW | 41.5 mW |
| 38.9 V | 3.287 mA | 3.528 mA | 10.788 mA | 17.603 mA | 384.0 mW | 124.5 mW |

*Simultaneous pressure and NTC positive faults, excluding other rail loads/clamps. Battery divider remains below a 3.62 V clamp at these voltages. Values use nominal resistors; minimum resistance increases current. 38.9 V is a hypothetical residual transient applied to these harness inputs, not a promise D1 clamps a separately shorted wire.*

The older “1.04 mA” figure confuses a particular input-resistor current with actual clamp-diode current. At 14.4 V, 1.078 mA enters R54, but 0.241 mA returns through R3. Bourns 0402 derating to zero at155°C gives about22.1 mW allowable at125°C: R4 already fails this at14.4 V, and R54/R57 fail under a sustained24 V fault at125°C. The 330 Ω resistors are downstream and do not remove these loads.

U2 is not specified as a sink regulator. If clamp current exceeds load, VDD rises until some shunt or unintended path conducts. With power absent, the R4 current at24 V initially approaches7.27 mA and flows directly into a discharged VDD rail; U8 cannot prevent it. A fitted rail shunt may then hold a partially powered MCU around its setpoint rather than keep it off. This is a back-power fault even if a static voltage remains below absolute maximum.

STM32 analog FT_a pads have their own absolute limit (4.0 V under the datasheet conditions), not a universal VDD+0.3 V limit. Conversion is specified only within VREF. FT positive-injection entries marked N/A must not be interpreted as an allowed positive current budget or guaranteed internal clamp. Negative injection limits are −5 mA per applicable pin and 25 mA summed magnitude under specified conditions. Here external diode currents are not automatically MCU injection currents; actual pin current depends on clamp voltage, power state and internal structures. No valid guaranteed individual/total injection result is possible until the rail and mux faults are corrected. [STM32 absolute ratings and injection-current tables](https://www.st.com/resource/en/datasheet/stm32g031g8.pdf).

TMUX1511 powered-off signal protection is specified only to 3.6 V for the relevant low-supply condition. A 3.4 V lifted rail plus Schottky drop can exceed that. Its normal supply range and absolute maximum are different limits. U8 VDD is +5V, so it can remain powered during MCU brownout; R2 is a useful pulldown but is not a supervisor. [TMUX1511 recommended conditions and powered-off behavior](https://www.ti.com/lit/ds/symlink/tmux1511.pdf).

| Fault / injection | Electrical result as drawn | ECU/display implication | Required response or correction |
|---|---|---|---|
| Pressure short GND | Divider and comparator low | Emulator normally open; low indication | Flag below valid pressure-output band, not valid zero oil pressure alone |
| Pressure open | R3/R33 pull low | Normally open; potentially stale display without firmware | Require fresh valid samples and distinguish electrical fault |
| Pressure short +5V_SENSOR | ADC about3.0 V, comparator high | **False adequate pressure** possible | Upper-window fault detector and independent default-off enable |
| Pressure short battery | D3 feeds3.3 V; comparator sees a high input, D8 may feed5 V at higher voltage | **False adequate pressure**, potential rail/back-power damage | Protected front end and fault veto independent of comparator output |
| NTC short GND | R4 sources1 mA nominal | Hot/short ambiguity; pressure may remain “OK” | Separate temperature-fault flag; do not let invalid sensor state validate emulator |
| NTC open | Near ADC full scale | Cold/open ambiguity | High-code guard with tolerance and time qualification |
| NTC short battery | R4 and D9 feed3.3 V, resistor overload | MCU may malfunction while comparator continues | Protected bias and clamp redesign |
| Pressure tied to NTC | Sensor output drives NTC/bias network | Plausible correlated values can evade single-channel bounds | Adjacent-wire test; plausibility plus independent OEM warning |
| Sensor supply short GND | U3 limits/heats/retries according to protection state | Sensor invalid; output should open | Explicit rail/fault monitoring and recovery blanking |
| Sensor supply short battery | C5/sensor overvoltage; U3 reverse block does not clamp output | Sensor damage or arbitrary output | Battery-tolerant sensor-feed architecture; disconnect invalid sensing |
| Sensor GND open or offset | Return through signal/bias paths possible; pressure offset unconstrained | **False adequate pressure** possible | Ground continuity/rail plausibility and fail-safe output gating |
| PCB GND open | Return may form through display/debug/harness | No defined safe powered state | Test isolated fixture; do not rely on firmware for lost-ground protection |
| 3.3 V lost, 5 V present | Comparator/opto can keep working; mux supply remains | **Adequate pressure can remain asserted without MCU validation** | Hardware rail-valid interlock |
| Full board power absent, external signals present | R4/clamps back-power rails; battery channel bypasses U8 | Ghost power, uncertain reset and stale display | Verify near-zero powered-off rails and leakage after redesign |
| ECU signal short battery while output closed | R5/U6 overcurrent; TVS inactive at14.4 V | Output damage; subsequent stuck state unknown | Current-limit output or keep OEM switch independent |
| ECU signal short return / U6 C-E short | Permanent closed contact | **False adequate pressure** possible | Vehicle diagnostics must detect stuck state; single output cannot make this fail-safe alone |
| Display hot-plug, external display power | SPI can inject through display or MCU; U10 reverse protection has dynamics | Backfeed, reset, stale image | Hold SPI low/high-Z before power-off and during startup; test all pin orders |
| Negative harness transient | Lower Schottky conducts; series resistance limits current only while return remains intact | Possible negative MCU injection/reset | Test actual clamped voltage and aggregate injection; no general compliance claim |

## Factory warning behavior: separate conclusions

### 2014 S4 CTUB 3.0 TFSI

The retrieved Audi 3.0 TFSI supercharged workshop manual describes F22 and F378. It lists F22 switching pressure2.5–3.2 bar and F3780.75–1.05 bar, and directs switch checking through guided diagnostics. However, CTUB was not found in the accessible text. This is relevant family evidence, **not VIN-specific proof**. It does not establish both-direction hysteresis, connector pinout, ECU bias current or diagnostic timing for this exact car. A single nominal1.38 bar emulator cannot represent both functions. Retain both OEM paths pending CTUB/VIN current-flow diagrams and identification of installed switches. [Audi workshop manual, edition01.2016, pp227–231, manufacturer document hosted by QuickestAudi](https://assets.quickestaudi.com/95fb7e0a-ea86-46dd-889d-d066335180fb/resources/b8-c7-ea837-supercharged/technical-documentation/manuals-technical-documentation/5O7pDrP8y5EPA8UAeC5zI7b04d8LROYgsl68JJvT.pdf).

### A4 B7 BGB 2.0 TFSI

No sufficiently authoritative BGB-specific current-flow/service evidence was obtained to approve switch count, exact pressure band, rising/falling polarity, return path or ECU/cluster diagnostic behavior. Generic A4, later EA888, 3.2 FSI and 4.0 TFSI material must not fill this gap. Keep the installed factory switch wiring untouched. Do not transfer the CTUB-family two-switch thresholds or assume that a familiar1.2–1.6 bar aftermarket switch identifies the installed BGB circuit.

For each vehicle, obtain VIN-specific wiring and exact switch part numbers. With the original switch in a pressure fixture, ramp0–5 bar upward and downward at controlled temperature, recording continuity and trip points. On a breakout harness, measure open-circuit bias voltage, current through a known resistor, closed-switch voltage and return continuity. Record key-on/engine-off plausibility checks, rpm/oil-temperature conditions, open/short DTCs and debounce using the diagnostic tool. Do not create a low-oil-pressure condition in a running engine. These measurements are prerequisites to an emulator requirement, not merely a final test of this circuit.

### What the fitted emulator actually does

R32/R33 divide sensor pressure by4. R26/R27 divide upstream +5V by19. At equal5 V supplies, threshold pressure-output voltage is1.05263 V, giving midpoint **1.3816 bar**. U5 input hysteresis6.5 mV typical becomes0.065 bar total; symmetric interpretation gives closing1.4141 bar and opening1.3491 bar. The documented2–17 mV hysteresis range is specified at25°C. It corresponds to0.02–0.17 bar total. Comparator offset up to±8 mV under its stated conditions corresponds to±0.08 bar; 0.1% resistor ratios add roughly±0.009 bar. Sensor pressure accuracy adds±0.12 bar in its specified temperature range. These should not be presented as a tight factory-equivalent switch band. [TLV7031-Q1 §6.7 and switching behavior](https://www.ti.com/lit/ds/symlink/tlv7031-q1.pdf).

The threshold references upstream +5V rather than +5V_SENSOR. Supply drop or eFuse startup therefore shifts the pressure threshold. R32||R33 with C33 gives0.75 ms, while R26||R27 with C12 gives20.84 ms. Startup reference lag can create a transient comparator-high state; sensor startup and U3 ramp affect the result. Scope it instead of assuming the static truth table applies at boot.

U5's inputs are within its normal common-mode range during ordinary measurement. Its output is push-pull. PB0 is an FT_ea-capable digital pin on this package; a5 V input is not automatically a violation when configured as permitted, with analog clamp/pulls appropriately disabled. That does **not** authorize output contention through R62 or establish safe lost-power behavior.

Q1/Q2 are PMV16XN low-voltage logic MOSFETs on the board side of U6. They are not directly the automotive ECU switch. Verify their 20 V drain rating, gate drive and hot off leakage for this local circuit; the optocoupler provides the actual isolated collector path. R7=1 kΩ gives about3.8 mA LED current. U6's selected CTR bin is characterized at5 mA and25°C, not guaranteed by that number at3.8 mA and hot ambient. Its50 mA collector absolute limit is not an acceptable design load. Measure ECU sink requirements before selecting CTR or R5. D5 is connected across isolated signal and return and does not normally tie ECU ground to PCB GND. [VOMA617A ratings and CTR tables](https://www.vishay.com/docs/84433/voma617a.pdf), [PMV16XN characteristics](https://assets.nexperia.com/documents/data-sheet/PMV16XN.pdf).

## MCU, OLED, footprints and layout

`STM32G031G8U3` is the28-pin4×4 mm UFQFPN,64 KiB Flash part. Suffix3 is **−40…125°C ambient,130°C junction**. It is not an automotive qualification claim. At125°C ambient only5°C junction rise remains. The local28-pad footprint has no exposed pad, consistent with this package; its descriptive URL refers to another STM32 family and should be corrected. [ST ordering information, package drawing and pin table](https://www.st.com/resource/en/datasheet/stm32g031g8.pdf).

Checked pin assignments: U1/U2 input1, ground/tab2, output3; U3 EP11 to ground; U10 ON1/VIN2/GND3/ILIM4/VOUT5/FLT6; U5 OUT1/GND2/IN+3/IN−4/VCC5; U6 LED1/2, emitter3, collector4; U8 channel and select pin numbering; U12/U13 REF1/K2/A3. No additional pin-number mismatch was found in these traced paths. Before release, verify land dimensions, solder mask, paste and each footprint absent from the reviewed library set.

J3 pinout is GND1,3.3V2,SCK3,MOSI4,RESET5,DC6,CS7. MCU assignment is PA5 SCK,PA7 MOSI,PA4 CS,PC6 RESET,PB1 DC. These support the intended SPI/control use. SWD uses PA13/PA14 and NRST; J4 is DNP, so provide fixture access. Keep its3.3 V pin as debugger reference unless a deliberate external-power arrangement is verified. There is no fitted external reset supervisor. Set BOR option bytes, enable an independent watchdog, and check BOOT configuration against firmware/programming procedure.

The historical handoff names Raystar **REA012864AEYAP3N00000**, but the active schematic does not encode an OLED MPN. Raystar's REA012864A family information gives3.3 V typical supply,−40…80°C operation and an SSD1309 controller. The historical CH1116 statement conflicts with this. Obtain the exact suffix drawing and initialization sequence; verify connector mapping, VIH/VIL, reset timing, current versus displayed pattern and internal charge-pump startup. The80°C display limit is independent of the125°C MCU. [Raystar family announcement](https://www.raystar-optronics.com/newsletter.php?e_id=46&ec_id=6&func=e_show&type=1), [TME Poland exact OLED listing](https://www.tme.eu/pl/details/rea012864aeyap3n0/wyswietlacze-oled-graficzne/raystar-optronics/rea012864aeyap3n00000/).

Firmware must show an explicit fault/invalid symbol on stale samples, rail faults, sensor bounds violations and watchdog recovery. A proposed display freshness limit is250 ms, separate from the inherently slow NTC thermal response. Never preserve the last credible pressure value indefinitely. On display power-down, first stop SPI and drive its lines low or high impedance; on power-up wait for the measured rail/reset interval before initialization.

D13–D16 run at only tens of microamperes with the fitted high-value resistors. Their rated luminous intensity at milliamperes does not guarantee useful visibility here. D4 is blue despite the historical red-warning intent. Measure brightness and decide whether these are status indicators or safety-visible alerts.

For the future PCB: put D1 and its high-current return at J1; keep that loop away from ADC ground. Put harness ESD returns at the connector, and precision clamps/capacitors beside their protected nodes. Return the sensor separately from display and TVS currents. Provide DPAK copper and thermal vias based on a real thermal budget. Keep SPI return paths continuous, place33 Ω source resistors at MCU, and keep pressure/NTC routing away from SPI. Add accessible GND, pre/post-eFuse, reference, comparator and ADC test pads. Mechanically support all harnesses; connector solder joints are not strain relief. Review grounding, isolation spacing, paste apertures and connector orientation after placement/routing.

## Purchasing audit and alternatives

The [historical sourcing table](sourcing/lcsc_bom_review.csv) records the fitted MPNs, reference lists, footprint names, DNP header, nine candidate substitutions and eight off-board lines. The `footprint_as_drawn` column omits the library prefix for the unbundled footprints. Use the live schematic for current assignments. Filter `row_type=fitted` for the as-drawn BOM. Alternative and off-board rows are not additive fitted quantities. A blank cost means unavailable/unverified, not zero. DNP purchasing quantities are zero.

LCSC live pages were fetched with cache tolerance zero, using their exact-MPN product-image pages because direct requests were blocked and some product-detail pages omitted prices. “PHYSICAL in stock ships now” records only that explicit live status. Supplier stock/backorder was not counted. Price tables on zero-stock pages are retained as reference-only. Promotional dual prices were not assumed; the first regular listed price is used conservatively. Stock is a snapshot, not a reservation. Quantity rule: `buy = multiple × ceil(max(board_count×qty,MOQ)/multiple)`, then apply the highest reached price break. No assembly attrition/spares, freight, VAT, tariffs, PCBs, stencil or assembly fees are included.

| Basket, USD | 1 board purchase | 5 boards purchase | 10 boards purchase | Completeness |
|---|---:|---:|---:|---|
| As drawn: physically available LCSC subtotal | 36.2945 | 107.7420 | 194.4020 | 31/48 fitted MPNs priced and available; **not an orderable complete board** |
| Lower-cost corrected design: priced portion | 31.8366 | 82.8065 | 142.3280 | Required new protection and other unresolved lines excluded |
| Higher-margin corrected design: priced portion | 31.8639 | 84.4610 | 145.2540 | Same exclusions; replaces all14 X5R100 nF parts with100 V X7R0603 |
| External/off-board purchases, all baskets | Unverified | Unverified | Unverified | Sensor, OLED, mates, terminals/seals, fuse, adapter, hardware and unresolved fitted lines excluded |

These are purchase outlays with excess MOQ parts, not consumed BOM unit costs. Do not subtract the rows as a proven total saving: the corrected designs still need unpriced new circuitry. The corrected priced portions remove R49, U12/U13 and their exclusive divider parts R10/R12/R11/R13; a new clamp solution must replace their function. They substitute stocked330 Ω,3.3 kΩ,130 kΩ,300 kΩ and100 kΩ0805 resistors. The lower-cost portion upgrades C1 only; the higher-margin portion upgrades all14 matching capacitors. R15 retains its original17.4 kΩ requirement. No design file has been changed to implement these baskets.

The two fitted TLV431B-Q1 parts alone cost6.3454/27.0130/54.0260 USD for1/5/10 boards at the observed breaks. Their removal is a consequence of the required clamp redesign, not a validated cost-only substitution. Spare Mill-Max test points can be replaced with bare copper pads if fixture access is adequate; this changes hardware/footprint and removes an unpriced external line without compromising measurement electronics.

| Target | Exact candidate and LCSC | Classification and engineering disposition |
|---|---|---|
| R35/R44/R53 | Yageo RC0402FR-07330RL, [C105875](https://www.lcsc.com/product-image/C105875.html) | Drop-in passive:330 Ω,1%,0402,62.5 mW at70°C,50 V,−55…155°C. General-purpose, not an AEC upgrade. Purchase100 for0.18 USD. |
| R4 | RC0402FR-073K3L, [C137992](https://www.lcsc.com/product-image/C137992.html) | Drop-in value/size availability fallback,100 for0.30 USD. Does not correct R4's topology or overload. |
| R34/R40/R46 | RC0402FR-07130KL, [C93946](https://www.lcsc.com/product-image/C93946.html) | Drop-in130 kΩ1%0402;100 for0.16 USD. Recheck eFuse limit with guaranteed device data. |
| R6 | RC0402FR-07300KL, [C138011](https://www.lcsc.com/product-image/C138011.html) | Drop-in300 kΩ1%0402;100 for0.26 USD. Same nominal threshold, not a cure for UV margin. |
| R18 | AC0805FR-07100KL, [C144587](https://www.lcsc.com/product-image/C144587.html) | Drop-in100 kΩ1%0805,125 mW,150 V,AEC-Q200,−55…155°C.100 for0.94 USD; pulse adequacy still requires the actual waveform. |
| C1, optionally all14 100 nF | Murata GRM188R72A104KA35D, [C77058](https://www.lcsc.com/product-image/C77058.html) | **Footprint change**0402 to0603;100 nF100 V X7R10%,125°C. General-purpose part. Verify bias capacitance; no timing guarantee for C28 merely from nominal value. |
| Seven ESD parts | TI ESD2CAN24DCKRQ1, [C7469913](https://www.lcsc.com/product-image/C7469913.html) | Correct package family for named SC70 footprint; verify actual pads/pin3 ground. **Zero stock**. Preserves24 V behavior, so unsuitable as sole GPIO protection. |
| R10 | RC0402FR-0731K6L, [C276265](https://www.lcsc.com/product-image/C276265.html) | Same31.6 kΩ1%0402, but **also zero stock**. R10 is removed in proposed clamp redesign. |
| Q1/Q2 | Nexperia2N7002,215, [C65189](https://www.lcsc.com/product-image/C65189.html) | Pin-compatible SOT-23 G1/S2/D3,60 V. Candidate only: verify conduction at minimum comparator high and hot off leakage. Generic2N7002 is not automotive2N7002AK-Q.50-piece lot0.83 USD. Not included in corrected priced portions. |

Passive substitutions preserve nominal resistance, tolerance and body size unless explicitly noted. Their normal-load rating is not an automotive pulse rating. Yageo RC limits and derating must remain part of qualification. [Yageo exact330 Ω specification](https://yageogroup.com/component-documentation/download/specsheet/RC0402FR-07330RL), [Murata100 V capacitor data](https://media.digikey.com/pdf/Data%20Sheets/Murata%20PDFs/GRM188R72A104KA35.pdf), [Nexperia2N7002 pinout and electrical tables](https://assets.nexperia.com/documents/data-sheet/2N7002.pdf).

Remaining purchasing blockers are explicit:

| Exact fitted line | Status / route |
|---|---|
| ESD2CAN24DBZRQ1 | Zero stock; package fault and different harness/GPIO requirements must be resolved before a substitute order |
| CR0402-FX-3300GLF, -3301GLF, -1303GLF, -3003GLF; CR0805-FX-1003ELF | Zero stock; stocked candidates above |
| CR0402-FX-4532GLF, R41 | Zero stock; qualify an exact45.3 kΩ replacement or change the LED resistor after brightness testing; no approved stocked substitute established |
| AT1206BRD0730KL, R32 | Zero stock; exact [DigiKey listing](https://www.digikey.com/en/products/detail/yageo/AT1206BRD0730KL/16992111), current external stock/price unverified |
| CR0402-FX-8662GLF, R24 | No verified LCSC match; exact [DigiKey listing](https://www.digikey.lu/en/products/detail/bourns-inc/CR0402-FX-8662GLF/3783515), external quote required |
| CR0402-FX-3162GLF, R10 | No verified LCSC match; exact [DigiKey listing](https://www.digikey.com/en/products/detail/bourns-inc/CR0402-FX-3162GLF/3783311); proposed redesign removes it |
| CR0402-FX-1742GLF, -5603GLF, -1502GLF; AT0603BRD07180KL | Exact LCSC match and live external order conditions not established. Obtain exact authorized-distributor quotes or qualify equal-value replacements; do not round eFuse/comparator divider values casually |
| PMV16XN,215 | No verified exact LCSC match. Do not substitute similarly named VBsemi/JSM parts as Nexperia.2N7002 candidate needs characterization |
| J3 505567-0771 | No verified LCSC match. [Molex exact part](https://www.molex.com/en-us/products/part-detail/5055670771) identifies the part; obtain an authorized EU distributor quote. A different contact count is not a substitute |
| Five Mill-Max1508 test points | No verified LCSC match; exact [DigiKey listing](https://www.digikey.com/en/products/detail/mill-max-manufacturing-corp/1508-0-57-15-00-00-03-0/3029224), or use bare test pads |

The off-board CSV lines intentionally retain unverified stock/prices. Bosch mating-kit terminal/seal content and the exact OLED electrical drawing must be resolved before harness purchase. No fictitious EUR conversion or external total is used. Polish TME is an identified route for the exact OLED; connector and resistor sourcing still needs a live quote.

JLCPCB assembly has not been selected and no routed board exists. A JLC catalog page for C105875 identifies it as an Extended assembly part, but current assembly stock, setup/feeding fees, placement charge, attrition and consignment rules were not established independently. They are **not** inferred from LCSC stock or included in totals. If assembly is chosen, run the final corrected BOM through a current JLC quote before buying. [Independent JLC part listing](https://jlcpcb.com/partdetail/YAGEO-RC0402FR07330RL/C105875).

## Bench acceptance plan

Use a current-limited bench supply and isolated ECU simulator first. Tests below are proposed engineering acceptance criteria, not completed measurements or a claim of ISO compliance. Perform fault testing after correcting the identified overstress paths. Record input waveform, source impedance, rail voltages, currents, temperatures and recovery for every test.

| Test | Injection / measurement | Proposed pass criterion |
|---|---|---|
| Assembly and nets | Continuity on J1/J2/J3, U8 ch3, U3 pins, comparator output; inspect pin1 and ESD package | No direct BAT_DIV bypass; no MCU output tied to U5 push-pull; exact mating drawing agrees with every cavity |
| Normal power | J1 at9,12,14.4,16 V; min/max display patterns and sensor load | +5V4.90–5.10 V; +3V3 3.234–3.366 V; sensor at connector4.75–5.25 V; no continuous oscillation, thermal shutdown or shunt contention |
| Thermal | Worst continuous supply/load at intended enclosure maximum | Junction estimates below each component maximum with≥15°C design margin; this necessarily prevents claiming125°C ambient operation for the whole current board |
| LDO/load step | Toggle display/sensor loads; scope rails with short probe return, including cold/hot | No sustained ringing; remain within connected-device operating limits; settle to±2% within10 ms as a proposed target |
| eFuse thresholds | Sweep +5V supply slowly at U3 input, fixture isolated from U1; measure rising/falling transitions | Before change: compare against calculated envelopes. After redesign: guaranteed startup at regulator minimum, sensor never accepted outside4.75–5.25 V |
| eFuse overload | Electronic load ramp and hard short at J2/1; record current and restart | Nominal limit near51 mA; final guaranteed pass band requires device characterization. No component exceeds current/thermal ratings; recovery revalidates sensor before use |
| ADC pressure | Precision source0.5,1.0,2.5,4.5 V at J2/3; normal and changed sensor supply | Measured divider gain agrees with0.6±1% before calibration; after calibration electrical error≤0.03 bar at25°C, sensor excluded; no clipping |
| NTC | Precision resistors44.864 kΩ,2.480 kΩ,186.6 Ω,58.1 Ω at J2/4 toJ2/2 | Values agree with lookup and explicit ADC/resistor error budget; do not promise±1°C at150°C from current ADC scaling |
| Leakage | Hold precision sources at hot/cold; measure bias current into each input | Pressure error allocation≤0.025 bar requires net leakage≤1 µA; tighter NTC target requires a smaller measured budget |
| Faults and power-off | Each J2 signal to0,5,14.4,24 V; paired faults; rails on/off independently; sensor GND open | No absolute-limit violation or resistor overload. Powered-off rail target<0.3 V, no MCU/display ghost activity. Invalid display within250 ms; emulator remains open |
| Emulator logic | Isolated ECU resistor-load simulator; pressure ramps, reset, stalled firmware, rail loss, shorted sensor | No false closure during invalid state. Measure closure/open trip bands; final pass bands come from each vehicle requirement, not nominal1.38 bar |
| OLED hot-plug | All-white/black patterns, repeated power cycles and signal-first connection | No unintended rail rise; correct initialization every cycle; current below verified U10 minimum limit; valid display after reset |
| Key-off | Defined vehicle power topology, debugger disconnected | Measure actual budget. If redesigned for permanent battery, target≤100 µA; current schematic is expected to fail |

Automotive pre-compliance must use an agreed test plan derived from the relevant ISO7637-2/ISO16750-2 editions and vehicle/OEM severity. Proposed screening examples: −14 V for60 s; +24 V for60 s; crank to6 V for1 s and4.5 V for20 ms; pulse1-like −100 V,2 ms,10 Ω source; pulse2a-like +50 V,50 µs,2 Ω; suppressed load-dump-like +35 V,400 ms,2 Ω. These are **explicit chosen screens**, not verbatim normative profiles or a CTUB/BGB requirement. Use a proper pulse generator, verify its waveform at the DUT, and define recovery behavior. Unsuppressed load dump, pulse3 fast transients, ISO10605 ESD levels/coupling and harness grounding need a separate agreed profile. An ordinary bench supply does not reproduce them. Do not claim a standard pass from the TVS name or from surviving these example screens. [TI automotive transient protection design reference](https://www.ti.com/lit/ds/symlink/tps2662.pdf).

## Release gates and remaining gaps

1. Correct F01–F07 and rerun full ERC/netlist checks with reproducible libraries. Resolve all physical footprint and connector orientation checks.
2. Freeze the fault voltage/time/source-impedance envelope, temperature range and current budget. Complete clamp, NTC bias, capacitor and LDO stability design using guaranteed limits.
3. Keep both vehicles' OEM warnings independent until VIN-specific wiring, switch measurements and diagnostic behavior establish an emulator specification.
4. Add sensor-supply sensing and firmware invalid/stale handling; verify BOR, watchdog, ADC acquisition and display power sequencing.
5. Complete the PCB and inspect power/ESD returns, thermal copper, analog routing and mechanical strain relief.
6. Obtain the missing exact-part quotes and off-board connector/OLED documentation, then recalculate a complete corrected BOM and assembly quote.

The strongest unresolved evidence gaps are sensor output drive/startup limits, exact hot leakage and biased-capacitance/stability data, the two vehicles' actual switch interfaces, OLED suffix/controller requirements, physical footprint reproducibility, and17 unavailable/unverified fitted purchasing lines. None is treated as a passed test or a zero-cost component.
