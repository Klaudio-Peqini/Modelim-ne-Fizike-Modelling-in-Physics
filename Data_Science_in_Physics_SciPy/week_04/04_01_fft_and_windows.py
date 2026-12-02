"""Amplituda e një lëkundjeje me dritare drejtkëndore dhe Hann.

Detyrë. Ndryshoni WINDOWED_TONE_HZ nga 37.35 në 37.50 Hz. Krahasoni
amplitudën në kulm dhe përhapjen spektrale për të dyja dritaret.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import fft, signal

FFT_SAMPLE_RATE_HZ = 256.0
FFT_SAMPLES = 512
WINDOWED_TONE_HZ = 37.35
TONE_AMPLITUDE_M_S2 = 1.4


def windowed_amplitude(values, window):
    """Amplituda njëanëshe duke marrë parasysh fitimin koherent të dritares."""
    magnitude = np.abs(fft.rfft(values * window)) / window.sum()
    interior = slice(1, -1) if values.size % 2 == 0 else slice(1, None)
    magnitude[interior] *= 2
    return magnitude


def main():
    # Të dhënat
    fft_time_s = np.arange(FFT_SAMPLES) / FFT_SAMPLE_RATE_HZ
    fft_tone = TONE_AMPLITUDE_M_S2 * np.cos(2 * np.pi * WINDOWED_TONE_HZ * fft_time_s)
    fft_windows = {
        "Drejtkëndore": np.ones(FFT_SAMPLES),
        "Hann": signal.windows.hann(FFT_SAMPLES, sym=False),
    }

    # Analiza
    fft_frequencies_Hz = fft.rfftfreq(FFT_SAMPLES, d=1 / FFT_SAMPLE_RATE_HZ)
    fft_spacing_Hz = FFT_SAMPLE_RATE_HZ / FFT_SAMPLES
    fft_spectra = pd.DataFrame(
        {name: windowed_amplitude(fft_tone, window) for name, window in fft_windows.items()},
        index=pd.Index(fft_frequencies_Hz, name="frequency_Hz"),
    )
    fft_peaks = pd.DataFrame(
        {
            "Frekuenca e kulmit / Hz": fft_spectra.idxmax(),
            "Amplituda e kulmit / (m/s²)": fft_spectra.max(),
        }
    )
    print(f"Hapi i rrjetit spektral {fft_spacing_Hz:.3f} Hz.")
    print(f"Referenca {WINDOWED_TONE_HZ:.2f} Hz, {TONE_AMPLITUDE_M_S2:.2f} m/s².")
    print(fft_peaks.round(3).to_string())

    # Grafikët
    fig, (window_ax, fft_ax) = plt.subplots(1, 2, figsize=(10.8, 4), layout="constrained")
    for (name, window), color in zip(fft_windows.items(), ["#b7502c", "#246080"]):
        window_ax.plot(fft_time_s, window, color=color, label=name)
        fft_ax.semilogy(fft_spectra.index, fft_spectra[name].clip(lower=1e-7),
                       color=color, label=name)
    window_ax.set(xlabel="Koha / s", ylabel="Pesha e dritares", ylim=(-0.06, 1.13))
    window_ax.legend()
    fft_ax.axvline(WINDOWED_TONE_HZ, color="0.4", linestyle=":", label="Frekuenca e referencës")
    fft_ax.set(
        xlabel="Frekuenca / Hz", ylabel="Amplituda / (m/s²)",
        xlim=(max(0, WINDOWED_TONE_HZ - 12), WINDOWED_TONE_HZ + 12),
        ylim=(1e-5, 2),
    )
    fft_ax.legend(loc="lower left")
    fft_ax.grid(alpha=0.2)
    plt.show()


if __name__ == "__main__":
    main()
