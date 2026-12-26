#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
set -euo pipefail
rpm -q bootc rpm-ostree uupd plasma-desktop mesa-vulkan-drivers amd-gpu-firmware \
    kde-connect kdeconnectd nfs-utils waydroid waydroid-selinux podman docker-ce \
    flatpak-builder qemu-kvm libvirt virt-manager edk2-ovmf fastfetch btop \
    syncthing firewalld cosign skopeo >/dev/null
for tool in node npm mergerfs mount.nfs4 syncthing podman kdeconnect-cli; do
    command -v "$tool" >/dev/null
done
test -x /usr/lib/systemd/system-generators/podman-system-generator
test -x /usr/sbin/mount.mergerfs
systemctl is-enabled --quiet uupd.timer
