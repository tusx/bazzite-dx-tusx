# SPDX-License-Identifier: GPL-3.0-only
"""Propose data only. Never run historical code, edit main, open PRs or publish images."""
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pipeline as p
from build_files.inputs import LOCK, encode, parse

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


def api(path, body=None):
    args = ["gh", "api", "repos/" + p.REPO + "/" + path]
    if body is not None:
        args += ["--method", "POST", "--input", "-"]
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


def publish():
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
    with open(p.ENV["GITHUB_STEP_SUMMARY"], "a") as report:
        print(f"Verify main `{head}`, proposal `{sha}` and lock SHA-256 `{hashlib.sha256(raw.encode()).hexdigest()}`.",
              f"[Compare the single lock file](https://github.com/{p.REPO}/compare/main...{branch}).",
              "The designated collaborator opens the PR. The owner independently reviews and merges.", file=report)


if __name__ == "__main__":
    try:
        authorize()
        {"resolve": resolve, "publish": publish}[sys.argv[1]]()
    except Exception as error:
        sys.exit(f"Input proposal failed ({type(error).__name__}). Check main, history, signatures and branch access.")
