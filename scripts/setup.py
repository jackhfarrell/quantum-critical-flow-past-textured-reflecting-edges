"""Draw the sample, reflecting branes, and horizon for Fig. 1."""

import numpy as np
import revtex as rt
from matplotlib.patches import Polygon
from style import BLUE, plt

from patterned_edges.paths import FIGURES, staged_file


def tint(color, strength):
    return (1 - strength) + strength * np.asarray(color)


HALF, DEPTH = 1.0, 1.15
PITCH, HEIGHT = 0.62, 0.075


def rough(x):
    return HEIGHT * (
        np.sin(2 * np.pi * x / PITCH)
        + 0.45 * np.sin(2 * np.pi * x / (0.55 * PITCH) + 0.7)
    )


def brane(ax):
    """Draw the channel from inside the bulk, with the sample above and the horizon below."""
    blue = BLUE
    camera_x, camera_z, length = -1.45, 0.42, 3.6

    def project(x, y, z):
        x, y, z = np.broadcast_arrays(x, y, z)
        d = x - camera_x
        return np.stack([y / d, -(z - camera_z) / d], axis=-1)

    def half_width(x, z):
        inset = 0.26 * (1 - np.exp(-2.6 * z))
        return HALF - inset + rough(x) * np.exp(-2.4 * z)

    def right(x, z):
        return project(x, half_width(x, z), z)

    def left(x, z):
        return project(x, -half_width(x, z), z)

    def fill(points, color, **kw):
        ax.add_patch(
            Polygon(points, closed=True, facecolor=color, edgecolor="none", **kw)
        )

    def stroke(points, color="0.2", **kw):
        ax.plot(*points.T, color=color, solid_capstyle="round", **kw)

    x, z = np.linspace(0, length, 600), np.linspace(0, DEPTH, 120)
    ceiling = np.vstack([left(x, 0), right(x[::-1], 0)])
    fill(ceiling, "0.94")
    for wall in (left, right):
        fill(
            np.vstack(
                [wall(x, 0), wall(length, z), wall(x[::-1], DEPTH), wall(0, z[::-1])]
            ),
            tint(blue, 0.22),
        )
        for xx in np.arange(0.25 * PITCH, length, PITCH):
            stroke(wall(xx, z[:85]), blue, lw=0.7, alpha=0.5)
    fill(np.vstack([left(x, DEPTH), right(x[::-1], DEPTH)]), tint(blue, 0.08))
    for fraction in np.linspace(-0.6, 0.6, 5):
        path = project(x, fraction * half_width(x, DEPTH), DEPTH)
        stroke(path, blue, lw=0.8)
        ax.annotate(
            "",
            path[200],
            path[120],
            arrowprops={
                "arrowstyle": "-|>",
                "color": blue,
                "lw": 0.8,
                "mutation_scale": 7,
            },
        )

    # Dash the far cross-section so it reads behind the reflecting walls
    for xx, style in ((0, "-"), (length, (0, (2, 2)))):
        lw = 0.9 if xx == 0 else 0.6
        stroke(left(xx, z), lw=lw, ls=style)
        stroke(right(xx, z), lw=lw, ls=style)
        stroke(np.vstack([left(xx, 0), right(xx, 0)]), lw=lw, ls=style)
        stroke(np.vstack([left(xx, DEPTH), right(xx, DEPTH)]), lw=lw, ls=style)
    stroke(left(x, DEPTH), lw=0.6)
    stroke(right(x, DEPTH), lw=0.6)
    stroke(left(x, 0), blue, lw=1.6)
    stroke(right(x, 0), blue, lw=1.6)

    ax.text(*project(1.0, 0, 0), r"Sample, $z=0$", ha="center", va="center")
    ax.text(
        *project(0, 0, DEPTH) + [0, -0.03], r"Horizon, $z=z_h$", ha="center", va="top"
    )
    ax.text(
        *(left(0, 0.5 * DEPTH) + [-0.06, 0]),
        "Reflecting\nbrane",
        ha="right",
        va="center",
        linespacing=1.1,
    )
    ax.text(
        *(right(0, 0.5 * DEPTH) + [0.06, 0]),
        "Reflecting\nbrane",
        ha="left",
        va="center",
        linespacing=1.1,
    )
    ax.set_aspect("equal")
    ax.axis("off")


def setup():
    fig = plt.figure(figsize=(rt.SINGLE_COLUMN, 1.92), dpi=240)
    brane(fig.add_axes([0.0, 0.0, 1.0, 1.0]))
    rt.fit_to_canvas(fig)
    with staged_file(FIGURES / "setup.pdf") as path:
        fig.savefig(path)
    plt.close(fig)


if __name__ == "__main__":
    setup()
