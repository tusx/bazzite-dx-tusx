# SPDX-License-Identifier: GPL-3.0-only
"""Read-only Fedora security checks and package group selection. Never execute lock contents."""
import hashlib
import json
import re
import subprocess
import tempfile
import time
import xml.etree.ElementTree as ET
from functools import lru_cache
from pathlib import Path

from build_files.inputs import FLAGS, GROUPS, LOCK, NEVRA, SHA, encode, excluded, parse

NAMES = set().union(*GROUPS.values())
BLOCKS = Path("build_files/blocked.json")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def segments(value):
    # rpm-version(7), restricted to the ASCII EVRs accepted by the lock.
    require(re.fullmatch(r"[A-Za-z0-9.+_~^]+", value), "invalid RPM version")
    fields = []
    for token in re.findall(r"~|\^|[0-9]+|[a-zA-Z]+", value):
        if token.isdigit():
            fields.append((4, int(token)))
        elif token.isalpha():
            fields.append((3, token))
        else:
            fields.append((0 if token == "~" else 2,))
    return fields + [(1,)]  # pre-release < end < snapshot < ordinary segment


def evr(epoch, version, release):
    require(re.fullmatch(r"[0-9]+", epoch), "invalid epoch")
    return int(epoch), segments(version), segments(release)


def versions(lock):
    result = {}
    for spec in lock["rpms"]:
        name, epoch_version, release_arch = spec.rsplit("-", 2)
        epoch, version = epoch_version.split(":")
        release, arch = release_arch.rsplit(".", 1)
        result[name, arch] = (evr(epoch, version, release), spec)
    return result


def get(url, limit, expected=None):
    data = subprocess.check_output([
        "curl", "--proto", "=https", "--proto-redir", "=https", "-fsSL",
        "--connect-timeout", "8", "--max-time", "30", "--max-filesize", str(limit), url,
    ], stderr=subprocess.DEVNULL)
    require(0 < len(data) <= limit, "metadata size")
    if expected:
        require(hashlib.sha256(data).hexdigest() == expected, "metadata checksum mismatch")
    return data


def xml(data):
    require(b"<!DOCTYPE" not in data and b"<!ENTITY" not in data, "unexpected XML declarations")
    return ET.fromstring(data)


def updates(release):
    require(re.fullmatch("[0-9]{2}", release), "invalid Fedora release")
    url = "https://mirrors.fedoraproject.org/metalink?repo=updates-released-f" + release + "&arch=x86_64"
    file = xml(get(url, 2 << 20)).find('./{*}files/{*}file[@name="repomd.xml"]')
    stamp = int(file.findtext("{*}timestamp"))
    require(-600 <= time.time() - stamp <= 7 * 86400, "stale Fedora metalink")
    index = file.findtext('{*}verification/{*}hash[@type="sha256"]')
    require(re.fullmatch(SHA, index), "invalid repomd hash")
    urls = [x.text for x in file.findall("./{*}resources/{*}url")
            if x.text.startswith("https://") and x.text.endswith("/repodata/repomd.xml")]
    for mirror in urls[:8]:
        try:
            info = xml(get(mirror, 2 << 20, index)).find('{*}data[@type="updateinfo"]')
            sha = info.findtext('{*}checksum[@type="sha256"]')
            path = info.find("{*}location").get("href")
            require(re.fullmatch(SHA, sha) and path == f"repodata/{sha}-updateinfo.xml.zst",
                    "unexpected updateinfo path")
            size = int(info.findtext("{*}open-size"))
            require(0 < size <= 256 << 20, "updateinfo size")
            payload = get(mirror.rsplit("/", 2)[0] + "/" + path, 32 << 20, sha)
            with tempfile.TemporaryFile() as archive:
                archive.write(payload)
                archive.seek(0)
                with subprocess.Popen(["zstd", "-dc", "-M128MB"], stdin=archive,
                                      stdout=subprocess.PIPE) as proc:
                    data = proc.stdout.read(size + 1)
                    proc.stdout.close()
                    require(proc.wait(timeout=20) == 0 and len(data) == size, "updateinfo unpack")
            require(hashlib.sha256(data).hexdigest() ==
                    info.findtext('{*}open-checksum[@type="sha256"]'), "updateinfo checksum")
            return xml(data)
        except (subprocess.CalledProcessError, ValueError):
            continue
    raise ValueError("Cannot verify current Fedora updateinfo. Keep releases on hold.")


@lru_cache(maxsize=2)
def floors(release):
    root = updates(release)
    require(root.tag == "updates", "unexpected Fedora advisory feed")
    result = {}
    count = 0
    for item in root.findall("update"):
        if item.get("status") != "stable" or (item.get("type") != "security" and
                                               item.find('./references/reference[@type="cve"]') is None):
            continue
        count += 1
        for pkg in item.findall("./pkglist/collection/package"):
            key = pkg.get("name"), pkg.get("arch")
            if key[0] not in NAMES or key[1] not in ("x86_64", "noarch"):
                continue
            ref = item.findtext("id")
            require(re.fullmatch(r"FEDORA-[0-9]{4}-[a-f0-9]+", ref), "invalid advisory id")
            fixed = evr(pkg.get("epoch", "0"), pkg.get("version"), pkg.get("release"))
            if key not in result or fixed > result[key][0]:
                result[key] = (fixed, ref)
    require(count, "empty Fedora security feed")
    print(f"Read {count} Fedora security or CVE updates for F{release}")
    return result


