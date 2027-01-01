# SPDX-License-Identifier: GPL-3.0-only
"""Offline tests. No registry writes, hosted jobs, package installs or container execution."""
import base64
import copy
import io
import json
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch

import pipeline as p
import propose as u
from build_files import inputs as i

HEAD = "a" * 64
OLD = "b" * 64
ROOT = Path(__file__).resolve().parents[1]
CURRENT = i.parse((ROOT / i.LOCK).read_text())
NEW = {**CURRENT, "base": "sha256:" + "f" * 64}


class Inputs(unittest.TestCase):
    def test_canonical_schema(self):
        raw = i.encode(CURRENT)
        for value in (raw + " ", raw.replace("{", '{"base":null,', 1),
                      i.encode({**CURRENT, "path": ".github"}), i.encode({**CURRENT, "base": "stable"}),
                      i.encode({**CURRENT, "fedora": "../45"}), i.encode({**CURRENT, "rpms": {}}),
                      i.encode({**CURRENT, "mergerfs": {**CURRENT["mergerfs"], "version": "latest"}})):
            with self.assertRaises(ValueError):
                i.parse(value)

    def test_bad_rpm_identifiers(self):
        for name in ("../file", "-script", "*", "a b", "extra\noutput", "noarch-1:1.x86_32"):
            bad = {**CURRENT["rpms"], name: "a" * 64}
            with self.assertRaises(ValueError):
                i.parse(i.encode({**CURRENT, "rpms": bad}))

    def test_missing_and_tampered_downloads(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "pkg"
            target.write_bytes(b"wrong")
            for code in (0, 1):
                with patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], code)), \
                        self.assertRaises(ValueError):
                    i.download(target, "a" * 64, ["https://example.invalid"])

    def test_bad_signature_stops_before_query(self):
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / "input.rpm").touch()
            with patch.object(subprocess, "run", side_effect=[None, subprocess.CalledProcessError(1, [])]), \
                    patch.object(i, "query", side_effect=AssertionError), self.assertRaises(subprocess.CalledProcessError):
                i.inspect_rpms(Path(directory), "45")

    def test_offline_exact_transaction(self):
        rpms = set(CURRENT["rpms"])
        for after in (rpms | {"original"}, rpms, rpms | {"original", "extra"}, {"original"}):
            with patch.object(i, "inspect_rpms", return_value=CURRENT["rpms"]), \
                    patch.object(i, "query", side_effect=[{"original"}, after]), \
                    patch.object(subprocess, "run") as install:
                if after == rpms | {"original"}:
                    i.install(ROOT / "build_files", CURRENT["fedora"])
                    self.assertIn("--disable-repo=*", install.call_args.args[0])
                    self.assertIn("--setopt=localpkg_gpgcheck=1", install.call_args.args[0])
                else:
                    with self.assertRaises(ValueError):
                        i.install(ROOT / "build_files", CURRENT["fedora"])

    def test_dependency_drift_stops_before_install(self):
        wrong = copy.copy(CURRENT["rpms"])
        wrong.pop(next(iter(wrong)))
        with patch.object(i, "inspect_rpms", return_value=wrong), \
                patch.object(subprocess, "run", side_effect=AssertionError), self.assertRaises(ValueError):
            i.install(ROOT / "build_files", CURRENT["fedora"])

    def test_no_floating_base_for_builds(self):
        with patch.object(p, "registry", return_value=b"wrong") as registry, \
                patch.object(p, "verify", side_effect=AssertionError), self.assertRaises(ValueError):
            p.upstream()
        registry.assert_called_once_with(p.BASE, CURRENT["base"])

    def test_job_isolation(self):
        flows = ROOT / ".github/workflows"
        jobs = (flows / "image.yml").read_text()
        build = jobs.split("\n  build:")[1].split("\n  public-pull:")[0]
        vm = jobs.split("\n  vm:")[1].split("\n  promote:")[0]
        self.assertIn("--network=none", build)
        for section in (vm, build):
            for text in ("SIGNING_SECRET", "environment:", "id-token:", "contents: write"):
                self.assertNotIn(text, section)
        self.assertNotIn("packages: write", vm)
        script = (ROOT / "ci/vm.sh").read_text()
        self.assertIn("restrict=on", script)
        self.assertIn("if [[ $phase == before ]]; then nic=", script)
        self.assertIn('env -i HOME="$work"', script)
        self.assertIn('-nic "$nic"', script)
        proposal = (flows / "propose-inputs.yml").read_text()
        self.assertNotIn("secrets.", proposal)
        self.assertNotIn("pull-requests: write", proposal)
        self.assertIn("pull-requests: read", proposal)
        self.assertNotIn("contents: write", proposal.split("\n  proposal-branch:")[0])


