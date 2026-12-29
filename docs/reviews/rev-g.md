# SCHEM-18 Bench Rev G · Archived build notes

> For new builds, use the [current PCB guide](../../pcb/README.md). References to the Rev G circuitry and checkout use the last Rev G commit, `dba810c`. Dated supplier records are kept in [the order archive](../../pcb/order/quotes/).

The following build instructions, counts and prices apply only to Rev G. The [prior review](pre-order-review.md) covers Rev D.

**Rev G connects U4 directly to +3V3 after R16.** Pin 3 supplies both the MCU and ADC. C21 (100 nF) and C24 (4.7 µF) follow [ST’s supply diagram](https://www.st.com/resource/en/datasheet/stm32g031g8.pdf#page=44). R117 and C25 are gone.

**Fit [bench link R134](https://github.com/manczakw/oil-pt-gateway-dash/blob/dba810c8b65837a785171d1d8832074ce98295ed/oil-pressure-gateway-placement/bench-checks.md#bench-debug-links) on FULL only.** Leave R132, R133 and R135–R137 empty on both builds. R135 and R136 bypass the digital and sensor eFuses. Inspect both for bridges before power. Keep [R126–R131](https://github.com/manczakw/oil-pt-gateway-dash/blob/dba810c8b65837a785171d1d8832074ce98295ed/oil-pressure-gateway-placement/bench-checks.md#raw_ok-debug-links) fitted on both boards. An open link can mask a fault and allow false closure.

**Ordering on hold · 400 zł total maximum.** One FULL bench build takes priority. The [DigiKey comparison](../../pcb/order/eu-sourcing-2026-12-28.md) covers all 172 placements and cable ends with proposed substitutes. Five boards, stencil and parts come to an estimated 518.86 zł delivered, or 521.57 zł with three preferred grade upgrades. The [LCSC split](../../pcb/order/budget-2026-12-28.md) costs more. No order submitted or design change made.

## Rev G design

- **FALLBACK** fits 97 parts. The 5 V sensor and switch path works independently of the digital supply by design. The green 12V and 5V lights and the red OPEN light are common to both builds.
- **FULL** fits 172 parts. It adds 3V3 and active-high DBG on PB5 (U4 pin 25). The [fixed converter](https://github.com/manczakw/oil-pt-gateway-dash/blob/dba810c8b65837a785171d1d8832074ce98295ed/oil-pressure-gateway-placement/buck-layout.md) has input protection only. R16 remains the 3.3 V disconnect.
- **OPEN indicates the command while 5 V is present.** Nominal calculated optocoupler drive changes by about 0.1%. Inspect OPTO_K for bridges to ground. Actual contact state and harness continuity have no feedback.
- KiCad 10.0.8 ERC and saved and refilled DRC with schematic parity passed. All 486 pin assignments on 117 nets and all 11 locked anchors passed review. The mixed stencil has 476 FULL and 256 FALLBACK apertures. The five optional links have no paste on either pattern.
- The [one-FULL quote](../../pcb/order/quotes/FULL-x1-cart-2026-12-28.csv) had all 75 codes in stock, 2,329 pieces with cable ends and spares. Both [approved exceptions](https://github.com/manczakw/oil-pt-gateway-dash/blob/dba810c8b65837a785171d1d8832074ce98295ed/oil-pressure-gateway-placement/order/README.md#two-full-checkout--28-december-2026) apply. Check [grade gaps](https://github.com/manczakw/oil-pt-gateway-dash/blob/dba810c8b65837a785171d1d8832074ce98295ed/oil-pressure-gateway-placement/order/FALLBACK-grades.csv), ADC settling, secondary pressure threshold, small legends and plated holes.

## Rev G next steps

First, check for a shared parts delivery and compatible stock already on hand. Resolve the [substitution checks](../../pcb/order/eu-sourcing-2026-12-28.md#before-any-substitution) and confirm a delivered total and assembly method before release. Keep all pressure and fault checks intact.

1. Use the [bench sequence](https://github.com/manczakw/oil-pt-gateway-dash/blob/dba810c8b65837a785171d1d8832074ce98295ed/oil-pressure-gateway-placement/bench-checks.md) with a current-limited fixture and isolated receiver. Check continuity across R126–R131 and test each fault and restart timing while monitoring receiver current. Both pressure checks share one wire. A plausible false reading can close the contact.
2. Leave R16 open on FULL until the unloaded and dummy-load checks pass. Program through J4 under reset. Keep VREFBUF disabled and PA6 analog. Use SPI1 transmit only. Measure U8 select voltage at reset, ADC noise with the OLED off and refreshing, display inrush, backfeed and temperatures. See the [firmware notes](https://github.com/manczakw/oil-pt-gateway-dash/blob/dba810c8b65837a785171d1d8832074ce98295ed/oil-pressure-gateway-placement/firmware.md). The [thermal checks](https://github.com/manczakw/oil-pt-gateway-dash/blob/dba810c8b65837a785171d1d8832074ce98295ed/oil-pressure-gateway-placement/tools/thermal/README.md) passed for copper area and solver behavior. Firmware and Rev G temperature measurements remain open.
3. Before any vehicle use, resolve sustained battery-contact protection and verify the Audi A4 B7 BGB receiver, timing, [harness](https://github.com/manczakw/oil-pt-gateway-dash/blob/dba810c8b65837a785171d1d8832074ce98295ed/oil-pressure-gateway-placement/wiring.md) and fuse. The board remains a bench prototype.
