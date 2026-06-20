#!/usr/bin/env python3
"""Compare standalone Xfly6S and C3L NMOS transient simulations."""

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


OUTDIR = Path("output/c3l_xfly6s_same_op_compare")
RLOAD = 0.1625
MEAS_FROM = 1.8e-6
MEAS_TO = 2.0e-6
LAST_WINDOW = 240e-9
VIN = 3.6
VOUT_TARGET = 0.65
IOUT_TARGET = 4.0
DUTY = 0.40


CASES = {
    "xfly6s": {
        "label": "Xfly6S",
        "fsw_hz": 100e6,
        "raw": Path("output/xfly6s_transient/xfly6s_transient.raw"),
        "vcfly": [
            ("V(Cfly1)", ("v(cfly1_p)", "v(l_sw)")),
            ("V(Cfly2)", ("v(cfly2_p)", "v(r_sw)")),
        ],
        "gates": ["v(g_a)", "v(g_b)"],
    },
    "c3l": {
        "label": "C3L",
        "fsw_hz": 50e6,
        "raw": Path("output/c3l_transient/c3l_transient.raw"),
        "vcfly": [
            ("V(Cfly_left)", ("v(cfly_l_p)", "v(l_bot)")),
            ("V(Cfly_right)", ("v(cfly_r_p)", "v(r_bot)")),
        ],
        "gates": ["v(g_a)", "v(g_b)", "v(g_c)", "v(g_d)"],
    },
    "xfly8s": {
        "label": "Xfly8S",
        "fsw_hz": 50e6,
        "raw": Path("output/xfly8s_transient/xfly8s_transient.raw"),
        "vcfly": [
            ("V(Cfly1)", ("v(cfly1_p)", "v(l_bot)")),
            ("V(Cfly2)", ("v(cfly2_p)", "v(r_bot)")),
        ],
        "gates": ["v(g_a)", "v(g_b)", "v(g_c)", "v(g_d)"],
    },
}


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
            raise ValueError(f"{path} is missing raw-file dimensions")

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
        raise ValueError(f"Expected {npoints} points in {path}, parsed {point}")
    return names, data


def tavg(t: np.ndarray, y: np.ndarray, mask: np.ndarray) -> float:
    ts = t[mask]
    return float(np.trapezoid(y[mask], ts) / (ts[-1] - ts[0]))


def pp(y: np.ndarray) -> float:
    return float(np.max(y) - np.min(y))


def load_case(key: str) -> dict[str, object]:
    meta = CASES[key]
    names, data = read_ascii_raw(meta["raw"])
    d = {name: data[:, idx] for idx, name in enumerate(names)}
    t = d["time"]
    il1 = d["i(l1)"]
    il2 = d["i(vl2sense)"]
    iout = il1 + il2
    vout = d["v(vout)"]
    vcaps = [(label, d[pos] - d[neg]) for label, (pos, neg) in meta["vcfly"]]

    mask = (t >= MEAS_FROM) & (t <= MEAS_TO)
    summary = {
        "fsw_hz": meta["fsw_hz"],
        "vout_avg": tavg(t, vout, mask),
        "vout_pp": pp(vout[mask]),
        "iout_load_avg": tavg(t, vout, mask) / RLOAD,
        "iout_inductor_sum_avg": tavg(t, iout, mask),
        "iout_inductor_sum_pp": pp(iout[mask]),
        "il1_avg": tavg(t, il1, mask),
        "il2_avg": tavg(t, il2, mask),
        "il1_pp": pp(il1[mask]),
        "il2_pp": pp(il2[mask]),
        "phase_current_imbalance_avg": abs(tavg(t, il1, mask) - tavg(t, il2, mask)),
        "flying_cap_avg": [tavg(t, cap, mask) for _, cap in vcaps],
        "flying_cap_pp": [pp(cap[mask]) for _, cap in vcaps],
        "points": int(len(t)),
    }
    return {
        "key": key,
        "label": meta["label"],
        "raw": str(meta["raw"]),
        "t": t,
        "d": d,
        "il1": il1,
        "il2": il2,
        "iout": iout,
        "vout": vout,
        "vcaps": vcaps,
        "gates": meta["gates"],
        "summary": summary,
    }


