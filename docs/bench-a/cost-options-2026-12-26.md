> **Historical reference.** See the [design history](../README.md) for the original sources. Use the [current PCB guide](../../pcb/README.md) for new builds.

# SCHEM-18 component choices for two prototypes

> Historical 26 December snapshot. The 27 December kit[^source-1] uses 76 LCSC codes for one FULL and one FALLBACK. The old prices, hashes and recommendations below describe the previous BOM.

**26 December 2026 · One Full and one AnalogOnly · Discussion only**

**The first combination I would test saves 29.00 zł.** Use a less precise 2.5 V reference, retain latch-off on the digital supply and use two existing resistor packs in more places. Keep the two sensor fuses, both pressure checks, the excitation monitor, the isolated output and all three connectors. The MCU stays outside the switch decision.

The [78-line LCSC cart](lcsc-stock-2026-12-26.csv) totals **$80.75 or 335.45 zł** in parts. Its ten largest purchases total $38.89, about 48% of the cart. Even the most aggressive combination below cuts the parts cost by only 21%. At the time of this comparison the design and order kit used the original parts.

## What each combination would cost

Each row starts from the same cart. Savings cover both boards together.

| Parts to change | LCSC items | Parts USD | Parts PLN | Save PLN | Main compromise |
|---|---:|---:|---:|---:|---|
| Current order | 78 | 80.75 | 335.45 | — | Baseline bench design |
| Reuse only the 100 kΩ and 20 kΩ packs | 76 | 80.56 | 334.66 | 0.79 | No intended change to function |
| Reuse resistors and change U13 | 76 | 75.34 | 312.98 | 22.47 | Wider temperature and current-check error |
| **First test** · above plus TPS26620 at U17 | **76** | **73.77** | **306.46** | **29.00** | Less negative-output protection specified at the internal buck input |
| Reuse resistors, change U13 and fit the existing sensor fuse at U17 | 75 | 73.19 | 304.05 | 31.41 | A fault on the digital branch can keep restarting it |
| Reuse resistors, change U13 and use TPS26621 for all three fuses | 75 | 71.10 | 295.36 | 40.09 | Digital retries and reduced negative-output rating on the sensor line too |
| First test plus a combined eight-way plug | 74 | 69.83 | 290.09 | 45.36 | New PCB and harness layout, changes the six-way J2 requirement |
| TPS26621 combination plus eight-way plug, cheaper U5 and Everlight U6 | 73 | 63.71 | 264.66 | 70.79 | Also changes pressure error, isolated output and solder lands. I would skip this combination |

