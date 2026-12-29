# Two FULL boards with partial assembly

**29 December 2026 · OIL LINK rev.1.0.1 · Quote only.** Five PCBs, two with parts placed on top and three bare. Keep hand assembly for the current 0.8 mm enclosure. Partial assembly saves 152 placements across the pair but removes only **28.50 zł** from the DigiKey bill. No changes to the design, approved purchase lists, carts or orders.

## Cost to Poland

Both FULL builds include all six board headers and one spare U16. The last column also includes the loose housings and terminals for both builds and one shared white Raystar OLED at the [28 December price](../../rev-j.md#order-status). Excludes wire, sensor, tools and labour. Values in zł are rounded estimates including modeled freight and VAT. No coupon applied.

| Five boards, two FULL | PCB price from calculator | JLCPCB including assembly, freight and VAT | DigiKey including VAT, boards only | Two FULL | With cable parts and OLED |
|---|---:|---:|---:|---:|---:|
| Hand assembly, 0.8 mm OSP | $9.05 | 79 zł | 495 zł | **575 zł** | **722 zł** |
| Standard, 0.8 mm OSP with rails | $29.15 | 472–556 zł | 467 zł | **938–1,022 zł** | **1,086–1,170 zł** |
| Standard, 0.8 mm lead-free HASL with rails | $34.25 | 498–582 zł | 467 zł | **965–1,048 zł** | **1,112–1,196 zł** |
| Economic candidate, 1.0 mm lead-free HASL | $14.15 | 168 zł | 467 zł | **635 zł** | **783 zł** |

- **JLCPCB** — The [live calculator](https://cart.jlcpcb.com/quote) gave the PCB prices for four layers, 70 × 52 mm, 1 oz outer and 0.5 oz inner copper, green mask, plugged vias and manual production-file confirmation. No Gerber, BOM or placement upload. Assembly costs use [published fees](https://jlcpcb.com/help/article/pcb-assembly-price) and public stock. Factory acceptance, shipping for assembled boards and final checkout remain open.
- **Standard** — JLCPCB specifies [70 × 70 mm minimum](https://jlcpcb.com/capabilities/pcb-assembly-capabilities). The calculator used one board per panel with two [9 mm rails](https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order) on the long sides. Assembly adds $56.69 including $25.56 setup, $8.21 internal stencil, $19.89 feeding 13 Basic codes, about $0.49 for 304 joints, $0.50 packing, $0.45 placement review and $1.59 parts. The upper figure includes [two fixtures](https://jlcpcb.com/help/article/pcb-assembly-fixtures) at $16.42 combined. Recheck OSP with JLCPCB and plan to hand-solder promptly. The HASL row covers a finish change if needed.
- **Economic** — The four-layer rows in the [capability table](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) start at 1.0 mm with HASL. Assembly adds about $12.24, including $8.18 setup and $1.53 internal stencil. No Basic feeder fee. The [coupon centre](https://jlcpcb.com/coupon-center) offered a region-limited $9 SMT coupon on orders over $1 before shipping. No coupon claimed. If it applies before VAT, subtract about 46 zł for **589 zł** with headers or **737 zł** with the loose hardware and OLED. Changing thickness reduces the [nominal clearance at the enclosure stops](../../../../enclosure/README.md#fit-checks-before-relying-on-a-print) from 0.25 to 0.05 mm. Review the case, connectors, stack-up and thermal assumptions first.
- **Delivery** — Used $6.50 EuroPacket to Poland as shown for the PCB weights, the previous [DDP checkout](../../rev-j.md#order-status) as a 23% tax model, and [NBP table 251/A/2026](https://rss.nbp.pl/kursy/TabRss.aspx?n=2026%2Fa%2F26a251) at 4.1538 zł/USD. The ranges vary fixtures only. Allow for changes in packed weight, [duty and disbursement](https://jlcpcb.com/help/article/eu-customs-reform-faq), exchange rate and CAM fees. Use the actual DDP total once at checkout.

## Assembly split

| Per board | Quantity | Files |
|---|---:|---|
| JLCPCB Basic, 52 resistors and 24 capacitors, including 64 parts in 0402 | 76 | [BOM](JLCPCB-BOM.csv) · [CPL](JLCPCB-CPL.csv) · [Proposed substitutions and prices](JLCPCB-prices.csv) |
| Hand fit, including 31 resistors, 15 capacitors, all ICs, LEDs and headers | 92 | [Part prices and references](DigiKey-breakdown.csv) · [DigiKey import including cable hardware](DigiKey-x2.csv) |

The existing DigiKey basket matched the [complete hand-build import](../../FULL-x2-with-harness-DigiKey-import.csv). All 72 lines and 530 pieces showed immediate availability at 452.59 zł net, 556.69 zł delivered. Q3 cost 5.12 zł for two, 0.24 zł above the stored estimate. Deducting 12 lines at the displayed prices leaves **60 lines, 384 pieces, 429.42 zł net and 528.19 zł gross**. Removing seven loose cable lines leaves **379.43 zł net and 466.70 zł gross**. Both clear [DigiKey Poland’s free shipping threshold](https://www.digikey.pl/pl/help-support/delivery-information/delivery-time-and-cost). Never add this import to the full cart. The 50-piece 0 Ω pack stays for R16 and bench spares.

**Before any supplier update**

1. Get approval for the revised files and substitutions. Only the 17 Samsung 100 nF 0402 capacitors per board exactly match an entire DigiKey line. All other Basic lines need review against the originals, including jumper current, resistor drift, temperature grade, capacitor bias and the [LED alternatives](../../rev-j.md#indicator-purchasing-decision). Keep the original precision networks, shunt and input capacitor bank. Public parts costs use the larger of the minimum and twice the fitted count plus the listed loss for each code.
2. Use the rev.1.0.1 Gerbers with this one-board CPL and BOM. Select two assembled boards. Verify machine origin, [fiducials and edge rails](https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order), V-score clearance, solder mask and [via plugging](https://jlcpcb.com/help/article/pcb-via-covering) with CAM. The closest drill edge is 0.225 mm from the front mask opening at D26.1. Ask how the supplier applies its 0.35 mm pad rule. Confirm paste only on the chosen passives. No separate hand stencil is included.
3. Keep F2 and R16 for the [staged bench test](../../../docs/bench-checks.md#full-supply-and-adc-checks). Inspect all six R126–R131 fault links before testing. Keep all bypass pads empty. Bench prototypes only.

KiCad 10.0.8 scratch export passed ERC, saved and refilled DRC with schematic parity, the 465-pin comparison and board checks. The current BOM, positions and Gerbers matched the local release apart from fabrication timestamps. All 76 CPL centres and angles matched the board. A temporary partial paste export matched 152 front copper flashes. The two sets cover all 168 FULL parts exactly once. Supplier placement and paste previews are still required.
