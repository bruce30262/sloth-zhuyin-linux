#!/usr/bin/env bash
# Gitleaks v8.24.3. Only the 40 reviewed key sequences from upstream
# fixtures are ignored by commit, path, rule and line. New commits are scanned.
set -euo pipefail
cd "$(dirname "$0")/../.."
image=zricethezav/gitleaks@sha256:e1b35e12a8c6fa8901f060459cfb6b2fc4c484d3afbe3b029733a3bbfab07055
opts=(--rm --network none --user "$(id -u):$(id -g)")
case ${1:-history} in
  history)
    docker run "${opts[@]}" -v "$PWD:/repo:ro" -w /repo \
      -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0=/repo \
      "$image" git --log-opts=HEAD --redact=100 .
    ;;
  deb|flatpak|notes)
    tmp=$(mktemp -d)
    trap 'rm -r -- "$tmp"' EXIT
    mkdir "$tmp/payload"
    case $1 in
      deb)
        dpkg-deb -R "${2:?package}" "$tmp/payload/deb"
        doc="$tmp/payload/deb/usr/share/doc/fcitx5-sloth"
        test ! -e "$doc/DEPENDENCIES.md"
        ;;
      flatpak)
        ostree --repo="$tmp/repo" init --mode=archive
        flatpak build-import-bundle "$tmp/repo" "${2:?bundle}"
        ostree --repo="$tmp/repo" fsck
        id=org.fcitx.Fcitx5.Addon.Sloth
        ostree --repo="$tmp/repo" checkout -U "runtime/$id/x86_64/stable" "$tmp/payload/extension"
        grep -Fxq 'ref=app/org.fcitx.Fcitx5/x86_64/stable' "$tmp/payload/extension/metadata"
        doc="$tmp/payload/extension/files/share/licenses/$id"
        ;;
      notes)
        cp downstream/out/{notes.md,release/SHA256SUMS} "$tmp/payload/"
        ;;
    esac
    if [[ $1 != notes ]]; then
        test -s "$doc/copyright"
        test -s "$doc/LICENSE.llama"
        cmp downstream/dependencies.lock "$doc/dependencies.lock"
    fi
    python3 downstream/scripts/check-paths.py "$tmp/payload"
    docker run "${opts[@]}" -v "$tmp/payload:/scan:ro" "$image" dir --redact=100 /scan
    ;;
  *) echo "Usage: $0 history|notes|deb PACKAGE|flatpak BUNDLE" >&2; exit 2 ;;
esac
