# SPDX-License-Identifier: GPL-3.0-only
"""Exercise advance against an in-memory Git Data API for both object formats."""
import base64
import copy
import hashlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import dx
import pipeline as p
import propose as u
import snapshots as s
from build_files import inputs as i

GOOD = i.parse(i.LOCK.read_text())
NAME = next(iter(GOOD["rpms"]))
NEW = {**GOOD, "rpms": {**GOOD["rpms"], NAME: "f" * 64 if GOOD["rpms"][NAME] != "f" * 64 else "0" * 64}}
POLICY = dx.Policy()


class GitAPI:
    """Minimal consistent GitHub Git Data API with optional single-fault sabotage."""

    def __init__(self, algorithm):
        self.algorithm = algorithm
        self.size = hashlib.new(algorithm).digest_size
        self.blobs, self.trees, self.commits = {}, {}, {}
        self.ref = None
        self.ref_writes = []
        self.bad = None

    def hash(self, kind, data):
        return hashlib.new(self.algorithm, f"{kind} {len(data)}\0".encode() + data).hexdigest()

    def tree(self, raw):
        blob = self.hash("blob", raw)
        self.blobs[blob] = raw
        directory_data = b"100644 " + i.LOCK.name.encode() + b"\0" + bytes.fromhex(blob)
        directory = self.hash("tree", directory_data)
        root = self.hash("tree", b"40000 build_files\0" + bytes.fromhex(directory))
        entries = [
        {"path": "build_files", "mode": "040000", "type": "tree", "sha": directory},
        {"path": str(i.LOCK), "mode": "100644", "type": "blob", "size": len(raw), "sha": blob}]
        self.trees[root] = {"sha": root, "tree": entries, "truncated": False}
        return root, entries

    def commit(self, tree, parents, message):
        body = (f"tree {tree}\n" + "".join(f"parent {x}\n" for x in parents) +
                f"author GitHub <bot@example.invalid>\ncommitter GitHub <bot@example.invalid>\n\n{message}\n")
        sha = self.hash("commit", body.encode())
        self.commits[sha] = {
            "sha": sha,
            "author": {"login": s.BOT, "id": 41898282},
            "committer": {"login": "web-flow", "id": 19864447},
            "parents": [] if self.bad == "parent" else [{"sha": x} for x in parents],
            "commit": {"verification": {"verified": self.bad != "signature"},
                       "tree": {"sha": tree}, "message": message}}
        return sha

    def seed(self, lock):
        raw = i.encode(lock).encode()
        tree, _ = self.tree(raw)
        self.ref = self.commit(tree, [], dx.message(POLICY))
        return self.ref

    def api(self, path, body=None, *, method="POST"):
        if path.startswith("commits/"):
            return copy.deepcopy(self.commits[path.split("/", 1)[1]])
        if path.startswith("git/trees/") and path.endswith("?recursive=1"):
            data = copy.deepcopy(self.trees[path[len("git/trees/"):-len("?recursive=1")]])
            if self.bad == "tree":
                data["tree"].append({"path": "build_files/extra", "mode": "100644",
                                     "type": "blob", "size": 1, "sha": "0" * self.size})
            return data
        if path.startswith("git/blobs/"):
            raw = self.blobs[path.split("/", 2)[2]]
            if self.bad == "hash":
                raw += b"!"
            return {"encoding": "base64", "size": len(raw) - (1 if self.bad == "hash" else 0),
                    "content": base64.b64encode(raw).decode()}
        if path == "git/matching-refs/heads/" + s.BRANCH:
            return [] if self.ref is None else [{
                "ref": "refs/heads/" + s.BRANCH, "object": {"type": "commit", "sha": self.ref}}]
        if path == "git/trees" and body is not None:
            entry, = body["tree"]
            assert (entry["path"], entry["mode"], entry["type"]) == (str(i.LOCK), "100644", "blob")
            assert "base_tree" not in body
            tree, _ = self.tree(entry["content"].encode())
            return {"sha": tree}
        if path == "git/commits" and body is not None:
            return {"sha": self.commit(body["tree"], body["parents"], body["message"])}
        if path == "git/refs/heads/" + s.BRANCH and method == "PATCH" and body is not None:
            assert body["force"] is False and self.ref is not None
            self.ref_writes.append((method, body))
            self.ref = body["sha"]
            return {}
        if path == "git/refs" and body is not None:
            assert body["ref"] == "refs/heads/" + s.BRANCH and self.ref is None
            self.ref_writes.append((method, body))
            self.ref = body["sha"]
            return {}
        raise AssertionError("unexpected API call: " + path)


