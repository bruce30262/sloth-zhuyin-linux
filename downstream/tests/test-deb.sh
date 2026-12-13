#!/usr/bin/env bash
# Only install/purge inside a new disposable container.
set -euo pipefail
cd "$(dirname "$0")/../.."
deb=${1:?Pass the path to the .deb relative to the repo root}
release=${2:-24.04}
base=$(python3 -c 'import json,sys; print(json.load(sys.stdin)["test_images"][sys.argv[1]])' "$release" < downstream/dependencies.lock)
sha=${3:-$(sha256sum "$deb" | cut -d' ' -f1)}
cid=$(docker run -d --platform linux/amd64 "$base" sleep 1800)
trap 'docker rm -f "$cid" >/dev/null' EXIT
docker cp "$deb" "$cid:/tmp/sloth.deb"
echo "$sha  /tmp/sloth.deb" | docker exec -i "$cid" sha256sum -c -
docker exec "$cid" bash -ec '. /etc/os-release; echo "$PRETTY_NAME"; test "$VERSION_ID" = "$1"' bash "$release"
docker exec -e DEBIAN_FRONTEND=noninteractive "$cid" bash -ec '
    # Ubuntu container images drop gettext catalogs unless explicitly included.
    echo "path-include=/usr/share/locale/zh_TW/LC_MESSAGES/fcitx5-sloth.mo" >/etc/dpkg/dpkg.cfg.d/zz-sloth
    echo "path-include=/usr/share/doc/fcitx5-sloth/dependencies.lock" >>/etc/dpkg/dpkg.cfg.d/zz-sloth
    apt-get update
    apt-get install -y --no-install-recommends /tmp/sloth.deb
    apt-get check
    dpkg-query -W fcitx5-sloth fcitx5 libc6
    for tool in gcc g++ cmake; do if command -v "$tool"; then exit 1; fi; done
    apt-get install -y --no-install-recommends python3
'
docker network disconnect bridge "$cid"
docker exec -i -u 1000:1000 "$cid" python3 - <downstream/tests/installed.py
docker exec "$cid" bash -ec '
    dpkg --purge fcitx5-sloth
    test ! -L /etc/systemd/user/default.target.wants/slothd.service
    test ! -e /usr/lib/systemd/user/slothd.service
    test ! -e /usr/lib/x86_64-linux-gnu/fcitx5/libsloth.so
    test ! -e /usr/lib/sloth-ime
    test ! -e /usr/share/sloth
    ! grep -aq fcitx-sloth /usr/share/icons/hicolor/icon-theme.cache
'
