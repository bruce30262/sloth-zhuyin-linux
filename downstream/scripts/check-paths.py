"""Reject home paths in extracted payloads without printing private strings."""
import gzip
import os
from pathlib import Path
import re
import sys

HOME = re.compile(rb"(?:/(?:home|Users)/|[A-Za-z]:[\\/]+Users[\\/]+)[^/\\\x00\r\n]{1,255}[/\\]", re.I)


def contains_home(data):
    if HOME.search(data):
        return True
    # UTF-16 strings embedded in binaries.
    return (b"/\0" in data or b"\\\0" in data) and bool(HOME.search(data.replace(b"\0", b"")))


def check(root):
    count = 0
    for path in root.rglob("*"):
        if path.is_symlink():
            data = os.fsencode(os.readlink(path))
        elif path.is_file():
            data = path.read_bytes()
            if data.startswith(b"\x1f\x8b"):
                data = gzip.decompress(data)
        else:
            continue
        count += 1
        if contains_home(b"/" + os.fsencode(path.relative_to(root))) or contains_home(data):
            sys.exit(f"Private home path detected in payload entry {count} (redacted)")
    if not count:
        sys.exit("No payload to scan")
    print(f"Checked {count} entries for private paths")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
