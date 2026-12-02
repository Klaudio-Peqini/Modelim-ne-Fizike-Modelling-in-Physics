"""Rikampionimi i një sinjali me dy përbërës periodikë.

Detyrë. Përdorni DOWNSAMPLE_FACTOR = 3. Gjeni frekuencën ku zhvendoset
përbërësi mbi kufirin e ri të Nyquist-it dhe matni zbutjen e tij.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import fft, signal

ORIGINAL_RATE_HZ = 240.0
DOWNSAMPLE_FACTOR = 4
PASSBAND_TONE_HZ = 8.0
HIGH_TONE_HZ = 76.0
SIGNAL_DURATION_S = 4.0


def amplitude_spectrum(values, sample_rate):
    """Spektri njëanësh i amplitudës për një dritare drejtkëndore."""
    count = values.size
    amplitudes = np.abs(fft.rfft(values)) / count
    interior = slice(1, -1) if count % 2 == 0 else slice(1, None)
    amplitudes[interior] *= 2
    return fft.rfftfreq(count, d=1 / sample_rate), amplitudes


def main():
    # Të dhënat
    input_time_s = np.arange(round(SIGNAL_DURATION_S * ORIGINAL_RATE_HZ)) / ORIGINAL_RATE_HZ
    low_component = np.sin(2 * np.pi * PASSBAND_TONE_HZ * input_time_s)
    high_component = 0.65 * np.sin(2 * np.pi * HIGH_TONE_HZ * input_time_s)
    original_signal = low_component + high_component

    # Analiza
    new_rate_Hz = ORIGINAL_RATE_HZ / DOWNSAMPLE_FACTOR
    kept_samples = original_signal[::DOWNSAMPLE_FACTOR]
    filtered_samples = signal.resample_poly(
        original_signal, up=1, down=DOWNSAMPLE_FACTOR, padtype="line"
    )
    resampled_grid_s = np.arange(filtered_samples.size) / new_rate_Hz
    np.testing.assert_allclose(resampled_grid_s, input_time_s[::DOWNSAMPLE_FACTOR])
    resampled_traces = pd.DataFrame(
        {"time_s": resampled_grid_s, "decimated": kept_samples, "filtered": filtered_samples}
    ).set_index("time_s")
    resampling_freq_Hz, kept_amplitude = amplitude_spectrum(
        resampled_traces["decimated"].to_numpy(), new_rate_Hz
    )
    _, filtered_amplitude = amplitude_spectrum(resampled_traces["filtered"].to_numpy(), new_rate_Hz)
    resampling_spectra = pd.DataFrame(
        {"decimated": kept_amplitude, "filtered": filtered_amplitude},
        index=pd.Index(resampling_freq_Hz, name="frequency_Hz"),
    )
    folded_high_Hz = abs((HIGH_TONE_HZ + new_rate_Hz / 2) % new_rate_Hz - new_rate_Hz / 2)
    near_bins = resampling_spectra.index.get_indexer(
        [PASSBAND_TONE_HZ, folded_high_Hz], method="nearest"
    )
    print(f"Frekuenca e re {new_rate_Hz:.1f} Hz. Komponenti i palosur {folded_high_Hz:.1f} Hz.")
    print("Amplitudat / (m/s²)")
    print(resampling_spectra.iloc[near_bins].round(4).to_string())

    # Grafikët
    fig, (time_ax, spectrum_ax) = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
    view = resampled_traces.loc[:0.36]
    time_ax.plot(view.index, view["decimated"], "o--", ms=3, color="#b7502c", label="Çdo mostër e m-të")
    time_ax.plot(view.index, view["filtered"], "o-", ms=3, color="#246080", label="Me filtër antialias")
    time_ax.set(xlabel="Koha / s", ylabel="Nxitimi / (m/s²)")
    time_ax.legend()
    spectrum_ax.plot(resampling_spectra.index, kept_amplitude, color="#b7502c", label="Pa filtër")
    spectrum_ax.plot(resampling_spectra.index, filtered_amplitude, "--", color="#246080", label="Me filtër")
    spectrum_ax.axvline(folded_high_Hz, color="0.5", linestyle=":", label="Aliasi i pritshëm")
    spectrum_ax.set(xlabel="Frekuenca / Hz", ylabel="Amplituda / (m/s²)")
    spectrum_ax.legend()
    spectrum_ax.grid(alpha=0.2)
    plt.show()


if __name__ == "__main__":
    main()
