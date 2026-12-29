# Reproduce the Bench J checks

Run these commands from [`pcb/`](../). Use KiCad 10.0.8 with its Python bindings and stock KiCad symbols and footprints registered. Set `KICAD_CLI` to a different CLI executable for the scripts if needed. The board and order checks use KiCad's `pcbnew` module. Run those two scripts with KiCad's Python interpreter if it differs from system Python.

## Inspect the saved design

```sh
python3 tools/verify.py
python3 tools/supply_check.py
kicad-cli pcb drc --all-track-errors --schematic-parity --exit-code-violations -o saved.rpt OIL-LINK.kicad_pcb
kicad-cli pcb drc --all-track-errors --schematic-parity --refill-zones --exit-code-violations -o refilled.rpt OIL-LINK.kicad_pcb
python3 tools/verify-pcb.py
```

- [Schematic checks](verify.py) run ERC, inspect the exported XML, compare both fitted BOMs and reconcile every direct-wire FULL position against the [DigiKey single-board estimate](../order/quotes/digikey-prices-2026-12-28.csv). They also check the [used MCU pins](../../firmware/firmware.md) against the UFQFPN28 pin names. The DC examples include an accidental PA0 output with the pressure lead open and a stuck but plausible pressure voltage.
- [Supply screen](supply_check.py) checks the resistor-only pressure, sensor current and U3 thresholds, F2 loading and cold-start current, the OLED startup estimate, the indicator currents, the U6 drive change with R123, the assumed Q2 gate short and sensitivity to component spread using the assumptions in the [digital supply review](../docs/buck-layout.md). Review these constants after changing the regulator or limits.
- [Board checks](verify-pcb.py) examine the fills saved in the PCB. Save zones in KiCad first. [Geometry helpers](copper_checks.py) inspect LED polarity, pad spacing, paths, corners, reference coverage and stitching. Review any change in measured counts against the layout.
- [Reference data](reference/) cover 110 nets, 465 pin assignments, 168 FULL parts, 98 common parts and 11 locked anchors in KiCad nanometres. Each [RAW_OK link](../docs/bench-checks.md#raw_ok-debug-links) has one fault output on pad 1 and the common line on pad 2. Compared with Rev I, deleting R134 and R135 removes four pins. Only F2.2 changes net among the remaining 465 pins. It now shares BUCK_IN with U16.5, C40–C42 and R103. Check both direct paths from F2 to the input vias and the intact R16 feedback takeoff. Keep both output banks upstream of their debug links. For rev.1.0.1 only J3 moved among the locked anchors. Check its X coordinate of 114.55 mm against the [mechanical notes](../docs/enclosure-review.md). The board check verifies the 7 mm LED centres, polarity and D31 cathode connection. The exporter checks the five top labels and artwork revision. Review any changes to the reference files independently. The exporter never rewrites them.
- [Thermal tools](thermal/README.md) extract copper and test the mesh and solver. Rev J requires updated dissipation and cooling inputs before predicting temperatures.

## Refresh the handoff

Run the following from `pcb/` with KiCad's Python bindings.

```sh
python3 tools/export-order.py
```

The [exporter](export-order.py) refreshes both BOMs, position files, [assembly maps](assembly_map.py) and parts lists in [order/](../order/). It builds the six-page schematic, single-page watchdog, `JLCPCB-Gerbers.zip` and the private `SCHEM-18-Bench-J.zip` in the ignored `production/` directory. Only the Gerber archive goes to the PCB manufacturer.

The exporter reads [dated supplier snapshots](../order/quotes/) separately from generated shopping lists. It packages the [board notes](../docs/) and [firmware notes](../../firmware/firmware.md) in one directory so the links work after extracting the kit offline. Links to firmware source and tools become plain text in the kit because those files stay in the repository.

- The current [two-FULL import with connectors](../order/FULL-x2-with-harness-DigiKey-import.csv) combines the generated 62-line base with the [10-line harness supplement](../order/Harness-DigiKey-import.csv). The exporter checks header MPNs, part number uniqueness and the 530-piece total before packing. Order one white OLED separately from TME. See the [wiring table](../docs/wiring.md) for crimps and spares.
- Native BOMs and position files include J1 and J2 on both variants and J3 on FULL. The maps show these footprints in blue. The direct-wire lists omit the connectors, housings and terminals. This gives **165 parts on FULL and 96 on FALLBACK**. Check polarity and provide strain relief. Keep J2.1 isolated from J2.6.
- [FULL-x2](../order/FULL-x2-shopping.csv) uses the [two-board estimate](../order/quotes/FULL-x2-Rev-J-estimate-2026-12-28.csv) for 387 pieces on 62 lines. The exporter checks fitted demand, spare counts, MPNs and the net total. The 50 zero-ohm links cover 42 placements and eight spares. U16 has one spare. The file uses Rev I prices with revised demand. See the [Rev J supplier check](../order/rev-j.md#order-status) for verified availability and totals. [FULL-x1](../order/FULL-x1-shopping.csv) retains the single-board estimate for 199 pieces. `Net PLN` records line totals before shipping and tax. Check all entries in `Review alternate at` against the design MPN, particularly the proposed LED substitutes. The design keeps the original indicator circuit. The other imports give exact assembly demand with blank price columns. Recheck order quantities, price breaks, stock and delivered cost before buying.
- The script checks native ERC, two DRC passes, schematic and PCB pin maps, variant membership, part fields, placement, grade rows and links in the offline kit. It parses the nine Gerber file functions and units, checks the closed 70 × 52 mm outline, compares copper and mask flash centers with pads and vias, and reconciles every plated drill. The empty nonplated drill file is omitted. Review the supplier preview for process capability, legibility and alignment.
- The bench order and kit omit stencils. For a future connector-equipped assembly, `--stencils` generates separate native FULL, FALLBACK and mixed plots using temporary boards. The script compares fitted aperture counts and centers, keeping all unpopulated bypass sites closed. Review aperture dimensions and foil suitability separately before fabrication.

Inspect all six PDF pages and changed blocks. Confirm page 4 is still the watchdog. The two copper images in the [layout notes](../docs/buck-layout.md) are manual exports of the filled board. Review or refresh them before packing. Validate both assemblies on the bench.
