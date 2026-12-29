> **Historical reference.** See the [design history](../README.md) for the original sources. Use the [current PCB guide](../../pcb/README.md) for new builds.

# Component library provenance

The [component records](component-records.json) preserve the original 13 symbol and 11 footprint metadata files, keyed by their former relative paths. See [source documents](SOURCES.json) and the [manifest](manifest.json). Run the old library scripts only in the complete historical tree from the recovery bundle at `0276140:archive/gateway-components/`. The notes below describe that snapshot.

Thirteen standalone, MPN-specific symbols cover every selected core and proposed
protection component in the handoff, excluding the Bosch sensor and Raystar display.
Eleven footprints are included: five custom and six from official KiCad 10.0.8.
Prepared 2026-11-08. Each symbol has its exact MPN as its library name and Value,
plus manufacturer, datasheet, LCSC, and assigned-footprint properties.

| Component | Symbol | Assigned footprint |
|---|---|---|
| STM32G031G8U3 | Dedicated exact-MPN, 28 pins | Official QFN-28 4 × 4 mm, 0.5 mm pitch |
| NCV4274CDT50RKG | New, exact 5 V part | Official TO-252-2 |
| NCV4274CDT33RKG | New, exact 3.3 V part | Official TO-252-2, shared |
| TLE42502GHTSA1 (TLE4250-2G) | Dedicated exact-MPN, both ground pins exposed | Custom Infineon SCT595-5 reflow pattern |
| TLV7031QDCKRQ1 | Adapted comparator symbol, exact MPN and pinout | Official SC70-5 / SOT-353 |
| Molex 505567-0271 | Adapted two-pin connector | Custom 505567 2-pin horizontal SMT |
| Molex 505567-0671 | Adapted six-pin connector | Custom 505567 6-pin horizontal SMT |
| VOMA617A-3X001T | Adapted A/K/E/C optocoupler | Custom Vishay SOP4 pattern |
| STPS1H100AY | Adapted Schottky symbol, exact MPN | Official SMA / DO-214AC |
| BAT54S-QR | Dedicated exact-MPN, series dual Schottky | Official SOT-23 |
| TL431AQDBZRQ1 | Dedicated exact-MPN, DBZ pinout | Official SOT-23, shared |
| SMBJ24A-Q | Dedicated exact-MPN, unidirectional TVS | Official SMB / DO-214AA |
| Liown SM8S24CA | Adapted bidirectional TVS | Custom DO-218AB, **derived pattern requiring assembly review** |

The Bosch sensor and Raystar display are excluded as requested. Resistors, capacitors, the display connector, and other hardware have no selected
MPNs in the handoff, so no part-specific entries are invented for them. Every
selected MPN has a dedicated standalone symbol, including parts whose graphics
come from compatible KiCad family or generic sources. This is a library deliverable; it does not replace parts in the existing schematic or PCB.

## Use in KiCad 10

In **Preferences → Manage Symbol Libraries**, add `GatewayMissing.kicad_sym`
under the nickname **GatewayMissing**. In **Manage Footprint Libraries**, add
`GatewayMissing.pretty` under the same nickname. Use project-specific libraries
if these parts are only needed by this design.

For either project in the sibling `oil-pressure-gateway` or
`oil-pressure-gateway-pcb` directory, these project-relative paths are:

```text
${KIPRJMOD}/../gateway-components/GatewayMissing.kicad_sym
${KIPRJMOD}/../gateway-components/GatewayMissing.pretty
```

Every symbol already selects its footprint. The tracker is now listed as
`GatewayMissing:TLE42502GHTSA1`, replacing the earlier type-name entry
`TLE4250-2G`. The two tables included beside this
README apply to a project located in this library directory; do not overwrite an
existing project's library tables with them. Existing schematics, boards, and
library registrations have not been modified. No 3D models are included.

## Library organization

- Each part has a source symbol under `kicad-symbols/<slug>/`.
- Footprints are shared under `kicad-footprints/<slug>/`.
- `components/<manufacturer-mpn>/data.json` records MPN, manufacturer, datasheet,
  pin metadata, and links to its symbol and footprint sources.
- A build step combines source symbols and shared footprints into the loadable
  library, with a consistent footprint-library namespace.
- Part properties carry MPN, manufacturer, datasheet, LCSC code, author, and license.

The standalone [Python builder](tools/rebuild_library.py) uses relative paths in the JSON records. Run it in the complete historical source tree.

```sh
python3 tools/rebuild_library.py
```

Edit the per-part source files, then rebuild. Edit shared footprints only once.
`manifest.json`, footprint `data.json` files, and `SOURCES.json` record provenance
and dimension decisions. LCSC identifiers come from the handoff; stock and price
were not rechecked.

