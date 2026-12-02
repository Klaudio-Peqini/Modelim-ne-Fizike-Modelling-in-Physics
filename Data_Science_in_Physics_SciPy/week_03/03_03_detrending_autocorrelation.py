"""Tendenca dhe autokorrelacioni në një seri të zhvendosjes.

Detyrë. Vendosni DRIFT_MM_PER_S = 0. Krahasoni mesataret në intervale
prej 20 s dhe funksionet e autokorrelacionit.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import signal

DISPLACEMENT_RATE_HZ = 20
RECORD_LENGTH_S = 80
DRIFT_MM_PER_S = 0.035
MEMORY = 0.65
MAX_LAG_S = 8
SEED = 303


def sample_autocorrelation(values, max_lag):
    """Autokorrelacioni me qendërzim dhe normalizim në zhvendosjen zero."""
    centered = values - values.mean()
    correlation = signal.correlate(centered, centered, mode="full", method="auto")
    zero_lag = values.size - 1
    return correlation[zero_lag:zero_lag + max_lag + 1] / correlation[zero_lag]


def main():
    # Të dhënat
    rng = np.random.default_rng(SEED)
    displacement_time_s = np.arange(DISPLACEMENT_RATE_HZ * RECORD_LENGTH_S) / DISPLACEMENT_RATE_HZ
    burn_in = 120
    fluctuations_mm = signal.lfilter(
        [1], [1, -MEMORY],
        rng.normal(0, 0.20, size=displacement_time_s.size + burn_in),
    )[burn_in:]
    displacement = pd.DataFrame(
        {"position_mm": DRIFT_MM_PER_S * displacement_time_s + fluctuations_mm},
        index=pd.to_timedelta(displacement_time_s, unit="s"),
    )

    # Analiza
    displacement["detrended_mm"] = signal.detrend(displacement["position_mm"].to_numpy())
    displacement_blocks = displacement.resample("20s").agg(["mean", "std"])
    running_average_mm = displacement["position_mm"].rolling("6s").mean()
    max_lag = min(round(MAX_LAG_S * DISPLACEMENT_RATE_HZ), len(displacement) - 1)
    lag_time_s = np.arange(max_lag + 1) / DISPLACEMENT_RATE_HZ
    acf_table = pd.DataFrame(
        {
            "raw": sample_autocorrelation(displacement["position_mm"].to_numpy(), max_lag),
            "detrended": sample_autocorrelation(displacement["detrended_mm"].to_numpy(), max_lag),
        },
        index=pd.Index(lag_time_s, name="lag_s"),
    )
    print("Përmbledhja e matjeve dhe e mbetjeve sipas intervaleve 20 s")
    print(displacement_blocks.round(3).to_string())
    print(f"Autokorrelacioni në zhvendosjen {lag_time_s[1]:.2f} s")
    print(acf_table.iloc[1].round(3).to_string())

    # Grafikët
    fig, (trace_ax, acf_ax) = plt.subplots(
        2, 1, figsize=(9, 6), layout="constrained"
    )
    trace_ax.plot(displacement_time_s, displacement["position_mm"], color="#83aac3",
                  alpha=0.85, label="Matjet me tendencë")
    trace_ax.plot(displacement_time_s, running_average_mm, color="#b7502c",
                  label="Mesatarja rrëshqitëse 6 s")
    trace_ax.plot(displacement_time_s, displacement["detrended_mm"], color="#246080",
                  alpha=0.62, label="Pas heqjes së tendencës")
    trace_ax.set(xlabel="Koha / s", ylabel="Zhvendosja / mm")
    trace_ax.legend(ncol=2)
    acf_ax.plot(acf_table.index, acf_table["raw"], color="#b7502c", label="Matjet me tendencë")
    acf_ax.plot(acf_table.index, acf_table["detrended"], color="#246080", label="Pas heqjes")
    acf_ax.axhline(0, color="0.5", linewidth=0.8)
    acf_ax.set(xlabel="Zhvendosja kohore / s", ylabel="Autokorrelacioni")
    acf_ax.legend()
    acf_ax.grid(alpha=0.2)
    plt.show()


if __name__ == "__main__":
    main()
