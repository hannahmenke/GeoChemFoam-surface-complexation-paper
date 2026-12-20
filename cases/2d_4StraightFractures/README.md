# 2D Manuscript Case: 4StraightFractures

## Source Asset

- image:
  - `images/raw/4StraightFractures.raw.tar.gz`
  - materialised from the immutable GeoChemFoam link in `external_assets.json`
    by `prepare_external_assets.sh`; not duplicated in Git
- metadata:
  - `images/raw/4StraightFractures.txt`

## Paper Role

- simplest image-based geometry
- visually transparent 2D retardation and uptake case

## Source Metadata

- image size:
  - `500 x 500 x 1`
- segmentation:
  - `phases`
- labels:
  - `1 = micropore`
  - `2 = pore`
- note:
  - the source metadata reserves `0 = solid`, but the raw image itself uses
    only labels `1` and `2`
  - the manuscript draft currently treats label `1` as the reactive
    micropore phase for `aSurf`
  - the case uses a `100 mum` voxel size, recorded with the crop parameters in
    `external_assets.json`

## Runtime Case

- paper-local executable case:
  - `cases/2d_4StraightFractures`
- reproducible entry point:
  - `runAll.sh`
- mesh:
  - `250 x 250 x 1`
- accepted production run:
  - `8` MPI ranks (`4 x 2 x 1`)

## Standard-density Pb simulation

The case uses a kinematic pressure drop of 0.00025 m²/s² and a fresh 1000 s transport run with 0.25 s steps and 100 s output intervals. Strong and weak site densities are 9.380863039399625e-11 and 3.752345215759851e-09 kmol/m². Both the dictionary and the initial fields use kmol/m². Multiply by 1000 for the mol/m² values in the paper.

Use the [runtime versions and binary hashes](../../figures/pb/run.json) for the reported simulation. In an isolated GeoChemFoam checkout based on 3c4a343 with PhreeqcRM a43de2c, apply `surface_precision.patch` with `git apply` from the runtime root, record the change in the runtime Git history and rebuild the reaction library before running. The provenance recorder requires a clean runtime checkout. The setup check verifies the precision change in the source. It cannot establish whether a locally compiled library is up to date.

Prepare the raw image with the paper's asset script and set `GCFOAM_RUNTIME_ROOT` to the built runtime. From a fresh copy of this case in the paper tree, run

```bash
./runAll.sh
python ../../figures/pb/render.py --case . /tmp/pb-plots
```

The renderer uses the fixed fracture geometry and reads the 400 s map and 0–1000 s series from the eight processor directories. The case records this run in `pb_run_provenance.json`. The earlier inputs are available at paper commit `1b09d1c`.

## Original high-density run (archived)



- launch inputs and runtime identity:
  - `launch_provenance.json`
  - this is a point-in-time pre-launch record; the run scripts subsequently
    replace the working copies of `transportProperties`, `controlDict`, and
    `fvSolution` from their preserved `*1` templates
- realized transport inputs and source/output hashes:
  - `run_provenance.json`
- numerical validation summary:
  - `../../figures/png/fig02_item2_validation_metrics.json`
- figure provenance and verifier:
  - `../../figures/figure_provenance.json`
  - `../../figures/scripts/figure2_provenance.py`
- provenance scope:
  - the verifier and records are the bounded schema used for the accepted
    Figure 2 run; they predate the planned repository-wide common schema

### Archived figure (Git history, commit `1b09d1c`)

- `figures/png/fig02_2d_fractures.png`
  - populated from the `t = 20000` solver output
  - `1860 x 675` pixels
  - SHA-256 `59710d26fefc3140fe5627e6378a3b9f71c05ecd8192c8886ad46f19ce67cd86`

For the archived 20000 s run only, regenerate its figure with

```bash
../../figures/scripts/render_2d_fractures_figure.sh
```
