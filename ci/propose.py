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
import snapshots as history
import dx
from build_files.inputs import FLAGS, GROUPS, LOCK, NEVRA, encode, parse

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


def discover(current, base):
    # No mounts, workspace, runner credentials, custom packages or signing environment.
    with Path("build_files/inputs.py").open("rb") as code:
        result = subprocess.check_output(
            ["sudo", "env", "-i", "PATH=/usr/sbin:/usr/bin:/sbin:/bin", "HOME=/root",
             "podman", "run", "--rm", "-i", "--http-proxy=false", "--security-opt=no-new-privileges",
             "--entrypoint=/usr/bin/python3", p.BASE + "@" + base, "-I", "-B", "-", "resolve"],
            stdin=code, stderr=subprocess.DEVNULL)
    p.require(len(result) <= 32768, "unexpected resolver output")
    data = json.loads(result)
    return parse(encode(dict(base=base, mergerfs=parse(LOCK.read_text())["mergerfs"],
                             fedora=data["fedora"], rpms=data["rpms"])))


def editing():
    return bool(p.ENV.get("REMOVE_PACKAGES") or p.ENV.get("RESTORE_PACKAGES"))


def validate_request():
    dx.validate()
    if dx.action() != "maintain":
        return
    e = p.ENV
    selected = e.get("FROM_MAIN", "")
    restore = e.get("RESTORE_SNAPSHOT", "")
    removing, restoring = e.get("REMOVE_PACKAGES", ""), e.get("RESTORE_PACKAGES", "")
    p.require(bool(restoring) == bool(restore), "restore requires packages and source together")
    p.require(not (removing and restoring), "choose one package operation")
    if editing():
        p.require(not selected and e.get("MERGE_APPROVED") != "true"
                  and e["GITHUB_EVENT_NAME"] == "workflow_dispatch"
                  and e["GITHUB_ACTOR"] == e["GITHUB_TRIGGERING_ACTOR"] == "tusx", "owner edit only")
        names = [v.strip() for v in (removing or restoring).split(",")]
        p.require(len(names) == len(set(names)) and set(names) <= {"nodejs", "syncthing", "mergerfs"},
                  "invalid package groups")
    else:
        p.require(e.get("PROMOTE_STABLE", "").lower() != "paused", "automatic package maintenance paused")


def resolve():
    validate_request()
    main = parse(LOCK.read_text())
    selected = p.ENV.get("FROM_MAIN")
    if selected:
        proposal = historical(selected)
        p.require(proposal["mergerfs"] == main["mergerfs"], "unreviewed mergerfs change")
        dx.allow_build(proposal)
        p.upstream(proposal["base"])
        if proposal != main:
            p.output(proposal=base64.b64encode(encode(proposal).encode()).decode(), previous="main")
        return
    import advisory
    head = history.tip()
    stored = history.read_commit(head) if head else main
    policy = dx.state(head)
    if dx.action() == "rollback":
        import tempfile
        from build_files.inputs import fetch
        proposal, _ = dx.rollback(head, stored, policy)
        advisory.verify(proposal)
        # Prove the exact archived bytes are available before recording a rollback.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / LOCK.name).write_text(encode(proposal))
            fetch(root, proposal["base"])
        p.require(history.tip() == head, "package head moved during recovery check")
        p.output(proposal=base64.b64encode(encode(proposal).encode()).decode(), previous=head)
        return
    if policy.held and dx.action() == "maintain" and not editing():
        advisory.verify(stored)
        p.upstream(stored["base"])
        print("DX hold active. Explicit owner resume required.")
        return
    # Only the already reviewed main pin may replace a stale mergerfs pin.
    previous = {**stored, "mergerfs": main["mergerfs"]}
    if editing():
        restore = p.ENV.get("RESTORE_SNAPSHOT")
        source = discover(previous, p.upstream(previous["base"])) if restore == "latest" else history.select(restore)[1] if restore else None
        proposal = advisory.edit(previous, source, p.ENV.get("REMOVE_PACKAGES", ""),
                                 p.ENV.get("RESTORE_PACKAGES", ""), hold=restore != "latest")
    else:
        base = dx.next_base(head, previous, policy)
        try:
            resolved = discover(previous, base)
        except subprocess.CalledProcessError as error:
            if dx.action() == "resume" or error.cmd[0] != "sudo":
                raise
            resolved = None
        proposal = advisory.maintain(previous, resolved)
        if resolved is None:
            from build_files.inputs import excluded
            p.require(proposal["base"] == previous["base"] and excluded(proposal) > excluded(previous),
                      "resolver unavailable without a new quarantine")
    proposal = parse(encode(proposal))
    advisory.verify(proposal)
    p.upstream(proposal["base"])
    if head and stored == proposal and p.ENV.get("MERGE_APPROVED") != "true":
        print("Package snapshot unchanged")
        return
    p.output(proposal=base64.b64encode(encode(proposal).encode()).decode(), previous=head or "initial")


