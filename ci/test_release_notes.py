# SPDX-License-Identifier: GPL-3.0-only
"""Exercise release summaries offline. API fixtures contain public lock data only."""
import base64
import copy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import release_notes as notes
import pipeline as p

REV = "1" * 64
SNAP = "2" * 64
LOCK = notes.parse(notes.LOCK.read_text())


def record(lock, **values):
    data = dict(version="v1.0.0", snapshot="main", revision=REV, run="123", attempt=1, channel="stable",
                base=lock["base"], digest=p.digest(b"fixture"), kind="auto", lock=p.digest(notes.encode(lock).encode()))
    return {**data, **values}


class ReleaseNotes(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(p.ENV, GITHUB_SHA=REV, clear=True))
        self.api = self.enterContext(patch.object(notes.snapshots, "api"))
        self.raw = notes.encode(LOCK).encode()
        self.api.return_value = dict(size=len(self.raw), type="file", encoding="base64",
                                     content=base64.b64encode(self.raw).decode())
        self.signature = self.enterContext(patch.object(p, "verify"))
        self.provenance = self.enterContext(patch.object(p, "verify_provenance"))
        self.config = self.enterContext(patch.object(notes.dx, "config_by_digest"))
        self.config.return_value = {"config": {"Labels": {"org.opencontainers.image.version": LOCK["fedora"] + ".20250101"}}}

    def test_initial_notes_and_manual_template(self):
        report = notes.render(record(LOCK), [], LOCK, verify=True)
        self.api.assert_not_called()
        self.assertNotIn("compare/", report)
        for item in ("First verified stable", "v1.0.0", "Included", "syncthing", LOCK["mergerfs"]["version"],
                     LOCK["base"], "20250101", "/runs/123/attempts/1", "#recover-a-machine", "sha256:"):
            self.assertIn(item, report)
        with tempfile.TemporaryDirectory() as tmp, patch.object(notes, "TEMPLATE", Path(tmp) / "template"):
            template = Path(".github/release-template.md").read_text()
            notes.TEMPLATE.write_text("Reviewed change\n" + template)
            self.assertTrue(notes.render(record(LOCK), [], LOCK, verify=True).startswith("Reviewed change"))
            for text in (template.replace("{{source}}", ""), template + "{{base}}", template + "{{unknown}}",
                         template + "<!-- tusx-release {} -->", template + "{{run.id}}"):
                notes.TEMPLATE.write_text(text)
                with self.assertRaises(ValueError):
                    notes.render(record(LOCK), [], LOCK, verify=True)

    def test_prior_main_lock_is_read_at_its_original_revision(self):
        old = record(LOCK)
        current = copy.deepcopy(LOCK)
        current["base"] = p.digest(b"new DX")
        current["mergerfs"]["version"] = "9.9.9"
        new = record(current, revision=SNAP, version="v1.1.0")
        text = notes.render(new, [old], current, verify=True)
        self.api.assert_called_once_with(f"contents/{notes.LOCK}?ref={REV}")
        self.signature.assert_called_once()
        self.assertEqual(self.signature.call_args.args[3]["lock"], old["lock"])
        self.provenance.assert_called_once_with(old["digest"], REV)
        for value in (f"compare/{REV}...{SNAP}", "Upstream update", old["base"], new["base"],
                      LOCK["mergerfs"]["version"], "9.9.9", "Version changed"):
            self.assertIn(value, text)
        self.assertEqual(notes.render(new, [old], current, verify=False), text)

    def test_same_source_cross_channel_diff_handles_policy_and_versions(self):
        previous = record(LOCK, snapshot=SNAP)
        current = copy.deepcopy(LOCK)
        rpm = next(key for key in current["rpms"] if key.startswith("syncthing-"))
        del current["rpms"][rpm]
        current["quarantine"] = ["syncthing"]
        current["hold"] = ["nodejs"]
        key = next(iter(current["rpms"]))
        current["rpms"][key] = "e" * 64
        new = record(current, channel="security", version="v1.0.1", kind="security")
        text = notes.render(new, [previous], current, verify=True)
        self.api.assert_called_once_with(f"contents/{notes.LOCK}?ref={SNAP}")
        for value in ("Security update", "on `stable`", "on `security`", "Source revision unchanged", "Removed",
                      "quarantine", "Checksum changed", "hold", rpm.removeprefix("syncthing-")):
            self.assertIn(value, text)
        self.assertNotIn("/compare/", text)
        self.assertIn("Added", notes.package_changes(current, LOCK))
        self.assertIn("No custom package changes", notes.package_changes(LOCK, LOCK))

    def test_epoch_and_architecture_are_preserved(self):
        current = copy.deepcopy(LOCK)
        rpm = next(key for key in current["rpms"] if key.startswith("syncthing-"))
        current["rpms"]["syncthing-7:1.2.3-1.fc45.x86_64"] = current["rpms"].pop(rpm)
        text = notes.package_changes(LOCK, current)
        self.assertIn("7:1.2.3-1.fc45.x86_64", text)
        self.assertIn(rpm.removeprefix("syncthing-"), text)

    def test_no_fallback_to_mutable_metadata(self):
        new = record(LOCK)
        for gate in (self.provenance, self.signature):
            gate.side_effect = ValueError
            with self.assertRaises(ValueError):
                notes.render(new, [new], LOCK, verify=True)
            gate.side_effect = None
        for changes in (dict(lock=p.digest(b"wrong")), dict(snapshot="../main"), dict(base=p.digest(b"wrong"))):
            with self.assertRaises(ValueError):
                notes.render(new, [dict(new, **changes)], LOCK, verify=True)
        with self.assertRaises(ValueError):
            notes.render(dict(new, lock=p.digest(b"other")), [], LOCK, verify=True)
        self.config.return_value["config"]["Labels"]["org.opencontainers.image.version"] = "bad"
        with self.assertRaises(ValueError):
            notes.render(new, [], LOCK, verify=True)
