"""Shembuj të bootstrap-it për laboratorin e Shkencës së të Dhënave në Fizikë."""

import argparse

import numpy as np
import pandas as pd
from scipy import optimize, signal, stats

from bootstrap_demo import DEFAULT_B, TRUE_VOLTAGE_V, resample_statistic


PAIRED_GAIN_PERCENT = 3.2
PAIRED_SEED = 575
RC_REPLICATES = 1_200
RC_TAU_S = 0.70
COVERAGE_TRIALS = 600
COVERAGE_REPLICATES = 1_500
COVERAGE_SAMPLE_SIZES = (12, 24, 96)
BLOCK_LENGTHS = (1, 4, 8, 16, 24, 32, 48, 60, 80, 120)


def summarize_replicas(replicas):
    """Përmbledh gabimin standard dhe intervalin me percentila."""
    lo, hi = np.quantile(replicas, (0.025, 0.975))
    return replicas.std(ddof=1), lo, hi


def relative_gain(sensor_a, sensor_b, axis=-1):
    """Fitimi relativ i sensorit B kundrejt A, në përqindje."""
    return 100 * (np.mean(sensor_b, axis=axis) / np.mean(sensor_a, axis=axis) - 1)


def paired_readings():
    """Matje sintetike të dy sensorëve që lexojnë të njëjtin impuls."""
    rng = np.random.default_rng(572)
    n = 36
    drive = rng.normal(2.50, 0.18, size=n)
    a = drive + rng.normal(0, 0.020, size=n)
    b = (1 + PAIRED_GAIN_PERCENT / 100) * drive + rng.normal(0, 0.025, size=n)
    return pd.DataFrame({"run": np.arange(1, n + 1), "sensor_A_V": a, "sensor_B_V": b})


def paired_calibration():
    """Krahason rikampionimin sipas impulseve dhe sipas kolonave."""
    readings = paired_readings()
    a = readings["sensor_A_V"].to_numpy()
    b = readings["sensor_B_V"].to_numpy()
    n = len(readings)
    result = stats.bootstrap(
        (a, b), relative_gain, paired=True, vectorized=True,
        n_resamples=DEFAULT_B, batch=2_000, method="percentile",
        rng=np.random.default_rng(PAIRED_SEED),
    )
    shared = np.random.default_rng(PAIRED_SEED).integers(n, size=(DEFAULT_B, n))
    paired = relative_gain(a[shared], b[shared])
    np.testing.assert_allclose(paired, result.bootstrap_distribution)

    rng_unpaired = np.random.default_rng(576)
    ids_a = rng_unpaired.integers(n, size=(DEFAULT_B, n))
    ids_b = rng_unpaired.integers(n, size=(DEFAULT_B, n))
    unpaired = relative_gain(a[ids_a], b[ids_b])
    summary = pd.DataFrame(
        [summarize_replicas(paired), summarize_replicas(unpaired)],
        columns=["SE_pp", "lower_pct", "upper_pct"], index=["Çifte", "Kolona veçmas"],
    )
    gradient = 100 * np.array([-b.mean() / a.mean()**2, 1 / a.mean()])
    covariance = readings[["sensor_A_V", "sensor_B_V"]].cov().to_numpy()
    delta_se = np.sqrt(gradient @ covariance @ gradient / n)
    return readings, paired, unpaired, summary, delta_se


def rc_voltage(time_s, amplitude_V, tau_s, offset_V):
    """Tensioni i shkarkimit RC në kohën time_s."""
    return offset_V + amplitude_V * np.exp(-time_s / tau_s)


def fit_rc(time_s, voltage_V, sigma_V):
    """Përshtatja e peshuar për V0, tau dhe V_infinity."""
    start = [max(voltage_V[0] - voltage_V[-1], 0.05), 0.8, voltage_V[-1]]
    return optimize.curve_fit(
        rc_voltage, time_s, voltage_V, p0=start,
        sigma=sigma_V, absolute_sigma=True,
        bounds=([0, 1e-6, -np.inf], [np.inf, np.inf, np.inf]),
    )


