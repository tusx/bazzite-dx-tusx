#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
set -euo pipefail
# Only this fresh directory is passed to the builder.
dir=$(mktemp -d)
mkdir "$dir/build_files"
for path in Containerfile LICENSE LICENSE.Apache-2.0 NOTICE build_files/{build,check}.sh build_files/{kernel.py,inputs.py,inputs.lock.json}; do
    git show "HEAD:$path" > "$dir/$path"
done
python3 -I -B "$dir/build_files/inputs.py" fetch "$dir/build_files" "$BASE_SHA"
printf '%s\n' "$dir"
