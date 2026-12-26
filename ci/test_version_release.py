# SPDX-License-Identifier: GPL-3.0-only
"""Exercise release gates without creating real GitHub tags or moving GHCR channels."""
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import version_release as v

p = v.p
SHA = "a" * 64
IMAGE = b"tested image"
DIGEST = p.digest(IMAGE)
BASE = p.digest(b"base")
NEW = p.digest(b"new")
PREV = {"digest": p.digest(b"old"), "revision": SHA, "base": BASE, "channel": "stable", "version": "v1.0.0"}
CLAIMS = {"base": BASE, "revision": SHA, "channel": "stable", "snapshot": "main", "lock": NEW}


class Versions(unittest.TestCase):
    def test_new_series_and_resets(self):
        self.assertEqual(v.next_version([], "auto", BASE), "v1.0.0")
        self.assertEqual(v.next_version([], "tusx", BASE), "v1.0.0")
        releases = [PREV, dict(PREV, version="v1.9.12", channel="security", base=NEW)]
        for kind, base, tag in (
            ("auto", BASE, "v1.9.13"), ("security", NEW, "v1.9.13"),
            ("rollback", NEW, "v1.9.13"), ("patch", BASE, "v1.9.13"),
            ("upstream", NEW, "v1.10.0"), ("auto", NEW, "v1.10.0"),
            ("tusx", BASE, "v2.0.0"), ("tusx", NEW, "v2.0.0"),
        ):
            self.assertEqual(v.next_version(releases, kind, base), tag)
        for kind in ("patch", "security", "upstream", "rollback", "other"):
            with self.assertRaises(ValueError):
                v.next_version([], kind, BASE)
        with self.assertRaises(ValueError):
            v.next_version(releases, "upstream", BASE)
        with self.assertRaises(ValueError):
            v.next_version(releases, "patch", NEW)

    def test_upstream_and_rollback_direction(self):
        with patch.object(v.snapshots, "select", return_value=("main", {"fedora": "45"})), \
                patch.object(p, "verify"):
            for kind, direction in (("rollback", -1), ("upstream", 1), ("auto", 1)):
                for delta in (-1, 0, 1):
                    with patch.object(v.dx, "metadata", side_effect=[(4, 3), (4 + delta, 3 + delta)]):
                        record = dict(PREV, snapshot="main", base=NEW, kind=kind)
                        if delta == direction:
                            v.verify_direction([PREV], record)
                        else:
                            with self.assertRaises(ValueError):
                                v.verify_direction([PREV], record)

    def test_tag_and_release_consistency(self):
        tags = [{"name": "v1.0.0", "commit": {"sha": SHA}}]
        row = dict(tag_name="v1.0.0", author={"login": v.snapshots.BOT}, draft=False, prerelease=False,
                   body=f"Notes\r\n<!-- tusx-release {v.canonical(PREV)} -->\r\n")
        with patch.object(v, "pages", side_effect=[tags, [row]]):
            self.assertEqual(v.history(), [PREV])
        for refs, records in (([], [row]), (tags, []), (tags, [dict(row, body="")]),
                              (tags, [dict(row, author={"login": "other"})]), (tags, [row, row]),
                              (tags, [dict(row, body=row["body"] * 2)])):
            with patch.object(v, "pages", side_effect=[refs, records]), self.assertRaises(ValueError):
                v.history()


