"""Check the bytes that will be programmed, including Thumb entry addresses."""
from pathlib import Path
import struct
import sys

image = Path(sys.argv[1]).read_bytes()
base = 0x08000000
if not 192 < len(image) <= 65536:
    raise SystemExit("Unexpected flash image size")
vectors = struct.unpack_from("<48I", image)
if vectors[0] != 0x20002000:
    raise SystemExit("Initial stack does not match STM32G031G8 SRAM")
for i, addr in enumerate(vectors[1:], 1):
    if i in (4, 5, 6, 7, 8, 9, 10, 12, 13):
        if addr:
            raise SystemExit(f"Reserved vector {i} is not zero")
    elif not (addr & 1 and base + 192 <= addr < base + len(image)):
        raise SystemExit(f"Bad Thumb vector {i}: {addr:#x}")
if len({vectors[1], vectors[3], vectors[15]}) != 3:
    raise SystemExit("Missing reset, fault or tick handler")
print(f"{sys.argv[1]} passes vector checks ({len(image)} bytes)")
