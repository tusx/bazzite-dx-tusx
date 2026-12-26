#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
set -euo pipefail
# Only this fresh directory is passed to the builder.
dir=$(mktemp -d)
mkdir "$dir/build_files"
for path in Containerfile LICENSE LICENSE.Apache-2.0 NOTICE build_files/{build,check}.sh build_files/kernel.py; do
    git show "HEAD:$path" > "$dir/$path"
done
cd "$dir/build_files"
curl -fsSL --proto '=https' --proto-redir '=https' --retry 3 \
    https://github.com/trapexit/mergerfs/releases/download/2.42.0/mergerfs-2.42.0-static-linux_amd64.tar.gz -o mergerfs.tar.gz
curl -fsSL --proto '=https' --proto-redir '=https' --retry 3 \
    https://raw.githubusercontent.com/trapexit/mergerfs/2.42.0/LICENSE -o mergerfs.LICENSE
sha256sum --check --status <<'SUM'
0cf8692e1687c8a1140c714966c6f5f4b498a1537f1a0bef5665082ecb35fc12  mergerfs.tar.gz
5bf5ab72b9a8d4405b8e3c15aaea4e2eab39e18d105c15a1b24e6133f1b00892  mergerfs.LICENSE
SUM
printf '%s\n' "$dir"
