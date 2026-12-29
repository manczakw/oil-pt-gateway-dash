> **Historical reference.** See the [design history](../README.md) for the original sources. Use the [current PCB guide](../../pcb/README.md) for new builds.

# Two bench prototypes · Parts and assembly

**26 December 2026 · [SCHEM-17 at 415c7f8](README.md) · USD · Pricing only**

> **Historical eight-pin comparison.** Use the [seven-pin LCSC list and JLCPCB quote](lcsc-jlcpcb-2026-12-26.md) for the current placement project. The baskets below use the previous footprint.

Buying the exact parts for both boards comes to **$57.24** before delivery. That saves **$60.21 on components** compared with NextPCB's automatic quote. Keep all functions. If a stencil and controlled reflow are available, assembling locally removes another **$188.16** of factory charges.

| Build two, keep three bare boards | Parts | Five PCBs | Factory assembly | Subtotal |
|---|---:|---:|---:|---:|
| Exact shopping list[^source-1] · LCSC + DigiKey | $57.24 | $53.76 | — | **$111.00** |
| Alternate shopping list[^source-2] · LCSC + HQ Online, one proposed resistor change | $59.05 | $53.76 | — | **$112.81** |
| [NextPCB turnkey](nextpcb-2-2026-12-26.csv) after $200 discount | $117.45 | $53.76 | $188.16 | **$359.37** |

Both self-assembly estimates reuse the PCB line from the turnkey calculation. Reprice the finished bare boards separately. Excludes freight, tax, import charges, local labor, paste, stencil, tools, rework, external sensor, OLED module, harness and enclosure. No order was placed. The board has 296 unrouted connections.

## Buying the parts

Use **one** shopping list. Filter by supplier and order the **Buy** quantity once for the pair. Each list covers 142 components per board, with at least one spare of every resistor and capacitor type. Some chips and connectors have no spare. The eight-pin quote BOM[^source-3] uses quantities for **one** board. All lists exclude J4, R49 and R66.

- **Exact parts.** 47 lines at LCSC ($38.68) plus 12 at DigiKey ($18.56). LCSC listed zero immediate stock for the [3.3 V indicator resistor](https://www.lcsc.com/product-detail/C137977.html). Its [display connector](https://www.lcsc.com/product-detail/C585387.html) showed 522 in stock but international sale was disabled in the listing data. The list uses [DigiKey for the resistor](https://www.digikey.com/en/products/detail/yageo/RC0402FR-0745K3L/726613) and [the connector](https://www.digikey.com/en/products/detail/molex/5055670871/7908441). The [sensor supply supervisor](https://www.digikey.com/en/products/detail/texas-instruments/TPS389001DSER/6123505) was $1.89 each versus [$4.5359 at LCSC](https://www.lcsc.com/product-detail/C1509297.html).
- **Alternate parts.** 22 lines at LCSC ($32.37) plus 37 at HQ Online ($26.68). Only R41 changes. [UNI-ROYAL C26980](https://www.lcsc.com/product-detail/C26980.html) matches 45.3 kΩ, ±1%, 0402 and 62.5 mW. It feeds D15, the green 3.3 V indicator. At this revision the schematic specified Yageo. The later seven-pin design adopts UNI-ROYAL. HQ showed 4–6 days for the sensor fuse divider resistor R15.
- **Delivery can decide it.** The alternate costs $1.82 more in parts. If shipping to Poland, [DigiKey](https://www.digikey.pl/en/help-support/delivery-information/delivery-time-and-cost) lists 80 zł below 300 zł in PLN, or $35 below $90 in USD. [HQ Online and NextPCB](https://www.nextpcb.com/blog/HQ-Online-Free-Shipping) offer combined shipping on request. The HQ subtotal alone falls below their $50 free airmail threshold. Compare delivered totals before choosing.

The CSVs include links and the stock shown for each line. Quantities use the applicable retail minimum, pack multiple and price break. For example, ten green LEDs at $0.238 cost less than eight at $0.35. LCSC and HQ Online data came from supplier listings checked on 26 December. The US DigiKey cut-tape listings were indexed roughly one to five months earlier. Recheck prices, regional eligibility and inventory at checkout. No stock has been reserved.

**Assembly risk.** The board has 0402 passives and hidden solder joints under the sensor eFuse (U3), MCU (U4) and 1.5 mm supervisor (U14). Plan for paste, a stencil, magnification and controlled reflow. See [TI's QFN and SON attachment guidance](https://www.ti.com/lit/an/slua271c/slua271c.pdf). Inspect and electrically check the first board before assembling the second.

## NextPCB automatic quote

The [calculator](https://www.nextpcb.com/pcb-assembly-quote) matched **59 of 59** part numbers. Its [line-by-line results](nextpcb-2-2026-12-26.csv) show 38 in stock and 21 requiring sourcing. Two Molex connectors for battery power (J1) and the sensor/ECU harness (J2) had the longest lead time at 7–18 working days. The rest were 3–7 working days. The calculator showed **14–27 working days** for production. The new supervisor was in stock at $2.90917 each.

The match screen omitted manufacturers. Confirm **Liown** for the [battery surge suppressor D1](https://www.lcsc.com/product-detail/C18347534.html) because the same part number also appears under another brand. J1 and J2 matched with the hyphens removed. These matches still need supplier confirmation.

| Charge | USD |
|---|---:|
| Five bare boards | 53.76 |
| Components | 117.45 |
| Setup | 50.00 |
| Material | 20.00 |
| Assembly | 219.42 |
| Operation | 98.74 |
| Before promotion | 559.37 |
| [SMT discount](https://www.nextpcb.com/offers) | −200.00 |
| **Total** | **359.37** |

The [earlier $105.90 estimate](sourcing-2026-12-26.md) assumed the discount covered all assembly and used modeled component prices. Here the discount covers $200 of $388.16. The 284 fitted parts alone would cost $48.94 at the quoted unit prices. NextPCB added 1,267 pieces of overage and another 1,109 for purchase quantities, billing 2,660 pieces in total. For example, eight green LEDs became 43 at $0.27970 each, or $12.03.

**Quote inputs.** Five 70 × 52 mm four-layer FR-4 boards, 0.8 mm, Tg 135, 1 oz outer and 0.5 oz inner copper, green mask, white legend, lead-free HASL, 5/5 mil, 0.30 mm drill, tented vias. Supplier 1 × 1 panel with 9 mm top and bottom rails. Two top-side assemblies, class 2, regular cleaning, depanelization, no coating or functional testing.

NextPCB received the BOM, top-side positions and the approved netlist-free Gerber/drill preview `UNROUTED_QUOTE_ONLY.zip` for pricing. The preview is unsuitable for fabrication. Requote after routing and [thermal via review](../reviews/thermal-via-review-2026-12-26.md). Tenting assumes vias stay out of solder lands. Confirm stencil costs and [mandatory QFN X-ray inspection](https://www.nextpcb.com/pcb-assembly-capabilities) in the final price.

[^source-1]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/hand-assembly-exact-2-2026-12-26.csv`
[^source-2]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/hand-assembly-alternate-2-2026-12-26.csv`
[^source-3]: [Recovery bundle](../README.md#recover-earlier-files) · `20fe0fd:oil-pressure-gateway-placement/prototype-quote-bom.csv`
