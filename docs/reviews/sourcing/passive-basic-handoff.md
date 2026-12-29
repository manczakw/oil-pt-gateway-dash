> **Historical reference.** See the [design history](../../README.md) for the original sources. Use the [current PCB guide](../../../pcb/README.md) for new builds.

# JLCPCB Basic passive conversion · implementation and handoff

Converted **80 of the 97 original fitted resistor and capacitor positions** using 20 verified JLCPCB Basic order codes. Four series networks add four placements, bringing the fitted total to **84 Basic and 17 Extended**. The MCU, analog comparator and ECU contact topology are unchanged. General-purpose passives were authorized. Each replaced two-terminal function retains its original nominal resistance or capacitance. Footprint changes and local rerouting are included.

## Applied substitutions

| Fitted references | Value | Package | Manufacturer part | JLCPCB Basic |
|---|---|---|---|---|
| R71 | 1k | 0402 | 0402WGF1001TCE | [C11702](https://jlcpcb.com/partdetail/C11702) |
| R18 | 100k | 0805 | 0805W8F1003T5E | [C149504](https://jlcpcb.com/partdetail/C149504) |
| C9, C11, C16 | 470nF / 25V | 0603 | CL10B474KA8NNNC | [C1623](https://jlcpcb.com/partdetail/C1623) |
| R1, R16, R17, R23, R25, R28, R37, R38, R42, R43, R47, R55, R59, R60, R61, R62, R63, R64, R65 | 0R | 0402 | 0402WGF0000TCE | [C17168](https://jlcpcb.com/partdetail/C17168) |
| R54, R57 | 10k | 0805 | 0805W8F1002T5E | [C17414](https://jlcpcb.com/partdetail/C17414) |
| R72 | 30k | 0805 | 0805W8F3002T5E | [C17621](https://jlcpcb.com/partdetail/C17621) |
| R78, R85, R86, R87, R88 | 30k | 0603 | 0603WAF3002T5E | [C22984](https://jlcpcb.com/partdetail/C22984) |
| R7 | 680R | 0603 | 0603WAF6800T5E | [C23228](https://jlcpcb.com/partdetail/C23228) |
| R35, R44, R53 | 330R | 0402 | 0402WGF3300TCE | [C25104](https://jlcpcb.com/partdetail/C25104) |
| R36, R67, R68, R69, R70 | 33R | 0402 | 0402WGF330JTCE | [C25105](https://jlcpcb.com/partdetail/C25105) |
| R2, R34, R40, R46, R82, R83, R84 | 100k | 0402 | 0402WGF1003TCE | [C25741](https://jlcpcb.com/partdetail/C25741) |
| R3, R14, R19, R24, R48, R50, R51, R52, R56, R58, R77, R81 | 10k | 0402 | 0402WGF1002TCE | [C25744](https://jlcpcb.com/partdetail/C25744) |
| R79 | 20k | 0402 | 0402WGF2002TCE | [C25765](https://jlcpcb.com/partdetail/C25765) |
| R6, R76 | 33k | 0402 | 0402WGF3302TCE | [C25779](https://jlcpcb.com/partdetail/C25779) |
| R27, R33 | 10k | 0603 | 0603WAF1002T5E | [C25804](https://jlcpcb.com/partdetail/C25804) |
| R15 | 1.5k | 0402 | 0402WGF1501TCE | [C25867](https://jlcpcb.com/partdetail/C25867) |
| C1 | 100nF / 100V | 0805 | CL21B104KCFNNNE | [C28233](https://jlcpcb.com/partdetail/C28233) |
| C5 | 1uF / 50V | 0805 | CL21B105KBFNNNE | [C28323](https://jlcpcb.com/partdetail/C28323) |
| C3, C10, C12, C13, C14, C17, C18, C21, C25, C28, C29, C32, C33, C34, C35 | 100nF / 50V | 0402 | CL05B104KB54PNC | [C307331](https://jlcpcb.com/partdetail/C307331) |
| R73 | 20k | 0805 | 0805W8F2002T5E | [C4328](https://jlcpcb.com/partdetail/C4328) |

## Remaining work

Extended or original parts retained: **C2, C4, C6, C7, C8, C15, C24, C38, R4, R5, R26, R32, R39, R41, R74, R75, R80**.

- C8, C4, C7 and R5 have larger Basic candidates (C28233, C28323 and C23228). Local placement trials caused clearance conflicts or required a longer bypass route. Rework their routing blocks and recheck decoupling or isolated-side geometry.
- C2 and C6 are regulator output capacitors. The verified single-part Basic options found at 22 µF and 10 µF used X5R. Keep the temperature rating and verify biased capacitance and ESR for replacements. C15/C24 need high-temperature 4.7 µF performance; a 1206 Basic X7R candidate requires a separate placement and DC-bias check.
- C38 sets hardware release delay. R4 and R32 have power/size constraints. R26, R39, R41, R74 and R80 include uncommon values. No confirmed single Basic substitute with the required value and ratings was implemented for these positions. C38 is 18 nF with 5% tolerance. R4 is a 2010 NTC fault resistor. Preserve their requirements during any network redesign.
- R75 stays paired with R74 at 0.1%. U14 already has a nominal 4.906 V rising trip against a 4.900 V low healthy supply case. Qualify any divider change together across tolerance, temperature, harness drop and recovery before changing this pair.

## Electrical and manufacturing checks

- Collapsing the four 100 kΩ + 30 kΩ series networks back to their original two terminals reproduces the previous netlist exactly. ERC passed with the stock Connector_Generic symbol library registered. After refill, DRC reported no errors, no opens and no schematic parity violations. Final board DRC also reported zero silkscreen violations.
- Package edits: C1 to 0805; C9/C11/C16, R7 and R78 to 0603. Assembly BOM, component positions, IPC netlist and the four-layer Gerber/drill ZIP are regenerated together in production/. The older root-level plots, ZIP and JLCPCB order spreadsheet are historical; do not mix them with this package.
- R27 and R33 are now 1%. Including the other divider resistors at their fitted tolerances, the calculated pressure trip spans 1.333–1.431 bar and signal overrange spans 90.85–95.25% of excitation. Those are resistor-only corners. Verify offset, sensor tolerance, temperature drift and harness loss at both boundaries, including the 5 V-only case. The lower overrange corner is close to the nominal 90% full-scale signal.
- The zero-ohm 0402 Basic jumper is rated 1 A continuous in the supplier’s [series datasheet](https://jlcpcb.com/api/file/downloadByFileSystemAccessId/8579705904671227904). Verify analog gain, excitation fault thresholds and filter settling on a populated board. No bench or assembler quote verification was performed.

## Sourcing and handoff

The [community catalog](https://cdfer.github.io/jlcpcb-parts-database/jlcpcb-components-basic-preferred.csv) supplied candidates. Each applied SKU was verified on its linked official JLCPCB page as library type base. Extended and promotional-Extended were excluded. The assembly order workbook is a historical match and was left intact. Re-match the new production BOM and CPL in JLCPCB, confirm Basic status, stocks, order quantities, pad orientation and DNP exclusions before ordering. The existing D22 LED mismatch is outside this passive-only change.

## Series network evaluation for the five-board build

R34 programs the eFuse current limit. R40 and R46 feed rail indicators. R83 feeds the pressure-fault indicator and its diagnostic branch. All four former 130 kΩ C93946 positions now use series pairs. Each uses C25741 (100 kΩ, 0402) plus C22984 (30 kΩ, 0603) in series. Both Basic part numbers already have feeders on this BOM. Removing the last C93946 placement is what eliminates its loading fee. The new placements are R85, R86, R87 and R88 respectively.

- Both members are rated ±1%, ±100 ppm/°C and −55 to +155 °C. Worst-case series resistance spans 128.7–131.3 kΩ. With 50 V across the pair and the unfavorable 1% split, the 100 kΩ member sees less than 39 V and the 30 kΩ member less than 12 V, against 50 V and 75 V ratings. At the original resistor's 62.5 mW rated load, dissipation is below 49 mW and 15 mW respectively, against 62.5 mW and 100 mW ratings at rated ambient. Apply manufacturer derating at elevated temperature. [100 kΩ part](https://jlcpcb.com/partdetail/C25741) · [30 kΩ part](https://jlcpcb.com/partdetail/C22984)
- The five-board matching workbook priced 20 original resistors at $0.028. Using the stored low-quantity prices of $0.0015 and $0.0050, twenty pairs cost about $0.130. Twenty extra placements add forty joints, about $0.064. With one feeder removed, estimated savings are **$2.90 for five boards on Economic or $1.36 on Standard**, before attrition, minimum purchases, subsidies and taxes. These numbers assume the assembly tier charges for C93946 and use both Basic feeders already in the order. At the same unit prices and marginal assembly rate, the extra cost is $0.0332 per board. The estimated saving disappears above about 92 boards on Economic or 46 on Standard. Get a fresh quote at the target quantity. [JLCPCB fee schedule](https://jlcpcb.com/help/article/pcb-assembly-price)

### Other networks considered

| Original | Candidate | Outstanding issue |
|---|---|---|
| R26, 180 kΩ | 150 kΩ + 30 kΩ | Widening 0.1% and 10 ppm/°C affects the low-pressure comparator trip. Recalculate the absolute threshold with comparator and sensor errors. |
| R32, 30 kΩ | Three 10 kΩ in series | Use parts sized for the original 250 mW and 200 V rating. Widening this divider affects both pressure comparators. Full-scale headroom already approaches the sensor tolerance. |
| R39, 560 kΩ | 510 kΩ + 30 kΩ + 20 kΩ | Two extra placements per board. A new 510 kΩ feeder would offset the removed feeder on Standard. Check tier and actual board fit. |
| R41, 45.3 kΩ | 30 kΩ + 15 kΩ + 300 Ω | Two extra placements and two additional feeder types on the current BOM. Check board fit and batch price. |
| R80, 2.10 kΩ | 2 kΩ + 100 Ω | The original sets the 5 V high-voltage fault threshold. Two 1% thick-film parts widen the error and temperature drift compared with the original 0.1%, 25 ppm/°C part. |
| R4, 4.7 kΩ / 0.75 W | Two parallel branches, each two 4.7 kΩ / 0.25 W resistors in series | Four 1206 placements in the harness fault path. Check hot derating, pulse load and fault duration before adopting. |
| R74 / R75 | Retain both 0.1% parts | The historical workbook selected **C26974, 1%** for R74 despite the 0.1% BOM comment. The live BOM specifies **C850960, 0.1%**. Lock the actual MPN when rematching. [R74 part specification](https://www.lcsc.com/product-detail/C850960.html) |
| C2, C6, C15, C24 | Parallel MLCCs | Nominal µF alone does not establish effective capacitance under DC bias, cold/hot operation, or regulator stability. Check the actual manufacturer's bias curves, physical space and loop lengths. |
| C38, 18 nF | Parallel timing capacitors | Maintain the original 5% initial tolerance, 50 V rating, and timing over temperature. No low-placement-count solution verified. |
