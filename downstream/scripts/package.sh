#!/usr/bin/env bash
set -euo pipefail
cd /src
python3 downstream/scripts/verify-dependencies.py /out/cache
mapfile -t flags < <(python3 -c 'import json; print(*json.load(open("downstream/dependencies.lock"))["build"]["llama_cmake"],sep="\n")')
work=$(mktemp -d /tmp/sloth.XXXXXXXX)
cd "$work"
mkdir llama
tar -xzf /out/cache/llama.tar.gz --strip-components=1 -C llama
cmake -G Ninja -S llama -B llama/build "${flags[@]}" -DCMAKE_BUILD_WITH_INSTALL_RPATH=ON -DCMAKE_INSTALL_RPATH='$ORIGIN'
cmake --build llama/build --target llama ggml ggml-cpu ggml-base -j "$JOBS"
cmake -G Ninja -S /src/engine/slothd -B daemon -DLLAMA_CPP_DIR="$work/llama" -DCMAKE_BUILD_TYPE=Release
cmake --build daemon --target slothd_slothe -j "$JOBS"
# Keep the installed gettext domain separate from the distro's fcitx5-chewing.
mkdir engine
cp -r /src/engine/fcitx5-chewing engine/
ln -s /src/engine/common engine/common
ln -s /src/model model
sed -i 's/fcitx5-chewing/fcitx5-sloth/g' engine/fcitx5-chewing/{src/eim.h,src/CMakeLists.txt,po/CMakeLists.txt}
cmake -G Ninja -S engine/fcitx5-chewing -B addon -DCMAKE_INSTALL_PREFIX=/usr -DCMAKE_BUILD_TYPE=Release
cmake --build addon -j "$JOBS"
mkdir pkg
cp -r /src/downstream/debian pkg/
cd pkg
export DEB_BUILD_OPTIONS="noautodbgsym"
dpkg-buildpackage -b -us -uc
cd ..
deb=(fcitx5-sloth_*.deb)
test "${#deb[@]}" -eq 1
cp "${deb[0]}" /out/
sha256sum "${deb[0]}" > /out/SHA256SUMS
