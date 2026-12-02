"""Periodogrami dhe vlerësimi Welch për një lëkundje me zhurmë.

Detyrë. Vendosni WELCH_SEGMENT_SAMPLES = 256 dhe më pas 2048. Krahasoni
gjerësinë e kulmit dhe luhatjet e spektrit në brezin e zhurmës.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import signal

PSD_RATE_HZ = 512.0
PSD_SAMPLES = 8_192
PSD_TONE_HZ = 53.0
PSD_AMPLITUDE_M_S2 = 0.60
PSD_NOISE_STD_M_S2 = 0.30
WELCH_SEGMENT_SAMPLES = 512
SEED = 402


def main():
    # Të dhënat
    rng = np.random.default_rng(SEED)
    psd_time_s = np.arange(PSD_SAMPLES) / PSD_RATE_HZ
    psd_measurements = (
        PSD_AMPLITUDE_M_S2 * np.cos(2 * np.pi * PSD_TONE_HZ * psd_time_s)
        + rng.normal(0, PSD_NOISE_STD_M_S2, psd_time_s.size)
    )
    psd_centered = psd_measurements - psd_measurements.mean()

    # Analiza
    periodogram_freq_Hz, periodogram_psd = signal.periodogram(
        psd_centered, fs=PSD_RATE_HZ, window="boxcar", detrend=False, scaling="density"
    )
    welch_freq_Hz, welch_psd = signal.welch(
        psd_centered, fs=PSD_RATE_HZ, window="hann", nperseg=WELCH_SEGMENT_SAMPLES,
        noverlap=WELCH_SEGMENT_SAMPLES // 2, detrend=False, scaling="density",
    )
    spectral_density = pd.concat(
        [
            pd.DataFrame({"method": "Periodogrami", "frequency_Hz": periodogram_freq_Hz,
                          "density": periodogram_psd}),
            pd.DataFrame({"method": "Welch", "frequency_Hz": welch_freq_Hz, "density": welch_psd}),
        ],
        ignore_index=True,
    )
    noise_band = spectral_density.loc[spectral_density["frequency_Hz"].between(110, 180)]
    noise_summary = noise_band.groupby("method")["density"].agg(["mean", "std"])
    noise_summary["std / mean"] = noise_summary["std"] / noise_summary["mean"]
    periodogram_area = periodogram_psd.sum() * np.diff(periodogram_freq_Hz)[0]
    welch_area = welch_psd.sum() * np.diff(welch_freq_Hz)[0]
    time_variance = np.mean(psd_centered**2)
    np.testing.assert_allclose(periodogram_area, time_variance, rtol=1e-10)
    print(f"Varianca kohore {time_variance:.5f} (m/s²)².")
    print(f"Sipërfaqet e PSD-së. Periodogrami {periodogram_area:.5f}, Welch {welch_area:.5f} (m/s²)².")
    print(f"Hapi periodogrami {periodogram_freq_Hz[1]:.4f} Hz. Hapi Welch {welch_freq_Hz[1]:.3f} Hz.")
    print("Përmbledhja e PSD-së në brezin 110–180 Hz")
    print(noise_summary.round(6).to_string())

    # Grafikët
    fig, (full_ax, peak_ax) = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
    colors = {"Periodogrami": "#b7502c", "Welch": "#246080"}
    for name, estimate in spectral_density.groupby("method", sort=False):
        for ax in (full_ax, peak_ax):
            ax.semilogy(estimate["frequency_Hz"], estimate["density"].clip(lower=1e-11),
                        color=colors[name], label=name, alpha=0.82)
    full_ax.set(xlabel="Frekuenca / Hz", ylabel="PSD / [(m/s²)²/Hz]", ylim=(1e-7, 5))
    full_ax.legend()
    peak_ax.axvline(PSD_TONE_HZ, color="0.45", linestyle=":", label="Frekuenca e referencës")
    peak_ax.set(xlabel="Frekuenca / Hz", ylabel="PSD / [(m/s²)²/Hz]",
                xlim=(PSD_TONE_HZ - 8, PSD_TONE_HZ + 8), ylim=(1e-6, 5))
    peak_ax.legend()
    for ax in (full_ax, peak_ax):
        ax.grid(alpha=0.2)
    plt.show()


if __name__ == "__main__":
    main()
