> **Historical reference.** See the [design history](../README.md) for the original sources. Use the [current PCB guide](../../pcb/README.md) for new builds.

# Thermal vias and stencil openings

**26 December 2026 · Placement review**

The new design is a separate, placement-only project. It has no traces or selected thermal via pattern. Thermal simulation is deferred. The original routed board[^source-1] remains unchanged. The temporary routing trial below is for reference only.

## What the original board shows

The [thermal-pad drawing](SCHEM-16-thermal-pad-vias.svg) identifies 36 plated 0.30 mm drills inside solder lands on the SCHEM-16 board at `b659e3c`. The top mask opens over each entire land, even with global via tenting enabled. Open holes can draw solder into the barrels during reflow.

| Parts | Ground land | Paste openings in the original footprint | Drill overlap |
|---|---|---|---|
| U1 and U2, onsemi NCV4274C | DPAK pad 2, 6.40 × 5.80 mm each | Four rounded 3.05 × 2.75 mm windows per tab, 89.9% of land area | All 16 drill circles per tab lie inside the openings. |
| U3, TI TPS26625DRCR | Exposed pad 11, 1.65 × 2.40 mm | Two 1.50 × 1.06 mm windows, 80.3% of land area | Two drill centers lie under paste. The other two sit in the 0.20 mm stencil web, where their 0.30 mm drills still overlap paste. |

## Package and fabrication guidance

- **U1 and U2.** [Onsemi NCV4274C/D, pp. 1–3 and Fig. 21](https://www.onsemi.com/download/data-sheet/pdf/ncv4274c-d.pdf) identifies pin 2 and tab 4 as ground. Heat spreading depends on connected copper. The data sheet gives no required via count. [Onsemi SOLDERRM/D, Fig. 4](https://www.onsemi.com/download/reference-manuals/pdf/solderrm-d.pdf#page=10) suggests roughly 50% tab aperture area and full-size lead openings for DPAK, discussing a typical 0.203 mm stencil. Review actual stencil thickness and paste volume with the assembler. Aperture area alone cannot predict final solder coverage or voids.
- **U3.** [TI TPS2662x Rev. F, §12.1](https://www.ti.com/lit/ds/symlink/tps2662.pdf#page=35) requires direct soldering to the RTN plane for rated power. The original board connects RTN, GND and pad 11 together. This disables the eFuse's reverse-input protection. D2 provides upstream reverse-battery protection. [TI’s DRC0010J drawings, pp. 44–45](https://www.ti.com/lit/ds/symlink/tps2662.pdf#page=44) make vias application-dependent. If used, follow the indicated locations and fill, plug or tent holes under paste. The stencil example gives 80% printed coverage at 0.125 mm thickness. [TI SLUA271C, §3.4.1](https://www.ti.com/lit/an/slua271c/slua271c.pdf#page=7) explains how backside tenting can trap air and increase voiding.
- **Fabrication.** [JLCPCB’s via rules](https://jlcpcb.com/help/article/pcb-via-covering) exclude holes in pads and holes less than 0.35 mm from a pad from ordinary ink plugging. Confirm the clearance measurement, finish and available fill-and-cap options for the selected stackup before committing to a process.

## What the temporary trial established

A separate routed copy moved the 36 thermal vias outside the lands and relocated three capacitor ground vias. Comparing all 480 Excellon via drills to the front Gerbers showed zero paste intersections. Only the 32 existing mounting-hole ring vias intersected mask openings. The smallest thermal drill-edge gap to a mask opening was 0.5325 mm. A capacitor via near C14 had only 0.3125 mm, so the trial did not establish board-wide ink-plugging eligibility.

All 36 thermal vias met the main front and inner ground pours. Two beside U1 reached only isolated patches on the bottom layer. The trial established geometric clearance only. It did not establish equivalent cooling, compliance with TI’s example via locations or assembly yield.

**For the next layout**, reserve continuous copper around both regulator tabs and the U3 return. When routing begins, compare via options against the package drawings and fabrication process. Check filled copper, full drill circles, mask and paste together. Verify joint coverage and temperatures on a first assembly before release.

[^source-1]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-16/oil-pressure-gateway-pcb.kicad_pcb`
