# Rev D pre-order review · One FULL and one FALLBACK

> **Historical Rev D evidence.** Rev E adds six [watchdog links](../../pcb/docs/bench-checks.md#raw_ok-debug-links). Rev F adds [R132–R137](../../pcb/docs/bench-checks.md#bench-debug-links). Use the [current assembly guide](../../pcb/order/README.md) for the latest files and counts. The Rev D Gerber and stencil results below apply to the earlier layout only.

**27 December 2026 · Bench prototypes.** I found no reason to change the PCB or fitted parts before this bench order. The review covers the layout in the pre-squash snapshot `bffb97d`, the firmware annotations and a fresh LCSC catalog check. The [assembly guide](../../pcb/order/README.md) lists the three supplier files. No orders, vendor CAM acceptance, firmware execution, physical tests or vehicle qualification are recorded.

## LED interaction with the watchdog

| Circuit | Finding from the actual connections | Remaining check |
|---|---|---|
| D27 and D28, both builds | D27 uses protected input power. D28 taps the board rail upstream of R89. Neither contributes to U15's measured sensor current. The two Kelvin tracks remain 1.997 mm each. | Check 5 V on the board and at the sensor through startup, cranking and warm operation. |
| D29 and D30, FULL | D29 uses +3V3 after R16. D30 uses PB5 through R122. The digital branch has no command wire to the isolated switch. | PB5 high adds about 3.4 mV of drop across R117 in the estimate. Keep it quiet during ADC samples and repeat with activity. |
| D31, both builds | R123 pulls up OPTO_K when either series gate opens. R124 senses that node through 100 kΩ. Q2 sinks the red LED current separately. No current is taken directly from RAW_OK or WATCHDOG_GATE. | The lamp senses the command only. Loss of 5 V also makes it dark. Inspect for OPTO_K bridges and measure actual receiver current independently. |

At a 2 V LED drop the new load on U1 is about **2.65 mA open and 1.83 mA closed**, including R123. The LEDs use 0402 lands with all five cathode bars checked against pad 1. Mount D31 with its cathode left, opposite to the green parts, with J1 top left. The [green](https://www.lcsc.com/product-detail/C22470306.html) and [red](https://www.lcsc.com/product-detail/C25503345.html) LEDs have an 85 °C ceiling. The [grade gaps](../../pcb/order/FALLBACK-grades.csv) still apply.

### U6 drive calculation

The extra path while closing is R123 in parallel with R7 and U6's emitter. Its current also flows through Q4 and Q1. [The DC calculation](../../pcb/tools/supply_check.py) replaces the pull-up and conducting transistors with their Thévenin equivalent.

| Example | U1 rail | U6 forward drop | R7 / R123 | Q4 + Q1 | Before OPEN | With OPEN |
|---|---:|---:|---:|---:|---:|---:|
| Nominal | 5.00 V | 1.33 V | 680 Ω / 10 kΩ | 7.4 Ω | 5.339 mA | 5.334 mA |
| Low rail, high drop | 4.95 V | 1.50 V | 686.8 Ω / 9.9 kΩ | 10.4 Ω | 4.948 mA | 4.941 mA |

The nominal difference is about **0.1%**. The second example already fell below 5 mA before the indicators. [Vishay](https://www.vishay.com/docs/84433/voma617a.pdf#page=3) characterizes current transfer at 5 mA, 5 V collector voltage and 25 °C. That test point cannot establish the receiver load or hot and cold margin. The examples use [U1's ±1% specification](https://www.ti.com/lit/ds/symlink/tps7b83-q1.pdf), ±1% resistors and [MOSFET data](https://assets.nexperia.com/documents/data-sheet/2N7002NXAK.pdf#page=6) at 5 V gate drive and 100 mA. The actual gate voltages and load differ. No guaranteed worst-case current is implied.

With Q2's gate shorted to ground behind intact R124, the 5.2 V divider example leaves approximately 0.473 V across R7 plus U6, about 0.477 V with R123 +1% and R124 −0.1%. **A direct short from OPTO_K to ground bypasses both series switches.** Inspect U6.2, Q4.3, R123.2 and R124.1 before power. Run [indicator and receiver checks](../../pcb/docs/bench-checks.md#indicator-checks) on each build.

The closest exposed ground opening to the four OPTO_K pads in the front mask plot is H4, 1.51 mm from U6.2. The two R123 mask openings have a 0.37 mm gap. A bridge across R123 would put +5 V directly on Q4's drain and short the rail to ground when Q4 and Q1 conduct. Check R123 for a bridge and start with current limiting.

## Firmware feasibility

The [pin map and first flash sequence](../../firmware/firmware.md) agree with the live STM32G031G8U3 package. Preserve PA6 for excitation, use SPI1 transmit only, and use SWD under reset. A fixture is needed because J4 is unpopulated. See the [ADC table](../../pcb/04-mcu-and-adc.kicad_sch) and [OLED sequencing](../../pcb/05-spi-oled.kicad_sch).

- With a disconnected pressure wire, R111 empty, U8 on and PA0 inadvertently at 3.6 V, the [DC model](../../pcb/tools/verify.py) gives about 0.526 V at J2.2, below the nominal 1.058 V lower trip. This one fault case assumes no other bridges. A plausible wrong sensor voltage can still pass both analog checks.
- During MCU reset R2 is the 100 kΩ pull-down on four U8 selects. Applying [TI's 2 µA per-select leakage magnitude](https://www.ti.com/lit/ds/symlink/tmux1511.pdf#page=6) in the same sourcing direction gives an illustrative 0.8 V across R2, above the 0.45 V guaranteed low limit. Leakage is specified at 0 V, so this is a screening calculation. Scope PB4 through reset and brownout. Drive PB4 low early and enable only after configuring the ADC pins. If reset isolation is marginal, evaluate a stronger pull-down using a spare 10 kΩ 0402 on the fixture.
- Use the independent [bench sequence](../../pcb/docs/bench-checks.md) with the MCU running, stopped and unpowered. Stop on any unexpected contact closure. The switch has no feedback to firmware.

## Fabrication and purchasing evidence

- Native KiCad 10.0.8 ERC, saved-zone and refilled DRC with schematic parity passed. Only graphical text changed on sheets 02–05. All 174 exported components, 466 pin assignments and 111 net names agree. The PCB file is unchanged.
- Parsed the packaged Gerbers into conductive regions on all four layers and joined them at the plated holes. All 884 straight tracks, 111 named nets and 327 drill locations matched the board and netlist. No opens, shorts or detached copper islands. The closed outline is 70 × 52 mm. The closest isolated-to-system copper gap measured 1.125 mm. This is a geometry check only.
- Compared every mixed stencil aperture shape and position to fitted paste lands. FULL above FALLBACK gives 466 + 244 = 710 openings at 76 mm pitch, 24 mm between outlines. The minimum paste web is 0.20 mm and the smallest area ratio on 0.12 mm foil is 0.741. The nearest via drill edge to paste is 0.225 mm. The minimum front mask web is 0.219 mm. Confirm [mask bridges](https://jlcpcb.com/help/article/instructions-for-ordering) in CAM. Cut the GTP only.
- Native builds match BOMs and placements. The mixed import covers 167 + 91 fitted parts across 71 codes and five cable codes. Two J1, two J2 and one J3 mating housings are needed. Buy 100 contacts in each size, leaving 84 and 93 spares. Check [wire and crimp dimensions](../../pcb/docs/wiring.md) first.
- Checked all 76 [catalog listings](../../pcb/order/quotes/lcsc-prices-2026-12-27.csv) for MPN, immediate international stock, minimums, multiples and the price tier for each purchase. Molex ordering numbers also appear without hyphens. **2,496 pieces, $76.3639** before rounding, discounts, PCB, stencil, shipping and taxes. U17 rose from $2.6302 to [$3.3199](https://www.lcsc.com/product-detail/C1848361.html). Stock is unreserved. Twenty codes have no spare pieces. The lowest stocks are [J3](https://www.lcsc.com/product-detail/C5309458.html) 10, [J1](https://www.lcsc.com/product-detail/C587559.html) 16 and [U1](https://www.lcsc.com/product-detail/C6719132.html) 26. Confirm the cart before payment.

## Reviewed files

These hashes identify the reviewed files in [pre-squash snapshot `0276140`](../README.md#recover-earlier-files) under `oil-pressure-gateway-placement/order/`. The [export script](../../pcb/tools/README.md#refresh-the-handoff) now builds ZIPs locally. New timestamps and Gerber flash order can change the hashes. Compare copper, drills and stencil geometry when checking a fresh export. The CSV link points to the Rev D commit because its file matches the recorded hash.

| File | SHA-256 |
|---|---|
| `JLCPCB-Gerbers.zip` | `52ccb78791c59b3a4333894e3b484ca4a45b19e8be88b2cf0259b8d7588fe8b4` |
| `Stencil-Mixed.zip` | `5654d98cf862fd58387609ee75f5f28f5321bd967241f32969d500c1751e12e8` |
| [Mixed-LCSC-import.csv](https://github.com/manczakw/oil-pt-gateway-dash/blob/9976976e5e5a1d0c2c3072f5ae2cfd20adce088c/oil-pressure-gateway-placement/order/Mixed-LCSC-import.csv) | `8bfbab3083670578cd4fd554edd2f25ef386e3358379dff62373541368e68674` |
