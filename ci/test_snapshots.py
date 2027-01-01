# SPDX-License-Identifier: GPL-3.0-only
"""Offline checks for package history, signed image inputs and channel isolation."""
import base64
import copy
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pipeline as p
import propose as u
import snapshots as s
import advisory
from build_files.inputs import LOCK, encode, parse

MAIN = "a" * 64
PREVIOUS = "b" * 64
HEAD = "c" * 64
DATA = parse(LOCK.read_text())
RAW = encode(DATA).encode()
HASH = p.digest(RAW)
BASE = DATA["base"]
DIGEST = "sha256:" + "d" * 64


class Packages(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(p.ENV, GITHUB_SHA=MAIN, GITHUB_EVENT_NAME="workflow_dispatch",
                                     GITHUB_ACTOR="tusx", GITHUB_TRIGGERING_ACTOR="tusx", clear=True))
        self.enterContext(patch("sys.stdout", io.StringIO()))
        git_hash = hashlib.sha256(f"blob {len(RAW)}\0".encode() + RAW).hexdigest()
        self.enterContext(patch.object(u.dx, "state", return_value=u.dx.Policy()))
        self.record = {"sha": HEAD, "parents": [{"sha": PREVIOUS}], "author": {"login": s.BOT, "id": 41898282},
                       "committer": {"login": s.BOT, "id": 41898282},
                       "commit": {"verification": {"verified": True}, "tree": {"sha": MAIN}}}
        self.blob = {"path": str(LOCK), "mode": "100644", "type": "blob", "size": len(RAW), "sha": git_hash}
        self.directory = {"path": "build_files", "mode": "040000", "type": "tree", "sha": "e" * len(MAIN)}
        self.tree = {"truncated": False, "tree": [self.directory, self.blob]}
        self.data = {"encoding": "base64", "size": len(RAW), "content": base64.b64encode(RAW).decode()}
        self.api = self.enterContext(patch.object(s, "api", side_effect={
            "commits/" + HEAD: self.record, f"git/trees/{MAIN}?recursive=1": self.tree,
            "git/blobs/" + git_hash: self.data}.__getitem__))

    def test_verified_lock_only(self):
        self.assertEqual(s.read_commit(HEAD, parent=PREVIOUS), DATA)
        for target, changes in (
            (self.record, {"parents": []}), (self.record["author"], {"login": "other"}),
            (self.record["commit"]["verification"], {"verified": False}),
            (self.tree, {"truncated": True}), (self.tree, {"tree": self.tree["tree"] + [{}]}),
            (self.blob, {"path": ".github/workflows/image.yml"}), (self.blob, {"mode": "120000"}),
            (self.data, {"content": base64.b64encode(RAW.upper()).decode()})):
            with patch.dict(target, changes), self.assertRaises(ValueError):
                s.read_commit(HEAD, parent=PREVIOUS)

    def test_github_signed_actions_commit(self):
        with patch.dict(self.record, committer={"login": "web-flow", "id": 19864447}):
            self.assertEqual(s.read_commit(HEAD, parent=PREVIOUS), DATA)
            for target, changes in (
                    (self.record["author"], {"login": "other"}),
                    (self.record["author"], {"id": 1}),
                    (self.record["committer"], {"login": "other"}),
                    (self.record["committer"], {"id": 1}),
                    (self.record["commit"]["verification"], {"verified": False})):
                with patch.dict(target, changes), self.assertRaises(p.RequirementError):
                    s.read_commit(HEAD, parent=PREVIOUS)

    def test_tree_order_independent_and_strict(self):
        with patch.dict(self.tree, {"tree": self.tree["tree"][::-1]}):
            self.assertEqual(s.read_commit(HEAD, parent=PREVIOUS), DATA)
        for target, changes in (
                (self.tree, {"truncated": True}), (self.tree, {"tree": [self.directory]}),
                (self.tree, {"tree": [self.directory, self.directory]}),
                (self.tree, {"tree": [self.blob, self.blob]}),
                (self.tree, {"tree": [self.directory, self.blob, copy.deepcopy(self.blob)]}),
                (self.directory, {"path": "build_files/other"}), (self.directory, {"mode": "100644"}),
                (self.directory, {"type": "blob"}), (self.directory, {"mode": None}),
                (self.directory, {"sha": "e" * 40}), (self.directory, {"sha": "E" * 64}),
                (self.blob, {"path": "build_files/other"}), (self.blob, {"mode": "100755"}),
                (self.blob, {"type": "tree"}), (self.blob, {"size": 0}), (self.blob, {"size": 32769}),
                (self.blob, {"size": True}), (self.blob, {"sha": "bad"}),
                (self.data, {"encoding": "utf-8"}), (self.data, {"size": len(RAW) + 1}),
                (self.data, {"content": base64.b64encode(RAW.upper()).decode()}),
                (self.data, {"content": "not base64!"})):
            with patch.dict(target, changes), self.assertRaises(ValueError):
                s.read_commit(HEAD, parent=PREVIOUS)

    def test_selection_uses_only_verified_ancestry(self):
        with patch.object(s, "tip", return_value=""):
            self.assertEqual(s.select("main"), ("main", DATA))
        self.api.assert_not_called()
        with patch.object(s, "tip", return_value=HEAD), patch.object(s, "read_commit", return_value=DATA):
            self.assertEqual(s.select("latest")[0], HEAD)
            for value in ("branch", PREVIOUS[:40], "../x", "--help"):
                with self.assertRaises(ValueError):
                    s.select(value)
            self.api.side_effect = None
            self.api.return_value = {"status": "ahead", "merge_base_commit": {"sha": PREVIOUS}}
            self.assertEqual(s.select(PREVIOUS)[0], PREVIOUS)
            self.api.return_value["status"] = "diverged"
            with self.assertRaises(ValueError):
                s.select(PREVIOUS)

    def test_manual_choice_and_latest_drift(self):
        with patch.dict(p.ENV, FOLLOW_PACKAGES="enabled"):
            self.assertEqual(s.chosen(), "main")
            with patch.dict(p.ENV, GITHUB_EVENT_NAME="schedule"):
                self.assertEqual(s.chosen(), "latest")
        with patch.dict(p.ENV, PACKAGE_SNAPSHOT="latest", SNAPSHOT_SHA=HEAD, LOCK_SHA=HASH, BASE_SHA=BASE):
            with patch.object(s, "select", return_value=(HEAD, DATA)):
                self.assertEqual(s.recheck(), DATA)
                with patch.dict(p.ENV, LOCK_SHA=DIGEST), self.assertRaises(ValueError):
                    s.recheck()
            with patch.object(s, "select", return_value=(PREVIOUS, DATA)), self.assertRaises(ValueError):
                s.recheck()

    def test_hold_only_permits_explicit_owner_data_edits(self):
        with patch.dict(p.ENV, PROMOTE_STABLE="paused", REMOVE_PACKAGES="nodejs"):
            u.validate_request()
            for change in ({"GITHUB_TRIGGERING_ACTOR": "other"}, {"REMOVE_PACKAGES": "kernel"},
                           {"GITHUB_EVENT_NAME": "schedule"}, {"FROM_MAIN": HEAD}, {"REMOVE_PACKAGES": ""},
                           {"RESTORE_PACKAGES": "nodejs"}, {"MERGE_APPROVED": "true"}):
                with patch.dict(p.ENV, change), self.assertRaises(ValueError):
                    u.validate_request()

    def test_restore_latest_clears_hold_and_historical_sets_hold(self):
        for source in ("main", "latest", HEAD):
            with patch.dict(p.ENV, RESTORE_SNAPSHOT=source, RESTORE_PACKAGES="nodejs"), \
                    patch.object(s, "tip", return_value=""), patch.object(s, "select", return_value=(source, DATA)), \
                    patch.object(u, "discover", return_value=DATA) as discovery, patch.object(p, "upstream"), \
                    patch.object(advisory, "verify"), patch.object(advisory, "edit", return_value=DATA) as edit, \
                    patch.object(p, "output"):
                u.resolve()
                edit.assert_called_once_with(DATA, DATA, "", "nodejs", hold=source != "latest")
                self.assertEqual(discovery.called, source == "latest")

    def test_unsafe_hold_may_only_become_omitted(self):
        held = {**DATA, "hold": ["syncthing"]}
        without = {key: value for key, value in DATA["rpms"].items() if not key.startswith("syncthing-")}
        removed = {**DATA, "omit": ["syncthing"], "rpms": without}
        u.check_scope(held, removed)
        for previous, update in ((held, DATA), (DATA, held), (DATA, removed), (removed, DATA),
                                 (held, {**DATA, "quarantine": ["syncthing"], "rpms": without})):
            with self.assertRaises(ValueError):
                u.check_scope(previous, update)

    def test_data_only_root_and_fast_forward(self):
        for parent in ("", PREVIOUS):
            with tempfile.TemporaryDirectory() as tmp, patch.dict(
                    p.ENV, PREVIOUS=parent or "initial", PROPOSAL=base64.b64encode(RAW).decode(),
                    GITHUB_STEP_SUMMARY=str(Path(tmp) / "summary")), \
                    patch.object(p, "upstream"), patch.object(p, "main_head"), \
                    patch.object(s, "tip", side_effect=[parent, parent, HEAD]), \
                    patch.object(s, "read_commit", side_effect=([dict(DATA, hold=["nodejs"])] if parent else []) +
                                 [DATA]), patch.object(u, "api", side_effect=[{"sha": MAIN}, {"sha": HEAD}, {}]) as api:
                if parent:
                    with patch.dict(p.ENV, RESTORE_PACKAGES="nodejs", RESTORE_SNAPSHOT="latest"):
                        u.advance()
                else:
                    u.advance()
                tree, commit, ref = api.call_args_list
                self.assertEqual(list(tree.args[1]), ["tree"])
                self.assertEqual([x["path"] for x in tree.args[1]["tree"]], [str(LOCK)])
                self.assertEqual(commit.args[1]["parents"], [parent] if parent else [])
                if parent:
                    self.assertEqual(ref.args, ("git/refs/heads/packages", {"sha": HEAD, "force": False}))
                    self.assertEqual(ref.kwargs, {"method": "PATCH"})
                else:
                    self.assertEqual(ref.args[1]["ref"], "refs/heads/packages")

    def test_reject_stale_head_and_unapproved_mergerfs(self):
        changed = copy.deepcopy(DATA)
        changed["mergerfs"]["version"] = "8.8.8"
        with patch.dict(p.ENV, PREVIOUS="initial", PROPOSAL=base64.b64encode(encode(changed).encode()).decode()), \
                patch.object(u, "api", side_effect=AssertionError):
            for tip in ("", HEAD):
                with patch.object(s, "tip", return_value=tip), self.assertRaises(ValueError):
                    u.advance()


