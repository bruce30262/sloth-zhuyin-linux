"""Download only the pinned inputs. The offline build validates all inputs again."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

cache = Path(sys.argv[1])
lock = json.loads(Path("downstream/dependencies.lock").read_text())
for name, item in lock["downloads"].items():
    dest = cache / name
    if dest.exists():
        with dest.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() == item["sha256"]:
                continue
    with TemporaryDirectory(dir=cache) as work:
        tmp = Path(work) / name
        subprocess.run(["curl", "--proto", "=https", "--retry", "3", "-fsSL",
                        item["url"], "-o", tmp], check=True)
        if hashlib.sha256(tmp.read_bytes()).hexdigest() != item["sha256"]:
            sys.exit(f"Checksum mismatch: {name}")
        tmp.replace(dest)
