#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
set -Eeuo pipefail
[[ $GITHUB_ACTIONS == true && $RUNNER_ENVIRONMENT == github-hosted && $VISIBILITY == public ]]
[[ $GITHUB_REPOSITORY == tusx/bazzite-dx-tusx && $GITHUB_REF == refs/heads/ci/vm-rehearsal ]]
[[ $BASE_SHA =~ ^sha256:[0-9a-f]{64}$ ]]
base=ghcr.io/ublue-os/bazzite-dx@$BASE_SHA
work=$(mktemp -d "$RUNNER_TEMP/rehearsal.XXXXXXXX")
section=prepare
fail() {
    trap - ERR
    echo "::error::Failure in $section at line $1"
    if [[ -f $work/current.log ]]; then
        grep -Eio 'no space left on device|permission denied|operation not permitted|no such file or directory|not a block device|no matching signatures|signature verification failed|no signature|untrusted|unsupported|invalid argument|unknown flag|failed to initialize kvm|could not access kvm kernel module|failed to [a-z]+|error [a-z]+|exit status [0-9]+|bad request|certificate signed by unknown authority|connection refused|not found|timed out|read-only file system|not a valid|not bootable|loop device|not enough free space|status code [0-9]+|bad gateway|no such host|not supported|invalid reference format|error: [a-zA-Z]+|unexpected argument' "$work/current.log" | tail -12 || true
    fi
    exit 1
}
exec 4>&1
trap 'fail $LINENO >&4' ERR
step() { section=$1; echo "Phase $section at ${SECONDS}s"; : > "$work/current.log"; }
step build-A
ctx=$(bash ci/context.sh)
{ sudo podman build --format oci --pull=always --layers=false \
    --build-arg "BASE=$base" --build-arg "DIGEST=$BASE_SHA" --build-arg "REVISION=$REVIEW" \
    -t localhost/rehearsal:a "$ctx"; } > "$work/current.log" 2>&1
cp ci/rehearsal-guest.sh "$work/guest"
cp build_files/check.sh "$work/check"
sed 's|^repo=ghcr.io/tusx/bazzite-dx-tusx$|repo=registry.test:5443/rehearsal|' ci/trust.sh > "$work/trust"
cd "$work"
step build-B
mkdir delta
cat > delta/Containerfile <<'DELTA'
FROM localhost/rehearsal:a
RUN printf 'B\n' > /usr/lib/rehearsal-release && bootc container lint
DELTA
{ sudo podman build --format oci --pull=never --layers=false -t localhost/rehearsal:b delta; } >current.log 2>&1
step install-verified-base
# Mirror the argument bazzite-hardware-setup otherwise adds with a first-boot reboot.
mkdir disk
truncate -s 64G disk/guest.raw
{ sudo podman run --rm --privileged --pid=host --ipc=host --pull=missing \
    -v /var/lib/containers:/var/lib/containers -v /dev:/dev -v "$work/disk:/disk" \
    "$base" bootc install to-disk --via-loopback --generic-image --filesystem ext4 \
    --enforce-container-sigpolicy --target-imgref "$base" \
    --karg systemd.wants=g.service --karg bluetooth.disable_ertm=1 --karg console=tty0 --karg console=ttyS0,115200n8 \
    /disk/guest.raw; } >current.log 2>&1
test -w disk/guest.raw
step firmware
curl -fsSL --proto '=https' https://raw.githubusercontent.com/ublue-os/bazzite/7f9bea07279444adb1d084a949a4a88a8711dbc2/secure_boot.der -o kernel.der
echo '4e5c68474cb133fd8984d9599762cece9100c3e6cd8a9709aeaabd85dd9e70d1  kernel.der' | sha256sum -c -
openssl x509 -inform DER -in kernel.der -out kernel.pem
virt-fw-vars --input /usr/share/OVMF/OVMF_VARS_4M.ms.fd --output vars.fd \
    --secure-boot --add-mok "$(cat /proc/sys/kernel/random/uuid)" kernel.pem >current.log 2>&1
