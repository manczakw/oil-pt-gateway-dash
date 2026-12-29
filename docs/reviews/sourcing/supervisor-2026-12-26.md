> **Historical reference.** See the [design history](../../README.md) for the original sources. Use the [current PCB guide](../../../pcb/README.md) for new builds.

# U14 supply supervisor and R74 sourcing

26 December 2026 · SCHEM-16 · Five-board prototype

**Keep U14 `TPS389001QDSERQ1` for characterization.** Preserve the 32.4 kΩ / 10.0 kΩ divider, C38 at 18 nF and the independent 5 V watchdog. No substitute is approved for assembly. The original routed design[^source-1] retains its original parts.

## Placement-only copy

Use [Yageo RT0402BRD0732K4L](https://www.yageogroup.com/component-documentation/download/specsheet/RT0402BRD0732K4L) as the **provisional** R74 in the separate copy. It preserves 0402, 32.4 kΩ, ±0.1% and ±25 ppm/°C. Both this part and [R75](https://www.yageogroup.com/component-documentation/download/specsheet/RT0402BRD0710KL) lack the [original R74 AT series](https://yageogroup.com/component-documentation/download/specsheet/AT0402BRD0732K4L) AEC-Q200 qualification. Retain the AT part wherever qualification is required. Reject the [1% C26974](https://jlcpcb.com/partdetail/C26974) match.

JLCPCB public listings on 25–26 December, Warsaw time, showed zero stock for [U14](https://jlcpcb.com/partdetail/C2066939) and [original R74](https://jlcpcb.com/partdetail/C850960). [RT R74, C852723](https://jlcpcb.com/partdetail/C852723) showed 7,620 pieces at $0.027 each, or $0.54 for 20. Confirm the [exact U14 sourcing route](pcba-cost-2026-12-25.md) and assembly allocation before ordering. The [catalog-grade 001](https://jlcpcb.com/partdetail/C2066907) loses automotive qualification. The [012](https://jlcpcb.com/partdetail/C2067123) shares the nominal trip voltages, but [TI](https://www.ti.com/lit/ds/symlink/tps3890-q1.pdf) documents the 001 for adjustable sensing. Neither resolves the recovery margin.

## Threshold screen

The [existing calculation](../SCHEM-16-watchdog-fix-results.md#sensor-undervoltage) gives **4.820 V minimum falling and 4.962 V maximum rising** before temperature drift or leakage. Changing R74 series leaves the 62 mV recovery shortfall against 4.900 V unchanged.

A future redesign could test [TPS3703A7180DSERQ1](https://jlcpcb.com/partdetail/C1849507), five listed at $2.8095 each. [TI §§6–9 and 12](https://www.ti.com/lit/ds/symlink/tps3703-q1.pdf) specify 1.7–5.5 V operation, active-low open-drain reset and programmable delay. **Rewire pins 2–6** despite the common DSE package. A 6.2 nF capacitor gives 19.5 ms nominal. Retain U5 upper protection because this example's nominal overvoltage trip is 5.528 V.

For a trial 1.870 kΩ / 1.000 kΩ divider, assume independent ±0.05% and ±10 ppm/°C over a 75 °C change. Each resistor has fractional error `e = 0.00125`. Set `r = (1 + e)/(1 − e)` and `b = 1.6 µA × 1870 Ω × (1 + e)`. The current stress combines 1.5 µA SENSE (specified at 5 V only) and an assumed 0.1 µA D23 leakage. Apply both signs.

| Edge | Calculation at J2 | Remaining allowance |
|---|---|---|
| Lowest falling | `1.8 × 0.93 × 0.993 × (1 + 1.87/r) − b` = 4.7600 V | 10.0 mV above the sensor's 4.750 V minimum |
| Highest rising | `1.8 × 0.93 × 1.007 × 1.008 × (1 + 1.87r) + b` = 4.8877 V | 12.3 mV below the optimistic 4.900 V supply |

This includes ±0.7% threshold accuracy and up to 0.8% hysteresis. Divider current rises from 0.12 to 1.74 mA at 5 V. Measure loaded J2 voltage, harness and return drop, hot leakage, noise and both trip edges. Verify the [two-mode startup and brownout tests](../SCHEM-16-watchdog-fix-instructions.md#5-run-the-acceptance-test-in-both-power-modes) before choosing a redesign.

[^source-1]: [Recovery bundle](../../README.md#recover-earlier-files) · `0276140:archive/schem-16`
