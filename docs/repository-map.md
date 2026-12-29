> Historical reference from before the project cleanup. For the live design use [current status](../STATUS.md).

# Oil pressure and temperature gateway

**[Current status and next steps](../STATUS.md)** · [SCHEM-18 project](../pcb/OIL-LINK.kicad_pro) · [Schematic](../pcb/OIL-LINK.kicad_sch) · [Routed PCB](../pcb/OIL-LINK.kicad_pcb) · [Project instructions](project-notes.md)

This repository contains the hardware for a Bosch PST-F 1 oil sensor, an STM32 monitor with an SPI OLED, and an isolated ECU switch emulator. The 5 V analog watchdog must operate independently of the MCU. The board is a bench prototype. There is no firmware project in this checkout.

Start with the [signal and power diagrams](../pcb/README.md#schematic-map) and [bench checks](../pcb/docs/bench-checks.md). The first target after bench validation is an Audi A4 B7 2.0 TFSI BGB. Use the [current J2 pinout](../pcb/02-bosch-and-harness.kicad_sch) for the prototypes.

## Repository map

The left column records historical paths. The links point to their current locations.

| Start here | What you'll find |
|---|---|
| `oil-pressure-gateway-pcb/`[^source-1] | [Routed reference](#routed-reference), [circuit lookup](#find-a-circuit), [project libraries](#project-libraries) and [local exports](#local-files-and-exports). |
| [`oil-pressure-gateway-placement/schem-18/`](../pcb) | Active routed design, [five child sheets](../pcb/README.md#schematic-map), [FULL and FALLBACK order files](../pcb/order/README.md) and checks. |
| [`oil-pressure-gateway-placement/`](schem-17) | Placement history, shared libraries and the earlier SCHEM-17 project[^source-2]. |
| [`docs/`](reviews) | [Design reviews](#design-reviews), the [watchdog follow-up](reviews/SCHEM-16-watchdog-fix-results.md), thermal-pad drawing and original handoff. |
| [`docs/sourcing/`](reviews/sourcing) | [Purchasing records](#purchasing-records), passive substitutions, the five-board parts match and a placement file example. |
| [`AGENTS.md`](project-notes.md) | [Connector pins](project-notes.md#smd-display-connector), [circuit description](project-notes.md#circuit-map), editing conventions, [mounting dimensions](project-notes.md#corner-mounting-holes) and [open checks](project-notes.md#open-work-and-verification). |
| [`gateway-components/`](parts) | The [earlier standalone component library](#standalone-component-library), datasheet links, part metadata, previews and Python tools. |

## Routed reference

The four KiCad files in `oil-pressure-gateway-pcb/`[^source-1] share the basename `oil-pressure-gateway-pcb`. Use the saved schematic and PCB together when a report or export disagrees with them.

| File | Where to look |
|---|---|
| `.kicad_pro`[^source-3] | Project entry point, net classes, trace and via presets, rule severities and BOM export settings. |
| `.kicad_sch`[^source-4] | Single A2 sheet, revision **SCHEM-16**. Check connections, symbol fields, MPNs, LCSC codes and do-not-populate (DNP) flags here. |
| `.kicad_pcb`[^source-5] | Routed **70 × 52 mm**, four-layer, 0.8 mm board. Check pad nets, placement, copper, keepouts, outline and silkscreen here. The front reads **REV 1.0.0** dated 2026-12-01. Some notes call it `PCB REV 01`. |
| `.kicad_dru`[^source-6] | Custom 0.15 mm clearance rule for U14 pad pairs 1–2 and 2–3. Keep it with the project when copying it for checks. |

**Why the counts differ.** The board has 152 footprints. Four grounded mounting holes (`H1–H4`) exist only on the PCB. Three fiducials (`FID1–FID3`) also appear on the schematic. Both sets are excluded from assembly. Of the 145 electrical footprints, `J4`, `R49` and `R66` are DNP, leaving **142 placements**.

### Find a circuit

Search for a reference or net in KiCad. The schematic groups these circuits on one sheet. Local net names can have a leading `/` in the PCB file.

| Function | References | Search terms |
|---|---|---|
| Battery input and regulators | J1, D1, D2, U1, U2 | `BAT_FUSED`, `VBAT_PROT`, `+5V`, `+3V3` |
| Sensor supply and harness | J2 pins 1–4, U3, R37, D6, D7 | `+5V_SENSOR`, `PST_F1_PRESSURE`, `PST_F1_TEMP_NTC` |
| Pressure and supply watchdog | U5, U14, R74–R77, Q1 | `PRESS_CMP`, `WATCHDOG_GATE` |
| Isolated ECU contact and inhibit indicator | J2 pins 5–6, U6, Q3, D5, Q2, D22 | `ECU_SWITCH_SIGNAL`, `ECU_SWITCH_RETURN`, `WATCHDOG_GATE INDICATOR` |
| Analog sensing and MCU | U13, R4, U8, U4 | `ANALOG_CLAMP_2V5`, `SW_PRESS`, `SW_NTC`, `SW_BAT`, `SW_SENSOR_V` |
| OLED and debug | J3, U10, D10–D12, J4, D17–D18 | `LCD DISPLAY` on the sheet, `DISPLAY_3V3`, `SPI_CS`, `SWDIO`, `SWCLK` |

### Project libraries

The project symbol table[^source-7] and footprint table[^source-8] resolve two local libraries under `libraries/`[^source-9]. Inspect the symbol's **Footprint** field to identify the exact land pattern.

| Library | Symbols | Footprints |
|---|---|---|
| GatewaySchematic | Project symbols[^source-10] | ICs, connectors, protection and passives[^source-11] |
| Legacy passive library | Passive and LED symbols | 0402 resistors, capacitors and LEDs |

SCHEM-16 J3 uses the stock `Connector_Generic:Conn_01x08` symbol and the local Molex 505567-0871 SMT footprint[^source-14]. Pin 8 is unconnected. The mechanical features use KiCad's `Mechanical` symbols and `Fiducial` and `MountingHole` footprints. See the original library notices[^source-15] and KiCad library license[^source-16] for provenance.

**Fiducial library versions.** KiCad 10.0.8 with the installed stock libraries passed ERC and zone-refilled DRC with schematic parity. A separate footprint checkout adds `pad_prop_fiducial_glob` to the same pad geometry. It produces three library mismatch warnings for FID1–FID3 on both sides of the D22 correction. Check the configured library version before changing those footprints.

## Design reviews

| File in `docs/` | When to use it |
|---|---|
| [Independent watchdog proposal](reviews/SCHEM-17-watchdog.md) | Proposed sensor-current check, delayed closure, fast inhibit and [reproducible calculations](reviews/SCHEM-17-watchdog.py). |
| [SCHEM-17 schematic review](reviews/SCHEM-17-review.md) | BGB switch requirements, false pressure indications, sensor supply recovery, OLED and MCU checks. |
| [SCHEM-17 cable plan](reviews/SCHEM-17-harness.md) | J1–J3 pin map, FLRY-B wire sizing, connector alternatives, cranking and fuse assumptions. |
| [Thermal vias and stencil openings](reviews/thermal-via-review-2026-12-26.md) | Package guidance from onsemi and TI, original Gerber overlap and limits of a via relocation trial. |
| [`SCHEM-16-watchdog-fix-results.md`](reviews/SCHEM-16-watchdog-fix-results.md) | December follow-up. Read first for U14 recovery, U5B overrange, the 22 kΩ fault case, the D22 correction and remaining bench checks. |
| [`SCHEM-16-watchdog-fix-instructions.md`](reviews/SCHEM-16-watchdog-fix-instructions.md) | Proposed changes and acceptance procedure. The results explain why R76 stayed at 33 kΩ. |
| [`SCHEM-16-thermal-pad-vias.svg`](reviews/SCHEM-16-thermal-pad-vias.svg) | Review drawing of 36 via centers in the U1, U2 and U3 thermal pads. |
| [`review-2026-11-29.md`](reviews/review-2026-11-29.md) | Routed SCHEM-16 review covering watchdog wiring, two power modes, assembly issues and OLED pin order. Its **70 × 45 mm** layout predates the corner mounts. |
| [`schematic_review.md`](reviews/schematic_review.md) | Earlier SCHEM-06 findings F01–F16, [fault matrix](reviews/schematic_review.md#protection-and-fault-matrix) and [bench plan](reviews/schematic_review.md#bench-acceptance-plan). Recheck findings against the current circuit. |
| [`oil_monitor_kicad_review_prompt.md`](reviews/oil_monitor_kicad_review_prompt.md) | The original review brief and requested checks. The findings are in the reviews above. |
| [`OIL-PRESSURE-GATEWAY-HANDOFF.md`](reviews/OIL-PRESSURE-GATEWAY-HANDOFF.md) | Original design goals, vehicle and harness assumptions, parts considered and [source links](reviews/OIL-PRESSURE-GATEWAY-HANDOFF.md#source-references). Its multi-sheet draft and seven-pin J3 map are historical. |

## Purchasing records

**SCHEM-17** · PCB BOM per board[^source-18] · Detailed two-board list[^source-19] · LCSC import including plugs and spare crimps[^source-20]. The [price check](schem-17/lcsc-jlcpcb-2026-12-26.md) includes the four cable lines separately from the PCB. The records below are historical.

| File in `docs/sourcing/` | When to use it |
|---|---|
| [Lower-cost assembly options](reviews/sourcing/cost-options-2026-12-26.md) | NextPCB calculator results, supplier discount conditions and sensitivity to component prices. |
| [U14 supervisor screen](reviews/sourcing/supervisor-2026-12-26.md) | R74 qualification, U14 availability and calculated margins for a possible future redesign. |
| [Five-board assembly estimate](reviews/sourcing/pcba-cost-2026-12-25.md) | 25 December 2026 calculator prices, Standard assembly fees, thermal via options and candidate replacements for unavailable parts. |
| [Five-board component audit](reviews/sourcing/parts-2026-12-25.md) | 25 December 2026 stock, quantities, Basic and Extended classes, prices and links to both suppliers for all 59 fitted codes. |
| [`passive-basic-handoff.md`](reviews/sourcing/passive-basic-handoff.md) | JLCPCB Basic substitutions, series resistor pairs, retained precision parts and cost assumptions for five boards. |
| [`lcsc_bom_review.csv`](reviews/sourcing/lcsc_bom_review.csv) | November 2026 sourcing audit with candidate parts, stock snapshots, prices and links. Generate a fresh BOM from the schematic for purchasing. |
| `bom-JLCPCB Assembly Order.xls`[^source-21] | Five-board JLCPCB snapshot, including D22 (`C511370`) and R74 (`C850960`). Check availability and matches again before ordering. The supplier file contains an OOXML workbook despite its `.xls` suffix. |
| `JLCSMT_Sample_CPL1.xlsx`[^source-22] | Four-row example of the component placement list (CPL) format. Actual placements are in `production/positions.csv` when exported. |

## Local files and exports

Git tracks Fabrication Toolkit settings[^source-23] so collaborators can reproduce the DNP exclusion and automatic zone fill. The [ignore rules](../.gitignore) keep the following files local to each checkout under `oil-pressure-gateway-pcb/`.

| Local path | Contents |
|---|---|
| `.history/` and `*-backups/` | KiCad's local recovery snapshots and backups. Use **File → Local History** in KiCad for recovery. No Git submodule setup is needed. |
| `*.kicad_prl`, `~*.lck`, `fp-info-cache` | Per-user editor preferences, open-file locks and footprint cache. |
| `production/bom.csv` and `production/positions.csv` | Grouped parts and per-reference placement coordinates, rotation and side. The inspected files cover the same 142 references. |
| `production/designators.csv` and `production/netlist.ipc` | All 152 board designators and the PCB electrical test netlist. |
| `production/oil-pressure-gateway-pcb.zip` | Gerbers, drills and drill maps. The BOM and placement CSVs sit alongside the ZIP. |

Regenerate fabrication and assembly outputs together from one saved revision before ordering. Keep any approved release package outside the ignored `production/` folder so a later export cannot overwrite it.

## Standalone component library

[`gateway-components/README.md`](parts/README.md) describes the original **GatewayMissing** package of 13 symbols and 11 footprints. Its library tables and rebuild tools apply only to this package. The active project uses the [two project libraries](#project-libraries) above.

| Under `gateway-components/` | Purpose |
|---|---|
| [`manifest.json`](parts/manifest.json), `BOM-COVERAGE.txt`[^source-24], [`SOURCES.json`](parts/SOURCES.json) | Index of early part choices, coverage, document URLs, revisions and hashes. |
| [Part and footprint records](parts/component-records.json) | The former 24 data.json files are indexed by their original paths. The original symbols and footprints are in the [recovery bundle](README.md#recover-earlier-files). |
| [`tools/`](parts/tools) | `rebuild_library.py` combines the sources into `GatewayMissing.kicad_sym`[^source-25] and `GatewayMissing.pretty/`[^source-26]. `sexpr.py` reads and writes KiCad data. `validate_library.py` checks pin bindings and geometry. |
| `previews/`[^source-27] | Browse the symbol sheet[^source-28] or footprint sheet[^source-29], then open the individual SVG or PNG. |
| `VALIDATION.txt`[^source-30], `validation-native.txt`[^source-31], `validation-geometry.json`[^source-32] | Saved checks for the standalone library. `SHA256SUMS`[^source-33] records package checksums. |
| [`LICENSE.md`](parts/LICENSE.md) and [`THIRD-PARTY-NOTICES.txt`](parts/THIRD-PARTY-NOTICES.txt) | Library licensing and attribution. |

[^source-1]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/schem-16`
[^source-2]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/schem-17/oil-pressure-gateway-placement.kicad_pro`
[^source-3]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/schem-16/oil-pressure-gateway-pcb.kicad_pro`
[^source-4]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/schem-16/oil-pressure-gateway-pcb.kicad_sch`
[^source-5]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/schem-16/oil-pressure-gateway-pcb.kicad_pcb`
[^source-6]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/schem-16/oil-pressure-gateway-pcb.kicad_dru`
[^source-7]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/schem-16/sym-lib-table`
[^source-8]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/schem-16/fp-lib-table`
[^source-9]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/schem-16/libraries`
[^source-10]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/schem-16/libraries/GatewaySchematic.kicad_sym`
[^source-11]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/schem-16/libraries/GatewaySchematic.pretty`
[^source-14]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/schem-16/libraries/GatewaySchematic.pretty/Molex_Micro-Lock-Plus_505567-0871_1x08_P1.25mm_Horizontal.kicad_mod`
[^source-15]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/schem-16/libraries/THIRD-PARTY-NOTICES.txt`
[^source-16]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/schem-16/libraries/LICENSE.md`
[^source-18]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/schem-17/bom.csv`
[^source-19]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/schem-17/lcsc-2-2026-12-26.csv`
[^source-20]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/schem-17/lcsc-import-2-2026-12-26.csv`
[^source-21]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/docs/sourcing/bom-JLCPCB Assembly Order.xls`
[^source-22]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/docs/sourcing/JLCSMT_Sample_CPL1.xlsx`
[^source-23]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/schem-16/fabrication-toolkit-options.json`
[^source-24]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/gateway-components/BOM-COVERAGE.txt`
[^source-25]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/gateway-components/GatewayMissing.kicad_sym`
[^source-26]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/gateway-components/GatewayMissing.pretty`
[^source-27]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/gateway-components/previews`
[^source-28]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/gateway-components/previews/symbols-contact-sheet.png`
[^source-29]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/gateway-components/previews/footprints-contact-sheet.png`
[^source-30]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/gateway-components/VALIDATION.txt`
[^source-31]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/gateway-components/validation-native.txt`
[^source-32]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/gateway-components/validation-geometry.json`
[^source-33]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/gateway-components/SHA256SUMS`
