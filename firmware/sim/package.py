"""Bundle the simulator so it also works offline from a file URL."""
from base64 import b64encode
from pathlib import Path
import sys

source = Path(__file__).parent
wasm, output = map(Path, sys.argv[1:])
page = (source / "index.html").read_text(encoding="utf-8")
for name in ("style.css", "replay.js", "electrical.js", "app.js"):
    page = page.replace("{{" + name + "}}", (source / name).read_text(encoding="utf-8"))
page = page.replace("{{wasm}}", b64encode(wasm.read_bytes()).decode("ascii"))
output.write_text(page, encoding="utf-8")
