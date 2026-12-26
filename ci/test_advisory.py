# SPDX-License-Identifier: GPL-3.0-only
"""Offline policy, removal, recovery and feed regression tests."""
import copy
import hashlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

import pipeline  # Adds the trusted repository root to the import path.
import advisory as a
from build_files import inputs as i

LOCK = i.parse(i.LOCK.read_text())
SYNC = next(k for k in LOCK["rpms"] if k.startswith("syncthing-"))
FIXED = SYNC.replace("2.2.0", "2.2.1")
NEW = copy.deepcopy(LOCK)
NEW["rpms"].pop(SYNC)
NEW["rpms"][FIXED] = "a" * 64
REPORT = {("syncthing", "x86_64"): (a.versions(NEW)["syncthing", "x86_64"][0], "FEDORA-2026-abc")}


class Feed(unittest.TestCase):
    def setUp(self):
        a.floors.cache_clear()
        self.addCleanup(a.floors.cache_clear)

    def test_rpm_order(self):
        order = ["1~pre", "1", "1^2026", "1a", "1.1", "1.2", "1.10"]
        self.assertEqual(sorted(reversed(order), key=a.segments), order)
        self.assertEqual(a.segments("1+01"), a.segments("1.1"))
        self.assertGreater(a.evr("1", "1", "1"), a.evr("0", "99", "1"))
        self.assertGreater(a.evr("1", "1", "10"), a.evr("1", "1", "9"))

    def test_feed_rejects_stale_and_unverified_data(self):
        with patch.object(a, "get", return_value=b'<metalink><files><file name="repomd.xml">'
                          b'<timestamp>1</timestamp></file></files></metalink>'), self.assertRaises(ValueError):
            a.updates("45")
        with patch.object(a.subprocess, "check_output", return_value=b"changed"), self.assertRaises(ValueError):
            a.get("https://example.invalid", 20, hashlib.sha256(b"old").hexdigest())
        with self.assertRaises(ValueError):
            a.xml(b"<!DOCTYPE updates><updates/>")
        with patch.object(a, "updates", return_value=ET.fromstring("<updates/>")), self.assertRaises(ValueError):
            a.floors("45")

    def test_latest_stable_security_or_cve_by_architecture(self):
        def item(kind, version, state="stable", arch="x86_64", refs=""):
            return f'''<update type="{kind}" status="{state}"><id>FEDORA-2026-abc</id>{refs}
              <pkglist><collection><package name="syncthing" version="{version}" epoch="0"
              release="1.fc45" arch="{arch}"/></collection></pkglist></update>'''
        xml = "<updates>" + "".join([
            item("security", "2.2.0"), item("security", "3", "testing"),
            item("security", "5", arch="src"), item("bugfix", "4"),
            item("bugfix", "2.2.1", refs='<references><reference type="cve"/></references>'),
        ]) + "</updates>"
        with patch.object(a, "updates", return_value=ET.fromstring(xml)):
            self.assertEqual(a.floors("45"), REPORT)

    def test_invalid_lock_shapes(self):
        for change in ({"quarantine": ["syncthing"]}, {"hold": ["typo"]},
                       {"hold": ["mergerfs"], "omit": ["mergerfs"]},
                       {"omit": ["mergerfs", "mergerfs"]},
                       {"rpms": {**LOCK["rpms"], "other-0:1-1.x86_64": "a" * 64}}):
            with self.assertRaises(ValueError):
                i.parse(i.encode({**LOCK, **change}))


