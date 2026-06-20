#!/usr/bin/env python3
"""Plot the C3L long-settling run for flying-capacitor balance."""

from __future__ import annotations

import json
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path("tmp/matplotlib").resolve()))
os.environ.setdefault("XDG_CACHE_HOME", str(Path("tmp").resolve()))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


CSV = Path("output/c3l_transient/c3l_long_settling_timeseries.csv")
OUTDIR = Path("output/c3l_transient")
LAST_WINDOW = 240e-9
ENVELOPE_WINDOW = 100e-9
MEAS_FROM = 19.8e-6
MEAS_TO = 20.0e-6
RLOAD = 0.1625


def tavg(t: np.ndarray, y: np.ndarray, mask: np.ndarray) -> float:
    ts = t[mask]
    return float(np.trapezoid(y[mask], ts) / (ts[-1] - ts[0]))


def windowed_mean(t: np.ndarray, y: np.ndarray, width: float) -> tuple[np.ndarray, np.ndarray]:
    edges = np.arange(t[0], t[-1] + width, width)
    centers = 0.5 * (edges[:-1] + edges[1:])
    means = np.empty(len(centers), dtype=np.float64)
    for idx, (lo, hi) in enumerate(zip(edges[:-1], edges[1:])):
        mask = (t >= lo) & (t < hi)
        means[idx] = float(np.mean(y[mask])) if np.any(mask) else np.nan
    valid = np.isfinite(means)
    return centers[valid], means[valid]


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    raw = np.loadtxt(CSV, usecols=(0, 3, 5, 7, 9, 11, 13, 15))
    t = raw[:, 0]
    vout = raw[:, 1]
    vcfly_l = raw[:, 2] - raw[:, 3]
    vcfly_r = raw[:, 4] - raw[:, 5]
    il1 = raw[:, 6]
    il2 = raw[:, 7]
    iout = il1 + il2

    centers_l, env_l = windowed_mean(t, vcfly_l, ENVELOPE_WINDOW)
    centers_r, env_r = windowed_mean(t, vcfly_r, ENVELOPE_WINDOW)
    centers_o, env_o = windowed_mean(t, vout, ENVELOPE_WINDOW)

    fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
    axes[0].plot(centers_l * 1e6, env_l, label="left Cfly avg", linewidth=1.1)
    axes[0].plot(centers_r * 1e6, env_r, label="right Cfly avg", linewidth=1.1)
    axes[0].axhline(1.8, color="black", linewidth=0.8, alpha=0.35)
    axes[0].set_ylabel("Cfly avg (V)")
    axes[0].set_title("C3L Flying-Capacitor Average Envelope, 100 ns Windows")
    axes[0].grid(True, alpha=0.25)
    axes[0].legend(loc="best")

    axes[1].plot(centers_l * 1e6, (env_l - env_r) * 1e3, label="left-right cap avg split", linewidth=1.1)
    axes[1].plot(centers_o * 1e6, (env_o - np.mean(env_o[-10:])) * 1e3, label="Vout avg AC component", linewidth=1.0, alpha=0.8)
    axes[1].axhline(0, color="black", linewidth=0.8, alpha=0.35)
    axes[1].set_xlabel("Time (us)")
    axes[1].set_ylabel("Voltage (mV)")
    axes[1].set_title("C3L Cap Split and Output Envelope")
    axes[1].grid(True, alpha=0.25)
    axes[1].legend(loc="best")
    fig.tight_layout()
    fig.savefig(OUTDIR / "c3l_flying_cap_settling_20us.png", dpi=180)
    plt.close(fig)

    last = t >= (t[-1] - LAST_WINDOW)
    x_ns = (t[last] - t[last][0]) * 1e9
    fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
    axes[0].plot(x_ns, il1[last], label="i(L1)", linewidth=1.05)
    axes[0].plot(x_ns, il2[last], label="i(L2)", linewidth=1.05)
    axes[0].plot(x_ns, iout[last], label="i(L1)+i(L2)", linewidth=0.95, alpha=0.72)
    axes[0].set_ylabel("Current (A)")
    axes[0].set_title("C3L Final 240 ns Phase Currents After 20 us")
    axes[0].grid(True, alpha=0.25)
    axes[0].legend(loc="best")

    axes[1].plot(x_ns, vcfly_l[last], label="left Cfly", linewidth=1.05)
    axes[1].plot(x_ns, vcfly_r[last], label="right Cfly", linewidth=1.05)
    axes[1].axhline(1.8, color="black", linewidth=0.8, alpha=0.35)
    axes[1].set_xlabel("Time in final 240 ns window (ns)")
    axes[1].set_ylabel("Voltage (V)")
    axes[1].set_title("C3L Final 240 ns Flying-Capacitor Voltages After 20 us")
    axes[1].grid(True, alpha=0.25)
    axes[1].legend(loc="best")
    fig.tight_layout()
    fig.savefig(OUTDIR / "c3l_final_current_cap_after_20us.png", dpi=180)
    plt.close(fig)

    mask = (t >= MEAS_FROM) & (t <= MEAS_TO)
    measurements = {
        "window": "19p8us_to_20us",
        "vout_avg": tavg(t, vout, mask),
        "iout_avg": tavg(t, vout, mask) / RLOAD,
        "il1_avg": tavg(t, il1, mask),
        "il2_avg": tavg(t, il2, mask),
        "il1_pp": float(np.max(il1[mask]) - np.min(il1[mask])),
        "il2_pp": float(np.max(il2[mask]) - np.min(il2[mask])),
        "iout_pp": float(np.max(iout[mask]) - np.min(iout[mask])),
        "vcfly_l_avg": tavg(t, vcfly_l, mask),
        "vcfly_r_avg": tavg(t, vcfly_r, mask),
        "vcfly_l_pp": float(np.max(vcfly_l[mask]) - np.min(vcfly_l[mask])),
        "vcfly_r_pp": float(np.max(vcfly_r[mask]) - np.min(vcfly_r[mask])),
        "vcfly_avg_split_mv": (tavg(t, vcfly_l, mask) - tavg(t, vcfly_r, mask)) * 1e3,
        "points": int(len(t)),
        "csv_file": str(CSV),
    }
    (OUTDIR / "c3l_long_settling_measurements.json").write_text(json.dumps(measurements, indent=2) + "\n")
    print(json.dumps(measurements, indent=2))


if __name__ == "__main__":
    main()
