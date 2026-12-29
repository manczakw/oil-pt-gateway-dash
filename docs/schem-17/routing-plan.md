> **Historical reference.** See the [design history](../README.md) for the original sources. Use the [current PCB guide](../../pcb/README.md) for new builds.

# SCHEM-17 routing plan

**26 December 2026 · Placement A · Fully routed · 0 opens**

Sensor feed and monitor[^source-1] · Regulators and planes[^source-2] · Input and converter[^source-3] · 119 net names and pad lists[^source-4] · Regulator calculator[^source-5] · [Watchdog margins](watchdog-margins.md) · Assembly options[^source-6]

## Ground pours and stitching

**26 December 2026 · Placement A.** After routing at `56d6d84`, the owner authorized adding useful ground copper and stitching, then simulating both populations. Review the current four layers[^source-7]. This revision keeps all 943 tracks, previous vias, the power and sense routes, all footprints and the isolated switch boundary intact.

- A continuous rear ground pour replaces the three overlapping rear ground regions. It connects both regulator spreaders and the buck return. The main rear region ties into In1 at 205 ground vias. Smaller regions have their own ground connections. On the front, broad areas near the input, indicators, mounting holes and display benefit from extra copper. A trial blanket fill left fragments or acute notches near the analog parts. The front infill therefore stays outside the buck network and most of the analog section. The ECU side stays clear on every layer.
- All **53 added vias** have 0.55 mm copper and a 0.30 mm drill. Each joins front and rear ground to In1. The minimum annulus-to-land clearance among them is 0.50 mm. The ground count is 218 out of 329 vias. Merging filled polygons, pads, tracks and annuli by layer and subtracting ground drills gave **532 → 1,134 mm²** of ground on the front and **880 → 2,767 mm²** on the rear.
- KiCad 10.0.8 gave zero ERC, saved and refilled DRC, open and parity findings. Both populations, the power, sensor, plane and corner checks passed. The board has 45 named pours. The copper Gerber comparison matched all 943 traces, all via flashes and the outlines of the 57 filled regions. No routing arcs or teardrops. The earlier checkpoints below retain their original counts.

## Thermal review

**Step 8 · 26 December 2026.** The owner requested both population simulations after the ground work. [Model and evidence](thermal/README.md) · [Maps](thermal/heat.png) · [Results](thermal/results.csv). The 16 V reference comparison supports keeping the extra ground. It reduces U1 and U16 by about 1.7 °C each on Full. The following estimates include the new reference, bias current, buck voltage allowance and heat paths. Copper is unchanged.

| Node | Modeled result at 80 °C ambient | Remaining work |
|---|---|---|
| U13, ANALOG_CLAMP_2V5 | 95.5 °C Full and 89.6 °C AnalogOnly with reference cooling. The new reference covers 125 °C. | Check bias, drift, fault thresholds and clamp injection. |
| U1, +5V | 108.3 °C Full and 102.9 °C AnalogOnly at 30.7 mA with reference cooling. Adverse Full reaches 126.5 °C. | Measure current and tab temperature. Test the reduced U3 limit. |
| U16, DIGITAL_5V | 105.7 °C with reference cooling, 134.5 °C adverse. | Verify heat paths, PFM losses, ripple and local temperature. |
| U2, +3V3 | 94.0 °C with reference cooling, 110.9 °C adverse. | Check ground current and maximum OLED load against the 120 °C planning threshold. |

