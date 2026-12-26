#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
set -euo pipefail
rpm -q bootc rpm-ostree uupd plasma-desktop mesa-vulkan-drivers amd-gpu-firmware \
    kde-connect kdeconnectd nfs-utils waydroid waydroid-selinux podman docker-ce \
    flatpak-builder qemu-kvm libvirt virt-manager edk2-ovmf fastfetch btop \
    syncthing firewalld cosign skopeo >/dev/null
for tool in sbverify ujust node npm mergerfs mount.nfs4 syncthing podman kdeconnect-cli; do
    command -v "$tool" >/dev/null
done
test -x /usr/lib/systemd/system-generators/podman-system-generator
test -x /usr/sbin/mount.mergerfs
grep -Eq '^check-anticheat([[:space:]]|:)' /usr/share/ublue-os/just/*.just
systemctl is-enabled --quiet uupd.timer

# Validate the target payload without probing the builder's devices or kernel.
rpm -q NetworkManager-wifi wpa_supplicant pipewire pipewire-pulseaudio \
    plasma-pa bluedevil powerdevil kwin plasma-workspace dolphin konsole kate \
    ark spectacle fwupd mesa-dri-drivers amd-ucode-firmware alsa-sof-firmware \
    linux-firmware kernel-core kernel-modules openssh-clients rsync tar zstd \
    util-linux flatpak python3 >/dev/null
for tool in bluetoothctl wireplumber plasmashell kwin_wayland ssh rsync tar \
            zstd flatpak findmnt mount.nfs python3; do
    command -v "$tool" >/dev/null || { echo "Missing command: $tool"; exit 1; }
done
python3 -I -B -c 'import sys; sys.exit(sys.version_info < (3, 11))'
python3 -I -B - <<'PY'
from pathlib import Path

kernels = [p for p in Path("/usr/lib/modules").iterdir() if (p / "vmlinuz").is_file()]
if not kernels:
    raise SystemExit("No packaged kernel")
for kernel in kernels:
    modules = {p.name.split(".ko")[0].replace("-", "_") for p in kernel.rglob("*.ko*")}
    modules.update(Path(line).stem.replace("-", "_") for line in
                   (kernel / "modules.builtin").read_text().splitlines())
    needed = {"amdgpu", "kvm_amd", "cfg80211", "mac80211", "bluetooth",
              "btusb", "snd_hda_intel", "uvcvideo", "usbnet", "amd_pmc"}
    if needed - modules:
        raise SystemExit("Missing kernel components: " + ", ".join(sorted(needed - modules)))
    print("Checked packaged kernel", kernel.name)
firmware = Path("/usr/lib/firmware")
for subdir in ("amdgpu", "mediatek", "rtl_nic"):
    if not any(p.is_file() and p.stat().st_size for p in (firmware / subdir).rglob("*")):
        raise SystemExit("Missing firmware payload: " + subdir)
PY
echo "Desktop, connectivity, audio, firmware and recovery tools present"
