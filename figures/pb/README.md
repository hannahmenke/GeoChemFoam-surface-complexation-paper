# Pb transport in four fractures

From the paper root, run `python figures/pb/render.py /tmp/pb-plots` with NumPy and Matplotlib to reproduce both PNGs. Run `sha256sum -c figures/pb/SHA256SUMS` to verify the retained inputs and published images. Add `--case /path/to/completed/case` to read the simulation fields instead of the retained values. The earlier fracture image and its evidence in the non-Kelvin manifest describe the original case.

## Simulation

The run and solver identities are recorded in `run.json`. The [runnable case](../../cases/2d_4StraightFractures) uses the 250 × 250 mesh (50 × 50 × 0.1 mm) and eight ranks (4 × 2). The case sets the inlet kinematic pressure to 0.00025 m²/s² with zero outlet pressure and recomputes the steady flow. The precision run reused the converged flow from the parent case. The surface dictionary and zero-time fields use the following densities. The case re-equilibrates the surface with `scripts/initialiseSurfaceSpecies.py` before transport.

| Field | Density (kmol/m²) |
|---|---:|
| Surf_s | 9.380863039399625e-11 |
| Surf_w | 3.752345215759851e-9 |

The external solver build included `<limits>` and set the SURFACE input stream precision with `oss << std::setprecision(std::numeric_limits<double>::max_digits10);` before writing areas and site amounts. Start transport at zero with a 0.25 s step and write every 100 s through 1000 s. The maximum Courant number was 0.3012.

## Data

- `fields.npz` holds the coarse geometry, free Pb²⁺ (kmol/m³) and strong-site Pb (kmol/m²) at 400 s, and the initial surface area density (m²/m³). Only the occupancy map masks cells without surface area. The penetration distance uses the furthest cell centre with free Pb²⁺ at least 1% of the inlet value.
- `temporal.csv` contains time (s), outlet free Pb²⁺ weighted by volumetric flux and divided by the inlet value, and net strong- and weak-site Pb uptake (nmol), in that order.
- `balance_per_step.csv` reports cumulative balances at output times. A replay integrated advective and diffusive free Pb²⁺ fluxes after each transport step before reaction. The inventory combines PHREEQC solution Pb totals with both surface complexes integrated over reactive area. The replay reproduced the saved Pb fields and chemistry dumps byte for byte.
- `validator.json`, `diagnostics.json` and `precision_comparison.json` record run checks, spatial metrics and the precision comparison.
