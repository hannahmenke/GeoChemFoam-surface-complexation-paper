#!/usr/bin/env python3

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image
import vtk
import pyvista.plotting._vtk as _pv_vtk

_pv_vtk.vtkRenderWindow = vtk.vtkEGLRenderWindow
import pyvista as pv

from generate_3d_volume_render_pyvista import (
    build_image_data,
    camera_position,
    classify_geometry,
    stitch_parallel_scalar,
)


def add_geometry_scene(
    plotter: pv.Plotter,
    labels: np.ndarray,
    nx: int,
    ny: int,
    nz: int,
    axis_font_size: int,
    axis_label_format: str | None,
) -> None:
    plotter.set_background("white")

    image = pv.ImageData(dimensions=(nx + 1, ny + 1, nz + 1))
    image.cell_data["phase"] = labels.flatten(order="F")

    phase_defs = [
        (0, "Solid", "#c94f4f", 0.30),
        (1, "Micropore", "#1a5caa", 0.24),
        (2, "Pore", "#555555", 0.14),
    ]

    for phase_value, name, color, opacity in phase_defs:
        thresholded = image.threshold(
            [phase_value - 0.1, phase_value + 0.1],
            scalars="phase",
            preference="cell",
        )
        if thresholded.n_cells == 0:
            continue
        plotter.add_mesh(
            thresholded.extract_surface(algorithm="dataset_surface"),
            color=color,
            opacity=opacity,
            smooth_shading=False,
            show_scalar_bar=False,
            ambient=0.35,
            diffuse=0.75,
            specular=0.05,
        )

    plotter.add_mesh(
        image.outline(),
        color="#444444",
        line_width=1.0,
        opacity=0.35,
    )
    plotter.show_bounds(
        grid="back",
        location="outer",
        all_edges=False,
        xtitle="x cell",
        ytitle="y cell",
        ztitle="z cell",
        bold=True,
        font_size=axis_font_size,
        fmt=axis_label_format,
        color="black",
    )
    plotter.camera_position = camera_position(nx, ny, nz)
    plotter.camera.zoom(1.09)


def add_volume_scene(
    plotter: pv.Plotter,
    dataset: pv.ImageData,
    title: str,
    nx: int,
    ny: int,
    nz: int,
    cmap: str,
    axis_font_size: int,
    axis_label_format: str | None,
) -> None:
    plotter.set_background("white")
    plotter.add_volume(
        dataset,
        scalars="value",
        cmap=cmap,
        clim=(0.0, 1.0),
        opacity=[0.0, 0.0, 0.03, 0.10, 0.24, 0.45, 0.75, 1.0],
        shade=True,
        ambient=0.25,
        diffuse=0.85,
        specular=0.10,
        show_scalar_bar=False,
    )
    plotter.add_mesh(
        dataset.outline(),
        color="#444444",
        line_width=1.0,
        opacity=0.35,
    )
    plotter.show_bounds(
        grid="back",
        location="outer",
        all_edges=False,
        xtitle="x cell",
        ytitle="y cell",
        ztitle="z cell",
        bold=True,
        font_size=axis_font_size,
        fmt=axis_label_format,
        color="black",
    )
    plotter.camera_position = camera_position(nx, ny, nz)
    plotter.camera.zoom(1.09)


def stitch_field_sum(
    case_dir: Path,
    time_name: str,
    field_names: str,
) -> tuple[np.ndarray, int, int, int]:
    names = [name.strip() for name in field_names.split(",") if name.strip()]
    if not names:
        raise ValueError("At least one field name is required")

    total: np.ndarray | None = None
    dims: tuple[int, int, int] | None = None
    for name in names:
        values, nx, ny, nz = stitch_parallel_scalar(case_dir, time_name, name)
        current_dims = (nx, ny, nz)
        if dims is None:
            dims = current_dims
            total = values.copy()
        elif current_dims != dims:
            raise RuntimeError(f"Field mesh mismatch for {name}")
        else:
            total = total + values
    assert total is not None and dims is not None
    return total, *dims


