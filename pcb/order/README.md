# OIL LINK rev.1.0.1 · SCHEM-18 · Bench Rev J · Ordering guide

**28 December 2026 · Five bare boards, two FULL prototypes with connectors, one white OLED.** No stencil or assembly service. See the [supplier totals](rev-j.md#order-status). Nothing ordered or paid.

1. **Hold the previous JLCPCB job.** It contains rev.1.0.0. After explicit approval, replace it with the local `JLCPCB-Gerbers.zip` for rev.1.0.1. Check for one LED row along the bottom, LCD at the right edge and the pulse drop, OIL LINK rev.1.0.1, 2026-12 and Manczak below it. Keep production file confirmation manual and recheck EuroPacket DDP.
2. **DigiKey** — For an empty cart, use the [complete import](FULL-x2-with-harness-DigiKey-import.csv) once. Expect 72 lines and 530 pieces, including three U16s. If the [62-line base](FULL-x2-DigiKey-import.csv) is already present, add only the [10 harness lines](Harness-DigiKey-import.csv). Never add either file to a complete cart. Review [alternatives](FULL-x2-shopping.csv), especially the LED lands.
3. **TME** — One [white 1.54″ Raystar](https://www.tme.eu/pl/details/rea012864aewap3n0/wyswietlacze-oled-graficzne/raystar-optronics/rea012864aewap3n0000/), code `REA012864AEWAP3N0`. Keep Pocztex Kurier and prepayment to avoid the collection fee. Verify stock and total before purchase.
4. Fit J1–J3 on both FULL boards. Follow the [wiring map](../docs/wiring.md) and support the cables separately. J2.1 is the isolated return. Never link it to J2.6. Test the [OLED supply](../docs/bench-checks.md#full-supply-and-adc-checks) before setting contrast. The owner has the sensor plug. Wire and crimp tools are separate.

## Population and alternatives

The alternatives below omit all headers and cable parts. The one and two FULL imports include spares. Other base imports use fitted demand only.

| Build | Fit without headers | Part numbers | Placement detail |
|---|---:|---|---|
| One FULL | 165 | [Import](FULL-x1-DigiKey-import.csv) | [Priced list](FULL-x1-shopping.csv) |
| One FALLBACK | 96 | [Import](FALLBACK-x1-DigiKey-import.csv) | [List](FALLBACK-x1-shopping.csv) |
| One of each | 261 | [Import](Mixed-DigiKey-import.csv) | [List](Mixed-shopping.csv) |
| Two FULL | 330 | [Import](FULL-x2-DigiKey-import.csv) | [Priced list](FULL-x2-shopping.csv) |
| Two FALLBACK | 192 | [Import](FALLBACK-x2-DigiKey-import.csv) | [List](FALLBACK-x2-shopping.csv) |

Both variants require R1, R34, R37 and **all six R126–R131 fault links**. A missing fault link can permit false closure. FULL requires F2, R16 and R38. Start the analog tests with F2 and R16 off. Fit F2 first and leave R16 off during the initial [converter tests](../docs/bench-checks.md#full-supply-and-adc-checks). Keep J4 as bare programming pads. Leave R49, R66, R111, R133, R136 and R137 empty. Inspect F2 and R136 for accidental bridges. See the [common component grades](FALLBACK-grades.csv) before substitutions.

## JLCPCB settings

Request production file confirmation and disable automatic confirmation. Check the stack, connector labels, drill preview and isolation area before release. Several connector legends use 0.8 mm lettering and 0.12 mm strokes, below [JLCPCB’s listed silkscreen dimensions](https://jlcpcb.com/capabilities/pcb-capabilities). Use the wiring map for pin numbers.

| Item | Selection |
|---|---|
| PCB | Single design, four-layer FR-4, 70 × 52 mm, 0.8 mm finished thickness. Order five. No assembly or panelization. |
| Copper | 1 oz outer, 0.5 oz inner. L1 GTL front, L2 G1 ground, L3 G2 supplies, L4 GBL rear. Keep the two inner files in this order. Check the [offered stackup](https://jlcpcb.com/impedance) before approval. |
| Surfaces | Green mask, white legends both sides. OSP for low cost and prompt assembly. ENIG is an option if storing boards for later. Keep the order number away from pads, fiducials and connector legends. Request [mask bridges](https://jlcpcb.com/help/article/instructions-for-ordering) between fine-pitch pads. |
| Drilling | Plated Excellon in mm. 322 × 0.30 mm vias, 5 × 1.10 mm J4 holes and 4 × 2.70 mm grounded mounting holes. The NPTH export was empty. |
| Via covering | Use the quoted via plugging option. Check its CAM preview and cost. Preserve all J4 and mounting holes. No via drills overlap solder openings. See [JLCPCB covering options](https://jlcpcb.com/help/article/pcb-via-covering). |

## Assembly

Use the [harness map](../docs/wiring.md) and [U16 layout review](../docs/buck-layout.md) with the assembly maps.

| Build | Top map | Fitted parts per board | KiCad positions, mm |
|---|---|---:|---|
| FULL | [FULL map](FULL-assembly.svg) | [168 parts](FULL-BOM.csv) | [FULL CSV](FULL-positions.csv) |
| FALLBACK | [FALLBACK map](FALLBACK-assembly.svg) | [98 parts](FALLBACK-BOM.csv) | [FALLBACK CSV](FALLBACK-positions.csv) |

The maps and position files include the fitted headers. Use the top view with J1 at upper left. Check pin 1 and polarity against the actual tape. For manual paste application inspect the UFQFPN and U3 thermal pads, maintain windowing and control paste volume. Verify the reflow method and inspect hidden joints before powering. Direct solder tails need mechanical support outside the solder joint.

## LED placement and polarity

The table lists the LEDs from left to right along the bottom edge, on 7 mm centres. The white bar marks **pad 1, cathode**. Check each tape against the part drawing. D31 faces the opposite way to D27–D30. In the top view with J1 upper left, the four green cathodes point right and the red cathode points left.

| Mark | Part | Fit | Indication |
|---|---|---|---|
| OPEN | D31 red | Both | The board commands the ECU switch open while 5 V is present |
| 12V | D27 green | Both | Protected ignition input after D2 |
| 5V | D28 green | Both | Main analog supply after R1 |
| 3V3 | D29 green | FULL | Digital rail after R16 |
| DBG | D30 green | FULL | Firmware drives PB5 high |

**OPEN cannot confirm contact position or cable continuity.** See the [indicator checks](../docs/bench-checks.md#indicator-checks). The LEDs have an 85 °C operating ceiling and no verified automotive qualification.

## Final checks

Confirm four copper layers, two masks, two legends, one closed edge profile and one plated drill file with 331 hits. Recheck the supplier preview for the layer order, plugs, mask webs and small text. Use a protected bench supply and isolated receiver. Verify low pressure, overrange, lost power, missing sensor, both gates and delayed restart before attaching the display.

**Bench release only.** Start with FALLBACK on a current-limited fixture and an isolated receiver simulator. Test low pressure, power loss, open wires and restart before connecting a real sensor. A plausible wrong voltage on the single signal can still indicate healthy pressure. The [TPS3702 SENSE pin](https://www.ti.com/lit/ds/symlink/tps3702.pdf#page=4) has a 7 V absolute maximum. The board lacks protection against sustained battery contact on the sensor feed. Keep that fault off the prototype. Receiver compatibility, thermal performance, harness drop and vehicle transients remain unverified. Supplier CAM approval and physical tests are outstanding.
