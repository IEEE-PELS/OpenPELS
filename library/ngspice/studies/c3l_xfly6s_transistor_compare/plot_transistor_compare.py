#!/usr/bin/env python3
"""Plot transistor-level C3L vs Xfly6S NGSpice comparison results."""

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


RAW = Path("output/c3l_xfly6s_transistor_compare/c3l_xfly6s_transistor_compare.raw")
OUTDIR = Path("output/c3l_xfly6s_transistor_compare")
RLOAD = 0.18
MEAS_FROM = 1.8e-3
MEAS_TO = 2.0e-3


def read_ascii_raw(path: Path) -> tuple[list[str], np.ndarray]:
    with path.open() as f:
        nvars = None
        npoints = None
        names: list[str] = []
        for line in f:
            if line.startswith("No. Variables:"):
                nvars = int(line.split(":", 1)[1])
            elif line.startswith("No. Points:"):
                npoints = int(line.split(":", 1)[1])
            elif line.startswith("Variables:"):
                if nvars is None:
                    raise ValueError("No. Variables missing before Variables block")
                for _ in range(nvars):
                    names.append(next(f).split()[1])
            elif line.startswith("Values:"):
                break

        if nvars is None or npoints is None:
            raise ValueError("Raw header is missing variable or point count")

        data = np.empty((npoints, nvars), dtype=np.float64)
        point = 0
        while point < npoints:
            line = f.readline()
            if not line:
                break
            if not line.strip():
                continue
            parts = line.split()
            data[point, 0] = float(parts[1])
            for var in range(1, nvars):
                data[point, var] = float(f.readline().strip())
            point += 1

    if point != npoints:
        raise ValueError(f"Expected {npoints} points, parsed {point}")
    return names, data


def tavg(t: np.ndarray, y: np.ndarray, mask: np.ndarray) -> float:
    ts = t[mask]
    return float(np.trapezoid(y[mask], ts) / (ts[-1] - ts[0]))


def stats(t: np.ndarray, y: np.ndarray, mask: np.ndarray) -> dict[str, float]:
    selected = y[mask]
    return {
        "avg": tavg(t, y, mask),
        "min": float(np.min(selected)),
        "max": float(np.max(selected)),
        "pp": float(np.max(selected) - np.min(selected)),
    }


