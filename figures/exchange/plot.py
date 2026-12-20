import numpy as np
import matplotlib.pyplot as plt

v = np.load("profiles.npz")["v"]
x = (np.arange(500) + 0.5) * 0.004
blue = "#0b4f6c"
red = "#c0392b"
fig, axes = plt.subplots(1, 3, figsize=(10.4, 3.45), sharey=True, layout="constrained")


def cross(q):
    idx = np.where(np.diff(np.sign(q - 0.5)))[0]
    if len(idx) != 1:
        return np.nan
    j = idx[0]
    return x[j] + 0.004 * (0.5 - q[j]) / (q[j + 1] - q[j])


np.savetxt(
    "crossings.csv",
    [(i * 20, cross(s), cross(c)) for i, (s, c) in enumerate(v)],
    delimiter=",",
    header="seconds,Sr_half_mm,Ca_half_mm",
)
np.savetxt(
    "profiles.csv",
    np.column_stack([x, v.reshape(14, 500).T]),
    delimiter=",",
    header="x_mm,"
    + ",".join(
        f"{n}_{t}s" for t in range(0, 121, 20) for n in ("Sr_over_in", "Ca_over_init")
    ),
)
for ax, i, l in zip(axes, [1, 2, 4], "abc"):
    ax.set(
        xlim=(0, 2),
        ylim=(-0.025, 1.035),
        xlabel="Distance from inlet [mm]",
        title=f"({l})  {20*i} s",
    )
    ax.grid(alpha=0.22)
    ax.axhline(0.5, color="#666", ls="--", lw=0.8)
    for q, c, m, n in zip(
        v[i],
        [red, blue],
        ["^", "o"],
        [r"Sr$^{2+}$ / $C_{\rm in}$", r"Ca$^{2+}$ / $C_{\rm init}$"],
    ):
        ax.plot(x, q, color=c, lw=1.8, label=n)
        ax.plot(cross(q), 0.5, m, color=c, ms=6, mec="white", mew=0.6)
axes[0].set_ylabel("Normalised pore-volume mean")
axes[0].legend(
    fontsize=9, loc="center right", bbox_to_anchor=(1, 0.72), framealpha=0.94
)
fig.savefig("estaillades_profiles.png", dpi=300)
