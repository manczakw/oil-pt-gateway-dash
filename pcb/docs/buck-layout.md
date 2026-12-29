# SCHEM-18 Bench Rev J · Fixed 3.3 V supply

**28 December 2026 · rev.1.0.1 · FULL only.** Follow [power sheet 2](../01-input-and-regulators.kicad_sch) from the F2 resettable fuse through U16 and L1 to R16. The 5 V watchdog operates separately. FALLBACK omits this entire branch.

The plots show the saved rev.1.0.1 fills after moving the rail indicators away from F2. U16, its input and output networks and its feedback path retain their positions.

## Check the board against TI’s example

[TI §11 and Figure 27](https://www.ti.com/lit/ds/symlink/tps560430.pdf#page=22) guide placement and return paths. The diagram shows an adjustable divider. For the fixed X3F, [TI reference design TIDA-010081, U21 on page 4](https://www.ti.com/lit/df/tidm325a/tidm325a.pdf#page=4) connects FB directly after the inductor. Here pin 3 senses C46 on the converter side of R16, so opening the link keeps feedback intact.

Both views show Rev J converter copper looking down from the component side. Dimensions below are pad center distances unless noted. On FULL, F2 connects the protected feed to the blue VIN bus.

![Front copper. VIN enters pin 5 from the right. SW leaves pin 6 directly for L1.](images/buck-copper.png)

- **Land pattern** — Six DBV0006A lands, 1.10 × 0.60 mm on 0.95 mm pitch with 2.60 mm between rows. The corner radius is 0.05 mm. The mask expands 0.025 mm per side. Inspect the pin 1 dot near CB.
- **Input** — Local 100 nF C42 sits 2.08 mm from VIN. C40/C41 share the adjacent supply pour. Two via pairs join the F2 and U16 ends of the In2.Cu input bus. Each end has a local top ground return to the planes. The In2.Cu bus retains a 1 mm path between via pairs. The front pour retains a 1 mm path from F2 pad 2 to each input via.
- **Switching loop** — Pin 6 to L1 is 3.15 mm with continuous front copper and no switch via. C44 spans CB to SW, within 1.67 mm of both pins. Top ground below and beside U16 connects the closest bypass and output returns to pin 2. Ground vias under the body and beside the capacitors connect to the In1.Cu reference and rear copper.
- **Output** — L1, C46, C47, C56 and C57 share a front pour with a checked 1.5 mm corridor. C6 provides bulk capacitance by R16. After the link two vias feed the digital distribution plane. U4, U8 and U10 share this rail. The [local bypass pair at U4.3](https://www.st.com/resource/en/datasheet/stm32g031g8.pdf#page=44) is C21 (100 nF) and C24 (10 µF nominal, check effective value at bias).

![Rear feedback route from C46 to FB, on the quiet side of the package.](images/buck-feedback.png)

The 0.20 mm sense trace uses two vias and 9.50 mm of rear copper. It stays west of L1 and SW. The In2.Cu ground below the trace was checked at 0.01 mm intervals along the center and both edges except the clearance at each transition. The adjacent input bus stays outside this path. These geometry checks cannot establish ripple, thermal margin or immunity to interference.

## Supply calculations

U16 is the [TPS560430X3FDBVR](https://www.ti.com/lit/ds/symlink/tps560430.pdf#page=3), fixed 3.3 V, 1.1 MHz forced PWM, 4–36 V input, 600 mA. Check the **N3XF** marking. [TI’s fixed FB limits](https://www.ti.com/lit/ds/symlink/tps560430.pdf#page=5) are 3.25–3.35 V over −40 to +125 °C junction temperature. Pin 3 senses the positive output bank before R16. The divider in §8.3.2 applies to the adjustable versions. C44 is [100 nF, 50 V X7R](https://media.digikey.com/pdf/Data%20Sheets/Samsung%20PDFs/CL05B104KB54PNC_Spec.pdf) from CB to SW. C40/C41 give 9.4 µF nominal at VIN and C42 uses the same [100 nF, 100 V X7R](https://product.tdk.com/en/search/capacitor/ceramic/mlcc/info?part_no=C2012X7R2A104K125AA) as C49. Check [effective input capacitance against TI’s 2.2 µF recommendation](https://www.ti.com/lit/ds/symlink/tps560430.pdf#page=19).

[Eaton F2](https://www.eaton.com/content/dam/eaton/products/electronic-components/resources/data-sheet/eaton-ptsa1206-automotive-surface-mount-resettable-fuse-data-sheet-elx1049-en.pdf#page=2) feeds the buck directly. Lifting F2 isolates C40–C42, the U16 enable divider and the converter. C49 stays upstream on VBAT_PROT. At an estimated 22.4 mA with 12 V at VIN, a 5 Ω post-trip PTC at room temperature would drop 112 mV. Check actual startup current, operating voltage, thermal derating and recovery. The [bench sequence](bench-checks.md#full-supply-and-adc-checks) starts with R16 open.

The static screen in tools/supply_check.py uses independent initial tolerance and drift over 100 K for R102 and R103. At BUCK_IN, nominal enable and disable are 7.38 V and 6.60 V. The ranges are 6.45–8.34 V and 5.57–7.48 V with an assumed ±200 nA leakage at the crossings. TI specifies 200 nA at EN = 3.3 V. Check cranking dropout including D2 and the PTC. [U16 provides current limiting, hiccup, soft start and thermal shutdown](https://www.ti.com/lit/ds/symlink/tps560430.pdf#page=13). F2 adds no voltage cutoff, active inrush control, reverse-current blocking or latch. An output overvoltage fault can damage the digital loads.

[TI equations 8–12](https://www.ti.com/lit/ds/symlink/tps560430.pdf#page=17) give 231 mA peak-to-peak through [L1](https://www.bourns.com/docs/product-datasheets/srp4020ta.pdf) at 14.4 V at U16, 38.5% of rated load. Screening the buck alone at its 36 V operating ceiling, 3.35 V out, 8 µH and 935 kHz gives 406 mA ripple. With a 62 mA load the peak is 265 mA against an 800 mA minimum peak limit. L1 is rated 1.8 A RMS, 2.3 A saturation. The five 10 µF parts before R16 give 0.53 mV nominal capacitive ripple alone. An illustrative 50 mA step with a 50 mV target at 935 kHz needs 4.28 µF effective under TI’s eight-cycle estimate. Measure bias derating, startup, stability, overshoot, ADC noise and heat. This calculation omits parasitics, ESR and transient behavior. Do not apply 36 V to the board.

D29 and D30 each draw an estimated 1.59 mA with PB5 high, assuming 3.3 V, a 2.0 V forward drop and negligible driver loss. With a 12 mA MCU assumption and 50 mA display allowance, this gives 65.17 mA and about 268 mA peak in the high-ripple case. This earlier 50 mA allowance does not bound the white OLED. Substituting its 60 mA typical and 120 mA maximum data at 3.0 V and 50% lit gives illustrative totals of 75 and 135 mA before U10 limiting. Measure the actual load at 3.3 V, rail ripple at C21 and [ADC noise during display activity](bench-checks.md#full-supply-and-adc-checks).

Follow the [bench sequence](bench-checks.md) before fitting R16 or attaching an OLED. No hardware measurements or vehicle qualification are included.
