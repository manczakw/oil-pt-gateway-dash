"""Run the linked Thumb images with synthetic I/O. No peripheral timing model."""
import base64
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib

from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_MODE_MCLASS, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_PC, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_CPU_ARM_CORTEX_M0

if not __debug__:
    raise SystemExit("Run smoke.py with Python assertions enabled")

FLASH, SRAM = 0x08000000, 0x20000000
A, B, C = 0x50000000, 0x50000400, 0x50000800
ADC, SPI, IWDG = 0x40012400, 0x40013000, 0x40003000
RCC = 0x40021000
RMVF, PINRSTF, PWRRSTF, IWDGRSTF = 1 << 23, 1 << 26, 1 << 27, 1 << 29
SPI1_BIT = 1 << 12  # APBRSTR2 and APBENR2
CODES = {0: 1551, 6: 2482, 2: 1072, 11: 1624, 13: 1500}
MISSING_EOC = {"no_eoc": 1, "late_eoc": 19, "running_timeout": 39}
LIVE_TRIP = 1056 + 1024 + 513  # Blank, one complete frame, part of the next.
LIVE_FAILURES = ("live_fault", "busy_shutdown", "pulse_timeout")
# CH1116 page-order CRC32 for a 1.1 bar, 138 °C warning with outlined badges.
STEADY = 0xb727dd28
PERIODS = 6
KEY_ON_SCANS = 55


def check_spi(image, case, commands, data, frame_scans):
    name = image + " " + case["name"]
    expected = case["frames"][image]
    due = [scan for scan, _ in expected]
    assert frame_scans == due, (name, frame_scans, due)
    assert len(data) == 1056 + 1024 * len(expected) and not any(data[:1056]), name
    # Eight page commands per frame, with visible columns starting at 4.
    pages = [byte for p in range(8) for byte in (0xb0 | p, 0x10, 4)]
    assert commands[47:] == pages * len(expected), name
    for i, (scan, encoded) in enumerate(expected):
        begin = 1056 + 1024 * i
        frame = bytes(data[begin:begin + 1024])
        pixels = base64.b64decode(encoded, validate=True)
        assert len(pixels) == 1024
        if frame != pixels:
            pos = next(j for j in range(1024) if frame[j] != pixels[j])
            raise AssertionError(f"{name}, scan {scan}, page {pos // 128}, x {pos % 128}: "
                                 f"SPI {frame[pos]:02x}, simulator {pixels[pos]:02x}")
    print(f"{name} passed for {len(case['bursts'])} scans and {len(expected)} frames")