def rc_readings():
    """Të dhëna sintetike për një shkarkim RC në kohë të caktuara."""
    rng = np.random.default_rng(202)
    time_s = np.linspace(0, 3.5, 61)
    sigma_V = 0.025 + 0.020 * np.exp(-time_s / 0.60)
    voltage_V = rc_voltage(time_s, 3.0, RC_TAU_S, 0.07) + rng.normal(0, sigma_V)
    return pd.DataFrame({"time_s": time_s, "voltage_V": voltage_V, "sigma_V": sigma_V})


def rc_experiment():
    """Bootstrap parametrik i tau në kohët fikse të matjes."""
    data = rc_readings()
    time_s, voltage_V, sigma_V = data.to_numpy().T
    fitted, covariance = fit_rc(time_s, voltage_V, sigma_V)
    predicted = rc_voltage(time_s, *fitted)
    data["fitted_V"] = predicted
    data["residual_sigma"] = (voltage_V - predicted) / sigma_V

    rng_boot = np.random.default_rng(946)
    boot_tau = np.full(RC_REPLICATES, np.nan)
    for b in range(RC_REPLICATES):
        voltage_star = predicted + rng_boot.normal(0, sigma_V)
        try:
            params_star, _ = fit_rc(time_s, voltage_star, sigma_V)
        except RuntimeError:
            continue
        boot_tau[b] = params_star[1]
    finite_tau = boot_tau[np.isfinite(boot_tau)]
    failures = RC_REPLICATES - finite_tau.size
    if finite_tau.size < 2:
        raise RuntimeError("Duhen të paktën dy përshtatje të përfunduara për të vlerësuar SE.")
    at_bound = int(np.count_nonzero(finite_tau <= 1.001e-6))
    summary = pd.Series(
        {"tau_s": fitted[1], "local_SE_s": np.sqrt(covariance[1, 1]),
         "bootstrap_SE_s": finite_tau.std(ddof=1), "failed": failures, "at_bound": at_bound}
    )
    return data, finite_tau, summary


def grouped_measurements():
    """Dymbëdhjetë seanca të pavarura me zhvendosje të përbashkët brenda secilës."""
    rng = np.random.default_rng(481)
    n_sessions, n_per_session = 12, 16
    session_sd, reading_sd = 0.060, 0.020
    session_offsets = rng.normal(0, session_sd, size=(n_sessions, 1))
    values = TRUE_VOLTAGE_V + session_offsets + rng.normal(
        0, reading_sd, size=(n_sessions, n_per_session)
    )
    data = pd.DataFrame({"session": np.repeat(np.arange(1, n_sessions + 1), n_per_session),
                         "voltage_V": values.ravel()})
    session_means = data.groupby("session")["voltage_V"].mean()
    by_session = resample_statistic(session_means.to_numpy(), np.mean, DEFAULT_B, rng)
    by_reading = resample_statistic(data["voltage_V"].to_numpy(), np.mean, DEFAULT_B, rng)
    reference_se = np.sqrt(session_sd**2 / n_sessions + reading_sd**2 / values.size)
    standard_errors = pd.Series(
        {"Lexime": by_reading.std(ddof=1), "Seanca": by_session.std(ddof=1),
         "Referenca": reference_se}, name="SE_V"
    )
    return data, session_means, standard_errors


def ar1_measurements(rng):
    """Seria e përdorur në të dy shembujt e bootstrap-it me blloqe."""
    n, phi, sigma, burn_in = 240, 0.85, 0.025, 200
    eps = rng.normal(0, sigma, size=n + burn_in)
    series = TRUE_VOLTAGE_V + signal.lfilter([1], [1, -phi], eps)[burn_in:]
    lags = np.arange(1, n)
    variance = sigma**2 / (1 - phi**2)
    exact_se = np.sqrt(variance * (n + 2 * np.sum((n - lags) * phi**lags)) / n**2)
    return series, phi, exact_se


def circular_block_means(series, length, n_resamples, rng):
    """Zgjedh fillime blloqesh, bashkon blloqet dhe mban n elementet e para."""
    n = len(series)
    blocks_per_sample = (n + length - 1) // length
    starts = rng.integers(n, size=(n_resamples, blocks_per_sample))
    indices = (starts[..., None] + np.arange(length)) % n
    indices = indices.reshape(n_resamples, -1)[:, :n]
    return series[indices].mean(axis=1)


