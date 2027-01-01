# SPDX-License-Identifier: GPL-3.0-only
"""Build authority and guarded RPM merge tests. All GitHub calls are intercepted."""
import base64
import copy
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

import pipeline as p
import propose as u
from build_files.inputs import LOCK, encode, parse


class Authority(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(p.ENV, GITHUB_ACTOR="tusx", GITHUB_TRIGGERING_ACTOR="tusx",
                                     GITHUB_RUN_ATTEMPT="1", PROMOTE_STABLE="enabled",
                                     CAPACITY_ONLY="false", GITHUB_EVENT_NAME="workflow_dispatch", clear=True))

    def test_build_default_denies_automatic_runs(self):
        for event in ("schedule", "push"):
            with patch.dict(p.ENV, GITHUB_EVENT_NAME=event):
                with self.assertRaises(ValueError):
                    p.authorize_build()
                for value in ("", "true", "ENABLED", "yes", "disabled", "enabled "):
                    with patch.dict(p.ENV, AUTO_FOLLOW=value), self.assertRaises(ValueError):
                        p.authorize_build(publish=True)
                with patch.dict(p.ENV, AUTO_FOLLOW="enabled"):
                    p.authorize_build(publish=True)
                    with patch.dict(p.ENV, PROMOTE_STABLE="paused"), self.assertRaises(ValueError):
                        p.authorize_build()
                    with patch.dict(p.ENV, GITHUB_RUN_ATTEMPT="2", GITHUB_TRIGGERING_ACTOR="other"), \
                            self.assertRaises(ValueError):
                        p.authorize_build()

    def test_owner_manual_candidate_and_publication(self):
        p.authorize_build()
        with self.assertRaises(ValueError):
            p.authorize_build(publish=True)
        with patch.dict(p.ENV, ALLOW_RELEASE="true"):
            p.authorize_build(publish=True)
        with patch.dict(p.ENV, PROMOTE_STABLE="paused"):
            p.authorize_build()
            with self.assertRaisesRegex(ValueError, "release disabled"):
                p.promote()
        for change in ({"GITHUB_ACTOR": "other"}, {"GITHUB_TRIGGERING_ACTOR": "other"},
                       {"CAPACITY_ONLY": "true"}, {"GITHUB_EVENT_NAME": "pull_request"}):
            with patch.dict(p.ENV, AUTO_FOLLOW="enabled", ALLOW_RELEASE="true", **change), \
                    self.assertRaises(ValueError):
                p.authorize_build()

    def test_no_workflow_bypass(self):
        workflows = Path(__file__).parents[1] / ".github/workflows"
        image = (workflows / "image.yml").read_text()
        for section in (image.split("\n  plan:")[1].split("\n  build:")[0], image.split("\n  promote:")[1]):
            self.assertIn("github.actor == 'tusx' && github.triggering_actor == 'tusx'", section)
            self.assertIn("vars.AUTO_FOLLOW == 'enabled'", section)
        self.assertIn("inputs.allow_release", image.split("\n  promote:")[1])
        proposal = (workflows / "propose-inputs.yml").read_text()
        self.assertNotIn("pull_request_target", proposal)
        self.assertNotIn("pull-requests: write", proposal)
        self.assertNotIn("secrets.", proposal)
        self.assertIn("vars.PROMOTE_STABLE != 'paused'", proposal.split("\n  proposal-branch:")[1])