## Pin and package decisions

- **NCV4274C:** 1 IN, 2 GND, 3 OUT. Onsemi also labels the metal tab 4; it is GND.
  KiCad's standard TO-252-2 assigns that tab pad number 2, so this symbol uses a
  single ground pin 2. Do not use this symbol with an independently numbered pad 4
  footprint without adapting the mapping.
- **TLE42502GHTSA1 (TLE4250-2G):** 1 ADJ/EN, 2 GND, 3 IN, 4 OUT, 5 GND. Both ground pins are explicit.
  Its asymmetrical reflow lands follow Infineon Fig. 4; this is not a generic
  five-equal-pad SOT-23 footprint.
- **TLV7031QDCKRQ1:** 1 OUT, 2 VEE, 3 IN+, 4 IN−, 5 VCC. The selected **DCK**
  package is SC70-5. The DBV SOT-23-5 package is a different physical part.
- **Molex:** the drawing viewed from the component side places **pin 1 on the
  right**. Retention lands are unnumbered mechanical pads. They are not assigned
  to ground. Two F.Cu rule areas represent the manufacturer's nominal
  pattern-not-recommended areas. These connector bodies need mechanical edge,
  mating, latch, and harness-access review in the final board layout.
- **VOMA617A:** 1 anode, 2 cathode, 3 emitter, 4 collector. Pads follow Vishay's
  recommended 1.15 × 0.90 mm lands and 2.54 mm row pitch.
- **STM32G031G8U3:** 28-pin UFQFPN, 64 KB Flash, −40 to +125°C. The source
  family symbol is flattened into this standalone exact-MPN symbol. Pin 3 is VDD,
  pin 4 VSS, pin 5 PF2/NRST; this footprint has no additional exposed pad.
- **BAT54S-QR:** 1 A1, 2 K2, 3 K1/A2; SOT-23. The source description
  incorrectly named SOT-323; the dedicated symbol metadata corrects that typo.
- **TL431AQDBZRQ1:** 1 cathode, 2 REF, 3 anode; DBZ SOT-23.
- **SMBJ24A-Q:** unidirectional, 1 cathode (banded end), 2 anode; SMB.
- **STPS1H100AY:** 1 cathode (banded end), 2 anode, using the KiCad diode
  numbering convention. It uses the official generic SMA land pattern; this is
  not a copy of ST's smaller recommended land pattern.
- **SM8S24CA:** bidirectional. Pad 1 is the small lead; pad 2 is the large metal
  underside. See the required footprint review below.

## SM8S24CA footprint review

Liown SM8S datasheet V7 supplies a DO-218AB outline, but no recommended PCB land
pattern. The included land pattern is an engineering derivation, not a claimed
manufacturer-approved pattern:

| Feature | Included geometry |
|---|---|
| Origin | Center of nominal 13.5 × 8.5 mm molded body |
| Small lead land | 3.4 × 3.6 mm, center (−8, 0) mm |
| Large underside land | 10.8 × 11.0 mm, center (1.5, 0) mm |
| Copper gap | 2.4 mm |
| Large-land paste | Nine 3.1 × 3.2 mm windows, 75.15% coverage |

The Vishay DO-218AB drawing was used only as a geometric cross-check; it is not a
substitute for the selected Liown part. Confirm the land positions against the
purchased Liown part and confirm paste coverage/stencil thickness with the
assembler before releasing a board. Thermal copper, surge-current routing, and
assembly qualification are board-level work beyond this library.

## Validation and previews

Native **KiCad CLI 10.0.8** successfully loaded and exported all thirteen symbols and
eleven footprints. SVG and PNG previews are in `previews/`; all were visually
reviewed. `VALIDATION.txt` records the checks and limits.

The geometry validator checks source/assembled consistency, all thirteen pin-to-pad
bindings, electrical pin maps, custom copper gaps, silkscreen spacing, courtyard
enclosure, keepout-pad nonoverlap, connector orientation, and paste windows.
Run it with Python and Shapely 2.x installed:

```sh
python3 tools/validate_library.py
kicad-cli sym export svg -o previews/symbols/ GatewayMissing.kicad_sym
kicad-cli fp export svg -o previews/footprints/ --layers F.Cu,F.SilkS,F.Fab,F.CrtYd --sp GatewayMissing.pretty
```

The official footprint copies retain their copper, mask, and paste geometry;
only external 3D-model links were removed. These are library import and geometry
checks, not whole-circuit ERC, routed-board DRC, or manufacturing qualification.

## License

CC BY-SA 4.0 with the KiCad libraries exception. See `LICENSE.md` and
`THIRD-PARTY-NOTICES.txt` for attribution, upstream links, and modifications.
