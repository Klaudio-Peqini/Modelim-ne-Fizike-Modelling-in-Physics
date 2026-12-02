"""Numërimi i fotoneve në intervale të njëjta prej 0.10 s.

Detyrë. Vendosni MEAN_COUNT = 2.0 dhe më pas 15.0. Krahasoni mesataren,
gjerësinë e shpërndarjes dhe shpërndarjen e mesatareve për të dy rastet.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

MEAN_COUNT = 6.0
NUM_TRIALS = 3_500
REPEATS = (1, 4, 16)
SEED = 101


def main():
    # Të dhënat
    rng = np.random.default_rng(SEED)
    counts_by_trial = rng.poisson(MEAN_COUNT, size=(NUM_TRIALS, max(REPEATS)))
    photon_counts = pd.Series(counts_by_trial[:, 0], name="photons")
    count_values = np.arange(photon_counts.max() + 1)

    # Analiza
    photon_frequency = pd.DataFrame(
        {
            "relative_frequency": (
                photon_counts.value_counts().reindex(count_values, fill_value=0)
                / NUM_TRIALS
            ),
            "poisson_pmf": stats.poisson.pmf(count_values, mu=MEAN_COUNT),
        }
    ).rename_axis("photons")
    means_by_repeat = pd.DataFrame(
        {n: counts_by_trial[:, :n].mean(axis=1) for n in REPEATS}
    )
    photon_summary = pd.DataFrame(
        {
            "Mesatarja / fotone": means_by_repeat.mean(),
            "Devijimi empirik / fotone": means_by_repeat.std(ddof=1),
            "Devijimi teorik / fotone": np.sqrt(MEAN_COUNT / np.array(REPEATS)),
        }
    ).rename_axis("Numri i matjeve")
    print(photon_summary.round(3).to_string())

    # Grafikët
    fig, (distribution_ax, spread_ax) = plt.subplots(
        1, 2, figsize=(10, 3.8), layout="constrained"
    )
    distribution_ax.bar(
        photon_frequency.index,
        photon_frequency["relative_frequency"],
        color="#83aac3",
        label="Frekuenca e vëzhguar",
    )
    distribution_ax.plot(
        photon_frequency.index,
        photon_frequency["poisson_pmf"],
        "o",
        color="#b7502c",
        label="Probabiliteti i Poisson-it",
    )
    distribution_ax.set(xlabel="Numri i fotoneve", ylabel="Frekuenca relative / probabiliteti")
    distribution_ax.legend()
    spread_ax.plot(
        photon_summary.index, photon_summary.iloc[:, 2], color="#b7502c",
        label=r"$\sqrt{\lambda/m}$",
    )
    spread_ax.plot(
        photon_summary.index, photon_summary.iloc[:, 1], "o", color="#246080",
        label="Simulimi",
    )
    spread_ax.set(
        xscale="log", xlabel="Numri i matjeve të mesatarizuara",
        ylabel="Devijimi standard i mesatares / fotone",
    )
    spread_ax.set_xticks(REPEATS, labels=REPEATS)
    spread_ax.legend()
    spread_ax.grid(alpha=0.25)
    plt.show()


if __name__ == "__main__":
    main()
