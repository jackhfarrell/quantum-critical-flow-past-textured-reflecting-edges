"""Plot the Gaussian-wall exponent and the single-ripple activation energy."""

import revtex as rt
from style import BLUE, GREEN, OPEN, ORANGE, load, plt, save


def freezeout(data):
    """Show the Gaussian-wall exponent and the single-ripple slope against T/k."""
    fig = plt.figure(figsize=(rt.SINGLE_COLUMN, 3.55))
    panel_height = 0.345
    top = fig.add_axes([0.17, 0.635, 0.79, panel_height])
    bottom = fig.add_axes([0.17, 0.10, 0.79, panel_height])

    xi = data["xi_T"]
    for value in (1, 4):
        top.axhline(value, color="0.65", lw=rt.GUIDE_WIDTH, ls=":", zorder=0)
    top.semilogx(
        xi, data["exponent_holographic"], color=BLUE, label="Holographic", zorder=3
    )
    ell_t = data["boltzmann_ell_T"].item()
    top.semilogx(
        xi,
        data["exponent_boltzmann"],
        "--",
        color=ORANGE,
        zorder=2.5,
        label=rf"Boltzmann, $\ell T={ell_t}$",
    )
    top.semilogx(
        xi, data["exponent_free"], "-.", color=GREEN, zorder=2, label="Free Dirac"
    )
    top.set(
        xlim=(0.03, 1000),
        ylim=(-0.20, 4.55),
        yticks=[0, 1, 2, 3, 4],
        xlabel=r"Correlation length $\xi T$",
        ylabel=r"$-\mathrm{d}\ln b/\mathrm{d}\ln T$",
    )
    top.set_xticks([0.1, 1, 10, 100, 1000], ["0.1", "1", "10", "100", "1000"])

    t, tt = data["T_over_k"], data["asymptotic_T_over_k"]
    bottom.plot(
        tt,
        data["asymptotic_holographic"],
        color="0.55",
        lw=rt.GUIDE_WIDTH,
        ls=":",
        zorder=1,
    )
    bottom.plot(
        tt,
        data["asymptotic_free_mirror"],
        color="0.55",
        lw=rt.GUIDE_WIDTH,
        ls=":",
        zorder=1,
    )
    bottom.plot(
        t,
        data["activation_holographic"],
        color=BLUE,
        ls="-",
        label="Holographic",
        zorder=3,
    )
    bottom.plot(
        t,
        data["activation_free_mirror"],
        color=ORANGE,
        ls="--",
        label="Free Dirac mirror",
    )
    bottom.plot(
        t, data["activation_flat_edge"], color=GREEN, ls="-.", label="Flat Dirac edge"
    )

    resolved = data["resolved_T_over_k"]
    shown = resolved <= 1 / 4
    bottom.plot(
        resolved[shown],
        data["activation_resolved"][shown],
        "o",
        mec=BLUE,
        **OPEN,
    )

    bottom.set(
        xlim=(0, 0.25),
        ylim=(0.30, 0.72),
        xlabel=r"Temperature $T/k$",
        ylabel=r"$\Delta_k/k$",
    )
    bottom.set_xticks(
        [0, 0.05, 0.1, 0.15, 0.2, 0.25], ["0", "0.05", "0.1", "0.15", "0.2", "0.25"]
    )
    bottom.set_yticks(
        [0.3, 0.4, 0.5, 0.6, data["alpha"].item()],
        ["0.3", "0.4", "0.5", "0.6", r"$\alpha$"],
    )

    top.text(0.035, 0.065, "(a)", transform=top.transAxes)
    bottom.text(0.035, 0.065, "(b)", transform=bottom.transAxes)
    for ax, legend_anchor in ((top, (1, 0.90)), (bottom, (0.90, 1))):
        ax.legend(
            loc="upper right",
            bbox_to_anchor=legend_anchor,
            fontsize=8,
            handlelength=2,
            borderaxespad=0.6,
            borderpad=0.12,
            labelspacing=0.13,
            frameon=False,
        )
        ax.minorticks_off()
        ax.yaxis.set_label_coords(-0.135, 0.5)
    save(fig, "freezeout")


if __name__ == "__main__":
    freezeout(load("freezeout"))