def block_sensitivity():
    """SE-ja e mesatares sipas gjatësisë së bllokut."""
    series, phi, reference_se = ar1_measurements(np.random.default_rng(907))
    rng = np.random.default_rng(908)
    standard_errors = [
        circular_block_means(series, length, DEFAULT_B, rng).std(ddof=1)
        for length in BLOCK_LENGTHS
    ]
    results = pd.Series(standard_errors, index=pd.Index(BLOCK_LENGTHS, name="L"), name="SE_V")
    return series, phi, reference_se, results


def coverage_comparison():
    """Simulon mbulimin për mesataren e dy popullatave me parametër të njohur."""
    rng = np.random.default_rng(785)
    rows = []
    for population, true_mean in (("Normal", 0.0), ("Eksponencial", 1.0)):
        for n in COVERAGE_SAMPLE_SIZES:
            shape = (COVERAGE_TRIALS, n)
            samples = rng.normal(size=shape) if population == "Normal" else rng.exponential(size=shape)
            student_quantile = stats.t.ppf(0.975, df=n - 1)
            counts = np.zeros(3, dtype=int)
            for sample in samples:
                point_estimate = sample.mean()
                sample_se = sample.std(ddof=1) / np.sqrt(n)
                indices = rng.integers(n, size=(COVERAGE_REPLICATES, n))
                replicas = sample[indices]
                replica_means = replicas.mean(axis=1)
                replica_ses = replicas.std(axis=1, ddof=1) / np.sqrt(n)
                if np.any(replica_ses <= 0):
                    raise ValueError("Studentizimi kërkon SE pozitive në rikampionime.")
                pct = np.quantile(replica_means, (0.025, 0.975))
                pivot = (replica_means - point_estimate) / replica_ses
                pivot_quantiles = np.quantile(pivot, (0.975, 0.025))
                intervals = np.array([
                    point_estimate + np.array([-1, 1]) * student_quantile * sample_se,
                    pct,
                    point_estimate - pivot_quantiles * sample_se,
                ])
                counts += (intervals[:, 0] <= true_mean) & (true_mean <= intervals[:, 1])
            for method, hits in zip(("Student", "Percentila", "Bootstrap-t"), counts):
                low, high = stats.binomtest(int(hits), COVERAGE_TRIALS).proportion_ci(method="wilson")
                rows.append((population, n, method, hits / COVERAGE_TRIALS, low, high))
    return pd.DataFrame(rows, columns=["population", "n", "method", "coverage", "lower_mc", "upper_mc"])


def main():
    parser = argparse.ArgumentParser(description="Zbatime me të dhëna sintetike.")
    parser.add_argument("case", choices=("paired", "rc", "groups", "blocks", "coverage"),
                        help="Shembulli që do të ekzekutohet")
    args = parser.parse_args()
    if args.case == "paired":
        readings, _, _, summary, delta_se = paired_calibration()
        sensor_a, sensor_b = readings[["sensor_A_V", "sensor_B_V"]].to_numpy().T
        gain = relative_gain(sensor_a, sensor_b)
        print(f"Fitimi relativ {gain:.4f} %, SE nga linearizimi {delta_se:.4f} pp.")
        print(summary.round(4).to_string())
    elif args.case == "rc":
        _, boot_tau, summary = rc_experiment()
        interval = np.quantile(boot_tau, (0.025, 0.975))
        print(summary.round(5).to_string())
        print(f"Intervali 95% për tau [{interval[0]:.5f}, {interval[1]:.5f}] s.")
    elif args.case == "groups":
        _, _, standard_errors = grouped_measurements()
        print((standard_errors * 1_000).rename("SE_mV").round(3).to_string())
    elif args.case == "blocks":
        _, _, reference, standard_errors = block_sensitivity()
        print(f"Referenca teorike {1_000 * reference:.3f} mV.")
        print((standard_errors * 1_000).rename("SE_mV").round(3).to_string())
    else:
        print(coverage_comparison().round(4).to_string(index=False))


if __name__ == "__main__":
    main()
