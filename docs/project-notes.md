> Historical reference from before the project cleanup. For the live design use [current status](../STATUS.md).

# Oil pressure and temperature gateway

Start with [current status and next steps](../STATUS.md). Use the [repository map](repository-map.md) to find the project, reviews and sourcing records. Read the live KiCad files before relying on a prior chat, render or archive.

**Bench A history.** The active project at the time of these notes was SCHEM-18 Bench A in a nested placement folder. See the archived kit[^source-1]. The original paths in prose describe the old tree. Use the [archive index](README.md) to locate these revisions today.

**SCHEM-16 status.** Start with the [1 December watchdog results](reviews/SCHEM-16-watchdog-fix-results.md) for the 70 × 52 mm board, D22 correction and remaining checks. The [29 November routed-board review](reviews/review-2026-11-29.md) describes the earlier 70 × 45 mm outline. U5B pin 5 is connected to R76/R77, and the eight-pin J3 table below applies only to SCHEM-16. The placement, routing and open-work descriptions dated 25 November are historical.

## Project and priorities

- **Owner decisions, 26 December 2026.** Bench first, then Audi A4 B7 2.0 TFSI, engine **BGB**. The intended installation replaces the original pressure switch with a Bosch PST-F 1 `026154401F`. The isolated emulator plugs into the original switch circuit while the MCU measures oil pressure and temperature. The S4 B8.5 is a possible later target. Avoid carrying switch assumptions between vehicles.
- Mount the gateway in the cabin near the gear lever. Use a short SPI OLED cable. Route the sensor and isolated switch harness to the engine bay. Use a fused ignition-switched 12 V feed, preferably live during cranking. The owner will fit the branch fuse. Its rating, the cable lengths, receiver, polarity and return still need verification. See the [harness map and wire constraints](reviews/SCHEM-17-harness.md). The purchased FLRY-B is understood to be 0.75 mm² and cannot be crimped directly into 505431-1000 terminals. The owner requires a compact positive lock with fully surface-mounted contacts and retention. Splices are acceptable. Keep the existing headers pending a fit review. The [SMT alternatives](reviews/SCHEM-17-harness.md#compact-locking-smt-options) require a wire diameter check.
- **Two hand-assembled bench prototypes.** Prefer one LCSC component order plus JLCPCB bare boards and a top stencil. Maintain the one-board KiCad BOM[^source-2] separately from the two-board shopping list[^source-3] and LCSC import[^source-4]. Preserve the housing and terminal rows when refreshing the latter two. Verify stock, pack multiples and prices at ordering time. Keep J4, R49 and R66 DNP. The OLED is a Raystar REA012864AEYAP3N00000 with CH1116, 128 × 64 pixels and an 80 °C operating maximum.
- **SCHEM-17 only.** Use side-entry Micro-Lock Plus headers J1/J2/J3 with 2/6/7 pins. Mate them to 505565-0201/-0601/-0701. J3 pins 1–7 connect to Raystar 1, 2, 7, 3, 4, 6, 5 respectively. Keep J2/6 isolated from board ground. U14 is the catalog TPS389001DSET, R74 is the RT series and R41 is the UNI-ROYAL 45.3 kΩ indicator resistor. Review the [SCHEM-17 findings](reviews/SCHEM-17-review.md) before routing, especially false closure from pressure/NTC cross-wiring, ADC backfeed, U3/U14 recovery and the original switch load.
- The [MCU-independent watchdog proposal](reviews/SCHEM-17-watchdog.md) is a calculation for bench evaluation. U5D is still spare and U14 MR is still tied high on the live schematic. Keep the planned current monitor and qualification circuit out of the purchasing files until implemented and checked.
- The populated legacy ECU emulator is the primary hardware watchdog. It must operate with the MCU unpowered, absent or stalled, as long as the analog supply and sensor are valid. Preserve the ability of hardware to open the contact on bad or low pressure. There is no MCU approval or veto input on the live circuit. Any future MCU veto must only be able to open the contact and needs an explicit design review.
- Work to the requested scope. Prefer small, reversible changes. Keep the schematic readable with left-to-right flow, functional blocks and short local wires. For placement, preserve approved IC/connector anchors unless asked to move them and align passive banks where local pad distances allow.
- This prototype has no demonstrated automotive qualification, production DFM approval or completed bench acceptance. An ERC pass checks schematic consistency. It does not establish correct watchdog behavior. Keep the OEM warning circuit independent during bench bring-up.

## Documentation

- Update the relevant Markdown alongside each meaningful change. Keep [STATUS.md](../STATUS.md) as a short, dated snapshot of the current design, verified results, open decisions and next steps. Refresh it when a design choice, test result, risk or priority changes. Identify the design revision tested and distinguish calculations, bench measurements and dated supplier snapshots.
- Keep project conventions in `AGENTS.md`, the file map in `README.md`, and detailed reviews and sourcing evidence under `docs/`. Link to the supporting evidence from the status file. Preserve historical reports with their original revision context.

## Git workflow

- Commit small, verified changes frequently with concise, action-oriented messages. Include related documentation in the same commit when practical. Keep unrelated work separate.
- Push completed work on `main` to `origin/main` without waiting for a reminder, unless the user asks to keep it local. Use a normal fast-forward push and confirm the remote commit matches local `main`.

## Files and tools

| File or directory | Role |
|---|---|
| `oil-pressure-gateway-pcb/oil-pressure-gateway-pcb.kicad_sch` | Live single-sheet schematic, SCHEM-16 after the SMD J3 substitution |
| `oil-pressure-gateway-pcb/oil-pressure-gateway-pcb.kicad_pcb` | Live routed 70 × 52 mm PCB with 145 electrical footprints, four grounded corner mounts and three top-side fiducials |
| `oil-pressure-gateway-pcb/oil-pressure-gateway-pcb.kicad_pro`, `.kicad_dru` | Project rules, four-layer setup and U14 scoped DSE clearance rule |
| `oil-pressure-gateway-pcb/libraries/`, `sym-lib-table`, `fp-lib-table` | Pinned local KiCad symbols and footprints for the SCHEM-16 board |
| `oil-pressure-gateway-pcb/fabrication-toolkit-options.json` | Shared export settings. Regenerate the ignored `production/` folder for the selected revision |
| `docs/schematic_review.md` | Original review, F01–F16, fault matrix, sourcing links and bench plan. Findings describe an earlier revision |
| [`docs/sourcing/`](reviews/sourcing) | [Five-board cost and design tradeoffs](reviews/sourcing/pcba-cost-2026-12-25.md), [59-code stock audit](reviews/sourcing/parts-2026-12-25.md), earlier matches and passive substitutions. Regenerate the BOM from the live schematic before ordering |
| `docs/OIL-PRESSURE-GATEWAY-HANDOFF.md`, `gateway-components/` | Earlier project decisions, harness hypotheses, draft parts, drawings and source links |
| Earlier design inputs | User-supplied SCHEM-10 edit list and SCHEM-11 watchdog consolidation plan |

Keep KiCad recovery data in the local `.history/` directory. Git ignores it, `*.kicad_prl`, editor locks, caches and backups. Use the project directory for the requested revision. All redesign work stays in `oil-pressure-gateway-placement/`.

KiCad 10.0.8 was used for these passes. Use native ERC, netlist export and PCB DRC with schematic parity. Compare reference/pin-to-net mappings before and after every part substitution. The headless helper needs stock symbols from `Connector_Generic` and `Mechanical` and stock footprints from `Fiducial` and `MountingHole`. See [project libraries](repository-map.md#project-libraries) for the fiducial version difference. The power-pcb-design skill from ChengminLi/AI-PCB-layout was used for placement and routing.

## Schematic readability standard

Use the cleaned-up SCHEM-16 schematic[^source-5] after the 1 December 2026 drawing cleanup as the visual reference for future schematic edits. Match its functional grouping, left-to-right signal flow and spacing.

- Keep related parts together in labeled blocks. Align repeated components and branches on the schematic grid. Draw series resistors on a common axis with visible space between symbols. Route short, orthogonal wires and use net labels where they make a long or cross-block connection easier to follow.
- Show references, values and brief functional notes where they help explain the circuit. Keep datasheet URLs and procurement fields in symbol properties. Keep all text clear of symbols, wires, junctions and block borders.
- Before handing off an edit, inspect the full sheet and zoom into each changed block in KiCad or an exported PDF. Look for stacked symbols, cramped values, stray fields, unnecessary bends and content outside its block. Fix what the visual check exposes and inspect the revised drawing again.
- Run KiCad ERC separately from the visual check. For drawing-only edits, compare the before and after KiCad netlists to confirm that net names and pin assignments match.

## SMD display connector

**SCHEM-16 reference only.** Use the [seven-pin wiring map](reviews/SCHEM-17-harness.md#continuity-before-power) for SCHEM-17.

- SCHEM-16 specifies **Molex 505567-0871** (`5055670871`), [LCSC C585387](https://www.lcsc.com/product-detail/C585387.html). It replaces Molex 220098-0871 / C19803186, the old eight-position side-entry through-hole header. The new header is the same 505567 SMT series as J1 and J2.
- The LCSC search and detail payloads dated 23 November 2026 showed 5,451 units immediately available. The [JLCPCB part record](https://jlcpcb.com/partdetail/Molex-5055670871/C585387) existed and showed a pre-order offer with a 19-piece minimum in that snapshot. Reconfirm actual orderable quantities and assembly terms before placing an order.
- The recommended cable housing is Molex **505565-0801**, [LCSC C505367](https://www.lcsc.com/product-detail/C505367.html). The search returned 6,155 units in that snapshot. Review terminal choice and cavity orientation against the harness. The previous 220098 header's 204532 housing was sourced against its own mating drawing.
- The schematic uses the stock `Connector_Generic:Conn_01x08` symbol with J3-specific value, MPN, LCSC, datasheet and footprint fields. All eight pin anchors, the J3 instance and pin IDs, and all 99 exported nets were verified. ERC found zero violations with the stock symbols registered.
- The validated SMD footprint `Molex_Micro-Lock-Plus_505567-0871_1x08_P1.25mm_Horizontal.kicad_mod` is installed in the project library `oil-pressure-gateway-pcb/libraries/GatewaySchematic.pretty/` and resolves from J3. Its eight contact lands are 0.80 × 1.20 mm on 1.25 mm pitch, with two unnumbered SMT retention pads. Use the [Molex drawing, sheets 2–3](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/505/505567/5055670871_sd.pdf) to check insertion direction, space and stencil assumptions. The drawing's recommended layout uses 1.6 mm PCB thickness as a reference. The current layout is 0.8 mm. Retain the current stackup until the mechanical and fabrication implications are reviewed.
- The live PCB uses the SMD J3 footprint. Check the mating direction, board-edge clearance and the display ESD bank whenever J3 moves.

| Connector | Part / pins |
|---|---|
| J1 power | Molex 505567-0271, C5197296. 1 BAT_FUSED, 2 GND |
| J2 sensor and ECU | Molex 505567-0671, C585388. 1 +5V_SENSOR, 2 GND, 3 pressure, 4 NTC, 5 ECU switch signal, 6 isolated ECU switch return |
| J3 display | 1 GND, 2 DISPLAY_3V3, 3 SPI_CS, 4 SPI_SCK, 5 SPI_MOSI, 6 SPI_DC, 7 SPI_RESET, 8 NC |
| J4 SWD | 61300511121. 1 +3V3, 2 SWDIO, 3 SWCLK, 4 NRST, 5 GND |

## Circuit map

The part numbers below describe SCHEM-16. See [placement changes](schem-17/README.md#part-changes-in-this-copy-only) for SCHEM-17.

- **Input and supplies**. Fused input at J1 with D1 Liown 5.0SMDJ24CA-Q bidirectional battery TVS and D2 ST STPS1H100AY series reverse-battery diode to VBAT_PROT. The 5 V and 3.3 V regulators are U1 NCV4274CDT50RKG and U2 NCV4274CDT33RKG. U2 is fed from +5V. R1/R16 are regulator isolation links. D1 was downsized from the earlier SM8S part in SCHEM-15. Preserve space for the manufacturer's reference copper area of 8 × 8 mm per terminal and the short surge return. The smaller package did not establish vehicle load-dump qualification.
- **Sensor**. U3 TPS26625DRCR is fed by regulated +5V and supplies +5V_SENSOR through R37. D6/D7 protect the sensor harness. U3 RTN/GND/EP treatment and the real transient return path must be considered against the current topology. Do not claim the eFuse alone handles reverse battery. In the earlier harness mapping Bosch cavities 2/3/4/5 were pressure/excitation/ground/temperature. Verify off-board connector numbering from the mating view before wiring.
- **Analog and MCU**. U4 STM32G031G8U3 monitors the sensor independently. U8 TMUX1511PWR switches the protected pressure, NTC, battery and sensor-excitation measurement channels. BAT_DIV and SW_BAT are separate nets. Firmware needs measured +5V_SENSOR as the denominator for the ratiometric pressure calculation. Bosch's nominal 0–10 bar transfer is Vout/Vs = 0.1 + 0.08 × Pbar. The temperature circuit uses the nominal 2.5 V clamp/reference node, U13 LM4040B25IDBZR, and nominal 4.7 kΩ pull-up R4. Include the actual bias voltage, loading and ADC scaling in calibration. No firmware behavior is proven by this schematic.
- **Display**. U10 TPS22950CQDDCRQ1 switches DISPLAY_3V3. D10–D12 protect the display lines and D17/D18 the SWD/reset lines. These are low-voltage interfaces. Check pin-one mapping, ESD return geometry and display hot-plug/inrush.
- **Watchdog**. The 5 V LM2901BQDRQ1 at U5 replaced the three comparator packages U5/U15/U16. Its open-collector outputs feed WATCHDOG_GATE through individual links. U14 TPS389001QDSERQ1 adds sensor-supply supervision. R14 (10 kΩ) pulls the gate to board +5V and R82 (100 kΩ) biases it to GND when the pull-up rail is absent. The gate drives Q1, which controls the U6 optocoupler LED. Q3 BSS159N H6327 is on the isolated contact side. D5 SMBJ24A-Q is used across the isolated ECU pair. Q2 drives the D22 inhibit indicator. Keep ECU_SWITCH_RETURN separate from board GND.
- **Nominal watchdog behavior**. The schematic notes 1.38 bar pressure trip, +5V_SENSOR undervoltage at 4.876 V falling and 4.906 V rising, about 19 ms release after excitation is restored, and a nominal 5.17 V upper excitation threshold. These are design targets. The power-on open-contact behavior must be verified with the engine stopped, sensor open or shorted, and MCU supply off. U5B pin 5 receives the R76/R77 overrange reference. R76 stays at 33 kΩ for characterization, and the 31.6 kΩ ±1% candidate failed the signed temperature and input-error screen.

## PCB placement tutorial

Use this workflow for future placement and re-placement passes. The order of priority is electrical and mechanical constraints, routing access, schematic grouping, alignment, then minimum board area.

### 1. Read the live board and schematic

- Open the current PCB and schematic together. Export the netlist and list footprints, native KiCad groups, locks, tracks, vias, zones and the outline. Group membership can disappear when a board is saved or ungrouped in the editor. When needed, recover functional membership from the schematic section boxes and confirm it against the nets. Treat earlier ZIPs and renders as reference snapshots.
- Record the board outline, connector mating faces, mounting constraints and the requested layer use. Keep footprint IDs, schematic links, pad numbers, nets, DNP status and existing copper. Inspect any pre-existing segment before moving its footprint. The last placement pass carried the short U14 reset stub with its original pad and net.
- Check schematic-to-PCB parity before editing. Report missing or extra footprints by reference. TP6, TP7 and TP8 showed as schematic-only in the earlier 88 × 56 mm placement snapshot. The current project reports zero schematic parity issues.

### 2. Floorplan schematic groups on a coarse grid

- Give each functional section an explicit placement rectangle and align the rectangle origins. Use native KiCad groups if the user wants to select or move a whole block. Keep logical subcircuits that share one package in the same physical block. U5 is a single SOIC even though the schematic shows several comparator sections. Arrange the associated parts by the side of the package and pins they use.
- Start with connectors and fixed mechanics. Then place battery protection, regulators, sensor power, the analog watchdog and isolated output, and finally the mux, MCU, SWD and display. Put connectors at an edge where plugs can actually mate. Place protection by the corresponding connector pins. Use small subgroups for repeated pressure, NTC, battery and excitation filters.
- Reserve lanes between blocks **before** packing parts. Decide which side of each block carries power, analog inputs, SPI, SWD and returns. Keep connector-side clearance, via fanout, reference-plane continuity, power-pour room and the ECU isolation boundary visible in the floorplan. Keep an empty region only if it has a purpose such as routing, copper area, tool access or mating clearance.
- This revision used an **8 mm grid for block origins**, **2 mm footprint-free lanes** between neighboring blocks and an **88 × 56 mm** outline. These are this board's working dimensions. Check lane width against the actual number of traces, widths, clearances and via diameters before applying the numbers to another design. The lanes are for routing, so leave them usable as copper.

### 3. Place by physical pads and escape direction

- Start with the major packages and fixed components. Check which actual pad each capacitor, resistor or diode serves. Rotate the part so its connected pad faces the target pad and the next trace can leave from the appropriate side.
- Place the input/output and bypass capacitors at the IC pins, with a short path to the matching return or a nearby ground via. Leave room for that return. Reserve room for the D1 battery TVS copper and surge return before adding other parts. Keep the battery surge loop away from quiet analog routing.
- Keep the U6 ECU-side copper separate from system ground. Check the clearance under and around the optocoupler before trial-filling reference or power planes. The intended stackup uses F.Cu and B.Cu for signals, In1.Cu for the system GND reference, and In2.Cu for supply pours. Track the bottom-side return path where a route approaches or crosses the power split.

### 4. Pack the remaining parts into small banks

- Use short aligned rows and columns around each IC. Put similarly sized resistors and capacitors on parallel axes where the pad access works. Start with a 2 mm placement rhythm inside a block. Shift a bank or use finer offsets where package courtyards or direct connections need it.
- Treat the repeated resistor/capacitor banks like rectangles that interlock. Fill coherent rows and columns first. Leave enough room at the end of a row to escape traces and place vias. Align repeated cells in a similar way so the board can be inspected visually.
- Preserve the best local pad positions even when a part falls off the local grid. A straight row is a tie-breaker between electrically comparable placements. If a bank forces detours, blocks a package exit or takes over needed power-copper space, move or split that bank. Grow the relevant block or shift the floorplan if needed.

### 5. Sketch the route before freezing placement

- Write the desired order of actual pads for critical nets. For a point-to-point signal, use a single path. For a multi-drop net, decide where the main path runs and where a short branch is justified. Size power distribution around current and return geometry. A plane or broad pour can be the right distribution for a supply net.
- Put series resistors in the direction of travel, with the IC-facing pad toward the source and the outgoing pad toward the destination. Check the order of parallel signals at the block boundary and connector. Use bends, layer changes and reversals only where they solve a routing constraint.
- For this display, the five trial SPI paths used **U4 → series resistor → D10/D11/D12 signal pad → J3**. The path passes through the ESD signal pad, so a separate trace to the diode is unnecessary. Keep the ESD ground return short.

### 6. Compare, verify and save

- Compare candidates using pad-to-pad distances, estimated connection length, projected crossings, likely vias and the space left for copper and routing. These estimates help choose what to test. Favor a candidate with clean real trial routes over one that only scores better on the estimate.
- On a working copy, trial-route representative **complete** paths, including IC pad escape, series resistors, protection pads and connector pins. Include paths that cross between blocks and test via-to-via spacing. Trial-fill and inspect the planes if making claims about copper area or ground continuity. Run native KiCad DRC, including schematic parity, on the trial and the proposed placement board.
- Inspect a top view and a trial-routing close-up. Confirm no parts block routing lanes, connector access or thermal copper. Compare the saved file with the pre-edit source for footprint links and net/attributes, and keep a backup. Check for an open PCB editor or changes on disk just before writing. Keep trial copper in the test copy when the requested deliverable is placement.
- For the routing-aware placement snapshot, the separate trial completed **29 connections** across SPI, analog and SWD with zero routing-rule violations. All five display paths passed through their ESD signal pads. This is evidence for those tested paths. Completing the rest of the board still requires routing, filled planes, full DRC and a review of the known schematic issues.

The USB-C adapter used for placement practice measured 1.38 mm between each regulator output pad and its capacitor pad. Measure distances on the actual board before choosing a placement.

## Corner mounting holes

The 1 December revision adds four plated M2.5 clearance holes using KiCad's `MountingHole:MountingHole_2.7mm_M2.5_Pad`. Each uses a Ø2.70 mm plated drill and a Ø5.40 mm copper pad with exposed copper on both faces. H1–H4 are board-only mechanical footprints excluded from the BOM and placement files. All four pads connect solidly to system GND on the filled In1.Cu plane, F.Cu and B.Cu. The isolated ECU copper keepout still applies.

The outline grew from 70 × 45 mm to 70 × 52 mm by adding 2.55 mm at the top and 4.45 mm at the bottom to clear the existing corner components. The X edges, footprint placements and routed traces were retained. The hole pattern is 61.80 mm horizontally by 45.00 mm vertically. Hole centers are 4.10 mm from the nearest left or right edge and 3.50 mm from the nearest top or bottom edge. In KiCad board coordinates, moving clockwise from the top left, the centers in mm are H1 (53.00, 52.00), H2 (114.80, 52.00), H3 (114.80, 97.00), and H4 (53.00, 97.00).

The layout reserves a Ø6.0 mm screw-head or washer envelope. Verify the selected fasteners and enclosure against that envelope. Bare metal hardware can bond the enclosure to system GND. KiCad 10.0.8 DRC after refill reported zero violations, zero unconnected items and zero schematic parity issues. A separate Excellon check found all four Ø2.70 mm hits in the plated file. Regenerate the fabrication and assembly archive from the live project before ordering because the saved exports from November predate this change.

## SCHEM-16 drawing cleanup

The 1 December schematic cleanup is a presentation-only update. The 100k/30k pairs R40/R86, R46/R87 and R83/R88 are drawn as straight series branches, as is the U3 ILIM pair R34/R85. Pin numbering and the intermediate nets are preserved. The MCU resistor bank and decoupling row use aligned annotations and more spacing. The sensor connector now reads left to right with the independent watchdog blocks. The ADC, display and comparator blocks have clearer field placement. The sensor-supply sense box surrounds its actual circuit, and the NTC annotation identifies R4 as the hardware pull-up to the nominal 2.5 V reference.

Keep datasheet, procurement and footprint fields in the symbols, hidden on the drawing. Show the reference and the electrical value or short part identifier where they help read the circuit. The pre-edit and post-edit KiCad netlist exports agree on all 102 net names and 394 pin memberships, as well as components and sourcing data. Schematic ERC passed with no violations. This cleanup does not advance SCHEM-16 or change PCB REV 01.

## Ground stitching, front legend and assembly fiducials

- PCB REV 01 dated 2026-12-01 adds 128 through GND vias using the existing Ø0.55 mm copper / Ø0.30 mm drill. There are 96 perimeter vias aligned to the existing 2.00 mm pitch where the filled GND permits. The two upper rows follow the lattice at Y = 49.8755 and 51.8755 mm, with gaps where the power copper and fiducials require clearance. The intermediate lower row at Y = 95.8755 mm runs continuously between X = 57.7255 and 109.7255 mm. The lower-right legend is spaced between the via rows. The other 32 vias are eight per corner mount on a 2.25 mm radius, with the upper patterns rotated slightly to clear pre-existing drills. The new vias connect to the filled F.Cu, In1.Cu and B.Cu system GND. All existing traces, vias, part positions and zone outlines, including the ECU isolation keepout, were preserved.
- The front legend in the bottom-right open area reads `OIL P/T GATEWAY`, `REV 1.0.0` and `2026-12-01`, with a pressure-gauge pictogram made from editable KiCad silkscreen lines. Earlier notes use `PCB REV 01` for this board. The schematic design revision remains SCHEM-16.
- FID1–FID3 are on the top face, with their corresponding `Mechanical:Fiducial` symbols in the schematic's PCB assembly fiducials box. KiCad board coordinates in mm are FID1 (60.7255, 94.8755), FID2 (110.7255, 54.8755) and FID3 (112.7255, 92.8755). The stock `Fiducial:Fiducial_1mm_Mask2mm` footprints provide Ø1.00 mm bare copper and Ø2.00 mm mask openings without stencil apertures. FID1 sits in the lower-left margin, clear of the D1 / BAT_FUSED copper pour. The closest courtyard edge is approximately 4.37 mm in from the board outline. Fiducials are PCB fabrication features that are excluded from BOM and component-placement exports. The standard assembly panel can also require fiducials on its rails. [JLCPCB edge rails and fiducials](https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order)
- KiCad 10.0.8 schematic ERC and board DRC with filled zones and schematic parity passed. Regenerate the fabrication and assembly files before placing the order.

## Current KiCad fabrication and silkscreen settings

- Keep the selected JLCPCB 0.8 mm four-layer build and use mechanical through vias. In **Board Setup → Design Rules → Pre-defined Sizes**, trace widths in mm are **0.15, 0.20, 0.25, 0.30, 0.40, 0.50, 0.75, 1.00, 1.50**. Through-via diameter/drill presets in mm are **0.55/0.30, 0.60/0.30, 0.70/0.35, 0.80/0.40, 1.00/0.50**. The KiCad Default netclass uses **0.20 mm width, 0.20 mm clearance, and 0.60/0.30 mm vias**. Select wider power traces or pours based on current and return geometry. These presets avoid the listed small-via surcharge conditions. Reconfirm actual production options when ordering. [JLCPCB rigid PCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities/)
- Price via treatment separately from drill size. The [36 vias in U1–U3 solder lands](reviews/SCHEM-16-thermal-pad-vias.svg) require a compatible assembly process. Check current fill-and-cap availability, stencil coverage and panel requirements before quoting this layout. Ordinary ink plugging is unsuitable for these lands. Recheck the assembly tier for the actual stackup before counting Basic part savings.
- Hide footprint reference designators on the fabrication silkscreen. Keep the references in KiCad for schematic-to-PCB parity, BOM and placement exports. Preserve connector and LED labels, pin legends, board identification, artwork and footprint outlines when editing silk visibility.
- The 25 November 2026 placement snapshot DRC found **zero errors**, **148 text-height warnings**, **two silkscreen-overlap warnings**, **284 unrouted connections**, and **zero schematic parity issues**. The clean silkscreen checks from earlier snapshots describe those saved versions. Use the live results for the next cleanup.

## Open work and verification

Follow the [current priorities](../STATUS.md#next-steps). The numbered checklist below is from the routed reference. The checks below apply when revisiting those parts of the design. Earlier placement and routing counts describe historical snapshots.

1. **Qualify the watchdog thresholds and fault coverage.** The current netlist connects U5 pin 5 to R76/R77 and D25 pin 3. Complete the U14 brownout and sensor-end short measurements in the [SCHEM-16 watchdog fix results](reviews/SCHEM-16-watchdog-fix-results.md). The retained R74/R75 and R76 values are for characterization. Use the same report to close the two-mode 22 kΩ residual fault and the thermal-pad via and stencil process.
2. **Continue from the live PCB.** The 68 × 43.6 mm unrouted PCB was an earlier snapshot. The 88 × 56 mm placement and trial-route ZIPs are separate historical snapshots. The earlier verified routing-stage-1 ZIP in this chat's outputs contains 254 segments, 112 vias, six pours, the ECU-side keepout, and 163 remaining connections. It is a historical snapshot. Reuse only after comparing changes with the live PCB. The prescribed layer use is F.Cu/B.Cu for signals, In1.Cu as the system GND reference and In2.Cu for 5 V/3.3 V power islands. Use local copper pours and stitching where needed. Review the keepout and isolation around U6. C12 and R27 grounds fell outside the proposed GND plane in the old routing pass. Resolve their placement or route with the watchdog circuit without putting a ground pour under the ECU side.
3. **Check mechanical and PCB finish.** Confirm the new J3 assembly fit and pin 1, harness clearance, strain relief and enclosure clearance. Refill zones and run full DRC including schematic parity after the connector swap and each routed block. Inspect front and back return paths, LDO thermal copper, D1 surge copper, ground continuity around the ECU exclusion and reference transitions on the power-split layer.
4. **Schematic and production checks remain distinct.** Review the current revision against the historical F01–F16 list. Confirm exact package IDs, rail capacitor effective capacitance and ESR, hot thresholds and ESD margins, firmware ADC acquisition and bias, and parts orderability. Use a current-limited fixture and isolated ECU simulator before testing on an actual harness. The review contains power, fault, thermal, contact-current, OLED hot-plug and vehicle transients bench plans. The user requested that schematic edits proceed without waiting for bench passes. No such passes were performed.
5. Before manufacturer release, generate fresh BOM, position and fabrication outputs. Cross-check all fitted LCSC SKUs, approved alternatives and DNP settings against the live schematic and PCB, then confirm JLCPCB orderability. Keep the project libraries and distinct historical design artifacts with the handoff.

[^source-1]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/bench-a/SCHEM-18-Bench-A.zip`
[^source-2]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/schem-17/bom.csv`
[^source-3]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/schem-17/lcsc-2-2026-12-26.csv`
[^source-4]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/schem-17/lcsc-import-2-2026-12-26.csv`
[^source-5]: [Recovery bundle](README.md#recover-earlier-files) · `0276140:archive/schem-16/oil-pressure-gateway-pcb.kicad_sch`