def blocked():
    data = json.loads(BLOCKS.read_text())
    require(isinstance(data, list) and all(isinstance(x, str) and
            (re.fullmatch(SHA, x) or NEVRA.fullmatch(x)) for x in data), "invalid block list")
    return set(data)


def issues(lock):
    parse(encode(lock))
    denied = blocked()
    report = {}
    require(lock["base"][7:] not in denied, "blocked upstream image")
    if "mergerfs" not in excluded(lock) and lock["mergerfs"]["archive"] in denied:
        report["mergerfs"] = "blocked archive"
    minimum = floors(lock["fedora"])
    for key, (current, spec) in versions(lock).items():
        group = next(g for g in GROUPS if key[0] in GROUPS[g])
        if spec in denied or lock["rpms"][spec] in denied:
            report[group] = "blocked RPM"
        elif key in minimum and current < minimum[key][0]:
            report[group] = minimum[key][1]
    return report


def verify(lock):
    report = issues(lock)
    if report:
        print("Blocked by package policy", report)
        raise ValueError("Blocked by package policy")


def compose(target, sources, flags):
    result = {k: v for k, v in target.items() if k not in FLAGS}
    result.update({k: sorted(v) for k, v in flags.items() if v})
    rpms = {}
    for group in GROUPS.keys() - excluded(result):
        src = sources[group]
        require(group not in excluded(src), "selected package is absent")
        if group == "mergerfs":
            result["mergerfs"] = src["mergerfs"]
            continue
        require(src["fedora"] == target["fedora"], "cannot mix Fedora releases")
        rpms.update({k: v for k, v in src["rpms"].items() if NEVRA.fullmatch(k)[1] in GROUPS[group]})
    result["rpms"] = rpms
    return parse(encode(result))


def maintain(previous, resolved):
    """Apply fixes. Retain an unaffected version or quarantine if no safe fix is available."""
    parse(encode(previous))
    target = resolved if resolved is not None else previous
    parse(encode(target))
    require(target["fedora"] == previous["fedora"], "review the Fedora major release first")
    bad = issues(target)
    # A replacement DX base must itself be allowed. A blocked former base
    # can be left behind without weakening the package version comparison.
    old_bad = issues({**previous, "base": target["base"]})
    # An explicit block can affect the newest package even after it was
    # integrated. Only use the owner-reviewed main fallback on this same
    # base if it clears all current floors and the block list.
    fallback = parse(LOCK.read_text())
    flags = {k: set(previous.get(k, [])) for k in FLAGS}
    sources = {}
    old_versions = versions(previous)
    new_versions = versions(target)
    for group in GROUPS.keys() - flags["omit"]:
        if group in flags["hold"]:
            if group in old_bad:
                flags["hold"].remove(group)
                flags["omit"].add(group)
                print("Unsafe held group removed pending owner review", group, old_bad[group])
            else:
                sources[group] = previous
            continue
        if group not in bad and group not in excluded(target):
            for key, (version, spec) in new_versions.items():
                if key[0] not in GROUPS[group] or key not in old_versions:
                    continue
                prior, old_spec = old_versions[key]
                require(version > prior or (spec == old_spec and
                        target["rpms"][spec] == previous["rpms"][old_spec]),
                        "automatic downgrade or repack rejected")
            flags["quarantine"].discard(group)
            sources[group] = target
        elif group not in old_bad and group not in excluded(previous):
            print("Rejected unsafe update, retaining previous", group)
            sources[group] = previous
        elif (resolved is not None and group != "mergerfs" and group in bad
              and group not in excluded(fallback) and group not in fallback.get("hold", [])
              and fallback["base"] == target["base"] and fallback["fedora"] == target["fedora"]
              and group not in issues(fallback)):
            print("Reverting affected group to approved main version", group, bad[group])
            flags["quarantine"].discard(group)
            sources[group] = fallback
        else:
            if group in bad:
                print("Quarantined", group, bad[group])
            flags["quarantine"].add(group)
    result = compose(target, sources, flags)
    verify(result)
    return result


def groups(raw):
    if not raw:
        return set()
    names = [x.strip() for x in raw.split(",")]
    require(len(names) == len(set(names)) and set(names) <= GROUPS.keys(), "invalid package groups")
    return set(names)


def edit(previous, source, remove_packages, restore_packages, *, hold=True):
    """Owner-only edit of optional groups on the current verified base."""
    parse(encode(previous))
    remove, restore = groups(remove_packages), groups(restore_packages)
    require((remove or restore) and not remove & restore, "empty or conflicting edits")
    if restore:
        parse(encode(source))
    flags = {k: set(previous.get(k, [])) - remove - restore for k in FLAGS}
    flags["omit"].update(remove)
    if hold:
        flags["hold"].update(restore)
    result = compose(previous, {g: source if g in restore else previous for g in GROUPS}, flags)
    verify(result)
    return result
