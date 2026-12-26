# SPDX-License-Identifier: GPL-3.0-only
"""Run only OVMF on the isolated public preflight runner."""
import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess
import time


def require(ok, reason):
    if not ok:
        raise SystemExit(reason)


def check_vars(label):
    subprocess.run(["virt-fw-vars", "--input", "vars.fd", "--output-json", label + ".json"],
                   check=True)
    data = json.loads(Path(label + ".json").read_text())
    fields = {v["name"]: bytes.fromhex(v["data"]) for v in data["variables"]}
    require(fields.get("SecureBootEnable") == b"\x01", "Secure Boot setting missing")
    require(all(fields.get(k) for k in ("PK", "KEK", "db")), "UEFI trust database incomplete")
    require(Path("kernel.der").read_bytes() in fields.get("MokList", b""), "MOK mismatch")
    print(label, "SecureBootEnable=1, PK, KEK, db and pinned MOK verified")
    return fields


def command(name, **args):
    packet = {"execute": name, "arguments": args}
    proc.stdin.write(json.dumps(packet) + "\n")
    proc.stdin.flush()
    while True:
        response = proc.stdout.readline()
        require(response, "QEMU terminated")
        result = json.loads(response)
        if "event" not in result:
            require("return" in result, "QMP failed for " + name)
            return result["return"]


require(os.environ["RUNNER_ENVIRONMENT"] == "github-hosted" and
        os.environ["GITHUB_REF"] == "refs/heads/ci/verify-build" and
        Path.cwd() == Path(os.environ["RUNNER_TEMP"]), "wrong environment")
with open("/dev/kvm", "rb+", buffering=0) as kvm:
    version = fcntl.ioctl(kvm, 0xAE00, 0)
memory = int(next(line for line in Path("/proc/meminfo").read_text().splitlines()
                  if line.startswith("MemAvailable:")).split()[1]) * 1024
free = min(shutil.disk_usage(p).free for p in ("/var/lib", "."))
print(f"KVM API {version}, available RAM {memory} bytes, free disk {free} bytes", flush=True)
require(version == 12 and memory >= 10 * 1024**3 and free >= 44 * 1024**3,
        "Resource threshold not met")
require("user" in subprocess.check_output(["qemu-system-x86_64", "-netdev", "help"],
                                         text=True).split(), "QEMU user networking absent")
before = check_vars("before")
args = [
    "qemu-system-x86_64", "-nodefaults", "-display", "none", "-no-reboot",
    "-accel", "kvm", "-machine", "q35,smm=on",
    "-global", "driver=cfi.pflash01,property=secure,value=on",
    "-cpu", "host", "-smp", "2", "-m", "8192", "-device", "virtio-rng-pci",
    "-device", "virtio-vga", "-nic", "none", "-serial", "null", "-serial", "null",
    "-drive", "if=pflash,unit=0,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.secboot.fd",
    "-drive", "if=pflash,unit=1,format=raw,file=vars.fd",
    "-fw_cfg", "name=opt/io.systemd.credentials/systemd.extra-unit.g.service,string=probe",
    "-S", "-qmp", "stdio",
]
with subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as proc:
    try:
        require("QMP" in json.loads(proc.stdout.readline() or "{}"), "missing QMP greeting")
        command("qmp_capabilities")
        kvm = command("query-kvm")
        require(kvm["present"] and kvm["enabled"], "KVM acceleration absent")
        require(len(command("query-cpus-fast")) == 2, "unexpected vCPU count")
        require(command("query-memory-size-summary")["base-memory"] == 8 * 1024**3,
                "unexpected guest RAM")
        command("cont")
        time.sleep(12)
        require(command("query-status")["running"], "QEMU stopped unexpectedly")
        print("QMP confirmed KVM enabled, two vCPUs, 8 GiB RAM, running for 12 seconds")
        command("quit")
        require(proc.wait(timeout=5) == 0, "QEMU exit failure")
    finally:
        if proc.poll() is None:
            proc.terminate()
after = check_vars("after")
require(after != before and after.get("BootOrder"), "no firmware boot manager evidence")
print("OVMF updated its disposable boot manager variables. No operating system was booted.")
