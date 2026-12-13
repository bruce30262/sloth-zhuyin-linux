#!/usr/bin/env bash
# Fetch upstream refs only. No changes to the worktree, local branches or fork.
set -euo pipefail
cd "$(dirname "$0")/../.."
git fetch --no-tags upstream refs/heads/main:refs/remotes/upstream/main \
    'refs/tags/v*:refs/tags/v*'
tag=${1:-$(git tag --sort=-version:refname --merged upstream/main |
    grep -E '^v[0-9]+\.[0-9]+\.[0-9]+$' | sed -n '1p')}
[[ $tag =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo 'Expected vX.Y.Z' >&2; exit 1; }
base=$(python3 -c 'import json; print(json.load(open("downstream/dependencies.lock"))["upstream_commit"])')
target=$(git rev-parse --verify "refs/tags/$tag^{commit}")
git merge-base --is-ancestor "$base" HEAD || { echo 'Locked upstream commit missing from HEAD' >&2; exit 1; }
git merge-base --is-ancestor "$base" "$target" || { echo 'Refusing divergent or older release' >&2; exit 1; }
git merge-base --is-ancestor "$target" upstream/main || { echo 'Release is outside upstream/main' >&2; exit 1; }
echo "Locked $base"
echo "Target $tag $target"
if [[ $base == "$target" ]]; then
    echo 'Already synchronized'
    exit 0
fi
git diff --stat "$base" "$target"
# Simulate the real merge, returning non-zero for conflicts.
git merge-tree --write-tree HEAD "$target"
