# SCHEM-18 · Bench Rev H · 28 December 2026

**Historical Rev H snapshot.** See the [Rev J release](rev-j.md) for the current design. Shared lists, guides and maps now describe Rev J.

**Two direct-wired FULL kits plus one spare U16 are in the DigiKey cart.** Five bare PCBs and the components total about **527.57 zł** delivered, or **506.85 zł** if the $5 PCB voucher applies. Both exceed the earlier 400 zł target. No purchase authorized or submitted. Check the [order guide](README.md) and [LED alternatives](#indicator-purchasing-decision) before buying.

## Order and evidence

| Item | PLN |
|---|---:|
| [DigiKey parts](FULL-x2-shopping.csv), 65 lines and 395 pieces | 364.48 |
| UPS Worldwide Saver [DDP to Poland](https://www.digikey.pl/pl/help-support/delivery-information/delivery-time-and-cost) | 0.00 |
| [Polish VAT](https://podatki.gov.pl/en/value-added-tax/general-vat-rules-and-rates) at 23% | 83.83 |
| **DigiKey signed-in cart in PLN** | **448.31** |
| JLCPCB checkout, five bare PCBs delivered, $19.13 at [4.1433 PLN/USD](https://nbp.pl/statystyka-i-sprawozdawczosc/kursy/tabela-a/) | 79.26 |
| **Estimated total before coupon** | **527.57** |

The [saved DigiKey cart](https://www.digikey.pl/MyDigiKey/Orders) is named **SCHEM-18 Rev H 2 FULL spare U16**. After reload, all 65 part numbers and quantities matched the [two-board import](FULL-x2-DigiKey-import.csv) and showed immediate availability. Resume that cart to avoid doubling quantities. The cart covers 342 placements and 53 spares. Fit one fixed 3.3 V buck per board and keep the third loose. Adding it costs 9.80 zł including VAT. The pair already qualifies for free shipping. Check the saved delivery address before payment.

The [JLCPCB cart](https://cart.jlcpcb.com/shopcart/cart/) retained one line for five bare boards after reload. The preview reads **SCHEM-18 BENCH REV H**. All nine Gerber layers and the plated drill data in the upload matched a fresh KiCad export after excluding generation metadata. The [fabrication settings](README.md#jlcpcb-settings) match the order guide. Production file confirmation is enabled. JLCPCB assigns the stack automatically. Check L2 ground, L3 supplies, mask bridges and drilling in the factory files before release.

EuroPacket DDP included $9.05 fabrication, $6.50 freight and $3.58 tax. The [four-layer voucher](https://jlcpcb.com/coupon-center) is listed as unused through 26 January 2027. The PCB subtotal exceeds $5 excluding freight. Regional eligibility is unconfirmed. “Use Now” opened a blank quote and the existing checkout still showed $19.13 at “Submit Order”. [Eligible coupons appear at payment](https://jlcpcb.com/help/article/how-do-i-use-a-coupon-for-my-order). With unchanged freight and tax the discounted amount would be $14.13, about 58.54 zł.

The estimate assumes Bosch sensors, OLED modules, fixture, fuses, wire, strain relief, consumables, labor and reflow tools are available. No connector hardware, assembly service or stencil is priced.

## Two-board comparison

| Parts for | Fitted / bought | Net PLN | VAT PLN | DigiKey delivered | With PCBs | With PCBs if coupon applies |
|---|---:|---:|---:|---:|---:|---:|
| **Two FULL + spare U16** | **342 / 395** | **364.48** | **83.83** | **448.31 zł** | **527.57 zł** | **506.85 zł** |
| Two FULL without spare U16 | 342 / 394 | 356.51 | 82.00 | 438.51 zł | 517.77 zł | 497.05 zł |
| FULL + FALLBACK with spare U16 | 267 / 292 | 300.20 | 69.05 | 369.25 zł | 448.51 zł | 427.79 zł |
| One FULL including 80 zł shipping | 171 / 203 | 186.25 | 61.24 | 327.49 zł | 406.75 zł | 386.03 zł |

The mixed cart alone needed the extra U16 to cross the [300 zł freight threshold](https://www.digikey.pl/en/help-support/delivery-information/delivery-time-and-cost). It reduced the delivered component price from 457.84 zł to 369.25 zł. The [two FULL import](FULL-x2-DigiKey-import.csv) includes the selected spare and price breaks. The [mixed import](Mixed-DigiKey-import.csv) contains fitted demand only.

## EU sourcing check · 28 December 2026

For a private buyer in Poland, the complete DigiKey cart still has the lowest verified delivered price found. [DigiKey](https://www.digikey.pl/pl/help-support/delivery-information/digikey-location) ships from Minnesota. Of the 327.49 zł total, 229.09 zł covers components with VAT and 98.40 zł covers shipping with VAT. A partial local order leaves that shipping charge in place.

| Supplier | Evidence for one direct-wired FULL |
|---|---|
| [TME](https://www.tme.eu/pl/about-us/tme-logistic-center/) | Ships from Poland with [Pocztex at 12.18 zł gross](https://www.tme.eu/pl/how-to-buy/7428/Sposob-i-koszty-transportu/). The Polish catalogue showed zero stock for the [sensor fuse](https://www.tme.eu/pl/details/tps26625drcr/power-switches-uklady-scalone/texas-instruments/), [MCU reel](https://www.tme.eu/pl/details/stm32g031g8u3tr/mikrokontrolery-st/stmicroelectronics/) and both [reel](https://www.tme.eu/pl/details/tps3702cx50ddcr/uklady-scalone-pozostale/texas-instruments/) and [single-unit](https://www.tme.eu/pl/details/tps3702cx50ddct/uklady-nadzorcze/texas-instruments/) 5 V monitor listings. No exact U1, U16 or U17 match found. |
| [Micros](https://www.micros.com.pl/produkt/uitps26625drcr%2C540205.html) | The sensor fuse at 8.39 zł net saves 7.36 zł gross. Sending it separately adds [35.55 zł in delivery and small-order fees](https://www.micros.com.pl/dostawa/). |
| [Mouser](https://www.mouser.pl/en/newsroom/publicrelations-gct-americas-distributor-award-2026final/) | Ships from Texas. The same 13 ICs were 9.32 zł cheaper net in the earlier price comparison. No complete Rev H checkout verified. |
| [Farnell](https://pl.farnell.com/help-ceny-i-dostepnosc) and [RS](https://pl.rs-online.com/web/content/o-nas/witamy-w-rs/warunki-sprzedazy) | Farnell lists UK dispatch only for non-VAT customers and [restrictions without an EU VAT number](https://pl.farnell.com/help/delivery-information). RS Poland sells to businesses. No EU dispatch confirmed for this private purchase. |
| [AISLER Simple Supply](https://community.aisler.net/t/simple-supply-update-sourcing-components-only-just-got-simpler/5469) | Guest quote with manufacturer codes and fitted quantities only. 61 of 65 lines matched, 166 of 171 parts, including all 13 ICs. €97.26 net for the matched lines alone equals 430.48 zł before VAT at [4.4261 PLN/EUR](https://nbp.pl/statystyka-i-sprawozdawczosc/kursy/tabela-a/). C5, D5, R27/R78 and R89 remained unassigned. |

## Release checks

KiCad 10.0.8 ERC and saved and refilled DRC with schematic parity passed. All 484 retained pin assignments match Rev G. Removing C43 and adding C55–C57 gives 490 pin assignments on 117 nets. Checks covered the six RAW_OK links, 11 locked anchors, separate shunt pickups, LED polarity, the four-layer contact exclusion and copper corners. The [layout and thermal geometry checks](../tools/README.md) covered all 320 vias and the four-layer mesh. They do not predict component temperatures. Complete 3D assembly fit remains unverified.

## What changed

One limited 12 V feed supplies the independent analog circuit and protected digital branch. FULL keeps the MCU, OLED interface and all five original LED circuits. FALLBACK still runs with digital power absent. The native variants fit 174 and 98 parts respectively. Omitting J1–J3 on FULL and J1–J2 on FALLBACK leaves 171 and 96. This loses the keyed, locking connection. Follow the [wiring guide](../docs/wiring.md). Hand application of paste raises bridge and void risk on U3, U4 and U17.

- C2 and C55 share the 5 V output before R1. Require at least 1 µF effective under bias per [TI §7.3](https://www.ti.com/lit/ds/symlink/tps7b83-q1.pdf#page=4). C6, C46, C47, C56 and C57 supply 50 µF nominal locally before R16. C15 and C24 use the same 10 µF 10 V 0805 X7R. Verify DC bias, aging and temperature curves or measure before accepting. Keep C21 at U4.3. Check startup and ADC noise with the OLED off and refreshing.
- C40/C41 and C51 change from 100 V to 50 V. C51 is upstream of the eFuse. The [D1 surge figure](https://www.mouser.com/datasheet/2/447/5_0SMDJ_AT_1-2141083.pdf#page=3) of 38.9 V at 129 A leaves 11.1 V nominal headroom to 50 V. Cable overshoot and clamp heating remain untested. Keep C42 at VIN and remove only the redundant C43. Verify C40/C41 together retain at least 2.2 µF effective per [TI §9.2.2.6](https://www.ti.com/lit/ds/symlink/tps560430.pdf#page=19).
- D1 uses the existing 2.50 × 3.40 mm SMC pads on 6.60 mm centers. The nominal package terminals overlap, with more copper than the Yageo drawing. D2 has 2.50 × 1.80 mm lands and 1.50 mm gap within [Vishay’s SMA guidance](https://www.vishay.com/docs/95400/sma.pdf). Inspect wetting and face its band toward pad 1. Verify temperature at the intended load.
- D3/D8/D23–26 use [onsemi low-leakage pairs](https://www.onsemi.com/pdf/datasheet/bav199lt1-d.pdf#page=2) specified at 70 V versus the previous 75 V. Verify hot leakage and clamp current. D6/D7 use [ST dual TVS devices](https://www.st.com/resource/en/datasheet/esdcan01-2bly.pdf#page=3) with 24 V working standoff. D9/D19/D21 retain the Schottky series-pair arrangement. All three-pin protectors use the existing pad assignment.
- **Reduced ESD protection** on D10–12 and D17–18. The [Nexperia dual bidirectional part](https://assets.nexperia.com/documents/data-sheet/PESD5V0U2BT-Q.pdf#page=3) lists 10 kV contact between pins 1 and 2, 2.9 pF typical. The [former TI device](https://www.ti.com/lit/ds/symlink/tpd2e2u06-q1.pdf) was unidirectional with 25 kV contact and 1.5 pF typical. Protection to ground and negative clamp behavior differ. Test SPI and SWD integrity and avoid hot plugging.
- The [1 Ω shunt](https://www.te.com/en/product-2176456-1.html) is now rated 63 mW versus 100 mW. Nominal dissipation at 25.4 mA is 0.65 mW. Check pulse stress and hot derating. Both Kelvin traces remain separate. The [grade review](FALLBACK-grades.csv) covers the common BOM, with industrial exceptions still present.

## Indicator purchasing decision

The LED footprints, orientations, drive and design MPNs are unchanged. The price uses **proposed** [green](https://www.kingbrightusa.com/images/catalog/spec/APHHS1005CGCK.pdf) and [red](https://www.kingbrightusa.com/images/catalog/spec/APHHS1005SURCK.pdf) Kingbright parts and same-value resistor alternatives for the indicator positions marked in the [shopping list](FULL-x1-shopping.csv). R124 stays 100 kΩ 0.1% and R125 stays 2.26 kΩ. The quoted LEDs use a 0.70 × 0.50 mm recommended land at 0.90 mm pitch. The existing XINGLIGHT lands are 0.30 × 0.55 mm at 0.80 mm pitch. Estimated centered overlap is 0.25 mm of 0.40 mm terminal length. The original [green](https://www.digikey.pl/en/products/detail/xinglight/XL-1005SYGC/25673066) and [red](https://www.digikey.pl/en/products/detail/xinglight/XL-1005SURC/25673088) are listed in 5,000-piece Marketplace reels. Confirm centered terminal overlap, hand solderability, cathode marks and visibility at 0.5–1.6 mA before accepting the substitution. Source the originals separately if necessary and reprice. Red OPEN indicates commanded state while 5 V is present.

## Bench limits

[Static calculations](../tools/supply_check.py) use independent initial tolerance plus absolute TCR over 100 K. Selected 0.1% resistors now use 25 ppm/K. R2, R82, R95 and R103 use 1%, 100 ppm/K. At ideal 5 V excitation the lower limits are 1.0479–1.0686 V and 1.0468–1.0689 V. With the ideal Bosch transfer, requiring both gives 1.370–1.422 bar. Overrange is 4.661–4.729 V. With ideal reference and amplifier, including R89, R90 and R91 tolerance and drift gives 5.048–5.491 mA minimum current. These omit real transducer, comparator, reference, wiring, bias and timing errors. Check U3 and U18 on actual ramps. Verify [U17 and U16 thresholds](../docs/buck-layout.md) through brownouts.

**Display startup needs a scope check.** Applying the [typical 474 µs 10–90% rise at 3.3 V and 1 µF](https://www.ti.com/lit/ds/symlink/tps22950-q1.pdf#page=6) to C14 plus C15 gives 10.1 µF × 2.64 V / 474 µs ≈ 56 mA. A simultaneous 50 mA display could push this above the typical 100 mA setting. Actual ramp, panel capacitance and startup current are unknown. Check for slow starts, reset loops and dips on both rails. PA8 alone cannot prove successful startup.

**Run the [bench sequence](../docs/bench-checks.md) on an isolated receiver simulator.** A plausible wrong pressure from the single sensor can permit closure. A sensor wire held at battery voltage, a failed buck output and actual receiver compatibility remain unresolved. No thermal, EMC or vehicle qualification.
