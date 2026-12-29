# OIL LINK PCB project

Read [Rev J status and estimate](order/rev-j.md) and [SCHEM-18 Bench Rev J](README.md) first. The [project status](../STATUS.md) separates the current build from earlier estimates. Use the KiCad project in this directory with its own local libraries and rules. Keep the 5 V analog path independent of digital power. [U16 supplies 3.3 V through R16](docs/buck-layout.md). Keep U16.3 connected to C46 before the link. The fixed X3F has no independent output cutoff on this board. U4.3 shares +3V3 after R16 with U8 and the display switch.

## Approval before supplier updates

After any KiCad change, finish the local checks and regenerate the affected order files. Summarize the revision and proposed supplier changes, then **ask the owner and wait for explicit approval** before uploading revised files or changing any supplier cart or order. Ask again for each new revision. Approval to update a cart never authorizes placing or paying for an order.

## SCHEM-18 build policy · 28 December 2026

- `FALLBACK` is the 5 V analog assembly, including its sensor loads and independent isolated switch. `FULL` contains that same hardware plus the digital branch. Use the named KiCad variants and keep J1 and J2 separate. Never merge the sensor and digital fuse functions.
- The owner selected the Taiwan Semiconductor LSMC24CAH at D1 on both builds for a lower surge clamp and the Eaton PTSA120648V016 at F2 on FULL to reduce cost. Replacing U17 and its control parts with F2 removes the controlled ramp, input overvoltage cutoff, active current limit and latch-off. Keep U1 and C49 upstream of F2. Use a protected fixture and follow the [input checks](docs/bench-checks.md#input-protection) before loading the buck.
- FULL uses [ST’s shared supply circuit](https://www.st.com/resource/en/datasheet/stm32g031g8.pdf#page=44) with capacitor-only decoupling. Keep C21 (100 nF) and C24 (10 µF nominal, verify at least 4.7 µF effective under bias) local to U4, retain R16 for debugging and leave VREFBUF disabled. Verify the direct connection, local returns and both variant exports. Compare ADC noise with the OLED off and updating on the bench.
- Target automotive components on the common path. Industrial components are acceptable on FULL-only circuitry. The industrial LM4040C25FTA at U13 is explicitly accepted on both. For this bench pair the other existing grade gaps are deferred. Keep the [grade review](order/FALLBACK-grades.csv) complete by MPN, order code and reference. No vehicle release is implied.
- Update the price snapshot, checks, maps, PDFs, ordering guide and kit together after any design substitution. Keep estimates, checkout totals and promotions separate. The owner selected **two FULL builds with connectors, one spare U16 and one shared white Raystar OLED**. Five bare boards without a stencil. Rebuild an empty DigiKey cart from the [72-line import](order/FULL-x2-with-harness-DigiKey-import.csv) once. Verify 530 pieces and the OIL LINK rev.1.0.1 silkscreen. Keep the 62-line direct-wire list separate. Use loose housings and terminals. The owner has the Bosch plug. Follow the [white OLED test](docs/bench-checks.md#full-supply-and-adc-checks) before setting brightness. Preserve the MCU, OLED interface, LEDs and connector footprints. Review LED alternates before buying. The LCSC carts are historical.
- Fit R126–R131 on both builds. Keep each U5 and U18 fault output on its own 0 Ω link to `RAW_OK`. An open link masks a fault. Follow the [bench isolation procedure](docs/bench-checks.md#raw_ok-debug-links) and restore all six before acceptance.
- For the [bench links](docs/bench-checks.md#bench-debug-links), leave R133, R136 and R137 empty on both builds. Use 0402 RC0402JR-070RL when testing. Isolate U3 before bridging R136. Never combine bypass and shutdown. On FULL, F2 feeds U16, C40–C42 and the enable divider directly. Remove power and lift F2 to disconnect the buck input. Keep R16 after the feedback takeoff. There is no PTC bypass footprint.
- Keep D27, D28 and D31 in both builds. D29 and D30 are FULL only. The red OPEN lamp senses OPTO_K via R124 and Q2. Never use a lamp as evidence of actual contact state. Keep [the indicator checks](docs/bench-checks.md#indicator-checks) synchronized with the firmware convention of PB5 high for debug.

## Supply annotations

Keep supply ratings on sheets 01, 02 and 05 aligned with the [bench current table](docs/bench-checks.md#source-ratings-and-disconnects). Separate part ratings, hold and trip currents, programmed thresholds, assumed loads and demonstrated continuous capacity. Retain R1 and R16 after the local output network, F2 directly before the buck input bank and R37 and R38 after the supply switches. Check actual connectivity and population before adding another 0 Ω link. Keep R34 fitted for current programming.

## Firmware and schematic notes

Use the [firmware pin map](../firmware/firmware.md) with the actual U4 UFQFPN28 pinout. Preserve PA6 as ADC1_IN6. Use transmit-only SPI1 on PA5 and PA7. Keep PA13, PA14 and NRST accessible. Firmware observes sensor conditions and has no ECU contact input or output. Keep the notes on sheets 02–05, the startup checks, the firmware map and the offline kit in sync when pin assignments or measurements change.

## Board identification

SCHEM-18 Bench Rev J is marked **OIL LINK rev.1.0.1**. The previous JLCPCB job is rev.1.0.0. Keep the pulse drop, lettering and divider together in the OIL LINK group on F.SilkS. Use `YYYY-MM` for the printed release month and keep `Manczak` as signed. Preserve the [7 mm LED row and J3 setback](docs/enclosure-review.md) and keep the branding below J3 on the front. Synchronize the export check, assembly maps and ordering instructions when the marking changes.

## SCHEM-18 drawing conventions

- Use a few words per sheet on the overview. Omit component lists. On detail sheets, skip captions that repeat the wiring or symbols. Keep limits, assembly exceptions, debug warnings and firmware constraints where they help. Keep ADC scales and pin assignments together in the channel table. Put explanations and test steps in Markdown. Keep the five checks for contact closure on the watchdog sheet synchronized with the live divider values, supply limits and restart behavior.

- Read left to right. Place inputs on the left, processing in the middle and outputs on the right. Keep the overview, power, watchdog and MCU diagrams as editable KiCad graphics. Use bar for the oil pressure checks. Show the PRESS_B branch to U14 SENSE and the RAW_OK branch to MR. Only turn-on has a 20 ms delay. Keep the high sensor signal fault distinct from high oil pressure. Keep the MCU path independent of the switch. Update the diagrams when the electrical paths or variant populations change.
- Use a 1.27 mm grid for component anchors, visible symbol fields, wires and labels. Keep parallel channels in the same order. Prefer staggered tees and keep wires clear of symbol leads. Show capacitor ratings alongside capacitance and keep resistor tolerances in the component data or a nearby note. Synchronize any edited `Val` captions with the hidden footprint fields before checking parity.
- Use the project-local [U4 drawing](libraries/Gateway18.kicad_sym) with ADC inputs on the left and SPI outputs on the right. Check all 28 numbered pins when changing the symbol. Pin order on the drawing follows function.
- Use the [five-sheet map](README.md#schematic-map). Keep the top sheet for the system connections, variant notes and FID1–FID3. Put J2, C8, D6 and D7 on the Bosch sheet. Keep D5 with the isolated ECU output.
- Use orange for supply rails, teal for pressure and temperature, and purple for SPI clock, MOSI and chip select. Keep signal names readable in monochrome. Leave routine control, status and return wires in the standard style.
- Use the [SCHEM-18 passive symbols](libraries/Gateway18.kicad_sym) for resistors and nonpolarized capacitors. `R` and `C` use 5.08 mm schematic pin spacing. The `_Long` versions use 7.62 mm spacing and the same body dimensions. Choose by drawing space and retain actual values, footprints and procurement fields on the instances.
- A sheet rename changes local net paths. Update the project sheet list, PCB links, scoped net names and [pin-map check](tools/verify.py) together. Preserve UUIDs, compare net memberships, and rerun the saved and refilled board checks.

## Installation constraints confirmed 26 December 2026

- One Bosch PST-F 1 replaces the Audi A4 B7 BGB oil-pressure switch. The isolated emulator alone goes to the original F1 connector. A parallel switch, a second oil port and additional harness conductors are excluded.
- Preserve the [six J2 cavities](docs/wiring.md#wiring). Both pressure checks branch on the PCB from J2.2. Sense excitation locally at J2.3. Keep the two isolated pins separate from system ground.
- The analog circuit must work with no digital supply, MCU, display or firmware. Keep the same pressure and excitation loads on both builds. A plausible wrong voltage can fool both checks. Describe the specific faults each change addresses.
- Use an isolated receiver simulator and a calibrated pressure reference for bench tests. Vehicle compatibility, harness fault tolerance and temperature limits remain unproved.

## Verification and release

- Use the [tool instructions](tools/README.md) and the frozen comparison data in tools/reference. Run ERC, verify both named BOMs, inspect the PDF and rerun saved and refilled PCB DRC with schematic parity. After a supply change recheck the corner calculations, sensing, ADC quiet path and display steps.
- Preserve all 11 locked anchors, the four-layer ECU exclusion, straight tracks and disabled teardrops. Inspect filled copper and clearance to via drills. Build the order package from the saved PCB and omit stencils by default.
- Refresh both filled-copper views in the [buck layout notes](docs/buck-layout.md) after routing changes to the converter. Update the [ordering guide](order/README.md) and Markdown. Generate PDFs and ZIPs locally with `tools/export-order.py`. Keep `production/` ignored and commit the reviewed CSVs and assembly maps. Keep the fitted-only stencil routine. Raw KiCad variant paste plots previously included unpopulated openings.
