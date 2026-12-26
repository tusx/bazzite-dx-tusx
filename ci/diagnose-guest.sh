#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
# Delivered as a transient credential only in the disposable guest.
set -Eeuo pipefail
cd "$CREDENTIALS_DIRECTORY"
read -r phase prior candidate fingerprint nonce < request
for _ in {1..30}; do
    if [[ -c /dev/virtio-ports/org.test.proof ]]; then break; fi
    sleep 1
done
test -c /dev/virtio-ports/org.test.proof
exec 3>/dev/virtio-ports/org.test.proof
exec >/run/guest-check.log 2>&1
stage=init
mark() { stage=$1; printf 'MARK %s\n' "$stage" >&3; }
failed() {
    trap - ERR
    set +e
    echo "FAIL $stage $1" >&3
    if journalctl -kb --no-pager | grep -i 'avc:.*denied' >/dev/null; then echo "MARK audit-denial" >&3; fi
    if command -v fusermount3 >/dev/null; then echo "MARK fusermount3-present" >&3; fi
    for issue in denied timeout refused connection resolve corrupt space signature invalid unauthorized \
        certificate digest missing unavailable unsupported policy fuse mergerfs storage mountpoint \
        network ostree manifest readonly argument rollback forbidden overlay; do
        if grep -qi "$issue" /run/guest-check.log; then echo "MARK diagnostic-$issue" >&3; fi
    done
    for unit in display-manager bazzite-hardware-setup uupd firewalld; do
        state=$(systemctl show "$unit.service" -p ActiveState --value)
        if [[ $state =~ ^[a-z-]+$ ]]; then echo "MARK $unit-$state" >&3; fi
    done
    # A differential check never overrides the failed production assertion.
    if [[ $stage == write ]]; then
        if (
            other=$(mktemp -d /var/tmp/diagnostic.XXXXXXXX) &&
            mkdir "$other"/{one,two,union} &&
            printf first > "$other/one/one" &&
            printf second > "$other/two/two" &&
            mergerfs "$other/one:$other/two" "$other/union" &&
            mountpoint -q "$other/union" &&
            test "$(cat "$other/union/one" "$other/union/two")" = firstsecond &&
            touch "$other/union/write" &&
            { test -f "$other/one/write" || test -f "$other/two/write"; } &&
            umount "$other/union"
        ); then
            echo "MARK disk-backed-probe-passed" >&3
        else
            echo "MARK disk-backed-probe-failed" >&3
        fi
    fi
    sleep 1
    systemctl --no-block poweroff
    exit 1
}
trap 'failed $LINENO' ERR
mark start
test "$(systemd-detect-virt --vm)" = kvm
test "$(getenforce)" = Enforcing
mokutil --sb-state | grep -qx 'SecureBoot enabled'
mark secureboot-selinux
systemctl is-active --quiet firewalld.service
systemctl is-active --quiet uupd.timer
systemctl is-active --quiet display-manager.service
systemctl is-enabled --quiet uupd.timer
mark desktop
status=$(bootc status --json)
booted=$(jq -er '.status.booted.image.imageDigest' <<< "$status")
test "$(jq -r '.status.staged' <<< "$status")" = null
mark read-status
case "$phase" in
    before)
        test "$booted" = "$prior"
        mark install-trust
        bash trust "$CREDENTIALS_DIRECTORY/testkey" "$fingerprint"
        mark switch
        bootc switch --retain --enforce-container-sigpolicy "ghcr.io/tusx/bazzite-dx-tusx@$candidate"
        mark staged-check
        bootc status --json | jq -e --arg c "$candidate" '
          .status.staged.image | .imageDigest == $c and .image.signature == "containerPolicy"' >/dev/null
        ;;
    candidate)
        test "$booted" = "$candidate"
        mark candidate-rollback-entry
        jq -e --arg p "$prior" '
          .status.rollback.image.imageDigest == $p and
          .status.booted.image.image.signature == "containerPolicy"' <<< "$status" >/dev/null
        mark payload
        bash check
        mark fuse
        test -e /dev/fuse
        d=$(mktemp -d)
        mkdir "$d"/{one,two,union}
        if [[ $(stat -f -c %T "$d") == tmpfs ]]; then mark tmpfs; fi
        if (( $(df -B1 --output=avail "$d" | tail -1) < 4294967295 )); then mark below-reserve; fi
        printf first > "$d/one/one"
        printf second > "$d/two/two"
        mark mount
        mergerfs "$d/one:$d/two" "$d/union"
        mark read
        mountpoint -q "$d/union"
        test "$(cat "$d/union/one" "$d/union/two")" = firstsecond
        mark write
        touch "$d/union/write"
        test -f "$d/one/write" || test -f "$d/two/write"
        mark unmount
        umount "$d/union"
        mark rollback
        bootc rollback
        ;;
    after)
        test "$booted" = "$prior"
        mark prior-restored
        jq -e --arg c "$candidate" '.status.rollback.image.imageDigest == $c' <<< "$status" >/dev/null
        ;;
    *) exit 1 ;;
esac
mark complete
printf 'PASS %s %s %s %s\n' "$nonce" "$phase" "$booted" "$(cat /proc/sys/kernel/random/boot_id)" >&3
systemctl --no-block poweroff
