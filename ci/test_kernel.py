# SPDX-License-Identifier: GPL-3.0-only
"""Regression checks for the DX kernel guard, independent of host capabilities."""
import tempfile
import unittest
from pathlib import Path

from build_files.kernel import REQUIRED, check_config, inventory


OPTIONS = {f"CONFIG_{key}": "y" for key in REQUIRED}
OPTIONS["CONFIG_LSM"] = '"selinux,bpf,landlock"'


def config(options):
    return "".join(f"{k}={v}\n" for k, v in options.items())


class Kernel(unittest.TestCase):
    def test_required_capabilities(self):
        check_config(config(OPTIONS))
        for key in ("MODULE_SIG", "MODULE_SIG_ALL", "AMD_IOMMU", "TCG_TPM",
                    "SECURITY_LOCKDOWN_LSM", "BPF_LSM", "BPF_SYSCALL",
                    "SECURITYFS", "EFI", "EFI_STUB", "EFIVAR_FS"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                check_config(config({**OPTIONS, "CONFIG_" + key: "m"}))

    def test_bpf_token(self):
        for value in ('"bpf,selinux"', '"selinux,bpf"'):
            check_config(config({**OPTIONS, "CONFIG_LSM": value}))
        for value in ('"selinux,ebpf"', '"bpf_test"', '""'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                check_config(config({**OPTIONS, "CONFIG_LSM": value}))

    def test_inventory_covers_all_kernels_and_configs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(ValueError):
                inventory(root)
            for name in ("first", "second"):
                folder = root / name
                folder.mkdir()
                (folder / "vmlinuz").write_bytes(b"fixture")
                with self.assertRaises(FileNotFoundError):
                    inventory(root)
                (folder / "config").write_text(config(OPTIONS))
            original = inventory(root)
            self.assertEqual(original, inventory(root))
            for path in original:
                target = root / path
                before = target.read_bytes()
                target.write_bytes(before + b"\n")
                self.assertNotEqual(original, inventory(root))
                target.write_bytes(before)
            (root / "second" / "config").write_text("")
            with self.assertRaises(ValueError):
                inventory(root)
