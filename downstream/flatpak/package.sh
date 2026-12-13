#!/usr/bin/env bash
# Runs in the KDE SDK with Fcitx mounted at /app.
set -euo pipefail
src=$1
cache=$2
id=org.fcitx.Fcitx5.Addon.Sloth
files=/app/addons/Sloth
work=$(mktemp -d)
cd "$work"
export CMAKE_PREFIX_PATH=/app
SLOTH_FLATPAK_DIR="$src/downstream/flatpak" bash "$src/downstream/scripts/compile.sh" "$src" "$cache" "$work" "$files" \
    -DCMAKE_INSTALL_LIBDIR=lib -DCMAKE_CXX_STANDARD=20
cmake --install addon --strip
lib=$files/lib/sloth-ime
data=$files/share/sloth
doc=$files/share/licenses/$id
mkdir -p "$lib" "$data/models" "$doc"
install -m755 daemon/slothd_slothe "$lib/"
cp -a llama/build/bin/lib*.so.* "$lib/"
strip --strip-unneeded "$lib/slothd_slothe" "$lib"/*.so.*.*
install -m644 "$src"/model/slothe_t_12m/*.gguf "$cache/pred_q35_60m-q4.gguf" "$data/models/"
install -m644 "$src"/space-static/enc/{syl_vocab,char2id}.json "$data/"
install -m644 llama/LICENSE "$doc/LICENSE.llama"
install -m644 "$src"/downstream/{dependencies.lock,debian/copyright} "$doc/"
test -s "$files/share/icons/hicolor/48x48/apps/fcitx-sloth.png"
cp "$src/downstream/flatpak/slothdecoder.conf" "$files/share/fcitx5/addon/"
printf '\n[Addon/Dependencies]\n0=slothdecoder\n' >> "$files/share/fcitx5/addon/sloth.conf"
g++ -std=c++20 -Wall -O2 -fPIC -shared -Wl,-z,defs "$src/downstream/flatpak/slothdecoder.cpp" \
    -o "$files/lib/fcitx5/libslothdecoder.so" $(pkg-config --cflags --libs Fcitx5Core)
for binary in "$files"/lib/fcitx5/*.so "$lib/slothd_slothe"; do
    ldd "$binary" > deps
    if grep 'not found' deps; then exit 1; fi
done
