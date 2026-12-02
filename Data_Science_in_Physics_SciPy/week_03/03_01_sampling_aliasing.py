"""Kampionimi i një lëkundjeje harmonike në tri frekuenca.

Detyrë. Zëvendësoni 40 me 48 në SAMPLE_RATES_HZ. Parashikoni frekuencën
e aliasit dhe verifikojeni në tabelë e në grafik.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import fft

VIBRATION_HZ = 31.0
SAMPLE_RATES_HZ = (160, 80, 40)
DURATION_S = 3.0


def main():
    # Të dhënat
    sample_frames = []
    for sample_rate in SAMPLE_RATES_HZ:
        sample_times_s = np.arange(round(DURATION_S * sample_rate)) / sample_rate
        sample_frames.append(
            pd.DataFrame(
                {
                    "sample_rate_Hz": sample_rate,
                    "time_s": sample_times_s,
                    "acceleration_m_s2": np.cos(2 * np.pi * VIBRATION_HZ * sample_times_s),
                }
            )
        )
    sampled_vibration = pd.concat(sample_frames, ignore_index=True)

    # Analiza
    alias_rows = []
    for sample_rate, run in sampled_vibration.groupby("sample_rate_Hz", sort=False):
        sampled_acceleration = run["acceleration_m_s2"].to_numpy()
        spectrum = np.abs(fft.rfft(sampled_acceleration))
        frequencies_Hz = fft.rfftfreq(sampled_acceleration.size, d=1 / sample_rate)
        folded_Hz = abs((VIBRATION_HZ + sample_rate / 2) % sample_rate - sample_rate / 2)
        alias_rows.append(
            {
                "f_s / Hz": sample_rate, "Nyquist / Hz": sample_rate / 2,
                "Parashikimi / Hz": folded_Hz, "Kulmi FFT / Hz": frequencies_Hz[spectrum.argmax()],
            }
        )
    alias_table = pd.DataFrame(alias_rows).set_index("f_s / Hz")
    print(f"Frekuenca e lëkundjes {VIBRATION_HZ:.1f} Hz.")
    print(alias_table.round(3).to_string())

    # Grafikët
    fig, axes = plt.subplots(
        len(SAMPLE_RATES_HZ), 1, figsize=(8.7, 6.4), sharex=True,
        squeeze=False, layout="constrained",
    )
    continuous_time = np.linspace(0, 0.18, 601)
    for ax, (sample_rate, run) in zip(
        axes[:, 0], sampled_vibration.groupby("sample_rate_Hz", sort=False)
    ):
        visible = run["time_s"] <= continuous_time[-1]
        folded_Hz = alias_table.loc[sample_rate, "Parashikimi / Hz"]
        ax.plot(continuous_time, np.cos(2 * np.pi * VIBRATION_HZ * continuous_time),
                color="0.65", label=f"Lëkundja {VIBRATION_HZ:g} Hz")
        if not np.isclose(folded_Hz, VIBRATION_HZ):
            ax.plot(continuous_time, np.cos(2 * np.pi * folded_Hz * continuous_time),
                    "--", color="#b7502c", label=f"Aliasi {folded_Hz:g} Hz")
        ax.scatter(run.loc[visible, "time_s"], run.loc[visible, "acceleration_m_s2"],
                   s=21, color="#246080", zorder=3, label=f"Mostrat në {sample_rate} Hz")
        ax.legend(loc="upper right", ncol=2, fontsize=9)
        ax.set(ylabel="Nxitimi / (m/s²)", ylim=(-1.3, 1.65))
        ax.grid(alpha=0.2)
    axes[-1, 0].set(xlabel="Koha / s", xlim=(0, continuous_time[-1]))
    plt.show()


if __name__ == "__main__":
    main()