step loopback-registry
umask 077
mkdir certs
openssl req -x509 -newkey rsa:3072 -nodes -days 1 -subj '/CN=registry.test' \
    -addext 'subjectAltName=DNS:registry.test' -keyout tls.key -out certs/ca.crt >current.log 2>&1
printf '127.0.0.1 registry.test\n' | sudo tee -a /etc/hosts >/dev/null
cat > registry.yaml <<YAML
version: 0.1
log:
  level: error
storage:
  filesystem:
    rootdirectory: $work/registry
http:
  addr: 127.0.0.1:5443
  tls:
    certificate: $work/certs/ca.crt
    key: $work/tls.key
YAML
"$RUNNER_TEMP/distribution/usr/bin/docker-registry" serve registry.yaml >registry.log 2>&1 &
registry=$!
trap 'kill "$registry" 2>/dev/null || true' EXIT
repo=registry.test:5443/rehearsal
export NO_PROXY=registry.test,127.0.0.1,localhost
curl --retry 8 --retry-connrefused --cacert certs/ca.crt -fsS https://registry.test:5443/v2/ >current.log 2>&1
export COSIGN_PASSWORD=''
cosign generate-key-pair >current.log 2>&1
sign() {
    # Only the per-run registry sees the local signatures. The guest enforces
    # the pinned public key and repository with containers/image sigstoreSigned.
    cosign sign -y --key cosign.key --new-bundle-format=false --use-signing-config=false \
        --tlog-upload=false --registry-referrers-mode=legacy --registry-cacert certs/ca.crt \
        "$repo@$1" >current.log 2>&1
    curl --cacert certs/ca.crt -fsS "https://registry.test:5443/v2/rehearsal/manifests/sha256-${1#sha256:}.sig" \
        -H 'Accept: application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.v2+json' -o signature.json
}
push_local() {
    { sudo podman push --format oci --compression-format zstd --compression-level 1 \
        --cert-dir "$work/certs" --digestfile "$work/$1.digest" "localhost/rehearsal:$1" \
        "docker://$repo:$2"; } >current.log 2>&1
}
step local-A
push_local a channel
a=$(sudo cat a.digest)
[[ $a =~ ^sha256:[a-f0-9]{64}$ ]]
step sign-A
sign "$a"
step local-B
push_local b next
b=$(sudo cat b.digest)
[[ $b =~ ^sha256:[a-f0-9]{64}$ && $a != "$b" ]]
printf 'A %s\nB %s\n' "$a" "$b"
channel() {
    local uri=https://registry.test:5443/v2/rehearsal/manifests
    curl --cacert certs/ca.crt -fsS -H 'Accept: application/vnd.oci.image.manifest.v1+json' "$uri/$1" -o manifest.json
    test "sha256:$(sha256sum < manifest.json | cut -d' ' -f1)" = "$1"
    curl --cacert certs/ca.crt -fsS -X PUT -H 'Content-Type: application/vnd.oci.image.manifest.v1+json' \
        --data-binary @manifest.json "$uri/channel" -o /dev/null
}
cat > unit <<'UNIT'
[Unit]
ConditionPathExists=!/etc/initrd-release
After=network-online.target firewalld.service uupd.timer
Wants=network-online.target
[Service]
Type=oneshot
TimeoutStartSec=20min
ImportCredential=guest
ImportCredential=request
ImportCredential=trust
ImportCredential=check
ImportCredential=testkey
ImportCredential=ca
ExecStart=/usr/bin/bash %d/guest
StandardOutput=journal
StandardError=journal
UNIT
declare -A seen=()
persist=$(openssl rand -hex 16)
for phase in base first update second rollback; do
    expected=$a
    if [[ $phase == base ]]; then expected=$BASE_SHA; fi
    if [[ $phase == update ]]; then
        step sign-and-advance-B
        sign "$b"
        channel "$b"
    fi
    if [[ $phase == second ]]; then expected=$b; fi
    step "boot-$phase"
    nonce=$(openssl rand -hex 16)
    echo "$phase $expected $a $b $(sha256sum < cosign.pub | cut -d' ' -f1) $nonce $persist" > request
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
    "${launch[@]}" timeout 18m qemu-system-x86_64 -nodefaults -display none -no-reboot -accel kvm \
        -machine q35,smm=on -global driver=cfi.pflash01,property=secure,value=on \
        -cpu host -smp 2 -m 8192 -device virtio-rng-pci -device virtio-vga \
        -drive if=pflash,unit=0,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.secboot.fd \
        -drive if=pflash,unit=1,format=raw,file=vars.fd \
        -drive if=virtio,format=raw,file=disk/guest.raw -nic user,model=virtio-net-pci \
        -serial "file:$phase.console" -device virtio-serial-pci \
        -chardev "file,id=proof,path=$phase.serial" -device virtserialport,chardev=proof,name=org.test.proof \
        -fw_cfg name=opt/io.systemd.credentials/systemd.extra-unit.g.service,file=unit \
        -fw_cfg name=opt/io.systemd.credentials/guest,file=guest \
        -fw_cfg name=opt/io.systemd.credentials/request,file=request \
        -fw_cfg name=opt/io.systemd.credentials/check,file=check \
        -fw_cfg name=opt/io.systemd.credentials/trust,file=trust \
        -fw_cfg name=opt/io.systemd.credentials/testkey,file=cosign.pub \
        -fw_cfg name=opt/io.systemd.credentials/ca,file=certs/ca.crt >current.log 2>&1 &
    vm=$!
    elapsed=0
    lines=0
    events() {
        if [[ -f $phase.serial ]]; then
            tr -d '\r' < "$phase.serial" | grep -Eo '(MARK [a-z0-9-]+|FAIL [a-z0-9-]+ [0-9]+)' >events || true
            tail -n "+$((lines+1))" events
            lines=$(wc -l < events)
        fi
    }
    while kill -0 "$vm" 2>/dev/null; do
        sleep 5
        elapsed=$((elapsed+5))
        events
        if ((elapsed >= 180 && lines == 0)); then
            grep -Eio 'security violation|bad shim signature|verification failed|failed to start [a-zA-Z0-9.-]+|kernel panic|failed to mount|emergency mode|dracut-initqueue|no bootable device|unable to mount|g.service|booting linux|invalid signature|grub rescue|reached target [a-zA-Z0-9 .-]+|login:|systemd [0-9]+' "$phase.console" | tail -20 || true
            kill "$vm" || true
            exit 1
        fi
    done
    if ! wait "$vm"; then
        if ! test -w /dev/kvm; then echo "KVM access lost"; fi
        fail "$LINENO"
    fi
    events
    echo "Serial bytes $(wc -c < "$phase.serial")"
    grep -Eio "security violation|kernel panic|emergency mode|watchdog|shutdown|powering off|rebooting|restarting system|power down|systemd-shutdown|failed to start g.service|g.service: [a-z]+|systemd-coredump|oom-kill" "$phase.console" | tail -12 || true
    echo "Boot time ${elapsed}s, free disk bytes $(df --output=avail -B1 . | tail -1)"
    boot=$(tr -d '\r' < "$phase.serial" | grep -Eo 'PASS [a-f0-9]{32} [a-z]+ sha256:[a-f0-9]{64} [0-9a-f-]{36}' | awk -v n="$nonce" -v p="$phase" -v d="$expected" \
        'NF==5 && $1=="PASS" && $2==n && $3==p && $4==d { print $5 }')
    [[ $boot =~ ^[0-9a-f-]{36}$ && -z ${seen[$boot]+x} ]]
    seen[$boot]=1
    echo "Verified distinct secure boot $phase $expected"
done
echo "Signed A, automatic B, rollback A and persistent state verified in disposable VM"
