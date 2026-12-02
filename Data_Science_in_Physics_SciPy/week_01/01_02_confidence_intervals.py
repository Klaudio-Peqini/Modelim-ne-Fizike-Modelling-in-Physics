"""Intervale besimi për tensionin mesatar të një sensori.

Detyrë. Përsëriteni analizën me SAMPLE_COUNT = 96. Shqyrtoni ndryshimin
e devijimit standard të matjeve dhe të gjerësisë së intervaleve.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

TRUE_VOLTAGE_V = 2.50
READING_STD_V = 0.070
SAMPLE_COUNT = 24
CONFIDENCE = 0.95
NUM_BOOTSTRAP = 2_500
SEED = 102


def main():
    # Të dhënat
    rng = np.random.default_rng(SEED)
    voltage_readings = pd.DataFrame(
        {
            "reading": np.arange(1, SAMPLE_COUNT + 1),
            "voltage_V": rng.normal(TRUE_VOLTAGE_V, READING_STD_V, SAMPLE_COUNT),
        }
    )
    voltage_values = voltage_readings["voltage_V"].to_numpy()

    # Analiza
    mean_voltage = voltage_values.mean()
    reading_std = voltage_values.std(ddof=1)
    mean_sem = stats.sem(voltage_values)
    t_interval = stats.t.interval(
        CONFIDENCE, df=voltage_values.size - 1, loc=mean_voltage, scale=mean_sem
    )
    bootstrap_interval = stats.bootstrap(
        (voltage_values,), np.mean, n_resamples=NUM_BOOTSTRAP,
        confidence_level=CONFIDENCE, method="percentile", rng=rng,
    ).confidence_interval
    voltage_intervals = pd.DataFrame(
        [t_interval, bootstrap_interval],
        columns=["lower_V", "upper_V"],
        index=["t e Studentit", "Bootstrap"],
    ).assign(width_V=lambda frame: frame["upper_V"] - frame["lower_V"])
    print(f"Mesatarja {mean_voltage:.5f} V. Devijimi standard {reading_std:.5f} V.")
    print(f"Gabimi standard i mesatares {mean_sem:.5f} V.")
    print(voltage_intervals.round(5).to_string())

    # Grafikët
    fig, (readings_ax, interval_ax) = plt.subplots(
        1, 2, figsize=(10, 3.8), layout="constrained"
    )
    readings_ax.scatter(
        voltage_readings["reading"], voltage_readings["voltage_V"],
        s=22, color="#246080", alpha=0.8,
    )
    readings_ax.axhline(mean_voltage, color="#b7502c", label="Mesatarja e mostrës")
    readings_ax.set(xlabel="Numri rendor i matjes", ylabel="Tensioni / V")
    readings_ax.legend()
    positions = np.arange(len(voltage_intervals))
    interval_ax.hlines(
        positions, voltage_intervals["lower_V"], voltage_intervals["upper_V"],
        color="#246080", linewidth=3,
    )
    interval_ax.scatter(np.full(positions.size, mean_voltage), positions, color="#246080")
    interval_ax.axvline(
        TRUE_VOLTAGE_V, color="#b7502c", linestyle="--", label="Referenca e simulimit",
    )
    interval_ax.set(
        xlabel="Tensioni mesatar / V", title=f"Intervalet e besimit ({CONFIDENCE:.0%})",
    )
    interval_ax.set_yticks(positions, labels=voltage_intervals.index)
    interval_ax.margins(y=0.4)
    interval_ax.legend(loc="best")
    interval_ax.grid(axis="x", alpha=0.25)
    plt.show()


if __name__ == "__main__":
    main()
