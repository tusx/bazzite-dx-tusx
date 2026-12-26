# SPDX-License-Identifier: GPL-3.0-only
"""Offline DX policy, rollback and fast-forward checks. No real release or tag writes."""
import base64
import copy
from datetime import datetime, timezone
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import advisory
import dx
import pipeline as p
import propose as u
import snapshots as s
from build_files import inputs as i

EARLY = "1" * 64
TIP = "2" * 64
RESULT = "3" * 64
GOOD = i.parse(i.LOCK.read_text())
BAD = {**GOOD, "base": "sha256:" + "e" * 64}
FIXED = {**GOOD, "base": "sha256:" + "f" * 64}
HELD = dx.Policy(True, (BAD["base"],), 20)


def metadata(digest, _release):
    day = {GOOD["base"]: 1, BAD["base"]: 2, FIXED["base"]: 3}[digest]
    return day * 10, datetime(2026, 1, day, tzinfo=timezone.utc)


class Upstream(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(p.ENV, GITHUB_EVENT_NAME="workflow_dispatch", GITHUB_ACTOR="tusx",
                                     GITHUB_TRIGGERING_ACTOR="tusx", GITHUB_SHA=TIP, clear=True))
        self.enterContext(patch("sys.stdout", io.StringIO()))
        self.enterContext(patch.object(p, "main_head"))
        self.enterContext(patch.object(p, "fetch", side_effect=AssertionError("unexpected network")))
        self.enterContext(patch.object(p, "registry", side_effect=AssertionError("unexpected registry write")))
        self.base = self.enterContext(patch.object(p, "upstream",
                                      side_effect=lambda ref: FIXED["base"] if ref == "stable" else ref))
        self.meta = self.enterContext(patch.object(dx, "metadata", side_effect=metadata))
        self.head = self.enterContext(patch.object(s, "tip", return_value=TIP))
        self.policy = self.enterContext(patch.object(dx, "state", return_value=dx.Policy()))
        self.read = self.enterContext(patch.object(s, "read_commit", return_value=BAD))
        self.out = self.enterContext(patch.object(p, "output"))
        self.rollback = dict(DX_ACTION="rollback", EXPECTED_PACKAGES=TIP,
                             EXPECTED_DX=BAD["base"], ROLLBACK_TO=EARLY, PROMOTE_STABLE="paused")
        self.resume = dict(DX_ACTION="resume", EXPECTED_PACKAGES=TIP, EXPECTED_DX=FIXED["base"])

    def test_default_follows_and_explicit_disable(self):
        self.assertEqual(dx.next_base(TIP, GOOD, dx.Policy()), FIXED["base"])
        for value in ("disabled", "off", "bad", "ENABLED"):
            with patch.dict(p.ENV, FOLLOW_DX=value):
                self.assertEqual(dx.next_base(TIP, GOOD, dx.Policy()), GOOD["base"])
        self.assertEqual(dx.next_base(TIP, GOOD, HELD), GOOD["base"])
        self.assertEqual(dx.next_base(TIP, GOOD, dx.Policy(), editing=True), GOOD["base"])

    def test_schedule_never_releases_a_hold(self):
        self.policy.return_value = HELD
        self.read.return_value = GOOD
        with patch.dict(p.ENV, GITHUB_EVENT_NAME="schedule"), patch.object(advisory, "verify") as check, \
                patch.object(u, "discover", side_effect=AssertionError):
            u.resolve()
        check.assert_called_once_with(GOOD)
        self.base.assert_called_once_with(GOOD["base"])
        self.out.assert_not_called()

    def test_rollback_and_resume_are_separate_owner_actions(self):
        for overrides in ({"GITHUB_EVENT_NAME": "schedule"}, {"GITHUB_ACTOR": "other"},
                          {"GITHUB_TRIGGERING_ACTOR": "other"}, {"REMOVE_PACKAGES": "nodejs"},
                          {"MERGE_APPROVED": "true"}, {"FROM_MAIN": TIP}, {"EXPECTED_PACKAGES": "main"},
                          {"EXPECTED_DX": "stable"}, {"ROLLBACK_TO": "latest"}, {"ROLLBACK_TO": TIP}):
            with patch.dict(p.ENV, {**self.rollback, **overrides}), self.assertRaises(ValueError):
                u.validate_request()
        for changes in ({"FOLLOW_DX": "disabled"}, {"PROMOTE_STABLE": "paused"}, {"ROLLBACK_TO": EARLY}):
            with patch.dict(p.ENV, {**self.resume, **changes}), self.assertRaises(ValueError):
                u.validate_request()
        with patch.dict(p.ENV, EXPECTED_DX=BAD["base"]), self.assertRaises(ValueError):
            u.validate_request()

    def test_exact_snapshot_revalidated_before_rollback(self):
        with patch.dict(p.ENV, self.rollback), patch.object(s, "select", return_value=(EARLY, GOOD)) as select, \
                patch.object(advisory, "verify") as check, patch.object(i, "fetch") as fetch:
            u.resolve()
        select.assert_called_once_with(EARLY, maintenance=True)
        check.assert_called_once_with(GOOD)
        self.assertEqual(fetch.call_args.args[1], GOOD["base"])
        self.out.assert_called_once_with(proposal=base64.b64encode(i.encode(GOOD).encode()).decode(), previous=TIP)

    def test_stale_unsafe_or_mixed_rollback_never_published(self):
        for target in (BAD, FIXED, dict(GOOD, fedora="44"), dict(GOOD, hold=["nodejs"])):
            with patch.dict(p.ENV, self.rollback), patch.object(s, "select", return_value=(EARLY, target)), \
                    self.assertRaises(ValueError):
                u.resolve()
        for changes in ({"EXPECTED_PACKAGES": RESULT}, {"EXPECTED_DX": FIXED["base"]}):
            with patch.dict(p.ENV, {**self.rollback, **changes}), self.assertRaises(ValueError):
                u.resolve()
        for fail in ("advisory", "files", "head"):
            self.head.side_effect = [TIP, RESULT]
            with patch.dict(p.ENV, self.rollback), patch.object(s, "select", return_value=(EARLY, GOOD)), \
                    patch.object(advisory, "verify", side_effect=ValueError if fail == "advisory" else None), \
                    patch.object(i, "fetch", side_effect=ValueError if fail == "files" else None), \
                    self.assertRaises(ValueError):
                u.resolve()
        self.out.assert_not_called()

    def test_block_same_or_regressed_resume_and_automatic_replay(self):
        with patch.dict(p.ENV, self.resume):
            self.assertEqual(dx.next_base(TIP, GOOD, HELD), FIXED["base"])
            for policy in (dx.Policy(), HELD._replace(floor=30), HELD._replace(rejected=(FIXED["base"],))):
                with self.assertRaises(ValueError):
                    dx.next_base(TIP, GOOD, policy)
            with patch.dict(p.ENV, EXPECTED_DX=BAD["base"]), self.assertRaises(ValueError):
                dx.next_base(TIP, GOOD, HELD)
            with self.assertRaises(ValueError):
                dx.next_base(EARLY, GOOD, HELD)
        self.base.side_effect = None
        self.base.return_value = BAD["base"]
        with self.assertRaises(ValueError):
            dx.next_base(TIP, GOOD, HELD._replace(held=False))

    def test_main_latest_and_historical_selection_honor_rejections(self):
        self.policy.return_value = dx.Policy(False, (GOOD["base"],), 10)
        self.read.return_value = GOOD
        with patch.object(s, "api", return_value={"status": "ahead", "merge_base_commit": {"sha": EARLY}}):
            for source in ("main", "latest", EARLY):
                with self.assertRaises(ValueError):
                    s.select(source)
        self.policy.return_value = HELD
        with patch.dict(p.ENV, GITHUB_EVENT_NAME="schedule"), self.assertRaises(ValueError):
            s.select("latest")
        self.assertEqual(s.select("latest"), (TIP, GOOD))
        with patch.dict(p.ENV, GITHUB_TRIGGERING_ACTOR="other"), self.assertRaises(ValueError):
            s.select("latest")

    def test_writer_rechecks_exact_input_and_persists_policy(self):
        for inputs, old, new, policy, updated in (
                (self.rollback, BAD, GOOD, dx.Policy(), HELD),
                (self.resume, GOOD, FIXED, HELD, HELD._replace(held=False))):
            self.head.side_effect = [TIP, TIP, RESULT]
            self.read.side_effect = [old, new]
            self.policy.side_effect = [policy, updated]
            payload = base64.b64encode(i.encode(new).encode()).decode()
            with tempfile.TemporaryDirectory() as tmp, patch.dict(p.ENV, inputs, PREVIOUS=TIP, PROPOSAL=payload,
                    GITHUB_STEP_SUMMARY=str(Path(tmp) / "report")), \
                    patch.object(s, "select", return_value=(EARLY, GOOD)), \
                    patch.object(u, "api", side_effect=[{"sha": EARLY}, {"sha": RESULT}, {}]) as api:
                u.advance()
            tree, commit, ref = api.call_args_list
            self.assertEqual(tree.args[1]["tree"][0]["content"], i.encode(new))
            self.assertEqual(commit.args[1]["message"], dx.message(updated))
            self.assertEqual(commit.args[1]["parents"], [TIP])
            self.assertEqual(ref.args, ("git/refs/heads/packages", {"sha": RESULT, "force": False}))
            self.assertEqual(ref.kwargs, {"method": "PATCH"})

    def test_writer_rejects_substitution(self):
        changed = {**GOOD, "hold": ["syncthing"]}
        payload = base64.b64encode(i.encode(changed).encode()).decode()
        with patch.dict(p.ENV, self.rollback, PREVIOUS=TIP, PROPOSAL=payload), \
                patch.object(s, "select", return_value=(EARLY, GOOD)), \
                patch.object(u, "api", side_effect=AssertionError), self.assertRaises(ValueError):
            u.advance()


