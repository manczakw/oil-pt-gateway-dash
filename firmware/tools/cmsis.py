"""Fetch only the headers used by this target. Verify cached inputs on every build."""
import hashlib
import os
from pathlib import Path
from urllib.request import urlopen

ST = "STMicroelectronics/cmsis-device-g0/f576c24e123edf3332988ecd49512c0f35f85186/"  # v1.4.5
ARM = "ARM-software/CMSIS_5/2b7495b8535bdcb306dac29b9ded4cfb679d7e5c/"  # 5.9.0
CORE = ARM + "CMSIS/Core/Include/"
files = {
    "ST-LICENSE.md": (ST + "LICENSE.md", "c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4"),
    "Arm-LICENSE.txt": (ARM + "LICENSE.txt", "b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1"),
    "stm32g031xx.h": (ST + "Include/stm32g031xx.h", "336a1cdbbb54593c0d78c4c9440914deac58a523021883b7c96a76e7613f0a90"),
    "system_stm32g0xx.h": (ST + "Include/system_stm32g0xx.h", "20ee999e4431472a7c351e2412537aa0ef7f5f5e499a21a92c1d4cc21f84ebf1"),
    "core_cm0plus.h": (CORE + "core_cm0plus.h", "a09fa9c6b8b21d1920bce15b98aa56182b027e9278cca0b154812bac2aea3cfa"),
    "cmsis_version.h": (CORE + "cmsis_version.h", "184c19fd3ee73632edf35a0b4d49cd48be75fbf49e6ccb19d9db05fa83bea4b3"),
    "cmsis_compiler.h": (CORE + "cmsis_compiler.h", "b51963d271c1571ca3463654c76aa7ea50c4eac5d0a2710df10414ac64d9e0f8"),
    "cmsis_gcc.h": (CORE + "cmsis_gcc.h", "43bfd1fe69fbbc2ca70aaf7d43cc3e20f16e0c7f66e1bdef9b51af6dc14b2617"),
    "mpu_armv7.h": (CORE + "mpu_armv7.h", "29206b52ee02290ed6f5a5415ebd4187de802cf176d9b3cb844390d8e5571372"),
}

directory = Path("build/cmsis")
directory.mkdir(parents=True, exist_ok=True)
for name, (source, expected) in files.items():
    path = directory / name
    if path.exists():
        data = path.read_bytes()
    elif os.environ.get("OIL_LINK_OFFLINE") == "1":
        raise SystemExit(f"Missing {path}. Run make deps online first.")
    else:
        print("Downloading", name, flush=True)
        with urlopen("https://raw.githubusercontent.com/" + source, timeout=30) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != expected:
        raise SystemExit(f"Checksum mismatch for {path}. Inspect the file before retrying.")
    if not path.exists():
        path.write_bytes(data)
