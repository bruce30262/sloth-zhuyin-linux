#!/usr/bin/env bash
# Requires the Fcitx5 stable app and its matching KDE SDK.
set -euo pipefail
cd "$(dirname "$0")/../.."
test "$(flatpak --default-arch)" = x86_64
app=org.fcitx.Fcitx5
id=$app.Addon.Sloth
runtime=$(flatpak info --show-runtime "$app//stable")
sdk=$(flatpak info --show-sdk "$app//stable")
test "$sdk" = "org.kde.Sdk/x86_64/${runtime##*/}"
flatpak info "$sdk" >/dev/null
version=$(dpkg-parsechangelog -l downstream/debian/changelog -S Version)
out=$PWD/downstream/out
mkdir -p "$out/cache"
python3 downstream/scripts/fetch.py "$out/cache"
tmp=$(mktemp -d)
trap 'rm -r -- "$tmp"' EXIT
# Only stage source inputs. Do not expose the checkout, Git or prior packages.
src=$tmp/src
mkdir -p "$src"
cp -a --parents engine/{common,slothd,fcitx5-chewing} \
    downstream/{dependencies.lock,flatpak,debian/copyright,scripts/{compile.sh,verify-dependencies.py}} \
    model/{slothe_t_12m/slothe-t-12m-256x12.gguf,assoc_tc.tsv,phonetic_table.tsv} \
    space-static/enc/{syl_vocab,char2id}.json "$src/"
flatpak build-init --type=extension "$tmp/build" "$id" "$sdk" "$app" stable
grep -Fxq "runtime=$runtime" "$tmp/build/metadata"
flatpak build --unshare=network --filesystem="$src:ro" --filesystem="$out/cache:ro" \
    --env=JOBS="${JOBS:-8}" "$tmp/build" bash "$src/downstream/flatpak/package.sh" "$src" "$out/cache"
python3 downstream/scripts/appstream.py --flatpak "$tmp/build/files/share"
flatpak build-export --runtime --files=files "$tmp/repo" "$tmp/build" stable
name="fcitx5-sloth_${version}_x86_64.flatpak"
flatpak build-bundle --runtime "$tmp/repo" "$tmp/$name" "$id" stable
mv "$tmp/$name" "$out/$name"
python3 downstream/scripts/record-checksum.py "$out/$name"
