"""Colors, data loading and PDF output shared by the figure scripts."""

import numpy as np
import revtex as rt

from patterned_edges.paths import FIGURE_DATA, FIGURES, staged_file

# Select the backend before importing pyplot so scripts can run without a display
rt.apply_style()
import matplotlib.pyplot as plt

BLUE, ORANGE, GREEN = rt.trace_colors(3)
OPEN = {"ls": "none", "mfc": "white", "zorder": 5}


def save(fig, name):
    """Fit the labels inside a PDF with the manuscript column width."""
    for ax in fig.axes:
        for spine in ax.spines.values():
            if spine.spine_type == "colorbar":
                continue
            spine.set_position(("outward", -spine.get_linewidth() / 2))
    if rt.fit_to_canvas(fig, pad=0.0) >= 5e-4:
        raise RuntimeError(f"{name}: margins missed the canvas")
    with staged_file(FIGURES / f"{name}.pdf") as temporary:
        fig.savefig(temporary)
    plt.close(fig)


def load(name):
    """Read the arrays that `textured-edges figure-data` saved for one figure."""
    with np.load(FIGURE_DATA / f"{name}.npz", allow_pickle=False) as data:
        return dict(data)