def downsample(t: np.ndarray, target: int = 14000) -> slice:
    return slice(None, None, max(1, len(t) // target))


def last_mask(t: np.ndarray) -> np.ndarray:
    return t >= (t[-1] - LAST_WINDOW)


def plot_vout(cases: list[dict[str, object]]) -> None:
    fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=False)
    for case in cases:
        t = case["t"]
        vout = case["vout"]
        s = downsample(t)
        axes[0].plot(t[s] * 1e6, vout[s], label=case["label"], linewidth=1.1)
        mask = last_mask(t)
        axes[1].plot((t[mask] - t[mask][0]) * 1e6, vout[mask], label=case["label"], linewidth=1.25)
    axes[0].axvspan(MEAS_FROM * 1e6, MEAS_TO * 1e6, color="gray", alpha=0.12)
    axes[0].set_title("Output Voltage Transient")
    axes[0].set_xlabel("Time (us)")
    axes[0].set_ylabel("Vout (V)")
    axes[1].set_title("Output Voltage, Last 240 ns")
    axes[1].set_xlabel("Time from window start (us)")
    axes[1].set_ylabel("Vout (V)")
    for ax in axes:
        ax.grid(True, alpha=0.25)
        ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(OUTDIR / "vout_compare.png", dpi=180)
    plt.close(fig)


def plot_inductor_currents(cases: list[dict[str, object]]) -> None:
    fig, axes = plt.subplots(len(cases), 1, figsize=(12, 7), sharex=True)
    for ax, case in zip(axes, cases):
        t = case["t"]
        mask = last_mask(t)
        x = (t[mask] - t[mask][0]) * 1e6
        ax.plot(x, case["il1"][mask], label="i(L1)", linewidth=1.2)
        ax.plot(x, case["il2"][mask], label="i(L2)", linewidth=1.2)
        ax.plot(x, case["iout"][mask], label="i(L1)+i(L2)", linewidth=1.0, alpha=0.75)
        ax.set_title(f"{case['label']} Inductor Currents, Last 240 ns")
        ax.set_ylabel("Current (A)")
        ax.grid(True, alpha=0.25)
        ax.legend(loc="best")
    axes[-1].set_xlabel("Time from window start (us)")
    fig.tight_layout()
    fig.savefig(OUTDIR / "inductor_current_compare_last_240ns.png", dpi=180)
    plt.close(fig)


def plot_flying_caps(cases: list[dict[str, object]]) -> None:
    fig, axes = plt.subplots(len(cases), 1, figsize=(12, 7), sharex=True)
    for ax, case in zip(axes, cases):
        t = case["t"]
        mask = last_mask(t)
        x = (t[mask] - t[mask][0]) * 1e6
        for label, cap in case["vcaps"]:
            ax.plot(x, cap[mask], label=label, linewidth=1.2)
        ax.axhline(VIN / 2, color="black", alpha=0.35, linewidth=0.8)
        ax.set_title(f"{case['label']} Flying Capacitor Voltages, Last 240 ns")
        ax.set_ylabel("Voltage (V)")
        ax.grid(True, alpha=0.25)
        ax.legend(loc="best")
    axes[-1].set_xlabel("Time from window start (us)")
    fig.tight_layout()
    fig.savefig(OUTDIR / "flying_cap_compare_last_240ns.png", dpi=180)
    plt.close(fig)


def plot_switch_nodes(cases: list[dict[str, object]]) -> None:
    fig, axes = plt.subplots(len(cases), 1, figsize=(12, 7), sharex=True)
    for ax, case in zip(axes, cases):
        t = case["t"]
        d = case["d"]
        mask = last_mask(t)
        x = (t[mask] - t[mask][0]) * 1e6
        ax.plot(x, d["v(l_sw)"][mask], label="left switch node", linewidth=1.2)
        ax.plot(x, d["v(r_sw)"][mask], label="right switch node", linewidth=1.2)
        ax.set_title(f"{case['label']} Switch Nodes, Last 240 ns")
        ax.set_ylabel("Voltage (V)")
        ax.grid(True, alpha=0.25)
        ax.legend(loc="best")
    axes[-1].set_xlabel("Time from window start (us)")
    fig.tight_layout()
    fig.savefig(OUTDIR / "switch_node_compare_last_240ns.png", dpi=180)
    plt.close(fig)


def plot_gates(cases: list[dict[str, object]]) -> None:
    fig, axes = plt.subplots(len(cases), 1, figsize=(12, 7), sharex=True)
    for ax, case in zip(axes, cases):
        t = case["t"]
        d = case["d"]
        mask = last_mask(t)
        x = (t[mask] - t[mask][0]) * 1e6
        gates = case["gates"]
        for idx, gate in enumerate(gates):
            ax.step(x, d[gate][mask] / 5.0 + 1.3 * idx, where="post", linewidth=1.1)
        ax.set_yticks([0.5 + 1.3 * idx for idx in range(len(gates))], gates)
        ax.set_title(f"{case['label']} Unbarred Gate Timing, Last 240 ns")
        ax.grid(True, axis="x", alpha=0.25)
    axes[-1].set_xlabel("Time from window start (us)")
    fig.tight_layout()
    fig.savefig(OUTDIR / "gate_timing_compare_last_240ns.png", dpi=180)
    plt.close(fig)


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    cases = [load_case("xfly6s"), load_case("c3l"), load_case("xfly8s")]
    summaries = {case["key"]: case["summary"] for case in cases}
    x = summaries["xfly6s"]
    c = summaries["c3l"]
    x8 = summaries["xfly8s"]
    comparison = {
        "operating_point": {
            "vin_v": VIN,
            "vout_target_v": VOUT_TARGET,
            "iout_target_a": IOUT_TARGET,
            "duty": DUTY,
            "rload_ohm": RLOAD,
            "load_target_note": "Rload is Vout_target / Iout_target. Duty is tuned to 0.40 for the high-frequency open-loop NMOS decks.",
            "lout_h": 3e-9,
            "coupling_k": 0.70,
            "inductor_dcr_ohm": 0.020,
            "cfly_f": 100e-9,
            "cout_f": 100e-9,
            "intentional_frequency_difference": "Xfly6S=100 MHz; C3L and Xfly8S=50 MHz per prior half-rate rule.",
        },
        "measure_window": "1.8 us to 2.0 us",
        "cases": summaries,
        "c3l_minus_xfly6s": {
            "vout_avg_mv": (c["vout_avg"] - x["vout_avg"]) * 1e3,
            "vout_pp_mv": (c["vout_pp"] - x["vout_pp"]) * 1e3,
            "iout_load_avg_a": c["iout_load_avg"] - x["iout_load_avg"],
            "iout_inductor_sum_pp_a": c["iout_inductor_sum_pp"] - x["iout_inductor_sum_pp"],
            "il1_pp_a": c["il1_pp"] - x["il1_pp"],
            "il2_pp_a": c["il2_pp"] - x["il2_pp"],
            "phase_current_imbalance_avg_a": c["phase_current_imbalance_avg"] - x["phase_current_imbalance_avg"],
        },
        "xfly8s_minus_xfly6s": {
            "vout_avg_mv": (x8["vout_avg"] - x["vout_avg"]) * 1e3,
            "vout_pp_mv": (x8["vout_pp"] - x["vout_pp"]) * 1e3,
            "iout_load_avg_a": x8["iout_load_avg"] - x["iout_load_avg"],
            "iout_inductor_sum_pp_a": x8["iout_inductor_sum_pp"] - x["iout_inductor_sum_pp"],
            "il1_pp_a": x8["il1_pp"] - x["il1_pp"],
            "il2_pp_a": x8["il2_pp"] - x["il2_pp"],
            "phase_current_imbalance_avg_a": (
                x8["phase_current_imbalance_avg"] - x["phase_current_imbalance_avg"]
            ),
        },
        "xfly8s_minus_c3l": {
            "vout_avg_mv": (x8["vout_avg"] - c["vout_avg"]) * 1e3,
            "vout_pp_mv": (x8["vout_pp"] - c["vout_pp"]) * 1e3,
            "iout_load_avg_a": x8["iout_load_avg"] - c["iout_load_avg"],
            "iout_inductor_sum_pp_a": x8["iout_inductor_sum_pp"] - c["iout_inductor_sum_pp"],
            "il1_pp_a": x8["il1_pp"] - c["il1_pp"],
            "il2_pp_a": x8["il2_pp"] - c["il2_pp"],
            "phase_current_imbalance_avg_a": (
                x8["phase_current_imbalance_avg"] - c["phase_current_imbalance_avg"]
            ),
        },
    }
    (OUTDIR / "same_operating_point_comparison.json").write_text(json.dumps(comparison, indent=2) + "\n")

    plot_vout(cases)
    plot_inductor_currents(cases)
    plot_flying_caps(cases)
    plot_switch_nodes(cases)
    plot_gates(cases)
    print(json.dumps(comparison, indent=2))


if __name__ == "__main__":
    main()