class Gate(unittest.TestCase):
    def setUp(self):
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.dict(p.ENV, dict(
            GITHUB_SHA=SHA, GITHUB_EVENT_NAME="workflow_dispatch", GITHUB_ACTOR="tusx",
            GITHUB_TRIGGERING_ACTOR="tusx", GITHUB_WORKFLOW_REF=v.WORKFLOW, GITHUB_REF_PROTECTED="true",
            GITHUB_REPOSITORY=p.REPO, GITHUB_REF=p.MAIN, RUNNER_ENVIRONMENT="github-hosted",
            GITHUB_ACTIONS="true", VISIBILITY="public", RUNNER_ARCH="X64", ZERO_SPEND_CONFIRMED="true",
            RELEASE_KIND="auto", BUILD_RUN="12", IMAGE_DIGEST=DIGEST, PUBLISH_VERSION="",
            PROMOTE_STABLE="enabled", GITHUB_STEP_SUMMARY=str(self.folder / "summary")), clear=True))
        self.enterContext(patch("sys.stdout", io.StringIO()))
        self.enterContext(patch.object(p, "main_head"))
        self.jobs = [dict(name=n, run_attempt=1, conclusion="success", head_sha=SHA, run_id=12)
                     for n in sorted(v.JOBS)]
        self.run = dict(run_attempt=1, head_branch="main", head_sha=SHA, id=12, path=".github/workflows/image.yml",
                        status="completed", conclusion="success", event="workflow_dispatch",
                        repository={"full_name": p.REPO}, head_repository={"full_name": p.REPO})
        self.api = self.enterContext(patch.object(v.snapshots, "api", side_effect=self.answer))
        self.writes = []

    def answer(self, path, body=None):
        if path == "actions/runs/12":
            return self.run
        if path == "actions/runs/12/attempts/1/jobs?per_page=100":
            return dict(jobs=self.jobs, total_count=len(self.jobs))
        if body is not None:
            self.writes.append((path, body))
            if path == "git/refs":
                return {"ref": body["ref"], "object": {"sha": SHA}}
            if path == "releases":
                return body
        if path == "releases/latest":
            return {**self.writes[-1][1], "author": {"login": v.snapshots.BOT}, "published_at": "confirmed"}
        if path in ("git/ref/tags/v1.0.0", "git/ref/tags/v1.0.1"):
            return {"object": {"sha": SHA}}
        raise AssertionError(path)

    def test_authority_and_no_interpolation(self):
        v.authorize("verify")
        with self.assertRaises(ValueError):
            v.authorize("publish")
        for k, value in (("GITHUB_ACTOR", "other"), ("GITHUB_TRIGGERING_ACTOR", "other"),
                         ("GITHUB_REF_PROTECTED", "false"), ("GITHUB_REF", "refs/heads/other"),
                         ("GITHUB_EVENT_NAME", "push"), ("PROMOTE_STABLE", "paused"),
                         ("BUILD_RUN", "../other"), ("RELEASE_KIND", "security"),
                         ("PUBLISH_VERSION", "v01.0.0"), ("IMAGE_DIGEST", "latest")):
            with patch.dict(p.ENV, {k: value}), self.assertRaises(ValueError):
                v.authorize("verify")

    def test_requires_every_job_in_same_attempt(self):
        self.assertEqual(v.successful_run("12"), (SHA, 1))
        for job in self.jobs:
            for bad in ({"conclusion": "failure"}, {"conclusion": "skipped"}, {"run_attempt": 2},
                        {"head_sha": "b" * 64}, {"run_id": 13}):
                with patch.dict(job, bad), self.assertRaises(ValueError):
                    v.successful_run("12")
        for bad in ({"head_branch": "pr"}, {"path": "other"}, {"conclusion": "failure"},
                    {"head_repository": {"full_name": "other/project"}}):
            with patch.dict(self.run, bad), self.assertRaises(ValueError):
                v.successful_run("12")
        self.jobs.pop()
        with self.assertRaises(ValueError):
            v.successful_run("12")

    def test_identity_rejects_wrong_config_channel_and_missing_lock(self):
        labels = {"org.opencontainers.image.revision": SHA, "org.opencontainers.image.base.digest": BASE,
                  "io.tusx.inputs.lock": NEW, "io.tusx.inputs.snapshot": "main", "io.tusx.inputs.channel": "stable"}
        for change in ("", "channel", "config", "legacy", "revision"):
            current = dict(labels)
            if change == "channel":
                current["io.tusx.inputs.channel"] = "security"
            if change == "legacy":
                current.pop("io.tusx.inputs.lock")
            if change == "revision":
                current["org.opencontainers.image.revision"] = "b" * 64
            data = json.dumps({"config": {"Labels": current}}).encode()
            raw = json.dumps({"config": {"digest": NEW if change == "config" else p.digest(data)}}).encode()
            with patch.object(p, "registry", return_value=raw), patch.object(v.subprocess, "check_output", return_value=data):
                if not change:
                    self.assertEqual(v.identity(p.digest(raw), SHA, "stable"), CLAIMS)
                else:
                    with self.assertRaises((KeyError, ValueError)):
                        v.identity(p.digest(raw), SHA, "stable")

    def test_signature_and_provenance_failures_have_no_writes(self):
        with patch.object(p, "registry", return_value=IMAGE), patch.object(v, "history", return_value=[]), \
                patch.object(v, "identity", return_value=CLAIMS), patch.object(p, "output") as output:
            for gate in ("verify_provenance", "verify"):
                with patch.object(p, "verify_provenance"), patch.object(p, gate, side_effect=ValueError), \
                        self.assertRaises(ValueError):
                    v.execute("verify")
                output.assert_not_called()
            self.assertFalse(self.writes)

    def test_binding(self):
        lock = v.snapshots.parse(v.snapshots.LOCK.read_text())
        claims = dict(CLAIMS, base=lock["base"], lock=p.digest(v.encode(lock).encode()))
        with patch.object(p, "verify") as verify, patch.object(p, "verify_provenance") as attest, \
                patch.object(p, "upstream") as upstream, patch.object(v.dx, "allow_build") as allow, \
                patch("advisory.verify") as advisory:
            v.verify_image(DIGEST, claims)
            attest.assert_called_once_with(DIGEST, SHA)
            self.assertEqual([call.args[2] for call in verify.call_args_list], ["test.pub", "release.pub"])
            allow.assert_called_once_with(lock)
            upstream.assert_called_once_with(lock["base"])
            advisory.assert_called_once_with(lock)
            with self.assertRaises(ValueError):
                v.verify_image(DIGEST, dict(claims, lock=NEW))
            allow.side_effect = ValueError
            with self.assertRaises(ValueError):
                v.verify_image(DIGEST, claims)

    def test_mismatched_published_image_or_candidate(self):
        for answers in ((b"wrong", IMAGE), (IMAGE, b"wrong"), (None, IMAGE)):
            with patch.object(p, "registry", side_effect=answers), self.assertRaises(ValueError):
                v.evidence()
        for env in ({"PUBLISH_VERSION": "v1.0.1"}, {}):
            history = [] if env else [dict(PREV, digest=DIGEST)]
            with patch.dict(p.ENV, env), patch.object(p, "registry", return_value=IMAGE), \
                    patch.object(v, "identity", return_value=CLAIMS), patch.object(v, "history", return_value=history), \
                    self.assertRaises(ValueError):
                v.evidence()
        self.assertFalse(self.writes)

    def test_preview_and_publish_never_write_a_channel(self):
        lock = v.snapshots.parse(v.snapshots.LOCK.read_text())
        claims = dict(CLAIMS, base=lock["base"], lock=p.digest(v.encode(lock).encode()))
        with patch.object(v.release_notes, "dx_version", return_value="DX version"), \
                patch.object(p, "registry", return_value=IMAGE) as registry, patch.object(v, "history", return_value=[]), \
                patch.object(v, "identity", return_value=claims), patch.object(v, "verify_image", return_value=lock), \
                patch.object(v.snapshots, "select", return_value=("main", lock)), patch.object(v.dx, "allow_build"), \
                patch.object(p, "output") as output:
            v.execute("verify")
            self.assertIn("v1.0.0", (self.folder / "summary").read_text())
            self.assertFalse(self.writes)
            p.ENV.update(PUBLISH_VERSION="v1.0.0", VERIFIED_PROOF=BASE)
            with self.assertRaises(ValueError):
                v.execute("publish")
            self.assertFalse(self.writes)
            p.ENV.update(VERIFIED_PROOF=output.call_args.kwargs["proof"])
            with patch.object(v.release_notes, "render", return_value="different notes"), self.assertRaises(ValueError):
                v.execute("publish")
            self.assertFalse(self.writes)
            v.execute("publish")
            body = self.writes[1][1]["body"]
            self.assertIn(body.split("<!-- tusx-release")[0].strip(), (self.folder / "summary").read_text())
            self.assertIn("syncthing", body)
            self.assertEqual([k for k, _ in self.writes], ["git/refs", "releases"])
            self.assertEqual(self.writes[0][1], {"ref": "refs/tags/v1.0.0", "sha": SHA})
            self.assertIn(DIGEST, self.writes[1][1]["body"])
            self.assertTrue(all(len(c.args) == 2 for c in registry.call_args_list))

    def enable_auto(self, event="schedule"):
        p.ENV.update(GITHUB_EVENT_NAME="workflow_run", GITHUB_RUN_ATTEMPT="1",
                     AUTO_FOLLOW="enabled", IMAGE_CI="enabled", BUILD_EVENT=event,
                     BUILD_ATTEMPT="1", IMAGE_DIGEST="")
        self.run.update(event=event)

    def test_auto_requires_eligible_owner_controls_and_matching_source(self):
        self.enable_auto()
        for k, value in (("AUTO_FOLLOW", "disabled"), ("AUTO_FOLLOW", "ENABLED"), ("AUTO_FOLLOW", ""),
                         ("IMAGE_CI", ""), ("PROMOTE_STABLE", "paused"), ("GITHUB_REF_PROTECTED", "false"),
                         ("BUILD_EVENT", "workflow_dispatch"), ("BUILD_EVENT", "pull_request"),
                         ("IMAGE_DIGEST", DIGEST), ("PUBLISH_VERSION", "v1.0.0"),
                         ("RELEASE_KIND", "rollback"), ("RELEASE_KIND", "security")):
            with patch.dict(p.ENV, {k: value}), self.assertRaises(ValueError):
                v.authorize("publish")
        with patch.dict(p.ENV, GITHUB_RUN_ATTEMPT="2", GITHUB_TRIGGERING_ACTOR="other"), self.assertRaises(ValueError):
            v.authorize("publish")
        for fields in (dict(event="push"), dict(event="workflow_dispatch"), dict(head_sha="b"*64),
                       dict(run_attempt=2), dict(head_repository={"full_name": "fork/project"})):
            with patch.dict(self.run, fields), self.assertRaises(ValueError):
                v.execute("eligible")
        with patch.dict(p.ENV, BUILD_ATTEMPT="2"), patch.dict(
                self.run, run_attempt=2, triggering_actor={"login": "other"}), self.assertRaises(ValueError):
            v.execute("eligible")
        self.assertFalse(self.writes)

    def test_unchanged_runs_skip_and_partial_success_is_ineligible(self):
        self.enable_auto()
        for job in self.jobs:
            if job["name"] != "plan":
                job["conclusion"] = "skipped"
        with patch.object(p, "output") as output, patch.object(p, "registry", side_effect=AssertionError):
            v.execute("eligible")
            output.assert_not_called()
            with self.assertRaises(ValueError):
                v.execute("verify")
            next(j for j in self.jobs if j["name"] == "build")["conclusion"] = "success"
            with self.assertRaises(ValueError):
                v.execute("eligible")
        self.assertFalse(self.writes)

    def test_auto_rejects_missing_or_wrong_run_labels(self):
        self.enable_auto()
        labels = {"org.opencontainers.image.revision": SHA, "org.opencontainers.image.base.digest": BASE,
                  "io.tusx.inputs.lock": NEW, "io.tusx.inputs.snapshot": "main", "io.tusx.inputs.channel": "stable"}
        for value in (None, "12-2", "13-1", "12-1"):
            if value:
                labels["io.tusx.inputs.run"] = value
            config = json.dumps({"config": {"Labels": labels}}).encode()
            raw = json.dumps({"config": {"digest": p.digest(config)}}).encode()
            with patch.object(p, "registry", return_value=raw), patch.object(v.subprocess, "check_output", return_value=config):
                if value == "12-1":
                    self.assertEqual(v.identity(p.digest(raw), SHA, "stable", attempt=1), CLAIMS)
                else:
                    with self.assertRaises(ValueError):
                        v.identity(p.digest(raw), SHA, "stable", attempt=1)

    def test_auto_success_proof_latest_and_duplicate_retry(self):
        self.enable_auto("push")
        lock = v.snapshots.parse(v.snapshots.LOCK.read_text())
        claims = dict(CLAIMS, base=lock["base"], lock=p.digest(v.encode(lock).encode()))
        with patch.object(v.release_notes, "dx_version", return_value="DX version"), \
                patch.object(p, "registry", return_value=IMAGE) as registry, patch.object(v, "history", return_value=[]) as history, \
                patch.object(v, "identity", return_value=claims), patch.object(v, "verify_image", return_value=lock) as verify, \
                patch.object(v.snapshots, "select", return_value=("main", lock)), patch.object(p, "output") as output:
            v.execute("eligible")
            output.assert_called_once_with(ready="true")
            v.execute("verify")
            verify.assert_called_once_with(DIGEST, claims)
            p.ENV.update(VERIFIED_PROOF=output.call_args.kwargs["proof"])
            self.assertFalse(self.writes)
            with patch.object(p, "registry", side_effect=[IMAGE, IMAGE, b"changed"]), self.assertRaises(ValueError):
                v.execute("publish")
            self.assertFalse(self.writes)
            v.execute("publish")
            self.assertEqual([k for k, _ in self.writes], ["git/refs", "releases"])
            release = self.writes[1][1]
            self.assertEqual(release["make_latest"], "true")
            self.assertFalse(release["draft"] or release["prerelease"])
            self.assertIn("syncthing", release["body"])
            self.assertTrue(any(c.args == ("releases/latest",) for c in self.api.call_args_list))
            record = json.loads(release["body"].split("<!-- tusx-release ")[1].split(" -->")[0])
            history.return_value = [record]
            output.reset_mock()
            for mode in ("verify", "publish"):
                v.execute(mode)
            output.assert_not_called()
            self.assertEqual(len(self.writes), 2)
            self.assertTrue(all(len(c.args) == 2 for c in registry.call_args_list))

    def test_latest_readback_detects_inconsistent_records(self):
        row = dict(tag_name="v1.0.0", published_at="confirmed", author={"login": v.snapshots.BOT},
                   draft=False, prerelease=False, body=f"<!-- tusx-release {v.canonical(PREV)} -->")
        for changes in (dict(tag_name="v1.0.1"), dict(published_at=None), dict(draft=True), dict(prerelease=True),
                        dict(author={"login": "other"}), dict(body=""), dict(body=row["body"] + "\n" + row["body"])):
            with patch.object(v.snapshots, "api", return_value={**row, **changes}), self.assertRaises(ValueError):
                v.check_latest(PREV)
        with patch.object(v.snapshots, "api", side_effect=[row, {"object": {"sha": "b"*64}}]), self.assertRaises(ValueError):
            v.check_latest(PREV)

    def test_security_leaves_verified_stable_latest(self):
        p.ENV.update(RELEASE_KIND="security", SECURITY_CHANNEL="enabled", PUBLISH_VERSION="v1.0.1")
        record = dict(CLAIMS, channel="security", digest=DIGEST, version="v1.0.1")
        with patch.object(v, "evidence", return_value=(record, [PREV])), patch.object(p, "registry", return_value=IMAGE), \
                patch.object(v, "verify_image"), patch.object(v, "verify_direction"), patch.object(v.snapshots, "select", return_value=("main", {})), \
                patch.object(v.release_notes, "render", return_value="notes"), patch.object(p, "output") as output, \
                patch.object(v, "check_latest") as latest:
            v.execute("verify")
            p.ENV.update(VERIFIED_PROOF=output.call_args.kwargs["proof"])
            latest.side_effect = ValueError
            with self.assertRaises(ValueError):
                v.execute("publish")
            self.assertFalse(self.writes)
            latest.reset_mock()
            latest.side_effect = None
            v.execute("publish")
            self.assertEqual([c.args for c in latest.call_args_list], [(PREV,), (PREV,)])
            self.assertEqual(self.writes[1][1]["make_latest"], "false")

    def test_workflow_least_privilege(self):
        workflow = Path(".github/workflows/version-release.yml").read_text()
        self.assertNotIn("packages: write", workflow)
        self.assertNotIn("SIGNING_SECRET", workflow)
        self.assertNotIn("id-token: write", workflow)
        self.assertNotIn("contents: write", workflow.split("\n  publish:")[0])
        self.assertIn("needs: verify", workflow)
        self.assertIn("group: image-release", workflow)
        self.assertIn("workflow_run:", workflow)
        self.assertIn("types: [completed]", workflow)
        self.assertIn("branches: [main]", workflow)
        self.assertIn("github.event.workflow_run.head_repository.full_name == github.repository", workflow)
        self.assertIn("needs.verify.outputs.proof != ''", workflow)
        for forbidden in ("download-artifact", "actions/cache", "ref: ${{ github.event", "pull_request_target"):
            self.assertNotIn(forbidden, workflow)
        image = Path(".github/workflows/image.yml").read_text()
        self.assertIn("io.tusx.inputs.run=$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT", image)
