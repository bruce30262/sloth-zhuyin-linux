ARG BASE
FROM ${BASE}
ARG BUILD_DEPS
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    ${BUILD_DEPS} build-essential debhelper patchelf curl ca-certificates && rm -r /var/lib/apt/lists/*
