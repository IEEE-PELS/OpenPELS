#!/usr/bin/env python3
"""Plot standalone C3L transient NGSpice results."""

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


RAW = Path("output/c3l_transient/c3l_transient.raw")
OUTDIR = Path("output/c3l_transient")
RLOAD = 0.1625
MEAS_FROM = 1.8e-6
MEAS_TO = 2.0e-6
LAST_WINDOW = 240e-9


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


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    names, data = read_ascii_raw(RAW)
    d = {name: data[:, idx] for idx, name in enumerate(names)}
    t = d["time"]
    il1 = d["i(l1)"]
    il2 = d["i(vl2sense)"]
    iout = il1 + il2
    vcfly_l = d["v(cfly_l_p)"] - d["v(l_bot)"]
    vcfly_r = d["v(cfly_r_p)"] - d["v(r_bot)"]

    stride = max(1, len(t) // 12000)
    fig, ax = plt.subplots(figsize=(12, 4.8))
    ax.plot(t[::stride] * 1e6, il1[::stride], label="i(L1)", linewidth=1.0)
    ax.plot(t[::stride] * 1e6, il2[::stride], label="i(L2)", linewidth=1.0)
    ax.plot(t[::stride] * 1e6, iout[::stride], label="i(L1)+i(L2)", linewidth=1.0, alpha=0.75)
    ax.set_xlabel("Time (us)")
    ax.set_ylabel("Current (A)")
    ax.set_title("C3L Inductor Current Transient")
    ax.grid(True, alpha=0.25)
    ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(OUTDIR / "inductor_current_transient.png", dpi=180)
    plt.close(fig)

    last = t >= (t[-1] - LAST_WINDOW)
    t_us = (t[last] - t[last][0]) * 1e6
    fig, ax = plt.subplots(figsize=(12, 4.8))
    ax.plot(t_us, il1[last], label="i(L1)", linewidth=1.25)
    ax.plot(t_us, il2[last], label="i(L2)", linewidth=1.25)
    ax.plot(t_us, iout[last], label="i(L1)+i(L2)", linewidth=1.15, alpha=0.75)
    ax.set_xlabel("Time (us)")
    ax.set_ylabel("Current (A)")
    ax.set_title("C3L Inductor Currents, Last 240 ns")
    ax.grid(True, alpha=0.25)
    ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(OUTDIR / "inductor_current_last_240ns.png", dpi=180)
    plt.close(fig)

    fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
    axes[0].plot(t_us, d["v(l_sw)"][last], label="left switch node", linewidth=1.15)
    axes[0].plot(t_us, d["v(r_sw)"][last], label="right switch node", linewidth=1.15)
    axes[0].set_ylabel("Voltage (V)")
    axes[0].set_title("C3L Switch Nodes")
    axes[0].grid(True, alpha=0.25)
    axes[0].legend(loc="best")
    axes[1].plot(t_us, vcfly_l[last], label="left flying cap", linewidth=1.15)
    axes[1].plot(t_us, vcfly_r[last], label="right flying cap", linewidth=1.15)
    axes[1].axhline(1.8, color="black", linewidth=0.8, alpha=0.35)
    axes[1].set_xlabel("Time (us)")
    axes[1].set_ylabel("Voltage (V)")
    axes[1].set_title("Flying Capacitor Voltages")
    axes[1].grid(True, alpha=0.25)
    axes[1].legend(loc="best")
    fig.tight_layout()
    fig.savefig(OUTDIR / "switch_nodes_and_flying_caps_last_240ns.png", dpi=180)
    plt.close(fig)

    fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
    gate_groups = [
        ["v(g_a)", "v(g_c)", "v(g_cbar)", "v(g_abar)"],
        ["v(g_b)", "v(g_d)", "v(g_dbar)", "v(g_bbar)"],
    ]
    for ax, gates, title in zip(axes, gate_groups, ["Left C3L Gates", "Right C3L Gates"]):
        for idx, gate in enumerate(gates):
            ax.step(t_us, d[gate][last] / 5.0 + 1.35 * idx, where="post", linewidth=1.1)
        ax.set_yticks([0.5 + 1.35 * i for i in range(len(gates))], gates)
        ax.set_title(title)
        ax.grid(True, axis="x", alpha=0.25)
    axes[1].set_xlabel("Time (us)")
    fig.tight_layout()
    fig.savefig(OUTDIR / "gate_signals_last_240ns.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(12, 4.8))
    ax.plot(t[::stride] * 1e6, d["v(vout)"][::stride], linewidth=1.0)
    ax.axvspan(MEAS_FROM * 1e6, MEAS_TO * 1e6, color="gray", alpha=0.12, label="measurement window")
    ax.set_xlabel("Time (us)")
    ax.set_ylabel("Vout (V)")
    ax.set_title("C3L Output Voltage Transient")
    ax.grid(True, alpha=0.25)
    ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(OUTDIR / "vout_transient.png", dpi=180)
    plt.close(fig)

    mask = (t >= MEAS_FROM) & (t <= MEAS_TO)
    vout = d["v(vout)"]
    measurements = {
        "window": "1p8us_to_2us",
        "vout_avg": tavg(t, vout, mask),
        "vout_min": float(np.min(vout[mask])),
        "vout_max": float(np.max(vout[mask])),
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
        "points": int(len(t)),
        "raw_file": str(RAW),
    }
    (OUTDIR / "measurements.json").write_text(json.dumps(measurements, indent=2) + "\n")
    print(json.dumps(measurements, indent=2))


if __name__ == "__main__":
    main()
