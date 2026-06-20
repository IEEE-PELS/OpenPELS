#!/usr/bin/env python3
"""Plot a 3x3 current, cap ripple, and cap-startup comparison figure."""

from __future__ import annotations

import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path("tmp/matplotlib").resolve()))
os.environ.setdefault("XDG_CACHE_HOME", str(Path("tmp").resolve()))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


OUTDIR = Path("output/c3l_xfly6s_same_op_compare")
LAST_WINDOW = 100e-9
ENVELOPE_WINDOW = 100e-9
STARTUP_VIEW_TO = 10e-6
VHIGH = 1.8

CASES = {
    "xfly6s": {
        "label": "Xfly6S",
        "raw": Path("output/xfly6s_transient/xfly6s_transient.raw"),
        "long_csv": Path("output/xfly6s_transient/xfly6s_long_settling_timeseries.csv"),
        "caps": [
            ("V(Cfly1)", "v(cfly1_p)", "v(l_sw)"),
            ("V(Cfly2)", "v(cfly2_p)", "v(r_sw)"),
        ],
    },
    "c3l": {
        "label": "C3L",
        "raw": Path("output/c3l_transient/c3l_transient.raw"),
        "long_csv": Path("output/c3l_transient/c3l_long_settling_timeseries.csv"),
        "caps": [
            ("V(Cfly left)", "v(cfly_l_p)", "v(l_bot)"),
            ("V(Cfly right)", "v(cfly_r_p)", "v(r_bot)"),
        ],
    },
    "xfly8s": {
        "label": "Xfly8S",
        "raw": Path("output/xfly8s_transient/xfly8s_transient.raw"),
        "long_csv": Path("output/xfly8s_transient/xfly8s_long_settling_timeseries.csv"),
        "caps": [
            ("V(Cfly1)", "v(cfly1_p)", "v(l_bot)"),
            ("V(Cfly2)", "v(cfly2_p)", "v(r_bot)"),
        ],
    },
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
                    raise ValueError(f"{path}: missing No. Variables before Variables")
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


def load_case(case: dict) -> dict[str, object]:
    if "long_csv" in case and case["long_csv"].exists():
        raw = np.loadtxt(case["long_csv"], usecols=(0, 3, 5, 7, 9, 11, 13, 15))
        t = raw[:, 0]
        cap_labels = [cap[0] for cap in case["caps"]]
        return {
            "time": t,
            "il1": raw[:, 6],
            "il2": raw[:, 7],
            "caps": [
                (cap_labels[0], raw[:, 2] - raw[:, 3]),
                (cap_labels[1], raw[:, 4] - raw[:, 5]),
            ],
            "source_note": "20 us settled run",
        }

    cap_vars = [node for _, pos, neg in case["caps"] for node in (pos, neg)]
    selected = ["time", "i(l1)", "i(vl2sense)", *cap_vars]
    d = read_selected_ascii_raw(case["raw"], selected)
    caps = [(label, d[pos] - d[neg]) for label, pos, neg in case["caps"]]
    return {
        "time": d["time"],
        "il1": d["i(l1)"],
        "il2": d["i(vl2sense)"],
        "caps": caps,
        "source_note": "2 us run",
    }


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
    data = {key: load_case(case) for key, case in CASES.items()}

    fig, axes = plt.subplots(3, 3, figsize=(15, 8.8))
    for col, (key, case) in enumerate(CASES.items()):
        wf = data[key]
        t = wf["time"]
        mask = t >= (t[-1] - LAST_WINDOW)
        x_ns = (t[mask] - t[mask][0]) * 1e9

        ax_i = axes[0, col]
        il1 = wf["il1"][mask]
        il2 = wf["il2"][mask]
        ax_i.plot(x_ns, il1, label="i(L1)", linewidth=1.05)
        ax_i.plot(x_ns, il2, label="i(L2)", linewidth=1.05)
        ax_i.plot(x_ns, il1 + il2, label="i(L1)+i(L2)", linewidth=0.95, alpha=0.72)
        ax_i.set_title(f"{case['label']} Phase Currents ({wf['source_note']})")
        ax_i.set_ylabel("Current (A)" if col == 0 else "")
        ax_i.grid(True, alpha=0.25)
        ax_i.legend(loc="best", fontsize=8)

        ax_v = axes[1, col]
        for label, cap in wf["caps"]:
            ax_v.plot(x_ns, cap[mask], label=label, linewidth=1.05)
        ax_v.axhline(VHIGH, color="black", linewidth=0.8, alpha=0.35)
        ax_v.set_title(f"{case['label']} Flying-Cap Voltages ({wf['source_note']})")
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

    fig.suptitle("Scaled 3.6 V to 0.65 V Converter Comparison", y=0.992)
    fig.tight_layout()
    outfile = OUTDIR / "current_voltage_3x3_with_cfly_startup_zoomed_100ns_10us.png"
    fig.savefig(outfile, dpi=180)
    plt.close(fig)
    print(outfile)


if __name__ == "__main__":
    main()
