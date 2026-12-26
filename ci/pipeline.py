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
import urllib.error
import urllib.parse
import urllib.request

REPO = "tusx/bazzite-dx-tusx"
IMAGE = "ghcr.io/" + REPO
BASE = "ghcr.io/ublue-os/bazzite-dx"
MAIN = "refs/heads/main"
WORKFLOW = REPO + "/.github/workflows/image.yml"
MEDIA = "application/vnd.oci.image.manifest.v1+json"
ENV = os.environ
SIGNER = ENV.pop("COSIGN_PRIVATE_KEY", "")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def checked(value):
    require(re.fullmatch("sha256:[0-9a-f]{64}", value), "invalid digest")
    return value


def guard(e):
    require(e["GITHUB_REPOSITORY"] == REPO and e["GITHUB_REF"] == MAIN and
            e["RUNNER_ENVIRONMENT"] == "github-hosted" and e["VISIBILITY"] == "public"
            and e["RUNNER_ARCH"] == "X64" and e["GITHUB_ACTIONS"] == "true", "runner or repository")
    require(re.fullmatch(r"[0-9a-f]{40}([0-9a-f]{24})?", e["GITHUB_SHA"]), "revision")
    require(e.get("ZERO_SPEND_CONFIRMED") == "true", "zero-spend setup required")


def fetch(request):
    with urllib.request.urlopen(request, timeout=90) as response:
        return response.read()


def registry(image, ref, body=None):
    name = image.removeprefix("ghcr.io/")
    scope = "pull" if body is None else "pull,push"
    query = urllib.parse.urlencode(dict(service="ghcr.io", scope=f"repository:{name}:{scope}"))
    auth = urllib.request.Request("https://ghcr.io/token?" + query)
    if image == IMAGE and ENV.get("GH_TOKEN"):
        import base64
        login = ENV["GITHUB_ACTOR"] + ":" + ENV["GH_TOKEN"]
        auth.add_header("Authorization", "Basic " + base64.b64encode(login.encode()).decode())
    token = json.loads(fetch(auth))["token"]
    request = urllib.request.Request(f"https://ghcr.io/v2/{name}/manifests/{ref}",
                                     data=body, method="GET" if body is None else "PUT",
                                     headers={"Authorization": "Bearer " + token,
                                              "Accept": MEDIA, "Content-Type": MEDIA})
    try:
        return fetch(request)
    except urllib.error.HTTPError as error:
        if error.code == 404 and ref == "stable" and image == IMAGE and body is None:
            errors = json.loads(error.read()).get("errors", [])
            if errors and errors[0].get("code") in ("MANIFEST_UNKNOWN", "NAME_UNKNOWN"):
                return None
        raise


def verify(image, sha, key, claims=None):
    arguments = ["cosign", "verify", "--new-bundle-format=false", "--key", key]
    for name, value in (claims or {}).items():
        arguments.extend(["-a", name + "=" + value])
    result = json.loads(subprocess.check_output(arguments + [image + "@" + checked(sha)]))
    require(any(item["critical"]["identity"]["docker-reference"] == image and
                item["critical"]["image"]["docker-manifest-digest"] == sha
                for item in result), "identity mismatch")


def upstream():
    data = registry(BASE, "stable")
    sha = digest(data)
    verify(BASE, sha, "upstream.pub")
    manifest = json.loads(data)
    require(manifest.get("mediaType", MEDIA) == MEDIA and manifest["layers"] and
            manifest["config"]["mediaType"] == "application/vnd.oci.image.config.v1+json",
            "unsupported base manifest")
    print("Verified base", sha, "compressed bytes", sum(x["size"] for x in manifest["layers"]))
    return sha


def prior():
    data = registry(IMAGE, "stable")
    if data is None:
        require(ENV["GITHUB_EVENT_NAME"] == "workflow_dispatch" and
                ENV.get("BOOTSTRAP") == "true", "first release requires explicit bootstrap")
        return ""
    sha = digest(data)
    verify(IMAGE, sha, "release.pub")
    return sha


def claims():
    return {"base": checked(ENV["BASE_SHA"]), "revision": ENV["GITHUB_SHA"]}


def current(labels, base, revision):
    return (labels.get("org.opencontainers.image.base.digest") == base and
            labels.get("org.opencontainers.image.revision") == revision)


def output(**values):
    with open(ENV["GITHUB_OUTPUT"], "a") as stream:
        for name, value in values.items():
            print(f"{name}={value}", file=stream)


def plan():
    base, old = upstream(), prior()
    if old:
        config = json.loads(subprocess.check_output(
            ["skopeo", "inspect", "--config", "docker://" + IMAGE + "@" + old]))
        if current(config["config"]["Labels"], base, ENV["GITHUB_SHA"]):
            verify(IMAGE, old, "release.pub", {"base": base, "revision": ENV["GITHUB_SHA"]})
            print("Signed stable has identical inputs")
            output(changed="false")
            return
    output(changed="true", base=base, old=old)


def candidate():
    return IMAGE + "@" + checked(ENV["CANDIDATE"])


def provenance():
    subprocess.run(["gh", "attestation", "verify", "oci://" + candidate(), "--repo", REPO,
                    "--signer-workflow", WORKFLOW, "--source-digest", ENV["GITHUB_SHA"],
                    "--source-ref", MAIN, "--deny-self-hosted-runners"], check=True)


def sign(key):
    args = ["cosign", "sign", "-y", "--key", "env://COSIGN_PRIVATE_KEY",
            "--new-bundle-format=false", "--use-signing-config=false"]
    for name, value in claims().items():
        args.extend(["-a", name + "=" + value])
    require(SIGNER, "signing is not provisioned")
    subprocess.run(args + [candidate()], check=True, env={**ENV, "COSIGN_PRIVATE_KEY": SIGNER})
    verify(IMAGE, ENV["CANDIDATE"], key, claims())


def validate():
    provenance()
    verify(IMAGE, ENV["CANDIDATE"], "test.pub", claims())
    require(ENV["CANDIDATE"] != (ENV["OLD"] or ENV["BASE_SHA"]), "rollback must differ")


def freshness():
    require(ENV["OLD"] == prior() and ENV["BASE_SHA"] == upstream(), "stale inputs")
    head = json.loads(fetch("https://api.github.com/repos/" + REPO + "/branches/main"))
    require(head["commit"]["sha"] == ENV["GITHUB_SHA"], "source changed")


def promote():
    require(ENV.get("PROMOTE_STABLE") == "enabled", "release disabled")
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


if __name__ == "__main__":
    guard(ENV)
    command = sys.argv[1]
    if command == "guard":
        print("Public hosted runner gate passed")
    elif command == "plan":
        plan()
    elif command == "sign-test":
        provenance()
        sign("test.pub")
    elif command == "validate":
        validate()
        freshness()
    elif command == "promote":
        promote()
    elif command == "build":
        require(upstream() == ENV["BASE_SHA"], "base changed")
        require(shutil.disk_usage("/var/lib").free >= 32 * 1024**3, "need 32 GiB")
    else:
        raise ValueError("unknown command")