def run(name, fault=None, build=Path("build"), retained=None, cut=None, reset_flags=PWRRSTF,
        case=None):
    scans = {"warnings": 1 + 25 * PERIODS, "recover": 24, "rails": 6, "crank": 27,
             "fall": 4, "cold": KEY_ON_SCANS + 27, "bounce": 9, "reenter": 42}.get(fault, 2)
    if fault in LIVE_FAILURES:
        scans = 12
    if case:
        scans = len(case["bursts"])
    panel = name not in ("bench", "calibrated-bench")
    flash = name in ("dashboard", "calibrated-dashboard")
    pulse_crc = 0xe0a88df2 if flash else 0x5a46c0e8
    error_crc = 0x9876330b if flash else 0x22987e11
    codes = CODES.copy()
    if fault == "profile":
        # 5 bar and 100 C with the fixture described in check_profile.
        codes.update({0: 1533, 6: 2512, 2: 128})
    if fault == "cold":
        codes.update({0: 310, 2: 1712})  # 0 bar, 0 C
    if fault == "brownout":
        codes[13] = 1800  # simulated digital rail below 3 V
    image = (build / f"{name}.bin").read_bytes()
    symbols = subprocess.check_output([sys.argv[1], build / f"{name}.elf"], text=True)
    addresses = {s: int(addr, 16) for addr, _, s in (line.split() for line in symbols.splitlines())}
    uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
    uc.ctl_set_cpu_model(UC_CPU_ARM_CORTEX_M0)
    for base, size in [(FLASH, 65536), (SRAM, 8192), (0x1fff7000, 4096),
                       (A, 4096), (0x40000000, 0x22000), (0xe000e000, 4096)]:
        uc.mem_map(base, size)
    uc.mem_write(FLASH, image)
    uc.mem_write(SRAM, retained if retained is not None else b"\xa5" * 8192)
    sp, pc = struct.unpack_from("<II", image)
    uc.reg_write(UC_ARM_REG_SP, sp)

    def store(addr, value):
        uc.mem_write(addr, struct.pack("<I", value))

    def load(addr):
        return struct.unpack("<I", uc.mem_read(addr, 4))[0]

    store(A, 0xebffffff)  # PA13/14 debug
    store(B, 0xffffffff)
    store(C, 0xffffffff)
    # Inject a CSR snapshot, independent of supply and watchdog behavior.
    store(RCC + 0x60, reset_flags)
    store(A + 16, 0x100 if fault == "sensor" else 0x102)
    uc.mem_write(0x1fff75aa, struct.pack("<H", 1650))
    if fault == "watchdog_wait":
        store(IWDG + 12, 3)  # PVU and RVU stay high
    store(SPI + 8, 0 if fault == "no_txe" else 2)
    outputs = {A: 0, B: 0, C: 0}
    channels, commands, data, frame_scans = [], [], [], []
    reloads = calibrations = status = 0
    clear_requests = 0
    analog_at = reset_released_at = None
    interrupted = spi_reset = False

    def interrupt(stage):
        nonlocal interrupted
        if cut == stage:
            interrupted = True
            uc.emu_stop()

    def check_invalid():
        # bench.latest, through the two high-resolution oil readings.
        values = struct.unpack("<iiIIIIii", uc.mem_read(addresses["bench"] + 24, 32))
        assert values == (-1, -100, 0, 0, 0, 1, -1, -1000), values
        # No raw codes, extrema or durations from the preceding good scan.
        assert not any(uc.mem_read(addresses["bench"] + 68, 16))
        limits = struct.unpack("<iiiiII", uc.mem_read(addresses["bench"] + 108, 24))
        assert limits == (-1, -1, -1000, -1000, 0, 0), limits

    def check_stop(reason, failed_round=0):
        at = addresses["bench"] + 132
        assert load(at) == failed_round and uc.mem_read(at + 4, 1)[0] == reason

    def check_display_low():
        # Check ownership too. Low output latches alone do not rule out SPI AF.
        for port, pin in [(A, 4), (A, 5), (A, 7), (B, 1), (C, 6)]:
            assert (load(port) >> (pin * 2)) & 3 == 1
            assert not outputs[port] & (1 << pin)

    def write(cpu, access, addr, size, value, user):
        nonlocal status, reloads, calibrations
        nonlocal clear_requests, analog_at, reset_released_at, spi_reset
        if addr in (A + 24, B + 24, C + 24):
            port = addr - 24
            outputs[port] = (outputs[port] | (value & 65535)) & ~(value >> 16)
            if port == B and value & 16:  # U8 enabled
                assert analog_at is None and calibrations == 8 and load(ADC + 180) == 40
                assert not outputs[B] & 32
                analog_at = load(addresses["ticks"])
                for gpio, pin in [(A, 0), (A, 2), (A, 6), (B, 7)]:
                    assert (load(gpio) >> (pin * 2)) & 3 == 3
                    assert (load(gpio + 12) >> (pin * 2)) & 3 == 0
            if port == A and value & (8 | (8 << 16)):  # U10 enable preload or shutdown
                check_display_low()
                if value & 8:
                    assert panel and not channels and reset_released_at is None
                elif panel:
                    interrupt("shutdown")
            if port == C and value & 64:  # PC6 releases the OLED
                assert reset_released_at is None and outputs[A] & 0x18 == 0x18
                assert load(SPI) & 64 and not commands and not channels
                reset_released_at = load(addresses["ticks"])
                assert reset_released_at - analog_at >= 50
                interrupt("release")
        elif addr == RCC + 0x60 and value & RMVF:
            assert load(addresses["bench"]) == reset_flags and not reloads
            clear_requests += 1
        elif addr == RCC + 0x30 and value & SPI1_BIT:
            assert not outputs[C] & 64
            spi_reset = True
        elif addr == SPI and value & 64:
            assert outputs[A] & 0x18 == 0x18 and not outputs[C] & 64
            assert analog_at is not None
        elif addr == ADC:
            status &= ~value
        elif addr == ADC + 40 and fault != "no_ccrdy":
            status |= 1 << 13  # channel configuration ready
        elif addr == ADC + 8:
            if value & (1 << 31):
                assert not outputs[B] & 0x30 and not channels
                calibrations += 1
                store(ADC + 180, 39)
                if calibrations == 4:
                    interrupt("calibration")
            if value & 1 and fault != "no_adrdy":
                status |= 1
            if value & 4:
                assert outputs[B] & 16 and not outputs[B] & 32
                if not channels:
                    assert load(addresses["ticks"]) - analog_at >= 50
                    if panel and outputs[A] & 8:
                        assert commands[46] == 0xaf and len(data) >= 1056
                    else:
                        check_display_low()
                assert (load(A) >> 12) & 3 == 3  # PA6 never became MISO
                assert load(ADC + 16) == (1 << 30 | 1 << 29)  # PCLK/2 and LFTRIG
                assert load(ADC + 20) == 7
                mask = load(ADC + 40)
                channel = mask.bit_length() - 1
                assert mask == 1 << channel
                channels.append(channel)
                if len(channels) == 27:
                    interrupt("conversion")
                if fault == "overrun" and len(channels) == 20:
                    # Inject a full missed period before a completed round
                    # can be published. This does not model ADC timing.
                    store(addresses["ticks"], load(addresses["ticks"]) + 20)
                if len(channels) != MISSING_EOC.get(fault):
                    code = codes[channel]
                    if case:
                        scan, pos = divmod(len(channels) - 1, 20)
                        code = case["bursts"][scan]["codes"][pos]
                    if fault == "last_round" and len(channels) > 35:
                        code = {0: 583, 2: 49}.get(channel, code)
                    if fault == "bounce" and reloads % 2 == 0 and len(channels) % 20 == 8:
                        code = 4095  # NTC invalid only in round two
                    store(ADC + 64, code)
                    status |= 4
                    if fault == "adc_ovr" and len(channels) == 29:
                        status |= 1 << 4
        elif addr == SPI + 12:
            assert len(channels) % 20 == 0  # never transfer during acquisition
            assert size == 1 and outputs[A] & 8 and outputs[C] & 64
            assert not outputs[A] & 16
            assert load(SPI) & 64
            if not commands:
                assert load(addresses["ticks"]) - reset_released_at >= 10
                assert not outputs[B] & 2 and value == 0xae
            if not outputs[B] & 2 and value == 0xaf:
                assert len(data) == 1056 and not any(data)
            assert (load(A) >> 10) & 63 == 0b101110  # AF, analog, AF
            if outputs[B] & 2 and len(data) >= 1056:
                pos = len(data) - 1056
                if case:
                    # Check the three address bytes precede each 128-byte page.
                    assert len(commands) == 47 + 3 * (pos // 128 + 1)
                if pos % 1024 == 0:
                    frame_scans.append(reloads)
            (data if outputs[B] & 2 else commands).append(value)
            if len(data) == 529:
                interrupt("blank")
            if len(data) == LIVE_TRIP:
                interrupt("frame")
                if fault in ("live_fault", "busy_shutdown"):
                    store(A + 16, 2)  # PA8 asserted during live transfer
                    if fault == "busy_shutdown":
                        store(SPI + 8, 2 | 128)  # BSY stays set
                elif fault == "pulse_timeout":
                    store(SPI + 8, 128)  # TXE stuck low during the pulse, PA8 healthy
            if fault == "display" and len(data) == 5:
                store(A + 16, 2)
        elif addr == IWDG and value == 0xaaaa:
            check_stop(0)
            reloads += 1
            assert clear_requests == 1 and load(addresses["bench"] + 8) == reloads - 1
            if reloads == 1:
                check_invalid()
                check_display_low()
                assert (load(A) >> 6) & 3 == 1  # PA3 owns U10
                assert (load(B) >> 8) & 15 == 5  # PB4 and PB5 outputs
                assert bool(outputs[A] & 8) == panel and not outputs[C] & 64
                assert not calibrations and not outputs[B] & 0x30
            elif case:
                # The reload follows publication. Compare even the scans
                # where no display transfer is due.
                assert len(data) == 1056 + 1024 * len(frame_scans)
                assert len(commands) == 47 + 24 * len(frame_scans)
                reading = struct.unpack("<Iii", uc.mem_read(addresses["bench"] + 44, 12))
                expected = case["bursts"][reloads - 2]["reading"]
                assert list(reading) == expected, (case["name"], reloads - 1, reading, expected)
            if fault == "drop" and reloads == 2:
                store(A + 16, 0x100)
            if fault == "reenter" and reloads in (2, 3, 25):
                # PA1 recovers long enough to clear ERR, then drops again
                # 460 ms after the first pulse started.
                store(A + 16, 0x102 if reloads == 3 else 0x100)
            if reloads == 2 and (fault in ("warnings", "running_timeout") or
                                 fault in LIVE_FAILURES or cut in ("conversion", "frame")):
                codes.update({0: 583, 2: 49})  # 1.1 bar, 138 C
            if fault in LIVE_FAILURES and reloads == 3:
                # Even if PA8 and SPI recover, no retry is permitted before reset.
                store(A + 16, 0x102)
                store(SPI + 8, 2)
                codes.update(CODES)
            if fault == "cold" and reloads == KEY_ON_SCANS + 1:
                codes[0] = 1551
            if fault == "bounce" and reloads == 3:
                codes[2] = 49
            if fault == "fall" and 2 <= reloads <= 4:
                codes[0] = {2: 1154, 3: 583, 4: 310}[reloads]
            if fault == "crank":
                # Dip on PB7 alone, then excitation loss, bad VDDA and PA1.
                # Neither VBAT nor pressure implies a running engine.
                if 2 <= reloads <= 7:
                    p, t, _, _, vin, flags = struct.unpack(
                        "<iiIIII", uc.mem_read(addresses["bench"] + 24, 24))
                    assert (p, t, flags) == {2: (50, 20, 0), 3: (50, 20, 0),
                                              4: (-1, 20, 16), 5: (-1, -100, 2),
                                              6: (-1, -100, 4), 7: (50, 20, 0)}[reloads]
                    if reloads == 3:
                        assert 5900 < vin < 6100
                if reloads == 2:
                    codes[11] = 677
                if reloads == 3:
                    codes[6] = 2234
                if reloads == 4:
                    codes[13] = 1800
                if reloads == 5:
                    codes.update(CODES)
                    store(A + 16, 0x100)
                if reloads == 6:
                    store(A + 16, 0x102)
            if fault == "rails":
                # Same 5 bar and 186.6 ohms across a step in both rails.
                if reloads == 1:  # VDDA 3.0 V, J2.3 4.8 V
                    codes.update({0: 1638, 6: 2621, 2: 130, 13: 1650})
                else:
                    result = struct.unpack("<iiII", uc.mem_read(addresses["bench"] + 24, 16))
                    vdda, supply = (3000, 4800) if reloads == 2 else (3600, 5200)
                    assert result[:3] == (50, 100, vdda) and abs(result[3] - supply) <= 1
                    codes.update({0: 1479, 6: 2366, 2: 109, 13: 1375})

    def read(cpu, access, addr, size, value, user):
        if addr == ADC:
            store(addr, status)
        elif addr == ADC + 8:
            stuck = fault == "calibration_wait" and calibrations == 4
            store(addr, 1 << 28 | (int(stuck) << 31))

    uc.hook_add(UC_HOOK_MEM_WRITE, write, begin=0x40000000, end=C + 32)
    uc.hook_add(UC_HOOK_MEM_READ, read, begin=ADC, end=ADC + 8)
    systick = struct.unpack_from("<I", image, 60)[0]
    injected = False
    for tick in range(400 + scans * 25):
        # WFI ends an emulation slice. Advance the software timebase between
        # slices and during polling loops without assuming cycle accuracy.
        uc.emu_start(pc | 1, FLASH + len(image), count=16000)
        if interrupted:
            break
        pc = uc.reg_read(UC_ARM_REG_PC)
        if fault == "pulse":
            store(A + 16, 2 if tick == 30 else 0x102)
        if fault in ("recover", "startup"):
            # One PA1 low tick between conversions or during power-up.
            low = (reloads == 2 and not injected) if fault == "recover" else tick == 30
            injected |= low
            store(A + 16, 0x100 if low else 0x102)
        context = uc.context_save()
        uc.reg_write(UC_ARM_REG_LR, FLASH + 1)
        uc.emu_start(systick, FLASH, count=100)
        uc.context_restore(context)
        if fault == "recover":
            store(A + 16, 0x102)
        if reloads > scans:
            break

    assert (load(A) & 0x3c000000) == (0xebffffff & 0x3c000000)
    assert clear_requests == 1 and load(addresses["bench"]) == reset_flags
    if cut is not None:
        # Stop on the selected register write. No shutdown code runs after
        # this point. Only SRAM will be presented to the next reset vector.
        completed = int(cut in ("conversion", "frame", "shutdown"))
        assert interrupted and reloads == completed + 1
        assert load(addresses["bench"] + 8) == completed
        if completed:
            assert struct.unpack("<ii", uc.mem_read(addresses["bench"] + 24, 8)) == (50, 20)
            assert len(channels) == (27 if cut == "conversion" else 40)
        else:
            check_invalid()
            assert not channels
        print(name, "interrupted at", cut, "passed")
        return bytes(uc.mem_read(SRAM, 8192))

    init_failures = {"watchdog_wait": 0, "calibration_wait": 4, "no_adrdy": 8}
    if fault in init_failures:
        assert calibrations == init_failures[fault] and not channels and not data
        assert reloads == int(fault != "watchdog_wait") and not load(addresses["bench"] + 8)
        check_stop(1 if fault == "watchdog_wait" else 2)
        check_invalid()
        check_display_low()
        assert not outputs[B] & 16 and not outputs[A] & 8
        print(name, fault, "passed")
        return bytes(uc.mem_read(SRAM, 8192))

    assert calibrations == 8 and load(ADC + 180) == 40
    failures = {**MISSING_EOC, "overrun": 20, "no_ccrdy": 0, "adc_ovr": 29}
    if fault in failures:
        expected = failures[fault]
        completed = int(expected > 20)
        if fault == "overrun":
            check_stop(4)
        else:
            check_stop(3, (max(1, expected) - 1) % 20 // 5 + 1)
        assert reloads == completed + 1 and channels == (list(CODES) * 8)[:expected]
        assert load(addresses["bench"] + 8) == completed and not outputs[B] & 16
        check_invalid()
        check_display_low()
        assert not outputs[A] & 8 and not outputs[C] & 64
        assert len(frame_scans) == completed and not load(RCC + 0x40) & SPI1_BIT
    else:
        assert reloads == scans + 1 and channels == list(CODES) * 4 * scans
        assert load(addresses["bench"] + 8) == scans
        # No controller-wide all-on or inverse mode. The framebuffer
        # contains the complete image even during the optional flash.
        assert 0xa5 not in commands and 0xa7 not in commands
        if case:
            assert load(addresses["bench"] + 12) == 0  # no missed periods
            check_spi(name, case, commands, data, frame_scans)
            return
        values = struct.unpack("<ii", uc.mem_read(addresses["bench"] + 24, 8))
        expected = {"sensor": (-1, -100), "drop": (-1, -100), "reenter": (-1, -100),
                    "warnings": (11, 138), "rails": (50, 100), "profile": (50, 100),
                    "fall": (0, 20), "brownout": (-1, -100), "cold": (50, 0),
                    "bounce": (50, 138), "last_round": (40, 49)}
        assert values == expected.get(fault, (50, 20)), values
        if fault == "profile":
            # Board J2.3 and estimated sensor-end voltages from Reading.
            board = load(addresses["bench"] + 24 + 12)
            sensor = load(addresses["bench"] + 24 + 40)
            assert abs(board - 5000) <= 1 and board - sensor == 23
        if not panel or fault in ("no_txe", "display", "pulse") or fault in LIVE_FAILURES:
            check_display_low()
            assert not outputs[A] & 8 and not load(RCC + 0x40) & SPI1_BIT
            assert not load(RCC + 0x30) & SPI1_BIT
            assert spi_reset == (fault in ("no_txe", "busy_shutdown", "pulse_timeout"))
            if fault in LIVE_FAILURES:
                assert frame_scans == [1, 2] and len(data) == LIVE_TRIP
                # Check the first 513 bytes of the actual LOW + HOT pulse.
                prefix_crc = 0xb6ba4816 if flash else 0xb0cf62f2
                assert zlib.crc32(bytes(data[-513:])) == prefix_crc
                reason = 3 if fault == "pulse_timeout" else 2  # SPI_FAILED or FLAG_LOW
                assert load(addresses["bench"] + 20) == reason
            else:
                assert len(data) == (5 if fault == "display" else 0)
        else:
            assert commands[0] == 0xae and commands[46] == 0xaf
            assert len(data) >= 2080 and (len(data) - 1056) % 1024 == 0
            assert not any(data[:1056])
            assert commands[22:25] == [0xb0, 0x10, 0] and commands[47:50] == [0xb0, 0x10, 4]
            frames = [bytes(data[i:i+1024]) for i in range(1056, len(data), 1024)]
            hashes = [zlib.crc32(f) for f in frames]
            if fault == "cold":
                assert frame_scans[0] == 1 and frame_scans[-1] == KEY_ON_SCANS + 26, frame_scans
                # Key-on 0 bar, 0 °C and steady LOW across two whole periods.
                assert all(h == 0xe6c294e6 for s, h in zip(frame_scans, hashes) if s <= KEY_ON_SCANS)
                assert all(sum(b.bit_count() for b in frame) < 4096 for frame in frames)
                def pressure_badge(frame):
                    return any(frame[p * 128 + x] & mask for x in range(29, 61)
                               for p, mask in enumerate((0xf8, 0xff, 0x07)))
                assert pressure_badge(frames[0]) and not pressure_badge(frames[-1])
            elif fault == "crank":
                assert frame_scans[:3] == [1, 3, 4] and 26 in frame_scans, frame_scans
                assert hashes[2] == error_crc
                assert all(frame != frames[0] for frame in frames[1:frame_scans.index(26)])
                assert frames[frame_scans.index(26)] == frames[0] == frames[-1]
            elif fault == "bounce":
                assert frame_scans == [1, 2, 3, 4, 9], frame_scans
                assert frames[1] == frames[3] == frames[4] and frames[2] != frames[1]
            elif fault == "fall":
                assert frame_scans == [1, 2, 3, 4] and len(set(hashes)) == 4
            elif fault == "last_round":
                assert frame_scans == [1, 2] and hashes[1] == pulse_crc
            elif fault == "profile":
                assert len(frames) == 1 and any(frames[0])
            elif fault == "rails":
                assert len(frames) == 2 and frames[0] == frames[1]
            elif fault == "warnings":
                # Six complete 500 ms periods with LOW + HOT held. At
                # 20 ms per scan the pulsed phase lasts 12 scans, steady 13.
                assert frame_scans[:2] == [1, 2]
                changes = [i for i in range(1, len(frames)) if frames[i] != frames[i-1]]
                due = [base + offset for base in range(2, scans, 25) for offset in (0, 12)]
                assert [frame_scans[i] for i in changes] == due
                assert [hashes[i] for i in changes] == [pulse_crc, STEADY] * PERIODS
                if flash:
                    assert frames[1] == bytes(b ^ 255 for b in frames[changes[1]])
            elif fault == "reenter":
                # ERR must show immediately on re-entry but its second
                # pulse waits until 500 ms from the first pulse start.
                changes = [i for i in range(1, len(frames)) if frames[i] != frames[i-1]]
                # SysTick may latch PA1 again during the first ERR transfer.
                recovery = frame_scans[changes[2]]
                assert recovery in (23, 24)
                assert [frame_scans[i] for i in changes] == [2, 14, recovery, 25, 27, 39]
                steady = 0xcff963d1  # both outlined ERR badges
                assert [hashes[i] for i in changes] == [
                    error_crc, steady, hashes[0], steady, error_crc, steady]
            elif fault in ("sensor", "drop", "recover", "brownout"):
                assert hashes[0 if fault in ("sensor", "brownout") else 1] == error_crc, hashes
                if fault == "recover":
                    assert frame_scans[:2] == [1, 2]
                    assert frames[-1] == frames[0] and frames[1] != frames[0]
            else:
                assert len(frames) == 1
                assert sum(b.bit_count() for b in frames[0]) == (40 if name == "corners" else 1478)
    print(name, fault or "nominal", "passed")
    return bytes(uc.mem_read(SRAM, 8192))


def check_profile():
    # Never overwrite a real calibration with the synthetic fixture.
    # R3/R54 = 9.9/10.1 kΩ and R72/R73 = 29.7/20.2 kΩ at VDDA 3.3 V.
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        for path in ("src", "tools", "build/cmsis"):
            shutil.copytree(path, root / path)
        for path in ("Makefile", "stm32g031g8.ld"):
            shutil.copyfile(path, root / path)
        subprocess.run([sys.executable, "tools/calibrate.py",
                        "--vdda-mv", "3300", "--pressure-mv", "2500", "--in0", "1535.625",
                        "--excitation-mv", "5000", "--in6", "2511.66", "--bias-mv", "2488",
                        "--pullup-ohm", "4747", "--feed-uv", "14000", "--return-uv", "9000",
                        "--pressure-uv", "1200", "--ntc-lead-deciohm", "6"],
                       cwd=root, check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["make", "-s", "calibrated", "bench", "dashboard"],
                       cwd=root, check=True, stdout=subprocess.DEVNULL)
        for image in ("bench", "dashboard"):
            nominal = Path("build") / f"{image}.bin"
            assert (root / nominal).read_bytes() == nominal.read_bytes()
            run("calibrated-" + image, "profile", root / "build")
        run("calibrated-dashboard", "sensor", root / "build")


if sys.argv[2:] == ["--compare"]:
    cases = json.loads(subprocess.check_output(["node", "tests/spi_cases.js"]))
    count = sum(len(c["bursts"]) for c in cases)
    for image in ("dashboard", "dashboard-edge"):
        for scenario in cases:
            run(image, case=scenario)
        sent = sum(len(c["frames"][image]) for c in cases)
        print(f"{image} matches WebAssembly across {count} scans, {sent} frames, {sent * 1024} bytes")
    sys.exit(0)

for target in ("bench", "corners", "dashboard", "dashboard-edge"):
    run(target)
for case in ("cold", "warnings", "reenter", "no_txe", *LIVE_FAILURES):
    run("dashboard-edge", case)
for case in ("rails", "sensor", "drop", "startup", "recover", "reenter", "last_round",
             "crank", "bounce", "fall", "display", "pulse", "no_txe", "no_eoc", "late_eoc",
             "overrun", "running_timeout", *LIVE_FAILURES,
             "watchdog_wait", "calibration_wait", "no_adrdy", "no_ccrdy", "adc_ovr"):
    run("dashboard", case)
# Restart twice with previous SRAM contents, including the framebuffer.
retained = run("dashboard", "warnings")
retained = run("dashboard", "brownout", retained=retained)
retained = run("dashboard", "cold", retained=retained, reset_flags=IWDGRSTF)
# Successive resets with dirty SRAM. The emulator recreates the peripheral
# state and starts the linked Reset_Handler on each pass through run().
for stage in ("calibration", "release", "blank", "conversion", "frame", "shutdown"):
    retained = run("dashboard", "busy_shutdown" if stage == "shutdown" else None,
                   retained=retained, cut=stage, reset_flags=PINRSTF | PWRRSTF)
run("dashboard", retained=retained, reset_flags=PINRSTF | IWDGRSTF)
check_profile()
