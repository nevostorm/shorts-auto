#!/usr/bin/env bash
# Planche de contrôle : une image par décor (usage : bash scripts/galerie.sh [chrome])
set -e
cd "$(dirname "$0")/.."
NAV=${1:+--browser-executable=$1}
N=$(node -e "console.log(require('./out/galerie-props.json').script.plans.length)")
for i in $(seq 0 $((N-1))); do
  npx remotion still Short out/g$i.png --frame=$((i*54+30)) --props=out/galerie-props.json $NAV --log=error
done
