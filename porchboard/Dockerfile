# Porchboard, a modified HyCanvas: the upstream release named by HYCANVAS_TAG
# plus patches/*.patch, renamed by rebrand/. Follows upstream's own Dockerfile;
# what differs is the first stage, the tests before each build, that every stage is on
# Alpine, and that there is no HEALTHCHECK, which podman drops from OCI images
# anyway.

# Needs the history, not a shallow clone: a three-way merge looks up the files
# the patch was made from.
FROM docker.io/library/alpine:3 AS source
RUN apk add --no-cache git
ARG HYCANVAS_TAG
COPY patches /patches
# One step: across a layer boundary git takes every file for modified.
RUN set -e; \
    git clone --quiet --filter=blob:none -c advice.detachedHead=false \
        --branch "$HYCANVAS_TAG" https://github.com/hyscaler/HyCanvas.git /src; \
    cd /src; \
    for patch in /patches/*.patch; do git apply --3way "$patch"; done; \
    rm -rf .git
COPY rebrand /rebrand
RUN sh /rebrand/rebrand.sh /src

FROM docker.io/library/node:24-alpine AS frontend
WORKDIR /app
COPY --from=source /src ./
RUN npm ci --no-audit --no-fund
RUN npm run build:packages && npm test -w frontend
RUN npm run build:dist -w frontend

FROM docker.io/library/golang:1.26-alpine AS backend
WORKDIR /src/backend
COPY --from=source /src/backend/go.mod /src/backend/go.sum ./
RUN go mod download
COPY --from=source /src /src
RUN go vet ./... && go test ./...
COPY --from=frontend /app/frontend/out ./internal/webui/public
ARG HYCANVAS_TAG
RUN CGO_ENABLED=0 go build -tags embed -trimpath \
        -ldflags "-s -w -X main.version=${HYCANVAS_TAG}-immich" \
        -o /out/hycanvas ./cmd/api

# Alpine instead of upstream's Debian 12, whose ffmpeg 5.1 has hundreds of known
# vulnerabilities without a fix. The binary is static, so musl does not matter.
# Video exports with text need a font for ffmpeg's "Sans"; Alpine installs none.
FROM docker.io/library/alpine:3 AS runtime
WORKDIR /app
RUN apk upgrade --no-cache \
 && apk add --no-cache ffmpeg font-dejavu ca-certificates
RUN adduser -D -H -u 10001 -G root -h /app -s /sbin/nologin hycanvas \
 && mkdir -p /app/.data/storage \
 && chown -R 10001:0 /app \
 && chmod -R g=u /app
COPY --from=backend /out/hycanvas /usr/local/bin/hycanvas
# The AGPL wants its text and the notices to come with every copy.
COPY --from=source /src/LICENSE /src/NOTICE /src/THIRD_PARTY.md /usr/share/licenses/hycanvas/
ENV HOME=/app \
    PORT=8005 \
    DB_AUTO_MIGRATE=true \
    STORAGE_DRIVER=local \
    LOCAL_STORAGE_PATH=/app/.data/storage
EXPOSE 8005
VOLUME ["/app/.data/storage"]
ARG HYCANVAS_TAG
LABEL org.opencontainers.image.title="Porchboard" \
      org.opencontainers.image.description="Unofficial modified version of HyCanvas with an Immich panel" \
      org.opencontainers.image.source="https://github.com/sebgad/podman-images" \
      org.opencontainers.image.version="${HYCANVAS_TAG}-immich" \
      org.opencontainers.image.licenses="AGPL-3.0-only"
USER 10001:0
ENTRYPOINT ["/usr/local/bin/hycanvas"]
