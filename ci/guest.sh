#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
# Delivered as a transient credential only in the disposable guest.
set -euo pipefail
cd "$CREDENTIALS_DIRECTORY"
test "$(systemd-detect-virt --vm)" = kvm
failed() {
    trap - ERR
    systemctl --no-block poweroff || true
    exit 1
}
trap failed ERR
read -r phase prior candidate fingerprint nonce lock_sha < request
for _ in {1..30}; do
    if [[ -c /dev/virtio-ports/org.test.proof ]]; then break; fi
    sleep 1
done
test -c /dev/virtio-ports/org.test.proof
exec 3>/dev/virtio-ports/org.test.proof
test "$(getenforce)" = Enforcing
state=$(mokutil --sb-state)
grep -qx 'SecureBoot enabled' <<< "$state"
[[ ${state,,} != *"validation is disabled"* ]]
systemctl is-active --quiet firewalld.service
systemctl is-active --quiet uupd.timer
systemctl is-active --quiet display-manager.service
systemctl is-enabled --quiet uupd.timer
status=$(bootc status --json)
booted=$(jq -er '.status.booted.image.imageDigest' <<< "$status")
test "$(jq -r '.status.staged' <<< "$status")" = null
case "$phase" in
    before)
        test "$booted" = "$prior"
        bash trust "$CREDENTIALS_DIRECTORY/testkey" "$fingerprint"
        bootc switch --retain --enforce-container-sigpolicy "ghcr.io/tusx/bazzite-dx-tusx@$candidate"
        bootc status --json | jq -e --arg c "$candidate" '
          .status.staged.image | .imageDigest == $c and .image.signature == "containerPolicy"' >/dev/null
        ;;
    candidate)
        test "$booted" = "$candidate"
        jq -e --arg p "$prior" '
          .status.rollback.image.imageDigest == $p and
          .status.booted.image.image.signature == "containerPolicy"' <<< "$status" >/dev/null
        [[ $lock_sha =~ ^sha256:[0-9a-f]{64}$ ]]
        echo "${lock_sha#sha256:}  /usr/share/bazzite-dx-tusx/inputs.lock.json" | sha256sum --check --status
        bash check
        # Validate the running candidate against the same pinned certificate as OVMF.
        kernel="/usr/lib/modules/$(uname -r)/vmlinuz"
        sbverify --cert "$CREDENTIALS_DIRECTORY/kernelcert" "$kernel" >/dev/null
        grep -Eq '(^|,)bpf(,|$)' /sys/kernel/security/lsm
        taint=$(cat /proc/sys/kernel/tainted)
        [[ $taint =~ ^[0-9]+$ ]]
        (( (taint & 8192) == 0 ))  # No unsigned module loaded since boot.
        if command -v mergerfs >/dev/null; then
            test -e /dev/fuse
            d=$(mktemp -d /var/tmp/diagnostic.XXXXXXXX)
            mkdir "$d"/{one,two,union}
            printf first > "$d/one/one"
            printf second > "$d/two/two"
            mergerfs "$d/one:$d/two" "$d/union"
            mountpoint -q "$d/union"
            test "$(cat "$d/union/one" "$d/union/two")" = firstsecond
            touch "$d/union/write"
            test -f "$d/one/write" || test -f "$d/two/write"
            umount "$d/union"
        fi
        bootc rollback
        ;;
    after)
        test "$booted" = "$prior"
        jq -e --arg c "$candidate" '.status.rollback.image.imageDigest == $c' <<< "$status" >/dev/null
        ;;
    *) failed ;;
esac
boot_id=$(cat /proc/sys/kernel/random/boot_id)
[[ $boot_id =~ ^[0-9a-f-]{36}$ ]]
printf 'PASS %s %s %s %s\n' "$nonce" "$phase" "$booted" "$boot_id" >&3
systemctl --no-block poweroff
