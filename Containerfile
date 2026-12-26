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
LABEL org.opencontainers.image.base.digest="${DIGEST}"
RUN --mount=type=bind,from=ctx,source=/,target=/ctx \
    --mount=type=tmpfs,dst=/var/cache \
    --mount=type=tmpfs,dst=/var/log \
    --mount=type=tmpfs,dst=/tmp \
    bash /ctx/build.sh
RUN bootc container lint
