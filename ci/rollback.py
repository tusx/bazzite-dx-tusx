# SPDX-License-Identifier: GPL-3.0-only
"""Owner-only recovery of the stable tag. No image execution or signing."""
from datetime import datetime
import json
import subprocess
import sys
import urllib.error

import dx
import pipeline as p
import snapshots


def authorize(mode):
    e = p.ENV
    p.guard(e)
    p.require(e["GITHUB_EVENT_NAME"] == "workflow_dispatch" and
              e["GITHUB_ACTOR"] == e["GITHUB_TRIGGERING_ACTOR"] == "tusx" and
              e["GITHUB_WORKFLOW_REF"] == p.REPO + "/.github/workflows/security-rollback.yml@" + p.MAIN,
              "owner dispatch on main required")
    p.require(mode in ("check", "apply") and e["APPLY_ROLLBACK"] in ("true", "false"), "invalid mode")
    if mode == "apply" or e["APPLY_ROLLBACK"] == "true":
        p.require(e["APPLY_ROLLBACK"] == "true" and e.get("PROMOTE_STABLE") == "paused",
                  "explicit confirmation and paused promotion required")


def stable_is(expected, *, anonymous):
    data = p.registry(p.IMAGE, "stable", anonymous=anonymous)
    p.require(data and p.digest(data) == expected, "unexpected stable digest")


def release(sha):
    raw = p.registry(p.IMAGE, sha, anonymous=True)
    p.require(p.digest(raw) == sha and json.loads(raw)["mediaType"] == p.MEDIA, "manifest mismatch")
    config = subprocess.check_output(
        ["skopeo", "inspect", "--config", "--raw", "docker://" + p.IMAGE + "@" + sha],
        stderr=subprocess.DEVNULL)
    p.require(p.digest(config) == json.loads(raw)["config"]["digest"], "config mismatch")
    image = json.loads(config)
    labels = image["config"]["Labels"]
    p.require(labels.get("io.tusx.inputs.channel", "stable") == "stable", "stable recovery only")
    base = p.checked(labels["org.opencontainers.image.base.digest"])
    revision = labels["org.opencontainers.image.revision"]
    p.require(p.REVISION.fullmatch(revision), "invalid release revision")
    p.verify(p.IMAGE, sha, "release.pub", {"base": base, "revision": revision})
    p.verify_provenance(sha, revision)
    if sha == p.ENV["CANDIDATE"]:
        p.require(base not in dx.state(snapshots.tip()).rejected, "rejected DX recovery base")
    created = datetime.fromisoformat(image["created"])
    p.require(created.tzinfo is not None, "missing timestamp offset")
    print("Verified release", sha, "revision", revision, "base", base)
    return raw, created


def rollback(mode):
    authorize(mode)
    bad, good = p.checked(p.ENV["OLD"]), p.checked(p.ENV["CANDIDATE"])
    p.require(good != bad, "digests must differ")
    print("Checking expected stable signature, claims and provenance")
    stable_is(bad, anonymous=True)
    _, affected_time = release(bad)
    print("Checking earlier release signature, claims and provenance")
    manifest, good_time = release(good)
    p.require(good_time < affected_time, "target must be an earlier build")
    head = json.loads(p.fetch("https://api.github.com/repos/" + p.REPO + "/branches/main"))
    p.require(head["commit"]["sha"] == p.ENV["GITHUB_SHA"], "main changed")
    if mode == "check":
        print("Read-only verification complete. No tag was changed.")
        return
    authorize(mode)
    stable_is(bad, anonymous=False)
    p.registry(p.IMAGE, "stable", manifest, if_match=bad)
    print("Stable update submitted. Checking anonymous access.")
    stable_is(good, anonymous=True)
    print("Restored verified release", good, "Keep promotion paused until remediation.")


if __name__ == "__main__":
    try:
        rollback(sys.argv[1])
    except (subprocess.SubprocessError, urllib.error.URLError, KeyError, TypeError, ValueError) as error:
        # Never print tokens, registry responses or untrusted image metadata.
        sys.exit(f"Recovery failed ({type(error).__name__}). Check stable independently and keep promotion paused.")
