"""Numbers for the tables in the manuscript appendices."""

import numpy as np
from scipy.integrate import quad
from scipy.special import roots_legendre

from . import response
from .dirac_termination import wall_drag
from .edge_estimates import ENTHALPY, THERMAL_NM_K, slip, wall_share, zigzag
from .paths import DATA, read_json, write_json


def activation():
    """Tabulate activation slopes at the paper's k/T values for each mirror-wall model."""
    x = np.array([10.0, 15, 20, 30])
    spectra = {
        "holographic": response.holographic_stress(),
        "free": response.free_stress,
    }
    values = {
        label: response.activation(response.attenuation(stress), x)
        for label, stress in spectra.items()
    }
    return [
        dict(k_over_T=wave, **{label: a[i] for label, a in values.items()})
        for i, wave in enumerate(x)
    ]


def short_texture():
    """Tabulate the short-texture drag from the continuum and bound bands."""
    nodes, weights = roots_legendre(300)
    t = (nodes + 1) / 2
    waves = 200 * t**2
    measure = 2 / (np.pi * ENTHALPY) * 200 * t * weights
    rows = []
    for theta in (0, np.pi / 12, np.pi / 6, np.pi / 4, np.pi / 2):
        if theta == np.pi / 2:
            continuum, bound = measure @ [zigzag(k) for k in waves], 0
        else:
            continuum, bound = measure @ np.array(
                [wall_drag(k, theta, 140, 60) for k in waves]
            )
        rows.append(
            {
                "fluid": "Dirac",
                "theta_over_pi": theta / np.pi,
                "continuum": continuum,
                "bound": bound,
                "total": continuum + bound,
            }
        )
    stress = response.holographic_stress()
    moment = 4 * quad(lambda k: k**3 * stress(k), 0, 110, limit=400)[0]
    rows.append(
        {
            "fluid": "holographic",
            "theta_over_pi": 0,
            "continuum": None,
            "bound": None,
            "total": 5 * moment / (64 * np.pi**2),
        }
    )
    return rows


def graphene():
    """Estimate slip in micrometres and heat loss for the graphene edges in the rough-wall table."""
    rows = []
    for c in (1, 0.2, 0.15, 0.1, 0):
        for height, xi in ((1, 10), (3, 20)):
            for temperature in (60, 100):
                b = slip(np.arccos(c), height, xi, 1.5, temperature)
                share, _ = wall_share(b, 1.5, temperature, width=1.0, lmr=1.5)
                rows.append(
                    {
                        "cos_theta": c,
                        "rms_nm": height,
                        "xi_nm": xi,
                        "T_K": temperature,
                        "slip_um": b,
                        "heat_loss_percent": 100 * share,
                    }
                )
    return rows


def sinusoidal_heat():
    """Estimate heat loss for an 80 nm period and 1 nm ripple height."""
    attenuation = response.attenuation(response.holographic_stress())
    k = 2 * np.pi / 80
    width, lmr = 1.0, 1.5
    rows = []
    for temperature in (60, 40):
        thermal_nm = THERMAL_NM_K / temperature
        slip_um = 1e-3 / (k**3 * attenuation(k * thermal_nm))
        viscous_um = np.sqrt(lmr * thermal_nm * 1e-3 / (4 * np.pi))
        th = np.tanh(width / (2 * viscous_um))
        lost = 2 * viscous_um / width * th / (1 + slip_um / viscous_um * th)
        rows.append(
            {"T_K": temperature, "slip_um": slip_um, "heat_loss_percent": 100 * lost}
        )
    return rows


def freezeout_convergence():
    """Compare the drag and activation slope over the intervals used in every control."""
    data = read_json(DATA / "freezeout_neutral.json")
    baseline = [rate["delta_over_k"] for rate in data["control_baseline_rates"]]
    return {
        "slope_change": {
            name: max(
                abs(rate["delta_over_k"] - ref)
                for rate, ref in zip(result["rates"], baseline, strict=True)
            )
            for name, result in data["controls"].items()
        },
        "horizon_grid_change": max(row["horizon_grid_change"] for row in data["rows"]),
        "fit_window_change": max(row["fit_window_change"] for row in data["rows"]),
    }


def axion_convergence():
    """Compare excess-drag slopes on the same temperature intervals."""
    from .calculations.axion_freezeout import activation

    data = read_json(DATA / "wall_axion_drag.json")
    pairs = {pair["x"]: pair for pair in data["main"]["pairs"]}
    return [
        {
            "control": name,
            "k_over_T_left": rate["x_left"],
            "k_over_T_right": rate["x_right"],
            "original": activation(
                pairs[rate["x_left"]], pairs[rate["x_right"]], "drag"
            ),
            "modified": rate["delta_over_k"],
        }
        for name, result in data["controls"].items()
        for rate in result["rates"]
    ]


def resistance():
    """Tabulate the simulated and predicted resistance per height squared at fixed density."""
    report = read_json(DATA / "fixed_density_crossing.json")
    clean = {row["T"]: row["C"] for row in report["prediction"]}
    rows = []
    for row in report["direct"]:
        temperature = row["T"]
        for i, (k, label) in enumerate(((8, "coarse"), (16, "fine"))):
            predicted = clean[temperature][i]
            simulated = row[label]["transport"]["C"]
            rows.append(
                {
                    "T_over_T0": temperature,
                    "k_over_T0": k,
                    "clean": predicted,
                    "simulation": simulated,
                    "residual_percent": 100 * (simulated / predicted - 1),
                }
            )
    return rows


def generate():
    """Write the appendix tables to one JSON file."""
    walls = read_json(DATA / "wall-sweeps.json")
    write_json(
        DATA / "tables.json",
        {
            "activation": activation(),
            "edges": short_texture(),
            "graphene": graphene(),
            "sinusoidal_heat": sinusoidal_heat(),
            "freezeout_convergence": freezeout_convergence(),
            "axion_convergence": axion_convergence(),
            "random": walls["random"]["rows"],
            "steep": [row for row in walls["steep"] if row["accepted"]],
            "res": resistance(),
        },
    )
