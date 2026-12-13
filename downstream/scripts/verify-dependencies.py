"""Check local runtime inputs before extracting or packaging them."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("downloads", type=Path, help="directory of downloaded files")
    args = parser.parse_args()
    lock = json.loads((ROOT / "downstream/dependencies.lock").read_text())
    if lock["schema"] != 1:
        parser.error("Unsupported lock format")
    failed = False
    for group, base in [("repository", ROOT), ("downloads", args.downloads)]:
        for name, expected in lock[group].items():
            path = base / name
            try:
                with path.open("rb") as stream:
                    digest = hashlib.file_digest(stream, "sha256").hexdigest()
                valid = digest == expected["sha256"] and path.stat().st_size == expected["bytes"]
            except OSError as error:
                print(error)
                valid = False
            print("OK" if valid else "FAIL", name)
            failed |= not valid
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
