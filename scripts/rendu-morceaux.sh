#!/usr/bin/env bash
# Rendu d'un morceau d'image (sans son) : bash scripts/rendu-morceaux.sh props.json debut fin sortie [chrome]
set -e
cd "$(dirname "$0")/.."
NAV=${5:+--browser-executable=$5}
npx remotion render Short "$4" --props="$1" --frames="$2-$3" --muted $NAV --timeout=120000 --log=error
