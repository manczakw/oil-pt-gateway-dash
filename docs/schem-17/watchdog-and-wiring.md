> **Historical reference.** See the [design history](../README.md) for the original sources. Use the [current PCB guide](../../pcb/README.md) for new builds.

# SCHEM-17 · Micro-Fit wiring and watchdog checks

**26 December 2026 · Placement A · Routed bench prototype, awaiting validation**
Current PCB[^source-1] · Schematic[^source-2] · Copper layers[^source-3] · [Cable parts](lcsc-jlcpcb-2026-12-26.md#gateway-cable-ends-included-in-the-lcsc-order)

**Use this pinout for the two-row J2.** All six pin assignments changed from the single-row connector in `c9cb795`. Earlier harness plans, fault tables and test scripts still use the old numbers. Mixing the two pinouts could connect sensor power to the isolated switch circuit. The schematic tables and rear legend reflect the new numbering.

**SCHEM-18 keeps this pinout.** The Bosch replaces F1 and the isolated emulator is the sole connection to the original switch plug. For the new circuit see the [watchdog sheet](../../pcb/03-watchdog-and-ecu-switch.kicad_sch). The watchdog and test notes below describe SCHEM-17.

## Wiring

The table shows the **PCB from above**, with the plugs entering from the left and J1 above J2. The connector housing's mating face and wire-entry face are mirror views. Identify cavity 1 from the molded mark. Verify every connection with both ends unplugged and the supply off.

| Header and row | Pad nearer the left edge | Pad nearer the board center |
|---|---|---|
| J1 power | **1** fused ignition supply | **2** board GND |
| J2 upper | **3** sensor +5 V → Bosch 3 | **6** sensor GND → Bosch 4 |
| J2 middle | **2** pressure → Bosch 2 | **5** temperature → Bosch 5 |
| J2 lower | **1** isolated switch return | **4** isolated switch signal |

Locating the isolated pair at the lower end puts both pins near D5 and U6. Keep J2/1 and J2/4 isolated from board ground, including J2/6. Verify [Bosch connector numbering](https://www.bosch-motorsport.de/content/downloads/raceparts/Resources/pdf/Data%20Sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf) against the actual sensor. Use a dummy load for the vehicle switch. The Audi BGB receiver, bias, polarity, contact current and diagnostics remain unverified.

J3 retains the small seven-way locking SMT header. In J3 pin order 1–7 the signals are GND, display 3.3 V, CS, SCK, MOSI, D/C and reset. The corresponding [Raystar OLED pins](https://static.chipdip.ru/lib/101/DOC045101807.pdf) are **1, 2, 7, 3, 4, 6, 5**. Check the crossover before connecting the module.

## Mechanical and assembly checks

- The [Molex 43045 drawing](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/430/43045/430450209_sd.pdf) and [component-side figure](https://www.tvsat.com.pl/pdf/4/430451009_sd_molex.pdf) define the two-row right-angle headers with SMT solder nails. Their local footprints use 1.27 × 2.92 mm contacts and 3.43 × 1.65 mm nails. The spans across nail lands are 11.20 mm and 17.20 mm. The footprints reserve front copper keepouts at the tabs.
- With both headers at −90°, nail midpoints are (50.50, 61.00) and (50.50, 76.25) mm. The nearest nail copper is 0.775 mm inside the left edge. The closest J1 nail corner clears the nominal Ø6 mm H1 washer by about 0.79 mm. Allow approximately 3 mm of housing overhang, plus room for both plugs, latch access and wire bends.
- Check fit on a 1:1 print and test retention on the 0.8 mm board. The connector drawing recommends about 1.6 mm. Support the PCB and strain-relieve the harness independently. Contacts in the first row sit partly under the housing. Apply paste before seating. Verify the 1:1 paste apertures, coplanarity and nail wetting with the intended stencil and reflow process.
- Confirm the 0.75 mm² wire insulation measures **at most 1.85 mm** for [43030-0038](https://www.molex.com/en-us/products/part-detail/430300038). Check the [crimp tooling specification](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/applicationtoolingspecificationpdf/638/63828/ATS-638280200-001.pdf), inspect and pull-test samples. If the jacket exceeds the limit, use a properly rated splice and compatible pigtail. J3 needs smaller wire and separate contacts.

## Independent watchdog

The MCU has no control input to the emulated switch. Both assemblies use the same pressure window. See [revised supply and load thresholds](watchdog-margins.md) and [AnalogOnly population](split-supply.md). The [earlier design calculations](../reviews/SCHEM-17-watchdog.md) predate the connector and split-supply changes. Translate the old pressure, excitation, NTC and contact pins using the table above.

1. R89, a 1 Ω 0.1% shunt, feeds U3, its bias network and C4. U15, the [INA180A4](https://www.ti.com/lit/ds/symlink/ina180.pdf), senses across R89 with gain 200 V/V. Its supply and C39 are upstream. Route separate sense traces from the shunt pads. Each input pad is 1.86 mm from its corresponding shunt pad center. C39 to VS is 1.45 mm.
2. R90/R91 halve the amplifier voltage. R92/R93 divide the 2.5 V reference to 526 mV. U5D compares 100 mV/mA against that reference for a nominal **5.26 mA total branch trip**. U5A–D can each pull `RAW_OK` low. R94/R95 bias this node. A low turns off Q4 in the optocoupler LED path and asserts U14's manual reset.
3. [U14](https://www.ti.com/lit/ds/symlink/tps3890.pdf) checks sensor excitation and manual reset. Its separate `WATCHDOG_GATE` output through R42 controls Q1 in series with Q4. Nominal release from a discharged C38 takes **19.3 ms** with both conditions valid. D22 follows this delayed signal. Measure the actual contact separately.
4. On the full build R35, R44, R47 and R53 are 33 kΩ to limit injection through the analog mux. Check ADC settling with the higher source impedance, clamp voltage and leakage across temperature. The existing [calculation script](../reviews/SCHEM-17-watchdog.py) labels the former values as live. Use the 33k column for this version. The optional pressure pull-down is absent.

## Bench priorities

Start with AnalogOnly. Check +5V and sensor voltage at both ends, especially after warm restart. Repeat on the full board with U17 off, buck starting and OLED load steps. Check that digital faults cannot close the isolated contact.

**Bench only. Use a dummy receiver.** The [safety review](safety/README.md) shows that a powered sensor with a broken signal lead and a 22 kΩ bridge can report 3.47 bar at zero pressure. A single open R26 or R33 can also command closure. Follow the [fault injection sequence](safety/vehicle.md#bench-acceptance-sequence) on a fixture. No board or vehicle tests have been performed.

1. On a current-limited fixture measure R89 voltage with a real sensor, an unplugged harness and bridge faults. Include hot, cold, startup and cranking dips. The preliminary trip range is 3.79–6.78 mA. The Bosch sheet gives no guaranteed minimum. Require separation with margin between maximum fault current and minimum healthy current. Confirm U14 can actually recover at the lowest supply after the shunt and cable drops. Test the [25.4 mA eFuse setting](watchdog-margins.md#sensor-overload-setting) with real inrush. Check for spurious trips when the Full buck enters burst mode.
2. Observe `RAW_OK`, `WATCHDOG_GATE`, sensor voltage and the loaded J2/4–1 contact together. Test each comparator independently, U14 undervoltage and repeated short valid pulses. Check delay, retriggering and immediate inhibit with the MCU absent, stalled, forced high and operating.
3. Test J2/2 bridged to J2/5 and through 22 kΩ and 2 kΩ to J2/3. Repeat with the Bosch powered but the pressure conductor open. Compare against an independent pressure reference. Keep J2/1 and J2/4 off the factory wiring.

[^source-1]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/oil-pressure-gateway-placement.kicad_pcb`
[^source-2]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/oil-pressure-gateway-placement.kicad_sch`
[^source-3]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/routing-review.svg`
