import numpy as np
from matplotlib import pyplot as plt
from types import SimpleNamespace


def render():
    args = SimpleNamespace(
        target_in=1e-5,
        background_in=1e-3,
        target_label="Mn$^{2+}$",
        background_label="Mg$^{2+}$",
        surf_target_label="HFO-Mn",
        surf_background_label="HFO-Mg",
    )
    times, target_means, background_means, strong, weak, surf_background_means = (
        np.loadtxt("kelvin_series.csv", delimiter=",", unpack=True)
    )
    surf_target_means = strong + weak
    assert np.array_equal(times, np.arange(0, times[-1] + 1, 3))
    t_arr = np.array(times)
    target_norm = np.array(target_means) / args.target_in
    background_excess_percent = 100.0 * (
        np.array(background_means) / args.background_in - 1.0
    )

    surf_target = np.array(surf_target_means)
    surf_background = np.array(surf_background_means)
    surf_target_incr = surf_target - surf_target[0]
    surf_background_incr = surf_background - surf_background[0]
    surf_scale = max(
        np.abs(surf_target_incr).max(),
        np.abs(surf_background_incr).max(),
        1.0e-40,
    )
    surf_target_norm = surf_target_incr / surf_scale
    surf_background_norm = surf_background_incr / surf_scale

    # ── Plot ─────────────────────────────────────────────────────────────────
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 3.8), constrained_layout=True)

    ax1 = axes[0]
    (line_target,) = ax1.plot(
        t_arr,
        target_norm,
        color="#c0392b",
        linewidth=1.8,
        marker="^",
        markersize=4.5,
        label=f"{args.target_label} arrival",
    )
    ax1.set_xlabel("Time [s]")
    ax1.set_ylabel(f"{args.target_label} / $C_{{\\mathrm{{in}}}}$")
    ax1.set_ylim(bottom=0.0)
    ax1.set_title("Aqueous response")
    ax1.grid(True, alpha=0.25)

    ax1b = ax1.twinx()
    (line_background,) = ax1b.plot(
        t_arr,
        background_excess_percent,
        color="#0b4f6c",
        linewidth=1.8,
        marker="o",
        markersize=4.5,
        label=f"{args.background_label} release",
    )
    ax1b.axhline(0.0, color="0.25", linewidth=0.9)
    ax1b.set_ylabel(f"{args.background_label} excess [%]")
    ax1b.set_ylim(bottom=min(0.0, 1.1 * background_excess_percent.min()))
    ax1.legend(
        [line_target, line_background],
        [line_target.get_label(), line_background.get_label()],
        fontsize=9,
        loc="lower right",
    )

    ax2 = axes[1]
    ax2.plot(
        t_arr,
        surf_background_norm,
        color="#0b4f6c",
        linewidth=1.8,
        marker="o",
        markersize=4.5,
        label=f"$\\Delta${args.surf_background_label}",
    )
    ax2.plot(
        t_arr,
        surf_target_norm,
        color="#c0392b",
        linewidth=1.8,
        marker="^",
        markersize=4.5,
        label=f"$\\Delta${args.surf_target_label}",
    )
    ax2.set_xlabel("Time [s]")
    ax2.set_ylabel("Normalised $\\Delta$ surface loading")
    ax2.axhline(0.0, color="0.25", linewidth=0.9)
    ax2.set_ylim(-1.05, 1.05)
    ax2.set_title("Surface loading")
    ax2.legend(fontsize=9)
    ax2.grid(True, alpha=0.25)

    if times[-1] != 48:
        fig.suptitle(
            f"Interim results through {times[-1]:g} s of 48 s", color="#a33527"
        )
    fig.savefig("kelvin_series.png", dpi=200)


render()
