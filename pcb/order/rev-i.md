# SCHEM-18 · Bench Rev I · 28 December 2026

**Historical Rev I snapshot.** The local [Rev J release](rev-j.md) supersedes this artwork. Shared lists and maps describe Rev J. The carts have not been updated for Rev J.

**Two hand-assembled FULL boards, one spare U16 and five bare PCBs. No stencil.** Use the [order guide](README.md) and [two-board import](FULL-x2-DigiKey-import.csv). No order submitted.

## Order and evidence

**Estimated delivered total 494.88 zł**, down 32.69 zł from Rev H at the same exchange rate. This remains 94.88 zł above the original 400 zł target. Prices reflect the signed-in carts on 28 December. Recheck stock and the currency conversion before payment.

| Supplier | Goods | Freight | Tax and duties shown | Total |
|---|---:|---:|---:|---:|
| [DigiKey](https://www.digikey.pl/ordering/shoppingcart) · UPS Worldwide Saver | 337.90 zł | 0.00 zł | 77.72 zł | **415.62 zł** |
| [JLCPCB](https://cart.jlcpcb.com/shopcart/cart/) · EuroPacket DDP | $9.05 | $6.50 | $3.58 | **$19.13** |

Using the previous [NBP](https://nbp.pl/statystyka-i-sprawozdawczosc/kursy/tabela-a/) conversion assumption of 4.1433 PLN/USD gives 79.26 zł for the PCBs. No coupon deducted. Select EuroPacket again if checkout defaults to the $38.36 express total.

The saved DigiKey cart is **SCHEM-18 Rev I 2 FULL spare U16**. After reload, all 62 codes and quantities matched the new import and all showed immediate availability. Only import into an empty cart. The [JLCPCB settings](README.md#jlcpcb-settings) were checked on the new job. Its supplier preview reads **SCHEM-18 BENCH REV I**. The cart retained only this five-board line after the older job was removed. Manual production file confirmation was selected with automatic confirmation disabled. Check L2 ground, L3 supplies, mask webs and drill sizes in the factory files.

The [DigiKey list](FULL-x2-shopping.csv) contains 62 lines and 387 pieces, covering 332 placements and 55 spares. Buy two D1s and two F2s. Keep three U16s. Omit J1–J3 and use the [wiring map](../docs/wiring.md) with separate strain relief. The cost excludes sensor, OLED module, harness, upstream fuse, fixture, consumables, tools and labor.

## What changed

The owner selected the resettable digital fuse and improved input TVS for the bench pair. The existing 5 V hardware watchdog, U3 sensor eFuse, contact isolation, five LED circuits, MCU, display interface and connector positions remain in place. Both native builds use D1. Only FULL fits F2.

- **F2** is the [Eaton PTSA120648V016](https://www.eaton.com/content/dam/eaton/products/electronic-components/resources/data-sheet/eaton-ptsa1206-automotive-surface-mount-resettable-fuse-data-sheet-elx1049-en.pdf#page=2). Its 1.00 × 1.80 mm pads have a 1.80 mm gap. It replaces U17, C50, R98–R101 and the R132 shutdown link. Leave R135 empty. R134 isolates the buck. The PTC loses the former input overvoltage cutoff, controlled ramp, reverse-current blocking and latched current limit. A digital short can interrupt the watchdog supply before F2 trips. Recovery can restart the converter.
- **D1** is the [Taiwan Semiconductor LSMC24CAH](https://services.taiwansemi.com/storage/resources/datasheet/LSMC24CAH_C2512.pdf) on 2.00 × 3.60 mm pads at 6.80 mm pitch. Breakdown is 29.5–32.5 V at 1 mA. The 24 V clamp at 170 A is typical for the specified 10/1000 µs pulse. It cannot guarantee the initial peak at U16. Check D1, D2, U1 and [U16 VIN](https://www.ti.com/lit/ds/symlink/tps560430.pdf#page=4) on a controlled fixture before any vehicle trial. U16 limits are 36 V operating and 38 V absolute. Verify residual voltage, energy and heating with the actual harness.
- **Bench limits.** F2 holds 160 mA at 23 °C and 60 mA at 85 °C. Its 10 A maximum fault rating requires coordination with the upstream fuse and wiring. A stiff 14.4 V step into a cold 1.1 Ω PTC and discharged 9.5 µF bank gives a simplified initial 13.1 A without other impedance. Use a current-limited supply. Measure inrush, hot restart and the effect on both rails. See the [converter calculations](../docs/buck-layout.md) and [bench checks](../docs/bench-checks.md).
- **Release checks.** KiCad 10.0.8 ERC and saved and refilled DRC with schematic parity passed. Of 467 retained pins, only R134.1 and R135.2 have a renamed net. The [geometry checks](../tools/README.md) cover 317 vias, 11 anchors, shunt pickups, contact isolation and copper corners. No assembled fit, thermal, surge or vehicle qualification. Review [common component grades](FALLBACK-grades.csv) and check the production preview before release.

## Indicator purchasing decision

The LED footprints, orientations, drive and design MPNs are unchanged. The price uses **proposed** [green](https://www.kingbrightusa.com/images/catalog/spec/APHHS1005CGCK.pdf) and [red](https://www.kingbrightusa.com/images/catalog/spec/APHHS1005SURCK.pdf) Kingbright parts and same-value resistor alternatives for the indicator positions marked in the [shopping list](FULL-x2-shopping.csv). R124 stays 100 kΩ 0.1% and R125 stays 2.26 kΩ. The quoted LEDs use a 0.70 × 0.50 mm recommended land at 0.90 mm pitch. The existing XINGLIGHT lands are 0.30 × 0.55 mm at 0.80 mm pitch. Estimated centered overlap is 0.25 mm of 0.40 mm terminal length. The original [green](https://www.digikey.pl/en/products/detail/xinglight/XL-1005SYGC/25673066) and [red](https://www.digikey.pl/en/products/detail/xinglight/XL-1005SURC/25673088) are listed in 5,000-piece Marketplace reels. Confirm centered terminal overlap, hand solderability, cathode marks and visibility at 0.5–1.6 mA before accepting the substitution. Source the originals separately if necessary and reprice. Red OPEN indicates commanded state while 5 V is present.

## Bench limits

[Static calculations](../tools/supply_check.py) use independent initial tolerance plus absolute TCR over 100 K. Selected 0.1% resistors now use 25 ppm/K. R2, R82, R95 and R103 use 1%, 100 ppm/K. At ideal 5 V excitation the lower limits are 1.0479–1.0686 V and 1.0468–1.0689 V. With the ideal Bosch transfer, requiring both gives 1.370–1.422 bar. Overrange is 4.661–4.729 V. With ideal reference and amplifier, including R89, R90 and R91 tolerance and drift gives 5.048–5.491 mA minimum current. These omit real transducer, comparator, reference, wiring, bias and timing errors. Check U3 and U18 on actual ramps. Verify [F2 recovery and U16 thresholds](../docs/buck-layout.md) through brownouts.

**Display startup needs a scope check.** Applying the [typical 474 µs 10–90% rise at 3.3 V and 1 µF](https://www.ti.com/lit/ds/symlink/tps22950-q1.pdf#page=6) to C14 plus C15 gives 10.1 µF × 2.64 V / 474 µs ≈ 56 mA. A simultaneous 50 mA display could push this above the typical 100 mA setting. Actual ramp, panel capacitance and startup current are unknown. Check for slow starts, reset loops and dips on both rails. PA8 alone cannot prove successful startup.

**Run the [bench sequence](../docs/bench-checks.md) on an isolated receiver simulator.** A plausible wrong pressure from the single sensor can permit closure. A sensor wire held at battery voltage, a failed buck output and actual receiver compatibility remain unresolved. No thermal, EMC or vehicle qualification.
