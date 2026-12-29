> **Historical reference.** See the [design history](../README.md) for the original sources. Use the [current PCB guide](../../pcb/README.md) for new builds.

# SCHEM-16 watchdog fix results

1 December 2026. These results apply to the live 70 × 52 mm design from `ea6ce2a` with the D22 part-field correction. The [fix instructions](SCHEM-16-watchdog-fix-instructions.md) define the remaining acceptance checks.

| Finding | Disposition |
|---|---|
| D22 red indicator identity | Corrected the schematic symbol and PCB fields to Vishay `VLMS1500-GS08`, LCSC/JLCPCB `C511370`. Pad 1 remains the cathode. Placement, pad geometry, wiring and silkscreen are unchanged. |
| U5B threshold wiring | Verified U5 pin 5, D25 pin 3, R76 pin 1 and R77 pin 2 on the same net. Fixed the stale project notes. |
| U14 brownout recovery | R74 and R75 retained. The assumed 4.900 V board-side healthy case cannot be guaranteed with this divider across the screened temperature corners. |
| U5B full-scale and short detection | R76 retained at 33 kΩ for characterization. The proposed 31.6 kΩ, 1% single-resistor swap fails the hard-short corner screen. A tighter candidate pair is listed below for validation. |
| Resistive harness fault | Recorded the residual fault and fixture test. No physical test data were available. |
| Thermal-pad via assembly | Verified the via pattern from the PCB. The review drawing marks all 36 locations and the matching review package includes the drill coordinates. Via fill, stencil process and first-article acceptance remain pending. |

## Sensor undervoltage

Use `Vtrip = Vsense × (1 + R74/R75)` with the opposite tolerance signs for the two resistors. This calculation uses the TI nominal thresholds of 1.150 V falling and 1.157 V rising, ±1% threshold accuracy and ±0.1% initial resistor tolerances. J2 pin 1 is measured against board ground at J2 pin 2. Sensor supply is measured across the sensor's own terminals. The 4.900 V upstream allowance is used here as an optimistic ceiling for the minimum healthy J2 voltage. Loss before J2 lowers that value. [TI TPS3890-Q1 datasheet](https://www.ti.com/lit/ds/symlink/tps3890-q1.pdf) · [Bosch sensor electrical data](https://www.bosch-motorsport.de/products/sensors/pressure-and-temperature/pressure-sensor-combined-pst-f-1/)

| R74 | Lowest falling trip | Highest rising trip | Recovery margin at 4.900 V |
|---|---:|---:|---:|
| 32.4 kΩ fitted | 4.820 V | 4.962 V | −62 mV |
| 31.9 kΩ example | 4.763 V | 4.904 V | −4 mV |

With zero harness drop, zero extra margin and no TCR, only approximately 31.785–31.868 kΩ meets those two idealized inequalities. The best-case total allowance above the 4.750 V sensor minimum is about 9.4 mV on that recovery boundary. Independent ±25 ppm/°C drift of both resistors over 75 °C from the reference temperature requires R74 above approximately 31.904 kΩ for falling and below 31.749 kΩ for rising. The intervals already fail to overlap before SENSE bias, D23 leakage and noise. A signed 100 nA shift costs approximately 3.2 mV at the board input. Measure minimum healthy J2 excitation and the loaded harness drop. Recheck a tighter externally sensed 5 V-powered supervisor or the guaranteed delivered supply when the window is known. Keep C38's programmable recovery delay. The retained R74 is `AT0402BRD0732K4L`, `C850960`, ±0.1%. [Yageo R74 spec sheet](https://yageogroup.com/component-documentation/download/specsheet/AT0402BRD0732K4L) · [JLCPCB R75 specification](https://jlcpcb.com/partdetail/YAGEO-RT0402BRD0710KL/C190095)

## Pressure signal overrange

The resistor-only trip ranges are 90.85–95.25% for 33 kΩ and 93.93–98.44% for 31.6 kΩ. The additional screen below independently applies temperature coefficient bounds of ±25 ppm/°C at R32 and ±100 ppm/°C for the other three resistors and 75 °C from the reference temperature. Offset is ±5.5 mV and the conservative input-bias magnitude is 50 nA per input, both referred through the actual corner resistance and divider gain. TI's offset test specifies a comparator supply of at least 5 V. Use this screen to reject weak candidates and characterize performance at the actual low board rail. For the 0–100 °C sensor specification this screen treats the published 1.2% full-scale error conservatively as +1.2% of excitation. The valid comparison value is 91.2% of excitation. The hard short is idealized as 100% of local excitation. The screen omits D24/D25 leakage, harness voltage differences, output loading and noise. These effects still need bounds. [TI LM2901B-Q1 datasheet, §5.7](https://www.ti.com/lit/ds/symlink/lm2901b-q1.pdf) · [Bosch PST-F 1 datasheet](https://www.bosch-motorsport.de/content/downloads/raceparts/Resources/pdf/Data%20Sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf) · [Nexperia BAT54S-Q](https://www.nexperia.com/product/BAT54S-Q)

