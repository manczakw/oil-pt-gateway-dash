# OIL LINK · One Bosch sensor, six wires

**28 December 2026 · rev.1.0.1 · SCHEM-18 Bench Rev J · Routed prototype**

**The last JLCPCB job is rev.1.0.0. Do not order it for this layout.** The local Gerbers are rev.1.0.1. Supplier updates need fresh approval.

**[Rev J supplier check](order/rev-j.md) · 28 December 2026 · No order placed.** DigiKey showed **556.69 zł** for [two FULL boards with connectors](order/FULL-x2-with-harness-DigiKey-import.csv), loose crimp contacts and one spare U16. TME showed **86.28 zł** for one shared white Raystar OLED. Both include delivery and VAT. JLCPCB previously quoted **$19.13** for five bare boards without a stencil. Check [wire sizes and pin order](docs/wiring.md), [white OLED current](docs/bench-checks.md#full-supply-and-adc-checks) and [LED alternatives](order/rev-j.md#indicator-purchasing-decision).

**[FALLBACK grade review](order/FALLBACK-grades.csv)** · All 98 FALLBACK positions are common to both boards. The automotive target remains open. U13 is an approved industrial exception. U3, U15, U18 and the remaining component and harness gaps are deferred for the bench pair. FULL adds 70 positions and may use industrial parts in the digital branch.

[KiCad 10 project](OIL-LINK.kicad_pro) · [Top sheet](OIL-LINK.kicad_sch) · [Routed PCB](OIL-LINK.kicad_pcb) · [Bench checks](docs/bench-checks.md) · [Build the order kit](tools/README.md#refresh-the-handoff)

The project, root schematic, board and [design rules](OIL-LINK.kicad_dru) share the PCB name `OIL-LINK`. Keep that name stable across revisions so KiCad finds the matching files. The schematic title block and board marking identify the revision.

The Bosch PST-F 1 replaces F1. The isolated emulator connects to the original switch plug. **J2 keeps its six cavities and the pressure wire splits on the board.** The schematic and 70 × 52 mm board in this directory form a matched set. Keep the five child sheets and library tables beside the project so KiCad resolves the hierarchy and [local libraries](libraries/).

Use [board notes](docs/) for wiring, bench tests and enclosure dimensions. The [images](docs/images/) include the board render and copper views. Keep [dated quotes](order/quotes/) separate from the [assembly files](order/) so regenerating an order preserves the supplier evidence.

[Historical Rev D pre-order review](../docs/reviews/pre-order-review.md) · [Firmware pin map and startup](../firmware/firmware.md)

## Board render

[![OIL LINK rev.1.0.1 FULL board with the LED row and front branding below J3](docs/images/board-rev-1.0.1.jpg)](docs/images/board-rev-1.0.1.jpg)

The render uses the rev.1.0.1 front copper, mask and silkscreen with all 168 [FULL placements](order/FULL-positions.csv). Connector bodies, some packages and component markings are illustrative. Use the [FULL](order/FULL-assembly.svg) and [FALLBACK](order/FALLBACK-assembly.svg) maps for assembly and the [mechanical checks](docs/enclosure-review.md) for fit.

### Front silkscreen

**OIL LINK rev.1.0.1** keeps the pulse drop, name, revision, `2026-12` and `Manczak` together below J3 on the front. J3 moved 1.875 mm toward the right edge. The electrical design remains SCHEM-18 Bench Rev J. See the [enclosure dimensions](docs/enclosure-review.md) and [ordering guide](order/README.md).

## Enclosures and sensor

The simulated OLED flashes **twice per second** during the low-pressure warning at the end of the loop. [View a still](../enclosure/renders/beauty.jpg)

[![Assembled gateway, compact OLED and Bosch PST-F 1 with simulated readings](../enclosure/renders/system.gif)](../enclosure/renders/beauty.jpg)

[Assembly guide](../enclosure/README.md) · [Printable parts](../enclosure/parts/) · [Bosch PST-F 1 reference model](../enclosure/README.md#bosch-pst-f-1) · [Renders](../enclosure/renders/)

## Schematic map

Start with the [system overview](OIL-LINK.kicad_sch) and [power tree](01-input-and-regulators.kicad_sch). The [watchdog diagram](03-watchdog-and-ecu-switch.kicad_sch) on page 4 shows how the two oil pressure checks control the switch. The [MCU diagram](04-mcu-and-adc.kicad_sch) on page 5 follows the four analog inputs to the display on FULL. The blocks and arrows are editable graphics. The wiring is below each diagram.

- **Signal flow.** Bosch pressure feeds the hardware watchdog and isolated contact in both builds. FULL also samples pressure and temperature and sends readings to the OLED over SPI. Only the hardware path drives the contact.
- **Power flow.** After D2, U1 supplies the analog path. FULL adds F2 → U16 → R16 for the MCU and display. F2 responds to sustained input overcurrent only. After R16, the same +3V3 rail feeds U4, U8 and U10.

D1 clamps the fused input and D2 blocks reverse battery. The protected feed splits between [U1](https://www.ti.com/lit/ds/symlink/tps7b83-q1.pdf#page=13) and F2. U1 has a 40 V operating input limit, output current limiting and thermal shutdown. U3 protects the sensor feed. FALLBACK omits F2. A digital short on FULL can collapse both supplies before the PTC heats up. [Check both rails](docs/bench-checks.md#bench-debug-links) with a current-limited fixture.

Orange identifies supply rails, teal marks pressure and temperature, and purple marks SPI clock, data and chip select. The overview keeps both sensor branches visible. The pressure and sensor supply wires cross once without connecting. The two junction dots mark the separate taps to the ADC sheet.

| Sheet | PDF page | What to look for |
|---|---|---|
| [01 · 12 V input and regulators](01-input-and-regulators.kicad_sch) | 2 | J1, input protection, the shared analog 5 V rail and the separate digital supply |
| [02 · Bosch sensor and harness](02-bosch-and-harness.kicad_sch) | 3 | J2 and its mating pin numbers, C8, D6, D7, the sensor fuse, current measurement and NTC bias |
| [03 · Pressure watchdog and ECU switch](03-watchdog-and-ecu-switch.kicad_sch) | 4 | Both pressure checks, supply and current limits, restart delay, U6, Q3 and D5 across the isolated pair |
| [04 · MCU and ADC inputs](04-mcu-and-adc.kicad_sch) | 5 | ADC table with scaling, links, GPIOs and channels. U8 enable, U4 and the SWD fixture at J4. FALLBACK retains the pressure and excitation loads shown here |
| [05 · SPI OLED display](05-spi-oled.kicad_sch) | 6 | U10, J3, SPI pin choices and OLED startup |

The five child sheets use a 1.27 mm electrical grid and aligned captions. The [local U4 symbol](libraries/Gateway18.kicad_sym) groups ADC inputs and SPI outputs on opposite sides.

### Reading the supply ratings

The [power page](01-input-and-regulators.kicad_sch) shows the LDO and buck IC ratings of 150 mA and 600 mA next to their circuits. The [bench table](docs/bench-checks.md#source-ratings-and-disconnects) distinguishes these from overload thresholds and maps each 0 Ω disconnect to the loads behind it. Continuous board capacity still needs bench verification.

The protection notes describe how the regulators respond to faults. [U1](https://www.ti.com/lit/ds/symlink/tps7b83-q1.pdf#page=13) limits 5 V output current. [U16](https://www.ti.com/lit/ds/symlink/tps560430.pdf#page=13) limits inductor current each cycle and periodically retries a sustained short. Both shut down on low input voltage or overheating. Neither guarantees a valid rail during a fault. See the [input protection checks](docs/bench-checks.md#input-protection) for D1, D2 and F2.

## How to read page 4

Start at **PRESSURE A input protection** and **PRESSURE B input protection** on the left. Both take the same sensor signal. Follow `PRESS_A` and `PRESS_B` from the dividers and clamps to the separate comparator blocks.

The [watchdog sheet](03-watchdog-and-ecu-switch.kicad_sch) has a five-item checklist at bottom center. The isolated path between J2.4 and J2.1 should close only after all conditions qualify. At 5.00 V excitation, the pressure input must exceed the larger of the two lower thresholds (1.0582 V and 1.0578 V) and stay below 4.6948 V. The upper limit on PRESS_A flags a sensor signal above 93.9% of the sensor supply. It exceeds the nominal 4.5 V output at 10 bar and cannot serve as a high oil pressure warning. The lower threshold corresponds to about 1.40 bar. Actual trip, release, delay and hysteresis need the [bench tests](docs/bench-checks.md).

| Block | Decision |
|---|---|
| Pressure A | J2.2 feeds R32/R33. U5A checks the lower limit and U5B rejects overrange. Nominal input limits at 5.00 V are 1.058 V and 4.695 V. |
| Pressure B | R80/R81 take a second sample of the same J2.2 voltage. U5C compares against R78 over R79 in parallel with R110. Either low check can inhibit the contact. At zero pressure, the other channel vetoes an open R26 or R33 in the DC model. |
| Supply and current | U18 monitors the board end of J2.3 through R75. U5D checks total branch current via R89 and U15. Nominal limits are 4.80–5.20 V and 5.26 mA minimum. |
| Immediate inhibit | Each U5 and U18 fault output reaches `RAW_OK` through its own 0 Ω link. Pulling it low turns off Q4 and resets U14. |
| Restart | Only `PRESS_B` also goes to U14 SENSE (nominal 405 mV threshold). U14 requires SENSE valid and `RAW_OK` high at MR together for about 20 ms before enabling Q1. A low on MR restarts the delay. Both Q4 and Q1 must conduct to light U6. The MCU cannot command closure. |
| Isolated output | J2.4 is the F1 signal and J2.1 the isolated return. The existing U6, Q3, R5 and D5 network still needs a measured receiver load. Leave R66 open. |

Use the [Bosch pin and transfer data](https://www.bosch-motorsport.de/content/downloads/raceparts/Resources/pdf/Data%20Sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf) with the [existing J2 wiring table](docs/wiring.md#wiring). Bosch cavity numbers and board pin numbers differ. The nominal 1.396 bar trip is a bench target. The actual BGB switch characteristics, receiver and warning timing remain unverified.

## Status LEDs

Read **OPEN · 12V · 5V · 3V3 · DBG** from left to right with J1 at the upper left. Centres are 7 mm apart and 3 mm above the lower edge. The last two sites stay empty on FALLBACK.

The [assembly maps and polarity instructions](order/README.md#led-placement-and-polarity) identify the cathode stripe on each LED. The five 0402 bodies measure 1.0 × 0.5 mm. See the [green](https://datasheet.lcsc.com/datasheet/pdf/0d6c72bdb26b94255fe45aa16ebba579.pdf?productCode=C22470306#page=7) and [red](https://datasheet.lcsc.com/datasheet/pdf/e0b145fc4cdc213570afd0254f6ce79d.pdf?productCode=C25503345#page=7) package drawings for 0.30 × 0.55 mm lands at 0.80 mm pitch. Confirm the supplied LED revision and brightness at the intended currents. Neither LED has a verified automotive qualification.

| Mark | Designator | Fitted | Electrical path | Estimated current |
|---|---|---|---|---:|
| OPEN | D31 | Both | +5V through R125, 2.26 kΩ and Q2 | 1.33 mA while inhibited |
| 12V | D27 | Both | VBAT_PROT through R118 and R119, two 10 kΩ resistors | 0.50 mA at 12 V |
| 5V | D28 | Both | +5V through R120, 2.26 kΩ | 1.33 mA |
| 3V3 | D29 | FULL | Main +3V3 after R16 through R121, 820 Ω | 1.59 mA |
| DBG | D30 | FULL | [PB5, U4 pin 25](https://www.st.com/resource/en/datasheet/stm32g031g8.pdf#page=33) through R122, 820 Ω | 1.59 mA when high |

**OPEN reports the open command.** With either series gate off, R123 pulls the U6 cathode up to +5 V. R124 drives the [Q2 gate](https://assets.nexperia.com/documents/data-sheet/2N7002NXAK.pdf#page=6) through 100 kΩ. Both gates conducting pull the cathode low and extinguish D31. This works through the restart delay and on the analog-only build. It cannot verify [U6](https://www.vishay.com/docs/84433/voma617a.pdf), the actual isolated contact, the cable or the receiver. D31 also goes dark without 5 V.

The [current estimates](tools/supply_check.py) assume 2.0 V forward voltage, 12 mA base MCU current and negligible driver drop. With the new LEDs, U1 supplies about 2.65 mA extra when open and 1.83 mA extra when closed. This includes the 0.50 mA R123 pull-up load when closed. U1 would dissipate about 25 mW extra in the open state at 14.4 V at its input. D27 and D28 draw upstream of the sensor shunt. D29 and D30 share the MCU supply with the ADC. Leave PB5 low during sensitive ADC measurements. No firmware is included.

With Q2 gate shorted to ground after R124, the 10 kΩ pull-up and 100 kΩ series resistance limit the nominal drop across R7 plus the optocoupler input to about 0.47 V at 5.2 V. A short directly from OPTO_K to ground could still bypass both gates. Test the actual receiver current on an isolated fixture. See the [indicator checks](docs/bench-checks.md#indicator-checks).

## Current parts

Use the named KiCad variants `FULL` and `FALLBACK`. The unfiltered view matches FULL. D27–D31, R118–R125 and Q2 form the indicator circuits. The [grade review](order/FALLBACK-grades.csv) covers the common parts.

- U13 uses [LM4040C25FTA](https://www.diodes.com/datasheet/download/LM4040.pdf#page=2) with ±0.5% initial accuracy. Pin 3 stays tied to the anode. Check NTC bias, clamp current and U5D's loaded threshold. Pressure dividers still reference J2.3.
- FULL uses the [Eaton resettable fuse](https://www.eaton.com/content/dam/eaton/products/electronic-components/resources/data-sheet/eaton-ptsa1206-automotive-surface-mount-resettable-fuse-data-sheet-elx1049-en.pdf#page=2) at F2. The sensor eFuse U3 remains in both variants. Check [startup and recovery](docs/bench-checks.md) before installing R16.
- R2, R82, R95 and R103 use 100 kΩ 1%. R124 stays 0.1%. R102 and R93 share a 20 kΩ 0.1% 25 ppm/K part. U1 has 20 µF nominal at C2/C55. See [derating and electrical changes](order/rev-j.md#what-changed).
- [U18, TI TPS3702CX50DDCR](https://www.ti.com/lit/ds/symlink/tps3702.pdf#page=21) takes over both sensor voltage limits. SET and VDD use analog +5 V. Only SENSE connects through 1 kΩ to the protected sensor rail. D23 moved to pressure B since the original 2.5 V clamp would load this input.
- [U14, onsemi NCV308SNADJT1G](https://www.onsemi.com/pdf/datasheet/ncv308-d.pdf#page=2) replaces the old supervisor and changes pinout. Check marking VDJ against the [adjustable NCV ordering entry](https://www.onsemi.com/pdf/datasheet/ncp308-d.pdf#page=9). The [local symbols](libraries/Watchdog18.kicad_sym) and [case 318G footprint](libraries/Watchdog18.pretty/onsemi_318G_TSOP-6.kicad_mod) supplement the placement libraries. The [onsemi drawing](https://www.onsemi.com/pdf/datasheet/ncv308-d.pdf#page=11) gives 0.95 × 0.60 mm lands on 0.95 mm pitch with 3.20 mm outside span. The layout checks cover pitch, row spacing and copper land dimensions for both supervisors. Confirm orientation against the package markings at assembly.
- D3, D8 and D23–D26 use [SBAV199LT1G](https://www.onsemi.com/pdf/datasheet/bav199lt1-d.pdf) low-leakage clamps. The decision dividers use 0.1% resistors. R26 grows to 0805. Separate 100 nF capacitors filter the two pressure inputs and low references.
- Fit all six [RAW_OK links](docs/bench-checks.md#raw_ok-debug-links) R126–R131. An open link masks that output’s fault. Both builds retain the measurement divider on J2.2.
- Fit **F2 and R16 on FULL only**. Leave R133, R136 and R137 empty on both builds. See the [fixture procedures](docs/bench-checks.md#bench-debug-links) before using any shutdown, bypass or forced inhibit.

**Bench isolation.** Leave F2 off for the first analog checks. Then install F2 with power disconnected and test U16 with R16 open. Fit R16 after verifying the unloaded and dummy-load output. This keeps the feedback and output capacitors connected during testing.

## Review results and next bench checks

KiCad 10.0.8 ERC reported zero errors and zero warnings. [The regression check](tools/verify.py) compares all 465 pin assignments on 110 nets against the [frozen Rev J pin map](tools/reference/nets.csv). Both native BOM exports match the expected population and manufacturer codes. FULL fits 168 components and FALLBACK fits 98. Both builds also omit J4, R49, R66 and R111.

### Layout review · 28 December 2026

R126–R129 flank U5 and R130–R131 sit beside U18. The sensor bypass takes power after the current shunt and still feeds R37. On FULL, the front input pour joins C49 to F2. F2.2 feeds both BUCK_IN vias directly through a continuous 1 mm front copper path. D1 has 65.82 mm² of input copper and 73.70 mm² of return copper after drill deductions.

The 0.8 mm four-layer PCB keeps the analog floorplan and isolated switch boundary. J3 was the only anchor moved for rev.1.0.1. All 11 are locked. See the [LED placement and polarity map](order/README.md#led-placement-and-polarity) for the five indicators. U14 now has six surface lands and no WSON exception. The two pressure channels use separate dividers and filters. The U18 sense resistor taps the J2 end of the supply. C35 and C54 sit within 1.8 mm of their supply pin centers. The [TI DDC land drawing](https://www.ti.com/lit/ds/symlink/tps3702.pdf#page=31) gives a 0.95 mm pitch, 2.70 mm row spacing and 1.10 × 0.60 mm lands. The [onsemi 318G drawing](https://www.onsemi.com/pdf/datasheet/ncv308-d.pdf#page=11) uses 2.25 mm rows and 0.95 × 0.60 mm lands.

- Native KiCad 10.0.8 DRC, including all track errors and schematic parity, found zero violations, unconnected items or mismatches before and after refill. This is a geometric and connectivity check.
- [Board checks](tools/verify-pcb.py) cover 182 footprints, 99 connected nets, 11 unused pins, 897 straight tracks, 322 through vias, 40 pours and the isolation exclusion. The four isolated nets are confined to the front. The 0.75 mm separation rule is functional spacing. The contact area excludes vias and pours on every copper layer.
- Both shunt taps measure 1.9968 mm. The sensor feed retains a 0.50 mm corridor. The main 5 V and 3.3 V distribution checks use 0.75 mm corridors. Reference checks sample both edges and centers and omit local same-net via clearances. The four-layer copper check found no acute notches at 0.05 and 0.10 mm. Teardrops remain off.
- For [U1](https://www.ti.com/lit/ds/symlink/tps7b83-q1.pdf), this board keeps the common ground plane with short local returns instead of splitting input and output grounds as shown in TI’s low-noise guidance. Scope the 5 V rail under display switching and with the intended input cable. The U1 front ground region measures 66.21 mm² after drill deductions. It retains all 19 nearby ground vias. Every via drill clears front paste and mask by at least 0.225 mm. The earlier heat estimates belong to SCHEM-17. Verify temperature on the assembled boards.
- Recheck with `kicad-cli pcb drc --refill-zones --all-track-errors --schematic-parity --exit-code-violations OIL-LINK.kicad_pcb` and run `tools/verify-pcb.py` with KiCad 10's Python after saving filled zones. This project uses its own rules and [local libraries](libraries/).

### FULL digital supply

F2 feeds a 1.1 MHz forced-PWM [TPS560430X3FDBVR](https://www.ti.com/lit/ds/symlink/tps560430.pdf) directly. The [layout review](docs/buck-layout.md) includes front and rear copper, TI’s land pattern, input bounds, ripple estimates and bench limits. Run the [supply screen](tools/supply_check.py) after changing passives.

**Input protection.** The [Rev H alternatives](order/digital-fuse-review.md) led to the [Rev I decision](order/rev-i.md). D1 now uses the [LSMC24CAH](https://services.taiwansemi.com/storage/resources/datasheet/LSMC24CAH_C2512.pdf). Its typical clamp voltage does not bound the spike at the [38 V absolute maximum buck input](https://www.ti.com/lit/ds/symlink/tps560430.pdf#page=4). Test on a current-limited fixture.

- C42 shares the 100 nF, 100 V part with C1 and C49. C43 is gone. C44 remains between CB and SW. Pin 3 senses C46 directly over a shielded 9.50 mm rear trace. R16 is downstream of feedback.
- **Protection trade-off.** The fixed 3.3 V converter and shared input capacitors reduce the number of parts to buy. Omitting the separate output cutoff saved $3.10 on the mixed pair at the 27 December prices. F2 cannot isolate a failed converter output. There is no independent 3.3 V overvoltage trip, reverse blocking or separate output current limit. A high-side short or feedback break can damage the digital loads. Start with [R16 open and a dummy load](docs/bench-checks.md).

**MCU and ADC supply.** [ST’s UFQFPN28 pinout](https://www.st.com/resource/en/datasheet/stm32g031g8.pdf#page=33) shows one shared VDD/VDDA pin at U4.3. [DS12992 §5.1.6, Figure 13](https://www.st.com/resource/en/datasheet/stm32g031g8.pdf#page=44) and [AN5096 Figure 1](https://www.st.com/resource/en/application_note/an5096-getting-started-with-stm32g0-mcus-hardware-development-stmicroelectronics.pdf#page=3) show 100 nF and 4.7 µF ceramic capacitors in parallel at the supply pair. Rev J connects +3V3 directly from R16.2 to U4.3 with C21 (100 nF) and C24 (10 µF nominal). Check for at least 4.7 µF effective under bias and over temperature. [VREF+ is tied to VDD internally](https://www.st.com/resource/en/datasheet/stm32g031g8.pdf#page=16). Leave VREFBUF disabled.

Measured between pad centers, C21.2 stays 1.58 mm from U4.3 and C24.2 is 2.98 mm away. Its ground and supply vias are 1.00 and 0.925 mm from their pad centers. Removing R117 and the extra 100 nF C25 eliminates the former 26.4 mV resistor drop at 12 mA and the intentional RC filtering. A ferrite bead here would affect the entire MCU. Verify ripple and [ADC readings with the OLED off and updating](docs/bench-checks.md#full-supply-and-adc-checks). The independent 5 V watchdog and FALLBACK circuit downstream of D1 are unchanged.

Measure losses and temperatures on both assemblies. The [thermal tools](tools/thermal/README.md) check geometry and solver behavior. Rev J component temperatures remain unverified.

### Electrical limits at startup

The [TPS3702CX50 table and accuracy limits](https://www.ti.com/lit/ds/symlink/tps3702.pdf#page=5) give a nominal 4.80 V low trip with SET high. At the high threshold corner, 4.80 × 1.009 plus 0.8% hysteresis and about 1.5 mV sense resistor drop gives approximately 4.883 V at J2.3 for recovery. The [regulated U1 minimum](https://www.ti.com/lit/ds/symlink/tps7b83-q1.pdf#page=4) is 4.95 V within its specified conditions. This leaves **about 67 mV** for shunt, eFuse, connector-side board losses and ripple. This static estimate excludes cranking dropout. Check the actual low rail under load.

At the low trip corner, 4.80 × 0.991 = 4.757 V. That is only about 7 mV above the [Bosch minimum of 4.75 V](https://www.bosch-motorsport.de/content/downloads/raceparts/Resources/pdf/Data%20Sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf) before cable losses. The monitor senses at J2. Measure excitation across Bosch pins 3 and 4 with the intended cable. The manufacturer lists 12.5 mA without a guaranteed minimum. Measure the cold and hot sensor current and unplugged branch current against the U5D threshold.

### Bench sequence

1. **Check the shared wire first.** A powered sensor with a broken pressure conductor and a 22 kΩ bridge to excitation can look like 3.16 bar at zero pressure. A stuck 2.5 V passes both checks. Start with a current-limited simulator and an isolated receiver. Measure the actual contact, both gates and both pressure nodes. Inject individual divider opens and a lost sensor return.
2. **Leave R111 empty for baseline measurements.** Compare against a temporary 2.26 kΩ pull-down of the same value as R15. The model rejects the 22 kΩ and two NTC bridges with this load. A 2 kΩ leakage path still passes. The Bosch output would need to drive 2.37 mA at 4.5 V instead of 0.38 mA. Verify drive, accuracy, current and temperature before considering population.
3. **Check supply and protection before vehicle use.** Scope cold start, cranking, short valid pulses, dropout and hot restart. Measure voltage across Bosch pins 3 and 4 under load. U18 sees board voltage only. R75 and D7 cannot protect U18 against sustained battery contact. Resolve this separately before any such test. Follow the [receiver, thermal and transient test plan](docs/bench-checks.md#receiver-and-environment).

## Build files

Use the [ordering guide](order/README.md) and the [FULL map](order/FULL-assembly.svg). Fit J1, J2 and J3 on both FULL boards. The [FALLBACK map](order/FALLBACK-assembly.svg) omits J3.

Follow the [verification commands](tools/README.md). Run `tools/export-order.py` with KiCad 10's Python bindings to refresh both PDFs, the Gerbers and the offline kit in `production/`. The exporter checks both native variants, drills, layer data, placement and the [two-board estimate](order/quotes/FULL-x2-Rev-J-estimate-2026-12-28.csv). Only `JLCPCB-Gerbers.zip` goes to the board maker. No purchase has been submitted.
