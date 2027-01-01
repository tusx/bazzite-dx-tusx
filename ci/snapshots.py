# SPDX-License-Identifier: GPL-3.0-only
"""Receive package history as bounded data. Never check it out or execute it."""
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pipeline as p
from build_files.inputs import LOCK, encode, parse

BRANCH = "packages"
BOT = "github-actions[bot]"


def api(path, body=None, *, method="POST"):
    if body is None and not p.ENV.get("GH_TOKEN"):
        return json.loads(p.fetch("https://api.github.com/repos/" + p.REPO + "/" + path))
    args = ["gh", "api", "repos/" + p.REPO + "/" + path]
    if body is not None:
        args += ["--method", method, "--input", "-"]
    return json.loads(subprocess.check_output(args, input=json.dumps(body).encode() if body else None,
                                              stderr=subprocess.DEVNULL))


def revision(value):
    p.require(p.REVISION.fullmatch(value) and len(value) == len(p.ENV["GITHUB_SHA"]), "snapshot revision")
    return value


def tip():
    ref = "heads/" + BRANCH
    refs = api("git/matching-refs/" + ref)
    if not refs:
        return ""
    p.require(len(refs) == 1 and refs[0]["ref"] == "refs/" + ref and
              refs[0]["object"]["type"] == "commit", "unexpected package ref")
    return revision(refs[0]["object"]["sha"])


def require_bot_signature(record):
    # GitHub signs Actions Git Data API commits as web-flow on behalf of the bot.
    author = record.get("author") or {}
    committer = record.get("committer") or {}
    bot = (BOT, 41898282)
    p.require((author.get("login"), author.get("id")) == bot, "unexpected package author")
    p.require((committer.get("login"), committer.get("id")) in (bot, ("web-flow", 19864447)),
              "unexpected package committer")
    p.require(record["commit"]["verification"]["verified"] is True, "unverified package signature")


def verified_commit(sha, *, parent=None):
    record = api("commits/" + revision(sha))
    parents = [x["sha"] for x in record["parents"]]
    p.require(record["sha"] == sha and len(parents) <= 1, "unexpected package revision or merge")
    require_bot_signature(record)
    if parent is not None:
        p.require(parents == ([parent] if parent else []), "package parent changed")
    return record


def read_commit(sha, *, parent=None):
    commit = verified_commit(sha, parent=parent)["commit"]
    tree = api("git/trees/" + revision(commit["tree"]["sha"]) + "?recursive=1")
    entries = tree["tree"]
    p.require(tree["truncated"] is False and isinstance(entries, list) and len(entries) == 2
              and all(isinstance(entry, dict) and isinstance(entry.get("path"), str)
                      for entry in entries), "unexpected package tree")
    paths = [entry["path"] for entry in entries]
    p.require(len(set(paths)) == 2 and set(paths) == {str(LOCK.parent), str(LOCK)},
              "unexpected package files")
    by_path = {entry["path"]: entry for entry in entries}
    directory, blob = by_path[str(LOCK.parent)], by_path[str(LOCK)]
    oid = lambda value: isinstance(value, str) and p.REVISION.fullmatch(value) and len(value) == len(sha)
    p.require(directory.get("type") == "tree" and directory.get("mode") == "040000"
              and oid(directory.get("sha")), "unexpected package directory")
    p.require(blob.get("type") == "blob" and blob.get("mode") == "100644"
              and type(blob.get("size")) is int and 0 < blob["size"] <= 32768
              and oid(blob.get("sha")), "unexpected package files")
    contents = api("git/blobs/" + revision(blob["sha"]))
    p.require(contents["encoding"] == "base64" and contents["size"] == blob["size"], "invalid blob")
    raw = base64.b64decode(contents["content"].replace("\n", ""), validate=True)
    algorithm = "sha256" if len(sha) == 64 else "sha1"
    git_hash = hashlib.new(algorithm, f"blob {len(raw)}\0".encode() + raw).hexdigest()
    p.require(len(raw) == blob["size"] and git_hash == blob["sha"], "blob mismatch")
    return parse(raw.decode())


def select(request, *, maintenance=False):
    from dx import allow_build
    main = parse(LOCK.read_text())
    if request == "main":
        if not maintenance:
            allow_build(main)
        return "main", main
    head = tip()
    p.require(head, "package history unavailable")
    sha = head if request == "latest" else revision(request)
    if sha != head:
        read_commit(head)
        history = api(f"compare/{sha}...{head}?per_page=1")
        p.require(history["status"] == "ahead" and history["merge_base_commit"]["sha"] == sha,
                  "snapshot outside package history")
    lock = read_commit(sha)
    p.require(lock["mergerfs"] == main["mergerfs"], "unreviewed mergerfs change")
    if not maintenance:
        allow_build(lock)
    return sha, lock


def chosen():
    if p.ENV["GITHUB_EVENT_NAME"] == "workflow_dispatch":
        return p.ENV.get("PACKAGE_SNAPSHOT") or "main"
    return "latest" if p.ENV.get("FOLLOW_PACKAGES") == "enabled" else "main"


def recheck():
    sha, lock = select(chosen())
    p.require(sha == p.ENV["SNAPSHOT_SHA"] and lock["base"] == p.ENV["BASE_SHA"] and
              p.digest(encode(lock).encode()) == p.checked(p.ENV["LOCK_SHA"]), "package selection changed")
    return lock


def prepare(mode):
    p.guard(p.ENV)
    p.authorize_build()
    p.main_head()
    if mode == "plan":
        sha, lock = select(chosen())
        values = {"SNAPSHOT_SHA": sha, "LOCK_SHA": p.digest(encode(lock).encode())}
        p.output(snapshot=sha, lock=values["LOCK_SHA"])
    else:
        lock = recheck()
        values = {}
    if mode in ("plan", "audit"):
        import advisory
        advisory.verify(lock)
    if mode in ("plan", "build"):
        path = Path(p.ENV["RUNNER_TEMP"]) / "verified-inputs.json"
        with path.open("x") as stream:
            stream.write(encode(lock))
        values["SNAPSHOT_LOCK"] = str(path)
        with open(p.ENV["GITHUB_ENV"], "a") as stream:
            for key, value in values.items():
                print(f"{key}={value}", file=stream)
    print("Verified package selection", p.digest(encode(lock).encode()))


if __name__ == "__main__":
    try:
        p.require(sys.argv[1] in ("plan", "build", "audit"), "unexpected mode")
        prepare(sys.argv[1])
    except Exception as error:
        sys.exit(f"Package selection failed ({type(error).__name__}). Check history, lock and advisory evidence.")
