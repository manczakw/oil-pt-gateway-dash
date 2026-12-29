# Oil pressure and temperature gateway

**OIL LINK** is an independent analog circuit emulates the original switch signal for the ECU. It uses a single Bosch PST-F 1 sensor in the factory oil pressure switch port to measure both oil pressure and temperature.

The optional STM32 dashboard displays live readings in bar and °C on a 1.54-inch OLED. The entire screen flashes to flag low pressure, high oil temperature or a sensor fault.

[![OIL LINK rev.1.0.1 FULL assembly with five LEDs along the bottom edge and the OLED connector on the right](pcb/docs/images/board-rev-1.0.1.jpg)](pcb/docs/images/board-rev-1.0.1.jpg)

[PCB design](pcb/README.md) · [Enclosure models](enclosure/README.md) · [Firmware workspace](firmware/README.md) · [Engineering history](docs/README.md)

## PCB block diagram

[![The analog watchdog checks the 5 V rail, sensor supply, branch current and oil pressure before enabling the OEM oil pressure switch emulator. U6 and Q3 provide an isolated output for the original ECU circuit. FULL adds an independent display path.](pcb/docs/images/block-diagram.svg)](pcb/docs/images/block-diagram.svg)

## Snap-fit enclosures

[![Assembled OIL LINK gateway, OLED showing live readings and a flashing low-pressure warning, and Bosch PST-F 1 sensor](enclosure/renders/system.gif)](enclosure/renders/beauty.jpg)

[Print files](enclosure/parts/) · [Assembly guide](enclosure/README.md) · [Bosch sensor STEP](enclosure/reference/bosch-pst-f-1.step) · [All renders](enclosure/renders/)

## Firmware block diagram

[![The STM32 converts ADC samples to oil pressure and temperature, checks for warnings and updates the OLED every time a warning changes.](firmware/dashboard-flow.svg)](firmware/dashboard-flow.svg)

## Design principles

- **One sensor, one oil port.** A Bosch PST-F 1 (`026154401F`) replaces the factory pressure switch. Four sensor wires and the isolated pair for the original switch plug share one harness.
- **Hardware controls the switch.** A 5 V analog watchdog checks sensor voltage, current and pressure. It commands the isolated output closed only when all checks pass. Firmware cannot override it.
- **One PCB, two builds.** FALLBACK runs the watchdog without an MCU. FULL adds an STM32G031 and an SPI OLED interface for live readings.

[KiCad project](pcb/OIL-LINK.kicad_pro) · [Wiring](pcb/docs/wiring.md) · [Order files](pcb/order/README.md) · [Bench checks](pcb/docs/bench-checks.md) · [Firmware notes](firmware/firmware.md)

**License** · © 2026 [manczakw](https://github.com/manczakw). [Apache 2.0](LICENSE) covers the original project work. The [KiCad libraries](pcb/libraries/THIRD-PARTY-NOTICES.txt) and [earlier component library](docs/parts/THIRD-PARTY-NOTICES.txt) retain their own terms.

**Agents** · Read [AGENTS.md](AGENTS.md) and [STATUS.md](STATUS.md) before editing.
