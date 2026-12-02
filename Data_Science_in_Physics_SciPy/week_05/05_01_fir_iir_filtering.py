"""Filtrat FIR dhe IIR për të nxjerrë përbërësin e ngadaltë të një dridhjeje.

Detyrë. Provoni CUTOFF_HZ = 14 dhe CUTOFF_HZ = 50. Për secilën zgjedhje,
lexoni fitimin në frekuencat 9 dhe 65 Hz dhe shqyrtoni sinjalin e filtruar.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import signal

FILTER_RATE_HZ = 240.0
FILTER_DURATION_S = 5.0
CUTOFF_HZ = 24.0
FIR_TAPS = 41
IIR_ORDER = 4
FILTER_SIGNAL_HZ = 9.0
INTERFERENCE_HZ = 65.0
SEED = 501


def main():
    # Të dhënat
    rng = np.random.default_rng(SEED)
    filter_time_s = np.arange(round(FILTER_DURATION_S * FILTER_RATE_HZ)) / FILTER_RATE_HZ
    clean_acceleration = np.sin(2 * np.pi * FILTER_SIGNAL_HZ * filter_time_s)
    noisy_acceleration = (
        clean_acceleration + 0.5 * np.cos(2 * np.pi * INTERFERENCE_HZ * filter_time_s)
        + rng.normal(0, 0.12, filter_time_s.size)
    )

    # Analiza
    if FIR_TAPS % 2 == 0:
        raise ValueError("Përdorni gjatësi teke për ta kompensuar vonesën me mostra të plota.")
    fir_coefficients = signal.firwin(FIR_TAPS, CUTOFF_HZ, fs=FILTER_RATE_HZ)
    iir_sections = signal.butter(IIR_ORDER, CUTOFF_HZ, fs=FILTER_RATE_HZ, output="sos")
    fir_causal = signal.lfilter(fir_coefficients, [1], noisy_acceleration)
    iir_causal = signal.sosfilt(iir_sections, noisy_acceleration)
    iir_zero_phase = signal.sosfiltfilt(iir_sections, noisy_acceleration)
    fir_delay_samples = (FIR_TAPS - 1) // 2
    filter_traces = pd.DataFrame(
        {
            "Referenca": clean_acceleration, "Matjet": noisy_acceleration,
            "FIR kausal": fir_causal, "IIR kausal": iir_causal, "IIR me fazë zero": iir_zero_phase,
        },
        index=pd.Index(filter_time_s, name="time_s"),
    )
    comparison = filter_traces.copy()
    comparison["FIR i zhvendosur në kohë"] = filter_traces["FIR kausal"].shift(-fir_delay_samples)
    comparison = comparison.loc[0.5:FILTER_DURATION_S - 0.5]
    filter_rmse = (
        comparison.drop(columns="Referenca").sub(comparison["Referenca"], axis="index")
        .pow(2).mean().pow(0.5)
    )
    response_freq_Hz, fir_response = signal.freqz(fir_coefficients, worN=1024, fs=FILTER_RATE_HZ)
    _, iir_response = signal.freqz_sos(iir_sections, worN=response_freq_Hz, fs=FILTER_RATE_HZ)
    filter_response = pd.DataFrame(
        {"FIR kausal": np.abs(fir_response), "IIR kausal": np.abs(iir_response),
         "IIR me fazë zero": np.abs(iir_response)**2},
        index=pd.Index(response_freq_Hz, name="frequency_Hz"),
    )
    gain_rows = filter_response.index.get_indexer(
        [FILTER_SIGNAL_HZ, INTERFERENCE_HZ], method="nearest"
    )
    print(f"Vonesa e FIR-it {fir_delay_samples / FILTER_RATE_HZ:.4f} s.")
    print("RMSE kundrejt referencës në pjesën e brendshme / (m/s²)")
    print(filter_rmse.round(4).to_string())
    print("Fitimi në afërsi të frekuencave të dy përbërësve")
    print(filter_response.iloc[gain_rows].round(4).to_string())

    # Grafikët
    fig, (response_ax, filtered_ax) = plt.subplots(1, 2, figsize=(11.5, 4.3), layout="constrained")
    filter_colors = {"FIR kausal": "#b7502c", "IIR kausal": "#557b3c", "IIR me fazë zero": "#246080"}
    for name, color in filter_colors.items():
        response_ax.plot(filter_response.index,
                         20 * np.log10(filter_response[name].clip(lower=1e-6)),
                         color=color, label=name)
    response_ax.axvline(FILTER_SIGNAL_HZ, color="0.45", linestyle=":")
    response_ax.axvline(INTERFERENCE_HZ, color="0.45", linestyle=":")
    response_ax.set(xlabel="Frekuenca / Hz", ylabel="Fitimi / dB", ylim=(-100, 5))
    response_ax.legend()
    response_ax.grid(alpha=0.22)
    view = filter_traces.loc[:0.52]
    filtered_ax.plot(view.index, view["Matjet"], lw=0.8, color="0.72", label="Matjet")
    filtered_ax.plot(view.index, view["Referenca"], "k:", lw=1.6, label="Referenca")
    for name, color in filter_colors.items():
        filtered_ax.plot(view.index, view[name], color=color, label=name)
    filtered_ax.set(xlabel="Koha / s", ylabel="Nxitimi / (m/s²)")
    filtered_ax.legend(ncol=2, fontsize=8, loc="upper right")
    plt.show()


if __name__ == "__main__":
    main()
