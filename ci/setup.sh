#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
set -euo pipefail
get() { curl --proto '=https' --proto-redir '=https' -fsSL --retry 3 "$1" -o "$2"; }
get https://raw.githubusercontent.com/ublue-os/bazzite/7f9bea07279444adb1d084a949a4a88a8711dbc2/cosign.pub upstream.pub
get https://github.com/sigstore/cosign/releases/download/v3.1.3/cosign-linux-amd64 "$RUNNER_TEMP/cosign"
echo "af78ecfda6eb21c35195af3739341715e9cfc3f2f5911dd9c10b0670547bf6e8  upstream.pub" | sha256sum -c -
echo "4629c757b7618056f8ddd7e2625ae9fdd94c0372a65049520bc7d9df9efc7f71  $RUNNER_TEMP/cosign" | sha256sum -c -
chmod 755 "$RUNNER_TEMP/cosign"
echo "$RUNNER_TEMP" >> "$GITHUB_PATH"
if [[ ${1:-} == upstream-only ]]; then exit 0; fi
printf '%s' "$TEST_PUBLIC_B64" | base64 -d > test.pub
printf '%s' "$RELEASE_PUBLIC_B64" | base64 -d > release.pub
for f in test.pub release.pub; do
    grep -qx -- '-----BEGIN PUBLIC KEY-----' "$f"
    openssl pkey -pubin -in "$f" -outform DER > "$f.der"
done
if cmp -s test.pub.der release.pub.der; then exit 1; fi