class Approval(unittest.TestCase):
    def setUp(self):
        self.head, self.sha = "a" * 64, "b" * 64
        self.branch = "updates/inputs-" + "c" * 64
        self.enterContext(patch.dict(p.ENV, GITHUB_SHA=self.head, GITHUB_EVENT_NAME="schedule",
                                     GITHUB_REF_PROTECTED="true", GITHUB_RUN_ATTEMPT="1",
                                     AUTO_FOLLOW="enabled", AUTO_MERGE_LOCKS="enabled",
                                     PROMOTE_STABLE="enabled", clear=True))
        self.current = parse(LOCK.read_text())
        self.update = copy.deepcopy(self.current)
        name = next(iter(self.update["rpms"]))
        del self.update["rpms"][name]
        self.update["rpms"][name.replace(":", ":9.", 1)] = "d" * 64
        parse(encode(self.update))
        self.actual = {"commit": {"verification": {"verified": True}, "tree": {"sha": "tree"}}}
        self.pull = {"base": {"ref": "main", "sha": self.head, "repo": {"full_name": p.REPO}},
                     "head": {"ref": self.branch, "sha": self.sha, "repo": {"full_name": p.REPO}},
                     "user": {"login": "1tera-byte"}, "state": "open", "draft": False,
                     "merged": False, "commits": 1, "changed_files": 1,
                     "mergeable": True, "mergeable_state": "clean"}
        self.approval = {"user": {"login": "tusx"}, "state": "APPROVED", "commit_id": self.sha}
        self.answers = {"pulls/7": self.pull, "pulls/7/files": [{"filename": str(LOCK), "status": "modified"}],
                        "pulls/7/reviews?per_page=100": [self.approval],
                        "branches/main": {"protected": True, "commit": {"sha": self.head}},
                        "commits/result": {"parents": [{"sha": self.head}, {"sha": self.sha}],
                                           "commit": self.actual["commit"]}}
        self.writes = []
        self.enterContext(patch.object(u, "authorize"))
        self.ref = self.enterContext(patch.object(u, "ref_sha", return_value=self.sha))
        self.enterContext(patch.object(u, "api", side_effect=self.api))

    def api(self, path, body=None, *, method="POST"):
        if body is not None:
            self.writes.append((method, path, body))
            return {"merged": True, "sha": "result"}
        if path.startswith("pulls?"):
            return [{"number": 7}]
        return self.answers[path]

    def merge(self):
        return u.merge_reviewed(self.branch, self.sha, self.actual)

    def test_strict_automation_switches(self):
        self.assertTrue(u.merge_enabled(self.current, self.update))
        for key in ("AUTO_FOLLOW", "AUTO_MERGE_LOCKS", "PROMOTE_STABLE", "GITHUB_REF_PROTECTED"):
            for value in ("", "ENABLED", "paused", "false"):
                with patch.dict(p.ENV, {key: value}):
                    self.assertFalse(u.merge_enabled(self.current, self.update))
        for key, value in (("FROM_MAIN", self.head), ("GITHUB_RUN_ATTEMPT", "2"),
                           ("GITHUB_EVENT_NAME", "workflow_dispatch")):
            with patch.dict(p.ENV, {key: value}):
                self.assertFalse(u.merge_enabled(self.current, self.update))
        with patch.dict(p.ENV, GITHUB_EVENT_NAME="workflow_dispatch", MERGE_APPROVED="true"):
            self.assertTrue(u.merge_enabled(self.current, self.update))
        with patch.dict(p.ENV, PROMOTE_STABLE="paused"), self.assertRaises(ValueError):
            u.publish()
        self.assertFalse(self.writes)

    def test_manual_only_inputs(self):
        for key in ("base", "fedora", "mergerfs"):
            self.assertFalse(u.merge_enabled(self.current, {**self.update, key: "changed"}))
        self.assertFalse(u.merge_enabled(self.current, self.current))
        repack = copy.deepcopy(self.current)
        repack["rpms"][next(iter(repack["rpms"]))] = "0" * 64
        self.assertFalse(u.merge_enabled(self.current, repack))
        self.update["rpms"]["extra-0:1-1.noarch"] = "a" * 64
        self.assertFalse(u.merge_enabled(self.current, self.update))

    def test_clean_approved_exact_head(self):
        self.assertTrue(self.merge())
        self.assertEqual(len(self.writes), 1)
        method, endpoint, body = self.writes[0]
        self.assertEqual((method, endpoint, body["sha"], body["merge_method"]),
                         ("PUT", "pulls/7/merge", self.sha, "merge"))

    def test_only_reproduced_tree_reaches_merge(self):
        raw = base64.b64encode(encode(self.update).encode()).decode()
        actor = {"login": "github-actions[bot]", "id": 41898282}
        commit = {**self.actual, "author": actor, "committer": actor, "sha": self.sha,
                  "parents": [{"sha": self.head}]}
        for tree in ("wrong", "tree"):
            with tempfile.TemporaryDirectory() as tmp, \
                    patch.dict(p.ENV, PROPOSAL=raw, GITHUB_STEP_SUMMARY=str(Path(tmp) / "summary")), \
                    patch.object(u, "git", side_effect=[self.head, "base"]), patch.object(p, "main_head"), \
                    patch.object(u, "api", side_effect=[{"sha": tree}, commit]), \
                    patch.object(u, "merge_reviewed", return_value=True) as merge:
                if tree == "wrong":
                    with self.assertRaises(ValueError):
                        u.publish()
                    merge.assert_not_called()
                else:
                    u.publish()
                    merge.assert_called_once()

    def test_review_must_be_current(self):
        for reviews in ([], [self.approval] * 100,
                        [{**self.approval, "commit_id": self.head}],
                        [{**self.approval, "user": {"login": "other"}}],
                        [self.approval, {**self.approval, "state": "DISMISSED"}],
                        [self.approval, {**self.approval, "state": "CHANGES_REQUESTED"}]):
            self.answers["pulls/7/reviews?per_page=100"] = reviews
            self.assertFalse(self.merge())
        self.assertFalse(self.writes)

    def test_reject_changed_and_untrusted_pr(self):
        for field, value in (("draft", True), ("commits", 2), ("changed_files", 2),
                             ("mergeable_state", "blocked"), ("mergeable", None),
                             ("user", {"login": "tusx"}),
                             ("base", {**self.pull["base"], "sha": self.sha}),
                             ("head", {**self.pull["head"], "repo": {"full_name": "fork/repo"}})):
            with patch.dict(self.pull, {field: value}):
                self.assertFalse(self.merge())
        with patch.dict(self.actual["commit"]["verification"], verified=False):
            self.assertFalse(self.merge())
        with patch.dict(self.answers["pulls/7/files"][0], filename=".github/workflows/image.yml"):
            self.assertFalse(self.merge())
        self.ref.return_value = self.head
        self.assertFalse(self.merge())
        self.ref.return_value = self.sha
        for state in ({"protected": False}, {"commit": {"sha": self.sha}}):
            with patch.dict(self.answers["branches/main"], state):
                self.assertFalse(self.merge())
        self.assertFalse(self.writes)

    def test_post_merge_parent_race_reported(self):
        self.answers["commits/result"]["parents"][0]["sha"] = "different"
        with self.assertRaisesRegex(ValueError, "inspect main"):
            self.merge()
        self.assertEqual(len(self.writes), 1)