Check [U16 mask and paste](split-supply.md#land-patterns-and-review) against the shipped package. Enclosure performance, transient behavior, EMI and hardware validation remain open.

## Completed routing

**26 December 2026 · Placement A.** The owner approved completing the board after sensor routing. The watchdog checkpoint at `04730c1` closed 99 connections and the remaining work closed 90. All 186 footprints and 11 anchor locks stayed in place. The schematic, design rules, BOM and positions are unchanged. Before the ground pass the board contained 943 locked straight segments, 276 locked mechanical vias and 44 named copper pours.

View the four layers and circuit details[^source-7] · [Watchdog and isolated output](#watchdog-and-isolated-output) · [Startup limits](watchdog-margins.md#routed-copper-estimate)

### Copper and signal paths

- **J2.3** has two paths on the same net. The broad R37 pour delivers current. A separate 0.30 mm pickup at the land feeds supervision, voltage measurement and small bias loads. **J2.6** carries the sensor return. Measure at the Bosch terminals as well, since the pickup cannot detect connector and cable loss.
- The U5 inputs and all five SPI lines run on the front over the In1 ground plane. The display bus stays on the right, outside the pressure and current circuits. Each signal runs from U4 through its series resistor and ESD pad to J3 without a branch or via. SWD clocks stay on the front. J4.4 uses its plated hole for reset. The MCU uses 0.15 mm escapes at NRST and MOSI, then 0.20 mm signal routing. See [ST AN5096](https://www.st.com/resource/en/application_note/an5096-getting-started-with-stm32g0-series-hardware-development-stmicroelectronics.pdf#page=25).
- The pressure and NTC dividers cross to U8 on the back over analog 5 V. The four switched channels run on the back over 3.3 V to the resistors next to U4. This separates them from SPI and keeps them clear of the buck. The In2 islands extend beneath those routes and J4 reset. In AnalogOnly the digital rail is unpowered. Check pickup and ground shifts with the digital section absent, off and active.
- R48 and its return stay local to U10. The display path uses 0.50 mm from U10.5, 0.60 mm from R38 through the local capacitors to D10 and 0.50 mm into J3.2. See [TI TPS22950-Q1, §9.4](https://www.ti.com/lit/ds/symlink/tps22950-q1.pdf#page=14). The R18 battery sample uses 0.30 mm on In2 and the front. The 0.20 mm line after R39 runs along the upper edge on In2 to avoid running across the amplifier inputs. It trims the U1 inner spreader to 97.13 mm². The front tab areas still measure 66.05 and 126.55 mm² after drill deductions.
- **Keep traces straight with 45° bends, without teardrops.** Pad, via and track teardrop options are disabled. Keep component land shapes and round via annuli as specified. [TI’s ESD guide](https://www.ti.com/lit/ds/symlink/tpd2e2u06-q1.pdf#page=12) prefers radiused turns. This board uses the requested straight segments, with short connector runs, local clamp returns and no SPI stubs. The [TMUX1511 layout examples](https://www.ti.com/lit/ds/symlink/tmux1511.pdf#page=27) also illustrate corner effects. Measure signal integrity and test ESD on hardware.

### Checks on the saved board

Run `verify-builds.py` with KiCad CLI available. Run the four routing scripts with KiCad 10’s Python `pcbnew` module after saving a refill. Historical figures and illustrations below refer to the named checkpoints.

| Check | Result on the completed layout |
|---|---|
| KiCad 10.0.8 ERC and DRC with schematic parity | Zero ERC violations. Zero PCB violations, open connections or parity issues on saved copper and after an independent refill. Both assembly options passed, with 176 and 96 fitted parts. |
| [Connectivity and returns](verify-routing.py) | 105 connected nets and 14 deliberate no-connects. All 485 schematic pin assignments match, plus four grounded mounts. The four contact nets remain inside the top-side boundary. Five SPI paths pass through D10–D12. The reference check sampled centers and edges at intervals up to 0.01 mm, skipping local antipads for the same net. |
| [Power](verify-power-routing.py) and [sensor](verify-sensor-routing.py) | Supply corridors, regulator returns, shunt and sensor paths passed. The two 0.20 mm Kelvin traces now enter the pad centers horizontally with two 45° bends each. Lengths remain 1.9968 mm each. Both checks follow all three segments and reject branching. |
| [Inside corners](verify-corners.py) | A KiCad polygon union of tracks, pads, via rings and saved pours found no acute notches at 0.05 or 0.10 mm probe radius. Checked on all four layers. The earlier straight-trace trial triggered this check. The scan tests exposed inside angles below 89.95° at those scales. Smaller features and actual etch tolerances still need fabricator review. |
| Temporary copper Gerbers | Matched segment endpoints and widths, circular via flashes and filled polygon edges to the board. F.Cu, In1, In2 and B.Cu respectively have 770, 0, 18 and 155 linear segments. No circular interpolation was present. Generate fresh production files after approval. |

**Next review.** Revisit the loaded U14 startup allowance, false pressure from a powered open lead and thermal margins using real loads and the enclosure. Use a current-limited bench and an isolated receiver simulator. Keep independent oil-pressure warning active.

## Watchdog and isolated output

**Step 7b · Fourth block, 26 December 2026.** The owner accepted the sensor routing at `da912a5`, requested the hardware watchdog and contact pair, then authorized routing the rest of the placement board in the same pass. The checkpoint adds 338 locked segments and 55 through vias. All 479 previous copper definitions remain unchanged. The saved copper and a fresh refill both gave 0 rule violations, 0 schematic mismatches and **189 → 90 opens**. ERC and both assembly options passed.

- The wide path to J2.3 supplies the Bosch sensor. Its narrow pickup trace senses **voltage** at the land and feeds small local loads. The electrical return for the sensor is J2.6. A separate pickup removes the feed drop from the sampling point. Cable and plug losses still require a sensor-end measurement.
- J2.2 and J2.5 pass through D6.1 and D6.2 before their branches. D6 has its own ground via. See [Nexperia PESD2CAN, page 7](https://assets.nexperia.com/documents/data-sheet/PESD2CAN.pdf#page=7). The pressure feed steps to the back under analog 5 V and returns to the front beside R32. Keep SPI and SWD out of this corridor.
- All comparator inputs after the local dividers and filters stay on F.Cu over In1. Following [TI LM2901B-Q1 layout guidance](https://www.ti.com/lit/ds/symlink/lm2901b-q1.pdf#page=18), the outputs escape toward the R61–R63 row. Avoid parallel runs beside the inverting inputs. The earlier C32 supply loop, [U14 bypass and timing connections](https://www.ti.com/lit/ds/symlink/tps3890.pdf#page=17) stay in place. U13 feeds the clamp network separately from R92. The rear reference branches sit over the 5 V or 3.3 V island as checked by [the sensor script](verify-sensor-routing.py). Check coupled noise in both builds.
- RAW_OK drives Q4 and the U14 manual reset. The delayed output through R42 drives Q1 and Q2. Both Q1 and Q4 must conduct for the U6 LED. The board-side LED path stays on top, outside the contact area. D22 shows the delayed gate state. It cannot confirm contact current or actual oil pressure.
- Two 0.75 mm tracks run from J2.4 and J2.1 to [D5](https://www.bourns.com/docs/product-datasheets/smbj-q.pdf#page=2) before the 0.30 mm continuations to [Q3](https://www.infineon.com/part/BSS159N) and [U6](https://www.vishay.com/docs/84433/voma617a.pdf). The four contact nets use only top tracks, with no vias or fills inside the exclusion. R66 stays unpopulated. The board's 0.75 mm separation rule is functional. The optocoupler's package isolation rating does not apply across J2 or the assembled board.

**Pending tests.** Verify switch polarity, contact voltage and current with a dummy receiver first. Scope the pressure comparator and both gates through startup, cranking dips, signal faults, ADC sampling, active display transfers and digital power loss. Keep independent warning active. See the [fault matrix and brownout limits](watchdog-margins.md).

## Sensor power and current monitoring

**Step 7b · Third block accepted at `da912a5`, 26 December 2026.** The owner accepted the LDO and distribution pass at `12f639a` and requested the sensor supply and current monitor. The scripted pass added 130 locked segments, 37 through vias, eight named fills and 64 KiCad teardrops. All 304 earlier locked copper definitions, both projects' schematics and the placement are unchanged.

R89 and the eFuse, connector pickup, comparator and supervisor, with all four copper layers[^source-1]

| Section | Saved layout and design rationale |
|---|---|
| R89 and U15 | Following [TI INA180 §9.4 and Figure 9-7](https://www.ti.com/lit/ds/symlink/ina180.pdf#page=27), each 0.20 mm Kelvin trace runs **1.9968 mm** on F.Cu from its own shunt pad to the amplifier. Neither carries load current. IN+ is upstream at R89.2 and IN− downstream at R89.1. U15.5 and C39 (100 nF) stay upstream. |
| U3 and R37 | Following [TI TPS26625 §12.1](https://www.ti.com/lit/ds/symlink/tps2662.pdf#page=35), C4 and C5 (1 µF nominal each) connect directly to IN and OUT with 1.53 and 1.75 mm center distances. The 17.27 mm² front RTN fill joins pins 5, 6, the exposed pad, R85 and both returns, with seven ground vias outside the lands. The design relies on D2 for reverse input protection. The common RTN arrangement gives U3 no separate reverse-battery credit. R34/R85 set ILIM, C28 sets the ramp, and the two pin escapes are 1.97 and 2.39 mm on top. |
| Connector | The load stays on F.Cu through **R89 → U3 → R37 → C8 → D7 → J2.3**. The C8 and D7 lands sit directly in the feed. J2.6 has three immediate ground vias. D7 and C8 have separate local returns with four and three vias. [Nexperia PESD2CAN](https://assets.nexperia.com/documents/data-sheet/PESD2CAN.pdf#page=7) informs the short clamp path. Verify actual sensor-line transients on the bench. D7.2 stays unused. |
| Current detection | The 20.85 mm I_MON output stays on top over In1. R90/R91 and R92/R93 generate I_SENSE and I_MIN next to [U5 pins 11 and 10](https://www.ti.com/lit/ds/symlink/lm2901b-q1.pdf#page=18). D20 and R71 bias [U13](https://www.ti.com/lit/ds/symlink/lm4050-n.pdf#page=22). Pin 3 ties to its anode locally. The R92 reference crosses the R91 ground return on a 4.22 mm rear section over the 3.3 V island. Check noise with the digital rail on and off. |
| Voltage supervision | A separate 0.30 mm pickup at the **J2.3 solder land** feeds R110/R74 and the other board-side samples. It excludes cable and contact losses from the measurement. R75 and D23.3 connect to [U14 SENSE](https://www.ti.com/lit/ds/symlink/tps3890.pdf#page=17). C38 connects directly to CT, and RESET reaches R42.1. All 11 +5V_SENSOR pads connect, including R46.2. The eFuse fault line reaches R58 and R23.2. |

**Routing choices.** The short load paths use solid pours. Eroding the saved fills confirmed 0.50 mm continuous corridors inside both U3 paths and 0.59 mm at the R37 output, widening to at least 1.00 mm toward J2. These checks exclude the final pad tapers. The [DC calculation](watchdog-margins.md#routed-copper-estimate) includes them. At 110 mA, above twice the nominal 25.4 mA setting, the three new load sections dissipate about 0.20 mW combined under the higher resistance assumption. This screen does not qualify fault heating.

Compared with the plan, low-current branches use 0.20–0.30 mm tracks, including rear runs over continuous In2 copper. A small In2 island carries the R78 sample across the gap between the rails to leave U8.1 and R2 accessible. The sensor indicator changes layers beside J4. Preserve the passage to R40/R83 when refilling there. The ground and two main supply fills each remain connected. Never run clocks alongside I_MON or the divider inputs.

**Verification.** KiCad 10.0.8 gave zero ERC, routing and parity violations, with **248 → 189 opens** including a separate refill. Both assembly options passed. All 186 footprints, 11 anchor locks, 119 net names, 485 pin memberships, BOM and position exports match the baseline.

Run the [sensor checker](verify-sensor-routing.py) and [power checker](verify-power-routing.py) with KiCad 10's Python `pcbnew` module after saving filled zones. The sensor check covers 17 complete nets, 22 ground connections, the local reference, both Kelvin leads, the named load pours and 68,715 reference samples along tracks. It skips only the local via transition on the sampled net. Temporary cuts at U15.4, the J2 feed and R90.2 each failed the expected check. The closest new via annulus to a solder land has 0.215 mm clearance at C4/C5. These are geometric checks. Validate return impedance, surge behavior and startup under load.

The [watchdog pass](#watchdog-and-isolated-output) completes the pressure, clamp, comparator, gate and isolated contact paths.

## LDOs and power planes

**Step 7b · Second block accepted at `12f639a`.** On 26 December the owner accepted the input and buck pass at `af3805e` and requested both LDOs, thermal copper and rail distribution. This pass adds 65 locked segments, 73 through vias and 12 named pours using the same scripted routing workflow. The earlier locked tracks, vias and zone outlines stay in place. KiCad refilled shared copper and regenerated teardrops.

Regulator returns, thermal vias, 5 V and 3.3 V islands, system ground and underside heat spreaders[^source-2]

### Regulator layout

| Circuit | Routing and manufacturer guidance |
|---|---|
| U1 · 5 V for sensor and watchdog | Followed [TI TPS7B83-Q1 §10 and Figure 10-1](https://www.ti.com/lit/ds/symlink/tps7b83-q1.pdf#page=21). C1 and C2/C3 connect directly on top. Their separate front returns meet at pin 2, which joins the ground tab. In1 stays continuous for the whole board. The input return also has its existing ground vias, so the two returns share ground beyond pin 2. This adapts TI’s optional noise optimization. |
| U2 · 3.3 V for logic and display | C10 bypasses pin 1. C6 and C17 sit on pin 3 before R16. Both returns use wide front copper back to the grounded DPAK tab. See [onsemi pin functions](https://www.onsemi.com/download/data-sheet/pdf/ncv4274c-d.pdf#page=2), [Figure 2](https://www.onsemi.com/download/data-sheet/pdf/ncv4274c-d.pdf#page=4) and [DPAK spreader data](https://www.onsemi.com/download/data-sheet/pdf/ncv4274c-d.pdf#page=10). |
| Thermal copper | The U1 tab and pin zone has **66.05 mm²** of front copper after drill deductions, excluding the separate capacitor returns and D1. It contains 18 new vias and one existing ground via. The U2 tab and return zone has **126.55 mm²** and 24 new vias. Both tabs connect to In1, local In2 ground and back spreaders. All 42 new thermal vias use 0.60/0.30 mm copper/drill outside the solder lands. The nearest new via ring anywhere on the board is 0.225 mm from a pad. |

### Distribution and checks

- **5 V** reaches 15 pads through R1. R89.2 has a direct 0.50 mm feed from R1.2 and a separate 0.20 mm sense connection to U15.3. U15.5 has its own supply via and C39. Preserve the opposite pad for [TI’s Kelvin connection](https://www.ti.com/lit/ds/symlink/ina180.pdf#page=27) to U15.4. The narrow branch between J4.4 and J4.5 supplies only R83 and R40.
- **3.3 V** reaches 16 pads through R16, including U4, U8, U10 and J4.1. C21 goes directly across the MCU supply pair with C24/C25 on the same island. See [ST AN5096 §5.4](https://www.st.com/resource/en/application_note/an5096-getting-started-with-stm32g0-series-hardware-development-stmicroelectronics.pdf#page=25). DISPLAY_3V3 remains downstream of U10 and R38.
- Each rail has one contiguous In2 fill. The [power checker](verify-power-routing.py) confirms 0.75 mm corridors to selected distribution points and 0.30 mm on the indicator branch. It also checks local output nets, same-layer capacitor returns and the original TVS and buck paths. Two temporary negative tests caught a removed U1 output return and a cut R16.2 feed. Run with KiCad 10’s Python `pcbnew` module after saving filled zones.
- KiCad 10.0.8 gave zero ERC, routing or parity violations, including a separate refill. Opens fell from 304 to **248**. No opens remain on either rail or either pre-link LDO output. Both [assembly checks](verify-builds.py) passed. All 186 footprints, 11 anchor locks, 119 net names, 485 pin assignments, BOM and position exports match the baseline.

**Limits.** The 2.12 mm long, 0.50 mm R1.2 to R89.2 feed alone gives about 0.08 mV at 30 mA with 35 µm copper and assumed hot resistivity 0.022 Ω·mm²/m. This simple strip estimate excludes the via drill, links, other traces and ground. The [1.58 mV startup allowance before links and copper](watchdog-margins.md) still needs verification. Check effective capacitance and ESR under bias and temperature, particularly C6 at 3.3 V. See [TI §6.3](https://www.ti.com/lit/ds/symlink/tps7b83-q1.pdf#page=4) and [onsemi stability notes](https://www.onsemi.com/download/data-sheet/pdf/ncv4274c-d.pdf#page=9). The [thermal budget](#regulator-heat-budget) remains an estimate until verified on the assembled board.

The [sensor pass](#sensor-power-and-current-monitoring) completes the R89.1 tap and protected J2 supply. Preserve the buck sense reference when adding bottom-layer crossings.

## Input and buck routing

**Step 7b · First block accepted at `af3805e`.** On 26 December the owner authorized starting with input protection and the converter. This pass used scripted, pad-specific routing on the placement project. The two circuits share D2 and the digital eFuse feed. The 68 segments, 62 through vias and 24 named pours are locked. KiCad generated 35 teardrops. The 11 locked footprints and all other component positions are unchanged from `7d76a51`.

Front input and converter details, inner ground, separate supplies and bottom output sense[^source-3]

| Path | Saved copper and return |
|---|---|
| J1 → D1 → J1 | Both legs are broad front copper. Three vias near D1.2 take the downstream feed across In2 to three vias by D2.2. The clamp loop requires no layer change. Ten local ground vias tie the return to In1 and bottom copper. See [TI protection layout guidance](https://www.ti.com/lit/an/slva680a/slva680a.pdf#page=9). |
| D2 → U1 and U17 | The series Schottky feeds C51, C1 and U1.1 on top. R39 has a 0.20 mm tap. A separate In2 pour runs from D2.1 to C49.2 and U17.1. Leave R18.1 for measurement routing. Check D2 heating with the actual asymmetric copper against [ST’s SMA curves](https://www.st.com/resource/en/datasheet/stps1h100-y.pdf#page=4). |
| U17 → buck inputs | C49 is the 100 nF input bypass. RTN, GND and pad 11 share local copper with two offset vias. D2 provides reverse protection in this configuration. R101 and C50 connect to pins 7 and 8 over 1.68 and 1.37 mm of track. The output supplies C40 directly and C41 through a separate In2 strap. Never merge the two eFuse pours. See [TI TPS2662 §12.1](https://www.ti.com/lit/ds/symlink/tps2662.pdf#page=35). |
| U16 → L1 → U2 | Followed [TI Figure 11-2 for the original part](https://www.ti.com/lit/ds/symlink/lmr36006-q1.pdf#page=37) and checked [Figure 57 for the new buck](https://www.ti.com/lit/ds/symlink/lmr36006.pdf#page=38) for both top bypass loops, PGND stitching, a short switch bridge, bootstrap and the capacitor bank. The 0.75 mm output trace narrows to 0.50 mm at C10 before U2.1. The digital rail remains separate from analog +5V. |
| C47 → R96 and C48 | A dedicated 0.20 mm sample runs 14.37 mm on the back around the east end of the VIN strap. Local In2 ground follows it. The high-impedance FB node stays on top by pin 7. R97 returns to AGND at pin 6. See the [converter comparison and exceptions](split-supply.md#converter-placement). |

**Copper and limits.** [Liown’s D1 test condition](https://www.liownsemi.com/upload/file/contents/2024/09/66debea54413b.pdf#page=1) uses an 8 × 8 mm pad at each terminal. The shaped front pours contain 65.82 mm² on BAT_FUSED and 73.70 mm² on GND after subtracting drill holes. They meet the area target with a different shape. H1’s 6 mm hardware envelope clears the input pour by 0.40 mm. All 62 drills are 0.30 mm, with 59 rings of 0.60 mm outside diameter and three of 0.55 mm. No via overlaps an SMD land. The nearest ring is 0.125 mm from C45.1 on the same net.

The 1.00 mm In2 feed target passed on both sides of U17. For a screening calculation at twice the nominal 332 mA limit, 25 mm of 1 mm wide, 15.2 µm copper at 0.022 Ω·mm²/m gives about 36 mΩ, 24 mV and 16 mW at 664 mA. This example excludes vias, pad necks, return and transients. Verify current capacity at the actual load and temperature. TI recommends thicker copper on all four layers. The stackup remains unchanged. Test surge clamping, fuse operation, reverse supply, overload, converter startup, ripple and pressure-channel noise before vehicle use.

### Repeating the checks

- Refill and save in KiCad 10, then run ERC and PCB DRC with schematic parity and all track errors. The saved board and independent refill gave zero rule violations and zero parity issues. Opens fell from 370 to 304. In1 connects the mounting holes and leaves the ECU contact region clear.
- Run [verify-power-routing.py](verify-power-routing.py) with KiCad 10’s Python `pcbnew` module. It reads saved fills. The check reached 75 required pads and confirmed the three deliberate opens at U16.8, U17.4 and U17.9. A scratch copy with a missing back segment failed at the divider.
- The script shrinks each filled polygon by half the requested width and checks that two interior points remain connected. All eight corridors passed, including 1.50 mm for the clamp, return and diode feeds, 1.00 mm for both U17 paths and 0.70 mm for the SW bridge. This tests the pour between defined points. Holes, transitions and narrow IC lands need separate checks.
- It samples the center and edges of U16/U17 control traces, SW tracks and the back sense path at ≤0.01 mm spacing against In1 or In2. All 13,257 samples had ground beneath them, excluding the 0.56 mm radius around each sense via. This geometry check cannot predict noise.
- [verify-builds.py](verify-builds.py) passed for 176 fitted parts and 96 in AnalogOnly. The 119 nets, 485 pin assignments, 186 footprints, BOM and positions match the placement baseline.

## Placement comparison

The original routing map[^source-8] and pad-only placement view[^source-9] show planning geometry. Use the filled copper review[^source-3] for the first routed block.

**26 December · Placement follow-up to `5058a2c`.** Reworked the ECU boundary and the analog switch group. Kept all ICs, the TI converter arrangement and the 11 locked anchors in place. The sum of the 370 direct unconnected spans fell from 1,633.49 to **1,626.76 mm**. Projected crossings fell from 268 to **263**. The comparison method is below. This pass ends before routing.

Top views of the isolated switch, ADC resistor bank and candidate power access at U17[^source-10]

### ECU contact

D5 moved 0.25 mm toward J2. R4 and the adjacent filter column moved 0.25 mm right. The four-layer `ECU_contact` rule area now reaches X = 64.75 mm beside D5 and steps back to X = 63.50 mm near R4. D5.1 used to protrude 0.65 mm. Its pad box now clears the vertical edge by 1.10 mm and the diagonal by 1.025 mm. The tightest of the 13 isolated pad boxes is Q3.3 at 0.825 mm inside. The closest isolated and system pads are Q3.3 and R4.1, with a conservative 1.077 mm gap between boxes.

The board excludes fills and vias in this area. The KiCad rules[^source-11] keep system tracks and pads out and require all four contact nets to stay on top inside the boundary. The only other pad there is the unconnected J2 retention nail. A 0.75 mm clearance between the two circuits is a project design margin below the measured free space. This provides functional separation only. Vehicle transient limits, surface paths and assembled clearances remain unqualified.

Use [verify-builds.py](verify-builds.py) to check the four nets and their pin lists whenever a signal is renamed. KiCad 10.0.8 rejected all five negative tests on temporary copies. D5 moved right 1.25 mm and R5 moved outside each failed containment. C13 placed inside failed on both pads. R4 shifted left 0.75 mm failed both exclusion and clearance. D5 lands switched to B.Cu failed the top-layer check. Preserve `existsOnLayer` in the [custom rules](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html). A layer-name comparison missed the backside pad test. The first routed board passes. In1 stops at the exclusion. Check every later pour against this boundary.

### Analog switch

U8 remains under U5 and level with U10. Moving U8 2 mm left added 6.12 mm to the four spans toward the MCU resistors. R35, R44, R53 and R47 now sit on 3 mm pitch at X = 81 mm. Their combined span to U8 fell from 38.33 to 15.35 mm with zero mutual projected crossings. The four upstream spans from D3, D9, D19 and D21 increased from 11.69 to 35.36 mm. This puts more length on the filtered side of each 33 kΩ resistor. Keep these runs away from digital edges. Plan the pin escapes around both rows and allow for the three projected crossings on the MCU side.

R2 and C13 face pins 1 and 14 respectively, each 1.33 mm away. Keep C13 local over continuous ground. See [TI TMUX1511 §10.2](https://www.ti.com/lit/ds/symlink/tmux1511.pdf#page=28).

### U17 power access

These are the pre-routing estimates. See [input and buck routing](#input-and-buck-routing) for the measured results.

Keep U17 at (79, 53.5). D2.1 can feed U1 directly on top. Take a separate **1.00 mm VBAT_PROT feed on In2** around the U1 heat-spreading region to C49.2 and U17.1. U17.10 exits between C50 and C40. Use a separate **1.00 mm BUCK_IN feed on In2** to supply both U16 banks. Never join these two shapes. That would bypass U17. The 0.24 mm lands on pins 1 and 10 require local tapers. Keep the fast loops on top. Tie RTN (5), GND (6) and the exposed pad (11) together locally to solid In1. Leave space between C49 and U17 for UVLO and OVP. Keep ILIM clear of SW. Check the power paths at twice the intended full load per [TI TPS2662 §12.1](https://www.ti.com/lit/ds/symlink/tps2662.pdf#page=35).

Candidate via centers in KiCad mm follow. They are planning points only. All use 0.60/0.30 mm except the C49 ground site at 0.55/0.30 mm. The 11 candidate rings clear existing pad copper by at least 0.225 mm and each other by at least 0.40 mm, accounting for the roundrect pad corners.

| Net | Candidate centers (X, Y) |
|---|---|
| VBAT_PROT | At D2 (67.75, 62) and (67.75, 63). At C49 (80.20, 51.25) and (81.20, 51.25) |
| BUCK_IN | At U17 (80.25, 56) and (80.25, 57). At C41 (93, 57.75) and (93, 58.75) |
| GND | C49 (77.10, 50.75). Beside the exposed pad (77.25, 54.05) and (80.75, 53.5) |

**Geometry check.** Screened open In2 space on a 0.05 mm grid with 0.20 mm clearance, half the feed width and a half-cell diagonal allowance. Excluded through pads, other candidate vias, D1/U1 heat reservations and the analog rail near R1. Both feeds had connected space at 1.00 mm. At 1.25 mm only the output passed. Verify actual via positions, plane continuity, clearances after filling, current capacity and temperatures during routing. No copper was generated.

To repeat the screen, use X 66–82.5 and Y 49–63.85 for the input. Reserve X 76.9–87 and Y 61.7–68 for the analog rail. Reserve X 78.5–94.5 and Y 54.25–59.75 for the output and exclude that rectangle from the input. Inflate obstacle boxes and shrink envelopes by the combined margin. Use four-way grid adjacency and test that the candidate centers for each feed are in one connected region. The conservative rectangular bounds can reject real routes near corners.

### Previous placement at `5058a2c`

Relative to `cc44c85`, the total direct span of KiCad’s 370 open connections fell from **1,679.18 to 1,633.49 mm**. Projected crossings fell from **291 to 268**. For each placement, use the unconnected pad pairs in the KiCad 10.0.8 DRC JSON, sum Euclidean pad-center distances and count interior intersections between different nets once per pair. This includes ground and power. These figures compare placement only. They cannot predict actual trace length or via count.

| Area | Measured change | Routing implication |
|---|---|---|
| Power | U1 to C1 and C2 shortened from 2.40 to 2.15 mm each. Both R89 Kelvin spans remain 1.86 mm. | Leave the proposed D1 and regulator copper areas free. Check the [U16 placement against TI](split-supply.md#converter-placement) before selecting layers. |
| Sensor | J2.3 → D7.1 → C8.2 → R37.2 fell from 17.81 to 12.44 mm. U3 input and output bypass spans are 1.53 and 1.75 mm. | Keep pressure and NTC on the system side. Escape J2.2 between the rows to avoid J2.5. |
| Watchdog | C12.2 to U5.6 fell from 5.58 to 3.57 mm. U14.1 to R75.2 fell from 2.26 to 1.57 mm. | Keep the local sense and timing loops clear of switch and display returns. |
| ADC | The four input links from R35/R44/R53/R47 to U8 pins 2/5/9/12 fell from 48.70 to 38.33 mm with six mutual crossings removed. The four U8 output spans to the MCU resistors grew from 66.00 to 68.15 mm and still cross three times in projection. | Reserve the U8 output escapes before packing lower-priority lines. Check R55 near SCK. |
| Display | D10–D12 to J3 fell from 31.04 to 24.76 mm total. The five full SPI paths grew from 78.31 to 78.94 mm with their one mutual crossing removed. C7 now sits 1.40 mm from both U10 input and return pins. | Keep the connector-side clamp order. Check the fault line and R55 when escaping U4. |

The individual path groups use the stated pad order and omit distance through resistor bodies. Inspect clearances, bends, reference planes and actual vias when routing begins.

## Schematic hierarchy

The overview[^source-12] keeps J2, C8, D5–D7 and the assembly fiducials at the root. Local labels on the overview link J2 pressure to Watchdog and Measurement, and J2 temperature to the Sensor pull-up and Measurement ADC. Both isolated conductors return to J2 by name. This keeps the entire warning path readable with the MCU sheet closed.

| [Child sheet](README.md#schematic-pages) | Components | Visible top-level connections |
|---|---|---|
| 1 · Input and regulators | J1, D1, D2, U1, U17, U16, L1, U2, local capacitors, R1/R16, rail indicators | Protected battery sense, 5 V and 3.3 V distribution |
| 2 · Sensor power and reference | R89, U15, U3, R37, U13, clamp bias and NTC pull-up | Sensor 5 V, temperature wire, 2.5 V reference, I_MON and eFuse fault |
| 3 · Watchdog and isolated output | All U5 units, U14, U6, Q1–Q4, D22 and the comparator networks | Pressure, sensor supply, reference, I_MON and isolated switch pair. Keep RAW_OK and delayed gate internal |
| 4 · Measurement and MCU | Four filters and clamps, U8, U4, ADC links, firmware control, SPI source resistors, J4 and debug protection | Four measured inputs, reference, two faults, display enable and five SPI signals |
| 5 · OLED interface | U10, R38, local bypass, D10–D12 and J3 | Five SPI signals, 3.3 V, enable and fault |

The five child sheets have 38 distinct [sheet pins](https://docs.kicad.org/10.0/en/eeschema/eeschema.html) in total. A hierarchical label can repeat at individual loads within a child sheet. Follow the main rails directly between sheet pins on the overview. Keep board GND separate from ECU_SWITCH_RETURN.

Keep the short net names on the direct SPI, enable, fault and current monitor wires. Removing those nine labels makes KiCad add sheet prefixes to the PCB net names. The global supply symbols on the source circuits preserve the board rail names. Avoid adding power symbols to the ends of the Power sheet pins on the overview.

## Layer use and starting widths

Keep the 70 × 52 × 0.8 mm board, eleven locked anchors and four-layer stack. The saved copper thicknesses are 35 µm outer and 15.2 µm inner. Confirm finished copper and dielectric build with the fabricator.

| Layer | Allocation |
|---|---|
| F.Cu | Components, short supply and bypass loops, direct ground at the tabs, protected inputs, sensitive analog and SPI over In1 |
| In1.Cu | Continuous board GND except the isolated contact region. Do not cut it into digital and analog grounds. Keep mounting pads on GND |
| In2.Cu | Broad +5V region from R1 toward R89 and the watchdog. +3V3 region from R16 toward U4/U8/U10. Reserve separate VBAT_PROT and BUCK_IN feeds at U17 with In1 intact. Fit the boundaries to actual pad escapes. Keep all pours out of the isolated region |
| B.Cu | Contiguous GND heat spreader under both regulators first. Slow crossings elsewhere over a continuous reference. Avoid crossing an In2 split. A nearby GND via alone cannot bridge a change from ground to a power reference |

| Width in mm | Where to use it |
|---|---|
| Solid pours | Ground plane, both ground tabs, U3 and U17 exposed returns, +5V and +3V3 distribution. Short, broad local copper on both D1 terminals |
| 1.50 or wider where possible | J1.1 to D1.2, D1.1 back to J1.2 and feed to D2.2. Size the actual surge loop against the pulse and fuse |
| 1.00–1.50 | D2.1 to C1/C51 and U1.1. Use 1.00 on In2 for the separate U17 branch to C49. Use 0.20 for the R18 battery sample and R39 indicator takeoffs |
| 0.75–1.00 | U17.10 to both U16 input loops, U1.3 to C2/C3 and R1.1, U2.3 to C6/C17 and R16.1. Taper only at small pads |
| 0.50–0.75 | Separate paths to R89 and U10. DIGITAL_5V to U2. Protected sensor supply R37 to J2.3, switched display supply R38 to J3.2 and isolated J2.1/4 to D5. Keep the protected and switched branches local |
| 0.40–0.50 | R89 to C4/U3.1, U3.10 to C5/R37, U10.5 to C29/R38 |
| 0.25–0.30 | Logic supply taps, 2.5 V reference trunk, J2 sensor signals to D6, optocoupler LED drive and contact circuitry after D5 |
| 0.20 | Kelvin traces, divider taps, sense and timing nodes, ADC, GPIO, SPI, SWD, reset, LEDs, control and faults |
| 0.15 | Very short fine-pitch escapes only where needed. Widen promptly. This is the board's minimum track width |

Use 0.20 mm normal clearance, ≥0.50 mm copper to edge and 0.60/0.30 mm through vias as the starting point. The existing U14 0.15 mm clearance exception covers specified **pad pairs only**. Keep the 0.20 mm routing clearance. Treat the ECU separation as functional isolation pending actual vehicle transient and insulation requirements.

Widths are proposed geometry. As a drop check using 35 µm outer copper and assumed hot resistivity 0.022 Ω·mm²/m, a 30 mm × 0.50 mm branch is about 38 mΩ or 3.8 mV at 100 mA one way. Include ground, vias, links, cable and connectors in the final budget. Verify steady and overload path heating with finished copper. Check U3 power paths at ≥2× full load per [TI §12.1](https://www.ti.com/lit/ds/symlink/tps2662.pdf#page=35), including a 0.11 A layout check against the nominal 25.4 mA setting. Surge capability requires the real waveform.

## Routing sequence

1. **Set boundaries first.** Preserve screw envelopes, latch access, fiducials and Micro-Fit tab rules. U6 separates system pins 1/2 from isolated pins 3/4. Preserve the [ECU contact rules](#ecu-contact). J2.2/5 end at Y = 76.885, only 0.115 mm above the void. Escape toward D6 on the system side. Keep J2.4 → D5.1 → Q3.3 and J2.1 → D5.2 → U6.3 together on the isolated side.
2. **Reserve heat spreading, then route the input.** J1.1 and D1.2 share the input node. Branch to D2.2 at the clamp. Close D1.1 directly to J1.2 with broad copper and local return vias. Avoid shared narrow paths with sensor and reference returns. D1 pad centers are 6.6 mm apart, so the project’s 8 × 8 mm targets would overlap if centered. Preserve the [measured copper](#input-and-buck-routing) when adding the U1 ground tab. Equal area alone cannot establish pulse performance.
3. **Close supply loops.** D2.1 → C1/C51 → U1.1, then U1.3 → C2/C3 → R1 → +5V. Keep [both U17 feeds](#u17-power-access) separate and avoid necks at the proposed vias. Keep the two 220 nF loops at U16 first, then C40/C41. Use compact top copper at U16.12/3, C44 and L1.1. Never use a thermal ground pour on this switch pad. Connect L1.2 → C46/C47 → C10/U2.1 and sense at the capacitor bank. Keep feedback and AGND clear of switch current. U2.3 → C6/C17 → R16 → +3V3. Do not bypass R1, R16, R37, R38 or R89. Test effective capacitance, ESR and startup at bias and temperature. See the [TI comparison and pad map](split-supply.md#converter-placement).
4. **Protect the sensor and sense the load.** Preserve the [Kelvin connections](https://www.ti.com/lit/ds/symlink/ina180.pdf#page=27) by retaining the R89.2 to U15.3 lead and adding R89.1 to U15.4 before any via or shared power run. Keep both on top. Do not let a +5V fill feed IN+ elsewhere. U15.5/C39 stay upstream. Route U3 RTN/GND/EP to local solid system ground, keep ILIM/dVdT local, and take R37.2 to C8/D7 at J2.3. Sense the connector supply independently at that end. Preserve the [U14 recovery test](watchdog-and-wiring.md#bench-priorities).
5. **Watchdog and measurements.** Route U13 bias, I_MON, I_SENSE, I_MIN and PRESS_CMP away from clocks. Keep U14.1 close to R74, R110 and R75 and U14.5 to C38. Keep RAW_OK → U14.3/Q4 distinct from U14.6 → R42 → Q1. Keep the four filter/clamp branches by U8 quiet. Route each through its 33 kΩ link, mux and MCU link. Avoid running display edges alongside them. Check ground continuity at C12, R27 and each clamp.
6. **Display, MCU and remaining connections.** Reserve the right-hand corridor between U4 and J3. Keep SCK on F.Cu over In1. Route U4 → 33 Ω resistor → ESD pad → J3 without ESD stubs. In J3 pin order 3–7 these are R70/D10.1, R36/D11.2, R67/D11.1, R69/D12.2 and R68/D12.1. Keep D10–D12 returns short. [U10](https://www.ti.com/lit/ds/symlink/tps22950-q1.pdf#page=14) needs short C7, C29, R48 and return loops. Keep C14/C15 near J3. Finish SWD, faults and indicators last. J4, R49 and R66 remain DNP.

Refill zones and inspect both reference layers after each group. Check native DRC, parity, narrowing and pad escapes, return continuity, via antipads, isolated copper, and the remaining ratsnest. Final routing requires zero opens, then fabrication, solder and thermal review.

## Regulator heat budget

The [routed thermal model](thermal/README.md) now includes shared heating. The earlier interactive calculator[^source-5] uses the split assembly. At 14.4 V after D2, 30.7 mA analog, 12 mA logic, 50 mA display, 80 °C local air and a 5 °C reserve, the target of 125 °C leaves 40 °C of self-heating. Use 2 mA per LDO as a conservative sensitivity input pending measurements. At 4.95 V output U1 dissipates an estimated 0.319 W, requiring at most 125 °C/W. At 16 V this becomes 0.371 W and 108 °C/W. U2 at 5.18 V in and 3.23 V out dissipates 0.131 W at 62 mA. The digital stages are absent in the analog-only build.

- [TI U1 §6.4](https://www.ti.com/lit/ds/symlink/tps7b83-q1.pdf#page=5) gives about 77.1 °C/W on the high-conductivity test board and 154.6 °C/W on the single-layer example. The hotter example exceeds the target. [Onsemi U2](https://www.onsemi.com/download/data-sheet/pdf/ncv4274c-d.pdf#page=3) gives 72.5 °C/W on its 300 mm² example. None describes the finished board. Do not count on thermal shutdown or firmware dimming.
- The pre-routing estimates for front ground boxes in mm were X 67.25–75.25, Y 49.25–60.75 for U1 pad **4** (92 mm²) and X 110–118.25, Y 56.50–68.50 for U2 pad **2** (99 mm²). Closest foreign pad bounding boxes clear by 0.30 and 0.69 mm. Count the overlap with D1 ground once. Use the [actual front zone areas](#regulator-layout) for the routed version. The boundaries differ from those planning boxes.
- The tabs now connect to In1 and back ground through nearby vias outside paste. Recheck the [pad and stencil constraints](../reviews/thermal-via-review-2026-12-26.md). The copper model includes both eFuses, D2, U16 and L1. Measure these losses in the enclosure. Validate temperature at steady state with both populations. Check U13 local air and drift at its new (83.5, 65.5) mm location, including the 125 °C device limit.
- Inspect returns at every layer change, then run DRC with schematic parity and inspect actual pours after each block. Thermal qualification still depends on measured loads and the enclosure.

### How to proceed after review

Keep the critical copper locked. After edits, refill the board and repeat the [routing checks](#checks-on-the-saved-board). Review changes to any shared return, the feedback reference or the D1 and regulator copper areas.

[^source-1]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/sensor-routing.svg`
[^source-2]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/ldo-routing.svg`
[^source-3]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/power-routing.svg`
[^source-4]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/routing-nets.csv`
[^source-5]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/ldo-budget.html`
[^source-6]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/assembly-variants.csv`
[^source-7]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/routing-review.svg`
[^source-8]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/routing-map.svg`
[^source-9]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/placement.svg`
[^source-10]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/placement-review.svg`
[^source-11]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/oil-pressure-gateway-placement.kicad_dru`
[^source-12]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/oil-pressure-gateway-placement.kicad_sch`
