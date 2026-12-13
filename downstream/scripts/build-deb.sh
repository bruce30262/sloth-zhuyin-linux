#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
lock=downstream/dependencies.lock
build_value() {
    python3 -c 'import json,sys; cfg=json.load(sys.stdin); v=cfg["build"][sys.argv[1]]; print(" ".join(v) if isinstance(v,list) else v)' "$1" < "$lock"
}
base=$(python3 -c 'import json,sys; c=json.load(sys.stdin); print(c["test_images"][c["build"]["ubuntu"]])' < "$lock")
image=$(docker build -q --platform "$(build_value platform)" --build-arg BASE="$base" \
    --build-arg BUILD_DEPS="$(build_value packages)" - < downstream/Dockerfile)
mkdir -p downstream/out/cache
opts=(--rm --platform "$(build_value platform)" --user "$(id -u):$(id -g)"
      -v "$PWD:/src:ro" -v "$PWD/downstream/out:/out" -w /src)
docker run "${opts[@]}" "$image" python3 downstream/scripts/fetch.py /out/cache
docker run "${opts[@]}" --network none -e "JOBS=${JOBS:-8}" "$image" bash downstream/scripts/package.sh
