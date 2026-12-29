# Historical Rev G · One FULL bench build in Poland · 28 December 2026

**Superseded by [Rev H](rev-h.md). These historical carts and prices must stay separate from the new PCB.**

**Hold at 400 zł.** The lowest complete estimate with connectors and stencil is **518.86 zł**. The preferred grade choices add 2.71 zł. No order was placed. All replacements below remain proposals except the earlier approved ADC capacitors. No KiCad, routing, stencil or design BOM changes.

## Delivered cost

| Five bare PCBs and one set of components | Parts and delivery incl. VAT | With stencil | Without stencil |
|---|---:|---:|---:|
| DigiKey, all connectors, plugs and contacts | 388.22 zł | **518.86 zł** | 467.49 zł |
| Same with three preferred grades | 390.93 zł | 521.57 zł | 470.19 zł |
| DigiKey, direct wires | 398.63 zł | 529.27 zł | 477.89 zł |
| LCSC ICs and remaining 54 lines at DigiKey, direct wires | 449.22 zł | 579.86 zł | 528.48 zł |
| Shared DigiKey delivery at zero cost, direct wires, preferred grades | 302.94 zł | 433.57 zł | 382.20 zł |

These are supplier list prices plus modeled charges. The [JLCPCB and LCSC figures](budget-2026-12-28.md) came from the earlier signed-in checkout. Five boards with a 0.12 mm FULL stencil were $31.53 delivered, or $19.13 without. The split uses $33.50 for the ICs with a 23% VAT reserve. Conversion uses 4.1433 PLN/USD from that comparison, rounded at the end. External Bosch sensor, OLED panel, wire, fuse, tools, solder, bank charges and labor are excluded. The OLED interface and MCU remain fitted.

