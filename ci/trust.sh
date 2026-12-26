#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
# Install repository-scoped verification material on a bootc deployment.
set -euo pipefail
test "$EUID" -eq 0
test -d /run/ostree-booted || test -f /run/ostree-booted
test "$(getenforce)" = Enforcing
mokutil --sb-state | grep -qx 'SecureBoot enabled'
key=$1
[[ $2 =~ ^[0-9a-f]{64}$ ]]
test "$(sha256sum < "$key" | cut -d' ' -f1)" = "$2"
openssl pkey -pubin -in "$key" -noout
repo=ghcr.io/tusx/bazzite-dx-tusx
cd /etc/containers
test -f policy.json
test ! -L policy.json
install -d -m 0755 registries.d
file=registries.d/bazzite-dx-tusx.yaml
policy=$(mktemp .policy.XXXXXX)
rule=$(jq -cn --arg key "$(base64 -w0 < "$key")" \
    '[{type:"sigstoreSigned",keyData:$key,signedIdentity:{type:"matchRepository"}}]')
jq -e --arg repo "$repo" --argjson rule "$rule" '
  select(.default == [{"type":"reject"}]) |
  if .transports.docker[$repo] != null and .transports.docker[$repo] != $rule
  then error("existing trust rule differs") else .transports.docker[$repo]=$rule end
' policy.json > "$policy"
printf 'docker:\n  %s:\n    use-sigstore-attachments: true\n' "$repo" > "$policy.yaml"
if test -e "$file"; then cmp -s "$file" "$policy.yaml"; fi
chmod 0644 "$policy" "$policy.yaml"
mv -T "$policy.yaml" "$file"
mv -T "$policy" policy.json
restorecon "$file" policy.json
