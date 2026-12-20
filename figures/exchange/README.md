# Kelvin and Estaillades source data

From the paper root, run `figures/exchange/render.sh /tmp/exchange-plots`. This uses six rendered views, the Kelvin time series and cross-sectional data, and the Estaillades profiles. Use `sha256sum -c figures/exchange/SHA256SUMS` to check the retained files and figures.

## Kelvin

The calculation reused the initial mesh, flow, porosity and area from the 32-rank Kelvin showcase identified in run.json. It started at zero with the two revised site densities in kmol/m², re-equilibrated with scripts/initialiseSurfaceSpecies.py. The precision-corrected runtime used the source versions and binaries in run.json. Apply the listed precision patch in the separate runtime and rebuild the reaction library. The case provenance checker requires a clean runtime with the selected build recorded in Git. Transport ended at 48 s (approximately four pore volumes) with 3 s output intervals. The endpoint was shortened during the run without restarting. See endpoint_change.json for the original and updated hashes. Verify inputs.sha256 and fields.sha256 from the external run root. The latter covers porosity, area, master densities and the aqueous and sorbed fields used in the series.

To regenerate data, set KELVIN_CASE to the absolute solver directory and run these commands from a scratch directory with the absolute paper root in PAPER. Use NumPy, Matplotlib, Pillow, PyVista and VTK with EGL support.

```bash
export KELVIN_CASE
src="$PAPER/figures/exchange"
export PYTHONPATH="$PAPER/figures/scripts"
python "$src/temporal.py" "$KELVIN_CASE"
python "$src/ph.py" 6 12 24
python "$src/extract_ph6.py"
python "$src/kelvin_six.py" --case-dir "$KELVIN_CASE" --time-name 6 --surf-target-fields Surf_sOMn+,Surf_wOMn+ --surf-background-fields Surf_wOMg+ --output unused.png
python "$src/compose6.py"
python "$src/series.py"
python "$src/acidity.py"
```

The pH values come from PHREEQC SOLUTION_RAW records in cell order. Pore volumes weight dissolved quantities and reactive areas weight surface loadings. The 6 s map shows positive excesses and losses. Near-neutral voxels are transparent in the pH panel. The signed profiles retain small changes in either direction.

## Estaillades

Run `python "$src/profiles.py" "$ESTAILLADES_CASE"` followed by `python "$src/plot.py"` in a scratch directory. The extractor uses the original 64-rank 500³ case and checks all seven pore-volume means against the Figure 14 data. The 50% positions are interpolated between adjacent 4 µm slice centres. A missing crossing is recorded as NaN.
