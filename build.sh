#!/usr/bin/env bash

set -euo pipefail

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
"$script_dir/validate_accepted_nonkelvin_artifacts.sh"
cd "$script_dir"

if command -v pdflatex >/dev/null && command -v bibtex >/dev/null; then
    engine=pdflatex
elif command -v tectonic >/dev/null; then
    engine=tectonic
else
    echo "Install a TeX distribution with pdflatex and bibtex, or install Tectonic." >&2
    exit 1
fi

build_document() {
    local document="$1"

    if [[ "$engine" == tectonic ]]; then
        tectonic --keep-logs --keep-intermediates "$document.tex"
        return
    fi

    pdflatex -interaction=nonstopmode -halt-on-error "$document.tex" >/dev/null
    bibtex "$document"
    pdflatex -interaction=nonstopmode -halt-on-error "$document.tex" >/dev/null
    for _ in 1 2; do
        pdflatex -interaction=nonstopmode -halt-on-error "$document.tex"
    done
}

build_document main
build_document supplementary
