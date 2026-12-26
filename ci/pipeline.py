# SPDX-License-Identifier: GPL-3.0-only
"""Small, digest-only control plane. Never print registry or signing credentials."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

REPO = "tusx/bazzite-dx-tusx"
IMAGE = "ghcr.io/" + REPO
BASE = "ghcr.io/ublue-os/bazzite-dx"
MAIN = "refs/heads/main"
WORKFLOW = REPO + "/.github/workflows/image.yml"
MEDIA = "application/vnd.oci.image.manifest.v1+json"
REVISION = re.compile(r"[0-9a-f]{40}([0-9a-f]{24})?")
DIGEST = re.compile("sha256:[0-9a-f]{64}")
# Exact exceptions shared with the push filter. Every other path counts.
NON_BUILD_PATHS = {b".github/CODEOWNERS", b"README.md"}
ENV = os.environ
SIGNER = ENV.pop("COSIGN_PRIVATE_KEY", "")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def checked(value):
    require(DIGEST.fullmatch(value), "invalid digest")
    return value


def guard(e):
    require(e["GITHUB_REPOSITORY"] == REPO and e["GITHUB_REF"] == MAIN and
            e["RUNNER_ENVIRONMENT"] == "github-hosted" and e["VISIBILITY"] == "public"
            and e["RUNNER_ARCH"] == "X64" and e["GITHUB_ACTIONS"] == "true", "runner or repository")
    require(REVISION.fullmatch(e["GITHUB_SHA"]), "revision")
    require(e.get("ZERO_SPEND_CONFIRMED") == "true", "zero-spend setup required")


def fetch(request):
    with urllib.request.urlopen(request, timeout=90) as response:
        return response.read()


def registry(image, ref, body=None, *, anonymous=False, if_match=None):
    name = image.removeprefix("ghcr.io/")
    scope = "pull" if body is None else "pull,push"
    query = urllib.parse.urlencode(dict(service="ghcr.io", scope=f"repository:{name}:{scope}"))
    auth = urllib.request.Request("https://ghcr.io/token?" + query)
    if not anonymous and image == IMAGE and ENV.get("GH_TOKEN"):
        import base64
        login = ENV["GITHUB_ACTOR"] + ":" + ENV["GH_TOKEN"]
        auth.add_header("Authorization", "Basic " + base64.b64encode(login.encode()).decode())
    token = json.loads(fetch(auth))["token"]
    request = urllib.request.Request(f"https://ghcr.io/v2/{name}/manifests/{ref}",
                                     data=body, method="GET" if body is None else "PUT",
                                     headers={"Authorization": "Bearer " + token,
                                              "Accept": MEDIA, "Content-Type": MEDIA})
    if body is not None:
        require(image == IMAGE and ref == "stable" and digest(body) == checked(ENV["CANDIDATE"]),
                "unexpected manifest write")
        if if_match is not None:
            require(checked(if_match) == ENV["OLD"], "wrong precondition")
            request.add_header("If-Match", f'"{if_match}"')
        if not ENV["OLD"]:
            require(bootstrap(), "bootstrap required")
            request.add_header("If-None-Match", "*")
    try:
        return fetch(request)
    except urllib.error.HTTPError as error:
        if error.code == 404 and ref == "stable" and image == IMAGE and body is None:
            errors = json.loads(error.read()).get("errors", [])
            if len(errors) == 1 and errors[0].get("code") == "MANIFEST_UNKNOWN":
                return None
        raise


def verify(image, sha, key, claims=None):
    arguments = ["cosign", "verify", "--new-bundle-format=false", "--key", key]
    for name, value in (claims or {}).items():
        arguments.extend(["-a", name + "=" + value])
    result = json.loads(subprocess.check_output(arguments + [image + "@" + checked(sha)],
                                               stderr=subprocess.DEVNULL))
    require(any(item["critical"]["identity"]["docker-reference"] == image and
                item["critical"]["image"]["docker-manifest-digest"] == sha
                for item in result), "identity mismatch")


def upstream(ref=None):
    if ref is None:
        # Release jobs never resolve a moving tag. Recheck the merged lock each time.
        from build_files.inputs import LOCK, parse
        ref = parse(LOCK.read_text())["base"]
    data = registry(BASE, ref)
    sha = digest(data)
    require(ref == "stable" or checked(ref) == sha, "locked base mismatch")
    verify(BASE, sha, "upstream.pub")
    manifest = json.loads(data)
    require(manifest.get("mediaType", MEDIA) == MEDIA and manifest["layers"] and
            manifest["config"]["mediaType"] == "application/vnd.oci.image.config.v1+json",
            "unsupported base manifest")
    print("Verified base", sha, "compressed bytes", sum(x["size"] for x in manifest["layers"]))
    return sha


def bootstrap():
    return ENV.get("GITHUB_EVENT_NAME") == "workflow_dispatch" and ENV.get("BOOTSTRAP") == "true"


def prior(*, planning=False):
    try:
        data = registry(IMAGE, "stable")
    except urllib.error.HTTPError as error:
        # A registry can deny token issuance before the first package exists.
        # Only an isolated test tag may be uploaded on this provisional path.
        if not (planning and bootstrap() and error.code in (401, 403, 404)):
            raise
        print("::notice::Bootstrap lookup inconclusive. Only a unique test tag may be created.")
        return ""
    if data is None:
        require(bootstrap(), "first release requires explicit bootstrap")
        return ""
    require(not bootstrap(), "stable already exists, stop bootstrap")
    sha = digest(data)
    verify(IMAGE, sha, "release.pub")
    return sha


def claims():
    return {"base": checked(ENV["BASE_SHA"]), "revision": ENV["GITHUB_SHA"]}


def same_inputs(released, head):
    """Compare committed trees, including file modes and both sides of renames."""
    if released == head:
        return True

    def git(*args):
        return subprocess.check_output(["git", "--no-replace-objects", *args],
                                       stderr=subprocess.DEVNULL, timeout=45)

    try:
        # Checkout is shallow. Fetch only the already authenticated commit,
        # without updating refs or checking out old code.
        git("fetch", "--quiet", "--depth=1", "--no-tags", "--no-write-fetch-head",
            "https://github.com/" + REPO + ".git", released)
        if git("cat-file", "-t", released).strip() != b"commit":
            return False
        changed = git("diff-tree", "-r", "--no-commit-id", "--name-only", "-z",
                      "--no-renames", "--ignore-submodules=none", released, head, "--")
    except (subprocess.SubprocessError, OSError):
        print("Released tree unavailable, requesting full validation")
        return False
    return all(path in NON_BUILD_PATHS for path in changed.split(b"\0") if path)


def current(old, labels, base, head):
    released = labels.get("org.opencontainers.image.revision")
    previous_base = labels.get("org.opencontainers.image.base.digest")
    if not (isinstance(released, str) and len(released) == len(head)
            and REVISION.fullmatch(released)
            and isinstance(previous_base, str) and DIGEST.fullmatch(previous_base)):
        print("Incomplete release labels, requesting full validation")
        return False
    # Bind both labels to the same signed stable digest before using either.
    verify(IMAGE, old, "release.pub", {"base": previous_base, "revision": released})
    return previous_base == base and same_inputs(released, head)


def space():
    free = min(shutil.disk_usage(path).free for path in ("/var/lib", ENV["RUNNER_TEMP"], "."))
    print("Minimum free runner bytes before cleanup", free)
    output(cleanup="true" if free < 80 * 1024**3 else "false")


def output(**values):
    with open(ENV["GITHUB_OUTPUT"], "a") as stream:
        for name, value in values.items():
            print(f"{name}={value}", file=stream)


def authorize_build(*, publish=False):
    # Expression equality ignores case. Require the exact opt-in here too.
    event = ENV.get("GITHUB_EVENT_NAME")
    if event == "workflow_dispatch":
        require(ENV.get("GITHUB_ACTOR") == ENV.get("GITHUB_TRIGGERING_ACTOR") == "tusx"
                and ENV.get("CAPACITY_ONLY") == "false", "owner build dispatch required")
        if publish:
            require(ENV.get("ALLOW_RELEASE") == "true", "manual publication not authorized")
    else:
        require(event in ("push", "schedule") and ENV.get("AUTO_FOLLOW") == "enabled"
                and ENV.get("PROMOTE_STABLE", "").lower() != "paused"
                and (ENV.get("GITHUB_RUN_ATTEMPT") == "1" or ENV.get("GITHUB_TRIGGERING_ACTOR") == "tusx"),
                "automatic builds disabled or unauthorized rerun")


def plan():
    authorize_build()
    base, old = upstream(), prior(planning=True)
    if old:
        config = json.loads(subprocess.check_output(
            ["skopeo", "inspect", "--config", "docker://" + IMAGE + "@" + old]))
        labels = config["config"].get("Labels") or {}
        if current(old, labels, base, ENV["GITHUB_SHA"]):
            print("Signed stable has identical build inputs at", labels["org.opencontainers.image.revision"])
            output(changed="false")
            return
    output(changed="true", base=base, old=old)


def candidate():
    return IMAGE + "@" + checked(ENV["CANDIDATE"])


def public_candidate():
    sha = checked(ENV["CANDIDATE"])
    data = registry(IMAGE, sha, anonymous=True)
    require(digest(data) == sha and json.loads(data)["mediaType"] == MEDIA,
            "anonymous candidate mismatch")


def public_gate():
    for attempt in range(41):
        try:
            public_candidate()
            break
        except urllib.error.HTTPError as error:
            if error.code not in (401, 403, 404, 429, 502, 503, 504):
                raise
            if not attempt:
                message = ("Anonymous GHCR read unavailable. Check package visibility now. "
                           "Waiting up to 20 minutes. Retry failed jobs after making it public.")
                print("::warning::" + message, flush=True)
                with open(ENV["GITHUB_STEP_SUMMARY"], "a") as report:
                    print(message, file=report)
            require(attempt < 40, "anonymous GHCR pull still unavailable")
            time.sleep(30)
    if bootstrap():
        require(registry(IMAGE, "stable", anonymous=True) is None, "stable exists, stop bootstrap")
    print("Verified anonymous candidate manifest", checked(ENV["CANDIDATE"]))


def provenance():
    verify_provenance(ENV["CANDIDATE"], ENV["GITHUB_SHA"])


def verify_provenance(sha, revision):
    subprocess.run(["gh", "attestation", "verify", "oci://" + IMAGE + "@" + checked(sha), "--repo", REPO,
                    "--signer-workflow", WORKFLOW, "--source-digest", revision,
                    "--source-ref", MAIN, "--deny-self-hosted-runners",
                    "--predicate-type", "https://slsa.dev/provenance/v1"], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("Verified GitHub build provenance for the source revision")


def sign(key):
    args = ["cosign", "sign", "-y", "--key", "env://COSIGN_PRIVATE_KEY",
            "--new-bundle-format=false", "--use-signing-config=false",
            "--registry-referrers-mode=legacy", "--tlog-upload=true"]
    for name, value in claims().items():
        args.extend(["-a", name + "=" + value])
    require(SIGNER, "signing is not provisioned")
    subprocess.run(args + [candidate()], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                   env={**ENV, "COSIGN_PRIVATE_KEY": SIGNER, "COSIGN_PASSWORD": ""})
    verify(IMAGE, ENV["CANDIDATE"], key, claims())
    attachment = "sha256-" + checked(ENV["CANDIDATE"]).split(":")[1] + ".sig"
    manifest = json.loads(registry(IMAGE, attachment, anonymous=True))
    require(any(layer.get("mediaType") == "application/vnd.dev.cosign.simplesigning.v1+json"
                for layer in manifest["layers"]), "legacy signature attachment missing")
    print("Verified signature and anonymous legacy attachment", key)


def validate():
    provenance()
    verify(IMAGE, ENV["CANDIDATE"], "test.pub", claims())
    require(ENV["CANDIDATE"] != (ENV["OLD"] or ENV["BASE_SHA"]), "rollback must differ")


def main_head():
    head = json.loads(fetch("https://api.github.com/repos/" + REPO + "/branches/main"))
    require(head["commit"]["sha"] == ENV["GITHUB_SHA"], "source changed")


def freshness():
    require(ENV["BASE_SHA"] == upstream(), "upstream changed")
    main_head()
    public_candidate()
    if not ENV["OLD"]:
        require(bootstrap() and registry(IMAGE, "stable", anonymous=True) is None,
                "stable exists or bootstrap not authorized")
    require(ENV["OLD"] == prior(), "prior changed")


def promote():
    require(ENV.get("PROMOTE_STABLE") == "enabled", "release disabled")
    authorize_build(publish=True)
    require(ENV["PROOF"] == ENV["CANDIDATE"] and
            ENV["ROLLBACK"] == (ENV["OLD"] or ENV["BASE_SHA"]), "missing VM results")
    validate()
    freshness()
    data = registry(IMAGE, checked(ENV["CANDIDATE"]))
    require(digest(data) == ENV["CANDIDATE"], "manifest changed")
    sign("release.pub")
    freshness()
    registry(IMAGE, "stable", data)
    require(digest(registry(IMAGE, "stable")) == ENV["CANDIDATE"], "tag mismatch")
    verify(IMAGE, ENV["CANDIDATE"], "release.pub", claims())


def main():
    guard(ENV)
    command = sys.argv[1]
    if command in ("build", "public-gate", "sign-test", "validate"):
        authorize_build()
    if command == "guard":
        print("Public hosted runner gate passed")
    elif command == "space":
        space()
    elif command == "plan":
        plan()
    elif command == "public-gate":
        public_gate()
    elif command == "sign-test":
        provenance()
        sign("test.pub")
    elif command == "validate":
        validate()
        freshness()
    elif command == "promote":
        promote()
    elif command == "build":
        main_head()
        require(upstream() == ENV["BASE_SHA"], "base changed")
        require(shutil.disk_usage("/var/lib").free >= 32 * 1024**3, "need 32 GiB")
    else:
        raise ValueError("unknown command")


if __name__ == "__main__":
    try:
        main()
    except urllib.error.HTTPError as error:
        sys.exit(f"Registry or GitHub API denied the request (HTTP {error.code}). Check package access.")
    except subprocess.CalledProcessError as error:
        tool = error.cmd[0]
        sys.exit(f"{tool} failed during {sys.argv[1]} (exit {error.returncode}). Check provenance or signing setup.")
