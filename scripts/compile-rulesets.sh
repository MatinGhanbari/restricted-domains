#!/usr/bin/env bash
# Compile sing-box .srs and mihomo .mrs files in the given dist directory.
set -euo pipefail

DIST="${1:-dist}"
SING_BOX="${SING_BOX:-.tools/sing-box}"
MIHOMO="${MIHOMO:-.tools/mihomo}"

for name in blocked sanctioned all; do
  "$SING_BOX" rule-set compile --output "$DIST/$name.srs" "$DIST/$name.sing-box.json"
  if grep -q '^payload: \[\]' "$DIST/$name.clash.yaml"; then
    echo "$name: empty list, skipping .mrs (mihomo cannot convert an empty rule-set)"
  else
    "$MIHOMO" convert-ruleset domain yaml "$DIST/$name.clash.yaml" "$DIST/$name.mrs"
  fi
done
