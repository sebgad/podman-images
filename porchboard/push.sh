#!/bin/sh
# Pushes the image as :0.4 and as its exact version, e.g. :v0.4.1-immich.
set -eu
version=$(podman image inspect --format '{{index .Labels "org.opencontainers.image.version"}}' porchboard)
podman push porchboard "docker.io/sebgad/porchboard:$version"
podman push porchboard docker.io/sebgad/porchboard:0.4
