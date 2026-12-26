#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
set -euo pipefail
# Only this fresh directory is passed to the builder.
dir=$(mktemp -d)
mkdir "$dir/build_files"
for path in Containerfile LICENSE LICENSE.Apache-2.0 NOTICE build_files/{build,check}.sh build_files/{kernel.py,inputs.py}; do
    git show "HEAD:$path" > "$dir/$path"
done
[[ $SNAPSHOT_LOCK == /* && $LOCK_SHA =~ ^sha256:[0-9a-f]{64}$ ]]
cp -- "$SNAPSHOT_LOCK" "$dir/build_files/inputs.lock.json"
echo "${LOCK_SHA#sha256:}  $dir/build_files/inputs.lock.json" | sha256sum --check --status
python3 -I -B "$dir/build_files/inputs.py" fetch "$dir/build_files" "$BASE_SHA"
printf '%s\n' "$dir"