def gate_plot(ax: plt.Axes, t_us: np.ndarray, d: dict[str, np.ndarray], last: np.ndarray, names: list[str]) -> None:
    for idx, name in enumerate(names):
        ax.step(t_us, d[name][last] / 5.0 + 1.35 * idx, where="post", linewidth=1.15)
    ax.set_yticks([0.5 + 1.35 * i for i in range(len(names))], names)
    ax.grid(True, axis="x", alpha=0.25)


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    names, data = read_ascii_raw(RAW)
    d = {name: data[:, idx] for idx, name in enumerate(names)}
    t = d["time"]
    mask = (t >= MEAS_FROM) & (t <= MEAS_TO)
    last = t >= (t[-1] - 8e-6)
    t_us = (t[last] - t[last][0]) * 1e6

    x_cfly1 = d["v(x_cfly1_p)"] - d["v(x_l_sw)"]
    x_cfly2 = d["v(x_cfly2_p)"] - d["v(x_r_sw)"]
    c_cfly_l = d["v(c_l_fly_p)"] - d["v(c_l_bot)"]
    c_cfly_r = d["v(c_r_fly_p)"] - d["v(c_r_bot)"]

    fig, ax = plt.subplots(figsize=(12, 4.8))
    ax.plot(t[mask] * 1e3, d["v(x_vout)"][mask], label="Xfly6S transistor", linewidth=1.1)
    ax.plot(t[mask] * 1e3, d["v(c_vout)"][mask], label="C3L transistor", linewidth=1.1)
    ax.set_xlabel("Time (ms)")
    ax.set_ylabel("Vout (V)")
    ax.set_title("Transistor-Level Output Voltage Comparison")
    ax.grid(True, alpha=0.25)
    ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(OUTDIR / "output_voltage_compare.png", dpi=180)
    plt.close(fig)

    fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
    axes[0].plot(t_us, d["v(x_l_sw)"][last], label="Xfly6S left sw", linewidth=1.1)
    axes[0].plot(t_us, d["v(x_r_sw)"][last], label="Xfly6S right sw", linewidth=1.1)
    axes[0].set_ylabel("Voltage (V)")
    axes[0].set_title("Xfly6S Switch Nodes")
    axes[0].grid(True, alpha=0.25)
    axes[0].legend(loc="best")
    axes[1].plot(t_us, d["v(c_l_sw)"][last], label="C3L left sw", linewidth=1.1)
    axes[1].plot(t_us, d["v(c_r_sw)"][last], label="C3L right sw", linewidth=1.1)
    axes[1].set_xlabel("Time (us)")
    axes[1].set_ylabel("Voltage (V)")
    axes[1].set_title("C3L Switch Nodes")
    axes[1].grid(True, alpha=0.25)
    axes[1].legend(loc="best")
    fig.tight_layout()
    fig.savefig(OUTDIR / "switch_nodes_last_8us.png", dpi=180)
    plt.close(fig)

    fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
    axes[0].plot(t_us, d["i(lx_l1)"][last], label="Xfly6S L1", linewidth=1.1)
    axes[0].plot(t_us, d["i(vx_l2sense)"][last], label="Xfly6S L2", linewidth=1.1)
    axes[0].set_ylabel("Current (A)")
    axes[0].set_title("Xfly6S Coupled Inductor Currents")
    axes[0].grid(True, alpha=0.25)
    axes[0].legend(loc="best")
    axes[1].plot(t_us, d["i(lc_l1)"][last], label="C3L L1", linewidth=1.1)
    axes[1].plot(t_us, d["i(vc_l2sense)"][last], label="C3L L2", linewidth=1.1)
    axes[1].set_xlabel("Time (us)")
    axes[1].set_ylabel("Current (A)")
    axes[1].set_title("C3L Coupled Inductor Currents")
    axes[1].grid(True, alpha=0.25)
    axes[1].legend(loc="best")
    fig.tight_layout()
    fig.savefig(OUTDIR / "inductor_currents_last_8us.png", dpi=180)
    plt.close(fig)

    fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
    gate_plot(axes[0], t_us, d, last, ["v(x_g_a)", "v(x_g_b)", "v(x_g_abar)", "v(x_g_bbar)"])
    axes[0].set_title("Xfly6S Gates")
    gate_plot(
        axes[1],
        t_us,
        d,
        last,
        ["v(c_g_a)", "v(c_g_c)", "v(c_g_cbar)", "v(c_g_abar)", "v(c_g_b)", "v(c_g_d)", "v(c_g_dbar)", "v(c_g_bbar)"],
    )
    axes[1].set_title("C3L Gates")
    axes[1].set_xlabel("Time (us)")
    fig.tight_layout()
    fig.savefig(OUTDIR / "gate_signals_last_8us.png", dpi=180)
    plt.close(fig)

    fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
    axes[0].plot(t_us, x_cfly1[last], label="Xfly6S Cfly1", linewidth=1.1)
    axes[0].plot(t_us, x_cfly2[last], label="Xfly6S Cfly2", linewidth=1.1)
    axes[0].axhline(6.0, color="black", linewidth=0.8, alpha=0.35)
    axes[0].set_ylabel("Voltage (V)")
    axes[0].set_title("Xfly6S Flying Capacitor Voltages")
    axes[0].grid(True, alpha=0.25)
    axes[0].legend(loc="best")
    axes[1].plot(t_us, c_cfly_l[last], label="C3L left Cfly", linewidth=1.1)
    axes[1].plot(t_us, c_cfly_r[last], label="C3L right Cfly", linewidth=1.1)
    axes[1].axhline(6.0, color="black", linewidth=0.8, alpha=0.35)
    axes[1].set_xlabel("Time (us)")
    axes[1].set_ylabel("Voltage (V)")
    axes[1].set_title("C3L Flying Capacitor Voltages")
    axes[1].grid(True, alpha=0.25)
    axes[1].legend(loc="best")
    fig.tight_layout()
    fig.savefig(OUTDIR / "flying_capacitor_voltages_last_8us.png", dpi=180)
    plt.close(fig)

    x_vout = stats(t, d["v(x_vout)"], mask)
    c_vout = stats(t, d["v(c_vout)"], mask)
    x_il1 = stats(t, d["i(lx_l1)"], mask)
    x_il2 = stats(t, d["i(vx_l2sense)"], mask)
    c_il1 = stats(t, d["i(lc_l1)"], mask)
    c_il2 = stats(t, d["i(vc_l2sense)"], mask)

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    axes[0].bar(["Xfly6S", "C3L"], [x_vout["pp"] * 1e3, c_vout["pp"] * 1e3])
    axes[0].set_ylabel("Vout ripple (mV p-p)")
    axes[0].set_title("Output Ripple")
    axes[0].grid(True, axis="y", alpha=0.25)
    axes[1].bar(
        ["X L1", "X L2", "C3L L1", "C3L L2"],
        [x_il1["pp"], x_il2["pp"], c_il1["pp"], c_il2["pp"]],
    )
    axes[1].set_ylabel("Inductor current ripple (A p-p)")
    axes[1].set_title("Phase Current Ripple")
    axes[1].grid(True, axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(OUTDIR / "ripple_summary.png", dpi=180)
    plt.close(fig)

    measurements = {
        "window": "1.8ms_to_2.0ms",
        "assumptions": {
            "Vin": 12.0,
            "duty_ratio": 0.30,
            "xfly6s_fsw_hz": 500000.0,
            "c3l_fsw_hz": 250000.0,
            "switch_model": "ideal voltage-controlled SW with Ron=1m and explicit 20p off capacitance",
        },
        "xfly6s": {
            "vout": x_vout,
            "iout_avg": x_vout["avg"] / RLOAD,
            "il1": x_il1,
            "il2": x_il2,
            "cfly1": stats(t, x_cfly1, mask),
            "cfly2": stats(t, x_cfly2, mask),
        },
        "c3l": {
            "vout": c_vout,
            "iout_avg": c_vout["avg"] / RLOAD,
            "il1": c_il1,
            "il2": c_il2,
            "cfly_left": stats(t, c_cfly_l, mask),
            "cfly_right": stats(t, c_cfly_r, mask),
        },
        "ratios": {
            "c3l_to_xfly6s_vout_pp": c_vout["pp"] / x_vout["pp"],
            "c3l_to_xfly6s_il1_pp": c_il1["pp"] / x_il1["pp"],
            "c3l_to_xfly6s_il2_pp": c_il2["pp"] / x_il2["pp"],
        },
        "points": int(len(t)),
        "raw_file": str(RAW),
    }
    (OUTDIR / "measurements.json").write_text(json.dumps(measurements, indent=2) + "\n")
    print(json.dumps(measurements, indent=2))


if __name__ == "__main__":
    main()