| Excitation used in screen | 31.6 kΩ, 1% trip window | Valid full-scale margin | Ideal hard-short margin |
|---:|---:|---:|---:|
| 4.750 V | 4.355–4.788 V | +23 mV | −38 mV |
| 4.900 V | 4.494–4.938 V | +25 mV | −38 mV |
| 5.250 V | 4.816–5.289 V | +28 mV | −39 mV |

UNI-ROYAL `0402WGF3162TCE` (`C11463`) matches the fitted R76 package and ratings of 50 V, 62.5 mW and −55 to +155 °C. JLCPCB lists it as Extended. It fails the short-detection screen even with no harness loss. A next candidate is `AT0402BRD0731K6L` (`C850957`) at R76 with `RT0402BRD0710KL` (`C190095`, already used at R75) at R77. With both at ±0.1% and ±25 ppm/°C, the signed 100 °C resistor drift stress screen leaves approximately 51 mV ideal hard-short headroom at 4.75 V and 108 mV to the assumed valid full-scale signal. The sensor full-scale error assumption only applies from 0 to 100 °C. Qualify the actual valid signal and the sensor-end short across the operating range, including leakage, loading and reference drop. This candidate keeps R32/R33 and the low-pressure trip network intact. Stock allocation, fitted cost and assembly checkout price were not verified. [JLCPCB C11463](https://jlcpcb.com/partdetail/12017-0402WGF3162TCE/C11463) · [JLCPCB C850957](https://jlcpcb.com/partdetail/YAGEO-AT0402BRD0731K6L/C850957) · [JLCPCB C190095](https://jlcpcb.com/partdetail/YAGEO-RT0402BRD0710KL/C190095)

## Harness and assembly

- With the sensor disconnected, the DC input load is nominally `(R32 + R33) || (R54 + R3) = 13.33 kΩ`. A 22 kΩ bridge from J2/1 to J2/3 gives approximately 1.887 V from 5 V, equivalent to about 3.47 bar. The voltage can fall inside the acceptance window in both power modes. Capture the loaded J2/5–6 state on the current-limited fixture in both modes. Keep this residual fault explicit until an independent hardware discriminator is validated.
- The [thermal-pad via drawing](SCHEM-16-thermal-pad-vias.svg) marks sixteen Ø0.30 mm drill centers in U1/2, sixteen in U2/2 and four in U3/11. The centers of all 32 LDO drills and two U3 drills lie inside nominal top paste apertures. The other two U3 centers are at the stencil-web region. Confirm the full drill/paste overlap with the actual stencil plots. JLCPCB lists epoxy-filled and copper-capped vias in pad for this drill diameter. Compare the quote and confirm the exact drill list, finished pad surface and stencil before selecting a process. The drawing marks locations for review and does not specify a fill process. [JLCPCB via covering](https://jlcpcb.com/help/article/pcb-via-covering) · [JLCPCB fabrication capabilities](https://jlcpcb.com/capabilities/pcb-capabilities)
- D22's order line now identifies the intended super-red part with the common 0402 land pattern. Verify visibility at the existing 130 kΩ branch current (tens of microamps), since the catalog brightness is specified at 20 mA. Verify the matched order and placement preview. [Vishay LED datasheet](https://www.vishay.com/docs/82554/vlmo1500.pdf) · [JLCPCB C511370](https://jlcpcb.com/partdetail/525844-VLMS1500GS08/C511370)
- The review-only archive contains the four copper layers, masks, silk, paste, outline, plated/nonplated drills and matched BOM/CPL from the same corrected snapshot. Check first-article solder coverage and voiding after choosing the via process. Keep the final production release pending the two-mode electrical acceptance and an assembler process decision.

## KiCad verification

The exported netlists match across 102 nets and 394 pin assignments. U5 pins 4 and 7 share PRESS_CMP, and pin 5 receives R76/R77. U5 and U14 are powered from board +5V. U14 pin 6 reaches WATCHDOG_GATE through R42. The U5 open-collector outputs feed that gate through R63, R62 and R61. The gate drives Q1, which sinks the +5 V/R7/U6 LED branch. The ECU contact side remains isolated. The D22 metadata correction preserves its original electrical pins and pad assignments. ERC, zone-refilled DRC, and schematic parity each reported zero violations. No hardware acceptance results are recorded.
