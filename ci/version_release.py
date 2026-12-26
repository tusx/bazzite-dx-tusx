# SPDX-License-Identifier: GPL-3.0-only
"""Give a verified production image a GitHub release. Never move an OS channel."""
import json
from pathlib import Path
import re
import subprocess
import sys

import pipeline as p
import snapshots
import dx
from build_files.inputs import encode

TAG = re.compile(r"v([1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
KINDS = {"auto", "tusx", "upstream", "patch", "rollback", "security"}
JOBS = {"plan", "build", "public-pull", "sign-test", "vm", "promote"}
WORKFLOW = p.REPO + "/.github/workflows/version-release.yml@" + p.MAIN


def authorize(mode):
    e = p.ENV
    p.guard(e)
    p.require(e["GITHUB_REF_PROTECTED"] == "true" and e["GITHUB_EVENT_NAME"] == "workflow_dispatch" and e["GITHUB_WORKFLOW_REF"] == WORKFLOW
              and e["GITHUB_ACTOR"] == e["GITHUB_TRIGGERING_ACTOR"] == "tusx"
              and e["PROMOTE_STABLE"] == "enabled" and mode in ("verify", "publish"), "owner on main only")
    p.require(e["RELEASE_KIND"] in KINDS and re.fullmatch("[1-9][0-9]{0,19}", e["BUILD_RUN"]), "bad input")
    p.require(e["RELEASE_KIND"] != "security" or e.get("SECURITY_CHANNEL") == "enabled", "security off")
    p.checked(e["IMAGE_DIGEST"])
    p.require((mode == "verify" and not e["PUBLISH_VERSION"]) or TAG.fullmatch(e["PUBLISH_VERSION"]),
              "exact version required")


def pages(endpoint):
    data = subprocess.check_output(["gh", "api", "--paginate", "--slurp",
                                    f"repos/{p.REPO}/{endpoint}?per_page=100"], stderr=subprocess.DEVNULL)
    return [item for page in json.loads(data) for item in page]


def history():
    tags = {t["name"]: t["commit"]["sha"] for t in pages("tags") if TAG.fullmatch(t["name"])}
    releases = {}
    for row in pages("releases"):
        tag = row["tag_name"]
        if not TAG.fullmatch(tag):
            continue
        p.require(tag in tags and tag not in releases and row["author"]["login"] == snapshots.BOT
                  and not row["draft"] and not row["prerelease"], "unexpected release or pending tag")
        match = re.search(r"^<!-- tusx-release (.+) -->$", row["body"].replace("\r\n", "\n"), re.MULTILINE)
        p.require(match, "release evidence missing")
        record = json.loads(match[1])
        p.require(record["revision"] == tags[tag] and record["version"] == tag
                  and record["channel"] in ("stable", "security"), "inconsistent release")
        p.checked(record["digest"])
        p.checked(record["base"])
        releases[tag] = record
    p.require(tags.keys() == releases.keys(), "unmatched release tag")
    records = sorted(releases.values(), key=lambda r: numbers(r["version"]))
    if records:
        p.require(records[0]["version"] == "v1.0.0" and records[0]["channel"] == "stable",
                  "unexpected initial release")
    return records


def numbers(tag):
    match = TAG.fullmatch(tag)
    p.require(match, "invalid version")
    return tuple(map(int, match.groups()))


def next_version(releases, kind, base):
    p.require(kind in KINDS, "invalid release kind")
    if not releases:
        p.require(kind in ("auto", "tusx"), "first release must be stable")
        return "v1.0.0"
    major, minor, patch = numbers(releases[-1]["version"])
    previous = next(r for r in reversed(releases) if r["channel"] == "stable")
    changed = previous["base"] != base
    if kind == "tusx":
        return f"v{major + 1}.0.0"
    if kind == "upstream" or (kind == "auto" and changed):
        p.require(changed, "upstream digest unchanged")
        return f"v{major}.{minor + 1}.0"
    p.require(kind != "patch" or not changed, "use upstream or rollback for a changed base")
    return f"v{major}.{minor}.{patch + 1}"


def successful_run(run_id):
    path = "actions/runs/" + run_id
    run = snapshots.api(path)
    attempt = run["run_attempt"]
    p.require(str(run["id"]) == run_id and run["path"] == ".github/workflows/image.yml"
              and run["head_branch"] == "main" and run["repository"]["full_name"] == p.REPO
              and run["head_repository"]["full_name"] == p.REPO
              and run["event"] in ("workflow_dispatch", "push", "schedule")
              and run["status"] == "completed" and run["conclusion"] == "success"
              and type(attempt) is int and attempt > 0, "expected successful image run on main")
    revision = snapshots.revision(run["head_sha"])
    p.require(p.same_inputs(revision, p.ENV["GITHUB_SHA"]), "image source changed")
    response = snapshots.api(f"{path}/attempts/{attempt}/jobs?per_page=100")
    jobs = response["jobs"]
    p.require(len(jobs) == response["total_count"], "truncated job evidence")
    for name in JOBS:
        job, = [j for j in jobs if j["name"] == name]
        p.require(job["conclusion"] == "success" and job["run_attempt"] == attempt
                  and job["head_sha"] == revision and str(job["run_id"]) == run_id,
                  "incomplete image or VM test")
    return revision, attempt


def identity(sha, revision, channel):
    data = p.registry(p.IMAGE, sha, anonymous=True)
    p.require(p.digest(data) == sha, "manifest mismatch")
    config = subprocess.check_output(["skopeo", "inspect", "--raw", "--config",
                                      "docker://" + p.IMAGE + "@" + sha], stderr=subprocess.DEVNULL)
    p.require(p.digest(config) == json.loads(data)["config"]["digest"], "config mismatch")
    labels = json.loads(config)["config"]["Labels"]
    result = {k: labels["io.tusx.inputs." + k] for k in ("channel", "snapshot", "lock")}
    p.require(result["channel"] == channel and labels["org.opencontainers.image.revision"] == revision,
              "wrong channel or source")
    p.checked(result["lock"])
    if result["snapshot"] != "main":
        snapshots.revision(result["snapshot"])
    return dict(result, revision=revision, base=p.checked(labels["org.opencontainers.image.base.digest"]))


def verify_direction(releases, record):
    if not releases or record["kind"] in ("tusx", "security"):
        return
    previous = next(r for r in reversed(releases) if r["channel"] == "stable")
    p.verify(p.IMAGE, previous["digest"], "release.pub",
             {"channel": "stable", "revision": previous["revision"], "base": previous["base"]})
    if previous["base"] == record["base"]:
        p.require(record["kind"] != "rollback", "upstream rollback needs a different base")
        return
    # Refuse to classify a downgrade as a fresh upstream release.
    _, lock = snapshots.select(record["snapshot"])
    old, before = dx.metadata(previous["base"], lock["fedora"])
    new, after = dx.metadata(record["base"], lock["fedora"])
    if record["kind"] == "rollback":
        p.require(new < old and after < before, "rollback needs an earlier DX release")
    else:
        p.require(new > old and after > before, "upstream release must advance")


def verify_image(sha, claims):
    import advisory
    p.verify_provenance(sha, claims["revision"])
    for key in ("test.pub", "release.pub"):
        p.verify(p.IMAGE, sha, key, claims)
    selection, lock = snapshots.select(claims["snapshot"])
    p.require(selection == claims["snapshot"] and p.digest(encode(lock).encode()) == claims["lock"]
              and lock["base"] == claims["base"], "wrong package snapshot")
    p.upstream(claims["base"])
    advisory.verify(lock)


def canonical(record):
    return json.dumps(record, sort_keys=True, separators=(",", ":"))


def evidence():
    e = p.ENV
    run, sha, kind = e["BUILD_RUN"], e["IMAGE_DIGEST"], e["RELEASE_KIND"]
    revision, attempt = successful_run(run)
    channel = "security" if kind == "security" else "stable"
    for tag in (f"test-{run}-{attempt}", channel):
        raw = p.registry(p.IMAGE, tag, anonymous=True)
        p.require(raw and p.digest(raw) == sha, "build or published channel digest changed")
    claims = identity(sha, revision, channel)
    releases = history()
    p.require(all(r["digest"] != sha for r in releases), "image already released")
    version = next_version(releases, kind, claims["base"])
    p.require(e["PUBLISH_VERSION"] in ("", version), "preview version changed")
    record = dict(claims, version=version, digest=sha, run=run, attempt=attempt, kind=kind)
    return record, releases


def notes(record):
    return (f"Verified **{record['channel']}** image for x86-64.\n\n"
            f"- Image `{p.IMAGE}@{record['digest']}`\n"
            f"- Bazzite DX base `{record['base']}`\n"
            f"- Source `{record['revision']}`\n"
            f"- Package snapshot `{record['snapshot']}` with lock `{record['lock']}`\n"
            f"- [Build, VM update and rollback](https://github.com/{p.REPO}/actions/runs/{record['run']}"
            f"/attempts/{record['attempt']})\n"
            f"- [Installation and recovery](https://github.com/{p.REPO}/blob/{record['revision']}/README.md)\n")


def execute(mode):
    authorize(mode)
    p.main_head()
    record, releases = evidence()
    proof = p.digest(canonical([record, releases]).encode())
    version = record["version"]
    if mode == "verify":
        verify_image(record["digest"], {k: record[k] for k in ("revision", "channel", "base", "snapshot", "lock")})
        verify_direction(releases, record)
        p.output(proof=proof)
        with Path(p.ENV["GITHUB_STEP_SUMMARY"]).open("a") as summary:
            print(f"## Verified {version}\n\n{notes(record)}", file=summary)
            if not p.ENV["PUBLISH_VERSION"]:
                print(f"Preview only. To publish, repeat with the same inputs and `publish_version={version}`.",
                      file=summary)
        return
    p.require(proof == p.checked(p.ENV["VERIFIED_PROOF"]), "verification stale")
    p.main_head()
    snapshots.select(record["snapshot"])  # Recheck the latest hold before reserving a tag.
    # Reserve a fresh lightweight tag. Never point an existing tag at a different commit.
    ref = "refs/tags/" + version
    result = snapshots.api("git/refs", {"ref": ref, "sha": record["revision"]})
    p.require(result["ref"] == ref and result["object"]["sha"] == record["revision"], "tag mismatch")
    release = snapshots.api("releases", {
        "tag_name": version, "target_commitish": record["revision"], "name": "Bazzite DX TUSX " + version,
        "body": notes(record) + f"\n<!-- tusx-release {canonical(record)} -->",
        "draft": False, "prerelease": False, "make_latest": "true" if record["channel"] == "stable" else "false",
    })
    p.require(release["tag_name"] == version and not release["draft"] and not release["prerelease"]
              and snapshots.api("git/ref/tags/" + version)["object"]["sha"] == record["revision"],
              "inspect release before continuing")
    print("Published", version, record["digest"])


if __name__ == "__main__":
    try:
        execute(sys.argv[1])
    except (ValueError, KeyError, TypeError, StopIteration, subprocess.SubprocessError, OSError) as err:
        sys.exit(f"Release blocked ({type(err).__name__}). Inspect evidence, tags and releases before retrying.")
