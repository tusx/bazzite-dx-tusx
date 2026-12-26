# SPDX-License-Identifier: GPL-3.0-only
"""Signed DX input tracking. These controls never change an image tag."""
from datetime import datetime, timezone
import json
import re
import subprocess
from typing import NamedTuple

import pipeline as p
import snapshots as history

SUBJECT = "Update verified public package lock"


class Policy(NamedTuple):
    held: bool = False
    rejected: tuple = ()
    floor: int = 0


def message(policy):
    # Keep the lock byte-identical on rollback. These controls live in the
    # verified bot commit, never in executable content or a workflow variable.
    data = dict(held=policy.held, rejected=list(policy.rejected), floor=policy.floor)
    return SUBJECT + "\n\nDX: " + json.dumps(data, sort_keys=True, separators=(",", ":"))


def state(sha):
    if not sha:
        return Policy()
    text = history.verified_commit(sha)["commit"]["message"]
    if text == SUBJECT:  # Original bot format, before DX controls.
        return Policy()
    p.require(len(text) <= 16384 and text.startswith(SUBJECT + "\n\nDX: "), "unknown DX policy")
    obj = json.loads(text.split("\n\nDX: ", 1)[1])
    policy = Policy(obj["held"], tuple(obj["rejected"]), obj["floor"])
    p.require(type(policy.held) is bool and type(policy.floor) is int and policy.floor >= 0
              and len(policy.rejected) <= 128 and bool(policy.rejected) == bool(policy.floor)
              and (not policy.held or policy.rejected)
              and policy.rejected == tuple(sorted(set(map(p.checked, policy.rejected))))
              and message(policy) == text, "invalid DX policy")
    return policy


def action():
    return p.ENV.get("DX_ACTION") or "maintain"


def follows():
    return p.ENV.get("FOLLOW_DX", "") in ("", "enabled")


def validate():
    e = p.ENV
    verb = action()
    p.require(verb in ("maintain", "rollback", "resume"), "invalid DX action")
    if verb == "maintain":
        p.require(not any(e.get(k) for k in ("EXPECTED_PACKAGES", "EXPECTED_DX", "ROLLBACK_TO")),
                  "unexpected DX inputs")
        return
    p.require(e["GITHUB_EVENT_NAME"] == "workflow_dispatch"
              and e["GITHUB_ACTOR"] == e["GITHUB_TRIGGERING_ACTOR"] == "tusx"
              and not any(e.get(k) for k in ("REMOVE_PACKAGES", "RESTORE_PACKAGES", "RESTORE_SNAPSHOT", "FROM_MAIN"))
              and e.get("MERGE_APPROVED") != "true", "owner-only standalone operation")
    history.revision(e["EXPECTED_PACKAGES"])
    p.checked(e["EXPECTED_DX"])
    target = e.get("ROLLBACK_TO", "")
    if verb == "rollback":
        p.require(target and target != e["EXPECTED_PACKAGES"] and
                  (target == "main" or history.revision(target)), "explicit earlier snapshot required")
    else:
        p.require(not target and follows() and e.get("PROMOTE_STABLE", "").lower() != "paused",
                  "resume requires tracking and no incident pause")


def config_by_digest(sha):
    """Read immutable DX labels for an already authenticated manifest digest."""
    p.checked(sha)
    manifest = p.registry(p.BASE, sha)
    p.require(p.digest(manifest) == sha, "DX manifest changed")
    raw = subprocess.check_output(["skopeo", "inspect", "--raw", "--config", "docker://" + p.BASE + "@" + sha],
                                  stderr=subprocess.DEVNULL)
    p.require(p.digest(raw) == json.loads(manifest)["config"]["digest"], "DX config changed")
    return json.loads(raw)


def metadata(base, fedora):
    """Bind version and platform to the signed image, including the config bytes."""
    config = config_by_digest(p.upstream(p.checked(base)))
    labels = config["config"]["Labels"]
    version = re.fullmatch(r"([0-9]{2})\.([0-9]{8})(?:\.([0-9]{1,5}))?", labels["org.opencontainers.image.version"])
    p.require(version and version[1] == fedora and config["os"] == "linux" and config["architecture"] == "amd64"
              and labels["containers.bootc"] == "1" and labels["ostree.bootable"] == "true"
              and labels["org.opencontainers.image.title"] == "Bazzite"
              and labels["org.opencontainers.image.vendor"] == "Universal Blue", "incompatible DX version or platform")
    created = datetime.fromisoformat(config["created"])
    now = datetime.now(timezone.utc)
    p.require(created.tzinfo is not None and created <= now
              and datetime.strptime(version[2], "%Y%m%d").date() <= now.date(), "invalid DX release date")
    return int(version[2]) * 100000 + int(version[3] or 0), created


def rollback(head, previous, policy):
    p.require(head == p.ENV["EXPECTED_PACKAGES"] and previous["base"] == p.ENV["EXPECTED_DX"],
              "stale package head or DX digest")
    _, target = history.select(p.ENV["ROLLBACK_TO"], maintenance=True)
    p.require(target["base"] != previous["base"] and target["base"] not in policy.rejected
              and target["fedora"] == previous["fedora"]
              and all(target.get(key) == previous.get(key) for key in ("omit", "hold")),
              "incompatible rollback or owner policy")
    bad, published = metadata(previous["base"], previous["fedora"])
    good, earlier = metadata(target["base"], target["fedora"])
    p.require(good < bad and earlier < published and len(policy.rejected) < 128, "not an earlier DX release")
    rejected = tuple(sorted(set(policy.rejected) | {previous["base"]}))
    return target, Policy(True, rejected, max(policy.floor, bad))


def next_base(head, previous, policy, *, editing=False):
    current, fedora = previous["base"], previous["fedora"]
    p.require(current not in policy.rejected, "rejected package base")
    resume = action() == "resume"
    if resume:
        p.require(policy.held and head == p.ENV["EXPECTED_PACKAGES"], "stale or missing DX hold")
    elif editing or policy.held or not follows():
        return p.upstream(current)
    latest = p.upstream("stable")
    if resume:
        p.require(latest == p.ENV["EXPECTED_DX"] and latest != current, "resume digest changed")
    p.require(latest not in policy.rejected, "rejected upstream digest")
    if latest != current:
        old, before = metadata(current, fedora)
        new, after = metadata(latest, fedora)
        p.require(new > max(old, policy.floor) and after > before, "DX regression or ambiguous replacement")
    return latest


def allow_build(lock):
    head = history.tip()
    policy = state(head)
    p.require(lock["base"] not in policy.rejected, "rejected upstream digest")
    if policy.held:
        p.require(p.ENV["GITHUB_EVENT_NAME"] == "workflow_dispatch" and
                  p.ENV.get("GITHUB_ACTOR") == p.ENV.get("GITHUB_TRIGGERING_ACTOR") == "tusx" and
                  lock["base"] == history.read_commit(head)["base"], "DX hold requires manual held-base selection")
