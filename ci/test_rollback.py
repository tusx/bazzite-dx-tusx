# SPDX-License-Identifier: GPL-3.0-only
"""Offline safety checks. Registry, command and GitHub calls are intercepted."""
import io
import json
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

import pipeline as p
import rollback as r


class Recovery(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch("sys.stdout", io.StringIO()))
        self.configs = {}
        self.images = {}
        self.good = self.image(1)
        self.bad = self.image(2)
        self.enterContext(patch.object(r.snapshots, "tip", return_value=""))
        self.tag = self.bad
        self.puts = []
        self.enterContext(patch.dict(p.ENV, dict(
            GITHUB_REPOSITORY=p.REPO, GITHUB_REF=p.MAIN, RUNNER_ENVIRONMENT="github-hosted",
            VISIBILITY="public", RUNNER_ARCH="X64", GITHUB_ACTIONS="true", GITHUB_SHA="a"*64,
            ZERO_SPEND_CONFIRMED="true", GITHUB_EVENT_NAME="workflow_dispatch",
            GITHUB_WORKFLOW_REF=p.REPO + "/.github/workflows/security-rollback.yml@" + p.MAIN,
            GITHUB_ACTOR="tusx", GITHUB_TRIGGERING_ACTOR="tusx", APPLY_ROLLBACK="true",
            PROMOTE_STABLE="paused", OLD=self.bad, CANDIDATE=self.good), clear=True))
        self.enterContext(patch.object(p, "fetch", return_value=json.dumps({"commit": {"sha": "a"*64}})))
        self.enterContext(patch.object(p, "registry", side_effect=self.registry))
        self.enterContext(patch.object(subprocess, "check_output", side_effect=self.config))
        self.provenance = self.enterContext(patch.object(subprocess, "run"))
        self.verify = self.enterContext(patch.object(p, "verify"))
        self.enterContext(patch.object(p, "sign", side_effect=AssertionError))

    def image(self, day, *, channel=None):
        labels = {"org.opencontainers.image.revision": str(day)*64,
                  "org.opencontainers.image.base.digest": "sha256:" + str(day)*64}
        if channel:
            labels["io.tusx.inputs.channel"] = channel
        config = json.dumps({"created": f"2026-01-0{day}T00:00:00Z", "config": {"Labels": labels}}).encode()
        raw = json.dumps({"mediaType": p.MEDIA, "config": {"digest": p.digest(config)}}).encode()
        sha = p.digest(raw)
        self.configs[sha], self.images[sha] = config, raw
        return sha

    def registry(self, image, ref, body=None, *, anonymous=False, if_match=None):
        self.assertEqual(image, p.IMAGE)
        if body is not None:
            self.assertEqual(if_match, self.bad)
            self.puts.append((ref, body))
            self.tag = p.digest(body)
        return self.images[self.tag if ref == "stable" else ref]

    def config(self, args, **kwargs):
        self.assertEqual(args[:-1], ["skopeo", "inspect", "--config", "--raw"])
        return self.configs[args[-1].split("@")[1]]

    def blocked(self, **changes):
        with patch.dict(p.ENV, changes), self.assertRaises((ValueError, subprocess.CalledProcessError)):
            r.rollback("apply")
        self.assertEqual(self.puts, [])

    def test_read_only_default(self):
        with patch.dict(p.ENV, APPLY_ROLLBACK="false", PROMOTE_STABLE="enabled"):
            r.rollback("check")
        self.assertEqual(self.puts, [])
        self.assertEqual(self.verify.call_count, 2)
        workflow = (Path(__file__).parents[1] / ".github/workflows/security-rollback.yml").read_text()
        self.assertIn("default: false", workflow)
        self.assertIn("group: image-release", workflow)
        self.assertNotIn("SIGNING_SECRET", workflow)
        self.assertNotIn("packages: write", workflow.split("  restore:")[0])
        self.assertIn("inputs.apply && vars.PROMOTE_STABLE == 'paused'", workflow)
        main = (Path(__file__).parents[1] / ".github/workflows/image.yml").read_text()
        self.assertIn("group: image-release", main)
        plan = main.split("  plan:")[1].split("  build:")[0]
        self.assertIn("github.event_name == 'workflow_dispatch' && !inputs.capacity_only", plan)
        self.assertIn("vars.AUTO_FOLLOW == 'enabled' && vars.PROMOTE_STABLE != 'paused'", plan)
        self.assertIn("vars.PROMOTE_STABLE == 'enabled'", main.split("  promote:")[1])

    def test_apply_checks_both_releases_and_reads_back_anonymously(self):
        r.rollback("apply")
        self.assertEqual(self.puts, [("stable", self.images[self.good])])
        self.assertEqual(p.registry.call_args.args, (p.IMAGE, "stable"))
        self.assertEqual(p.registry.call_args.kwargs, {"anonymous": True})
        for i, sha in enumerate((self.bad, self.good)):
            rev = str(2-i)*64
            self.assertEqual(self.verify.call_args_list[i].args, (
                p.IMAGE, sha, "release.pub", {"base": "sha256:" + rev, "revision": rev}))
            cmd = self.provenance.call_args_list[i].args[0]
            self.assertIn("oci://" + p.IMAGE + "@" + sha, cmd)
            self.assertEqual(cmd[cmd.index("--signer-workflow")+1], p.WORKFLOW)
            self.assertEqual(cmd[cmd.index("--source-ref")+1], p.MAIN)
            self.assertEqual(cmd[cmd.index("--source-digest")+1], rev)
            self.assertIn("--deny-self-hosted-runners", cmd)

    def test_owner_main_hold_and_exact_digests_required(self):
        for key, bad in (("GITHUB_ACTOR", "other"), ("GITHUB_TRIGGERING_ACTOR", "other"),
                         ("GITHUB_EVENT_NAME", "push"), ("GITHUB_REF", "refs/heads/topic"),
                         ("GITHUB_WORKFLOW_REF", "other"), ("PROMOTE_STABLE", "enabled"),
                         ("PROMOTE_STABLE", ""), ("APPLY_ROLLBACK", "false"),
                         ("CANDIDATE", "latest"), ("CANDIDATE", self.bad), ("OLD", "stable"),
                         ("OLD", self.good), ("CANDIDATE", self.image(3))):
            with self.subTest(field=key):
                self.blocked(**{key: bad})

    def test_security_tag_image_is_ineligible_for_stable_recovery(self):
        self.blocked(CANDIDATE=self.image(1, channel="security"))

    def test_denied_recovery_base_never_retagged(self):
        with patch.object(r.dx, "state", return_value=r.dx.Policy(True, ("sha256:" + "1"*64,), 20)):
            self.blocked()

    def test_broken_signature_or_claims(self):
        for result in ([ValueError("bad signature")], [None, ValueError("candidate only")]):
            self.verify.side_effect = result
            self.blocked()

    def test_failed_provenance(self):
        self.provenance.side_effect = [None, subprocess.CalledProcessError(1, ["gh"])]
        self.blocked()

    def test_untrusted_config(self):
        self.configs[self.good] = self.configs[self.bad]
        self.blocked()

    def test_main_changed(self):
        p.fetch.return_value = json.dumps({"commit": {"sha": "b"*64}})
        self.blocked()

    def test_last_moment_tag_change(self):
        self.provenance.side_effect = lambda *args, **kwargs: setattr(self, "tag", self.good)
        self.blocked()

    def test_hold_rechecked(self):
        self.provenance.side_effect = lambda *args, **kwargs: p.ENV.update(PROMOTE_STABLE="enabled")
        self.blocked()

    def test_post_write_mismatch_fails_without_second_write(self):
        def stale_read(*args, **kwargs):
            data = self.registry(*args, **kwargs)
            return self.images[self.bad] if self.puts else data
        p.registry.side_effect = stale_read
        with self.assertRaises(ValueError):
            r.rollback("apply")
        self.assertEqual(len(self.puts), 1)


if __name__ == "__main__":
    unittest.main()
