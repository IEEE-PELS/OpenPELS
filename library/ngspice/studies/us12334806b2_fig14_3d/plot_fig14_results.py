#!/usr/bin/env python3
"""Plot US12334806B2 Figure 14 NGSpice ASCII raw results."""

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


RAW = Path("output/us12334806b2_fig14/us12334806b2_fig14_3d.raw")
OUTDIR = Path("output/us12334806b2_fig14")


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


def save_control_plot(t_us: np.ndarray, d: dict[str, np.ndarray]) -> None:
    gates = [
        "v(g_q1a)",
        "v(g_q2a)",
        "v(g_q3a)",
        "v(g_q4a)",
        "v(g_q1b)",
        "v(g_q2b)",
        "v(g_q3b)",
        "v(g_q4b)",
    ]
    fig, ax = plt.subplots(figsize=(13, 6))
    for idx, gate in enumerate(gates):
        ax.step(t_us, d[gate] / 5.0 + idx * 1.35, where="post", linewidth=1.4)
    ax.set_yticks([i * 1.35 + 0.5 for i in range(len(gates))], gates)
    ax.set_xlabel("Time (us)")
    ax.set_title("Figure 18 Control Signals, Last Three Switching Periods")
    ax.grid(True, axis="x", alpha=0.25)
    ax.set_ylim(-0.3, len(gates) * 1.35)
    fig.tight_layout()
    fig.savefig(OUTDIR / "control_signals_last_6us.png", dpi=180)
    plt.close(fig)


def save_current_plot(t_us: np.ndarray, d: dict[str, np.ndarray]) -> None:
    fig, ax = plt.subplots(figsize=(12, 4.5))
    ax.plot(t_us, d["i(lla)"], label="i(LA)", linewidth=1.4)
    ax.plot(t_us, d["i(llb)"], label="i(LB)", linewidth=1.4)
    ax.axhline(5.0, color="black", linewidth=0.8, alpha=0.4)
    ax.set_xlabel("Time (us)")
    ax.set_ylabel("Current (A)")
    ax.set_title("Output Inductor Currents, Last Three Switching Periods")
    ax.grid(True, alpha=0.25)
    ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(OUTDIR / "inductor_currents_last_6us.png", dpi=180)
    plt.close(fig)


def save_switch_node_plot(t_us: np.ndarray, d: dict[str, np.ndarray]) -> None:
    fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
    axes[0].step(t_us, d["v(swa)"], where="post", label="SWA", linewidth=1.3)
    axes[0].step(t_us, d["v(swb)"], where="post", label="SWB", linewidth=1.3)
    axes[0].set_ylabel("Voltage (V)")
    axes[0].set_title("Primary Switch Nodes")
    axes[0].grid(True, alpha=0.25)
    axes[0].legend(loc="best")

    for name in ["v(a_q4_q3)", "v(a_q3_q2)", "v(b_q4_q3)", "v(b_q3_q2)"]:
        axes[1].plot(t_us, d[name], label=name, linewidth=1.0)
    axes[1].set_xlabel("Time (us)")
    axes[1].set_ylabel("Voltage (V)")
    axes[1].set_title("Intermediate Active Switch Nodes")
    axes[1].grid(True, alpha=0.25)
    axes[1].legend(loc="best", ncols=2)
    fig.tight_layout()
    fig.savefig(OUTDIR / "switch_nodes_last_6us.png", dpi=180)
    plt.close(fig)


def save_vout_plot(t_ms: np.ndarray, d: dict[str, np.ndarray]) -> None:
    fig, ax = plt.subplots(figsize=(12, 4.5))
    stride = max(1, len(t_ms) // 8000)
    ax.plot(t_ms[::stride], d["v(vout)"][::stride], linewidth=1.2)
    ax.axvline(1.0, color="black", linewidth=0.8, linestyle="--", alpha=0.5)
    ax.axhline(1.0, color="black", linewidth=0.8, alpha=0.5)
    ax.set_xlabel("Time (ms)")
    ax.set_ylabel("Vout (V)")
    ax.set_title("Output Voltage Startup and Post-1 ms Regulation")
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    fig.savefig(OUTDIR / "vout_startup_regulation.png", dpi=180)
    plt.close(fig)


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    names, data = read_ascii_raw(RAW)
    idx = {name: i for i, name in enumerate(names)}
    d = {name: data[:, col] for name, col in idx.items()}
    t = d["time"]
    window = t >= (t[-1] - 6e-6)
    t_us = (t[window] - t[window][0]) * 1e6
    dw = {name: values[window] for name, values in d.items()}

    save_control_plot(t_us, dw)
    save_current_plot(t_us, dw)
    save_switch_node_plot(t_us, dw)
    save_vout_plot(t * 1e3, d)

    steady = t >= 1.0e-3
    ts = t[steady]

    def tavg(values: np.ndarray) -> float:
        return float(np.trapezoid(values[steady], ts) / (ts[-1] - ts[0]))

    vout_avg = tavg(d["v(vout)"])
    measurements = {
        "vout_avg_1p0ms_to_1p2ms": vout_avg,
        "vout_min_1p0ms_to_1p2ms": float(np.min(d["v(vout)"][steady])),
        "vout_max_1p0ms_to_1p2ms": float(np.max(d["v(vout)"][steady])),
        "iout_avg_1p0ms_to_1p2ms": vout_avg / 0.1,
        "ila_avg_1p0ms_to_1p2ms": tavg(d["i(lla)"]),
        "ilb_avg_1p0ms_to_1p2ms": tavg(d["i(llb)"]),
        "points": int(len(t)),
        "raw_file": str(RAW),
    }
    (OUTDIR / "measurements.json").write_text(json.dumps(measurements, indent=2) + "\n")
    print(json.dumps(measurements, indent=2))


if __name__ == "__main__":
    main()
