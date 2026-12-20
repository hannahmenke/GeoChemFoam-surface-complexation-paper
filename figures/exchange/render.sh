#!/usr/bin/env bash
set -euo pipefail
mkdir -p "$1"
out=$(realpath "$1")
src=$(cd "$(dirname "$0")" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd "$tmp"
ln -s "$src"/*.npz "$src"/field6_*.png "$src"/kelvin_series.csv .
for prog in compose6 series acidity plot; do
    python "$src/$prog.py"
done
cp kelvin_6s.png kelvin_series.png kelvin_profiles.png estaillades_profiles.png "$out/"