class AdvanceIntegration(unittest.TestCase):
    def exercise(self, algorithm, fast_forward, bad=None):
        api = GitAPI(algorithm)
        parent = api.seed(GOOD) if fast_forward else ""
        main_sha = "a" * (api.size * 2)
        payload = base64.b64encode(i.encode(NEW).encode()).decode()
        env = dict(
            GITHUB_SHA=main_sha, GITHUB_EVENT_NAME="workflow_dispatch", GITHUB_ACTOR="tusx",
            GITHUB_TRIGGERING_ACTOR="tusx", GITHUB_WORKFLOW_REF=u.WORKFLOW,
            GITHUB_REPOSITORY=p.REPO, GITHUB_REF=p.MAIN, RUNNER_ENVIRONMENT="github-hosted",
            GITHUB_ACTIONS="true", VISIBILITY="public", RUNNER_ARCH="X64",
            ZERO_SPEND_CONFIRMED="true", PROMOTE_STABLE="enabled",
            PREVIOUS=parent or "initial", PROPOSAL=payload)
        with tempfile.TemporaryDirectory() as tmp:
            env["GITHUB_STEP_SUMMARY"] = str(Path(tmp) / "summary")
            with patch.dict(p.ENV, env, clear=True), \
                    patch.object(p, "main_head"), \
                    patch.object(p, "upstream", return_value=GOOD["base"]), \
                    patch.object(u, "api", side_effect=api.api), \
                    patch.object(s, "api", side_effect=api.api):
                before = api.ref
                api.bad = bad
                if bad:
                    with self.assertRaises(p.RequirementError):
                        u.advance()
                    self.assertEqual(api.ref, before)
                    self.assertEqual(api.ref_writes, [])
                    return
                u.advance()
                created = api.ref
                self.assertNotEqual(created, before)
                self.assertEqual(len(api.ref_writes), 1)
                self.assertEqual(api.ref_writes[0][1]["sha"], created)
                commit = api.commits[created]
                self.assertTrue(commit["commit"]["verification"]["verified"])
                self.assertEqual(commit["author"]["login"], s.BOT)
                self.assertEqual(commit["committer"]["login"], "web-flow")
                self.assertEqual(commit["parents"], [{"sha": parent}] if parent else [])
                self.assertEqual(commit["commit"]["message"], dx.message(POLICY))
                self.assertEqual(dx.state(created), POLICY)
                tree = api.trees[commit["commit"]["tree"]["sha"]]
                blob = next(x for x in tree["tree"] if x["type"] == "blob")
                self.assertEqual(api.blobs[blob["sha"]], i.encode(NEW).encode())

    def test_initial_root_and_fast_forward_for_sha1_and_sha256(self):
        for algorithm in ("sha1", "sha256"):
            for fast_forward in (False, True):
                with self.subTest(algorithm=algorithm, fast_forward=fast_forward):
                    self.exercise(algorithm, fast_forward)

    def test_unverified_or_mismatched_commit_never_advances_ref(self):
        for algorithm in ("sha1", "sha256"):
            for bad in ("signature", "parent", "tree", "hash"):
                with self.subTest(algorithm=algorithm, bad=bad):
                    self.exercise(algorithm, True, bad)


class Reporting(unittest.TestCase):
    def test_static_reason_and_stage_without_raw_errors(self):
        refused = u.report("advance", p.RequirementError("upstream advanced"))
        self.assertIn("advance", refused)
        self.assertIn("upstream advanced", refused)
        self.assertIn("rejected", refused)
        failed = u.report("publish", ValueError("TOKEN=do-not-print"))
        self.assertIn("publish", failed)
        self.assertIn("failed", failed)
        self.assertNotIn("TOKEN", failed)
        self.assertNotIn("do-not-print", failed)

    def test_cli_reports_static_refusal_without_environment(self):
        env = {
            "PATH": os.environ.get("PATH", ""),
            "GITHUB_REPOSITORY": p.REPO, "GITHUB_REF": p.MAIN,
            "RUNNER_ENVIRONMENT": "github-hosted", "VISIBILITY": "public",
            "RUNNER_ARCH": "X64", "GITHUB_ACTIONS": "true",
            "GITHUB_SHA": "a" * 40, "ZERO_SPEND_CONFIRMED": "true",
            "GITHUB_WORKFLOW_REF": "wrong", "GITHUB_EVENT_NAME": "workflow_dispatch",
            "GITHUB_ACTOR": "SECRET_ACTOR", "GITHUB_TRIGGERING_ACTOR": "SECRET_ACTOR"}
        for stage in ("publish",):
            result = subprocess.run([sys.executable, "-B", str(Path(__file__).with_name("propose.py")), stage],
                                    env=env, capture_output=True, text=True, cwd=Path(__file__).parents[1])
            output = result.stdout + result.stderr
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(stage, output)
            self.assertIn("expected main schedule or owner dispatch", output)
            self.assertNotIn("SECRET_ACTOR", output)
