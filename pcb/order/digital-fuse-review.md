# Rev H digital input fuse options · 28 December 2026

**Historical Rev H snapshot.** See the [Rev J release](rev-j.md) for the current design. Shared lists, guides and maps now describe Rev J.

**Study only.** Keep U17 on Rev H. For a cost reduction trial, test the 375 mA Bel fuse first. It offers more startup pulse margin than the compact options, but it can take up to 5 seconds to open at 750 mA. The 5 V watchdog can lose power during that interval. A digital fuse change leaves U3 and FALLBACK alone. A [D1 change](#input-surge-suppression) affects both builds.

## Two FULL boards and five bare PCBs

DigiKey Poland product pages showed the following cut-tape stock and prices. Each estimate buys two fuses. The [saved order](rev-h.md) includes one spare buck and totals 527.57 zł before any coupon. The estimates below retain the original PCB quote of 79.26 zł, 23% VAT on parts and [free parts shipping above 300 zł](https://www.digikey.pl/pl/help-support/delivery-information/delivery-time-and-cost). No cart changes or new checkout.

| DigiKey listing | Current | DC rating | In stock | Net each | Pair saving incl. VAT | New total |
|---|---:|---:|---:|---:|---:|---:|
| [Bel 0679L0375-05](https://www.digikey.pl/en/products/detail/bel-fuse-inc/0679L0375-05/5844026) | 375 mA | 125 V | 8,634 | 2.08 zł | 34.76 zł | 492.81 zł |
| [Bel 0679L0250-05](https://www.digikey.pl/en/products/detail/bel-fuse-inc/0679L0250-05/5844025) | 250 mA | 125 V | 120,667 | 2.20 zł | 34.46 zł | 493.11 zł |
| [Bel 0679L0500-05](https://www.digikey.pl/en/products/detail/bel-fuse-inc/0679L0500-05/5844027) | 500 mA | 125 V | 14,598 | 2.08 zł | 34.76 zł | 492.81 zł |
| [Eaton CC06FA500MA-TR](https://www.digikey.pl/en/products/detail/eaton-electronics-division/CC06FA500MA-TR/11630842) | 500 mA | 63 V | 7,793 | 1.40 zł | 36.43 zł | 491.14 zł |
| [Bel C1F 500](https://www.digikey.pl/en/products/detail/bel-fuse-inc/C1F-500/4968258) | 500 mA | 63 V | 16,119 | 1.92 zł | 35.15 zł | 492.42 zł |
| [Bourns SF-0402FP050F-2](https://www.digikey.pl/pl/products/detail/bourns-inc/SF-0402FP050F-2/8566991) | 500 mA | 35 V | 26,487 | 3.12 zł | 32.20 zł | 495.37 zł |

From the [two-board shopping list](FULL-x2-shopping.csv), subtract 28.74 zł for U17, 0.88 zł for R98, 1.04 zł for R99, 0.80 zł for R100 and 0.96 zł for two R101s. Keep four 20 kΩ parts for R93 and R102. Removing C50 leaves the shared capacitor pack unchanged. Keep C49 and R134. For the 375 mA option, (364.48 − 32.42 + 4.16) × 1.23 = 413.55 zł delivered for parts. Buying three fuses including one spare brings the combined total to 495.37 zł.

## Resettable alternatives

The [Eaton PTSA120648V016](https://www.digikey.pl/en/products/detail/eaton-electronics-division/PTSA120648V016/15193473) costs 2.00 zł net each with 2,679 in stock. Its [AEC-Q200 data sheet](https://www.eaton.com/content/dam/eaton/products/electronic-components/resources/data-sheet/eaton-ptsa1206-automotive-surface-mount-resettable-fuse-data-sheet-elx1049-en.pdf#page=2) specifies 48 V and 10 A maximum fault current. Hold current drops from 160 mA at room temperature to 60 mA at 85 °C. Its 450 mA trip rating and 400 ms maximum at 1 A apply at room temperature. A 14.4 V source with less than 1.44 Ω total fault path resistance could exceed 10 A. Verify this against the real feed, D2 and the PTC’s cold resistance before considering it.

The [Littelfuse 1812L020/60DR](https://www.digikey.pl/en/products/detail/littelfuse-inc/1812L020-60DR/3305610) costs 2.96 zł net each with 20,534 in stock. [It supports 60 V and 40 A](https://www.littelfuse.com/assetdocs/resettable-ptcs-1812l-datasheet?assetguid=ca5c80cb-504e-4a8a-8e74-0107520a1717#page=2), holds 100 mA at 85 °C and can take up to 2 s to trip at 1 A. Both devices have an 85 °C operating ceiling. The [estimated load](../docs/buck-layout.md) draws about 22 mA at 12 V or 41 mA at 6.6 V assuming 80% efficiency. Check hot starts and input drop after tripping.

Both PTCs [reduce current by heating up](https://www.littelfuse.com/assetdocs/littelfuse-fundamentals-of-resettable-functionality-in-pptc-devices-technical-paper?assetguid=7b82f0c7-cde5-4d89-9219-45b30d0fc2a5#page=2). Some current continues to flow during a short. Clearing the fault, removing power and allowing cooling restores conduction. A persistent fault can return on the next start. The Eaton saves 0.19 zł over two Bel fuses. Prefer the Bel for a cost trial where a lasting disconnect matters, or retain U17 for controlled current limiting and input overvoltage cutoff.

## Input surge suppression

D1 connects J1.1 to ground ahead of the D2 reverse battery diode. Preserve a bidirectional 24 V working standoff. The existing [Yageo 5.0SMDJ24CA-AT/13](https://www.mouser.com/datasheet/2/447/5_0SMDJ_AT_1-2141083.pdf#page=3) has a 38.9 V maximum clamp at 129 A. [U16](https://www.ti.com/lit/ds/symlink/tps560430.pdf#page=4) permits 36 V in operation and 38 V absolute maximum. The figures below describe each manufacturer's 10/1000 µs test at 25 °C. Neither clamping figure bounds the initial peak at the buck.

- [Taiwan Semiconductor LSMC24CAH](https://www.digikey.pl/en/products/detail/taiwan-semiconductor-corporation/LSMC24CAH/28008242) is the budget candidate. DigiKey showed 3,103 available. The two-piece cut-tape calculation was 14.50 zł net, versus 12.66 zł for the Yageo pair. It takes precedence over a conflicting 7.04 zł single-unit VAT summary. [The data sheet](https://services.taiwansemi.com/storage/resources/datasheet/LSMC24CAH_C2512.pdf) gives 29.5–32.5 V breakdown at 1 mA, then a typical 24 V clamp at 170 A. [AN-1013 §4.1.2](https://services.taiwansemi.com/storage/resources/application-note-17/AN-1013_SUPER%20CLAMP%20TVS%20feature%20and%20comparison%20with%20conventional%20TVS_B2512.pdf#page=16) shows about 25 V under a suppressed 35 V, 4 Ω, 200 ms load dump. Its unsuppressed example uses a larger part. The Audi suppression and harness remain unknown.
- [Vishay XMC7K24CAHM3/H](https://www.digikey.pl/en/products/detail/vishay-general-semiconductor-diodes-division/XMC7K24CAHM3-H/13586952) was 24.50 zł net for two with 1,148 available. [Vishay specifies](https://www.vishay.com/docs/87023/xmc7k24ca.pdf) 26.7–29.5 V breakdown and a maximum 24 V clamp at 180 A. [Its separate 8/20 µs example](https://www.vishay.com/docs/98386/xclampr_tvs_applicationnote.pdf#page=2) illustrates the higher trigger peak.

Both are automotive AEC-Q101 SMC devices. D1 has 2.50 × 3.40 mm lands on 6.60 mm centers. Taiwan Semiconductor suggests 2.00 × 3.60 mm lands on 6.80 mm centers. Review solder coverage and compare the actual hot and cold input waveforms on a protected bench fixture. Check D1 recovery, D2 output, U16 VIN, both supplies, the upstream fuse and simulated receiver. A lower surge clamp can draw more current through the shared fuse. Neither diode provides U17’s sustained overvoltage disconnect.

| Digital protection | D1 | Estimated delivered total | Saving versus saved order |
|---|---|---:|---:|
| U17 | Yageo | 527.57 zł | — |
| U17 | Taiwan Semiconductor | 529.83 zł | −2.26 zł |
| Eaton PTC | Yageo | 492.61 zł | 34.96 zł |
| Eaton PTC | Taiwan Semiconductor | 494.88 zł | 32.69 zł |
| Littelfuse PTC | Taiwan Semiconductor | 497.24 zł | 30.33 zł |
| Bel 375 mA | Taiwan Semiconductor | 495.07 zł | 32.50 zł |
| Bel 375 mA | Vishay | 507.37 zł | 20.20 zł |

## What the fuse could protect

A fuse ahead of R134 could clear a sustained short at C40–C42 or U16 VIN. It gives up [U17’s 19.2 V cutoff, controlled input ramp and 332 mA overload limit with latch-off](../docs/buck-layout.md). A 375 mA marking describes rated current. It does not specify the trip point. Neither device independently monitors 3.3 V. U16 can limit a downstream short without drawing enough input current to blow a fuse.

- [Bel 0679L](https://www.belfuse.com/media/datasheets/products/circuit-protection/ds-cp-0679l-series.pdf) lists 300 A interruption at 125 V DC, up to 5 s opening time at twice rated current and melting I²t below 10 ms of 0.01, 0.04 and 0.08 A²s for 250, 375 and 500 mA respectively. The 375 mA option trades some pulse tolerance for a lower guaranteed opening current than the 500 mA version. Bel describes its AEC-Q compliance as largely based on an internal test plan.
- The [AEC-Q200 Eaton 0603](https://www.eaton.com/content/dam/eaton/products/electronic-components/resources/data-sheet/eaton-cc06fa-automotive-fast-acting-chip-surface-mount-fuse-data-sheet.pdf) allows up to 60 s at 1 A. Its typical pre-arcing I²t is 0.0019 A²s. The [Bel C1F 1206](https://www.belfuse.com/media/datasheets/products/circuit-protection/ds-cp-c1f-series.pdf) allows up to 5 s at 1 A with nominal melting I²t of 0.0015 A²s. Both list 50 A interruption at 63 V DC.
- The [Bourns 0402](https://www.bourns.com/docs/Product-Datasheets/SF-0402FPxxxF.pdf) lists 35 A interruption at 35 V DC and typical melting I²t of 0.006 A²s. R135 spans the correct nets, but its 0.59 × 0.64 mm lands with a 0.37 mm gap differ from the recommended 0.60 × 0.70 mm lands with a 0.40 mm gap. The voltage and fault-current margins also need verification.

## Fit and tests before a change

The [power sheet](../01-input-and-regulators.kicad_sch) and [PCB](../OIL-LINK.kicad_pcb) would need a new fuse footprint and local routing. A vertical 3.25 × 7.15 mm trial envelope centered at (77.75, 55.25) mm with 0.25 mm clearance intersects only U17, R98–R101, C50 and R132 footprint bounds. The Bel body is nominally 6.10 × 2.54 mm. Check the final lands against the manufacturer drawing, relocate conflicting vias and review D2, R134 and copper pulse limits. This placement estimate excludes routing and enclosure clearance.

At 65.17 mA on 3.3 V and assumed 80% efficiency, input current averages about 22 mA at 12 V. Startup charges 9.5 µF nominal directly. For a 14.4 V step, the capacitor-only estimate C × V² / (2 × R) with 0.10 Ω assumed external series resistance plus typical cold fuse resistance gives 0.00235 A²s for Bel 375 mA and 0.00088 A²s for Eaton. These are about 6% and 46% of their respective published melting figures. Test methods differ. These estimates omit harness inductance, capacitor bias, converter startup, contact bounce and fuse aging.

Measure repeated cold and hot starts on a protected fixture. Determine the available fault current and compare the selected harness fuse curve, branch fuse clearing time, and D2 and link withstand. Monitor VBAT_PROT, the sensor 5 V rail, RAW_OK and the isolated receiver simulator through a controlled overload. Stop if the supply collapses, the upstream fuse clears, the pressure decision changes incorrectly or any component exceeds its limits. Vehicle fault containment remains unverified.
