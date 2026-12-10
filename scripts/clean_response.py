"""Regenerate the main clean-response figure from the saved data and spectra."""

import numpy as np
import revtex as rt
from style import BLUE, GREEN, ORANGE, load, plt, save


def clean_response(data):
    """Show the metric profile and compare the stress spectrum with the ripple inverse."""
    fig = plt.figure(figsize=(rt.SINGLE_COLUMN, 3.35))
    coarse = fig.add_axes([0.17, 0.71, 0.29, 0.22])
    fine = fig.add_axes([0.50, 0.71, 0.29, 0.22])
    scale = fig.add_axes([0.83, 0.71, 0.031, 0.22])
    ax = fig.add_axes([0.17, 0.12, 0.79, 0.43])

    depth, along = data["depth"], data["along"]
    for panel, wave, field in zip(
        (coarse, fine), data["profile_waves"], data["field"], strict=True
    ):
        mesh = panel.pcolormesh(
            along,
            depth,
            field,
            cmap="RdBu_r",
            vmin=-1,
            vmax=1,
            shading="auto",
            rasterized=True,
        )
        panel.set(
            ylim=(1, 0),
            xlim=(0, along[-1]),
            xticks=[0, 1, 2],
            yticks=[0, 1],
            title=rf"$q/T={wave}$",
            xlabel=r"$xT$",
        )
    coarse.set_ylabel(r"$z/z_h$")
    fine.tick_params(labelleft=False)
    fig.colorbar(mesh, cax=scale, ticks=[-1, 0, 1], label="Metric modulation")

    q = data["q_over_T"]
    ell_t = data["boltzmann_ell_T"].item()
    ax.loglog(q, data["holographic"], color=BLUE, ls="-", label="Holographic", zorder=3)
    ax.loglog(
        q,
        data["boltzmann"],
        color=ORANGE,
        ls="--",
        zorder=2.5,
        label=rf"Boltzmann, $\ell T={ell_t}$",
    )
    ax.loglog(q, data["free"], color=GREEN, ls="-.", zorder=2, label="Free Dirac")
    qr = data["reconstructed_q_over_T"]
    tail = data["tail_bound"] * qr / (2 * np.pi)
    ax.errorbar(
        qr,
        data["reconstructed"] * qr / (2 * np.pi),
        yerr=[np.zeros_like(tail), tail],
        fmt="o",
        ls="none",
        mfc="white",
        mec=BLUE,
        ecolor=BLUE,
        elinewidth=rt.GUIDE_WIDTH,
        capsize=1.6,
        capthick=rt.GUIDE_WIDTH,
        label="Ripple drag",
        zorder=4,
    )
    ax.set(
        xlim=(q[0], q[-1]),
        ylim=(0.001, 2.5),
        xlabel=r"Wave number $q/T$",
        ylabel=r"$q\mathcal S(q)/(2w)$",
    )
    ax.set_xticks([0.01, 0.1, 1, 10], ["0.01", "0.1", "1", "10"])
    ax.set_yticks([0.001, 0.01, 0.1, 1], ["0.001", "0.01", "0.1", "1"])
    ax.minorticks_off()
    ax.legend(
        loc="lower right",
        bbox_to_anchor=(0.94, 0),
        frameon=False,
        fontsize=7,
        handlelength=2.2,
        handletextpad=0.5,
        borderaxespad=0.15,
        labelspacing=0.12,
    )
    coarse.text(-0.42, 1.12, "(a)", transform=coarse.transAxes, fontsize=9)
    ax.text(0.97, 0.98, "(b)", ha="right", va="top", transform=ax.transAxes, fontsize=9)
    save(fig, "clean_response")


if __name__ == "__main__":
    clean_response(load("clean_response"))
