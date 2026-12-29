> **Historical reference.** See the [design history](../README.md) for the original sources. Use the [current PCB guide](../../pcb/README.md) for new builds.

# SCHEM-17 · Two assemblies on one PCB

**26 December 2026 · Placement A · Regulators and supply rails routed · Thermal validation open**

Power sheet[^source-1] · [Watchdog limits](watchdog-margins.md) · Assembly matrix[^source-2] · Regulator calculator[^source-3] · [LDO layout and checks](routing-plan.md#ldos-and-power-planes) · Four-layer review[^source-4]

Use **AnalogOnly** for the first pressure and contact tests. The default assembly adds the MCU and display interface. Both use the same copper design and the same isolated contact on J2 pins 4 and 1. No MCU state, debug cable, jumper change or firmware is required to enable that path. The contact is intended to close only with valid pressure, excitation, sensor current and startup delay. It cannot establish true oil pressure in every fault condition.

**Thermal decision.** Keep the 3.3 V LDO on the protected buck. AnalogOnly avoids digital heating. Both now use a 125 °C reference and a [25.4 mA sensor limit](watchdog-margins.md#sensor-overload-setting). In the [four-layer simulation](thermal/README.md), U1 and U16 still exceed the project target under adverse Full cooling and losses. Validate actual power, noise and cooling on the bench.

## Assembly choices

| Path | AnalogOnly | Default full board |
|---|---|---|
| J1, TVS D1, reverse diode D2 → VBAT_PROT | Fit | Fit |
| U1 5 V → sensor and independent watchdog | Fit | Fit |
| U17 input eFuse → U16 5 V buck → U2 3.3 V LDO | Omit entirely | Fit |
| J2 sensor and isolated contact | Fit | Fit |
| Sheet 04 | R54, R3, D3, C9 and R72, R73, D21, C34 only | Fit except J4 |
| Sheet 05 including J3 | Omit entirely | Fit except R49 |
| R66 on the isolated side | Omit | Omit |

Retain the two passive measurement networks on sheet 04. They maintain the pressure load and the excitation divider current even without the mux and MCU. The [fault calculations](watchdog-margins.md#current-monitor-and-fault-cases) show why removing every part on that sheet changes the result. U3's open-drain fault output can stay unread. Keep sensor excitation, pressure and both contact terminals on their existing J2 pins.

Use the default KiCad 10 configuration for 176 fitted parts or select **AnalogOnly** for 96. Choose the matching one-board[^source-5] or two-board[^source-6] reduced BOM. Use the exact variant name and exclude DNP in both BOM and position exports. KiCad 10.0.8 returned the full population for an unknown variant during a negative check. Confirm the fitted count and compare against assembly-variants.csv[^source-2]. The matrix covers 179 electrical references. Fiducials and mounting holes are excluded.

## Why split after D2

U1 uses the [TI TPS7B8350-Q1](https://www.ti.com/lit/ds/symlink/tps7b83-q1.pdf#page=5) in SOT-223. It holds 5 V within ±1% DC under the stated 5.5–40 V, 0.1–150 mA and junction temperature conditions. The former ±2% part could be below the old watchdog release threshold even when regulating. C1 and C51 decouple its input. C2/C3 remain directly at its output before R1. Check C2 effective capacitance, ESR and the voltage on U1.3 relative to U1.1 at power loss. TI §8.1.3 warns that the output must stay within 0.3 V above the input. Verify the decay of both rails and add reverse protection if needed before release.

The full build keeps switching power outside the excitation and comparator feed. At 14.4 V after D2, 62 mA logic plus display, and an assumed 2 mA U2 ground current, direct battery feed into U2 would dissipate about 0.72 W. At 80 °C local air and the [onsemi 72.5 °C/W example](https://www.onsemi.com/download/data-sheet/pdf/ncv4274c-d.pdf#page=3), that means roughly 137 °C including a 5 °C allowance. With the buck, a 5.18 V input and 3.23 V output corner gives about 0.131 W in U2 and 95 °C on the same basis. These are engineering estimates. The converter has separate losses. A direct 3.3 V converter would remove U2 but change the ADC and mux supply topology. U2's low-frequency ripple rejection does not establish MHz performance.

## Digital protection and switching

- **U17** is a [TPS26624](https://www.ti.com/lit/ds/symlink/tps2662.pdf#page=4) with latch-off on overload or thermal fault. R101 at 20 kΩ sets about 332 mA nominal on the branch input. Fast-trip current can exceed this. R99/R100 at 180/12 kΩ set 19.2 V nominal overvoltage cutoff and 17.92 V nominal return. The overvoltage path can recover automatically. After an overload latch, clear the fault and power-cycle. C50 at 100 nF gives a nominal 0.487 V/ms output ramp from the 1.98 µA source and 24.6 gain. Test startup with the buck and real load.
- U17 pin 4 uses the internal SHDN bias, 2.39–3.1 V at the specified test point, above the 1.8 V rising threshold. Pin 9 is unused. R98 connects UVLO to IN through 1 MΩ per [TI §9.3.1](https://www.ti.com/lit/ds/symlink/tps2662.pdf#page=17). Route the 1 MΩ node short and clean. Keep SHDN off the battery. RTN, GND and the exposed pad use local board ground. D2 provides upstream reverse protection.
- **U16** is a [60 V, 1 MHz automatic PFM/PWM buck](https://www.ti.com/lit/ds/symlink/lmr36006.pdf#page=4). This non-automotive bench part saves $1.48 per Full board. Its pulse bursts at light load can move noise into the sensor bandwidth. There is no measured efficiency gain yet. R103/R102 give nominal enable at 7.386 V on BUCK_IN and disable near 6.726 V. The initial rising screen is 6.88–7.87 V using 1.157–1.300 V and resistor tolerances, before drift and leakage. This lets the digital load switch off ahead of U1 dropout during a slow dip. Verify actual cranking waveforms, startup, hysteresis and dips too fast for the controls.
- The 100/24.9 kΩ feedback divider sets 5.016 V nominal. The [PFM regulation figures](https://www.ti.com/lit/ds/symlink/lmr36006.pdf#page=7) and independent resistor tolerance and drift over 100 K give a 4.913–5.170 V sensitivity range. Use 5.18 V for the heat screen. Verify overshoot. C48 is the feed-forward capacitor. VIN pairs 2/1 and 10/11 each have a 220 nF local capacitor. Verify effective bulk input capacitance at bias, C46/C47 output stability and hot inductor current. Tie U16.3 to SW12 per TI. Pin 5 only feeds C45, PG is open. Measure conducted noise at R89, U13 and both comparator inputs with the converter off, running and during display steps. Check ADC excitation and pressure together. Trigger on the SW burst envelope and monitor RAW_OK and the isolated contact as the display changes.
- **L1 and capacitors.** [TI Table 1](https://www.ti.com/lit/ds/symlink/lmr36006.pdf#page=20) gives 15 µH as a starting point. The [5 V, 1 MHz design in Table 3](https://www.ti.com/lit/ds/symlink/lmr36006.pdf#page=21) uses 10 µH, 45 mΩ and 15 µF. Retain the shielded [Bourns 10 µH](https://www.bourns.com/docs/product-datasheets/srp4020ta.pdf), ±20%, 1.8 A RMS, 2.3 A saturation, with higher 243 mΩ maximum DCR. Verify both 22 µF ceramic outputs under DC bias, stability with C48, ripple, winding heat and start into load. [Fixed-frequency ripple calculation](watchdog-margins.py) gives 0.235–0.548 A peak to peak across 14.4–18.5 V, 0.85–1.15 MHz and 8–12 µH. At 62 mA expect discontinuous operation. The calculation does not predict actual burst peaks.
- **Common faults remain.** U17 limits downstream overloads. It cannot isolate a short upstream of U17 or guarantee safe output under a shorted buck switch. J1, fuse, D1, D2, supply impedance and ground are shared. Test whether a digital short collapses +5V, whether U2 overheats, and whether SWD or an I/O can backfeed an unpowered rail. Check fuse coordination and actual surge clamp voltage against U1's 42 V absolute input limit. This design has no vehicle transient qualification.

## Converter placement

The full build uses TI LMR36006BRNXR. Compare the pad map[^source-7] with [TI Figure 57](https://www.ti.com/lit/ds/symlink/lmr36006.pdf#page=38) and [§11.1](https://www.ti.com/lit/ds/symlink/lmr36006.pdf#page=36), revision SNVSB48C. The board and figure both show pin 1 at upper left. Measurements below are straight distances between KiCad pad centers.

Converter components and pads in board orientation, colored by net[^source-7]

| TI layout feature | Placement A | [First routing pass](routing-plan.md#input-and-buck-routing) |
|---|---|---|
| Two input loops | C42 and C43 (220 nF) flank U16 inside C40 and C41 (4.7 µF). Each VIN pad is 1.83 mm from its capacitor and each PGND pad 1.79 mm. | Both loops close on F.Cu, with five ground vias per bank. A 1.40 mm straight section on In2 links the two VIN feeds. |
| SW and output | U16.12 faces L1.1 at 2.86 mm. C46 and C47 sit on opposite sides of L1, with their output pads 4.25 mm each from L1.2. The farther pad was 7.50 mm away. | A 0.72 mm wide section joins pin 12 toward L1.1. SW stays on top. C46 and C47 share the output bar and return directly to the adjacent PGND areas. |
| Bootstrap | C44.1 faces U16.3 at 1.74 mm. C44.2 is 2.11 mm from BOOT pin 4. | Pin 12 joins pin 3 and C44.1 on top as shown in [TI pin functions](https://www.ti.com/lit/ds/symlink/lmr36006.pdf#page=4). BOOT escapes at 0.25 mm and widens to 0.35 mm. |
| VCC and AGND | Turning C45 brings its return from 3.75 to 2.64 mm from pin 6. The VCC side moves from 2.62 to 2.77 mm from pin 5. | Pin 5 escapes at 0.25 mm and widens to 0.40 mm. C45 and R97 share the local AGND return. AGND and both PGND regions connect to solid In1. |
| Feedback | R97 sits 1.10 mm from AGND and 1.20 mm from FB. R96 and C48 have their FB pads toward U16. R102/R103 stay at EN. | A separate sense via at C47 leads around the right end of the VIN strap on B.Cu over In2 ground. R96.1 and C48.1 receive the sample. The divider output stays local to U16.7. |

**Differences from the example.** The schematic uses two 22 µF output capacitors where TI draws four. The extra enable divider and feed-forward capacitor put the sense ends of R96 and C48 toward the bottom. U17.10 to C40.2 increased from 2.46 to 3.88 mm to make the two input banks symmetric. Check biased capacitance, closed-loop response and emissions on the assembled board.

**Stackup remains open.** [TI §11.1.1](https://www.ti.com/lit/ds/symlink/lmr36006.pdf#page=37) calls for 2/1/1/2 oz copper. The selected 0.8 mm board has 35/15.2/15.2/35 µm copper, thinner on every layer. The [heavier copper comparison](thermal/README.md#what-changes-the-result) still gave a 128 °C buck junction in the adverse case. Keep the selected stackup for investigation. Verify finished thickness, heat spreading, EMI and ripple before release.

## Land patterns and review

The project library includes [U1 DCY0004A](https://www.ti.com/lit/ds/symlink/tps7b83-q1.pdf#page=28) with a windowed grounding tab and [U16 RNX0012C](https://www.ti.com/lit/ds/symlink/lmr36006-q1.pdf#page=50) with split switch-pad paste as drawn for the previous Q1 part. The catalog part lists [RNX0012A](https://www.ti.com/lit/ds/symlink/lmr36006.pdf#page=47) and [RNX0012B](https://www.ti.com/lit/ds/symlink/lmr36006.pdf#page=50) with the same 0.60 × 0.25 mm lead lands and 0.25 × 1.825 mm switch land. U16 keeps the 0.05 mm copper corner radii. Its mask expansion increases from 0.05 to 0.07 mm per side for the RNX0012B minimum. The narrowest nominal dam is 0.25 − 2 × 0.07 = 0.11 mm against [JLCPCB’s 0.10 mm green 1 oz capability](https://jlcpcb.com/capabilities/pcb-capabilities). Gerbers exported before and after the part changes match on all four copper layers and front paste after excluding timestamps. Only three front mask aperture definitions changed, for U16. Confirm shipped package revision, mask registration and paste with the fabricator before cutting a stencil. The RNX0012C 3D model is illustrative. Minimum copper gap is 0.25 mm. **U16 pad 12 is switched copper. Keep it small and clear of ground vias.** The vendor examples for these packages use different stencil thicknesses. Agree the common process and inspect underside joints before assembly. U17 reuses U3's DRC footprint. L1 follows the [Bourns recommended lands](https://www.bourns.com/docs/Product-Datasheets/SRP4020TA.pdf). Its 3D model is absent. The 1206 and 1210 MLCC footprints use [Murata reflow spacing](https://search.murata.co.jp/Ceramy/image/img/A01X/G101/ENG/GRM31CZ72A475KE11-01.pdf#page=26). Verify actual paste release, capacitor stress and assembled height.

Keep the factory warning independent. Validate the [voltage and current budgets](watchdog-margins.md), pressure window and real sensor behavior on a current-limited fixture with a dummy receiver. In particular, a powered sensor with an open pressure wire and a resistive bridge can still assert a false healthy contact. Retain independent pressure detection if that fault cannot be excluded. Verify the BGB receiver polarity, current and diagnostics separately.

[^source-1]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/01-power.kicad_sch`
[^source-2]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/assembly-variants.csv`
[^source-3]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/ldo-budget.html`
[^source-4]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/ldo-routing.svg`
[^source-5]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/analog-only/bom.csv`
[^source-6]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/analog-only/bom-2.csv`
[^source-7]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/buck-placement.svg`
