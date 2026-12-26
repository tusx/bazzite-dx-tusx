# Modified from Universal Blue image-template. See NOTICE.
ARG BASE
FROM scratch AS ctx
COPY build_files/ /
COPY LICENSE LICENSE.Apache-2.0 NOTICE /notices/

FROM ${BASE}
ARG BASE
ARG REVISION
LABEL org.opencontainers.image.title="Bazzite DX TUSX" \
      org.opencontainers.image.source="https://github.com/tusx/bazzite-dx-tusx" \
      org.opencontainers.image.revision="${REVISION}" \
      org.opencontainers.image.base.name="ghcr.io/ublue-os/bazzite-dx:stable" \
      org.opencontainers.image.description="KDE desktop and development tools" \
      org.opencontainers.image.licenses="GPL-3.0-only AND Apache-2.0"
ARG DIGEST
ARG LOCK_SHA
ARG SNAPSHOT_SHA
ARG RELEASE_CHANNEL
LABEL org.opencontainers.image.base.digest="${DIGEST}" \
      io.tusx.inputs.lock="${LOCK_SHA}" \
      io.tusx.inputs.snapshot="${SNAPSHOT_SHA}" \
      io.tusx.inputs.channel="${RELEASE_CHANNEL}"
RUN --mount=type=bind,from=ctx,source=/,target=/ctx \
    --mount=type=tmpfs,dst=/var/cache \
    --mount=type=tmpfs,dst=/var/log \
    --mount=type=tmpfs,dst=/tmp \
    bash /ctx/build.sh
RUN bootc container lint
