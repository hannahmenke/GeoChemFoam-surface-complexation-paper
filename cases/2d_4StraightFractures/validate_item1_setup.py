#!/usr/bin/env python3
"""Fail closed before the expensive Pb reactive-transport stage."""

import json
import os
import subprocess
import re
from pathlib import Path


root = Path(__file__).resolve().parent
manifest = json.loads((root / "pb_run_provenance.json").read_text())
expected = {
    "surface": 0.021990199701030694,
    "intrinsic_surface": 0.021960000000000004,
}
for key, area in expected.items():
    actual = manifest[key]["integrated_area_m2"]
    if actual != area:
        raise SystemExit(f"{key} area mismatch: {actual} != {area}")
density = manifest["chemistry"]["surface_master_densities_kmol_m2"]
if density != {"Surf_s": 9.380863039399625e-11, "Surf_w": 3.752345215759851e-09}:
    raise SystemExit(f"Surface-density mismatch: {density}")
control = (root / "system" / "controlDict1").read_text()
if not re.search(r"^\s*phreeqcRestoreCheckpoint\s+false\s*;", control, re.M):
    raise SystemExit("Fresh chemistry restore is not explicitly disabled")
print("Fresh Pb setup validated: areas, densities, and restore policy")

# Require the precision correction in the selected solver source.
runtime = Path(os.environ["GCFOAM_RUNTIME_ROOT"])
check = subprocess.run(["git", "apply", "--reverse", "--check",
                        str(root / "surface_precision.patch")], cwd=runtime)
if check.returncode:
    raise SystemExit("Apply surface_precision.patch and rebuild the reaction library before transport.")