def check_scope(previous, proposal):
    """The writer independently restricts edits even if the resolver misbehaves."""
    def group_data(lock, group):
        flags = {flag for flag in FLAGS if group in lock.get(flag, [])}
        packages = {name: sha for name, sha in lock["rpms"].items() if NEVRA.fullmatch(name)[1] in GROUPS[group]}
        return flags, packages

    if editing():
        remove = p.ENV.get("REMOVE_PACKAGES", "")
        selected = {name.strip() for name in (remove or p.ENV["RESTORE_PACKAGES"]).split(",")}
        protected = GROUPS.keys() - selected
        for group in selected:
            flags, _ = group_data(proposal, group)
            desired = {"omit"} if remove else set() if p.ENV["RESTORE_SNAPSHOT"] == "latest" else {"hold"}
            p.require(flags == desired, "edit differs from request")
    else:
        # The advisory check can move an unsafe held group to permanent
        # omission. The writer must never silently release or add a hold.
        held = set(previous.get("hold", []))
        protected = set(proposal.get("hold", []))
        p.require(protected <= held and set(proposal.get("omit", [])) ==
                  set(previous.get("omit", [])) | (held - protected), "owner policy changed")
    for group in protected:
        p.require(group_data(previous, group) == group_data(proposal, group), "unrequested package edit")


def advance():
    validate_request()
    if p.ENV.get("FROM_MAIN"):
        publish()
        return
    previous_sha = p.ENV["PREVIOUS"]
    parent = "" if previous_sha == "initial" else history.revision(previous_sha)
    p.require(history.tip() == parent, "package branch changed")
    main = parse(LOCK.read_text())
    previous = history.read_commit(parent) if parent else main
    policy = dx.state(parent)
    raw = base64.b64decode(p.ENV["PROPOSAL"], validate=True).decode()
    proposal = parse(raw)
    p.require(proposal["mergerfs"] == main["mergerfs"], "unexpected mergerfs change")
    p.require(proposal["fedora"] == previous["fedora"], "incompatible Fedora change")
    if dx.action() == "rollback":
        expected, policy = dx.rollback(parent, previous, policy)
        p.require(expected == proposal, "rollback differs from selected lock")
    else:
        p.require(not policy.held or editing() or dx.action() == "resume", "DX hold active")
        if dx.action() == "resume" or proposal["base"] != previous["base"]:
            expected = dx.next_base(parent, previous, policy, editing=editing())
            p.require(proposal["base"] == expected, "stale DX input")
        if dx.action() == "resume":
            policy = policy._replace(held=False)
        check_scope(previous, proposal)
    p.require(proposal["base"] not in policy.rejected, "rejected base")
    p.upstream(proposal["base"])
    if not parent or proposal != previous:
        # An orphan root and one linear history. Never copy the main tree.
        tree = api("git/trees", {"tree": [{"path": str(LOCK), "type": "blob", "mode": "100644",
                                          "content": raw}]})["sha"]
        sha = api("git/commits", {"tree": tree, "parents": [parent] if parent else [],
                                  "message": dx.message(policy)})["sha"]
        p.require(history.read_commit(sha, parent=parent) == proposal and dx.state(sha) == policy,
                  "commit verification failed")
        if dx.action() != "rollback" and proposal["base"] != previous["base"]:
            p.require(p.upstream("stable") == proposal["base"], "upstream advanced")
        p.main_head()
        p.require(history.tip() == parent, "stale package branch")
        if parent:
            api("git/refs/heads/" + history.BRANCH, {"sha": sha, "force": False}, method="PATCH")
        else:
            api("git/refs", {"ref": "refs/heads/" + history.BRANCH, "sha": sha})
        p.require(history.tip() == sha, "check package head")
        with open(p.ENV["GITHUB_STEP_SUMMARY"], "a") as report:
            print(f"Verified package snapshot `{sha}`, lock `{p.digest(raw.encode())}`, "
                  f"DX `{proposal['base']}`, hold `{policy.held}`.", file=report)
    if (not editing() and proposal != main and p.ENV.get("MERGE_APPROVED") == "true"
            and p.ENV.get("GITHUB_EVENT_NAME") == "workflow_dispatch"):
        publish()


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


def report(stage, error):
    if isinstance(error, p.RequirementError):
        return (f"Input proposal {stage} rejected: {error}. "
                "Inspect main and PR state before retrying.")
    return (f"Input proposal {stage} failed ({type(error).__name__}). "
            "Inspect main and PR state before retrying.")


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) == 2 else ""
    stage = command if command in ("resolve", "publish") else "unknown"
    try:
        p.require(stage != "unknown", "unexpected mode")
        authorize()
        {"resolve": resolve, "publish": advance}[stage]()
    except Exception as error:
        sys.exit(report(stage, error))