class Policy(unittest.TestCase):
    def setUp(self):
        self.floor = self.enterContext(patch.object(a, "floors", return_value={}))
        self.deny = self.enterContext(patch.object(a, "blocked", return_value=set()))
        self.enterContext(patch("sys.stdout", io.StringIO()))

    def test_safe_update(self):
        self.assertEqual(a.maintain(LOCK, LOCK), LOCK)
        self.assertEqual(a.maintain(LOCK, NEW), NEW)
        self.assertEqual(i.parse(i.encode(LOCK)), LOCK)

    def test_unsafe_update_retains_clean_previous_group(self):
        self.deny.return_value = {FIXED}
        self.assertEqual(a.maintain(LOCK, NEW), LOCK)
        with self.assertRaises(ValueError):
            a.verify(NEW)

    def test_already_integrated_bad_version_reverts_to_main_until_fix(self):
        self.deny.return_value = {FIXED}
        self.assertEqual(a.maintain(NEW, NEW), LOCK)
        self.floor.return_value = REPORT
        self.assertEqual(a.maintain(NEW, NEW)["quarantine"], ["syncthing"])
        self.deny.return_value = set()
        self.assertEqual(a.maintain(LOCK, NEW), NEW)

    def test_no_safe_version_then_fix(self):
        self.floor.return_value = REPORT
        with self.assertRaises(ValueError):
            a.verify(LOCK)
        for resolved in [LOCK, None]:
            removed = a.maintain(LOCK, resolved)
            self.assertEqual(removed["quarantine"], ["syncthing"])
            self.assertNotIn(SYNC, removed["rpms"])
            self.assertEqual(a.maintain(removed, NEW), NEW)
        self.assertEqual(a.maintain(LOCK, NEW), NEW)

    def test_group_removal_and_recovery(self):
        self.deny.return_value = {LOCK["rpms"][next(k for k in LOCK["rpms"] if k.startswith("nodejs22-libs-"))]}
        removed = a.maintain(LOCK, LOCK)
        self.assertEqual(removed["quarantine"], ["nodejs"])
        self.assertEqual(set(removed["rpms"]), {SYNC})
        self.deny.return_value = set()
        self.assertEqual(a.maintain(removed, LOCK), LOCK)

    def test_explicit_omit_persists_and_restore_latest_resumes(self):
        removed = a.edit(LOCK, None, "nodejs,mergerfs,syncthing", "")
        self.assertEqual(removed["rpms"], {})
        self.assertEqual(a.maintain(removed, NEW), removed)
        with tempfile.TemporaryDirectory() as temp, patch.object(i, "download", side_effect=AssertionError):
            root = Path(temp)
            (root / i.LOCK.name).write_text(i.encode(removed))
            i.fetch(root, removed["base"])
            with patch.object(i.subprocess, "run", side_effect=AssertionError):
                i.install(root, removed["fedora"])
        self.assertEqual(a.edit(removed, NEW, "", "nodejs,mergerfs,syncthing", hold=False), NEW)

    def test_historical_restore_holds_only_selected_group(self):
        restored = a.edit(NEW, LOCK, "", "syncthing")
        self.assertEqual(restored, {**LOCK, "hold": ["syncthing"]})
        self.assertEqual(a.maintain(restored, NEW), restored)
        self.assertEqual(a.edit(restored, NEW, "", "syncthing", hold=False), NEW)
        self.floor.return_value = REPORT
        with self.assertRaises(ValueError):
            a.edit(NEW, LOCK, "", "syncthing")
        removed = a.maintain(restored, NEW)
        self.assertEqual(removed["omit"], ["syncthing"])
        self.assertNotIn(SYNC, removed["rpms"])
        self.assertEqual(a.maintain(removed, NEW), removed)

    def test_no_implicit_downgrade_or_repack(self):
        for target in (LOCK, {**NEW, "rpms": {**NEW["rpms"], FIXED: "b" * 64}},
                       {**NEW, "fedora": "46"}):
            with self.assertRaises(ValueError):
                a.maintain(NEW, target)

    def test_corrupt_and_unavailable_feed_blocks_release(self):
        self.floor.side_effect = ValueError
        with self.assertRaises(ValueError):
            a.verify(LOCK)
        with self.assertRaises(ValueError):
            a.maintain(LOCK, NEW)

    def test_bad_base_or_mergerfs(self):
        self.deny.return_value = {LOCK["base"][7:]}
        with self.assertRaises(ValueError):
            a.verify(LOCK)
        self.deny.return_value = {LOCK["mergerfs"]["archive"]}
        self.assertEqual(a.maintain(LOCK, LOCK)["quarantine"], ["mergerfs"])

    def test_invalid_edits(self):
        for remove, restore in [("", ""), ("rpm", ""), ("nodejs", "nodejs"), ("nodejs,nodejs", "")]:
            with self.assertRaises(ValueError):
                a.edit(LOCK, LOCK, remove, restore)
        with self.assertRaises(ValueError):
            a.edit(NEW, {**LOCK, "fedora": "46"}, "", "syncthing")
