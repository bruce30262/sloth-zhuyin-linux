#!/usr/bin/env bash
# Disposable GitHub runner only. Run inside a private D-Bus session and Xvfb.
set -euo pipefail
cd "$(dirname "$0")/../.."
: "${RUNNER_TEMP:?requires a disposable runner}"
app=org.fcitx.Fcitx5
version=$(dpkg-parsechangelog -l downstream/debian/changelog -S Version)
flatpak list --user --runtime --columns=application,version |
    grep -Fx "$app.Addon.Sloth"$'\t'"$version"
profile="$HOME/.var/app/$app/config/fcitx5/profile"
mkdir -p "$(dirname "$profile")"
test ! -e "$profile"
cat > "$profile" <<'PROFILE'
[Groups/0]
Name=Default
Default Layout=us
DefaultIM=sloth

[Groups/0/Items/0]
Name=keyboard-us

[Groups/0/Items/1]
Name=mcbopomofo

[Groups/0/Items/2]
Name=sloth

[GroupOrder]
0=Default
PROFILE
runtime=$(flatpak info --user --show-runtime "$app")
flatpak run --user --unshare=network "$app" >"$RUNNER_TEMP/fcitx.log" 2>&1 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
for i in {1..60}; do
    if grep -q 'listening on ' "$RUNNER_TEMP/fcitx.log"; then break; fi
    kill -0 "$pid" || break
    sleep .5
done
if ! grep -q 'listening on ' "$RUNNER_TEMP/fcitx.log"; then
    tail -30 "$RUNNER_TEMP/fcitx.log"
    echo "::error::Flatpak Fcitx5 did not start the Sloth decoder"
    exit 1
fi
/usr/bin/python3 downstream/flatpak/test-gtk.py --runtime "${runtime##*/}" --restart
fcitx5-remote -e
wait "$pid"
trap - EXIT
if pgrep -x slothd_slothe; then exit 1; fi
