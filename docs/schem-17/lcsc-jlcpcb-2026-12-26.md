> **Historical reference.** See the [design history](../README.md) for the original sources. Use the [current PCB guide](../../pcb/README.md) for new builds.

# One component supplier for two bench boards

**26 December 2026 · Placement A, SCHEM-17 · Micro-Fit J1/J2 · Seven-pin J3 · Routed prototype**

**Choose one list for the pair. Import it once.** LCSC international USD snapshot, including order minimums and gateway-side cable ends. Excludes shipping, tax, bare PCB, stencil, labor, wire, sensor and OLED module. All listed stocks covered the quantities when checked. No reservation or purchase. Check J3 (10), J1 (16), U13 (17) and U1 (26) again before buying.

| Assembly | PCB packs | Cable hardware | Total | Files for two boards |
|---|---:|---:|---:|---|
| AnalogOnly | $62.0438 | $5.3040 | **$67.35** | BOM[^source-1] · Priced[^source-2] · Import[^source-3] |
| One of each | $82.5177 | $7.1715 | **$89.69** | Assembly matrix[^source-4] · Priced[^source-5] · Import[^source-6] |
| Full | $98.1071 | $7.1715 | **$105.28** | BOM[^source-7] · Priced[^source-8] · Import[^source-9] |

For a single board see default BOM[^source-10], default quote BOM[^source-11] or AnalogOnly BOM[^source-12]. Use assembly-variants.csv[^source-4] to locate every omitted component.

## Parts selected

**One of each saves $15.59** while testing both versions. Start with the MCU-free build and use the Full one to compare noise, loads and temperature. Two AnalogOnly boards save $37.93 against two Full ones. The comparison uses unrounded USD totals.

Against the prior routed list at `7cb152f`, the Full order falls $2.05 and AnalogOnly rises $0.92. Two lower-cost bucks save $2.97. Two automotive references add $1.08. The remaining difference comes from changed resistor packs and tier prices. Keep the $8.40 digital eFuse pair on Full to protect that branch. Neither build needs a larger PCB or a second component distributor.

