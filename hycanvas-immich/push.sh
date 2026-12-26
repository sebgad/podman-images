#!/bin/sh
# Pushes the image as :0.4 and as its exact version, e.g. :v0.4.1-immich.
set -eu
version=$(podman image inspect --format '{{index .Labels "org.opencontainers.image.version"}}' hycanvas-immich)
podman push hycanvas-immich "docker.io/sebgad/hycanvas-immich:$version"
podman push hycanvas-immich docker.io/sebgad/hycanvas-immich:0.4
