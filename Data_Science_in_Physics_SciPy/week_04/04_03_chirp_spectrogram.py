"""Ndjekja e frekuencës së një lëkundjeje me frekuencë të ndryshueshme.

Detyrë. Rritni CHIRP_END_HZ në 190 Hz. Krahasoni pozicionin dhe gjerësinë
e kreshtës së spektrogramit me të dyja dritaret.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import signal

CHIRP_RATE_HZ = 512.0
CHIRP_DURATION_S = 4.0
CHIRP_START_HZ = 25.0
CHIRP_END_HZ = 155.0
WINDOW_LENGTHS = (64, 256)
SEED = 403


def main():
    # Të dhënat
    rng = np.random.default_rng(SEED)
    chirp_time_s = np.arange(round(CHIRP_RATE_HZ * CHIRP_DURATION_S)) / CHIRP_RATE_HZ
    chirp_acceleration = signal.chirp(
        chirp_time_s, f0=CHIRP_START_HZ, t1=CHIRP_DURATION_S, f1=CHIRP_END_HZ,
        method="linear",
    ) + rng.normal(0, 0.12, chirp_time_s.size)
    chirp_rate_Hz_s = (CHIRP_END_HZ - CHIRP_START_HZ) / CHIRP_DURATION_S

    # Analiza
    chirp_maps = {}
    ridge_frames = []
    for length in WINDOW_LENGTHS:
        window = signal.windows.hann(length, sym=False)
        transform = signal.ShortTimeFFT(
            window, hop=length // 8, fs=CHIRP_RATE_HZ, fft_mode="onesided2X", scale_to="psd"
        )
        centers_s = transform.t(chirp_acceleration.size)
        full_windows = (
            (centers_s >= length / (2 * CHIRP_RATE_HZ))
            & (centers_s <= CHIRP_DURATION_S - length / (2 * CHIRP_RATE_HZ))
        )
        power = transform.spectrogram(chirp_acceleration)[:, full_windows]
        centers_s = centers_s[full_windows]
        ridge_Hz = transform.f[np.argmax(power, axis=0)]
        reference_Hz = CHIRP_START_HZ + chirp_rate_Hz_s * centers_s
        ridge_frames.append(pd.DataFrame(
            {"window_samples": length, "time_s": centers_s, "ridge_Hz": ridge_Hz,
             "reference_Hz": reference_Hz, "abs_error_Hz": np.abs(ridge_Hz - reference_Hz)}
        ))
        chirp_maps[length] = (centers_s, transform.f, 10 * np.log10(np.maximum(power, 1e-14)))
    chirp_ridges = pd.concat(ridge_frames, ignore_index=True)
    chirp_summary = chirp_ridges.groupby("window_samples")["abs_error_Hz"].agg(
        mean_error_Hz="mean", max_error_Hz="max"
    )
    chirp_summary["bin_spacing_Hz"] = CHIRP_RATE_HZ / chirp_summary.index.to_numpy()
    print(chirp_summary.round(3).to_string())

    # Grafikët
    fig, axes = plt.subplots(1, len(WINDOW_LENGTHS), figsize=(11, 4.2), sharex=True,
                             sharey=True, squeeze=False, layout="constrained")
    maximum_dB = max(pixels.max() for _, _, pixels in chirp_maps.values())
    for ax, (length, (centers_s, freq_Hz, pixels)) in zip(axes[0], chirp_maps.items()):
        mesh = ax.pcolormesh(centers_s, freq_Hz, pixels, shading="auto", cmap="magma",
                             vmin=maximum_dB - 45, vmax=maximum_dB)
        ridge = chirp_ridges.loc[chirp_ridges["window_samples"].eq(length)]
        ax.plot(ridge["time_s"], ridge["reference_Hz"], "--", lw=1.4,
                color="white", label="Frekuenca e referencës")
        ax.scatter(ridge["time_s"], ridge["ridge_Hz"], color="#8ed9ec",
                   s=8, label="Kreshta e vlerësuar")
        ax.set(xlabel="Koha / s", title=f"Dritarja {length / CHIRP_RATE_HZ:.3f} s",
               xlim=(0, CHIRP_DURATION_S), ylim=(0, min(240, max(CHIRP_END_HZ, CHIRP_START_HZ) + 35)))
    axes[0, 0].set(ylabel="Frekuenca / Hz")
    axes[0, 0].legend(loc="upper left", fontsize=8, facecolor="0.2", labelcolor="white", framealpha=0.9)
    fig.colorbar(mesh, ax=axes[0].tolist(), label="PSD / dB ndaj 1 (m/s²)²/Hz")
    plt.show()


if __name__ == "__main__":
    main()
