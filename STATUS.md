# Gateway status

**29 December 2026 · SCHEM-18 · Bench Rev J · OIL LINK rev.1.0.1 · Awaiting bench tests**

[Open KiCad](pcb/OIL-LINK.kicad_pro) · [Schematic](pcb/OIL-LINK.kicad_sch) · [Generate order files](pcb/tools/README.md#refresh-the-handoff) · [Build guide](pcb/order/README.md)

The [PCB](pcb/README.md), [enclosure](enclosure/README.md) and [firmware notes](firmware/firmware.md) now have separate folders. KiCad 10.0.8 passed ERC and both DRC runs with schematic parity. All 465 pin assignments on 110 nets and both parts lists matched the reference data (168 FULL, 98 FALLBACK).

The [FULL render](pcb/docs/images/board-rev-1.0.1.jpg) shows the five LEDs on 7 mm centres and J3 near the right edge. Use the [Rev J design guide](pcb/README.md) and [release notes](pcb/order/rev-j.md) for the current builds. The [28 December supplier snapshot](pcb/order/rev-j.md#order-status) still refers to rev.1.0.0. No new order was placed.

The [PCB block diagram](README.md#pcb-block-diagram) shows the shared watchdog and the optional FULL display path. Keep the 0.8 mm board and hand assemble both FULL prototypes to minimize cost. The [29 December comparison](pcb/order/quotes/hybrid-2026-12-29/README.md) estimates 575 zł with headers, before cable hardware and the OLED. Carts unchanged.

## Next steps

Wait for approval before replacing the older PCB job. Check [plug access and LED alignment](pcb/docs/enclosure-review.md) on the first assembly and follow the [bench sequence](pcb/docs/bench-checks.md).

See [Rev D](docs/reviews/pre-order-review.md) and [Rev G](docs/reviews/rev-g.md) for historical build notes and estimates.
