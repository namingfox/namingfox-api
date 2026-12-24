#!/bin/sh
# Find domain names for a description: sh find_names.sh "A booking app for dog walkers"
# Needs curl and jq.
set -eu
API=https://api.namingfox.com/v1
description=${1:-A booking app for dog walkers in small towns.}

search=$(jq -n --arg d "$description" '{description: $d, rules: {target: 3}}' |
  curl -sS --fail-with-body -X POST "$API/searches" -d @- \
    -H "Authorization: Bearer $NAMINGFOX_KEY" -H "Content-Type: application/json" \
    -H "Idempotency-Key: $(uuidgen)") || { echo "$search" >&2; exit 1; }
id=$(printf '%s' "$search" | jq -r .id)

while [ "$(printf '%s' "$search" | jq -r .status)" = running ]; do
  sleep 10
  search=$(curl -sS --fail-with-body "$API/searches/$id" -H "Authorization: Bearer $NAMINGFOX_KEY") ||
    { echo "$search" >&2; exit 1; }
done

printf '%s' "$search" | jq -r '.error // (.names[] | "\(.score)  \(.domain)\n     \(.reasoning)\n")'