def render_scene(
    plot_builder,
    width: int,
    height: int,
) -> np.ndarray:
    plotter = pv.Plotter(off_screen=True, window_size=(width, height))
    plot_builder(plotter)
    image = plotter.screenshot(return_img=True)
    plotter.close()
    return image


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case-dir", type=Path, required=True)
    parser.add_argument("--time-name", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--geometry-field", default="eps")
    parser.add_argument("--target-field", default="Mn+2")
    parser.add_argument("--background-field", default="Mg+2")
    parser.add_argument("--surf-target-fields", default="Hfo_sOMn+,Hfo_wOMn+")
    parser.add_argument("--surf-background-fields", default="Hfo_wOMg+")
    parser.add_argument("--target-label", default="Mn$^{2+}$ / C$_{in}$")
    parser.add_argument("--background-label", default="Mg$^{2+}$ / C$_{init}$")
    parser.add_argument("--surf-target-label", default="$\\Delta$HFO-Mn")
    parser.add_argument("--surf-background-label", default="HFO-Mg loss")
    parser.add_argument("--surface-baseline-time", default="0")
    parser.add_argument("--lower-quantile", type=float, default=0.01)
    parser.add_argument("--upper-quantile", type=float, default=0.995)
    parser.add_argument("--solid-threshold", type=float, default=1.0e-3)
    parser.add_argument("--pore-threshold", type=float, default=0.9)
    parser.add_argument("--axis-font-size", type=int, default=14)
    parser.add_argument("--axis-label-format", default=None)
    args = parser.parse_args()

    pv.OFF_SCREEN = True

    target, nx, ny, nz = stitch_parallel_scalar(
        args.case_dir, args.time_name, args.target_field
    )
    background, cx, cy, cz = stitch_parallel_scalar(
        args.case_dir, args.time_name, args.background_field
    )
    surf_target, sx, sy, sz = stitch_field_sum(
        args.case_dir, args.time_name, args.surf_target_fields
    )
    surf_background, tx, ty, tz = stitch_field_sum(
        args.case_dir, args.time_name, args.surf_background_fields
    )
    baseline_target, bx, by, bz = stitch_field_sum(
        args.case_dir, args.surface_baseline_time, args.surf_target_fields
    )
    baseline_background, ux, uy, uz = stitch_field_sum(
        args.case_dir, args.surface_baseline_time, args.surf_background_fields
    )
    theta, gx, gy, gz = stitch_parallel_scalar(
        args.case_dir, args.time_name, args.geometry_field
    )

    expected = (nx, ny, nz)
    for dims in (
        (cx, cy, cz),
        (sx, sy, sz),
        (tx, ty, tz),
        (bx, by, bz),
        (ux, uy, uz),
        (gx, gy, gz),
    ):
        if dims != expected:
            raise RuntimeError("Field meshes do not match")

    delta_target = np.maximum(surf_target - baseline_target, 0.0)
    delta_background_loss = np.maximum(baseline_background - surf_background, 0.0)
    area = stitch_parallel_scalar(args.case_dir, "0", "aSurf")[0]
    target_scaled = target / 1e-5
    excess = np.maximum(background - 1e-3, 0)
    background_scaled = excess / excess.max()
    delta_target[area <= 0] = 0.0
    delta_background_loss[area <= 0] = 0.0
    surf_target_scaled = delta_target / delta_target.max()
    surf_background_scaled = delta_background_loss / delta_background_loss.max()
    print(
        "Peak excess and site changes",
        excess.max(),
        delta_target.max(),
        delta_background_loss.max(),
    )
    labels = classify_geometry(
        theta,
        solid_threshold=args.solid_threshold,
        pore_threshold=args.pore_threshold,
    )

    assert args.time_name == "6"
    ph = np.load("activity_ph_6.npy")
    np.testing.assert_allclose(
        (ph * theta).sum(axis=(1, 2)) / theta.sum(axis=(1, 2)),
        np.load("kelvin_6.npz")["p"][0],
        atol=1e-10,
    )
    values = [
        None,
        (7 - ph) / 0.21,
        target_scaled,
        excess / 5.4e-6,
        delta_target / 54e-12,
        delta_background_loss / 28e-12,
    ]
    for i, (v, c) in enumerate(
        zip(values, [None, "YlOrRd", "cividis", "viridis", "magma", "plasma"])
    ):

        def build(p):
            if i == 0:
                add_geometry_scene(p, labels, nx, ny, nz, 30, "%.0f")
            else:
                add_volume_scene(p, build_image_data(v), "", nx, ny, nz, c, 30, "%.0f")

        img = render_scene(build, 1100, 960)
        Image.fromarray(img).save(f"field6_{i}.png")
        print(i, flush=True)


if __name__ == "__main__":
    main()