These are estimates from the [Poland quote](quote-2026-12-26.md) and LCSC international listings checked on 26 December. Replace each affected cart line with the new minimum pack, rounded to US cents. Unchanged lines retain the original discounts and three free samples. Conversion uses [NBP table 249/A](https://rss.nbp.pl/kursy/TabRss.aspx?n=2026%2Fa%2F26a249) at 4.1542 zł/USD. Convert each saving from USD before rounding. No shipping, PCB, stencil, tax or customs savings are assumed. Fewer order codes do not establish fewer customs lines. No revised checkout or bench measurements were made.

## The ten largest purchases

The checks use a fresh KiCad netlist from [SCHEM-18](../../pcb/OIL-LINK.kicad_sch), the saved board pads and the original mixed shopping list. Quantities include both assemblies. Stock is the number LCSC showed available for immediate dispatch at the time of the check.

| Original purchase | Cart USD | Candidate and LCSC code | Buy × unit USD | Stock | Decision |
|---|---:|---|---:|---:|---|
| U13 · 2.5 V reference for temperature, clamps and minimum current | 6.56 | [Diodes LM4040C25FTA · C460607](https://www.lcsc.com/product-detail/C460607.html) | 2 × 0.6701 | 380 | Test first. Save 21.68 zł with lower accuracy and no automotive qualification claim |
| U18 · high and low sensor voltage monitor | 4.32 | [TI TPS3700DDCR · C33002](https://www.lcsc.com/product-detail/C33002.html) | 2 × 1.5296 | 8,537 | Keep U18. Only 5.23 zł saved before new dividers and routing |
| J1/J2 · 100 crimp contacts | 4.26 | [Molex 43030-0001 · C259786](https://www.lcsc.com/product-detail/C259786.html) | 100 × 0.0152 | 1,812,500 | Reject for 0.75 mm² wire |
| U17 · digital branch fuse, Full only | 4.20 | [TI TPS26620DRCR · C1848361](https://www.lcsc.com/product-detail/C1848361.html) | 1 × 2.6302 | 1,015 | Test with latch-off retained. Save 6.52 zł |
| U3 · sensor supply fuse | 4.10 | [TI TPS26621DRCR · C1848341](https://www.lcsc.com/product-detail/C1848341.html) | 2 × 1.3541 | 2,850 | Keep the current part on the exposed harness |
| J1 · two power headers | 3.78 | [Molex 43045-0809 · C240838](https://www.lcsc.com/product-detail/C240838.html) | 2 × 1.5515 | 5,330 | Only for a combined plug replacing both J1 and J2 |
| U1 · 5 V analog regulator | 3.48 | [TI TPS7B6950QDCYRQ1 · C108469](https://www.lcsc.com/product-detail/C108469.html) | 2 × 0.6999 | 7,657 | Reject. Startup can fail within the regulator specification |
| J2 · two six-way headers | 2.86 | Same combined plug with [Molex 43025-0800 housings · C127351](https://www.lcsc.com/product-detail/C127351.html) | 5 × 0.1295 | 16,545 | Replaces both kinds of housing. Count the combined saving once |
| U5 · quad pressure and current comparator | 2.74 | [TI LM2901AVQDRG4Q1 · C2878678](https://www.lcsc.com/product-detail/C2878678.html) | 2 × 0.6613 | 71 | Save 5.90 zł. Higher input bias can move both pressure checks |
| U6 · isolated ECU switch driver | 2.59 | [Everlight EL357N(B)(TA)-G · C42381015](https://www.lcsc.com/product-detail/C42381015.html) | 10 × 0.0556 | 477,810 | Save 8.43 zł. Different land pattern and transfer ratio, loses automotive qualification |

## What changes electrically

### U13 and the two resistor packs

The [Diodes part](https://www.diodes.com/datasheet/download/LM4040.pdf#page=2) and the [fitted TI LM4050](https://www.ti.com/lit/ds/symlink/lm4050-n.pdf#page=7) use SOT-23 with cathode on pin 1. Diodes permits pin 3 tied to pin 2, as on this board. Both cover −40 to +125 °C ambient. The change gives up the automotive grade and widens initial accuracy from ±0.1% to ±0.5%. The cheaper [TI LM4040QDIM3X2.5](https://www.lcsc.com/product-detail/C2865886.html) has conflicting catalog information. [TI's electrical table](https://www.ti.com/lit/ds/symlink/lm4040-n.pdf#page=13) puts QDIM3 in the I-grade group at ±1% initial. Do not rely on the distributor's ±0.1% listing.

U13 biases the NTC through R4, takes clamp current and sets U5D's minimum-load reference. The pressure thresholds themselves use sensor excitation at J2.3. With R89 at 1 Ω, U15 gain 200 and R90/R91 dividing by two, the ideal current threshold is **2.5 V × 20/95 ÷ (1 Ω × 200 × 0.5) = 5.263 mA**. Using only the full-temperature reference limits at the 100 µA datasheet test point gives 5.232–5.295 mA for TI (±15 mV) and 5.183–5.343 mA for Diodes (±38 mV). A lower threshold can accept a weaker leakage load. A higher one can reject a valid sensor. These bounds exclude actual bias, clamp injection, resistor, amplifier and comparator errors.

Measure the 2.5 V rail, NTC calibration, disconnected and running current, and contact release on both populations across temperature. Check shunt current through D20/R71 under load and during simulated clamp faults against the 15 mA operating limit. A plausible wrong pressure voltage can still fool both channels.

| Existing precision pack | Additional positions | Total needed / bought | Line removed |
|---|---|---:|---|
| [100 kΩ 0402 · C852472](https://www.lcsc.com/product-detail/C852472.html) at R96/R103 | R2, R82, R95 where fitted | 7 / 50 | C25741 · $0.10 |
| [20 kΩ 0402 · C705625](https://www.lcsc.com/product-detail/C705625.html) at R93 | R101, R102 | 4 / 5 | C25765 · $0.09 |

Use the tighter 0.1% parts for the 1% positions. Keep the larger R18 and R73. Buying enough precision 0402 10 kΩ parts for all the ordinary positions would increase the order cost.

### U3 and U17 can use the same part in separate locations

Full has U3 and U17. AnalogOnly has U3. Both footprints use the same DRC ten-pin package and exposed pad. Keep each location's own current limit, ramp and voltage settings. All options below retain adjustable overvoltage cutoff. [TI's comparison](https://www.ti.com/lit/ds/symlink/tps2662.pdf#page=4) distinguishes the overload and thermal response from the negative-output specification.

| U3 × 2 | U17 × 1 | Fuses USD | Save PLN | Effect |
|---|---|---:|---:|---|
| TPS26625 | TPS26624 | 8.30 | — | Current sensor auto-retry and digital latch-off |
| TPS26625 | TPS26620 | 6.73 | 6.52 | Keeps both responses. U17 loses the separate negative-output rating on internal BUCK_IN |
| [TPS26625 · C2862873](https://www.lcsc.com/product-detail/C2862873.html) | TPS26625 | 6.15 | 8.93 | Three at $2.0496, 7,490 available. A digital overload can cycle the buck, heat it and disturb the common supply |
| TPS26621 | TPS26620 | 5.34 | 12.30 | Keeps both responses. Neither device has the extra negative-output rating |
| TPS26621 | TPS26621 | 4.06 | 17.61 | Three at $1.3541. Adds digital retries to the previous row |

**Existing wiring matters.** Both devices have RTN, GND and pad 11 grounded. [TI §9.3.8](https://www.ti.com/lit/ds/symlink/tps2662.pdf#page=24) warns that this disables internal reverse-polarity protection. D2 handles reverse battery at J1. The [−0.3 V OUT-to-RTN limit](https://www.ti.com/lit/ds/symlink/tps2662.pdf#page=5) still applies. Never credit the current design with surviving a reversed sensor wire. Reverse-current blocking is a separate function. Check negative ringing, power-down and backfeed on a protected fixture. With a simulated digital fault, watch the analog rail, RAW_OK and isolated contact during both valid and low pressure.

### Why I would keep the other parts

- **U1 and U18.** The [cheaper 5 V regulator](https://www.ti.com/lit/ds/symlink/tps7b69-q1.pdf#page=5) allows −3%, or 4.85 V. That is already 33 mV below the [estimated 4.883 V restart corner](../../pcb/README.md#electrical-limits-at-startup) before the shunt, fuse and ripple. The [existing regulator](https://www.ti.com/lit/ds/symlink/tps7b83-q1.pdf#page=4) leaves about 67 mV. The [TPS3700](https://www.ti.com/lit/ds/symlink/tps3700.pdf#page=4) needs two divided inputs. U18 currently has one sense input and SET strapped high. Removing the window check would allow invalid excitation to go undetected. The existing monitor still cannot see cable drop or tolerate sustained battery contact at J2.3.
- **U5.** The [TI comparator tables](https://www.ti.com/lit/ds/symlink/lm2901b-q1.pdf#page=7) give the AV version a tighter full-range offset limit (4 vs 5.5 mV) but ten times the input bias limit (500 vs 50 nA). Two inputs share R32/R33. Two 500 nA currents through 15 kΩ would lift A by 15 mV, equivalent to about 0.075 bar at 5 V. This illustrates the contribution from bias alone. Recalculate both channels, the minimum-current gate and the fault-line low voltage before changing it.
- **U6.** [Everlight](https://www.everlighteurope.com/custom/files/datasheets/DPC-0000014.pdf#page=7) keeps optical isolation and the same pin order, but specifies 1.50 × 0.60 mm pads over 7.85 mm versus the board's 1.15 × 0.90 mm over 7.40 mm. Its current transfer ratio is 130–260% versus [Vishay](https://www.vishay.com/docs/84433/voma617a.pdf#page=3) at 100–200% with 5 mA LED drive and 5 V collector voltage. Retest contact voltage, release delay and off leakage with the receiver load and temperature before changing U6. Do not bridge the isolation gap.
- **J1/J2.** A single [eight-way SMT header](https://www.molex.com/en-us/products/part-detail/430450809) with [locking housing](https://www.molex.com/en-us/products/part-detail/430250800) takes the same eight wires. Both header and housing purchases fall from $7.69 to $3.75 together, saving 16.37 zł. This would give up separate unplugging, put battery and sensor pins in one shell, and require a new pinout, PCB layout and isolation review. It is outside the current six-way J2 design. Using two identical six-way plugs instead creates a power-to-sensor swap risk.
- **Contacts.** Keep [43030-0038](https://www.molex.com/en-us/products/part-detail/430300038) for 0.75 mm² wire. Measure jacket diameter against the 1.85 mm maximum. The [cheap contact](https://www.molex.com/en-us/products/part-detail/430300001) takes 20–24 AWG. Never trim strands to fit. If another [Farnell Poland](https://pl.farnell.com/molex/43030-0038/contact-socket-18awg-crimp/dp/2894268) order already covers freight, price 24 of the correct contacts there for 16 installed and eight spares. To beat LCSC's 17.70 zł pack, all 24 plus incremental freight must cost less on the same tax basis.

Run the [bench checks](../../pcb/docs/bench-checks.md) on any approved combination before vehicle consideration. The previous [thermal study](../schem-17/thermal/README.md) concerns SCHEM-17. This cost comparison establishes no new thermal or vehicle safety result.

[^source-1]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/bench-a/SCHEM-18-Bench-A.zip`
