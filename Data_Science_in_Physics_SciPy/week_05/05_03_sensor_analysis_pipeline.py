"""Analizë e një regjistrimi sintetik me kohëmatje dhe një boshllëk.

Detyrë. Vendosni SEGMENT_SAMPLES = (128, 512). Shpjegoni si ndryshojnë
hapi spektral, kulmi i vlerësuar dhe kuptimi fizik i rezultatit.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import signal

NOMINAL_STEP_MS = 5
MEASUREMENT_SAMPLES = 2_400
REFERENCE_VIBRATION_HZ = 12.4
SEGMENT_SAMPLES = (256, 1024)
PEAK_BAND_HZ = (5.0, 25.0)
SEED = 503


def main():
    # Të dhënat
    rng = np.random.default_rng(SEED)
    time_step = pd.Timedelta(milliseconds=NOMINAL_STEP_MS)
    time_stamps = pd.date_range("2025-01-15 08:00:00", periods=MEASUREMENT_SAMPLES,
                                freq=time_step, tz="UTC")
    measurement_time_s = np.arange(MEASUREMENT_SAMPLES) * time_step.total_seconds()
    sensor_acceleration = (
        np.sin(2 * np.pi * REFERENCE_VIBRATION_HZ * measurement_time_s)
        + 0.38 * np.cos(2 * np.pi * 58 * measurement_time_s)
        + 0.10 * measurement_time_s + rng.normal(0, 0.18, MEASUREMENT_SAMPLES)
    )
    measurement_rows = pd.DataFrame(
        {"timestamp": time_stamps, "acceleration_m_s2": sensor_acceleration,
         "valid": (measurement_time_s < 4.0) | (measurement_time_s >= 4.20)}
    )
    raw_measurements = pd.concat([measurement_rows, measurement_rows.iloc[[120]]], ignore_index=True)
    raw_measurements = raw_measurements.iloc[rng.permutation(len(raw_measurements))].reset_index(drop=True)

    # Analiza
    finite_readings = np.isfinite(raw_measurements["acceleration_m_s2"])
    accepted = (
        raw_measurements.loc[raw_measurements["valid"] & finite_readings]
        .drop_duplicates(subset="timestamp").set_index("timestamp").sort_index()
    )
    time_differences = accepted.index.to_series().diff()
    block_ids = time_differences.ne(time_step).cumsum()
    block_sizes = accepted.groupby(block_ids).size()
    uniform_block = accepted.loc[block_ids.eq(block_sizes.idxmax())]
    if len(uniform_block) < max(SEGMENT_SAMPLES):
        raise ValueError("Zgjidhni segmente Welch që hyjnë në bllokun uniform.")
    uniform_steps = uniform_block.index.to_series().diff().dropna()
    if not uniform_steps.eq(time_step).all():
        raise ValueError("Spektri kërkon një bllok me hap kohor konstant.")
    measured_rate_Hz = 1 / uniform_steps.iloc[0].total_seconds()
    project_signal = signal.detrend(uniform_block["acceleration_m_s2"].to_numpy(), type="linear")
    project_spectra = {}
    project_rows = []
    for segment in SEGMENT_SAMPLES:
        frequency_Hz, density = signal.welch(
            project_signal, fs=measured_rate_Hz, window="hann", nperseg=segment,
            noverlap=segment // 2, detrend=False, scaling="density",
        )
        spectrum = pd.Series(density, index=pd.Index(frequency_Hz, name="frequency_Hz"))
        estimated_peak_Hz = spectrum.loc[PEAK_BAND_HZ[0]:PEAK_BAND_HZ[1]].idxmax()
        project_spectra[segment] = spectrum
        project_rows.append(
            {"nperseg": segment, "Δf / Hz": measured_rate_Hz / segment, "Kulmi / Hz": estimated_peak_Hz,
             "Kulmi − referenca / Hz": estimated_peak_Hz - REFERENCE_VIBRATION_HZ}
        )
    project_results = pd.DataFrame(project_rows).set_index("nperseg")
    print(f"Rreshta të papërpunuar {len(raw_measurements)}. Matje të pranuara {len(accepted)}.")
    print(f"Blloqe uniforme {len(block_sizes)}. Blloku i zgjedhur {len(uniform_block)} mostra.")
    print(f"Frekuenca e kampionimit {measured_rate_Hz:.1f} Hz. Referenca {REFERENCE_VIBRATION_HZ:.2f} Hz.")
    print(project_results.round(4).to_string())

    # Grafikët
    fig, (project_time_ax, project_spectrum_ax) = plt.subplots(
        2, 1, figsize=(9, 6), layout="constrained"
    )
    origin = accepted.index[0]
    accepted_times_s = (accepted.index - origin).total_seconds()
    block_times_s = (uniform_block.index - origin).total_seconds()
    project_time_ax.scatter(accepted_times_s, accepted["acceleration_m_s2"], s=3,
                            color="#246080", alpha=0.55, label="Matjet e pranuara")
    project_time_ax.axvspan(block_times_s[0], block_times_s[-1], color="#b4c9a2",
                            alpha=0.35, label="Blloku për analizën")
    project_time_ax.set(xlabel="Koha / s", ylabel="Nxitimi / (m/s²)")
    project_time_ax.legend()
    for segment, spectrum in project_spectra.items():
        band = spectrum.loc[PEAK_BAND_HZ[0]:PEAK_BAND_HZ[1]]
        project_spectrum_ax.semilogy(band.index, band, ".-", label=f"Segmenti {segment} mostra")
    project_spectrum_ax.axvline(REFERENCE_VIBRATION_HZ, color="0.35", linestyle=":",
                                label="Referenca sintetike")
    project_spectrum_ax.set(xlabel="Frekuenca / Hz", ylabel="PSD / [(m/s²)²/Hz]")
    project_spectrum_ax.grid(alpha=0.2)
    project_spectrum_ax.legend()
    plt.show()


if __name__ == "__main__":
    main()
