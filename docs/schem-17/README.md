> **Historical reference.** See the [design history](../README.md) for the original sources. Use the [current PCB guide](../../pcb/README.md) for new builds.

# Archived SCHEM-17

The original project, libraries and assembly data are in the recovery bundle at `0276140:archive/schem-17/`. Use the [current project](../../pcb/README.md) for new builds.

## SCHEM-17 · Routed board and order files

The files below are historical. The SCHEM-17 board, thermal results and parts lists apply only to that revision.

**26 December 2026 · Split supplies · Full and AnalogOnly builds · Routed and stitched · Bench only**

Open the KiCad project[^source-1] · Board[^source-2] · Schematic[^source-3] · All copper layers[^source-4] · Placement[^source-5] · DC/DC pad map[^source-6] · D5, U8 and U17[^source-7]

**Vehicle release on hold.** The [electrical review of `9cbe863`](safety/README.md) found that either R26 or R33 failing open can command a healthy signal at zero oil pressure. Loaded startup margin falls from +1.16 mV to −1.12 mV with 50 mΩ in each link. Green indicators on both builds are rated only from −20 to +80 °C. See the [vehicle audit and bench sequence](safety/vehicle.md).

**Routing status.** [The board is routed and stitched](routing-plan.md#ground-pours-and-stitching). The ground pass added 53 through vias and extended the front and rear copper. KiCad 10.0.8 reports **zero opens, zero rule violations and zero schematic mismatches** before and after refilling. Both builds pass their assembly checks. The [inside-corner scan](verify-corners.py) flags no acute notches on the four layers at 0.05 and 0.10 mm. Use straight traces and 45° bends. Keep teardrops disabled.

**[Thermal review](thermal/README.md) · [Heat maps](thermal/heat.png).** The new 125 °C automotive reference replaces the previous 85 °C part. U3 now limits the sensor branch to about 25.4 mA nominal. Full uses a non-automotive 1 MHz automatic PFM/PWM buck for bench evaluation. All 119 nets, 485 pin assignments, land positions and copper are unchanged. Only the [U16 mask openings](split-supply.md#land-patterns-and-review) grow by 0.02 mm per side. At 16 V after D2 and 80 °C local ambient, adverse Full estimates reach 126.5 °C at U1 and 134.5 °C at U16. Check enclosure cooling, ripple and [restart](watchdog-margins.md) before release.

**[One LCSC order](lcsc-jlcpcb-2026-12-26.md).** One Full plus one AnalogOnly costs **$89.69** before freight and tax, including board-side cable housings and spare crimps. The two identical-build options are below. No order has been placed.

**Start with [AnalogOnly](split-supply.md)** to bench-test the pressure switch emulator without the MCU, OLED interface or any digital power components. The default assembly includes them. Both use a precision 5 V LDO for the sensor and watchdog. Also resolve the [loaded startup margin and powered open-wire fault](watchdog-margins.md). Use a calibrated pressure reference on a bench fixture.

### Schematic pages

Start at the overview[^source-3] and double-click a sheet to enter it. The upper row shows the hardware warning path. The lower row shows J2, measurement and the display. Follow **J2 pin 2** to both the pressure comparator and the MCU. Only the watchdog drives the isolated pair on **J2 pins 4 and 1**.

| Page | Sheet | Contents |
|---|---|---|
| 1 | Overview[^source-3] | Sheet connections, J2 pin tables, C8, D5–D7 and fiducials |
| 2 | 01 Power[^source-8] | J1, input protection, dedicated 5 V analog LDO, optional digital eFuse, buck and 3.3 V LDO |
| 3 | 02 Sensor[^source-9] | Current monitor, eFuse, reference and R4 temperature pull-up |
| 4 | 03 Watchdog[^source-10] | All U5 units, supervisor, inhibit LED and isolated switch |
| 5 | 04 Measurement[^source-11] | Input filters, U8, MCU, analog channel table and SWD |
| 6 | 05 Display[^source-12] | Switched OLED power, SPI protection and J3 |

### Reading the connections

Follow the wires on the overview. **+5V** feeds Sensor and Watchdog. **+3V3** runs from Power to Measurement and Display along the bottom of the sheet. **VBAT_PROT** goes to the battery divider on Measurement. The global supply symbols sit at the actual sources on Power. The switched **DISPLAY_3V3** rail stays on Display.

Keep the SCHEM-16 drawing style when editing. Use a short title and purpose in each dashed block, straight series branches, aligned values and visible leads at junctions. Keep the four input filters in the same order as the channel table. Keep the J2 and J3 protection devices in separate rows so their connections do not cross the connector wires.

### Parts and harness

Choose one native KiCad population. Check **96** parts for `AnalogOnly` or **176** for the full assembly when exporting with DNP excluded. The assembly matrix[^source-13] identifies every fitted and omitted component. J4, R49 and R66 remain unpopulated on both.

**J2 has a new pinout.** Use the [current wiring table and bench checks](watchdog-and-wiring.md). Older project notes use single-row pin numbers. On the two-row J2, **1 and 4** are the isolated return and switch signal. The sensor uses **3** for +5 V, **6** for ground, **2** for pressure and **5** for temperature.

| Two boards | Fitted per PCB | Per-board BOM | Two-board BOM | LCSC including cable hardware |
|---|---:|---|---|---|
| AnalogOnly | 96 | 56 codes[^source-14] | 192 parts[^source-15] | $67.35[^source-16] · Import[^source-17] |
| One of each | 176 + 96 | Full[^source-18] · AnalogOnly[^source-14] | 272 parts[^source-13] | $89.69[^source-19] · Import[^source-20] |
| Full | 176 | 78 codes[^source-18] · Quote[^source-21] | 352 parts[^source-22] | $105.28[^source-23] · Import[^source-24] |

Import one list once. Prices are a [26 December LCSC snapshot](lcsc-jlcpcb-2026-12-26.md) including pack sizes, gateway mating housings and spare terminals. Supply the wire, remote connectors, fuse, sensor and OLED separately. PCB, stencil, shipping, tax and assembly are extra. Check stock and crimp fit before purchase. The earlier dimensions-only JLCPCB quote was $11.10 for five OSP boards and one stencil, plus $8.54 economy shipping to Poland. Requote the finished design and review paste apertures before ordering.

The [eight-pin retail and assembly comparison](two-prototypes-2026-12-26.md), [five-board review](sourcing-2026-12-26.md) and [stock table](sourcing-2026-12-26.csv) describe earlier configurations.

Placement A top view with aligned regulator, signal and display sections[^source-5]

The drawing uses the board’s coordinates, rotations, pads and front legends. Package bodies and identification marks are illustrative. J4, R49 and R66 show bare pads. For measurement, use the PCB. To see the arrangement clearly in KiCad, toggle the ratsnest off in the PCB editor.

## What changed

This folder is an independent copy of the routed project[^source-25] at `b659e3c`. Keep the two projects separate. This copy includes its own symbol and footprint libraries, tables, design rules and export settings. It omits recovery files and old manufacturing outputs. Use the same KiCad 10 stock libraries as the original.

- Kept the 70 × 52 mm outline, four layers and 0.8 mm thickness. Repositioned and locked the new J1 and J2 headers on the left edge. J3, J4, H1–H4 and FID1–FID3 retain their original positions and locks. Use a 0.25 mm placement grid with local exceptions for pad access. C42 and C43 sit at X = 84.15 and 89.35 mm to give symmetrical VIN loops and leave room for the bootstrap connection. All footprints remain orthogonal.
- Removed old tracks, routed arcs, vias, length tuning, copper pours and generated teardrops. Keep the connector rule areas and the four-layer `ECU_contact` area with the local rules[^source-26]. The first routing pass connects the four mount pads to the new In1 ground plane.
- Aligned the regulators and their bypass parts, the clamps and divider banks, the MCU passives and the display protection. Grouped the five indicator LEDs at 3.25 mm pitch. From left to right they show watchdog inhibit (D22), sensor supply, 5 V, 3.3 V and battery supply. R39 stays close to the protected battery feed.

### Placement grid

KiCad origins in millimeters for the key power parts follow the current PCB. The sensor monitor U15 and R89 retain their positions. The three main columns of U14, U5 and U4 still align at Y = 77 mm.

| Block | Origins (X, Y) |
|---|---|
| Analog supply | U1 (72, 59.25), U3 (72, 70), U13 (83.5, 65.5) |
| Optional digital supply | U17 (79, 53.5), U16 (86.75, 57.5), L1 (86.75, 52), U2 (113.25, 61.75) |
| Pressure and current | U15 (79.5, 65), R89 (76.75, 65), U14 (72, 77), U5 (85, 77) |
| Contact and MCU | U6 (54, 89.5), U4 (98, 77), U8 (85, 90), U10 (98, 90) |

### Part changes in this copy only

| References | Placement choice | Still to check |
|---|---|---|
| C15 and C24 | [C913474](https://jlcpcb.com/partdetail/C913474), Murata GRM188Z71A475KE15D. 4.7 µF, 10 V, 0603 X7R replaces 0402 X7T. | Effective capacitance at 3.3 V, temperature, display inrush and final return loops. |
| U1, U13, U3 divider, U14 divider, D23/D26, U5C/D networks | [Updated voltage and current windows](watchdog-margins.md). R74 and R110 in parallel over R75. | Measure actual losses, recovery, load threshold and pressure faults. |
| U17, U16, U2 | [Protected digital branch](split-supply.md). C10 and U2.1 moved off +5V. | Verify startup, surge, overload latch and switched noise at the sensor and comparator pins. |
| J1 and J2 | [43045-0209](https://www.lcsc.com/product-detail/C587559.html) and [43045-0609](https://www.lcsc.com/product-detail/C587578.html), two rows, SMT solder nails. | Check 3 mm overhang, mating and PCB support. Verify [new J2 mapping](watchdog-and-wiring.md#wiring). |
| R89, U15, C39, R90–R95, Q4 | Sensor current trip on U5D, delayed release on U14, direct inhibit on Q4. | Confirm unloaded and minimum healthy currents, supply margin and fault timing. |
| R35, R44, R47, R53 | 33 kΩ on all four MCU measurement branches to limit backfeed. | Verify ADC acquisition time and error. |
| J3 | [Molex 505567-0771](https://www.lcsc.com/product-detail/C5309458.html), seven-way Micro-Lock Plus side-entry SMT. Removed unused pin 8. | Check plug 505565-0701, cavity orientation, mating clearance and D10–D12 routing. |
| R41 | [UNI-ROYAL 0402WGF4532TCE](https://www.lcsc.com/product-detail/C26980.html), 45.3 kΩ ±1% 0402 for the green 3.3 V indicator. Same resistance and footprint. | Verify D15 brightness on the bench. |
| U14 | [TI TPS389001DSET](https://www.ti.com/product/TPS3890/part-details/TPS389001DSET), [C2066907](https://www.lcsc.com/product-detail/C2066907.html). Smaller reel of the approved catalog supervisor for two bench boards. | No AEC-Q100 qualification. Measure loaded J2/3 voltage, both thresholds and recovery after a dip with the MCU off as well as running. |

## Placement checks

**Before routing · `7d76a51`.** KiCad 10.0.8 reported zero ERC violations, zero PCB rule violations and zero schematic parity issues. The 186 footprints include 11 unchanged locked anchors. There were 370 open connections at placement, zero tracks, vias or poured planes, and one board-level ECU exclusion. All existing footprint IDs are preserved.

**D5, U8 and U17 follow-up to `5058a2c`.** The detail views[^source-7] show the widened ECU exclusion, the four 33 kΩ resistors now grouped at U8 and the proposed access to U17. The changes affect 19 passive and diode footprints. All ICs stayed in place. The [checks and routing constraints](routing-plan.md#placement-comparison) include the 0.75 mm functional spacing rule and the 1.00 mm In2 geometry check. Both assembly exports still pass.

**Earlier placement pass ending at `5058a2c`.** Compared with `cc44c85`, 81 footprints changed position or angle. U16 and L1 moved 1 mm to the right for [TI’s converter arrangement](split-supply.md#converter-placement). U8 turned 180° in place so the four measurement inputs approach their pins in order. All other IC origins and orientations stayed fixed. The [placement comparison](routing-plan.md#placement-comparison) covers the sensor, watchdog, display and remaining routing constraints. Both builds passed the export checks. The schematic, board connectivity and parts lists are unchanged.

The earlier drawing cleanup after `f580c59` preserved all 119 net names, 485 pin assignments, part identities and both assembly variants. A check of the six KiCad sheets found zero wire crossings away from junctions, down from 15. Only the drawing changed in that pass.

Compared with `13c5791`, the netlist grew from 106 nets and 417 pins to **119 nets and 485 pins**. All old pins remain. Only three of those changed nets. U2.1 and C10.2 moved to /Power/DIGITAL_5V and U13.3 now joins its anode at GND. All 485 schematic pin assignments match the board. The six-sheet PDF and the changed blocks were inspected, including the variant DNP markings.

| Pad centers | Distance in mm |
|---|---:|
| U1.1 to C1.2 and U1.3 to C2.2 | 2.15 each |
| U2.1 to C10.2 and U2.3 to C6.2 | 1.98 and 2.64 |
| U17.1 to C49.2 and U17.10 to C40.2 | 2.10 and 3.88 |
| U16.2 to C42.2 and U16.10 to C43.2 | 1.83 each |
| U16.1 to C42.1 and U16.11 to C43.1 | 1.79 each |
| U16.12 to L1.1 and U16.7 to R97.2 | 2.86 and 1.20 |
| L1.2 to C46.2 and C47.2 | 4.25 each |
| U14.1 to R75.2 | 1.57 |

Run [verify-builds.py](verify-builds.py) with Python 3 and KiCad 10 to compare both live BOM and position exports to the assembly matrix, order quantities and saved net lists. It reads stored price and stock figures offline. Run [watchdog-margins.py](watchdog-margins.py) for the tolerance calculations. Repeat ERC and DRC with schematic parity separately.

### Routing and verification

Saved copper[^source-4] · [Routing plan and checks](routing-plan.md#completed-routing) · [All nets](verify-routing.py) · [Corner checks](verify-corners.py) · Sensor feed and monitor[^source-27] · [Sensor checks](verify-sensor-routing.py) · Regulators and planes[^source-28] · Input and buck[^source-29] · [Power checks](verify-power-routing.py) · Widths for all 119 nets[^source-30] · Regulator calculator[^source-31]

Preserve the isolated switch boundary and the ground reference under the output sense trace. Review U1 reverse current, heat spreading and U13 temperature before release. The [previous power comparison](power-options.md) predates the new watchdog and digital eFuse.

### Next review

Start with the [current bench priorities](watchdog-and-wiring.md#bench-priorities). Verify the Bosch minimum load and U14 recovery first. A powered sensor with an open signal lead can still mask low pressure through a bridge fault. Use an isolated receiver simulator during development. Verify J3 signal crossover and both crimp sizes. The [earlier schematic review](../reviews/SCHEM-17-review.md) and [original BGB wiring plan](../reviews/SCHEM-17-harness.md) predate the Micro-Fit pinout.

Scope U14 at loaded startup and check display switching for noise at the sensor inputs. The [calculated remaining startup margin](watchdog-margins.md#routed-copper-estimate) is only about 1.2 mV before the links and ground losses. Check U13 drift near the switching section. Verify D1 copper area, connector access, mounting envelopes and SWD legend printability. Keep the four isolated nets inside `ECU_contact` on F.Cu and the system nets outside it. Run DRC with the local rules and inspect every layer after filling.

Review the [thermal via and stencil guidance](../reviews/thermal-via-review-2026-12-26.md) before ordering. Calibrate the [copper model](thermal/README.md#reproduction) with measured loads and enclosure temperatures. The [placement estimates](sourcing-2026-12-26.md) use the [previously priced fabrication options](../reviews/sourcing/cost-options-2026-12-26.md).

### Review history

**26 December 2026 · Hierarchy before the supply split.** The move from `48b9744` to five child sheets preserved all 106 nets and 417 pin memberships. Nineteen local names acquired sheet prefixes. The previous Micro-Fit redesign had moved 18 pin assignments relative to `c9cb795`, including all six J2 contacts.

**26 December 2026 · Resistor drawing cleanup.** Use R90/R91 as the spacing example for short-lead resistors. Leave 2.54 mm of visible wire between the pin and a branch dot. Both R89 taps and the R92 lower tap now follow that pattern. The R92/R93 and R94/R95 pairs are centered on their junctions with aligned labels. KiCad exported the same 106 nets, 417 pin assignments, BOM and positions before and after the drawing edit.

Before the watchdog redesign, the owner approved three LCSC changes for the placement copy. Only J3, R41 and U14 changed in the parts list. The rear J3 legend lost the unused contact label. The C10 and C17 schematic labels now show capacitance and voltage on separate lines to avoid an overlap. Their parts and connections are unchanged. The full sheet, edited blocks, connector and legends were inspected.

The earlier eight-pin version passed ERC, placement DRC and parity checks after the first catalog U14 change. That version had 102 nets and 394 pin assignments.

On 26 December the user delegated the component changes and thermal choices, then specified a separate layout with placement first and traces later. The owner subsequently requested input protection, converter and regulator routing including thermal copper and power planes, followed by sensor power and current monitoring. The owner then requested the watchdog, the isolated output and all remaining traces, without teardrops or rounded routing. The owner then requested ground infill, stitching and a thermal comparison of both builds. The saved copper was simulated on 26 December. Thermal validation, assembly release and vehicle testing remain open.

[^source-1]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/oil-pressure-gateway-placement.kicad_pro`
[^source-2]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/oil-pressure-gateway-placement.kicad_pcb`
[^source-3]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/oil-pressure-gateway-placement.kicad_sch`
[^source-4]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/routing-review.svg`
[^source-5]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/placement.svg`
[^source-6]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/buck-placement.svg`
[^source-7]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/placement-review.svg`
[^source-8]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/01-power.kicad_sch`
[^source-9]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/02-sensor.kicad_sch`
[^source-10]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/03-watchdog.kicad_sch`
[^source-11]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/04-measurement.kicad_sch`
[^source-12]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/05-display.kicad_sch`
[^source-13]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/assembly-variants.csv`
[^source-14]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/analog-only/bom.csv`
[^source-15]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/analog-only/bom-2.csv`
[^source-16]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/analog-only/lcsc-2-2026-12-26.csv`
[^source-17]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/analog-only/lcsc-import-2-2026-12-26.csv`
[^source-18]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/bom.csv`
[^source-19]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/mixed/lcsc-2-2026-12-26.csv`
[^source-20]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/mixed/lcsc-import-2-2026-12-26.csv`
[^source-21]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/prototype-quote-bom.csv`
[^source-22]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/bom-2.csv`
[^source-23]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/lcsc-2-2026-12-26.csv`
[^source-24]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/lcsc-import-2-2026-12-26.csv`
[^source-25]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-16`
[^source-26]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/oil-pressure-gateway-placement.kicad_dru`
[^source-27]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/sensor-routing.svg`
[^source-28]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/ldo-routing.svg`
[^source-29]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/power-routing.svg`
[^source-30]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/routing-nets.csv`
[^source-31]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/ldo-budget.html`
