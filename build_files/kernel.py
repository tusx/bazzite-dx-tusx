# SPDX-License-Identifier: GPL-3.0-only
"""Check the packaged DX kernels without inspecting the build host."""
from hashlib import file_digest
from pathlib import Path

REQUIRED = {
    "MODULE_SIG", "MODULE_SIG_ALL", "AMD_IOMMU", "TCG_TPM",
    "SECURITY_LOCKDOWN_LSM", "BPF_LSM", "BPF_SYSCALL", "SECURITYFS",
    "EFI", "EFI_STUB", "EFIVAR_FS",
}


def check_config(text):
    options = dict(line.split("=", 1) for line in text.splitlines()
                   if line.startswith("CONFIG_") and "=" in line)
    missing = sorted(name for name in REQUIRED if options.get("CONFIG_" + name) != "y")
    if missing:
        raise ValueError("Missing built-in kernel capabilities: " + ", ".join(missing))
    if "bpf" not in options.get("CONFIG_LSM", "").strip('"').split(","):
        raise ValueError("BPF absent from default LSM list")


def inventory(root):
    kernels = sorted(root.glob("*/vmlinuz"))
    if not kernels:
        raise ValueError("No packaged kernel")
    hashes = {}
    for image in kernels:
        config = image.with_name("config")
        check_config(config.read_text())
        for path in (image, config):
            with path.open("rb") as stream:
                hashes[str(path.relative_to(root))] = file_digest(stream, "sha256").hexdigest()
    return hashes


if __name__ == "__main__":
    print(inventory(Path("/usr/lib/modules")))
