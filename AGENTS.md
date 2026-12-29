# Gateway working conventions

Start with [STATUS.md](STATUS.md), the [design guide](pcb/README.md) and the [PCB instructions](pcb/AGENTS.md). Read the current schematic and board before relying on any report.

## Scope

- Keep the KiCad project in [pcb/](pcb/README.md), mechanical models in [enclosure/](enclosure/README.md) and firmware in [firmware/](firmware/README.md). Open [OIL-LINK.kicad_pro](pcb/OIL-LINK.kicad_pro) with its own local tables, rules and libraries. Check [STATUS.md](STATUS.md) for the current revision. Use the two named build variants.
- [Engineering history](docs/README.md) keeps earlier reports, supplier evidence and calculation scripts. The current main branch starts at the Rev J snapshot. Use the [local recovery bundles](docs/README.md#recover-earlier-files) for older commit IDs. Keep the checkout to one KiCad project. Use the live pinout, named variants, verification tools and order files for the revision being built. Reproduce historical tests in a separate temporary directory.
- The [current budget](pcb/order/budget-2026-12-28.md) is **400 zł maximum delivered for one FULL first**, including the PCB order, shipping and taxes. Keep the MCU, OLED interface and hardware pressure decision. The earlier two-FULL cart is a comparison. Check pack sizes, grade, availability and all import charges. Omitting plugs or the stencil remains an option to discuss.
- The cabin installation near the shifter uses fused ignition-switched 12 V, preferably live during cranking. Keep the OLED cable short. The sensor and isolated switch harness go to the engine bay. Check the actual FLRY-B wire and fuse coordination. The first vehicle target is an Audi A4 B7 BGB. Do not assume compatibility with another car.
- Keep the hardware pressure decision independent of the digital rail, MCU and firmware. A powered or stalled MCU must never command closure. Fit all six [RAW_OK links](pcb/docs/bench-checks.md#raw_ok-debug-links) in both variants. Follow the [bench link table](pcb/docs/bench-checks.md#bench-debug-links) for the current PCB. The instruction to fit only R134 on FULL and none of the six additional links on FALLBACK applies to Rev G. Keep bypass pads out of all stencils. Use an isolated receiver simulator and current-limited supplies for bench tests. There is no vehicle or production approval.

## Change and release workflow

- Keep the schematic organized on a 1.27 mm grid, with readable inputs on the left and outputs on the right. Inspect full pages and changed blocks in an exported PDF. Compare pin membership and BOM data across changes. Regenerate both PDFs and the offline kit with `tools/export-order.py` from `pcb/`. Leave PDFs, ZIPs and `production/` out of Git.
- Preserve locked mechanical and connector anchors, the four-layer ECU exclusion, the continuous reference plane, straight tracks and disabled teardrops. Review manufacturer placement and return paths before changing power circuitry. Refill and inspect copper, then check saved and refilled DRC with schematic parity.
- Follow the [verification commands](pcb/tools/README.md) after edits. Preserve local KiCad recovery repositories, editor state and automatic backups outside version control.
- Keep personal contact details, workstation paths, chat IDs and local Git bundles out of tracked files. Use the project’s GitHub no-reply address for commits. Preserve the [project license](LICENSE) and separate library notices.
- Update the relevant Markdown alongside each change. Keep [STATUS.md](STATUS.md) short, dated and explicit about revision, measurements, calculations, supplier snapshots, unresolved risks and next steps. Keep detailed evidence beside the design.
- Commit small verified changes with concise messages. Keep unrelated work separate. Push completed changes on main to origin/main by normal fast-forward and verify the remote hash unless the user asks for local work only.
