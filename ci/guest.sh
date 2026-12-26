#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
# Delivered as a transient credential only in the disposable guest.
set -euo pipefail
cd "$CREDENTIALS_DIRECTORY"
read -r phase prior candidate fingerprint nonce < request
test "$(systemd-detect-virt --vm)" = kvm
test "$(getenforce)" = Enforcing
mokutil --sb-state | grep -qx 'SecureBoot enabled'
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
        bash trust testkey "$fingerprint"
        bootc switch --retain --enforce-container-sigpolicy "ghcr.io/tusx/bazzite-dx-tusx@$candidate"
        bootc status --json | jq -e --arg c "$candidate" '
          .status.staged.image | .imageDigest == $c and .image.signature == "containerPolicy"' >/dev/null
        ;;
    candidate)
        test "$booted" = "$candidate"
        jq -e --arg p "$prior" '
          .status.rollback.image.imageDigest == $p and
          .status.booted.image.image.signature == "containerPolicy"' <<< "$status" >/dev/null
        bash check
        test -e /dev/fuse
        d=$(mktemp -d)
        mkdir "$d"/{one,two,union}
        printf first > "$d/one/one"
        printf second > "$d/two/two"
        mergerfs "$d/one:$d/two" "$d/union"
        mountpoint -q "$d/union"
        test "$(cat "$d/union/one" "$d/union/two")" = firstsecond
        touch "$d/union/write"
        test -f "$d/one/write" || test -f "$d/two/write"
        umount "$d/union"
        bootc rollback
        ;;
    after)
        test "$booted" = "$prior"
        jq -e --arg c "$candidate" '.status.rollback.image.imageDigest == $c' <<< "$status" >/dev/null
        ;;
    *) exit 1 ;;
esac
printf 'PASS %s %s %s %s\n' "$nonce" "$phase" "$booted" "$(cat /proc/sys/kernel/random/boot_id)"
systemctl --no-block poweroff
