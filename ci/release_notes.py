# SPDX-License-Identifier: GPL-3.0-only
"""Deterministic Markdown from the tested selection and the previous signed lock."""
import base64
from pathlib import Path
import re

import dx
import pipeline as p
import snapshots
from build_files.inputs import FLAGS, LOCK, NEVRA, encode, excluded, parse

ROOT = "https://github.com/" + p.REPO
TEMPLATE = Path(".github/release-template.md")
PLACEHOLDER = re.compile(r"{{([a-z]+)}}")


def lock_ref(record):
    return snapshots.revision(record["revision"] if record["snapshot"] == "main" else record["snapshot"])


def previous_lock(previous, *, verify):
    # Evidence only. Do not execute old sources or make an old base eligible
    # for installation. Even withdrawn snapshots can be comparison baselines.
    sha = p.checked(previous["digest"])
    revision = snapshots.revision(previous["revision"])
    ref = lock_ref(previous)
    if verify:
        claims = {k: previous[k] for k in ("revision", "channel", "base", "snapshot", "lock")}
        p.verify(p.IMAGE, sha, "release.pub", claims)
        p.verify_provenance(sha, revision)
    obj = snapshots.api(f"contents/{LOCK}?ref={ref}")
    p.require(obj["type"] == "file" and obj["encoding"] == "base64" and 0 < obj["size"] <= 32768,
              "previous lock unavailable")
    raw = base64.b64decode(obj["content"].replace("\n", ""), validate=True)
    p.require(len(raw) == obj["size"] and p.digest(raw) == p.checked(previous["lock"]), "previous lock changed")
    lock = parse(raw.decode())
    p.require(lock["base"] == previous["base"], "previous DX base changed")
    return lock


def versions(lock):
    if not lock:
        return {}
    out = {}
    for nevra, checksum in lock["rpms"].items():
        name = NEVRA.fullmatch(nevra)[1]
        out[name] = (nevra[len(name) + 1:], checksum)
    if "mergerfs" not in excluded(lock):
        fs = lock["mergerfs"]
        out["mergerfs"] = (fs["version"], fs["archive"], fs["license"])
    return out


def package_changes(old, current):
    left, right = versions(old), versions(current)
    rows = []
    for name in sorted(left.keys() | right.keys()):
        before, after = left.get(name), right.get(name)
        if before == after:
            continue
        if not before:
            change = "Added" if old else "Included"
        elif not after:
            change = "Removed"
        else:
            change = "Version changed" if before[0] != after[0] else "Checksum changed"
        rows.append(f"| `{name}` | {change} | " +
                    " | ".join(f"`{value[0]}`" if value else "—" for value in (before, after)) + " |")
    if rows:
        rows[:0] = ["| Package | Change | Previous | Current |", "| --- | --- | --- | --- |"]
    else:
        rows.append("No custom package changes." if old else "No custom packages included.")
    for flag in sorted(FLAGS):
        before, after = (old or {}).get(flag, []), current.get(flag, [])
        if before != after or after:
            rows.append(f"\n- `{flag}` groups — {', '.join(before) or 'none'} → {', '.join(after) or 'none'}")
    if old and "mergerfs" in excluded(old) & excluded(current) and old["mergerfs"] != current["mergerfs"]:
        rows.append("\n- The mergerfs pin changed while excluded.")
    return "\n".join(rows)


def describe(record, previous):
    version = record["version"]
    if not previous:
        return "First verified stable release for x86-64. This establishes the package baseline."
    kind = record["kind"]
    if kind == "auto":
        kind = "upstream" if version.split(".")[:2] != previous["version"].split(".")[:2] else "patch"
    title = {"tusx": "New TUSX series", "patch": "Patch", "rollback": "Corrective rollback",
             "upstream": "Upstream update", "security": "Security update"}[kind]
    prior = previous["version"]
    return (f"**{title}** for x86-64 on `{record['channel']}`. Changes since "
            f"[{prior}]({ROOT}/releases/tag/{prior}) on `{previous['channel']}`.")


def dx_version(lock):
    config = dx.config_by_digest(lock["base"])
    version = config["config"]["Labels"]["org.opencontainers.image.version"]
    p.require(re.fullmatch(r"[0-9]{2}\.[0-9]{8}(?:\.[0-9]{1,5})?", version)
              and version.startswith(lock["fedora"] + "."), "unexpected DX version")
    return f"DX `{version}` · Fedora {lock['fedora']} · `{lock['base']}`"


def render(record, releases, current, *, verify):
    p.require(p.digest(encode(current).encode()) == record["lock"] and current["base"] == record["base"],
              "release notes lock mismatch")
    previous = releases[-1] if releases else None
    old = previous_lock(previous, verify=verify) if previous else None
    rev = snapshots.revision(record["revision"])
    source = f"[Browse source]({ROOT}/tree/{rev})"
    if previous:
        prior = previous["revision"]
        source = ("Source revision unchanged." if prior == rev else
                  f"[Compare source changes]({ROOT}/compare/{prior}...{rev})")
        source += f" · [Previous lock]({ROOT}/blob/{lock_ref(previous)}/{LOCK})"
    source += f" · [Current lock]({ROOT}/blob/{lock_ref(record)}/{LOCK})"
    base = dx_version(current)
    if old:
        if old["base"] == current["base"]:
            base = "Unchanged · " + base
        else:
            base = f"- Previous · {dx_version(old)}\n- Current · {base}"
    run = f"{ROOT}/actions/runs/{record['run']}/attempts/{record['attempt']}"
    evidence = (f"- Image `{p.IMAGE}@{record['digest']}`\n"
                f"- Source `{rev}`\n"
                f"- Package snapshot `{record['snapshot']}`\n"
                f"- Lock `{record['lock']}`\n"
                f"- [Build, VM update, rollback and promotion]({run})")
    guide = f"{ROOT}/blob/{rev}/README.md"
    recovery = (f"[Verify signatures and deploy]({guide}#signed-deployment-and-rollback) · "
                f"[Pin an image]({guide}#pin-or-follow-on-one-machine) · "
                f"[Recover the previous deployment]({guide}#recover-a-machine-that-already-booted-the-affected-release)")
    fields = dict(version=record["version"], summary=describe(record, previous), source=source,
                  base=base, packages=package_changes(old, current), evidence=evidence, recovery=recovery)
    template = TEMPLATE.read_text()
    p.require(sorted(PLACEHOLDER.findall(template)) == sorted(fields) and "tusx-release" not in template,
              "invalid release template fields")
    text = PLACEHOLDER.sub(lambda match: fields[match[1]], template)
    p.require("{{" not in text and "}}" not in text and len(text.encode()) <= 60000, "invalid release notes")
    return text.strip() + "\n"
