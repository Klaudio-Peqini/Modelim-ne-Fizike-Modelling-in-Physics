"""Përshtatja lineare V = R I + b me dy regjime pasigurie.

Detyrë. Vendosni STD_HIGH_V = 0.12 dhe më pas 0.30. Krahasoni pjerrësitë,
mbetjet e normalizuara dhe shumën e katrorëve të tyre për të dy modelet.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import linalg

TRUE_RESISTANCE_OHM = 8.20
TRUE_OFFSET_V = 0.080
STD_LOW_V = 0.035
STD_HIGH_V = 0.160
RANGE_BOUNDARY_A = 0.205
SEED = 201


def main():
    # Të dhënat
    rng = np.random.default_rng(SEED)
    current_A = np.linspace(0.025, 0.40, 32)
    high_range = current_A >= RANGE_BOUNDARY_A
    sigma_voltage_V = np.where(high_range, STD_HIGH_V, STD_LOW_V)
    reference_voltage_V = TRUE_RESISTANCE_OHM * current_A + TRUE_OFFSET_V
    calibration = pd.DataFrame(
        {
            "current_A": current_A,
            "voltage_V": reference_voltage_V + rng.normal(0, sigma_voltage_V),
            "sigma_V": sigma_voltage_V,
            "range": np.where(high_range, "Rrymë e lartë", "Rrymë e ulët"),
        }
    )

    # Analiza
    observed_voltage = calibration["voltage_V"].to_numpy()
    design = np.column_stack((calibration["current_A"].to_numpy(), np.ones(len(calibration))))
    fit_unweighted, _, _, _ = linalg.lstsq(design, observed_voltage)
    fit_weighted, _, _, _ = linalg.lstsq(
        design / sigma_voltage_V[:, None], observed_voltage / sigma_voltage_V
    )
    calibration = calibration.assign(
        residual_unweighted=(observed_voltage - design @ fit_unweighted) / sigma_voltage_V,
        residual_weighted=(observed_voltage - design @ fit_weighted) / sigma_voltage_V,
    )
    calibration_models = pd.DataFrame(
        [fit_unweighted, fit_weighted], index=["Pa pesha", "Me pesha"], columns=["R_ohm", "b_V"]
    )
    residual_columns = ["residual_unweighted", "residual_weighted"]
    chi2_unweighted, chi2_weighted = calibration[residual_columns].pow(2).sum()
    residual_rms_by_range = calibration.groupby("range")[residual_columns].agg(
        lambda values: np.sqrt(np.mean(values**2))
    )
    print(calibration_models.round(4).to_string())
    print(f"Referenca R = {TRUE_RESISTANCE_OHM:.2f} Ω. b = {TRUE_OFFSET_V:.3f} V.")
    print(f"χ² pa pesha {chi2_unweighted:.2f}. χ² me pesha {chi2_weighted:.2f}.")
    print(residual_rms_by_range.round(3).to_string())

    # Grafikët
    fig, (fit_ax, residual_ax) = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    fit_ax.errorbar(
        current_A, observed_voltage, yerr=sigma_voltage_V, fmt=".", color="0.35",
        alpha=0.7, label="Matjet ± 1σ",
    )
    fit_ax.plot(current_A, design @ fit_unweighted, "--", color="#b7502c", label="Pa pesha")
    fit_ax.plot(current_A, design @ fit_weighted, color="#246080", label="Me pesha")
    fit_ax.set(xlabel="Rryma / A", ylabel="Tensioni / V")
    fit_ax.legend()
    for column, label, color in zip(
        residual_columns, ["Pa pesha", "Me pesha"], ["#b7502c", "#246080"]
    ):
        residual_ax.scatter(current_A, calibration[column], s=19, alpha=0.75,
                            color=color, label=label)
    residual_ax.axhline(0, color="0.4", linewidth=0.8)
    residual_ax.axvline(RANGE_BOUNDARY_A, color="0.5", linestyle=":")
    residual_ax.set(xlabel="Rryma / A", ylabel="Mbetja e normalizuar")
    residual_ax.legend()
    plt.show()


if __name__ == "__main__":
    main()