The prior [1 Ω shunt](https://www.lcsc.com/product-detail/C22936.html) and the [1 MHz automotive buck option](https://www.lcsc.com/product-detail/C20345528.html) showed no immediate stock in the checked listings. The new buck trades automotive qualification and fixed-frequency operation for a lower price and light-load PFM. Verify [ripple, startup and thermal behavior](split-supply.md#digital-protection-and-switching) before vehicle decisions.

| Component | Buy for two | Why |
|---|---:|---|
| U1 · 5 V analog regulator | 2 × [$1.7383](https://www.lcsc.com/product-detail/C6719132.html) | Automotive SOT-223, 1% DC over specified conditions. |
| U13 · 2.5 V reference | 2 × [$3.2792](https://www.lcsc.com/product-detail/C2157745.html) | Automotive extended grade to 125 °C. Cheaper than the $4.7321 [catalog extended part](https://www.lcsc.com/product-detail/C2156518.html). |
| U17 · digital eFuse | 2 × [$4.2023](https://www.lcsc.com/product-detail/C1879891.html) | Full only. Input protection with overload latch. |
| U16 · digital buck | 2 × [$2.2658](https://www.lcsc.com/product-detail/C1850367.html) | Full only. 1 MHz automatic PFM/PWM, non-automotive bench part. 888 listed. |
| L1 · 10 µH inductor | 2 × [$0.5897](https://www.lcsc.com/product-detail/C189929.html) | Full only. Verify bias, temperature and saturation. |
| J1 · power header | 2 × [$1.8911](https://www.lcsc.com/product-detail/C587559.html) | Two-way Micro-Fit 3.0 with SMT retention, for the larger harness wire. |
| J2 · sensor and switch header | 2 × [$1.4295](https://www.lcsc.com/product-detail/C587578.html) | Six-way Micro-Fit 3.0. Use the [new pinout](watchdog-and-wiring.md#wiring). |
| U15 · current monitor | 5 × [$0.1959](https://www.lcsc.com/product-detail/C188337.html) | INA180A4, 200 V/V gain. Three spare amplifiers after fitting both boards. |
| R89 · current shunt | 20 × [$0.0352](https://www.lcsc.com/product-detail/C861215.html) | 1 Ω ±0.1%, 25 ppm/K, Kelvin pickup unchanged. 10,540 listed. |
| R85 · sensor protection | 100 × [$0.0024](https://www.lcsc.com/product-detail/C273794.html) | 261 kΩ for 25.4 mA nominal, with R34 drawn from the existing 0 Ω pack. 32,800 listed. |
| R71, R80, R81 · bias and protection | [820 Ω](https://www.lcsc.com/product-detail/C25135.html), [1 kΩ](https://www.lcsc.com/product-detail/C728580.html), [4.7 kΩ](https://www.lcsc.com/product-detail/C852397.html) | R81 shares R74's pack. See [threshold analysis](watchdog-margins.md). |
| J3 · OLED connector | 2 × [$1.4038](https://www.lcsc.com/product-detail/C5309458.html) | The [eight-pin header](https://www.lcsc.com/product-detail/C585387.html) was unavailable on the international storefront. Other sellers there started at 1,200 pieces. LCSC showed **10** seven-pin Molex 505567-0771 headers. Recheck these first. |
| R41 · 3.3 V indicator resistor | 100 × [$0.002](https://www.lcsc.com/product-detail/C26980.html) | [Yageo original](https://www.lcsc.com/product-detail/C137977.html) out of stock. UNI-ROYAL 0402WGF4532TCE matches 45.3 kΩ, ±1%, 0402, 62.5 mW and 50 V. It feeds D15. |
| U14 · sensor supply supervisor | 2 × [$3.4915](https://www.lcsc.com/product-detail/C2066907.html) | [TI](https://www.ti.com/product/TPS3890/part-details/TPS389001DSET) identifies the DSET and [DSER](https://www.lcsc.com/product-detail/C1509297.html) order codes as the same chip in different reel sizes. Both are catalog grade. No electrical change. |

## Connector fit

For J3 the KiCad netlist assigns pins 1–7 to GND, DISPLAY_3V3, SPI_CS, SPI_SCK, SPI_MOSI, SPI_DC and SPI_RESET. Pin 8 was unused and has been removed. The seven-way library footprint[^source-13] retains 0.80 × 1.20 mm lands on 1.25 mm pitch. At the locked J3 origin (112.675, 76 mm) and −90°, each used pad shifts 0.625 mm toward the top edge. The retention pad centers move inward by 0.625 mm per side. The [Molex drawing, sheets 1–3 and 5](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/505/505567/5055670871_sd.pdf) shows the seven-way body width of 12 mm and 7.5 mm contact span.

The symbol, pads, retention lands, two connector keepouts and legend now match the seven-pin design. The earlier display change removed only J3.8 from the netlist. The unchanged D10–D12 array sits 6.12–6.59 mm from the corresponding J3 signal and supply contacts measured between pad centers. Recheck routing access, ESD returns, cable orientation, mating clearance and the stencil before release. Check the 0.8 mm board against the drawing's 1.6 mm reference. See the [placement checks](README.md#placement-checks).

## Gateway cable ends included in the LCSC order

The [Micro-Fit drawing](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/430/43045/430450209_sd.pdf) covers J1/J2. The [Micro-Lock Plus drawing, sheet 3](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/505/505565/5055650701_sd.pdf#page=3) covers J3. Each full board needs one of each housing. AnalogOnly omits J3, its housing and the Micro-Lock Plus terminal pack. Keep the two terminal packs separate.

| Cable end | Molex part | LCSC | Needed | Buy | Spare | Pack USD |
|---|---|---|---:|---:|---:|---:|
| J1 power, 2 pins | 43025-0200 | [C293523](https://www.lcsc.com/product-detail/C293523.html) | 2 | 5 | 3 | 0.4760 |
| J2 sensor and ECU, 6 pins | 43025-0600 | [C293525](https://www.lcsc.com/product-detail/C293525.html) | 2 | 5 | 3 | 0.5680 |
| J3 OLED, 7 pins | 505565-0701 | [C841213](https://www.lcsc.com/product-detail/C841213.html) | 2 | 5 | 3 | 0.6075 |
| J1 and J2 Micro-Fit contacts | 43030-0038 | [C259772](https://www.lcsc.com/product-detail/C259772.html) | 16 | 100 | 84 | 4.2600 |
| J3 Micro-Lock Plus contacts | 505431-1000 | [C385112](https://www.lcsc.com/product-detail/C385112.html) | 14 | 100 | 86 | 1.2600 |

Check the 0.75 mm² FLRY-B insulation against the [Micro-Fit terminal maximum of 1.85 mm](https://www.molex.com/en-us/products/part-detail/430300038). [J3 contacts](https://www.molex.com/en-us/products/part-detail/5054311000) require 26, 28 or 30 AWG and 0.78–1.02 mm insulation diameter. Check [cavity numbering, fit and strain relief](watchdog-and-wiring.md) before wiring.

One of each needs only one J3 mate and seven J3 terminals, leaving four housings and 93 contacts. It uses the same packs as two Full boards.

The last five priced rows in the full and mixed lists and three in AnalogOnly have blank PCB footprints. After a KiCad BOM refresh, retain these rows separately and rebuild the import from the full list. Both board BOMs and the assembly quote exclude harness hardware.

## Five JLCPCB boards and one stencil

The [JLCPCB calculator](https://cart.jlcpcb.com/quote) returned these USD prices using dimensions only. Five boards leave three bare spares after building two. The small stencil itself was **$3.10** in the calculator, slightly above the [advertised $3](https://jlcpcb.com/resources/small-stencil).

| Finish | Five PCBs | With stencil | With stencil and economy shipping to Poland |
|---|---:|---:|---:|
| OSP | $8.00 | **$11.10** | **$19.64** |
| Lead-free HASL | $13.10 | $16.20 | $24.74 |
| ENIG | $25.00 | $28.10 | $36.64 |

For prompt reflow assembly, [OSP](https://jlcpcb.com/help/article/pcb-surface-finish-why-osp) gives a flat surface at the lowest quoted cost. Keep spares sealed and check storage limits. The quote uses one 70 × 52 mm design, four layers, 0.8 mm FR-4 Tg 135, green mask, white legend, 1 oz outer and 0.5 oz inner copper, 0.30 mm minimum hole and plugged vias. This assumes vias clear of solder lands. [Review the via finish](../reviews/thermal-via-review-2026-12-26.md) against the routed board. The frameless 100 × 100 mm stencil is top only, standard apertures, vendor-selected thickness, no nano-coating. Confirm apertures and thickness before cutting.

Poland economy shipping for the boards and stencil was $8.54 for 0.39 kg, 10–12 business days. EuroPacket was $13.24 for 6–8 days. Adding the earlier **$19.64** OSP, stencil and PCB freight estimate to these LCSC lists gives **$86.99 AnalogOnly, $109.33 mixed or $124.92 Full**. This is a budget estimate from the dimensions-only quote. Add LCSC freight, VAT and any import charges. [LCSC can combine the orders](https://www.lcsc.com/help-center/ordering-quotation/combine-lcsc-jlcpcb-orders) if the currency and customer ID match and JLCPCB ships to the specified Hong Kong depot. Arrange this before checkout and dispatch. Combined freight is recalculated and replaces the separate shipping assumptions.

## Historical eight-pin comparison

The eight-pin 505567-0871 header requires the earlier footprint. The other 58 LCSC lines cost **$62.10**. No Polish store checked could be confirmed for all 59 lines. See the [earlier two-vendor basket](two-prototypes-2026-12-26.md) for the eight-pin version.

| Store | Small-order delivery to Poland | Eight-pin connector availability |
|---|---|---|
| [TME](https://www.tme.eu/pl/how-to-buy/7428/Sposob-i-koszty-transportu/) | Pocztex 12.18 zł gross | [Listed minimum 1,200](https://www.findchips.com/detail/505567-0871/Molex). |
| [Maritex](https://www.maritex.eu/en/search?phrase=505567-0871) | [30 zł net under 30 zł net](https://www.maritex.eu/koszty-dostawy) | The live search returned no exact eight-pin offer. |
| [Farnell Poland](https://pl.farnell.com/help/delivery-information) | 29.99 zł below 200 zł | [3911568 on cut tape](https://pl.farnell.com/en-PL/c/connectors/pin-headers?product-range=micro-lock-plus-505567-series). Current Polish price and stock unconfirmed. |
| [Maus Electronics](https://www.mausel.eu/index.phtml?a=warunki-dostaw) | 40 zł net, waived above €50 net | [Business orders](https://www.mausel.eu/files/OWS_w9yrzn7935.pdf) at Mouser pricing. [Indexed Mouser offer](https://www.mouser.pl/en/c/connectors/?mounting+angle=Right+Angle&mounting+style=SMD%2FSMT&number+of+positions=8+Position&number+of+rows=1+Row) would give about 50.64 zł net delivered for two. Confirm with reseller. |
| [DigiKey Poland](https://www.digikey.pl/en/help-support/delivery-information/delivery-time-and-cost) | 80 zł below 300 zł in PLN | [36,460 listed](https://www.digikey.pl/en/products/detail/molex/5055670871/7908441), two for 13.90 zł including VAT before freight. |

## Quantity and price checks

KiCad 10.0.8 with DNP excluded returned 176 Full or 96 AnalogOnly top-side positions. The [build check](verify-builds.py) compares the native exports with the schematic and the lists. The mixed list sums one of each by code before rounding, retaining the spare C8 allowance and cable packs. Do not combine the two identical-build imports.

The public LCSC catalog snapshots use each product's manufacturer, part number, export status, immediate stock, minimum, multiple and USD tier at the buy quantity. The priced CSVs preserve the listing links and checked inputs. Small pack allowances on retained items can exceed the rounded minimum. Weights exclude transport packaging. Recheck availability and prices at checkout.

| Two boards | Fitted | PCB pieces bought | PCB codes | Cable pieces bought | Total order codes | Estimated catalog weight |
|---|---:|---:|---:|---:|---:|---:|
| Full | 352 | 2,672 | 78 | 215 | 83 | 96.12 g |
| One of each | 272 | 2,655 | 78 | 215 | 83 | 92.82 g |
| AnalogOnly | 192 | 1,928 | 56 | 110 | 59 | 71.15 g |

[LCSC freight](https://www.lcsc.com/help-center/shipping-delivering/shipping-cost-calculation) depends on packed weight and method. Supply the remote connectors, fuse, tools, enclosure and consumables separately. The fabrication estimate above predates the new power packages and stencil requirements.

[^source-1]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/analog-only/bom-2.csv`
[^source-2]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/analog-only/lcsc-2-2026-12-26.csv`
[^source-3]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/analog-only/lcsc-import-2-2026-12-26.csv`
[^source-4]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/assembly-variants.csv`
[^source-5]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/mixed/lcsc-2-2026-12-26.csv`
[^source-6]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/mixed/lcsc-import-2-2026-12-26.csv`
[^source-7]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/bom-2.csv`
[^source-8]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/lcsc-2-2026-12-26.csv`
[^source-9]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/lcsc-import-2-2026-12-26.csv`
[^source-10]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/bom.csv`
[^source-11]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/prototype-quote-bom.csv`
[^source-12]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/analog-only/bom.csv`
[^source-13]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/libraries/GatewaySchematic.pretty/Molex_Micro-Lock-Plus_505567-0771_1x07_P1.25mm_Horizontal.kicad_mod`
