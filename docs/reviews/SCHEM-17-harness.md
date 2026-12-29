> **Historical reference.** See the [design history](../README.md) for the original sources. Use the [current PCB guide](../../pcb/README.md) for new builds.

# SCHEM-17 · Two prototype harnesses

**26 December 2026 · Wiring plan for bench verification** · Schematic[^source-1] · [LCSC packs](../schem-17/lcsc-jlcpcb-2026-12-26.md#gateway-cable-ends-included-in-the-lcsc-order) · [Electrical review](SCHEM-17-review.md)

The owner selected the Audi A4 B7 2.0 TFSI **BGB** first. Mount the gateway inside the cabin near the gear lever. Keep the OLED lead short. Run the four sensor conductors and two isolated switch conductors to the engine bay. Measure the actual lengths and voltage drops on the intended route. No cable length has been confirmed.

The intended installation replaces the original pressure switch with a Bosch PST-F 1. The isolated output connects to the vehicle's original switch circuit. **Validate the warning function on a dummy load first.** Retain the factory warning system during development. Verify the switch interface, pressure range and mounting on the actual car. Bosch specifies an M10×1 sealed cone. Thread size alone cannot establish that the seat will seal.

## What goes in the LCSC order

Import the 63-line CSV[^source-2] once for both prototypes. The six gateway plugs use 30 of the 100 terminals. Four harness lines supplement the PCB BOM. Supply the wire, splices, fuse and holder, strain relief, and remote ends separately. J4 is a programming footprint.

**Wire mismatch.** Treat the purchased FLRY-B marking as 0.75 mm² conductor area pending a check of the reel. [Molex 505431-1000](https://www.molex.com/en-us/products/part-detail/5054311000) takes 0.049–0.136 mm², 26, 28 or 30 AWG with 0.78–1.02 mm insulation outside diameter. A [typical FLRY-B data sheet](https://eltron-kabel.pl/wp-content/uploads/18052452_FLRY-B.pdf) gives 1.7–1.9 mm for 0.75 mm². Do not cut strands to fit.

**Preferred for the current PCB.** Use short 26 AWG leads with verified insulation diameter at the gateway. Use a splice specified for both conductor sizes at each transition to FLRY-B, support both sides and keep splices in the dry cabin. Verify crimps by inspection and pull tests. Protect the cabin-to-engine run from chafing, heat, moisture and movement. Keep the short J3 cable on matching small wire. Verify current and branch protection on the thinnest lead.

### Compact locking SMT options

**Owner preference, 26 December.** Fully surface-mounted contacts and retention, positive latch, minimal area. Splices are acceptable. Retain the current Micro-Lock Plus headers for the lowest board area and component cost. The previous through-hole proposals are outside this scope. No connector change has been made.

A direct-wire candidate for J1/J2 is the dual-row right-angle [Molex Micro-Fit 3.0 SMT version with solder nails](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/430/43045/430450209_sd.pdf). Use the exact -0209 and -0609 suffixes. Keep J3 and its existing terminal pack. Verify the latch, wire bend radius and pull loads in the enclosure.

| Part | LCSC candidate | Buy for two | USD per piece |
|---|---|---:|---:|
| J1 SMT header [43045-0209](https://www.molex.com/en-us/products/part-detail/430450209) | [C587559](https://www.lcsc.com/product-detail/C587559.html) | 2 | 1.8911 |
| J2 SMT header [43045-0609](https://www.molex.com/en-us/products/part-detail/430450609) | [C587578](https://www.lcsc.com/product-detail/C587578.html) | 2 | 1.4295 |
| J1 housing 43025-0200 | [C293523](https://www.lcsc.com/product-detail/C293523.html) | 5 | 0.0956 |
| J2 housing 43025-0600 | [C293525](https://www.lcsc.com/product-detail/C293525.html) | 5 | 0.1136 |
| 43030-0038 tin terminals | [C259772](https://www.lcsc.com/product-detail/C259772.html) | 100 | 0.0426 |

- **Wire.** [The crimp tool specification](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/applicationtoolingspecificationpdf/638/63828/ATS-638280200-001.pdf) covers 0.75 mm² and prefers 1.60–1.85 mm insulation. The terminal maximum is **1.85 mm**. Check the actual spool specification and outside diameter across samples. The generic FLRY-B range extends to 1.9 mm. No direct-fit option covering that full range was confirmed within the compact SMT requirement.
- **Space.** The [recommended pads](https://tvsat.com.pl/PDF/4/43045-0209_molex.pdf) span 11.20 / 17.20 mm, compared with the current 6.35 / 11.35 mm at J1/J2. Centering J1 on Y = 59.9 mm puts its upper pad limit at 54.3 mm. H1's reserved washer reaches Y = 55.0 mm. This is a 0.7 mm overlap in Y projection alone. Check X, full depth, D1 and D5–D7 in an isolated trial before drawing any fit conclusion. Review retention on 0.8 mm versus Molex's 1.6 mm recommended board. The current anchors stay locked.
- **Cost.** International LCSC listings on 26 December showed all five lines available at these quantities. They cost $11.9472 against $5.4015 removed for the current two headers and their mates. That adds **$6.55 per two boards**, excluding any splices saved. The existing parts basket would become $74.62, or $75.79 with the [watchdog proposal](SCHEM-17-watchdog.md). Neither alternative is in the import.

## Continuity before power

Numbers below are contact numbers. Verify the mating views against the [Molex housing drawing](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/505/505565/5055650701_sd.pdf) and the actual connectors. A wire-entry view can mirror the mating face. Test each completed cable unplugged at both ends.

| Gateway | Function | Destination |
|---|---|---|
| J1/1 | BAT_FUSED | Dedicated fused ignition-switched 12 V feed, preferably live during crank |
| J1/2 | GND | Gateway supply return |
| J2/1 | +5V_SENSOR | Bosch pin 3 |
| J2/2 | Sensor GND | Bosch pin 4 |
| J2/3 | Pressure | Bosch pin 2 |
| J2/4 | Temperature | Bosch pin 5 |
| J2/5 | ECU_SWITCH_SIGNAL | Original switch signal, pending polarity check |
| J2/6 | ECU_SWITCH_RETURN | Isolated vehicle-side return, connection pending vehicle check |
| J3/1 | GND | Raystar 1, GND |
| J3/2 | DISPLAY_3V3 | Raystar 2, VCC |
| J3/3 | SPI_CS | Raystar 7, CS# |
| J3/4 | SPI_SCK | Raystar 3, D0 |
| J3/5 | SPI_MOSI | Raystar 4, D1 |
| J3/6 | SPI_DC | Raystar 6, D/C# |
| J3/7 | SPI_RESET | Raystar 5, RES# |

**J3 requires crossed signals.** Check against the [Raystar REA012864AEYAP3N00000 Rev D, §3 and §11](https://static.chipdip.ru/lib/101/DOC045101807.pdf). The [Bosch sensor sheet, p. 2](https://www.bosch-motorsport.de/content/downloads/raceparts/Resources/pdf/Data%20Sheet_70496907_Pressure_Sensor_Combined_PST-F_1.pdf) lists mate F02U.B00.751-01. Confirm the fitted variant. Keep J2/5–6 isolated from board ground on the gateway and harness. The schematic table text “ECU return or GND” is ambiguous. Do not jumper J2/6 to J2/2. Confirm how the original switch returns current before assigning the vehicle end.

## Branch protection and cranking

The owner will integrate the fuse. The PCB has no input fuse. A **1 A, 32 V automotive blade fuse** near the supply takeoff is a provisional candidate for the dedicated branch. [Littelfuse ATOF 0287001, pp. 2–3](https://www.littelfuse.com/assetdocs/littelfuse-datasheet-287-atof?assetguid=43DCDCE8-8CA2-426F-8998-7E566F048D40) uses 0.35 mm² test wire. The 26 AWG pigtail is thinner. The contact's 1.5 A maximum by itself cannot establish fuse coordination. Check minimum wire rating and temperature, holder, worst-case current and inrush, prospective fault current and fuse clearing curve before vehicle installation. Use a current-limited bench supply during bring-up.

Measure J1 and U1 input after D2 through cranking. [onsemi NCV4274C, p. 4](https://www.onsemi.com/pdf/datasheet/ncv4274c-d.pdf) specifies the 5 V output over defined loads with input above 6 V. A live ignition feed can still dip below regulation. Capture sensor recovery and the loaded warning contact across the entire dip.

[^source-1]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/oil-pressure-gateway-placement.kicad_sch`
[^source-2]: [Recovery bundle](../README.md#recover-earlier-files) · `0276140:archive/schem-17/lcsc-import-2-2026-12-26.csv`
