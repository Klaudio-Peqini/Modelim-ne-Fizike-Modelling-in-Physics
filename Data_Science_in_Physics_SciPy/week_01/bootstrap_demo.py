"""Shembull i rikampionimit bootstrap për tensionin mesatar të një sensori.

    python3 bootstrap_demo.py
    python3 bootstrap_demo.py --n 96 --resamples 10000
    python3 bootstrap_demo.py --no-show --save bootstrap.png

Të gjitha matjet janë sintetike.
"""

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats


TRUE_VOLTAGE_V = 2.50
READING_STD_V = 0.070
SAMPLE_SEED = 102
BOOTSTRAP_SEED = 314
DEFAULT_N = 24
DEFAULT_B = 10_000
CONFIDENCE = 0.95
BATCH_SIZE = 2_000

NAVY = "#193751"
TEAL = "#207B83"
ORANGE = "#C46636"
GRAY = "#687783"


def chart_style():
    """Tipografia dhe ngjyrat e përbashkëta të grafikëve."""
    plt.rcParams.update(
        {
            "font.family": "serif",
            "font.serif": ["STIXGeneral", "DejaVu Serif"],
            "mathtext.fontset": "stix",
            "font.size": 12,
            "axes.labelsize": 12,
            "axes.titlesize": 12,
            "xtick.labelsize": 11,
            "ytick.labelsize": 11,
            "legend.fontsize": 10,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.edgecolor": "#A0ACB4",
            "axes.labelcolor": NAVY,
            "xtick.color": NAVY,
            "ytick.color": NAVY,
            "text.color": NAVY,
            "pdf.fonttype": 42,
            "savefig.dpi": 180,
        }
    )


def resample_statistic(values, statistic, n_resamples, rng):
    """Rikampionimi me kthim, me grupe për të kufizuar përdorimin e memories."""
    n = len(values)
    estimates = np.empty(n_resamples)
    for start in range(0, n_resamples, BATCH_SIZE):
        stop = min(start + BATCH_SIZE, n_resamples)
        indices = rng.integers(0, n, size=(stop - start, n))
        estimates[start:stop] = statistic(values[indices], axis=1)
    return estimates


def voltage_example(n=DEFAULT_N, n_resamples=DEFAULT_B):
    """Matjet, shpërndarja bootstrap dhe intervalet e besimit."""
    data_rng = np.random.default_rng(SAMPLE_SEED)
    voltage = data_rng.normal(TRUE_VOLTAGE_V, READING_STD_V, size=n)
    estimates = resample_statistic(
        voltage, np.mean, n_resamples, np.random.default_rng(BOOTSTRAP_SEED)
    )
    percentile = stats.bootstrap(
        (voltage,), np.mean, method="percentile", confidence_level=CONFIDENCE,
        n_resamples=n_resamples, batch=BATCH_SIZE,
        rng=np.random.default_rng(BOOTSTRAP_SEED),
    )
    alpha = 1 - CONFIDENCE
    lower, upper = np.quantile(estimates, [alpha / 2, 1 - alpha / 2])
    np.testing.assert_allclose(
        [lower, upper], percentile.confidence_interval, rtol=1e-12
    )
    bca = stats.bootstrap(
        (voltage,), np.mean, method="BCa", confidence_level=CONFIDENCE,
        n_resamples=0, bootstrap_result=percentile, batch=BATCH_SIZE,
    ).confidence_interval
    student = stats.t.interval(
        CONFIDENCE, df=n - 1, loc=voltage.mean(), scale=stats.sem(voltage)
    )
    intervals = pd.DataFrame(
        [
            student,
            (lower, upper),
            (2 * voltage.mean() - upper, 2 * voltage.mean() - lower),
            bca,
        ],
        index=["t e Studentit", "Percentila", "Bazë", "BCa"],
        columns=["lower_V", "upper_V"],
    )
    intervals["width_V"] = intervals["upper_V"] - intervals["lower_V"]
    return voltage, estimates, intervals


def distribution_figure(voltage, estimates, intervals):
    """Histogrami i vlerësimeve dhe intervali me percentila."""
    lower, upper = intervals.loc["Percentila", ["lower_V", "upper_V"]]
    fig, ax = plt.subplots(figsize=(6.4, 3.45), layout="constrained")
    ax.axvspan(lower, upper, color=TEAL, alpha=0.10, label="Intervali 95%")
    ax.hist(estimates, bins=41, color="#80B9BD", edgecolor="white", linewidth=0.45)
    ax.axvline(voltage.mean(), color=NAVY, linewidth=1.8, label=r"$\bar{x}$")
    ax.axvline(lower, color=ORANGE, linestyle="--", linewidth=1.6, label="Kuantilet")
    ax.axvline(upper, color=ORANGE, linestyle="--", linewidth=1.6)
    maximum = ax.get_ylim()[1]
    ax.text(lower, maximum * 0.86, r"$q_{0.025}$", color=ORANGE, ha="right", va="center")
    ax.text(upper, maximum * 0.86, r"$q_{0.975}$", color=ORANGE, ha="left", va="center")
    ax.set(xlabel="Mesatarja e rikampionuar / V", ylabel="Numri i vlerësimeve")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=3, frameon=False)
    return fig


def main():
    parser = argparse.ArgumentParser(description="Bootstrap për matje të pavarura tensioni.")
    parser.add_argument("--n", type=int, default=DEFAULT_N, help="Numri i matjeve")
    parser.add_argument("--resamples", type=int, default=DEFAULT_B, help="Numri B i rikampionimeve")
    parser.add_argument("--no-show", action="store_true", help="Ekzekuto pa hapur dritaren grafike")
    parser.add_argument("--save", type=Path, help="Shtegu për ruajtjen e histogramit")
    args = parser.parse_args()
    if args.n < 3 or args.resamples < 100:
        parser.error("Zgjidhni n ≥ 3 dhe B ≥ 100.")

    voltage, estimates, intervals = voltage_example(args.n, args.resamples)
    measurements = pd.DataFrame(
        {"measurement": np.arange(1, len(voltage) + 1), "voltage_V": voltage}
    )
    print("Pesë matjet e para (sintetike)")
    print(measurements.head().round(5).to_string(index=False))
    print(f"\nn = {len(voltage)}, B = {len(estimates)}")
    print(f"Mesatarja:           {voltage.mean():.5f} V")
    print(f"Devijimi standard:   {np.std(voltage, ddof=1):.5f} V")
    print(f"SE analitik:         {stats.sem(voltage):.5f} V")
    print(f"SE bootstrap:        {np.std(estimates, ddof=1):.5f} V")
    print(f"Bias-i bootstrap:    {estimates.mean() - voltage.mean():+.5f} V")
    print("\nIntervalet e besimit 95% / V")
    print(intervals.round(5).to_string())

    chart_style()
    fig = distribution_figure(voltage, estimates, intervals)
    if args.save:
        args.save.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(args.save, bbox_inches="tight")
    if args.no_show:
        plt.close(fig)
    else:
        plt.show()


if __name__ == "__main__":
    main()
