import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.colorbar import ColorbarBase
from matplotlib.patches import Patch
from PIL import Image

titles = [
    "Kelvin lattice",
    "Aqueous pH",
    r"Dissolved Mn$^{2+}$ / $C_{\rm in}$",
    r"Mg$^{2+}$ excess [$\mu$mol L$^{-1}$]",
    r"Sorbed Mn gain [nmol m$^{-2}$]",
    r"Sorbed Mg loss [nmol m$^{-2}$]",
]
bars = [
    None,
    ("YlOrRd_r", [6.79, 6.85, 6.90, 6.95, 7.00]),
    ("cividis", [0, 0.25, 0.50, 0.75, 1]),
    ("viridis", [0, 1, 2, 3, 4, 5.4]),
    ("magma", [0, 10, 20, 30, 40, 54]),
    ("plasma", [0, 7, 14, 21, 28]),
]
for cols, order, stem in [(3, [0, 2, 3, 1, 4, 5], "kelvin_6s")]:
    rows = 6 // cols
    fig = plt.figure(figsize=(cols * 3.6, rows * 3.98))
    for j, i in enumerate(order):
        col = j % cols
        row = rows - 1 - j // cols

        def rect(x, y, w, h):
            return [(col + x) / cols, (row + y) / rows, w / cols, h / rows]

        ax = fig.add_axes(rect(0.005, 0.17, 0.99, 0.765))
        ax.imshow(Image.open(f"field6_{i}.png").crop((160, 184, 882, 875)))
        ax.axis("off")
        fig.text(
            (col + 0.055) / cols,
            (row + 0.953) / rows,
            "(" + chr(97 + j) + ")",
            fontweight="bold",
            fontsize=11,
            va="center",
        )
        fig.text(
            (col + 0.53) / cols,
            (row + 0.953) / rows,
            titles[i],
            fontsize=11,
            ha="center",
            va="center",
        )
        if i:
            cmap, ticks = bars[i]
            cb = ColorbarBase(
                fig.add_axes(rect(0.14, 0.122, 0.72, 0.033)),
                cmap=plt.get_cmap(cmap),
                norm=Normalize(ticks[0], ticks[-1]),
                ticks=ticks,
                orientation="horizontal",
            )
            cb.ax.tick_params(labelsize=9, pad=3, length=3, width=0.7)
            cb.outline.set_linewidth(0.5)
        else:
            fig.legend(
                handles=[
                    Patch(color="#1a5caa", label="Micropore"),
                    Patch(color="#777", label="Pore"),
                ],
                loc="center",
                bbox_to_anchor=((col + 0.5) / cols, (row + 0.115) / rows),
                frameon=False,
                ncol=2,
                fontsize=10,
                handlelength=1.1,
            )
    fig.savefig(stem + ".png", dpi=300, bbox_inches="tight", pad_inches=0.09)
