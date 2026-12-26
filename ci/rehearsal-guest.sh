#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
# Temporary systemd credential. Only a serial allowlist leaves the throwaway VM.
set -Eeuo pipefail
cd "$CREDENTIALS_DIRECTORY"
read -r phase expected a b fingerprint nonce persist < request
for _ in {1..30}; do
    if [[ -c /dev/virtio-ports/org.test.proof ]]; then break; fi
    sleep 1
done
test -c /dev/virtio-ports/org.test.proof
exec 3>/dev/virtio-ports/org.test.proof
exec >/run/rehearsal.log 2>&1
stage=init
mark() { stage=$1; printf '\nMARK %s\n' "$stage" >&3; }
failed() {
    trap - ERR
    set +e
    echo "FAIL $stage $1" >&3
    journalctl -b -u uupd.service --no-pager >>/run/rehearsal.log
    for token in signature certificate denied unknown unreachable timeout metered battery cpu inhibited \
        failed permission incompatible unsupported readonly connection refused resolve missing \
        policy signatureverification unsigned digest authentication invalid connectivity \
        layer manifest storage containers ostree mismatch x509 authorized checksum \
        malformed corrupt space selinux 'not-found'; do
        if grep -qi "$token" /run/rehearsal.log; then echo "MARK diagnostic-$token" >&3; fi
    done
    for unit in display-manager bazzite-hardware-setup initial-setup uupd; do
        state=$(systemctl show "$unit.service" -p ActiveState --value)
        if [[ $state =~ ^[a-z-]+$ ]]; then echo "MARK $unit-$state" >&3; fi
    done
    sleep 2
    systemctl --no-block poweroff
    exit 1
}
trap 'failed $LINENO' ERR
mark start
test "$(systemd-detect-virt --vm)" = kvm
test "$(getenforce)" = Enforcing
mokutil --sb-state | grep -qx 'SecureBoot enabled'
mark secureboot-selinux
for _ in {1..60}; do
    if systemctl is-active --quiet firewalld.service && systemctl is-active --quiet uupd.timer; then break; fi
    sleep 1
done
systemctl is-active --quiet firewalld.service
mark firewall
systemctl is-enabled --quiet uupd.timer
mark timer-enabled
systemctl is-active --quiet uupd.timer
if grep -qw bluetooth.disable_ertm=1 /proc/cmdline; then mark bluetooth-arg; fi
for _ in {1..130}; do
    if systemctl is-active --quiet display-manager.service; then break; fi
    sleep 1
done
systemctl is-active --quiet display-manager.service
mark desktop
status=$(bootc status --json)
booted=$(jq -er '.status.booted.image.imageDigest' <<< "$status")
if [[ $booted =~ ^sha256:[0-9a-f]{64}$ ]]; then mark "booted-${booted#sha256:}"; fi
test "$booted" = "$expected"
test "$(jq -r '.status.staged' <<< "$status")" = null
target=registry.test:5443/rehearsal:channel
if [[ $phase != base ]]; then
    jq -e --arg t "$target" '.status.booted.image.image | .image == $t and .signature == "containerPolicy"' <<< "$status"
    if [[ $phase != second ]]; then test ! -e /usr/lib/rehearsal-release; fi
    bash check
fi
mark digest-checked
if [[ $phase != base && $phase != first ]]; then
    test "$(cat /var/lib/rehearsal-state)" = "$persist"
    mark state-preserved
