#!/usr/bin/env python3
"""Plot scaled high-frequency mismatch current/cap/startup comparison."""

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


OUTDIR = Path("output/c3l_xfly6s_dcr_imbalance_compare")
LAST_WINDOW = 100e-9
ENVELOPE_WINDOW = 100e-9
STARTUP_VIEW_TO = 10e-6
VHIGH = 1.8
RLOAD = 0.1625
MEAS_FROM = 19.8e-6
MEAS_TO = 20.0e-6

CASES = {
    "xfly6s": {
        "label": "Xfly6S",
        "csv": OUTDIR / "xfly6s_scaled_mismatch_long_timeseries.csv",
        "caps": ("V(Cfly1)", "V(Cfly2)"),
    },
    "c3l": {
        "label": "C3L",
        "csv": OUTDIR / "c3l_scaled_mismatch_long_timeseries.csv",
        "caps": ("V(Cfly left)", "V(Cfly right)"),
    },
    "xfly8s": {
        "label": "Xfly8S",
        "csv": OUTDIR / "xfly8s_scaled_mismatch_long_timeseries.csv",
        "caps": ("V(Cfly1)", "V(Cfly2)"),
    },
}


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


def load_case(case: dict) -> dict[str, object]:
    raw = np.loadtxt(case["csv"], usecols=(0, 3, 5, 7, 9, 11, 13, 15))
    return {
        "time": raw[:, 0],
        "vout": raw[:, 1],
        "caps": [
            (case["caps"][0], raw[:, 2] - raw[:, 3]),
            (case["caps"][1], raw[:, 4] - raw[:, 5]),
        ],
        "il1": raw[:, 6],
        "il2": raw[:, 7],
    }


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    data = {key: load_case(case) for key, case in CASES.items()}
    summaries = {}

    fig, axes = plt.subplots(3, 3, figsize=(15, 8.8))
    for col, (key, case) in enumerate(CASES.items()):
        wf = data[key]
        t = wf["time"]
        mask = t >= (t[-1] - LAST_WINDOW)
        meas = (t >= MEAS_FROM) & (t <= MEAS_TO)
        x_ns = (t[mask] - t[mask][0]) * 1e9

        il1 = wf["il1"]
        il2 = wf["il2"]
        iout = il1 + il2
        ax_i = axes[0, col]
        ax_i.plot(x_ns, il1[mask], label="i(L1), 20 mOhm", linewidth=1.05)
        ax_i.plot(x_ns, il2[mask], label="i(L2), 25 mOhm", linewidth=1.05)
        ax_i.plot(x_ns, iout[mask], label="i(L1)+i(L2)", linewidth=0.95, alpha=0.72)
        ax_i.set_title(f"{case['label']} Phase Currents")
        ax_i.set_ylabel("Current (A)" if col == 0 else "")
        ax_i.grid(True, alpha=0.25)
        ax_i.legend(loc="best", fontsize=8)

        ax_v = axes[1, col]
        for label, cap in wf["caps"]:
            ax_v.plot(x_ns, cap[mask], label=label, linewidth=1.05)
        ax_v.axhline(VHIGH, color="black", linewidth=0.8, alpha=0.35)
        ax_v.set_title(f"{case['label']} Flying-Cap Voltages")
        ax_v.set_ylabel("Voltage (V)" if col == 0 else "")
        ax_v.set_xlabel("Time in final 100 ns window (ns)")
        ax_v.grid(True, alpha=0.25)
        ax_v.legend(loc="best", fontsize=8)

        ax_env = axes[2, col]
        for label, cap in wf["caps"]:
            centers, cap_env = windowed_mean(t, cap, ENVELOPE_WINDOW)
            view = centers <= STARTUP_VIEW_TO
            ax_env.plot(centers[view] * 1e6, cap_env[view], label=label, linewidth=1.05)
        ax_env.axhline(VHIGH, color="black", linewidth=0.8, alpha=0.35)
        ax_env.set_title(f"{case['label']} Cfly Startup Envelope")
        ax_env.set_ylabel("Average Voltage (V)" if col == 0 else "")
        ax_env.set_xlabel("Time since startup (us)")
        ax_env.set_xlim(0, STARTUP_VIEW_TO * 1e6)
        ax_env.grid(True, alpha=0.25)
        ax_env.legend(loc="best", fontsize=8)

        cap_vals = [cap for _, cap in wf["caps"]]
        il1_avg = tavg(t, il1, meas)
        il2_avg = tavg(t, il2, meas)
        isum_avg = tavg(t, iout, meas)
        summaries[key] = {
            "vout_avg": tavg(t, wf["vout"], meas),
            "iout_avg_from_vout": tavg(t, wf["vout"], meas) / RLOAD,
            "inductor_sum_avg": isum_avg,
            "il1_avg": il1_avg,
            "il2_avg": il2_avg,
            "il1_share_pct": 100.0 * il1_avg / isum_avg,
            "il2_share_pct": 100.0 * il2_avg / isum_avg,
            "phase_current_delta_a": il1_avg - il2_avg,
            "inductor_sum_pp": float(np.max(iout[meas]) - np.min(iout[meas])),
            "flying_cap_avg": [tavg(t, cap, meas) for cap in cap_vals],
            "flying_cap_pp": [float(np.max(cap[meas]) - np.min(cap[meas])) for cap in cap_vals],
        }

    fig.suptitle("Scaled Converter Comparison with DCR Mismatch: Rl1=20 mOhm, Rl2=25 mOhm", y=0.992)
    fig.tight_layout()
    outfile = OUTDIR / "scaled_mismatch_current_voltage_3x3_100ns_10us.png"
    fig.savefig(outfile, dpi=180)
    plt.close(fig)

    result = {
        "operating_point": {
            "vin_v": 3.6,
            "vout_target_v": 0.65,
            "iout_target_a": 4.0,
            "duty": 0.40,
            "rload_ohm": RLOAD,
            "rl1_ohm": 0.020,
            "rl2_ohm": 0.025,
            "xfly6s_fsw_hz": 100e6,
            "c3l_fsw_hz": 50e6,
            "xfly8s_fsw_hz": 50e6,
            "lout_h": 3e-9,
            "k": 0.7,
            "cfly_f": 100e-9,
            "cout_f": 100e-9,
        },
        "measure_window": "19.8 us to 20.0 us",
        "plot": str(outfile),
        "cases": summaries,
    }
    (OUTDIR / "scaled_mismatch_summary.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
    print(outfile)


if __name__ == "__main__":
    main()
