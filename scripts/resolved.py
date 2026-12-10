"""Plot the resolved charged channels and their predictions for Fig. 4."""

import revtex as rt
from matplotlib.legend_handler import HandlerTuple
from style import BLUE, OPEN, ORANGE, load, plt, save


def resolved(data):
    """Compare resolved charged strips with the clean response."""
    k = data["resolved_k_over_T"]
    fig = plt.figure(figsize=(rt.SINGLE_COLUMN, 3.65))
    top = fig.add_axes([0.16, 0.62, 0.8, 0.345])
    bottom = fig.add_axes([0.16, 0.10, 0.8, 0.345])
    top.axhline(data["curve_incoherent"][0], color=ORANGE)
    top.plot(data["curve_k_over_T"], data["curve_drift"], color=BLUE)
    top.plot(k, data["resolved_incoherent"], "s", mec=ORANGE, **OPEN)
    top.plot(k, data["resolved_drift"], "o", mec=BLUE, **OPEN)
    top.text(17.0, 0.90, "Incoherent current", color=ORANGE, ha="right", va="top")
    top.text(6.2, 0.33, "Drift", color=BLUE, ha="left", va="bottom")
    top.set(
        xlim=(0, 17.5),
        ylim=(-0.06, 1.14),
        xticks=[0, 4, 8, 12, 16],
        xlabel=r"Wave number $k/T$",
        ylabel="Relative to classical",
    )
    top.set_yticks([0, 0.5, 1], ["0", "0.5", "1"])
    colors = rt.trace_colors(2, "flare")
    handles = []
    for j, (color, marker) in enumerate(zip(colors, ("o", "s"), strict=True)):
        (curve,) = bottom.semilogy(
            data["density_curve_temperature"],
            data["density_curve_resistance"][j],
            color=color,
        )
        (points,) = bottom.semilogy(
            data["density_resolved_temperature"],
            data["density_resolved_resistance"][j],
            marker,
            mec=color,
            **OPEN,
        )
        handles.append((curve, points))
    bottom.legend(
        handles,
        (r"$k=8T_0$", r"$k=16T_0$"),
        handler_map={tuple: HandlerTuple(ndivide=1)},
        loc="upper left",
        fontsize=8,
        handlelength=2,
        borderaxespad=0.75,
        labelspacing=0.2,
        frameon=False,
    )
    bottom.axvline(data["crossing"], color="0.55", ls=":", lw=rt.GUIDE_WIDTH, zorder=0)
    bottom.set(
        xlim=(0.97, 2.03),
        ylim=(0.02, 5),
        xticks=[1, 1.25, 1.5, 1.75, 2],
        xlabel=r"Temperature $T/T_0$",
        ylabel=r"$r_k/(g_F^2a^2T_0^3)$",
    )
    bottom.set_xticks([1, 1.25, 1.5, 1.75, 2], ["1", "1.25", "1.5", "1.75", "2"])
    bottom.set_yticks([0.1, 1], ["0.1", "1"])
    bottom.minorticks_off()
    top.text(0.03, 0.06, "(a)", transform=top.transAxes)
    bottom.text(0.97, 0.06, "(b)", transform=bottom.transAxes, ha="right")
    for ax in (top, bottom):
        ax.yaxis.set_label_coords(-0.13, 0.5)
    save(fig, "resolved")


if __name__ == "__main__":
    resolved(load("resolved"))