fi
case "$phase" in
    base)
        mark install-test-trust
        gateway=$(ip -4 route show default | awk 'NR==1 {print $3}')
        [[ $gateway =~ ^[0-9.]+$ ]]
        printf '%s registry.test\n' "$gateway" >> /etc/hosts
        install -Dm644 ca /etc/containers/certs.d/registry.test:5443/ca.crt
        restorecon -RF /etc/containers/certs.d
        install -Dm644 ca /etc/pki/ca-trust/source/anchors/rehearsal.crt
        restorecon /etc/pki/ca-trust/source/anchors/rehearsal.crt
        update-ca-trust
        bash trust "$CREDENTIALS_DIRECTORY/testkey" "$fingerprint"
        mark trust-installed
        mkdir -p /etc/uupd
        cat > /etc/uupd/config.json <<'CONFIG'
{"modules":{"system":{"disable":false},"brew":{"disable":true},"flatpak":{"disable":true},"distrobox":{"disable":true},"fwupd":{"disable":true}}}
CONFIG
        restorecon -RF /etc/uupd
        mark registry-connect
        curl --retry 3 --cacert ca -fsS https://registry.test:5443/v2/
        mark verify-registry
        skopeo inspect --raw "docker://$target" > /run/channel-manifest
        test "$(sha256sum < /run/channel-manifest | cut -d' ' -f1)" = "${a#sha256:}"
        mark switch-to-a
        bootc switch --retain --enforce-container-sigpolicy "$target"
        bootc status --json | jq -e --arg a "$a" --arg t "$target" '
          .status.staged.image | .imageDigest==$a and .image.image==$t and .image.signature=="containerPolicy"'
        mark staged-a
        ;;
    first)
        mark test-unsigned
        printf '%s\n' "$persist" > /var/lib/rehearsal-state
        if bootc switch --enforce-container-sigpolicy "registry.test:5443/rehearsal@$b" > /run/negative 2>&1; then
            failed "$LINENO"
        fi
        cat /run/negative
        grep -Eiq 'signature|sigstore|not signed' /run/negative
        bootc status --json | jq -e --arg a "$a" '.status.staged==null and .status.booted.image.imageDigest==$a'
        mark unsigned-rejected
        ;;
    update)
        mark check-new-tag
        sleep 15
        test "$(skopeo inspect --raw "docker://$target" | sha256sum | cut -d' ' -f1)" = "${b#sha256:}"
        systemctl is-active --quiet uupd.timer
        systemctl cat uupd.service | grep -q '^ExecStart=/usr/bin/uupd '
        install -d /run/systemd/system/uupd.timer.d
        cat > /run/systemd/system/uupd.timer.d/rehearsal.conf <<'DROPIN'
[Timer]
OnCalendar=
OnBootSec=
OnActiveSec=5s
RandomizedDelaySec=0
AccuracySec=1s
DROPIN
        systemctl daemon-reload
        trigger() { busctl get-property org.freedesktop.systemd1 /org/freedesktop/systemd1/unit/uupd_2etimer org.freedesktop.systemd1.Timer LastTriggerUSecMonotonic | awk '{print $2}'; }
        old=$(trigger)
        mark arm-real-timer
        systemctl restart uupd.timer
        for _ in {1..45}; do
            now=$(trigger)
            if ((now > old)); then break; fi
            sleep 1
        done
        ((now > old))
        mark real-timer-fired
        service_time() {
            busctl get-property org.freedesktop.systemd1 /org/freedesktop/systemd1/unit/uupd_2eservice \
                org.freedesktop.systemd1.Service "ExecMain${1}TimestampMonotonic" | awk '{print $2}'
        }
        for _ in {1..300}; do
            since=$(service_time Start)
            end=$(service_time Exit)
            if [[ $since =~ ^[0-9]+$ && $end =~ ^[0-9]+$ ]] && ((since >= now && end > since)); then break; fi
            sleep 2
        done
        ((since >= now && end > since))
        test "$(systemctl show uupd.service -p Result --value)" = success
        test "$(systemctl show uupd.service -p ExecMainStatus --value)" = 0
        journalctl -b -u uupd.service -o cat --no-pager > /run/timer-service
        grep -Eiq 'bootc.*upgrade.*progress-fd' /run/timer-service
        mark updater-finished
        bootc status --json | jq -e --arg b "$b" --arg a "$a" --arg t "$target" '
          .status.booted.image.imageDigest==$a and
          (.status.staged.image | .imageDigest==$b and .image.image==$t and .image.signature=="containerPolicy")'
        mark timer-staged-b
        ;;
    second)
        test "$(cat /usr/lib/rehearsal-release)" = B
        jq -e --arg a "$a" '.status.rollback.image.imageDigest==$a' <<< "$status"
        mark b-confirmed
        bootc rollback
        mark rollback-queued
        ;;
    rollback)
        jq -e --arg b "$b" '.status.rollback.image.imageDigest==$b' <<< "$status"
        mark a-restored
        ;;
    *) failed "$LINENO" ;;
esac
printf '\nPASS %s %s %s %s\n' "$nonce" "$phase" "$booted" "$(cat /proc/sys/kernel/random/boot_id)" >&3
systemctl --no-block poweroff
