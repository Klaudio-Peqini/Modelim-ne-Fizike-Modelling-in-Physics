"""Krahasimi i dy sensorëve me matje të pavarura.

Detyrë. Vendosni TRUE_DIFFERENCE_V = 0.0. Vlerësoni veçmas përputhshmërinë
me diferencën zero dhe madhësitë që mbulon intervali i besimit.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

TRUE_DIFFERENCE_V = 0.070
PRACTICAL_THRESHOLD_V = 0.030
SEED = 103


def main():
    # Të dhënat
    rng = np.random.default_rng(SEED)
    readings_a = rng.normal(2.50, 0.080, size=35)
    readings_b = rng.normal(2.50 + TRUE_DIFFERENCE_V, 0.115, size=45)
    sensor_readings = pd.DataFrame(
        {
            "sensor": np.repeat(["A", "B"], [readings_a.size, readings_b.size]),
            "voltage_V": np.concatenate((readings_a, readings_b)),
        }
    )

    # Analiza
    sensor_summary = sensor_readings.groupby("sensor")["voltage_V"].agg(
        n="size", mean_V="mean", std_V="std"
    )
    welch_comparison = stats.ttest_ind(readings_b, readings_a, equal_var=False)
    difference_V = sensor_summary.loc["B", "mean_V"] - sensor_summary.loc["A", "mean_V"]
    difference_interval = welch_comparison.confidence_interval(confidence_level=0.95)
    print(sensor_summary.round(4).to_string())
    print(f"Diferenca B − A {difference_V:+.4f} V. Vlera p {welch_comparison.pvalue:.4g}.")
    print(f"Intervali 95% [{difference_interval.low:+.4f}, {difference_interval.high:+.4f}] V.")

    # Grafikët
    fig, (samples_ax, difference_ax) = plt.subplots(
        1, 2, figsize=(10, 3.8), layout="constrained"
    )
    for position, (sensor, values) in enumerate(sensor_readings.groupby("sensor")):
        jitter = rng.uniform(-0.10, 0.10, size=len(values))
        samples_ax.scatter(
            position + jitter, values["voltage_V"], s=17, color="#246080", alpha=0.55,
        )
        samples_ax.scatter(position, sensor_summary.loc[sensor, "mean_V"], color="#b7502c")
    samples_ax.set_xticks([0, 1], labels=sensor_summary.index)
    samples_ax.set(xlabel="Sensori", ylabel="Tensioni / V", xlim=(-0.3, 1.3))
    difference_ax.axvspan(
        -PRACTICAL_THRESHOLD_V, PRACTICAL_THRESHOLD_V, color="#b4c9a2",
        alpha=0.35, label="Brenda pragut praktik",
    )
    difference_ax.axvline(0, color="0.35", linestyle="--")
    difference_ax.hlines(0, difference_interval.low, difference_interval.high,
                        color="#246080", linewidth=3, label="Intervali 95%")
    difference_ax.scatter(difference_V, 0, color="#246080")
    difference_ax.set(xlabel="Diferenca B − A / V", yticks=[], ylim=(-1, 1))
    difference_ax.legend(loc="upper right")
    plt.show()


if __name__ == "__main__":
    main()
