> **Historical reference.** See the [design history](../../README.md) for the original sources. Use the [current PCB guide](../../../pcb/README.md) for new builds.

# Five assembled gateways · 26 December 2026, Europe/Warsaw

**Check NextPCB’s standard turnkey service first.** If the discount covers the full eligible assembly charge and parts cost about $110, the five-board subtotal would be **$163.88–$185.34** before extras. Only the bare-board prices came from the calculator. No files were uploaded. Component availability, assembly charges and the discount remain unconfirmed.

The original routed board[^source-1] retains [36 thermal vias in solder lands](../SCHEM-16-thermal-pad-vias.svg). **The tented price does not apply to that layout.** The separate placement study has no routed traces or selected via plan. Both options below model a future routed design with five assembled boards, 142 fitted parts per board and 59 order codes. J4, R49 and R66 remain unpopulated.

## What fits a $200 budget

All amounts are USD. The last column is the amount left for net assembly charges, sourcing fees, inspection and other extras before freight and taxes.

| Via process | Five bare PCBs | Parts for five | Subtotal | Each | Left from $200 |
|---|---:|---:|---:|---:|---:|
| Tented, with vias clear of solder lands | $53.76 | $110.12 | $163.88 | $32.78 | $36.12 |
| Nonconductive fill and copper cap, Type VII | $75.22 | $110.12 | $185.34 | $37.07 | $14.66 |
| Tented, parts 20% higher | $53.76 | $132.15 | $185.91 | $37.18 | $14.09 |
| Type VII, parts 20% higher | $75.22 | $132.15 | $207.37 | $41.47 | −$7.37 |

At **$150** the parts ceiling is **$96.24** with tenting or **$74.78** with fill and cap, even with zero net assembly fees. Moving vias saves **$21.46** across this batch. If relocating them would impair heat spreading or the ground return, price [filled and capped vias](https://www.nextpcb.com/blog/pcb-via-tenting-plugging-filling-guide) before changing the layout.

## How to reproduce the comparison

- **Fabrication.** The [NextPCB calculator](https://www.nextpcb.com/pcb-assembly-quote) was checked manually on 26 December. Use five 70 × 52 mm four-layer FR-4 boards, TG135 with random laminate supplier, 0.8 mm thickness, 1 oz outer and 0.5 oz inner copper, green mask, white legend, 5/5 mil trace and space, 0.30 mm drills, lead-free HASL, flying probe test and IPC Class 2. NextPCB makes the 1 × 1 panel with 9 mm rails on top and bottom. Verify these limits after routing.
- **Parts.** The [25 December audit](parts-2026-12-25.md) and [candidate BOM](pcba-cost-2026-12-25.md#parts-requiring-a-decision) give $97.1117 for 56 available JLCPCB lines, $1.521 for C15/C24 (`C913474`, 0603), $0.54 for R74 (`C852723`, 0.1%) and $10.95 for five exact U14s (`TPS389001QDSERQ1`) at an earlier distributor price. The 20% sensitivity uses the unrounded $110.1227 total. Confirm exact parts, minimums and losses with NextPCB.
- **Assembly.** [NextPCB’s standard offer](https://www.nextpcb.com/blog/200-Off-PCB-Assembly) covers up to $200 of eligible setup, assembly and operation fees for 1–10 turnkey FR-4 assemblies. Eligible SMT charges must reach $50 and customer-supplied parts must stay below 5%. Add any uncovered amount to the subtotal. Request [X-ray inspection](https://www.nextpcb.com/turnkey-pcb-assembly) for U3, U4 and U14 and confirm the stencil and thermal-pad process. The [Rev0 offer](https://www.nextpcb.com/offers) excludes X-ray inspection.

For comparison, the [JLCPCB estimate](pcba-cost-2026-12-25.md) with the same parts allowance and vias moved clear of lands was **$283.75**. [PCBWay’s $29 promotion](https://www.pcbway.com/blog/PCB_Design_Layout/How_to_Get_29_PCB_Assembly_and_Meet_the_Requirements_e334dbde.html) caps the entire order at 600 placements. Five of these boards require 710.

[^source-1]: [Recovery bundle](../../README.md#recover-earlier-files) · `0276140:archive/schem-16/oil-pressure-gateway-pcb.kicad_pcb`
