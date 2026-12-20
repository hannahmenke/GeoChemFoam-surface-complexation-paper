"""Render the standard-density fracture maps and breakthrough from retained data."""
from pathlib import Path
import argparse

import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap, LogNorm
import numpy as np

data = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("output", type=Path)
parser.add_argument("--case", type=Path, help="Read a completed eight-rank fracture case")
args = parser.parse_args()
output = args.output
output.mkdir(exist_ok=True, parents=True)

with np.load(data / "fields.npz") as fields:
    geometry = fields["geometry"]
    if args.case:
        from extract import read_case
        (free, bound, area), series = read_case(args.case)
    else:
        free, bound, area = fields["free"], fields["bound"], fields["area"]
        series = np.loadtxt(data / "temporal.csv", delimiter=",", unpack=True)
concentration = free / 1e-3
occupancy = np.where(area > 0, bound / (0.005 / 53300 / 1000), np.nan)

with plt.rc_context({"font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9,
                     "xtick.labelsize": 9, "ytick.labelsize": 9}):
    fig, axes = plt.subplots(1, 3, figsize=(6.2, 3.05), sharey=True)
    colors = ListedColormap(["#4f8fd6", "#ffffff"])
    extent = [0, 50, 0, 50]
    site = r"Hfo$_s$OPb$^+$ / Hfo$_s$"
    for i, ax in enumerate(axes):
        image = ax.imshow(geometry, cmap=colors, norm=BoundaryNorm([.5, 1.5, 2.5], 2),
                          origin="lower", extent=extent, interpolation="nearest",
                          alpha=.2 if i else 1.)
        if i:
            values, palette, low = ((concentration, "cividis", 1e-15) if i == 1
                                    else (occupancy, "magma", 1e-5))
            image = ax.imshow(values, cmap=palette, norm=LogNorm(low, 1.0),
                              origin="lower", extent=extent, interpolation="nearest")
            ax.contour(geometry, levels=[1.5], colors="white", linewidths=.35,
                       origin="lower", extent=extent)
            title = r"(b) Pb$^{2+}$ / C$_{in}$" if i == 1 else "(c) " + site
            ax.set_title(title + "\n(log scale, t = 400 s)")
        else:
            ax.set_title("(a) Geometry")
            ax.set_ylabel("y [mm]")
        ax.set_xlabel("x [mm]")
        bar = fig.colorbar(image, ax=ax, orientation="horizontal", fraction=.055,
                           pad=.26, aspect=22, ticks=None if i else [1, 2])
        if i:
            bar.set_label((r"Normalized Pb$^{2+}$" if i == 1 else site) + " (log scale)")
        else:
            bar.ax.set_xticklabels(["micropore", "pore"])
    fig.tight_layout()
    fig.savefig(output / "pb_fractures_400s.png", dpi=300)
    plt.close(fig)

time, outlet, strong, weak = series
fig, (a, b) = plt.subplots(1, 2, figsize=(10.4, 3.8), layout="constrained")
for ax in (a, b):
    ax.set_xlabel("Time [s]")
    ax.grid(alpha=.22)
    ax.set_xlim(0, 1000)
a.plot(time, outlet, "o-", color="#0b4f6c", lw=1.8, ms=4.5)
a.set(title="(a) Free Pb$^{2+}$ breakthrough", ylabel="Flow-weighted $C_{out}/C_{in}$", ylim=(0, .4))
b.plot(time, strong, "o-", color="#0b4f6c", lw=1.8, ms=4.5, label="Strong sites")
b.plot(time, weak, "^-", color="#c0392b", lw=1.8, ms=4.5, label="Weak sites")
b.set(title="(b) Pb uptake on HFO", ylabel="Change in sorbed Pb [nmol]", ylim=(0, None))
b.legend(frameon=False)
fig.savefig(output / "pb_breakthrough.png", dpi=300)
