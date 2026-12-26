#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
# Capacity probe only. No boot, build, package write or signing operation.
set -euo pipefail
python3 ci/pipeline.py guard
test -c /dev/kvm
sudo apt-get -qq update
sudo apt-get -qq install -y --no-install-recommends acl qemu-system-x86 ovmf-generic python3-virt-firmware
sudo setfacl -m "u:$(id -u):rw" /dev/kvm
test -w /dev/kvm
test -r /usr/share/OVMF/OVMF_VARS_4M.ms.fd
test -r /usr/share/OVMF/OVMF_CODE_4M.secboot.fd
command -v virt-fw-vars qemu-system-x86_64 podman skopeo >/dev/null
python3 - <<'PY'
import fcntl
import os
import shutil
from pathlib import Path

with open("/dev/kvm", "rb+", buffering=0) as kvm:
    version = fcntl.ioctl(kvm, 0xAE00, 0)  # KVM_GET_API_VERSION
mem = int(next(x for x in Path("/proc/meminfo").read_text().splitlines()
               if x.startswith("MemAvailable:")).split()[1]) * 1024
free = min(shutil.disk_usage(p).free for p in ("/var/lib", os.environ["RUNNER_TEMP"]))
message = f"Capacity only. KVM API {version}, available memory {mem} bytes, free disk {free} bytes."
print(message)
with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as report:
    print(message, file=report)
if version != 12 or mem < 10 * 1024**3 or free < 44 * 1024**3:
    raise SystemExit("Insufficient KVM, RAM or disk on the standard runner")
PY
