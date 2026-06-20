#!/usr/bin/env python3
"""Plot Nvidia-ChenKudva Figure 1 XBFLY-8S NGSpice ASCII raw results."""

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


RAW = Path("output/nvidia_chenkudva_fig1/nvidia_chenkudva_fig1_xbfly8s.raw")
OUTDIR = Path("output/nvidia_chenkudva_fig1")
RLOAD = 0.18
MEAS_FROM = 900e-6
MEAS_TO = 978e-6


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
                    parts = next(f).split()
                    names.append(parts[1])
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


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    names, data = read_ascii_raw(RAW)
    d = {name: data[:, idx] for idx, name in enumerate(names)}
    t = d["time"]
    vcfly1 = d["v(cfly1_p)"] - d["v(l_sw)"]
    vcfly2 = d["v(cfly2_p)"] - d["v(r_sw)"]

    last = t >= (t[-1] - 6e-6)
    t_us = (t[last] - t[last][0]) * 1e6

    fig, ax = plt.subplots(figsize=(12, 4.8))
    gates = ["v(g_a)", "v(g_b)", "v(g_abar)", "v(g_bbar)"]
    for idx, gate in enumerate(gates):
        ax.step(t_us, d[gate][last] / 5.0 + 1.35 * idx, where="post", linewidth=1.4)
    ax.set_yticks([0.5 + 1.35 * i for i in range(len(gates))], gates)
    ax.set_xlabel("Time (us)")
    ax.set_title("Figure 1 A/B Control Signals, Last Three Switching Periods")
    ax.grid(True, axis="x", alpha=0.25)
    fig.tight_layout()
    fig.savefig(OUTDIR / "control_signals_last_6us.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(12, 4.8))
    ax.plot(t_us, d["i(lx1)"][last], label="i(LX1)", linewidth=1.3)
    ax.plot(t_us, d["i(vlx2sense)"][last], label="i(LX2)", linewidth=1.3)
    ax.axhline(5.0, color="black", linewidth=0.8, alpha=0.4)
    ax.set_xlabel("Time (us)")
    ax.set_ylabel("Current (A)")
    ax.set_title("Coupled Inductor Currents, Last Three Switching Periods")
    ax.grid(True, alpha=0.25)
    ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(OUTDIR / "inductor_currents_last_6us.png", dpi=180)
    plt.close(fig)

    fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
    axes[0].step(t_us, d["v(l_sw)"][last], where="post", label="left switch node", linewidth=1.2)
    axes[0].step(t_us, d["v(r_sw)"][last], where="post", label="right switch node", linewidth=1.2)
    axes[0].set_ylabel("Voltage (V)")
    axes[0].set_title("Inductor Switch Nodes")
    axes[0].grid(True, alpha=0.25)
    axes[0].legend(loc="best")
    for name in ["v(l_top)", "v(l_mid)", "v(r_top)", "v(r_mid)"]:
        axes[1].plot(t_us, d[name][last], label=name, linewidth=1.0)
    axes[1].set_xlabel("Time (us)")
    axes[1].set_ylabel("Voltage (V)")
    axes[1].set_title("Stacked Switch Nodes")
    axes[1].grid(True, alpha=0.25)
    axes[1].legend(loc="best", ncols=2)
    fig.tight_layout()
    fig.savefig(OUTDIR / "switch_nodes_last_6us.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(12, 4.8))
    ax.plot(t_us, vcfly1[last], label="V(CFLY1): cfly1_p - l_sw", linewidth=1.3)
    ax.plot(t_us, vcfly2[last], label="V(CFLY2): cfly2_p - r_sw", linewidth=1.3)
    ax.axhline(6.0, color="black", linewidth=0.8, alpha=0.4)
    ax.set_xlabel("Time (us)")
    ax.set_ylabel("Voltage (V)")
    ax.set_title("Flying Capacitor Voltages, Last Three Switching Periods")
    ax.grid(True, alpha=0.25)
    ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(OUTDIR / "flying_capacitor_voltages_last_6us.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(12, 4.8))
    stride = max(1, len(t) // 8000)
    ax.plot(t[::stride] * 1e3, d["v(vout)"][::stride], linewidth=1.1)
    ax.axhline(1.8, color="black", linewidth=0.8, alpha=0.5)
    ax.axvspan(MEAS_FROM * 1e3, MEAS_TO * 1e3, color="gray", alpha=0.12, label="measurement window")
    ax.set_xlabel("Time (ms)")
    ax.set_ylabel("Vout (V)")
    ax.set_title("Output Voltage, 30% Duty, 978 us Settling Run")
    ax.grid(True, alpha=0.25)
    ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(OUTDIR / "vout_validation.png", dpi=180)
    plt.close(fig)

    mask = (t >= MEAS_FROM) & (t <= MEAS_TO)
    vavg = tavg(t, d["v(vout)"], mask)
    measurements = {
        "window": "900us_to_978us",
        "vout_avg": vavg,
        "vout_min": float(np.min(d["v(vout)"][mask])),
        "vout_max": float(np.max(d["v(vout)"][mask])),
        "iout_avg": vavg / RLOAD,
        "ilx1_avg": tavg(t, d["i(lx1)"], mask),
        "ilx2_avg": tavg(t, d["i(vlx2sense)"], mask),
        "vcfly1_avg": tavg(t, vcfly1, mask),
        "vcfly1_min": float(np.min(vcfly1[mask])),
        "vcfly1_max": float(np.max(vcfly1[mask])),
        "vcfly2_avg": tavg(t, vcfly2, mask),
        "vcfly2_min": float(np.min(vcfly2[mask])),
        "vcfly2_max": float(np.max(vcfly2[mask])),
        "points": int(len(t)),
        "raw_file": str(RAW)
    }
    (OUTDIR / "measurements.json").write_text(json.dumps(measurements, indent=2) + "\n")
    print(json.dumps(measurements, indent=2))


if __name__ == "__main__":
    main()
