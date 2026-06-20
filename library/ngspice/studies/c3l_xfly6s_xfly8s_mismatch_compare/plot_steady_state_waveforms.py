#!/usr/bin/env python3
"""Plot steady-state phase currents and flying-cap voltages."""

from __future__ import annotations

import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path("tmp/matplotlib").resolve()))
os.environ.setdefault("XDG_CACHE_HOME", str(Path("tmp").resolve()))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


OUTDIR = Path("output/c3l_xfly6s_xfly8s_mismatch_compare")
LAST_WINDOW = 12e-6

TOPOLOGIES = ["xfly6s", "c3l", "xfly8s"]
LABELS = {"xfly6s": "Xfly6S", "c3l": "C3L", "xfly8s": "Xfly8S"}

CONDITIONS = {
    "nominal": {
        "label": "No mismatch, Rl1=Rl2=20 mOhm",
        "raws": {
            "xfly6s": Path("output/xfly6s_transient/xfly6s_transient.raw"),
            "c3l": Path("output/c3l_transient/c3l_transient.raw"),
            "xfly8s": Path("output/xfly8s_transient/xfly8s_transient.raw"),
        },
    },
    "mismatch": {
        "label": "DCR mismatch, Rl1=20 mOhm, Rl2=25 mOhm",
        "raws": {
            "xfly6s": Path("output/c3l_xfly6s_dcr_imbalance_compare/xfly6s_dcr_imbalance.raw"),
            "c3l": Path("output/c3l_xfly6s_dcr_imbalance_compare/c3l_dcr_imbalance.raw"),
            "xfly8s": Path("output/c3l_xfly6s_dcr_imbalance_compare/xfly8s_dcr_imbalance.raw"),
        },
    },
}

CAP_REFS = {
    "xfly6s": [
        ("V(Cfly1)", "v(cfly1_p)", "v(l_sw)"),
        ("V(Cfly2)", "v(cfly2_p)", "v(r_sw)"),
    ],
    "c3l": [
        ("V(Cfly left)", "v(cfly_l_p)", "v(l_bot)"),
        ("V(Cfly right)", "v(cfly_r_p)", "v(r_bot)"),
    ],
    "xfly8s": [
        ("V(Cfly1)", "v(cfly1_p)", "v(l_bot)"),
        ("V(Cfly2)", "v(cfly2_p)", "v(r_bot)"),
    ],
}


def read_selected_ascii_raw(path: Path, selected: list[str]) -> dict[str, np.ndarray]:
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
                    raise ValueError(f"{path}: No. Variables missing before Variables block")
                for _ in range(nvars):
                    names.append(next(f).split()[1])
            elif line.startswith("Values:"):
                break

        if nvars is None or npoints is None:
            raise ValueError(f"{path}: missing raw-file dimensions")

        missing = [name for name in selected if name not in names]
        if missing:
            raise ValueError(f"{path}: missing variables {missing}")

        selected_idx = {names.index(name): name for name in selected}
        data = {name: np.empty(npoints, dtype=np.float64) for name in selected}
        point = 0
        while point < npoints:
            line = f.readline()
            if not line:
                break
            if not line.strip():
                continue
            parts = line.split()
            if 0 in selected_idx:
                data[selected_idx[0]][point] = float(parts[1])
            for var in range(1, nvars):
                value = float(f.readline().strip())
                if var in selected_idx:
                    data[selected_idx[var]][point] = value
            point += 1

    if point != npoints:
        raise ValueError(f"{path}: expected {npoints} points, parsed {point}")
    return data


def load_waveform(topo: str, condition: str) -> dict[str, np.ndarray | list[tuple[str, np.ndarray]]]:
    cap_vars = [node for _, pos, neg in CAP_REFS[topo] for node in (pos, neg)]
    selected = ["time", "i(l1)", "i(vl2sense)", *cap_vars]
    raw = CONDITIONS[condition]["raws"][topo]
    d = read_selected_ascii_raw(raw, selected)
    caps = [(label, d[pos] - d[neg]) for label, pos, neg in CAP_REFS[topo]]
    return {
        "time": d["time"],
        "il1": d["i(l1)"],
        "il2": d["i(vl2sense)"],
        "caps": caps,
    }


def last_window(time: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    mask = time >= (time[-1] - LAST_WINDOW)
    x_us = (time[mask] - time[mask][0]) * 1e6
    return mask, x_us


def plot_phase_currents(data: dict[tuple[str, str], dict]) -> None:
    fig, axes = plt.subplots(3, 2, figsize=(13, 10), sharex=True)
    for row, topo in enumerate(TOPOLOGIES):
        for col, condition in enumerate(["nominal", "mismatch"]):
            ax = axes[row, col]
            wf = data[(topo, condition)]
            mask, x_us = last_window(wf["time"])
            il1 = wf["il1"][mask]
            il2 = wf["il2"][mask]
            ax.plot(x_us, il1, label="i(L1)", linewidth=1.05)
            ax.plot(x_us, il2, label="i(L2)", linewidth=1.05)
            ax.plot(x_us, il1 + il2, label="i(L1)+i(L2)", linewidth=0.9, alpha=0.7)
            ax.set_title(f"{LABELS[topo]} - {CONDITIONS[condition]['label']}")
            ax.set_ylabel("Current (A)")
            ax.grid(True, alpha=0.25)
            ax.legend(loc="best", fontsize=8)
    for ax in axes[-1, :]:
        ax.set_xlabel("Time in final 12 us window (us)")
    fig.suptitle("Steady-State Phase Current Waveforms", y=0.995)
    fig.tight_layout()
    fig.savefig(OUTDIR / "steady_state_phase_currents_with_without_mismatch.png", dpi=180)
    plt.close(fig)


def plot_flying_caps(data: dict[tuple[str, str], dict]) -> None:
    fig, axes = plt.subplots(3, 2, figsize=(13, 10), sharex=True)
    for row, topo in enumerate(TOPOLOGIES):
        for col, condition in enumerate(["nominal", "mismatch"]):
            ax = axes[row, col]
            wf = data[(topo, condition)]
            mask, x_us = last_window(wf["time"])
            for label, cap in wf["caps"]:
                ax.plot(x_us, cap[mask], label=label, linewidth=1.1)
            ax.axhline(6.0, color="black", alpha=0.35, linewidth=0.8)
            ax.set_title(f"{LABELS[topo]} - {CONDITIONS[condition]['label']}")
            ax.set_ylabel("Voltage (V)")
            ax.grid(True, alpha=0.25)
            ax.legend(loc="best", fontsize=8)
    for ax in axes[-1, :]:
        ax.set_xlabel("Time in final 12 us window (us)")
    fig.suptitle("Steady-State Flying-Capacitor Voltage Waveforms", y=0.995)
    fig.tight_layout()
    fig.savefig(OUTDIR / "steady_state_flying_caps_with_without_mismatch.png", dpi=180)
    plt.close(fig)


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    data = {
        (topo, condition): load_waveform(topo, condition)
        for topo in TOPOLOGIES
        for condition in ["nominal", "mismatch"]
    }
    plot_phase_currents(data)
    plot_flying_caps(data)
    print(OUTDIR / "steady_state_phase_currents_with_without_mismatch.png")
    print(OUTDIR / "steady_state_flying_caps_with_without_mismatch.png")


if __name__ == "__main__":
    main()
