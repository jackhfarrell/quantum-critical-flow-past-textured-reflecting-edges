"""Plot the resolved neutral walls for Figure 5."""

import revtex as rt
from style import BLUE, GREEN, OPEN, ORANGE, load, plt, save


def walls(data):
    """Compare the drag and electrical width at random and sinusoidal walls."""
    fig = plt.figure(figsize=(rt.SINGLE_COLUMN, 3.55))
    panel_height = 0.345
    top = fig.add_axes([0.17, 0.635, 0.79, panel_height])
    bottom = fig.add_axes([0.17, 0.10, 0.79, panel_height])

    temperature = data["random_curve_T"]
    top.semilogx(temperature, data["random_heat_curve"], color=BLUE)
    top.semilogx(temperature, data["random_charge_curve"], color=ORANGE)
    t = data["random_T"]
    top.semilogx(
        t,
        data["random_heat"],
        "o",
        mec=BLUE,
        label=r"Drag, $b_{\rm visc}/b$",
        **OPEN,
    )
    top.semilogx(
        t,
        data["random_charge"],
        "s",
        mec=ORANGE,
        label=r"Lost width, $\delta_J/\delta_J^{\rm cl}$",
        **OPEN,
    )
    top.set(
        xlim=(0.08, 2),
        ylim=(-0.06, 1.30),
        xlabel=r"Temperature $\xi T$",
        ylabel="Relative to classical",
    )
    top.set_xticks([0.1, 0.2, 0.5, 1, 2], ["0.1", "0.2", "0.5", "1", "2"])
    top.set_yticks([0, 0.5, 1], ["0", "0.5", "1"])

    for kT, color, marker in ((2, BLUE, "o"), (6, GREEN, "D")):
        keep = data["steep_k_over_T"] == kT
        x = data["steep_ka"][keep]
        bottom.plot(
            x,
            data["steep_heat"][keep],
            marker,
            mec=color,
            label=rf"Drag, $k={kT}T$",
            **OPEN,
        )
        width = data["steep_charge"][keep]
        if kT == 2:
            bottom.plot(x, width, "s", mec=ORANGE, **OPEN)
        else:
            bottom.plot(x, width, "+", color=ORANGE, ls="none", zorder=6)

    ka = data["classical_ka"]
    bottom.plot(ka, data["classical_stokes"], "--", color="0.35", label="Stokes drag")
    bottom.plot(ka, data["classical_ohmic"], color=ORANGE, label="Ohmic width")
    bottom.set(
        xlim=(0, 0.95),
        ylim=(0.70, 2.65),
        xlabel=r"Peak slope $ka$",
        ylabel="Relative to second order",
    )
    bottom.set_xticks([0, 0.2, 0.4, 0.6, 0.8], ["0", "0.2", "0.4", "0.6", "0.8"])
    bottom.set_yticks([1, 1.5, 2, 2.5], ["1", "1.5", "2", "2.5"])

    for ax, panel, anchor, columns in (
        (top, "(a)", (0.02, 0.78), 1),
        (bottom, "(b)", (0.13, 1), 2),
    ):
        ax.legend(
            loc="upper left",
            bbox_to_anchor=anchor,
            ncols=columns,
            fontsize=8,
            handlelength=2,
            handletextpad=0.6,
            columnspacing=1.3,
            borderaxespad=0.6,
            labelspacing=0.2,
            frameon=False,
        )
        ax.text(0.035, 0.95, panel, transform=ax.transAxes, va="top")
        ax.yaxis.set_label_coords(-0.135, 0.5)
        ax.yaxis.label.set_fontsize(9)
        ax.minorticks_off()
    save(fig, "walls")


if __name__ == "__main__":
    walls(load("walls"))
