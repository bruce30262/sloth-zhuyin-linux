"""Record a freshly built artifact without re-signing stale files in out/."""
import fcntl
import hashlib
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile

artifact = Path(sys.argv[1])
match = re.fullmatch(r"(fcitx5-sloth_\d+\.\d+\.\d+-\d+_)(amd64\.deb|x86_64\.flatpak)", artifact.name)
if not match:
    sys.exit(f"Unexpected package name: {artifact.name}")
checksums = artifact.parent / "SHA256SUMS"
with (artifact.parent / ".checksums.lock").open("a") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    hashes = {}
    if checksums.exists():
        for line in checksums.read_text().splitlines():
            digest, _, name = line.partition("  ")
            if (name in {match[1] + ext for ext in ("amd64.deb", "x86_64.flatpak")}
                    and (artifact.parent / name).is_file()):
                hashes[name] = digest
    with artifact.open("rb") as stream:
        hashes[artifact.name] = hashlib.file_digest(stream, "sha256").hexdigest()
    with NamedTemporaryFile("w", dir=artifact.parent, delete=False) as output:
        for name in sorted(hashes):
            print(f"{hashes[name]}  {name}", file=output)
    temp = Path(output.name)
    temp.chmod(0o644)
    temp.replace(checksums)
