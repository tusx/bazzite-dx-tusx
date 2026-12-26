#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
set -euo pipefail
test "$(uname -m)" = x86_64
# Start with the exact verified DX base, before any custom package transactions.
upstream_kernels=$(python3 -I -B /ctx/kernel.py)
# Use only signed Fedora RPMs for additional distribution packages.
dnf5 -y --repo=fedora --repo=updates --setopt=gpgcheck=1 \
    --setopt=install_weak_deps=False install syncthing nodejs nodejs-npm

# Use the upstream static distribution without a setuid helper.
test ! -e /usr/bin/mergerfs
tar -xOzf /ctx/mergerfs.tar.gz usr/local/bin/mergerfs > /usr/bin/mergerfs
chmod 0755 /usr/bin/mergerfs
ln -s mergerfs /usr/bin/fsck.mergerfs
tar -xOzf /ctx/mergerfs.tar.gz sbin/mount.mergerfs > /usr/sbin/mount.mergerfs
chmod 0755 /usr/sbin/mount.mergerfs
install -Dm644 /ctx/mergerfs.LICENSE /usr/share/licenses/mergerfs/LICENSE
install -d /usr/share/licenses/bazzite-dx-tusx
install -m644 /ctx/notices/* /usr/share/licenses/bazzite-dx-tusx/
mergerfs --version
bash /ctx/check.sh
final_kernels=$(python3 -I -B /ctx/kernel.py)
if [[ $upstream_kernels != "$final_kernels" ]]; then
    echo "Packaged kernel or configuration changed during customization" >&2
    exit 1
fi
