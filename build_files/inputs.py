# SPDX-License-Identifier: GPL-3.0-only
"""Strict data-only lock and Fedora package checks shared by resolver and builder."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

LOCK = Path("build_files/inputs.lock.json")
SHA = r"[0-9a-f]{64}"
NEVRA = re.compile(r"([a-zA-Z0-9][a-zA-Z0-9+_.-]*)-[0-9]+:([a-zA-Z0-9+_.~^-]+\.(?:x86_64|noarch))")
REQUESTED = {"nodejs", "nodejs-npm", "syncthing"}
# Only these independently removable additions may enter a package snapshot.
GROUPS = {
    "nodejs": {"nodejs", "nodejs-npm", "nodejs22", "nodejs22-libs", "nodejs22-npm"},
    "syncthing": {"syncthing"},
    "mergerfs": set(),
}
FLAGS = {"omit", "quarantine", "hold"}


def excluded(lock):
    return set(lock.get("omit", [])) | set(lock.get("quarantine", []))


FORMAT = r"%{NAME}-%{EPOCHNUM}:%{VERSION}-%{RELEASE}.%{ARCH}\n"


def check(ok):
    if not ok:
        raise ValueError("Invalid or changed image inputs")


def encode(lock):
    return json.dumps(lock, sort_keys=True, indent=2) + "\n"


def parse(raw):
    check(isinstance(raw, str) and len(raw) <= 32768)
    lock = json.loads(raw)
    check(isinstance(lock, dict) and raw == encode(lock) and set(lock) - FLAGS == {"base", "fedora", "mergerfs", "rpms"})
    flags = set()
    for key in FLAGS & lock.keys():
        entries = lock[key]
        check(isinstance(entries, list) and entries and all(isinstance(v, str) for v in entries))
        check(entries == sorted(set(entries)) and set(entries) <= GROUPS.keys() - flags)
        flags.update(entries)
    check(re.fullmatch("sha256:" + SHA, lock["base"]) and re.fullmatch(r"[0-9]{2}", lock["fedora"]))
    fs = lock["mergerfs"]
    check(isinstance(fs, dict) and set(fs) == {"archive", "license", "version"} and
          re.fullmatch(r"[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}", fs["version"]) and
          all(re.fullmatch(SHA, fs[k]) for k in ("archive", "license")))
    rpms = lock["rpms"]
    check(isinstance(rpms, dict) and len(rpms) <= 96)
    names = set()
    for nevra, sha in rpms.items():
        match = NEVRA.fullmatch(nevra)
        check(len(nevra) <= 200 and match and re.fullmatch(SHA, sha))
        check(match[1] not in names and nevra.endswith(
            ".noarch" if match[1] == "nodejs22-npm" else ".x86_64"))
        names.add(match[1])
    check(names == set().union(*(GROUPS[k] for k in GROUPS.keys() - excluded(lock))))
    return lock


def checksum(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def filename(nevra):
    name, version = NEVRA.fullmatch(nevra).groups()
    return f"{name}-{version}.rpm"


def query(*args):
    return subprocess.check_output(["rpm", *args], text=True).splitlines()


def inspect_rpms(directory, release):
    files = sorted(directory.glob("*.rpm"))
    check(files and all(f.is_file() and not f.is_symlink() for f in files))
    # Trust only the distribution key supplied by the verified DX base.
    with tempfile.TemporaryDirectory() as db:
        keys = ["rpmkeys", "--dbpath", db, "--define", "_keyring rpmdb",
                "--define", "_pkgverify_level all"]
        subprocess.run(keys + ["--import", f"/usr/share/pki/rpm-gpg/RPM-GPG-KEY-fedora-{release}-primary"],
                       check=True, stdout=subprocess.DEVNULL)
        subprocess.run(keys + ["--checksig", *files], check=True, stdout=subprocess.DEVNULL)
    result = {}
    for path in files:
        nevra, = query("-qp", "--qf", FORMAT, path)
        check(NEVRA.fullmatch(nevra) and filename(nevra) == path.name and nevra not in result)
        result[nevra] = checksum(path)
    return result


def resolve(release):
    # Store the transaction and all dependencies without installing anything.
    with tempfile.TemporaryDirectory() as work:
        subprocess.run(["dnf5", "-y", "--repo=fedora", "--repo=updates", "--setopt=gpgcheck=1",
                        "--setopt=install_weak_deps=False", "install", "--store=" + work,
                        *sorted(REQUESTED)], check=True, stdout=subprocess.DEVNULL)
        print(json.dumps({"fedora": release, "rpms": inspect_rpms(Path(work) / "packages", release)}))


def install(root, release):
    lock = parse((root / LOCK.name).read_text())
    rpms = lock["rpms"]
    directory = root / "rpms"
    check(release == lock["fedora"])
    if not rpms:
        check(not list(directory.glob("*.rpm")))
        return
    check(inspect_rpms(directory, release) == rpms)
    before = set(query("-qa", "--qf", FORMAT))
    subprocess.run(["dnf5", "-y", "--disable-repo=*", "--setopt=localpkg_gpgcheck=1",
                    "--setopt=install_weak_deps=False", "install", *sorted(directory.glob("*.rpm"))],
                   check=True)
    # Never accept removals, implicit upgrades, or unreviewed extra dependencies.
    after = set(query("-qa", "--qf", FORMAT))
    check(not (before - after) and after - before == set(rpms))


def download(target, expected, urls):
    for url in urls:
        status = subprocess.run(["curl", "--proto", "=https", "--proto-redir", "=https",
                                 "--retry", "2", "--max-time", "150", "--max-filesize", "536870912",
                                 "-fsSL", url, "-o", target], stderr=subprocess.DEVNULL)
        if status.returncode == 0:
            check(checksum(target) == expected)
            return
    raise ValueError("Locked input unavailable. Review a new lock or use a retained release.")


def fetch(root, base):
    lock = parse((root / LOCK.name).read_text())
    check(lock["base"] == base)
    if "mergerfs" not in excluded(lock):
        fs = lock["mergerfs"]
        version = fs["version"]
        download(root / "mergerfs.tar.gz", fs["archive"], [
            f"https://github.com/trapexit/mergerfs/releases/download/{version}/mergerfs-{version}-static-linux_amd64.tar.gz"])
        download(root / "mergerfs.LICENSE", fs["license"], [
            f"https://raw.githubusercontent.com/trapexit/mergerfs/{version}/LICENSE"])
    out = root / "rpms"
    out.mkdir()
    version = lock["fedora"]
    paths = (f"updates/{version}/Everything/x86_64", f"releases/{version}/Everything/x86_64/os")
    for nevra, sha in lock["rpms"].items():
        name = filename(nevra)
        download(out / name, sha, [
            f"https://{host}.fedoraproject.org/pub/fedora/linux/{path}/Packages/{name[0].lower()}/{name}"
            for path in paths for host in ("dl", "download")])


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "fetch":
        fetch(Path(sys.argv[2]), sys.argv[3])
        sys.exit(0)
    version, = query("-q", "--qf", "%{VERSION}", "fedora-release-common")
    check(re.fullmatch("[0-9]{2}", version))
    if sys.argv[1:] == ["resolve"]:
        resolve(version)
    else:
        check(sys.argv[1:] == ["install"])
        install(Path("/ctx"), version)
