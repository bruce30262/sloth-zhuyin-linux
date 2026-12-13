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
  release)
    tmp=$(mktemp -d)
    trap 'rm -r -- "$tmp"' EXIT
    cp downstream/out/release/* downstream/out/notes.md "$tmp/"
    dpkg-deb -x "$tmp"/*.deb "$tmp/pkg"
    test ! -e "$tmp/pkg/usr/share/doc/fcitx5-sloth/DEPENDENCIES.md"
    test -s "$tmp/pkg/usr/share/doc/fcitx5-sloth/copyright"
    test -s "$tmp/pkg/usr/share/doc/fcitx5-sloth/LICENSE.llama"
    docker run "${opts[@]}" -v "$tmp:/scan:ro" "$image" dir --redact=100 /scan
    ;;
  *) echo "Usage: $0 [history|release]" >&2; exit 2 ;;
esac
