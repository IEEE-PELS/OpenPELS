#!/usr/bin/env python3
"""Compare Xfly6S and C3L startup with zero flying-cap/output/inductor ICs."""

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


OUTDIR = Path("output/c3l_xfly6s_zero_start_compare")
RLOAD = 0.18
FINAL_FROM = 4.8e-3
FINAL_TO = 5.0e-3


CASES = {
    "xfly6s": {
        "label": "Xfly6S",
        "fsw_hz": 500e3,
        "raw": OUTDIR / "xfly6s_zero_start.raw",
        "vcaps": [
            ("V(Cfly1)", ("v(cfly1_p)", "v(l_sw)")),
            ("V(Cfly2)", ("v(cfly2_p)", "v(r_sw)")),
        ],
    },
    "c3l": {
        "label": "C3L",
        "fsw_hz": 250e3,
        "raw": OUTDIR / "c3l_zero_start.raw",
        "vcaps": [
            ("V(Cfly_left)", ("v(cfly_l_p)", "v(l_bot)")),
            ("V(Cfly_right)", ("v(cfly_r_p)", "v(r_bot)")),
        ],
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
                    raise ValueError("Variables block appeared before No. Variables")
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


def first_crossing_time(t: np.ndarray, y: np.ndarray, threshold: float) -> float | None:
    idx = np.flatnonzero(y >= threshold)
    if len(idx) == 0:
        return None
    return float(t[idx[0]])


def settle_time(t: np.ndarray, y: np.ndarray, target: float, tolerance: float) -> float | None:
    inside = np.abs(y - target) <= tolerance
    suffix_ok = np.flip(np.cumprod(np.flip(inside).astype(np.int8))).astype(bool)
    idx = np.flatnonzero(suffix_ok)
    if len(idx) == 0:
        return None
    return float(t[idx[0]])


def load_case(key: str) -> dict[str, object]:
    meta = CASES[key]
    names, data = read_ascii_raw(meta["raw"])
    d = {name: data[:, idx] for idx, name in enumerate(names)}
    t = d["time"]
    vout = d["v(vout)"]
    il1 = d["i(l1)"]
    il2 = d["i(vl2sense)"]
    iout = il1 + il2
    vcaps = [(label, d[pos] - d[neg]) for label, (pos, neg) in meta["vcaps"]]

    final = (t >= FINAL_FROM) & (t <= FINAL_TO)
    vout_final = tavg(t, vout, final)
    cap_final = [tavg(t, cap, final) for _, cap in vcaps]
    il1_final = tavg(t, il1, final)
    il2_final = tavg(t, il2, final)

    summary = {
        "fsw_hz": meta["fsw_hz"],
        "final_window": "4.8 ms to 5.0 ms",
        "vout_final_avg": vout_final,
        "vout_final_min": float(np.min(vout[final])),
        "vout_final_max": float(np.max(vout[final])),
        "vout_final_pp": pp(vout[final]),
        "vout_peak": float(np.max(vout)),
        "vout_peak_time_s": float(t[int(np.argmax(vout))]),
        "vout_overshoot_pct_vs_final_avg": float((np.max(vout) / vout_final - 1.0) * 100.0),
        "vout_90pct_time_s": first_crossing_time(t, vout, 0.9 * vout_final),
        "vout_2pct_settle_time_s": settle_time(t, vout, vout_final, 0.02 * vout_final),
        "load_current_final_avg": vout_final / RLOAD,
        "inductor_sum_final_avg": tavg(t, iout, final),
        "inductor_sum_final_pp": pp(iout[final]),
        "inductor_sum_peak": float(np.max(iout)),
        "il1_final_avg": il1_final,
        "il2_final_avg": il2_final,
        "il_phase_imbalance_final_avg": abs(il1_final - il2_final),
        "il1_final_pp": pp(il1[final]),
        "il2_final_pp": pp(il2[final]),
        "il1_peak": float(np.max(il1)),
        "il2_peak": float(np.max(il2)),
        "il1_min": float(np.min(il1)),
        "il2_min": float(np.min(il2)),
        "flying_cap_final_avg": cap_final,
        "flying_cap_final_pp": [pp(cap[final]) for _, cap in vcaps],
        "flying_cap_final_min": [float(np.min(cap[final])) for _, cap in vcaps],
        "flying_cap_final_max": [float(np.max(cap[final])) for _, cap in vcaps],
        "flying_cap_peak": [float(np.max(cap)) for _, cap in vcaps],
        "flying_cap_min": [float(np.min(cap)) for _, cap in vcaps],
        "flying_cap_90pct_time_s": [
            first_crossing_time(t, cap, 0.9 * cap_avg) for (_, cap), cap_avg in zip(vcaps, cap_final)
        ],
        "points": int(len(t)),
    }
    return {
        "key": key,
        "label": meta["label"],
        "t": t,
        "d": d,
        "vout": vout,
        "il1": il1,
        "il2": il2,
        "iout": iout,
        "vcaps": vcaps,
        "summary": summary,
    }


def sample(t: np.ndarray, target_points: int = 14000) -> slice:
    return slice(None, None, max(1, len(t) // target_points))


def plot_vout(cases: list[dict[str, object]]) -> None:
    fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=False)
    for case in cases:
        t = case["t"]
        vout = case["vout"]
        s = sample(t)
        axes[0].plot(t[s] * 1e3, vout[s], label=case["label"], linewidth=1.1)
        early = t <= 250e-6
        axes[1].plot(t[early] * 1e6, vout[early], label=case["label"], linewidth=1.15)
    axes[0].axvspan(FINAL_FROM * 1e3, FINAL_TO * 1e3, color="gray", alpha=0.12)
    axes[0].set_title("Zero-Start Output Voltage, Full 5 ms")
    axes[0].set_xlabel("Time (ms)")
    axes[0].set_ylabel("Vout (V)")
    axes[1].set_title("Zero-Start Output Voltage, First 250 us")
    axes[1].set_xlabel("Time (us)")
    axes[1].set_ylabel("Vout (V)")
    for ax in axes:
        ax.grid(True, alpha=0.25)
        ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(OUTDIR / "zero_start_vout_compare.png", dpi=180)
    plt.close(fig)


def plot_inductors(cases: list[dict[str, object]]) -> None:
    fig, axes = plt.subplots(len(cases), 1, figsize=(12, 7), sharex=True)
    for ax, case in zip(axes, cases):
        t = case["t"]
        early = t <= 250e-6
        ax.plot(t[early] * 1e6, case["il1"][early], label="i(L1)", linewidth=1.0)
        ax.plot(t[early] * 1e6, case["il2"][early], label="i(L2)", linewidth=1.0)
        ax.plot(t[early] * 1e6, case["iout"][early], label="i(L1)+i(L2)", linewidth=0.9, alpha=0.75)
        ax.set_title(f"{case['label']} Zero-Start Inductor Currents, First 250 us")
        ax.set_ylabel("Current (A)")
        ax.grid(True, alpha=0.25)
        ax.legend(loc="best")
    axes[-1].set_xlabel("Time (us)")
    fig.tight_layout()
    fig.savefig(OUTDIR / "zero_start_inductor_current_first_250us.png", dpi=180)
    plt.close(fig)


def plot_flying_caps(cases: list[dict[str, object]]) -> None:
    fig, axes = plt.subplots(len(cases), 1, figsize=(12, 7), sharex=True)
    for ax, case in zip(axes, cases):
        t = case["t"]
        s = sample(t)
        for label, cap in case["vcaps"]:
            ax.plot(t[s] * 1e3, cap[s], label=label, linewidth=1.0)
        ax.axhline(6.0, color="black", alpha=0.35, linewidth=0.8)
        ax.set_title(f"{case['label']} Zero-Start Flying Capacitor Voltages")
        ax.set_ylabel("Voltage (V)")
        ax.grid(True, alpha=0.25)
        ax.legend(loc="best")
    axes[-1].set_xlabel("Time (ms)")
    fig.tight_layout()
    fig.savefig(OUTDIR / "zero_start_flying_cap_compare.png", dpi=180)
    plt.close(fig)


def plot_final_zoom(cases: list[dict[str, object]]) -> None:
    fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
    for case in cases:
        t = case["t"]
        last = t >= (t[-1] - 20e-6)
        x = (t[last] - t[last][0]) * 1e6
        axes[0].plot(x, case["vout"][last], label=case["label"], linewidth=1.15)
        axes[1].plot(x, case["iout"][last], label=f"{case['label']} i(L1)+i(L2)", linewidth=1.0)
    axes[0].set_title("Zero-Start Final Output Voltage Zoom, Last 20 us")
    axes[0].set_ylabel("Vout (V)")
    axes[1].set_title("Zero-Start Final Sum Inductor Current Zoom, Last 20 us")
    axes[1].set_xlabel("Time from window start (us)")
    axes[1].set_ylabel("Current (A)")
    for ax in axes:
        ax.grid(True, alpha=0.25)
        ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(OUTDIR / "zero_start_final_zoom_compare.png", dpi=180)
    plt.close(fig)


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    cases = [load_case("xfly6s"), load_case("c3l")]
    comparison = {
        "initial_conditions": {
            "xfly6s": {
                "Cfly1": "0 V across cfly1_p-l_sw",
                "Cfly2": "0 V across cfly2_p-r_sw",
                "L1": "0 A",
                "L2": "0 A",
                "Cout": "0 V",
            },
            "c3l": {
                "Cfly_left": "0 V across cfly_l_p-l_bot",
                "Cfly_right": "0 V across cfly_r_p-r_bot",
                "L1": "0 A",
                "L2": "0 A",
                "Cout": "0 V",
            },
        },
        "operating_point": {
            "vin_v": 12.0,
            "duty": 0.30,
            "rload_ohm": RLOAD,
            "xfly6s_fsw_hz": 500e3,
            "c3l_fsw_hz": 250e3,
            "c3l_phase_order": "A, B, C, D at 90 degrees",
        },
        "cases": {case["key"]: case["summary"] for case in cases},
    }
    x = comparison["cases"]["xfly6s"]
    c = comparison["cases"]["c3l"]
    comparison["c3l_minus_xfly6s"] = {
        "vout_final_avg_mv": (c["vout_final_avg"] - x["vout_final_avg"]) * 1e3,
        "vout_final_pp_mv": (c["vout_final_pp"] - x["vout_final_pp"]) * 1e3,
        "vout_peak_v": c["vout_peak"] - x["vout_peak"],
        "vout_90pct_time_us": (
            None
            if c["vout_90pct_time_s"] is None or x["vout_90pct_time_s"] is None
            else (c["vout_90pct_time_s"] - x["vout_90pct_time_s"]) * 1e6
        ),
        "inductor_sum_peak_a": c["inductor_sum_peak"] - x["inductor_sum_peak"],
        "inductor_sum_final_pp_a": c["inductor_sum_final_pp"] - x["inductor_sum_final_pp"],
        "final_phase_imbalance_a": c["il_phase_imbalance_final_avg"] - x["il_phase_imbalance_final_avg"],
    }
    (OUTDIR / "zero_start_comparison.json").write_text(json.dumps(comparison, indent=2) + "\n")

    plot_vout(cases)
    plot_inductors(cases)
    plot_flying_caps(cases)
    plot_final_zoom(cases)
    print(json.dumps(comparison, indent=2))


if __name__ == "__main__":
    main()
