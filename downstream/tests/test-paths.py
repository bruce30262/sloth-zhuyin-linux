import gzip
from pathlib import Path
import subprocess
import sys
import tempfile

scanner = Path(__file__).resolve().parents[1] / "scripts/check-paths.py"
with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    file = root / "binary"
    file.write_bytes(b"/app/addons/Sloth /usr/lib /tmp/build")
    subprocess.run([sys.executable, scanner, directory], check=True)
    for sample in (b"/home/example/src", b"/Users/example/src", rb"C:\Users\example\src",
                   "/home/example/src".encode("utf-16le"), gzip.compress(b"/home/example/src")):
        file.write_bytes(b"\x00ELF" + sample if not sample.startswith(b"\x1f\x8b") else sample)
        run = subprocess.run([sys.executable, scanner, directory], capture_output=True)
        assert run.returncode == 1 and b"redacted" in run.stderr
        assert b"example" not in run.stderr + run.stdout
