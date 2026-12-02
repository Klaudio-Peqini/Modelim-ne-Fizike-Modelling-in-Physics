"""Vlerësimi i konstantës kohore nga shkarkimi i një kondensatori.

Detyrë. Zvogëloni END_TIME_S nga 3.5 në 1.2 s. Krahasoni pasigurinë
e konstantës kohore dhe korrelacionin e saj me tensionin asimptotik.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import optimize

TRUE_AMPLITUDE_V = 3.0
TRUE_TAU_S = 0.70
TRUE_BASELINE_V = 0.07
END_TIME_S = 3.5
SEED = 202


def rc_voltage(time_s, amplitude_V, tau_s, baseline_V):
    """Tensioni gjatë shkarkimit në kohën time_s."""
    return baseline_V + amplitude_V * np.exp(-time_s / tau_s)


def main():
    # Të dhënat
    rng = np.random.default_rng(SEED)
    rc_time_s = np.linspace(0, END_TIME_S, 61)
    rc_truth = np.array([TRUE_AMPLITUDE_V, TRUE_TAU_S, TRUE_BASELINE_V])
    rc_sigma_V = 0.025 + 0.020 * np.exp(-rc_time_s / 0.60)
    rc_measurements = pd.DataFrame(
        {
            "time_s": rc_time_s,
            "voltage_V": rc_voltage(rc_time_s, *rc_truth) + rng.normal(0, rc_sigma_V),
            "sigma_V": rc_sigma_V,
        }
    )

    # Analiza
    rc_observed = rc_measurements["voltage_V"].to_numpy()
    rc_fit, rc_covariance = optimize.curve_fit(
        rc_voltage, rc_time_s, rc_observed,
        p0=(max(rc_observed[0] - rc_observed[-1], 0.05), 1.0, rc_observed[-1]),
        bounds=([0, 1e-6, -np.inf], [np.inf, np.inf, np.inf]),
        sigma=rc_sigma_V, absolute_sigma=True,
    )
    rc_standard_errors = np.sqrt(np.diag(rc_covariance))
    rc_measurements = rc_measurements.assign(
        fit_V=rc_voltage(rc_time_s, *rc_fit),
        normalized_residual=(rc_observed - rc_voltage(rc_time_s, *rc_fit)) / rc_sigma_V,
    )
    rc_parameters = pd.DataFrame(
        {"Vlerësimi": rc_fit, "Pasiguria standarde": rc_standard_errors, "Referenca": rc_truth},
        index=["V₀ / V", "τ / s", "V∞ / V"],
    )
    rc_reduced_chi2 = rc_measurements["normalized_residual"].pow(2).sum() / (len(rc_time_s) - 3)
    rc_correlation = rc_covariance[1, 2] / (rc_standard_errors[1] * rc_standard_errors[2])
    print(rc_parameters.round(4).to_string())
    print(f"χ² i reduktuar {rc_reduced_chi2:.3f}. Korrelacioni τ me V∞ {rc_correlation:+.3f}.")

    # Grafikët
    fig, (fit_ax, residual_ax) = plt.subplots(
        2, 1, figsize=(8.5, 5.3), sharex=True, layout="constrained"
    )
    fit_ax.errorbar(
        rc_time_s, rc_observed, yerr=rc_sigma_V, fmt=".", capsize=2,
        color="#246080", alpha=0.7, label="Matjet ± 1σ",
    )
    fit_ax.plot(rc_time_s, rc_measurements["fit_V"], color="#b7502c", label="Përshtatja RC")
    fit_ax.set(ylabel="Tensioni / V")
    fit_ax.legend()
    residual_ax.scatter(rc_time_s, rc_measurements["normalized_residual"], s=20, color="#246080")
    residual_ax.axhline(0, color="0.4", linewidth=1)
    residual_ax.axhspan(-1, 1, color="#b4c9a2", alpha=0.28)
    residual_ax.set(xlabel="Koha / s", ylabel="Mbetja e normalizuar")
    plt.show()


if __name__ == "__main__":
    main()
