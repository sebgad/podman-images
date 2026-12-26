#!/bin/sh
# Builds the newest HyCanvas 0.4 release with the patches applied. Moving to
# 0.5 is a deliberate change of LINE here and of the tag in push.sh and check.sh.
set -eu

LINE='v0\.4\.'
tag=$(git ls-remote --tags --refs https://github.com/hyscaler/HyCanvas.git \
    | sed 's|.*/||' | grep -E "^${LINE}[0-9]+\$" | sort -V | tail -n 1) || true
if [ -z "$tag" ]; then
    echo "No HyCanvas release found" >&2
    exit 1
fi
echo "Building HyCanvas $tag with the Immich connector"
podman build --rm --pull=always --build-arg "HYCANVAS_TAG=$tag" -t hycanvas-immich .
