# SPDX-License-Identifier: GPL-3.0-only
"""Propose lock data and optionally merge a verified, owner-approved RPM update."""
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlencode

import pipeline as p
from build_files.inputs import LOCK, NEVRA, encode, parse

WORKFLOW = p.REPO + "/.github/workflows/propose-inputs.yml@" + p.MAIN


def authorize():
    e = p.ENV
    p.guard(e)
    event, selected = e["GITHUB_EVENT_NAME"], e.get("FROM_MAIN", "")
    p.require(e["GITHUB_WORKFLOW_REF"] == WORKFLOW and
              ((event == "schedule" and not selected) or
               (event == "workflow_dispatch" and e["GITHUB_ACTOR"] == e["GITHUB_TRIGGERING_ACTOR"] == "tusx")),
              "expected main schedule or owner dispatch")
    p.main_head()


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args], text=True,
                                   stderr=subprocess.DEVNULL, timeout=60)


def historical(selected):
    head = p.ENV["GITHUB_SHA"]
    p.require(p.REVISION.fullmatch(selected) and len(selected) == len(head) and
              selected in git("rev-list", "--first-parent", head).splitlines(), "not reviewed main history")
    # Only the canonical lock blob can cross the history boundary.
    spec = selected + ":" + str(LOCK)
    p.require(git("cat-file", "-t", spec).strip() == "blob" and
              int(git("cat-file", "-s", spec)) <= 32768, "missing lock")
    return parse(git("cat-file", "blob", spec))


def discover(current):
    base = p.upstream("stable")
    # No mounts, workspace, runner credentials, custom packages or signing environment.
    with Path("build_files/inputs.py").open("rb") as code:
        result = subprocess.check_output(
            ["sudo", "env", "-i", "PATH=/usr/sbin:/usr/bin:/sbin:/bin", "HOME=/root",
             "podman", "run", "--rm", "-i", "--http-proxy=false", "--security-opt=no-new-privileges",
             "--entrypoint=/usr/bin/python3", p.BASE + "@" + base, "-I", "-B", "-", "resolve"],
            stdin=code, stderr=subprocess.DEVNULL)
    p.require(len(result) <= 32768, "unexpected resolver output")
    data = json.loads(result)
    return parse(encode(dict(base=base, mergerfs=current["mergerfs"],
                             fedora=data["fedora"], rpms=data["rpms"])))


def resolve():
    current = parse(LOCK.read_text())
    selected = p.ENV.get("FROM_MAIN")
    if selected:
        proposal = historical(selected)
        p.upstream(proposal["base"])
    else:
        proposal = discover(current)
    if current == proposal:
        print("Inputs unchanged, no proposal")
        return
    p.output(proposal=base64.b64encode(encode(proposal).encode()).decode())


def api(path, body=None, *, method="POST"):
    args = ["gh", "api", "repos/" + p.REPO + "/" + path]
    if body is not None:
        args += ["--method", method, "--input", "-"]
    return json.loads(subprocess.check_output(args, input=json.dumps(body).encode() if body else None,
                                              stderr=subprocess.DEVNULL))


def ref_sha(branch):
    ref = "heads/" + branch
    refs = api("git/matching-refs/" + ref)
    if not refs:
        return None
    p.require(len(refs) == 1 and refs[0]["ref"] == "refs/" + ref and
              refs[0]["object"]["type"] == "commit", "unexpected proposal ref")
    return refs[0]["object"]["sha"]


def merge_enabled(current, proposal):
    e = p.ENV
    if not (e.get("AUTO_FOLLOW") == e.get("AUTO_MERGE_LOCKS") == e.get("PROMOTE_STABLE") == "enabled"
            and not e.get("FROM_MAIN") and e.get("GITHUB_REF_PROTECTED") == "true"
            and ((e["GITHUB_EVENT_NAME"] == "schedule" and e.get("GITHUB_RUN_ATTEMPT") == "1")
                 or (e["GITHUB_EVENT_NAME"] == "workflow_dispatch" and e.get("MERGE_APPROVED") == "true"))):
        return False
    old, new = current["rpms"], proposal["rpms"]

    # No base, release, dependency membership, mergerfs or same-version repack changes.
    def names(rpms):
        return {NEVRA.fullmatch(nevra)[1] for nevra in rpms}

    return (old != new and current == {**proposal, "rpms": old} and names(old) == names(new)
            and all(old[key] == new[key] for key in old.keys() & new.keys()))


def approved(path, sha):
    reviews = api(path + "/reviews?per_page=100")
    if len(reviews) >= 100:
        return False
    owner = [r for r in reviews if r["user"]["login"] == "tusx"]
    return bool(owner and owner[-1]["state"] == "APPROVED" and owner[-1]["commit_id"] == sha)


