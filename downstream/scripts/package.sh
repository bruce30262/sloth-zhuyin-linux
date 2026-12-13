#!/usr/bin/env bash
set -euo pipefail
cd /src
work=$(mktemp -d /tmp/sloth.XXXXXXXX)
bash downstream/scripts/compile.sh /src /out/cache "$work" /usr
cd "$work"
mkdir pkg
cp -r /src/downstream/debian pkg/
cd pkg
export DEB_BUILD_OPTIONS="noautodbgsym"
dpkg-buildpackage -b -us -uc
cd ..
deb=(fcitx5-sloth_*.deb)
test "${#deb[@]}" -eq 1
cp "${deb[0]}" /out/
python3 /src/downstream/scripts/record-checksum.py "/out/${deb[0]}"