[DigiKey Poland](https://www.digikey.pl/pl/help-support/delivery-information/delivery-time-and-cost) lists 80 zł shipping below 300 zł and free shipping from 300 zł. Use prepaid DDP. The calculation applies [VAT to goods and freight](https://www.digikey.pl/pl/help-support/payment-and-pricing/vat-calculation) at 23% for a Polish consumer. The supplier ships from the US. No separate LCSC-style duty estimate was added to DigiKey. Verify the final invoice and stock before buying.

**Keeping the connectors saves 10.41 zł.** Adding 71.54 zł in hardware to 244.09 zł in parts removes 80 zł of freight. Cutting the net basket below 300 zł can increase the bill. Even 300 zł exactly costs 499.64 zł with the boards and stencil. Below that threshold, a solo DigiKey order needs at most 138.99 zł of goods to meet 400 zł with the stencil.

**The shared order is hypothetical.** Direct wiring requires strain relief and an isolated bench fixture. Without the stencil, preferred parts leave 17.80 zł for any shipping share and paste application. With it, even free parts shipping needs another 33.57 zł in savings. Confirm a shared shipment, available parts and assembly method first. No connector omission, protection bypass or removal of the stencil is approved.

## What was priced

- [Review every line](quotes/FULL-x1-EU-review-2026-12-28.csv) against the Rev G design at commit `dba810c`. The first 54 rows match the [split list](quotes/FULL-x1-local-quote-2026-12-28.csv), then 13 ICs, three headers and five cable lines. Buy quantities include 100 power/sensor contacts for eight cavities and ten OLED contacts for seven. See [wire fit](../docs/wiring.md) before crimping.
- [Reprice the baseline](quotes/FULL-x1-DigiKey-quote-2026-12-28.csv) in [DigiKey MyLists](https://www.digikey.pl/en/mylists/). Map part number and quantity from row 2. Use a fresh list. The guest list showed **75 matched lines, 299 pieces, 315.63 zł net**. All quantities were covered by displayed stock. Only ten D1 parts were shown. Prices are extended for each line. Keep part numbers as text to preserve leading zeroes.
- All 172 fitted positions are accounted for. The baseline uses 37 original lines, one expanded Infineon order code, one previously approved capacitor line and 36 new candidate lines. R81 here differs from the earlier approved LCSC alternative. Only supplier part numbers and quantities were used for the distributor comparisons.

| DigiKey group | Lines | Net PLN |
|---|---:|---:|
| Capacitors | 11 | 49.00 |
| Diodes, LEDs and transistors | 12 | 53.93 |
| Buck inductor | 1 | 4.52 |
| Resistors including links | 30 | 38.97 |
| ICs including isolation | 13 | 97.67 |
| Board connectors | 3 | 32.23 |
| Housings and contacts | 5 | 39.31 |

The first four groups cost 146.42 zł net, or 180.10 zł gross before delivery. The LCSC split leaves only 98.64 zł with the stencil. The capacitors and resistors alone cost 108.20 zł gross.

## Other suppliers

The comparison columns show readily available matches from the original 67-line search, including both previously approved purchasing exceptions. Blank cells mean no price used. The eight Molex lines were checked separately at DigiKey. Stock, pack sizes and prices can change.

- [Mouser Poland](https://www.mouser.pl/pl/price-availability/) priced all 13 ICs at 88.35 zł net and 19 of the other 54 lines at 80.82 zł net. A one-MCU guest basket showed FedEx DDP 105 zł or UPS FCA 80 zł with import costs open. The test item was removed. These are sample rates. [Free delivery](https://www.mouser.pl/pl/help/orders-shipping/shipping-options-explained) starts around 300 zł. Saving 9.32 zł on the ICs does not fund another parcel.
- [Farnell Poland](https://pl.farnell.com/bom-tool) matched only three ICs and 17 other lines. Those 17 alone cost 157.50 zł net after minimums. Check [business customer eligibility](https://pl.farnell.com/webapp/wcs/stores/servlet/PFCMSContentRequest?content=contact&storeId=10170&termCondFlag=true).
- TME showed [L1](https://www.tme.eu/pl/details/srp4020ta100-bou-0/dlawiki/bourns/srp4020ta-100m/) in lots of 3,000, and no exact match for the OLED/debug ESD array or 20 kΩ precision part. [Q3](https://www.tme.eu/pl/details/bss159nh6327xtsa2/tranzystory-z-kanalem-n-smd/infineon-technologies/) was available individually. [RS Poland](https://pl.rs-online.com/web/p/cewki-do-montazu-powierzchniowego/2231830) listed L1 in fives. No complete priced basket was found at the Polish retailers checked.
- The original C40/C41/C51 were listed for 5.10 zł gross total at [Reichelt](https://www.reichelt.com/pl/pl/shop/product/mlcc_1206_4_7_f_100_v_-10_x7r-409205), versus 25.32 zł at [TME](https://www.tme.eu/pl/details/grm31cz72a475ke11l/kondensatory-mlcc-smd/murata/) and 15.65 zł for the DigiKey alternative. [Reichelt shipping](https://www.reichelt.com/pl/pl/shop/us%C5%82uga/-12_28) starts at €7.90. These are catalogue indications. Use only if combining deliveries.

### TME capacitor options

These seven catalogue lines total **44.01 zł gross** before [domestic delivery](https://www.tme.eu/pl/how-to-buy/7428/Sposob-i-koszty-transportu/). The same seven groups in the DigiKey estimate cost 34.62 zł gross. These TME prices assume the indicated quantities. Recheck availability and the three alternatives before use.

| First reference | Part and rating | Qty | Gross PLN |
|---|---|---:|---:|
| C1 | [Murata 100 nF 100 V, alternative](https://www.tme.eu/pl/details/gcj21br72a104ka01l/kondensatory-mlcc-smd/murata/) | 4 | 6.32 |
| C3 | [Samsung 100 nF 50 V](https://www.tme.eu/pl/details/cl05b104kb54pnc/kondensatory-mlcc-smd/samsung/) | 18 | 1.44 |
| C5 | [Samsung 1 µF 50 V](https://www.tme.eu/pl/details/cl21b105kbfnnne/kondensatory-mlcc-smd/samsung/) | 1 | 1.48 |
| C8 | [Murata 100 nF 100 V](https://www.tme.eu/pl/details/grm188r72a104ka35d/kondensatory-mlcc-smd/murata/) | 1 | 0.61 |
| C9 | [Walsin 470 nF 25 V, alternative](https://www.tme.eu/pl/details/0603b474k250ct/kondensatory-mlcc-smd/walsin/) | 3 | 1.74 |
| C40 | [Murata 4.7 µF 100 V](https://www.tme.eu/pl/details/grm31cz72a475ke11l/kondensatory-mlcc-smd/murata/) | 3 | 25.32 |
| C46 | [Murata 22 µF 25 V, tighter tolerance](https://www.tme.eu/pl/details/grm32er71e226ke15l/kondensatory-mlcc-smd/murata/) | 2 | 7.10 |

## Before any substitution

Prefer these three separately checked options over the baseline. Their combined increase is 2.20 zł net. Both diodes and the resistor series have manufacturer automotive qualification. Qualification alone does not establish interchangeability or approve the board for a car.

| Location | Candidate to review | DigiKey code | Qty | Net PLN | Change |
|---|---|---|---:|---:|---:|
| D2 reverse battery | [Vishay 100 V 1 A SMA](https://www.vishay.com/docs/94836/vs-10mq100hm3.pdf) | VS-10MQ100HM3/5ATGICT-ND | 1 | 2.36 | +0.40 |
| D9, D19, D21 analog clamps | [onsemi automotive S-prefix](https://www.onsemi.com/pdf/datasheet/bat54slt1-d.pdf) | SBAT54SLT1GOSCT-ND | 3 | 2.16 | +0.24 |
| R15, R120, R125 sensor fuse and lights | [Vishay TNPW 2.26 kΩ](https://www.vishay.com/docs/28758/tnpw_e3.pdf) | 541-4487-1-ND | 3 | 3.12 | +1.56 |

1. Check D2 forward drop at crank and reverse leakage hot. Check analog clamp pin order, leakage and ADC headroom over temperature. Compare [D1 surge and land data](https://www.mouser.com/datasheet/2/447/5_0SMDJ_AT_1-2141083.pdf#page=3) and [D6/D7](https://www.st.com/resource/en/datasheet/esdcan01-2bly.pdf#page=3) against the [original harness TVS](https://assets.nexperia.com/documents/data-sheet/PESD2CAN.pdf). Both harness lines use pin 3 as ground. Verify LED land coverage, polarity, brightness and paste before release.
2. Keep the 1 Ω current shunt at 0.1% and 25 ppm/K. [TE CPF0603B1R0E1](https://www.te.com/en/product-2176456-1.html) is 63 mW versus 100 mW. At 25.4 mA the calculated loss is 0.65 mW. Verify fault pulses and hot derating. Preserve Kelvin sensing and [test the trip point](../docs/bench-checks.md).
3. Confirm effective capacitance with DC bias, aging and temperature. C2 must retain [at least 1 µF](https://www.ti.com/lit/ds/symlink/tps7b83-q1.pdf#page=4). Check [C40/C41 together for 2.2 µF or more](../docs/buck-layout.md), buck output stability, MCU startup and OLED load steps.
4. R99 at 25 instead of 10 ppm/K moves the [modeled U17 cutoff](../tools/supply_check.py) from 18.480–20.112 V to 18.454–20.140 V with a 100 K change and ±100 nA leakage. This affects the digital branch. Keep R93 and all pressure references at design accuracy.
5. A further option outside the quote is to use 0.1% 25 ppm/K [20 kΩ resistors](https://www.digikey.pl/en/products/result?keywords=YAG1388CT-ND) at R101 and R102 only, at 0.48 zł net each instead of 2.12 zł. At the same temperature corner the resistor contribution to nominal U17 current spans 330.64–332.97 mA instead of 331.14–332.46 mA. The modeled U16 rising enable range becomes 6.542–8.228 V instead of 6.550–8.218 V. Recheck the mixed quantities. The estimated 4.03 zł gross saving cannot close the budget gap.