class Evidence(unittest.TestCase):
    def test_promotion_summary_only_after_final_verification(self):
        data = b"test manifest"
        digest = p.digest(data)
        with tempfile.TemporaryDirectory() as tmp, patch.dict(
                p.ENV, GITHUB_EVENT_NAME="workflow_dispatch", GITHUB_ACTOR="tusx",
                GITHUB_TRIGGERING_ACTOR="tusx", GITHUB_RUN_ID="321", GITHUB_SHA=TIP,
                PROMOTE_STABLE="enabled", ALLOW_RELEASE="true", CAPACITY_ONLY="false",
                BASE_SHA=GOOD["base"], CANDIDATE=digest, PROOF=digest, ROLLBACK=BAD["base"],
                OLD=BAD["base"], LOCK_SHA=p.digest(b"lock"), SNAPSHOT_SHA=EARLY, clear=True), \
                patch.object(p, "registry", return_value=data), patch.object(p, "validate"), \
                patch.object(p, "freshness"), patch.object(p, "sign"), patch.object(p, "verify") as check:
            p.promote()  # Summary optional outside Actions.
            report = Path(tmp) / "summary"
            p.ENV["GITHUB_STEP_SUMMARY"] = str(report)
            check.side_effect = ValueError
            with self.assertRaises(ValueError):
                p.promote()
            self.assertFalse(report.exists())
            check.side_effect = None
            p.promote()
            for item in ("stable", "321", digest, EARLY, GOOD["base"], "Version a tested image"):
                self.assertIn(item, report.read_text())

    def test_signed_state_format(self):
        for policy in (HELD, HELD._replace(held=False), dx.Policy()):
            commit = {"commit": {"message": dx.message(policy)}}
            with patch.object(s, "verified_commit", return_value=commit):
                self.assertEqual(dx.state(TIP), policy)
        for text in ("unknown", dx.message(HELD) + " ", dx.message(HELD._replace(rejected=())),
                     dx.message(HELD._replace(rejected=("stable",)))):
            with patch.object(s, "verified_commit", return_value={"commit": {"message": text}}), \
                    self.assertRaises(ValueError):
                dx.state(TIP)

    def test_signed_platform_and_date(self):
        labels = {"org.opencontainers.image.version": "45.20250101", "containers.bootc": "1",
                  "ostree.bootable": "true", "org.opencontainers.image.vendor": "Universal Blue",
                  "org.opencontainers.image.title": "Bazzite"}
        valid = {"architecture": "amd64", "os": "linux", "created": "2025-01-01T00:00:00Z",
                 "config": {"Labels": labels}}
        for case in ("ok", "signature", "wrong-arch", "future", "config", "major", "malformed"):
            config = copy.deepcopy(valid)
            if case == "wrong-arch":
                config["architecture"] = "arm64"
            if case == "future":
                config["created"] = "2099-01-01T00:00:00Z"
            if case in ("major", "malformed"):
                config["config"]["Labels"]["org.opencontainers.image.version"] = (
                    "46.20250101" if case == "major" else "45.not-a-date")
            raw = json.dumps(config).encode()
            manifest = json.dumps({"config": {"digest": p.digest(raw)}}).encode()
            sha = p.digest(manifest)
            with patch.object(p, "upstream", return_value=sha,
                              side_effect=ValueError if case == "signature" else None), \
                    patch.object(p, "registry", return_value=manifest), \
                    patch.object(dx.subprocess, "check_output", return_value=b"{}" if case == "config" else raw):
                if case == "ok":
                    self.assertEqual(dx.metadata(sha, "45")[0], 2025010100000)
                else:
                    with self.assertRaises(ValueError):
                        dx.metadata(sha, "45")
