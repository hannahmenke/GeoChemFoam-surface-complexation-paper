#!/usr/bin/env bash

set -euo pipefail

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

python3 "$script_dir/figures/scripts/test_generate_3d_external_surface_area_validation.py"
python3 "$script_dir/figures/scripts/test_verify_accepted_figure_provenance.py"
python3 "$script_dir/figures/scripts/verify_accepted_figure_provenance.py"

(cd "$script_dir" && sha256sum --check --quiet figures/pb/SHA256SUMS)
(cd "$script_dir" && sha256sum --check --quiet figures/exchange/SHA256SUMS)
(cd "$script_dir" && sha256sum --check --quiet figures/pb/legacy.sha256)
