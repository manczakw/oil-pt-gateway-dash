# OIL LINK enclosure dimensions · rev.1.0.1

**28 December 2026 · SCHEM-18 Bench Rev J** · [Routed PCB](../OIL-LINK.kicad_pcb) · [FULL top view](../order/FULL-assembly.svg)

[Print and assemble the two screwless cases](../../enclosure/README.md) · [Four-part 3MF plate](../../enclosure/parts/OIL-LINK-1.0.1.3mf). The exported models passed nominal fit and slicing checks. Test the actual prints, clips and harness before use.

The board is 70 × 52 × 0.8 mm. Look down at the component side with J1 at the upper left. Board coordinates in this note start at that corner, with X increasing right and Y increasing down. All dimensions are in mm. The PCB layout is complete. Enclosure and plug fit still need physical checks.

## Indicator row

All five centres are at **Y = 49.00**, 3.00 from the lower edge, on 7.00 pitch. KiCad Y is 97.50. The 0402 bodies are 1.0 × 0.5. The front silk has a label above each lamp and a bar at pad 1.

| From left | LED | Board X | KiCad X | Cathode | Fit |
|---|---|---:|---:|---|---|
| OPEN | D31 red | 29.60 | 78.50 | Left | Both |
| 12V | D27 green | 36.60 | 85.50 | Right | Both |
| 5V | D28 green | 43.60 | 92.50 | Right | Both |
| 3V3 | D29 green | 50.60 | 99.50 | Right | FULL |
| DBG | D30 green | 57.60 | 106.50 | Right | FULL |

The screwless lid has five unlabelled windows. The Ø3 throats leave 4 mm between openings and 1.5 mm to the projected lower board edge. The channels flare toward the outside. Use the table above to identify the lamps with the vents at the top. Test alignment, light leakage and brightness on a sample cover. OPEN shows the command while 5 V is present. It cannot confirm contact position.

## Display connector

J3 moved 1.875 mm to the right and is locked at KiCad (114.55, 76.00), −90°. Its front face is at X = 114.55 + 3.85 = 118.40, leaving 0.50 to the board edge at 118.90. The outer hold-down lands end at X = 117.92. The courtyard and front keepout extend beyond the board. The body and lands stay inside. Keep the front branding below J3.

The [Molex drawing, sheets 2–3](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/505/505567/5055670471_sd.pdf#page=2) gives the recommended pattern, restricted areas and mated dimensions. It gives no minimum edge setback. The 0.50 setback is a design choice. The nominal housing projection is 7.4 − 4.2 − 0.50 = **2.70 mm**, up from 0.825. This is a reference dimension for the mated pair. Allow extra space for the latch, fingers, lead bend and case wall. Check the [harness](wiring.md#mechanical-and-assembly-checks) on the actual 0.8 mm board. The drawing shows 1.6 mm for reference.

## Fit checks

| Priority | Evidence | Recommendation |
|---|---|---|
| 1 · Display plug | The mated 505565-0701 housing projects about 2.70 mm. | Try the crimped plug with a mock wall. Recess or relieve the wall for full insertion and latch access. Pull on the housing and anchor the cable separately. |
| 2 · Power and sensor plugs | J1 and J2 project about 3 mm beyond the left edge. Their latches need room above the mated bodies. The board is 0.8 mm thick. | Check both plugs together, including the space to release one while the other stays fitted. Support the harness separately so cable loads do not bend the board or pull on the SMT retention pads. |
| 3 · Board retention | H1–H4 have Ø2.7 mm plated drills and Ø5.4 mm ground pads. The pattern is 61.8 × 45 mm. H1 is close to the J1 retention pad. | Use the existing holes as locating features. Keep support on the mounting pads and check H1 against the actual solder fillet. Measure finished holes before choosing locating pin sizes. Preserve all 11 locked anchors. |
| 4 · Service access | J4 is an unpopulated SWD footprint on both builds. | Keep the programming fixture path clear with the cover removed. Check access to power disconnects and bench links before committing to a retention method. |

## Mechanical reference points

For the following mechanical references, subtract (48.90, 48.50) from absolute KiCad coordinates to measure from the upper-left board corner in mm.

- H1, H2, H3 and H4 are at (4.10, 3.50), (65.90, 3.50), (65.90, 48.50) and (4.10, 48.50), respectively. See the [locked anchor list](../tools/reference/anchors.csv).
- The left plug centre lines are Y = 12.50 for J1 and Y = 27.75 for J2. The right plug centre line is Y = 27.50 for J3.

The separate display is the [Raystar REA012864AEWAP3N0000, drawing on page 8](https://www.tme.eu/Document/7d64bdae3e62f4d0ad10476e9f4c7c1d/REA012864AEWAP3N0000.pdf#page=8). With the header at the top, the active area centre sits 1.855 mm above the centre of its 42.4 × 38 mm PCB. Keep the rear plug, glass and folded flex clear. This offset only affects the display bezel.

The [compact display case](../../enclosure/README.md#compact-oled) measures **46 × 41.6 × 9 mm**. The two springs lie in the back plate to keep the bezel narrow. Reserve another 12 mm behind the case for the plug plus space for the wire bend. [Print the matching pair](../../enclosure/parts/oled-compact.3mf) or [view the simulated display cycle](../../enclosure/renders/oled-compact.gif).
