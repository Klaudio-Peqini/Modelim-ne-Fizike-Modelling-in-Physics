"""Riprodhon figurat e prezantimit hyrës për metodën Bootstrap."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

from bootstrap_cases import (
    ar1_measurements,
    block_sensitivity,
    grouped_measurements,
    paired_calibration,
    rc_experiment,
    relative_gain,
)
from bootstrap_demo import (
    BOOTSTRAP_SEED,
    DEFAULT_B,
    GRAY,
    NAVY,
    ORANGE,
    TEAL,
    TRUE_VOLTAGE_V,
    chart_style,
    voltage_example,
)


FIGURES = Path(__file__).resolve().parent / "figures"


def formatted(value, decimals=2):
    return f"{value:.{decimals}f}".replace(".", ",")


def save(fig, name):
    fig.savefig(FIGURES / f"{name}.pdf", bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)


def sensor_readings(voltage):
    fig, ax = plt.subplots(figsize=(5.3, 3.55), layout="constrained")
    ax.scatter(np.arange(1, len(voltage) + 1), voltage, s=30, color=TEAL, label="Leximet")
    ax.axhline(voltage.mean(), color=NAVY, linewidth=1.8, label="Mesatarja e mostrës")
    ax.axhline(TRUE_VOLTAGE_V, color=ORANGE, linestyle="--", label="Vlera e synuar")
    ax.set(xlabel="Numri i matjes", ylabel="Tensioni / V")
    ax.grid(axis="y", alpha=0.2)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.17), ncol=3, frameon=False)
    save(fig, "sensor_readings")


def with_replacement():
    values = (2.40, 2.50, 2.60)
    colors = ("#DCE9F2", "#C8E4E3", "#F2D6C8")
    fig, ax = plt.subplots(figsize=(7.9, 2.0), layout="constrained")
    ax.set(xlim=(0, 8.9), ylim=(0, 2.15))
    ax.axis("off")
    for y, heading, indices in (
        (1.55, "Mostra fillestare", (0, 1, 2)),
        (0.56, "Një rikampionim", (1, 1, 2)),
    ):
        ax.text(0.12, y, heading, va="center", fontsize=15, fontweight="bold")
        for column, index in enumerate(indices):
            left = 3.1 + column * 1.9
            ax.add_patch(Rectangle((left, y - 0.28), 1.65, 0.56,
                                   facecolor=colors[index], edgecolor="white"))
            ax.text(left + 0.825, y, f"{formatted(values[index])} V",
                    ha="center", va="center", fontsize=16)
    ax.plot([0.1, 8.75], [1.065, 1.065], color="#C7D1D9", linewidth=0.9)
    save(fig, "replacement")


def spread_and_standard_error(voltage, estimates):
    center = voltage.mean()
    reading_sd = voltage.std(ddof=1)
    mean_se = estimates.std(ddof=1)
    fig, ax = plt.subplots(figsize=(5.6, 3.25), layout="constrained")
    for y, width, color in (
        (1, reading_sd, NAVY),
        (0, mean_se, TEAL),
    ):
        ax.errorbar(center, y, xerr=width, fmt="o", ms=6, capsize=5, color=color, linewidth=2.7)
        ax.text(center + width + 0.006, y, formatted(width, 4) + " V", va="center", fontsize=11)
    ax.axvline(center, color=GRAY, linestyle=":", linewidth=1.4)
    ax.set_yticks([0, 1], labels=["Mesataret", "Leximet"])
    ax.set(xlabel="Tensioni / V", ylim=(-0.53, 1.53), xlim=(2.419, 2.633))
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", alpha=0.2)
    save(fig, "standard_error")


def confidence_interval(estimates, bounds):
    lo, hi = bounds
    fig, (hist_ax, limit_ax) = plt.subplots(
        2, 1, figsize=(5.9, 3.55), sharex=True, layout="constrained",
        gridspec_kw={"height_ratios": [3, 1]},
    )
    hist_ax.axvspan(lo, hi, color=TEAL, alpha=0.13)
    hist_ax.hist(estimates, bins=41, color="#83BEC2", edgecolor="white", linewidth=0.5)
    for bound in bounds:
        hist_ax.axvline(bound, color=TEAL, linestyle="--", linewidth=1.5)
    hist_ax.set(ylabel="Rikampionime")
    for y, left, right, color in ((1, 2.47, 2.53, GRAY), (0, lo, hi, TEAL)):
        limit_ax.hlines(y, left, right, color=color, linewidth=3)
        limit_ax.plot([left, right], [y, y], "|", color=color, markersize=9)
    limit_ax.axvspan(2.53, hi, color=ORANGE, alpha=0.18)
    limit_ax.set_yticks([0, 1], labels=["IB 95%", "Toleranca"])
    limit_ax.set(xlabel="Tensioni mesatar / V", ylim=(-0.6, 1.6))
    limit_ax.spines["left"].set_visible(False)
    limit_ax.tick_params(axis="y", length=0)
    save(fig, "confidence_interval")


def index_excerpt(voltage):
    n = len(voltage)
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    indices = rng.integers(0, n, size=(DEFAULT_B, n))
    shown = indices[:3, :5]
    fig, ax = plt.subplots(figsize=(3.30, 1.80), layout="constrained")
    ax.imshow(shown, cmap="GnBu", alpha=0.46, vmin=0, vmax=n - 1, aspect="auto")
    for row, column in np.ndindex(shown.shape):
        ax.text(column, row, str(shown[row, column]), ha="center", va="center", fontsize=13)
    ax.set_xticks(np.arange(shown.shape[1]), labels=np.arange(1, shown.shape[1] + 1))
    ax.set_yticks(np.arange(shown.shape[0]), labels=["1", "2", "3"])
    ax.set(xlabel="Tërheqja", ylabel="Rikampionimi")
    ax.tick_params(length=0, labelsize=11)
    save(fig, "indices")


def percentiles(estimates, bounds):
    values = np.sort(estimates)
    fraction = np.arange(1, values.size + 1) / values.size
    fig, ax = plt.subplots(figsize=(3.25, 1.92), layout="constrained")
    ax.plot(values, 100 * fraction, color=TEAL, linewidth=2.2)
    for x, y in zip(bounds, (2.5, 97.5)):
        ax.hlines(y, values[0] - 0.003, x, color=ORANGE, ls="--", linewidth=1.3)
        ax.vlines(x, 0, y, color=ORANGE, ls="--", linewidth=1.3)
        ax.scatter(x, y, color=ORANGE, s=21, zorder=3)
    ax.set_yticks([2.5, 50, 97.5], labels=["2,5", "50", "97,5"])
    ax.set(xlabel="Mesatarja / V", ylabel="Përqindja / %", ylim=(-4, 104))
    save(fig, "percentiles")


def resampling_units():
    fig, ax = plt.subplots(figsize=(4.8, 3.55), layout="constrained")
    ax.set(xlim=(0, 7.1), ylim=(-0.55, 3.65))
    ax.axis("off")
    for y, label, count, start, end in (
        (3, "Lexim", 7, 3, 3),
        (2, "Çift", 6, 2, 3),
        (1, "Seancë", 9, 3, 5),
        (0, "Bllok kohor", 9, 2, 5),
    ):
        ax.text(0.03, y, label, va="center", fontsize=14, fontweight="bold")
        x = np.linspace(2.62, 6.72, count)
        if label in ("Çift", "Seancë"):
            unit_size = end - start + 1
            for first in range(0, count, unit_size):
                last = first + unit_size - 1
                ax.add_patch(Rectangle((x[first] - 0.23, y - 0.28),
                                       x[last] - x[first] + 0.46, 0.56,
                                       facecolor="none", edgecolor="#D9E2E6", linewidth=0.9))
        ax.add_patch(Rectangle((x[start] - 0.23, y - 0.28),
                               x[end] - x[start] + 0.46, 0.56,
                               facecolor="#CDE9E8", edgecolor=TEAL, linewidth=1.2))
        if label == "Bllok kohor":
            locations = y + np.array([0.02, -0.13, 0.01, 0.12, 0.09, -0.07, 0.03, 0.11, -0.08])
            ax.plot(x, locations, color=GRAY, linewidth=1.25)
        else:
            locations = np.full(count, y)
        selected = (np.arange(count) >= start) & (np.arange(count) <= end)
        ax.scatter(x, locations, color=np.where(selected, TEAL, "#A8B6BD"), s=39, zorder=3)
        if y:
            ax.plot([0.02, 7.0], [y - 0.5, y - 0.5], color="#E2E8EC", linewidth=0.7)
    save(fig, "resampling_units")


def paired_reading_plot(readings):
    a = readings["sensor_A_V"]
    b = readings["sensor_B_V"]
    limits = np.array([min(a.min(), b.min()), max(a.max(), b.max())])
    fig, ax = plt.subplots(figsize=(3.3, 2.1), layout="constrained")
    ax.plot(limits, limits, linestyle="--", color=GRAY, linewidth=1.2)
    ax.scatter(a, b, color=TEAL, s=20)
    ax.set(xlabel="Sensori A / V", ylabel="Sensori B / V")
    ax.grid(alpha=0.15)
    save(fig, "paired_readings")


def rc_fit_plot(data):
    fig, ax = plt.subplots(figsize=(3.3, 2.1), layout="constrained")
    ax.scatter(data["time_s"], data["voltage_V"], s=13, color=TEAL, label="Matjet")
    ax.plot(data["time_s"], data["fitted_V"], color=NAVY, linewidth=1.5, label="Kurba e përshtatur")
    ax.set(xlabel="Koha / s", ylabel="Tensioni / V")
    ax.legend(loc="upper right", frameon=False, fontsize=9)
    save(fig, "rc_fit")


def block_excerpt(series):
    length = 32
    n = len(series)
    starts = np.random.default_rng(908).integers(n, size=(n + length - 1) // length)
    start = starts[starts + length > n][0]
    stop = start + length
    fig, ax = plt.subplots(figsize=(3.30, 2.0), layout="constrained")
    ax.plot(np.arange(n), series, color=TEAL, lw=1.05)
    ax.axvspan(start - 0.5, n - 0.5, color=ORANGE, alpha=0.23)
    ax.axvspan(-0.5, stop - n - 0.5, color=ORANGE, alpha=0.23)
    ax.set(xlabel="Indeksi i matjes", ylabel="Tensioni / V",
           xlim=(-0.5, n - 0.5), xticks=[0, 60, 120, 180, n - 1])
    save(fig, "block_excerpt")


def lab_intervals(default_values, default_intervals):
    examples = [(24, 10_000, default_values.mean(), default_intervals.loc["Percentila"])]
    for n, replicates in ((24, 500), (96, 10_000)):
        values, _, intervals = voltage_example(n=n, n_resamples=replicates)
        examples.append((n, replicates, values.mean(), intervals.loc["Percentila"]))

    fig, ax = plt.subplots(figsize=(5.2, 3.1), layout="constrained")
    for index, (_, _, center, interval) in enumerate(examples):
        y = len(examples) - 1 - index
        color = TEAL if index != 1 else ORANGE
        left, right = interval["lower_V"], interval["upper_V"]
        ax.hlines(y, left, right, linewidth=3.1, color=color)
        ax.plot([left, right], [y, y], "|", ms=9, color=color)
        ax.plot(center, y, "o", ms=5, color=NAVY)
    labels = [f"{n} matje\n{replicates:,} rikampionime".replace(",", " ")
              for n, replicates, _, _ in reversed(examples)]
    ax.set_yticks(np.arange(len(examples)), labels=labels)
    ax.set(xlabel="Intervali për tensionin mesatar / V", ylim=(-0.62, 2.62))
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", alpha=0.18)
    save(fig, "lab_intervals")


def case_results(group_se, tau_star, block_se):
    fig, (groups_ax, rc_ax, blocks_ax) = plt.subplots(1, 3, figsize=(8.6, 2.55),
                                                     layout="constrained")
    labels = ["Lexime", "Seanca"]
    y = np.arange(len(labels))
    values = 1_000 * group_se[labels].to_numpy()
    groups_ax.barh(y, values, color=[ORANGE, TEAL], height=0.54)
    for i, value in enumerate(values):
        groups_ax.text(value + 0.35, i, formatted(value, 1), va="center", fontsize=10)
    groups_ax.set_yticks(y, labels=labels)
    groups_ax.set(xlabel="Gabimi standard / mV", title="Seancat", xlim=(0, 1.32 * values.max()),
                  ylim=(1.55, -0.55))
    groups_ax.spines["left"].set_visible(False)
    groups_ax.tick_params(axis="y", length=0)
    left, right = np.quantile(tau_star, (0.025, 0.975))
    rc_ax.axvspan(left, right, color=TEAL, alpha=0.14)
    rc_ax.hist(tau_star, bins=25, color="#83BEC2", edgecolor="white")
    rc_ax.set(xlabel=r"Konstanta kohore $\tau$ / s", ylabel="Rikampionime", title="Shkarkimi RC")
    blocks_ax.plot(block_se.index, 1_000 * block_se, "o-", color=TEAL, ms=3.5, linewidth=1.4)
    blocks_ax.set(xlabel="Gjatësia e bllokut / matje", ylabel="Gabimi standard / mV", title="Seria kohore")
    blocks_ax.grid(alpha=0.16)
    save(fig, "case_results")


def report_example(readings, paired_summary):
    point = relative_gain(readings["sensor_A_V"].to_numpy(), readings["sensor_B_V"].to_numpy())
    lower, upper = paired_summary.loc["Çifte", ["lower_pct", "upper_pct"]]
    fig, ax = plt.subplots(figsize=(5.5, 2.25), layout="constrained")
    ax.hlines(0, lower, upper, color=TEAL, linewidth=3)
    ax.plot([lower, upper], [0, 0], "|", color=TEAL, ms=10)
    ax.plot(point, 0, "o", color=NAVY, ms=7)
    for value, y in ((lower, 0.20), (point, -0.23), (upper, 0.20)):
        ax.text(value, y, formatted(value) + " %", ha="center", va="center", color=NAVY, fontsize=13)
    ax.set(xlabel="Fitimi relativ i sensorit B kundrejt A / %",
           yticks=[], ylim=(-0.48, 0.48), xlim=(2.6, 3.75))
    ax.spines["left"].set_visible(False)
    ax.grid(axis="x", alpha=0.19)
    save(fig, "report_example")


def main():
    FIGURES.mkdir(exist_ok=True)
    chart_style()
    voltage, estimates, intervals = voltage_example()
    bounds = intervals.loc["Percentila", ["lower_V", "upper_V"]].to_numpy()
    readings, _, _, paired_summary, _ = paired_calibration()
    rc_data, tau_star, _ = rc_experiment()
    _, _, group_se = grouped_measurements()
    series, _, _, block_se = block_sensitivity()

    sensor_readings(voltage)
    with_replacement()
    spread_and_standard_error(voltage, estimates)
    confidence_interval(estimates, bounds)
    index_excerpt(voltage)
    percentiles(estimates, bounds)
    resampling_units()
    paired_reading_plot(readings)
    rc_fit_plot(rc_data)
    block_excerpt(series)
    lab_intervals(voltage, intervals)
    case_results(group_se, tau_star, block_se)
    report_example(readings, paired_summary)
    print("U krijuan 13 figura PDF për prezantimin.")


if __name__ == "__main__":
    main()