class Proposals(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(p.ENV, dict(
            GITHUB_SHA=HEAD, GITHUB_EVENT_NAME="workflow_dispatch", GITHUB_ACTOR="tusx",
            GITHUB_TRIGGERING_ACTOR="tusx", GITHUB_WORKFLOW_REF=u.WORKFLOW,
            GITHUB_REPOSITORY=p.REPO, GITHUB_REF=p.MAIN, RUNNER_ENVIRONMENT="github-hosted",
            GITHUB_ACTIONS="true", VISIBILITY="public", RUNNER_ARCH="X64", ZERO_SPEND_CONFIRMED="true",
            FROM_MAIN="", PROPOSAL=base64.b64encode(i.encode(NEW).encode()).decode()), clear=True))
        self.enterContext(patch.object(p, "main_head"))
        self.enterContext(patch.object(u.dx, "state", return_value=u.dx.Policy()))
        self.enterContext(patch("sys.stdout", io.StringIO()))

    def test_owner_or_schedule_only(self):
        u.authorize()
        for key in ("GITHUB_ACTOR", "GITHUB_TRIGGERING_ACTOR", "GITHUB_WORKFLOW_REF", "GITHUB_REF"):
            with patch.dict(p.ENV, {key: "other"}), self.assertRaises(ValueError):
                u.authorize()
        with patch.dict(p.ENV, GITHUB_EVENT_NAME="schedule"):
            u.authorize()
            with patch.dict(p.ENV, FROM_MAIN=OLD), self.assertRaises(ValueError):
                u.authorize()

    def test_history_never_checks_out_code(self):
        raw = i.encode(NEW)
        with patch.object(u, "git", side_effect=[HEAD + "\n" + OLD, "blob", str(len(raw)), raw]) as cmd:
            self.assertEqual(u.historical(OLD), NEW)
            self.assertEqual(cmd.call_args_list[0].args, ("rev-list", "--first-parent", HEAD))
            self.assertEqual(cmd.call_args.args, ("cat-file", "blob", OLD + ":" + str(i.LOCK)))
        for bad in ("--help", "main", OLD[:40], "c" * 64):
            with patch.object(u, "git", return_value=HEAD), self.assertRaises(ValueError):
                u.historical(bad)

    def test_no_change_no_output(self):
        service = SimpleNamespace(maintain=lambda old, new: new, verify=lambda obj: None)
        with patch.dict(sys.modules, advisory=service), patch.object(p, "upstream", return_value=CURRENT["base"]), \
                patch.object(u.history, "tip", return_value=HEAD), \
                patch.object(u.history, "read_commit", return_value=CURRENT), \
                patch.object(u, "discover", return_value=CURRENT), patch.object(p, "output") as output:
            u.resolve()
            output.assert_not_called()

    def test_history_rechecks_signature(self):
        with patch.dict(p.ENV, FROM_MAIN=OLD), patch.object(u, "historical", return_value=NEW), \
                patch.object(u.history, "tip", return_value=""), \
                patch.object(p, "upstream", side_effect=ValueError) as verify, \
                patch.object(p, "output", side_effect=AssertionError), self.assertRaises(ValueError):
            u.resolve()
        verify.assert_called_once_with(NEW["base"])

    def test_confused_writer_refuses(self):
        changed = {**NEW, "mergerfs": {**NEW["mergerfs"], "version": "1.0.0"}}
        with patch.object(u, "api", side_effect=AssertionError):
            with patch.dict(p.ENV, FROM_MAIN=OLD), patch.object(u, "historical", return_value=CURRENT), \
                    self.assertRaises(ValueError):
                u.publish()
            for lock in (CURRENT, changed):
                with patch.dict(p.ENV, PROPOSAL=base64.b64encode(i.encode(lock).encode()).decode()), \
                        self.assertRaises(ValueError):
                    u.publish()

    def test_branch_write_and_race(self):
        commit = {"sha": OLD, "parents": [{"sha": HEAD}], "commit": {"tree": {"sha": "tree"}, "verification": {"verified": True}},
                  "author": {"login": "github-actions[bot]", "id": 41898282}, "committer": {"login": "web-flow", "id": 19864447}}
        for first, last, actual in ((None, OLD, commit), (OLD, OLD, commit), (OLD, HEAD, commit),
                                    (OLD, OLD, {**commit, "parents": []}),
                                    (OLD, OLD, {**commit, "author": {"login": "other"}})):
            with tempfile.TemporaryDirectory() as tmp, \
                    patch.dict(p.ENV, GITHUB_STEP_SUMMARY=str(Path(tmp) / "summary")), \
                    patch.object(u, "git", side_effect=[HEAD, "base"]), \
                    patch.object(u, "ref_sha", side_effect=[first, last]), \
                    patch.object(u, "api", side_effect=[{"sha": "tree"}] +
                                 ([] if first else [{"sha": OLD}, {}]) + [actual]) as api:
                if last != OLD or actual != commit:
                    with self.assertRaises(ValueError):
                        u.publish()
                else:
                    u.publish()
                self.assertEqual(api.call_args_list[0].args[1]["tree"], [
                    {"path": str(i.LOCK), "content": i.encode(NEW), "type": "blob", "mode": "100644"}])
                if first:
                    self.assertEqual(api.call_count, 2)
                else:
                    ref = api.call_args_list[2].args[1]["ref"]
                    self.assertRegex(ref, "^refs/heads/updates/inputs-[a-f0-9]{64}$")
