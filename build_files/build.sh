#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
set -euo pipefail
test "$(uname -m)" = x86_64
# Start with the exact verified DX base, before any custom package transactions.
upstream_kernels=$(python3 -I -B /ctx/kernel.py)
# The builder has no network. Require the entire reviewed transaction.
python3 -I -B /ctx/inputs.py install

install -Dm644 /ctx/inputs.lock.json /usr/share/bazzite-dx-tusx/inputs.lock.json
if [[ -f /ctx/mergerfs.tar.gz ]]; then
    # Use the upstream static distribution without a setuid helper.
    test ! -e /usr/bin/mergerfs
    tar -xOzf /ctx/mergerfs.tar.gz usr/local/bin/mergerfs > /usr/bin/mergerfs
    chmod 0755 /usr/bin/mergerfs
    ln -s mergerfs /usr/bin/fsck.mergerfs
    tar -xOzf /ctx/mergerfs.tar.gz sbin/mount.mergerfs > /usr/sbin/mount.mergerfs
    chmod 0755 /usr/sbin/mount.mergerfs
    install -Dm644 /ctx/mergerfs.LICENSE /usr/share/licenses/mergerfs/LICENSE
    mergerfs --version
fi
install -d /usr/share/licenses/bazzite-dx-tusx
install -m644 /ctx/notices/* /usr/share/licenses/bazzite-dx-tusx/
bash /ctx/check.sh
final_kernels=$(python3 -I -B /ctx/kernel.py)
if [[ $upstream_kernels != "$final_kernels" ]]; then
    echo "Packaged kernel or configuration changed during customization" >&2
    exit 1
fi
