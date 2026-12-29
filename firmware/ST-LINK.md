# Program OIL LINK from Linux through ST-LINK

**29 December 2026 · FULL rev.1.0.1 · STM32G031G8U3**

Linux → USB → Nucleo ST-LINK/V2-1 → SWD → OIL LINK J4 → U4.

Use only the Nucleo's programmer section. The firmware runs on the
assembled OIL LINK board. Keep the Nucleo application MCU disconnected
from the probe. Do not copy firmware onto the Nucleo USB drive.

## Prepare Linux

On Debian or Ubuntu, install any missing tools. Build the first image
from the repository root. This step does not access the probe.

```sh
sudo apt install build-essential python3 gcc-arm-none-eabi binutils-arm-none-eabi openocd gdb-multiarch
cd firmware
make bench
```

## Connect the external target

Check the Nucleo's printed board reference before changing jumpers.
The following instructions apply to **MB1136** with ST-LINK/V2-1,
including NUCLEO-L476RG and NUCLEO-F103RB. If the board reference
differs, check its own external SWD pinout and reset routing first.

Follow the [Rev J supply
and isolation checks](../pcb/docs/bench-checks.md#full-supply-and-adc-checks)
on the assembled FULL board. Disconnect power and USB before changing any
connections. Do not attach the vehicle, Bosch sensor or OLED for first flash.

For MB1136, [ST UM1724 §7.4.5, Table 5](https://www.st.com/resource/en/user_manual/dm00105823-stm32-nucleo64-boards-mb1136-stmicroelectronics.pdf#page=19)
requires removing **both CN2 jumpers** to route SWD externally. For external
NRST on CN4.5, **SB12 must be open**. This is a solder bridge on the Nucleo.
Opening it disconnects the onboard MCU reset from ST-LINK.

Wire by pin number. The connector order differs. On OIL LINK, seen from
above with J1 upper left, the square J4.1 pad is on the right. J4 is five
bare holes on 2.54 mm centers. Use a secure fixture.

| Nucleo CN4 | Signal | OIL LINK J4 |
|---:|---|---:|
| 1 | VDD_TARGET, target reference only | 1 |
| 2 | SWCLK | 3 |
| 3 | Board ground | 5 |
| 4 | SWDIO | 2 |
| 5 | NRST, SB12 open | 4 |
| 6 | Reserved | Leave disconnected |

Power OIL LINK independently from the current-limited fixture. Never feed
J4.1 from a Nucleo supply pin. Never join J2.1 to probe ground. Check
approximately 3.3 V at J4.1 relative to J4.5 with a meter before starting
SWD. The [MB1136 C04 schematic, sheet 4](https://www.st.com/resource/en/schematic_pack/mb1136-default-c04_schematic.pdf#page=4)
shows the onboard supply sensing path. A voltage reported by ST-LINK
alone cannot establish that U4 has power. Avoid driving an unpowered U4.

## Program and inspect U4

Run these separately, from `firmware/`, once the wiring and fixture are
ready. [OpenOCD](tools/oil-link.cfg) connects under reset at a requested
400 kHz. Only one probe should be attached.

| Command | Effect |
|---|---|
| `make probe-oil` | Reset and halt U4, check family and flash density, then exit without writing flash. Treat U4 as halted. |
| `make flash-bench` | Repeat checks, erase affected pages, program and verify the first-flash image, then reset and run. |
| `make debug-oil` | Check and halt U4 and keep the OpenOCD server running for GDB. |
| `make flash-corners` | Later, program the static panel test after the unloaded and dummy-load checks. |
| `make flash-dashboard-edge` | Program the lower-coverage edge pulse after checking orientation, startup current and rail stability. |
| `make flash-dashboard` | Program full flash for the [monitored bench test](PCB-SUGGESTIONS.md#4-oled-current-limit) with stable simulated inputs. |

With a [measured local profile](CALIBRATION.md), the separate commands
`make flash-calibrated-bench` and `make flash-calibrated-dashboard` use
the same checks and program the corresponding `build/calibrated-*.elf`.
Match GDB to the programmed image. Ordinary flash commands always use
the nominal builds. Both regular and calibrated dashboards flash
continuously on an active ERR, including disconnected inputs. Avoid
halting U4 on a bright frame.

The expected [family code](https://github.com/openocd-org/openocd/blob/v0.12.0/src/flash/nor/stm32l4x.h)
is `0x466` with 64 KiB flash. Other G03x/G04x parts can match. Check
U4's marking and the physical connections as well. After the first flash
verify a cold boot with SWD disconnected as described in the
[first-board instructions](README.md#first-board).

For a separate diagnostic run, start `make debug-oil`. In a second terminal
from `firmware/`, run `gdb-multiarch build/bench.elf` with the matching
firmware loaded. In GDB run `target extended-remote localhost:3333`, then
`continue`. Interrupt with Ctrl+C once sampling has started and use the
[SWD observations](README.md#swd-observations). A halted display can
show stale data. Reset before taking another measurement.

If OpenOCD cannot open the probe, check that Linux sees the ST-LINK with
`lsusb`, close other debug sessions and check the package's
`60-openocd.rules` and USB permissions. Reconnect USB after installing the
rules. Use a normal user account for Make and OpenOCD.

## Verification so far

OpenOCD 0.12.0 parsed the STM32G0 configuration. Simulated command tests
covered correct and incorrect target IDs, flash size rejection and unknown
image rejection. GDB 16.3 read the ELF symbols. Physical SWD, reset,
programming and measurements on the assembled board remain untested.
