#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
# Only for a fresh, standard GitHub-hosted Linux runner.
set -euo pipefail
[[ $GITHUB_ACTIONS == true && $RUNNER_ENVIRONMENT == github-hosted ]]
[[ $GITHUB_REPOSITORY == tusx/bazzite-dx-tusx && $GITHUB_REF == refs/heads/ci/diagnose-gate ]]
[[ $CANDIDATE =~ ^sha256:[a-f0-9]{64}$ ]]
prior=${OLD:-$BASE_SHA}
[[ $prior =~ ^sha256:[a-f0-9]{64}$ && $prior != "$CANDIDATE" ]]
[[ $VISIBILITY == public && -z $OLD ]]
work="$RUNNER_TEMP/diagnostic"
step=$1
if [[ $step == prepare ]]; then
mkdir -m 700 "$work"
cp ci/trust.sh build_files/check.sh test.pub "$work"
cp ci/diagnose-guest.sh "$work/guest.sh"
src=ghcr.io/ublue-os/bazzite-dx
key=upstream.pub
if [[ -n $OLD ]]; then src=ghcr.io/tusx/bazzite-dx-tusx; key=release.pub; fi
cosign verify --key "$key" --new-bundle-format=false "$src@$prior" >/dev/null 2>&1
echo "Verified prior signature"
# Do not copy runner registry credentials or keys into the VM.
{ sudo podman pull --quiet "$src@$prior"; } >"$work/pull.log" 2>&1
echo "Pulled prior at ${SECONDS}s"
cd "$work"
curl --proto '=https' --proto-redir '=https' --retry 5 --retry-max-time 100 --max-time 20 -fsSL https://raw.githubusercontent.com/ublue-os/bazzite/7f9bea07279444adb1d084a949a4a88a8711dbc2/secure_boot.der -o kernel.der
echo '4e5c68474cb133fd8984d9599762cece9100c3e6cd8a9709aeaabd85dd9e70d1  kernel.der' | sha256sum -c -
openssl x509 -inform DER -in kernel.der -out kernel.pem
virt-fw-vars --input /usr/share/OVMF/OVMF_VARS_4M.ms.fd --output vars.fd \
    --secure-boot --add-mok "$(cat /proc/sys/kernel/random/uuid)" kernel.pem >firmware.log 2>&1
# Match the argument that bazzite-hardware-setup otherwise adds and reboots for.
mkdir disk
truncate -s 64G disk/guest.raw
{ sudo podman run --rm --privileged --pid=host --ipc=host --pull=never \
    -v /var/lib/containers:/var/lib/containers -v /dev:/dev -v "$work/disk:/disk" \
    "$src@$prior" bootc install to-disk --via-loopback --generic-image \
    --filesystem ext4 --enforce-container-sigpolicy --target-imgref "$src@$prior" \
    --karg systemd.wants=g.service --karg bluetooth.disable_ertm=1 --karg console=tty0 --karg console=ttyS0,115200n8 /disk/guest.raw; } >install.log 2>&1
# All later deployments are fetched by the guest with its own enforced policy.
{ sudo podman image rm "$src@$prior"; } >cleanup.log 2>&1
echo "Installed prior at ${SECONDS}s"
cat > unit <<'UNIT'
[Unit]
ConditionPathExists=!/etc/initrd-release
After=network-online.target display-manager.service firewalld.service uupd.timer
Wants=network-online.target
[Service]
Type=oneshot
TimeoutStartSec=13min
ImportCredential=guest
ImportCredential=request
ImportCredential=trust
ImportCredential=check
ImportCredential=testkey
ExecStart=/usr/bin/bash %d/guest
StandardOutput=journal
StandardError=journal
UNIT
exit 0
fi
cd "$work"
case "$step" in
    before) test ! -e seen ;;
    candidate) test "$(wc -l <seen)" -eq 1 ;;
    after) test "$(wc -l <seen)" -eq 2 ;;
    *) exit 1 ;;
