"""Vlerësimi i kohës së kalimit të një pragu termik.

Detyrë. Ndryshoni THRESHOLD_C në 26 °C dhe më pas në 31 °C. Gjeni çiftin
e matjeve që kufizon kalimin dhe krahasoni gabimet e të dy metodave.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import interpolate, optimize

THRESHOLD_C = 28.0
AMBIENT_C = 20.0
HEATING_RISE_C = 13.0
HEATING_TIME_S = 2.5


def reference_temperature(time_s):
    """Temperatura e modelit sintetik në kohën time_s."""
    return AMBIENT_C - HEATING_RISE_C * np.expm1(-time_s / HEATING_TIME_S)


def main():
    # Të dhënat
    heating_times_s = np.array([0.0, 0.45, 1.10, 1.85, 3.10, 5.40, 7.50])
    heating_measurements = pd.DataFrame(
        {
            "time_s": heating_times_s,
            "temperature_C": reference_temperature(heating_times_s),
        }
    )
    heating_values_C = heating_measurements["temperature_C"].to_numpy()

    # Analiza
    if not heating_values_C[0] < THRESHOLD_C < heating_values_C[-1]:
        raise ValueError("Zgjidhni një prag brenda intervalit të temperaturave të matura.")
    upper_index = heating_measurements["temperature_C"].searchsorted(THRESHOLD_C)
    threshold_bracket_s = tuple(heating_measurements["time_s"].iloc[upper_index - 1:upper_index + 1])
    heating_pchip = interpolate.PchipInterpolator(heating_times_s, heating_values_C, extrapolate=False)
    threshold_linear_s = optimize.root_scalar(
        lambda time_s: np.interp(time_s, heating_times_s, heating_values_C) - THRESHOLD_C,
        bracket=threshold_bracket_s, method="brentq",
    ).root
    threshold_pchip_s = optimize.root_scalar(
        lambda time_s: heating_pchip(time_s) - THRESHOLD_C,
        bracket=threshold_bracket_s, method="brentq",
    ).root
    threshold_true_s = -HEATING_TIME_S * np.log1p(-(THRESHOLD_C - AMBIENT_C) / HEATING_RISE_C)
    threshold_result = pd.DataFrame(
        {"Koha / s": [threshold_linear_s, threshold_pchip_s]},
        index=["Linear", "PCHIP"],
    )
    threshold_result["Gabimi / s"] = threshold_result["Koha / s"] - threshold_true_s
    print(f"Pragu {THRESHOLD_C:.1f} °C. Intervali i kërkimit {threshold_bracket_s} s.")
    print(f"Koha e referencës {threshold_true_s:.4f} s.")
    print(threshold_result.round(4).to_string())

    # Grafikët
    fig, ax = plt.subplots(figsize=(8, 4.2), layout="constrained")
    dense_times_s = np.linspace(heating_times_s[0], heating_times_s[-1], 501)
    ax.plot(dense_times_s, np.interp(dense_times_s, heating_times_s, heating_values_C),
            "--", color="#b7502c", label="Interpolimi linear")
    ax.plot(dense_times_s, heating_pchip(dense_times_s), color="#246080", label="PCHIP")
    ax.scatter(heating_times_s, heating_values_C, color="0.25", s=25, zorder=3, label="Matjet")
    ax.axhline(THRESHOLD_C, color="0.35", linestyle=":", label="Pragu")
    ax.axvspan(*threshold_bracket_s, color="#b4c9a2", alpha=0.27)
    ax.scatter([threshold_linear_s, threshold_pchip_s], [THRESHOLD_C, THRESHOLD_C],
               color=["#b7502c", "#246080"], s=32, zorder=4)
    ax.set(xlabel="Koha / s", ylabel="Temperatura / °C")
    ax.legend()
    plt.show()


if __name__ == "__main__":
    main()