class Channels(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(p.ENV, GITHUB_SHA=MAIN, GITHUB_EVENT_NAME="workflow_dispatch",
                                     GITHUB_ACTOR="tusx", GITHUB_TRIGGERING_ACTOR="tusx",
                                     BASE_SHA=BASE, LOCK_SHA=HASH, SNAPSHOT_SHA=HEAD,
                                     RELEASE_CHANNEL="security", SECURITY_CHANNEL="enabled",
                                     ALLOW_RELEASE="true", PROMOTE_STABLE="enabled", CAPACITY_ONLY="false",
                                     OLD=DIGEST, CHANNEL_OLD="", CANDIDATE=p.digest(b"image"), clear=True))

    def test_security_must_be_explicit(self):
        self.assertEqual(p.claims(), dict(base=BASE, revision=MAIN, snapshot=HEAD, lock=HASH, channel="security"))
        for changes in ({"RELEASE_CHANNEL": "other"}, {"GITHUB_TRIGGERING_ACTOR": "other"},
                        {"SECURITY_CHANNEL": ""}, {"GITHUB_EVENT_NAME": "push"}, {"BOOTSTRAP": "true"}):
            with patch.dict(p.ENV, changes), self.assertRaises(ValueError):
                p.authorize_build()

    def test_security_tag_cannot_write_stable(self):
        for old in ("", DIGEST):
            with patch.dict(p.ENV, CHANNEL_OLD=old), \
                    patch.object(p, "fetch", side_effect=[b'{"token":"fixture"}', b""]) as fetch:
                p.registry(p.IMAGE, "security", b"image", if_match=old or None)
                request = fetch.call_args.args[0]
                self.assertTrue(request.full_url.endswith("/manifests/security"))
                self.assertEqual(request.get_header("If-match" if old else "If-none-match"),
                                 f'"{old}"' if old else "*")
            with patch.object(p, "fetch", return_value=b'{"token":"fixture"}') as fetch, self.assertRaises(ValueError):
                p.registry(p.IMAGE, "stable", b"image")
            self.assertEqual(fetch.call_count, 1)

    def test_bootstrap_uses_prior_only_for_vm(self):
        with patch.object(p, "registry", return_value=None), patch.object(p, "prior", return_value=DIGEST):
            self.assertEqual(p.security_prior(), (DIGEST, ""))
        with patch.object(p, "registry", return_value=b"image"), patch.object(p, "verify") as verify:
            sha = p.digest(b"image")
            self.assertEqual(p.security_prior(), (sha, sha))
            verify.assert_called_once_with(p.IMAGE, sha, "release.pub", {"channel": "security"})

    def test_attestation_binds_exact_lock_and_selection(self):
        for lock in (HASH, DIGEST):
            labels = {"org.opencontainers.image.revision": MAIN, "org.opencontainers.image.base.digest": BASE,
                      "io.tusx.inputs.channel": "security", "io.tusx.inputs.snapshot": HEAD,
                      "io.tusx.inputs.lock": lock}
            config = json.dumps({"config": {"Labels": labels}}).encode()
            manifest = json.dumps({"config": {"digest": p.digest(config)}}).encode()
            with patch.dict(p.ENV, CANDIDATE=p.digest(manifest)), patch.object(p, "verify_provenance"), \
                    patch.object(p, "registry", return_value=manifest), \
                    patch.object(p.subprocess, "check_output", return_value=config):
                if lock == HASH:
                    p.provenance()
                else:
                    with self.assertRaises(ValueError):
                        p.provenance()
