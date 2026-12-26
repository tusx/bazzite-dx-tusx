# SPDX-License-Identifier: GPL-3.0-only
import re
import unittest
from pathlib import Path
from unittest.mock import patch

import pipeline as p

A = "sha256:" + "a" * 64
B = "sha256:" + "b" * 64
C = "sha256:" + "c" * 64
REV = "d" * 64


class Release(unittest.TestCase):
    def test_guest_service_name(self):
        script = Path(__file__).with_name("vm.sh").read_text()
        units = re.findall(r"--karg\s+systemd\.wants=(\S+\.service)\s", script)
        self.assertEqual(len(units), 1)
        names = re.findall(r"-fw_cfg\s+name=([^,\s]+),", script)
        for name in names:
            # QEMU reserves one byte of its 56-byte field for the terminator.
            self.assertLessEqual(len(name.encode()), 55, name)
        expected = "opt/io.systemd.credentials/systemd.extra-unit." + units[0]
        self.assertIn(expected, names)
        self.assertIn(f"name={expected},file=unit", script)

    def test_guest_boot_and_trust(self):
        vm = Path(__file__).with_name("vm.sh").read_text()
        guest = Path(__file__).with_name("guest.sh").read_text()
        launch = vm.split('for phase in before candidate after; do', 1)[1]
        self.assertLess(launch.index('sudo setfacl'), launch.index('qemu-system-x86_64'))
        self.assertIn("--karg bluetooth.disable_ertm=1", vm)
        self.assertIn('bash trust "$CREDENTIALS_DIRECTORY/testkey" "$fingerprint"', guest)
        self.assertIn('name=org.test.proof', vm)
        self.assertIn('exec 3>/dev/virtio-ports/org.test.proof', guest)
        self.assertIn('boot_id)" >&3', guest)

    def test_cost_scope(self):
        env = dict(GITHUB_REPOSITORY=p.REPO, GITHUB_REF=p.MAIN, GITHUB_SHA=REV,
                   RUNNER_ENVIRONMENT="github-hosted", VISIBILITY="public",
                   RUNNER_ARCH="X64", GITHUB_ACTIONS="true", ZERO_SPEND_CONFIRMED="true")
        p.guard(env)
        for name, value in (("VISIBILITY", "private"), ("GITHUB_REF", "refs/heads/topic"),
                            ("ZERO_SPEND_CONFIRMED", "false"), ("ZERO_SPEND_CONFIRMED", ""),
                            ("GITHUB_REPOSITORY", "fork/image"), ("RUNNER_ENVIRONMENT", "self-hosted")):
            with self.subTest(name=name), self.assertRaises(ValueError):
                p.guard({**env, name: value})

    def test_digests(self):
        for bad in ("stable", A.upper(), "sha256:", B + "0", A + "\n", "@" + A):
            with self.assertRaises(ValueError):
                p.checked(bad)
        self.assertEqual(B, p.checked(B))

    def test_skip(self):
        labels = {"org.opencontainers.image.base.digest": A,
                  "org.opencontainers.image.revision": REV}
        self.assertTrue(p.current(labels, A, REV))
        self.assertFalse(p.current(labels, B, REV))
        self.assertFalse(p.current(labels, A, "d" * 40))
        self.assertFalse(p.current({}, A, REV))

    def test_first_run(self):
        with patch.object(p, "registry", return_value=None):
            for event, bootstrap in [("schedule", "true"), ("workflow_dispatch", "false")]:
                with patch.dict(p.ENV, GITHUB_EVENT_NAME=event, BOOTSTRAP=bootstrap):
                    with self.assertRaises(ValueError):
                        p.prior()

    def test_no_implicit_promotion(self):
        with patch.dict(p.ENV, PROMOTE_STABLE=""), self.assertRaisesRegex(ValueError, "release disabled"):
            p.promote()

    def test_incomplete_vm_result(self):
        with patch.object(p, "registry", side_effect=AssertionError):
            for proof, rollback in (("", A), (C, ""), (C, B), (B, A)):
                with patch.dict(p.ENV, PROMOTE_STABLE="enabled", CANDIDATE=C, OLD=A, BASE_SHA=B, PROOF=proof, ROLLBACK=rollback):
                    with self.assertRaises(ValueError):
                        p.promote()

    def test_stale_base(self):
        with patch.dict(p.ENV, OLD=A, BASE_SHA=B), patch.object(p, "prior", return_value=A), \
                patch.object(p, "upstream", return_value=C), self.assertRaises(ValueError):
            p.freshness()

    def test_failed_provenance(self):
        with patch.dict(p.ENV, PROMOTE_STABLE="enabled", PROOF=C, ROLLBACK=A, OLD=A, CANDIDATE=C), \
                patch.object(p, "provenance", side_effect=ValueError("unverified")), \
                patch.object(p, "sign", side_effect=AssertionError), self.assertRaisesRegex(ValueError, "unverified"):
            p.promote()


if __name__ == "__main__":
    unittest.main()