esac
for phase in before candidate after; do
    if [[ $step != "$phase" ]]; then continue; fi
    expected=$prior
    if [[ $phase == candidate ]]; then expected=$CANDIDATE; fi
    nonce=$(openssl rand -hex 24)
    echo "$phase $prior $CANDIDATE $(sha256sum < test.pub | cut -d' ' -f1) $nonce" > request
    echo "Booting $phase"
    # Runner device ACLs can be reset between VM starts. QEMU stays non-root.
    test "$(id -u)" -ne 0
    test -c /dev/kvm
    if ! test -w /dev/kvm; then echo "KVM access changed since previous check"; fi
    sudo setfacl -m "u:$(id -u):rw" /dev/kvm
    test -w /dev/kvm
    launch=()
    if [[ $(stat -c %G /dev/kvm) == kvm ]] && sudo -n -u "#$(id -u)" -g kvm -- test -w /dev/kvm 2>/dev/null; then
        launch=(sudo -n -u "#$(id -u)" -g kvm --)
    fi
    "${launch[@]}" python3 - <<'PYTHON'
import fcntl
import os
if os.getuid() == 0:
    raise SystemExit("Runner must be unprivileged")
with open("/dev/kvm", "rb+", buffering=0) as kvm:
    if fcntl.ioctl(kvm, 0xAE00, 0) != 12:
        raise SystemExit("KVM API unavailable")
PYTHON
    "${launch[@]}" timeout -k 15s 14m qemu-system-x86_64 -nodefaults -display none -no-reboot -accel kvm \
        -machine q35,smm=on -global driver=cfi.pflash01,property=secure,value=on \
        -cpu host -smp 2 -m 8192 -device virtio-rng-pci -device virtio-vga \
        -drive if=pflash,unit=0,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.secboot.fd \
        -drive if=pflash,unit=1,format=raw,file=vars.fd \
        -drive if=virtio,format=raw,file=disk/guest.raw -nic user,model=virtio-net-pci \
        -serial "file:$phase.console" -device virtio-serial-pci \
        -chardev "file,id=proof,path=$phase.serial" -device virtserialport,chardev=proof,name=org.test.proof \
        -fw_cfg name=opt/io.systemd.credentials/systemd.extra-unit.g.service,file=unit \
        -fw_cfg name=opt/io.systemd.credentials/guest,file=guest.sh \
        -fw_cfg name=opt/io.systemd.credentials/request,file=request \
        -fw_cfg name=opt/io.systemd.credentials/check,file=check.sh \
        -fw_cfg name=opt/io.systemd.credentials/trust,file=trust.sh \
        -fw_cfg name=opt/io.systemd.credentials/testkey,file=test.pub >qemu.log 2>&1 &
    vm=$!
    lines=0
    short=1
    if [[ $phase == before ]]; then short=0; fi
    events() {
        if [[ -f $phase.serial ]]; then
            tr -d '\r' < "$phase.serial" | grep -E '^(MARK [a-z0-9-]+|FAIL [a-z0-9-]+ [0-9]+)$' >events || true
            tail -n "+$((lines+1))" events
            lines=$(wc -l <events)
        fi
    }
    while kill -0 "$vm" 2>/dev/null; do
        sleep 5
        events
        if ((SECONDS > 180 && lines == 0)) || ((SECONDS > 300 && short == 1)); then
            echo "::error::Guest progress timed out"
            grep -Eio 'security violation|kernel panic|emergency mode|failed to start g.service|g.service: [a-z]+|ordering cycle|display-manager.service|sddm.service|dependency failed|invalid signature|permission denied|denied|rebooting|login:|not found' "$phase.console" | tail -15 || true
            kill "$vm" || true
            exit 1
        fi
    done
    wait "$vm"
    events
    boot=$(tr -d '\r' < "$phase.serial" | awk -v n="$nonce" -v p="$phase" -v d="$expected" \
        'NF==5 && $1=="PASS" && $2==n && $3==p && $4==d { print $5 }')
    [[ $boot =~ ^[0-9a-f-]{36}$ ]]
    if [[ -f seen ]] && grep -Fxq "$boot" seen; then exit 1; fi
    echo "$boot" >>seen
    echo "Verified $phase $expected"
done
