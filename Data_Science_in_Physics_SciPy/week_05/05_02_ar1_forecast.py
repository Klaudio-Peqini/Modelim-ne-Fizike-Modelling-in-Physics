"""Parashikimi një hap përpara i një anomalie termike të simuluar.

Detyrë. Ndryshoni TRUE_PHI nga 0.74 në 0.40. Krahasoni gabimet e
modelit dhe të parashikimit që përdor vlerën e fundit të vëzhguar.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import linalg, signal

TRUE_PHI = 0.74
TRAIN_FRACTION = 0.7
THERMAL_SERIES_SAMPLES = 640
SEED = 502


def main():
    # Të dhënat
    rng = np.random.default_rng(SEED)
    burn_in = 150
    innovations_K = rng.normal(0, 0.22, THERMAL_SERIES_SAMPLES + burn_in)
    thermal_series_K = signal.lfilter([1], [1, -TRUE_PHI], innovations_K)[burn_in:]
    thermal_times = pd.date_range("2025-01-15 08:00", periods=THERMAL_SERIES_SAMPLES,
                                  freq="min", tz="UTC")
    thermal_data = pd.DataFrame({"anomaly_K": thermal_series_K}, index=thermal_times)
    thermal_data["lag_K"] = thermal_data["anomaly_K"].shift(1)

    # Analiza
    boundary = int(len(thermal_data) * TRAIN_FRACTION)
    train = thermal_data.iloc[:boundary].dropna()
    test = thermal_data.iloc[boundary:].copy()
    train_matrix = np.column_stack((np.ones(len(train)), train["lag_K"].to_numpy()))
    ar_parameters, _, _, _ = linalg.lstsq(train_matrix, train["anomaly_K"].to_numpy())
    ar_intercept_K, estimated_phi = ar_parameters
    test["AR(1)"] = ar_intercept_K + estimated_phi * test["lag_K"]
    test["Vlera e fundit"] = test["lag_K"]
    error_K = test[["AR(1)", "Vlera e fundit"]].sub(test["anomaly_K"], axis="index")
    forecast_scores = pd.DataFrame(
        {"RMSE / K": error_K.pow(2).mean().pow(0.5), "MAE / K": error_K.abs().mean()}
    )
    forecast_max_lag = min(20, len(test) - 1)
    forecast_acfs = {}
    for name, values in error_K.items():
        centered = (values - values.mean()).to_numpy()
        autocorrelation = signal.correlate(centered, centered, mode="full")
        zero = centered.size - 1
        forecast_acfs[name] = autocorrelation[zero:zero + forecast_max_lag + 1] / autocorrelation[zero]
    print(f"φ i referencës {TRUE_PHI:.3f}. φ i vlerësuar {estimated_phi:.3f}.")
    print(f"Trajnim deri në {train.index[-1]}. Testim nga {test.index[0]}.")
    print(f"Rreshta në trajnim {len(train)}. Parashikime një hap {len(test)}.")
    print(forecast_scores.round(4).to_string())

    # Grafikët
    fig, (forecast_ax, residual_ax) = plt.subplots(2, 1, figsize=(9, 6), layout="constrained")
    view = test.iloc[:75]
    view_time_min = (view.index - test.index[0]).total_seconds() / 60
    forecast_ax.plot(view_time_min, view["anomaly_K"], color="0.35", linewidth=1.5, label="Matjet")
    forecast_ax.plot(view_time_min, view["AR(1)"], color="#246080", label="AR(1)")
    forecast_ax.plot(view_time_min, view["Vlera e fundit"], "--", color="#b7502c", label="Vlera e fundit")
    forecast_ax.set(xlabel="Koha nga fillimi i testimit / min", ylabel="Anomalia termike / K")
    forecast_ax.legend(ncol=3)
    lag_min = np.arange(1, forecast_max_lag + 1)
    residual_ax.plot(lag_min, forecast_acfs["AR(1)"][1:], "o-", color="#246080", label="AR(1)")
    residual_ax.plot(lag_min, forecast_acfs["Vlera e fundit"][1:], "o--", color="#b7502c",
                     label="Vlera e fundit")
    residual_ax.axhline(0, color="0.45", linewidth=0.8)
    residual_ax.set(xlabel="Zhvendosja kohore / min", ylabel="Autokorrelacioni i gabimit")
    residual_ax.grid(alpha=0.2)
    residual_ax.legend()
    plt.show()


if __name__ == "__main__":
    main()
