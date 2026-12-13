"""Test the same local Debian package in each pinned Ubuntu image."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import sys

here = Path(__file__).resolve().parent
lock = json.loads((here.parent / "dependencies.lock").read_text())
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("deb", type=Path)
args = parser.parse_args()
deb = args.deb.resolve(strict=True)
sha = hashlib.sha256(deb.read_bytes()).hexdigest()
print(f"{deb.name} SHA256 {sha}", flush=True)
releases = lock["test_images"]
if lock["build"]["ubuntu"] not in releases:
    sys.exit("Missing build distribution in test matrix")


def test(release):
    log = deb.with_name(f"{deb.stem}-ubuntu-{release}.log")
    with log.open("w") as out:
        result = subprocess.run([here / "test-deb.sh", deb, release, sha],
                                stdout=out, stderr=subprocess.STDOUT)
    lines = log.read_text(errors="replace").splitlines()
    if result.returncode:
        print(f"Ubuntu {release} FAIL ({log})", *lines[-40:], sep="\n")
    else:
        print(f"Ubuntu {release} PASS ({log})",
              *(line for line in lines if line.startswith(("Ubuntu ", "fcitx5\t", "libc6\t", "{'"))),
              sep="\n")
    return result.returncode


with ThreadPoolExecutor(max_workers=len(releases)) as pool:
    statuses = list(pool.map(test, releases))
sys.exit(int(any(statuses)))
