import numpy as np, matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 3, figsize=(10.8, 3.55), layout="constrained")
x = (np.arange(200) + 0.5) * 0.01
for t, c, ls in [(6, "#0b4f6c", "-"), (12, "#c0392b", "--"), (24, "#567d39", "-.")]:
    d = np.load(f"kelvin_{t}.npz")
    p = d["p"]
    s = d["s"]
    for ax, y in zip(
        axes, [p[0], (s[1] + s[2] - 1.8434e-17 - 5.7847e-19) * 1e12, s[3] * 1e12]
    ):
        ax.plot(x, y, label=f"{t} s", color=c, ls=ls, lw=1.7)
for ax, title, ylabel in zip(
    axes,
    ["(a) Aqueous pH", "(b) Sorbed Mn gain", "(c) Sorbed Mg loss"],
    ["Pore-volume mean pH", "Change [nmol m$^{-2}$]", "Loss [nmol m$^{-2}$]"],
):
    ax.set(xlim=(0, 2), xlabel="Distance from inlet [mm]", ylabel=ylabel, title=title)
    ax.grid(alpha=0.22)
axes[0].legend(fontsize=9, loc="upper right", ncol=3, handlelength=1.3, columnspacing=1)
axes[0].set_ylim(6.83, 7.04)
fig.savefig("kelvin_profiles.png", dpi=300)
