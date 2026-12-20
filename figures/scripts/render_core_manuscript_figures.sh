#!/usr/bin/env bash

set -euo pipefail

script_dir="$(cd "$(dirname "$0")" && pwd)"

"$script_dir/render_1d_validation_figures.sh"
python "$script_dir/../pb/render.py" "$script_dir/../png"
"$script_dir/../exchange/render.sh" "$script_dir/../png"
"$script_dir/render_estaillades_figures.sh"
"$script_dir/render_surface_area_validation_figures.sh"
python "$script_dir/generate_solver_workflow.py"
