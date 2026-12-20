# Figure reproduction map

The manuscript uses 14 numbered figure environments and the supporting
information contains three figures. Historical file prefixes
do not always match the final manuscript number; use this table or
`../reproducibility_manifest.json` rather than inferring numbers from filenames.

| Figure | Published PNG | Simulation/source | Renderer |
|---:|---|---|---|
| 1 | `png/fig05_solver_workflow.png` | GeoChemFoam solver source | `scripts/generate_solver_workflow.py` |
| 2 | `png/fig01_1d_retardation.png` | `cases/1d_linear_retardation` | `scripts/render_1d_validation_figures.sh` |
| 3 | `png/fig06_1d_breakthrough.png` | `cases/1d_linear_retardation` | `scripts/render_1d_validation_figures.sh` |
| 4 | `png/fig09_sphere_surface_area_validation.png` | sphere and circular-post benchmarks | `scripts/render_surface_area_validation_figures.sh` |
| 5 | `png/fig10_hm12_surface_area_validation.png` | HM12 resolved-wall and DBS cases | `scripts/render_surface_area_validation_figures.sh` |
| 6 | `png/fig11_3d_external_surface_area_validation.png` | `cases/3d_external_surface_flow_validation` | `scripts/render_3d_external_surface_area_validation.sh` |
| 7 | `png/fig12_two_scale_lithium_nested_geometries.png` | two-scale micromodel case | `scripts/render_two_scale_lithium_sorption_validation.sh` |
| 8 | `png/fig10_two_scale_pe1_fields.png` | checksum-bound Pe=1 outputs | `cases/two_scale.../scripts/reproduce_paper_validation.py` |
| 9 | `png/fig09_two_scale_error_vs_peclet.png` | verified ARCHER2 Pe sweep | `cases/two_scale.../scripts/reproduce_paper_validation.py` |
| 10 | `png/pb_fractures_400s.png` | standard-density Pb fracture run; retained data in `pb/` | `pb/render.py` |
| 11 | `png/kelvin_6s.png` | `tutorials/.../3DKelvinSurfaceComplexation` | `exchange/render.sh` |
| 12 | `png/kelvin_series.png` | `tutorials/.../3DKelvinSurfaceComplexation` | `exchange/render.sh` |
| 13 | `png/fig04_3d_estaillades.png` | `cases/3d_estaillades` | `scripts/render_estaillades_figures.sh` |
| 14 | `png/fig08_estaillades_temporal.png` | `cases/3d_estaillades` | `scripts/render_estaillades_figures.sh` |
| SI 1 | `png/pb_breakthrough.png` | standard-density Pb fracture run; retained data in `pb/` | `pb/render.py` |
| SI 2 | `png/kelvin_profiles.png` | Kelvin checkpoints | `exchange/render.sh` |
| SI 3 | `png/estaillades_profiles.png` | Estaillades cross-sections | `exchange/render.sh` |

The superseded Kelvin and Pb PNGs are available from Git history. Each entry in `archived_figure_assets` in `reproducibility_manifest.json` gives the source commit, path and SHA-256 digest. Use `git show COMMIT:PATH > /tmp/old.png` to retrieve an image. See [exchange data](exchange/README.md) for current reproduction commands.

From the repository root, `python figures/pb/render.py /tmp/pb-plots`
regenerates both current Pb figures from the checksum-bound retained data.
The run identity, precision correction, and live-case extraction command are
documented in `pb/README.md`.

The superseded high-density image `png/fig02_2d_fractures.png` is archived in Git. Its original renderer and evidence remain recorded in
`../reproducibility_manifest.json`; it is not a current manuscript figure.

Paths containing `tutorials/...` are abbreviated only in this table. The exact
paths, run commands, prerequisites, and evidence files are in
`../reproducibility_manifest.json`; detailed panel descriptions are preserved in
`png/manifest.md`.

Figures 5 and 6 require regenerated solver fields because raw production
fields are intentionally not stored in Git. Figures 8 and 9 use external run
archives whose identities and accepted checkpoints are checksum-bound by the
case-level manifests.
The current raster figures are tracked for manuscript compilation.

The standard Python plotting dependencies are listed in `requirements.txt`.
Some 3D rendering wrappers additionally require ParaView's own Python runtime;
the wrapper scripts select that runtime explicitly.