def merge_reviewed(branch, sha, actual):
    # publish() already bound this one-parent bot commit to the exact regenerated
    # tree. Never check out PR contents or use a privileged PR event.
    authorize()
    if actual["commit"]["verification"]["verified"] is not True:
        return False
    checks = ["/.github/ @tusx", "/ci/ @tusx", "/build_files/ @tusx", "/Containerfile @tusx"]
    if Path(".github/CODEOWNERS").read_text().splitlines() != checks:
        return False
    query = urlencode({"state": "open", "base": "main", "head": "tusx:" + branch})
    matches = api("pulls?" + query)
    if len(matches) != 1:
        return False
    number = int(matches[0]["number"])
    path = f"pulls/{number}"
    main = p.ENV["GITHUB_SHA"]
    metadata = api(path)
    base, head = metadata["base"], metadata["head"]
    if not (metadata["state"] == "open" and metadata["draft"] is False and metadata["merged"] is False
            and metadata["user"]["login"] == "1tera-byte"
            and base["repo"]["full_name"] == head["repo"]["full_name"] == p.REPO
            and base["ref"] == "main" and base["sha"] == main
            and head["ref"] == branch and head["sha"] == sha
            and metadata["commits"] == metadata["changed_files"] == 1
            and metadata["mergeable"] is True and metadata["mergeable_state"] == "clean"):
        return False
    files = api(path + "/files")
    if len(files) != 1 or files[0]["filename"] != str(LOCK) or files[0]["status"] != "modified":
        return False
    if ref_sha(branch) != sha or not approved(path, sha):
        return False
    live = api("branches/main")
    if live["protected"] is not True or live["commit"]["sha"] != main:
        return False
    # GitHub enforces branch rules and the expected PR head at the write.
    # There is no atomic base precondition. Verify both parents after the call.
    result = api(path + "/merge", {"sha": sha, "merge_method": "merge",
                                  "commit_title": f"Merge approved RPM lock update (#{number})",
                                  "commit_message": "Reviewed Fedora package versions and checksums."},
                 method="PUT")
    p.require(result["merged"] is True, "merge denied")
    merged = api("commits/" + result["sha"])
    p.require([item["sha"] for item in merged["parents"]] == [main, sha]
              and merged["commit"]["tree"]["sha"] == actual["commit"]["tree"]["sha"],
              "merge result changed, inspect main")
    return True


def publish():
    p.require(p.ENV.get("PROMOTE_STABLE", "").lower() != "paused", "proposal writes paused")
    raw = base64.b64decode(p.ENV["PROPOSAL"], validate=True).decode()
    proposal = parse(raw)
    current = parse(LOCK.read_text())
    selected = p.ENV.get("FROM_MAIN")
    p.require(proposal != current, "unchanged proposal")
    if selected:
        p.require(historical(selected) == proposal, "wrong historical input")
    else:
        p.require(proposal["mergerfs"] == current["mergerfs"], "unexpected mergerfs change")
    head = p.ENV["GITHUB_SHA"]
    p.require(git("rev-parse", "HEAD").strip() == head, "checkout mismatch")
    # One immutable proposal per main revision and lock. No update or force API.
    key = hashlib.sha256((head + raw).encode()).hexdigest()
    branch = "updates/inputs-" + key
    tree = api("git/trees", {"base_tree": git("rev-parse", "HEAD^{tree}").strip(),
                             "tree": [{"path": str(LOCK), "mode": "100644", "type": "blob",
                                       "content": raw}]})["sha"]
    sha = ref_sha(branch)
    existing = sha is not None
    if sha is None:
        sha = api("git/commits", {"message": "Propose reviewed image inputs", "tree": tree,
                                  "parents": [head]})["sha"]
        p.main_head()
        api("git/refs", {"ref": "refs/heads/" + branch, "sha": sha})
    actual = api("commits/" + sha)
    p.require(actual["sha"] == sha and actual["commit"]["tree"]["sha"] == tree and
              [item["sha"] for item in actual["parents"]] == [head] and
              actual["author"]["login"] == actual["committer"]["login"] == "github-actions[bot]" and
              ref_sha(branch) == sha, "proposal branch changed")
    p.main_head()
    merged = existing and merge_enabled(current, proposal) and merge_reviewed(branch, sha, actual)
    with open(p.ENV["GITHUB_STEP_SUMMARY"], "a") as report:
        if merged:
            print(f"Merged owner-approved RPM lock `{sha}`. The next eligible image plan checks main.", file=report)
            return
        print(f"Verify main `{head}`, proposal `{sha}` and lock SHA-256 `{hashlib.sha256(raw.encode()).hexdigest()}`.",
              f"[Compare the single lock file](https://github.com/{p.REPO}/compare/main...{branch}).",
              "The collaborator opens the PR. The owner reviews the exact head before any merge.", file=report)


if __name__ == "__main__":
    try:
        authorize()
        {"resolve": resolve, "publish": publish}[sys.argv[1]]()
    except Exception as error:
        sys.exit(f"Input proposal failed ({type(error).__name__}). Inspect main and PR state before retrying.")
