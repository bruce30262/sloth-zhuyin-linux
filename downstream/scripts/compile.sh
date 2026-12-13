#!/usr/bin/env bash
# All paths must be absolute. The caller owns a fresh, empty work directory.
set -euo pipefail
src=${1:?source root}
cache=${2:?download cache}
work=${3:?build directory}
prefix=${4:?install prefix}
cd "$src"
python3 downstream/scripts/verify-dependencies.py "$cache"
mapfile -t flags < <(python3 -c 'import json; print(*json.load(open("downstream/dependencies.lock"))["build"]["llama_cmake"],sep="\n")')
cd "$work"
mkdir llama
tar -xzf "$cache"/llama.tar.gz --strip-components=1 -C llama
cmake -G Ninja -S llama -B llama/build "${flags[@]}" -DCMAKE_BUILD_WITH_INSTALL_RPATH=ON -DCMAKE_INSTALL_RPATH='$ORIGIN'
cmake --build llama/build --target llama ggml ggml-cpu ggml-base -j "$JOBS"
cmake -G Ninja -DCMAKE_BUILD_WITH_INSTALL_RPATH=ON -DCMAKE_INSTALL_RPATH='$ORIGIN' -S "$src"/engine/slothd -B daemon -DLLAMA_CPP_DIR="$work/llama" -DCMAKE_BUILD_TYPE=Release
cmake --build daemon --target slothd_slothe -j "$JOBS"
# Keep the installed gettext domain separate from the distro's fcitx5-chewing.
mkdir engine
cp -r "$src"/engine/fcitx5-chewing engine/
if [[ -n ${SLOTH_FLATPAK_DIR:-} ]]; then
    cp "$SLOTH_FLATPAK_DIR/trayicon.h" engine/fcitx5-chewing/src/
    patch --batch --fuzz=0 -d engine/fcitx5-chewing -p1 < "$SLOTH_FLATPAK_DIR/patches/tray-icon.patch"
fi
ln -s "$src"/engine/common engine/common
ln -s "$src"/model model
sed -i 's/fcitx5-chewing/fcitx5-sloth/g' engine/fcitx5-chewing/{src/eim.h,src/CMakeLists.txt,po/CMakeLists.txt}
cmake -G Ninja -S engine/fcitx5-chewing -B addon -DCMAKE_INSTALL_PREFIX="$prefix" "${@:5}" -DCMAKE_BUILD_TYPE=Release
cmake --build addon -j "$JOBS"
