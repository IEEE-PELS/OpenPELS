#!/usr/bin/env python3
"""Compare Xfly6S, C3L, and Xfly8S with coupled-inductor DCR mismatch."""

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
RLOAD = 0.1625
MEAS_FROM = 1.8e-6
MEAS_TO = 2.0e-6
LAST_WINDOW = 240e-9


CASES = {
    "xfly6s": {
        "label": "Xfly6S",
        "raw": OUTDIR / "xfly6s_dcr_imbalance.raw",
        "fsw_hz": 100e6,
        "vcaps": [
            ("V(Cfly1)", ("v(cfly1_p)", "v(l_sw)")),
            ("V(Cfly2)", ("v(cfly2_p)", "v(r_sw)")),
        ],
    },
    "c3l": {
        "label": "C3L",
        "raw": OUTDIR / "c3l_dcr_imbalance.raw",
        "fsw_hz": 50e6,
        "vcaps": [
            ("V(Cfly_left)", ("v(cfly_l_p)", "v(l_bot)")),
            ("V(Cfly_right)", ("v(cfly_r_p)", "v(r_bot)")),
        ],
    },
    "xfly8s": {
        "label": "Xfly8S",
        "raw": OUTDIR / "xfly8s_dcr_imbalance.raw",
        "fsw_hz": 50e6,
        "vcaps": [
            ("V(Cfly1)", ("v(cfly1_p)", "v(l_bot)")),
            ("V(Cfly2)", ("v(cfly2_p)", "v(r_bot)")),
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


def load_case(key: str) -> dict[str, object]:
    meta = CASES[key]
    names, data = read_ascii_raw(meta["raw"])
    d = {name: data[:, idx] for idx, name in enumerate(names)}
    t = d["time"]
    il1 = d["i(l1)"]
    il2 = d["i(vl2sense)"]
    iout = il1 + il2
    vout = d["v(vout)"]
    vcaps = [(label, d[pos] - d[neg]) for label, (pos, neg) in meta["vcaps"]]
    mask = (t >= MEAS_FROM) & (t <= MEAS_TO)

    il1_avg = tavg(t, il1, mask)
    il2_avg = tavg(t, il2, mask)
    isum_avg = tavg(t, iout, mask)
    summary = {
        "fsw_hz": meta["fsw_hz"],
        "vout_avg": tavg(t, vout, mask),
        "vout_pp": pp(vout[mask]),
        "load_current_avg_from_vout": tavg(t, vout, mask) / RLOAD,
        "inductor_sum_avg": isum_avg,
        "inductor_sum_pp": pp(iout[mask]),
        "il1_avg": il1_avg,
        "il2_avg": il2_avg,
        "il1_share_pct": 100.0 * il1_avg / isum_avg,
        "il2_share_pct": 100.0 * il2_avg / isum_avg,
        "phase_current_delta_a": il1_avg - il2_avg,
        "phase_current_delta_pct_of_sum": 100.0 * abs(il1_avg - il2_avg) / isum_avg,
        "il1_pp": pp(il1[mask]),
        "il2_pp": pp(il2[mask]),
        "flying_cap_avg": [tavg(t, cap, mask) for _, cap in vcaps],
        "flying_cap_pp": [pp(cap[mask]) for _, cap in vcaps],
        "flying_cap_min": [float(np.min(cap[mask])) for _, cap in vcaps],
        "flying_cap_max": [float(np.max(cap[mask])) for _, cap in vcaps],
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


def last_mask(t: np.ndarray) -> np.ndarray:
    return t >= (t[-1] - LAST_WINDOW)


def plot_currents(cases: list[dict[str, object]]) -> None:
    fig, axes = plt.subplots(len(cases), 1, figsize=(12, 7), sharex=True)
    for ax, case in zip(axes, cases):
        t = case["t"]
        mask = last_mask(t)
        x = (t[mask] - t[mask][0]) * 1e6
        ax.plot(x, case["il1"][mask], label="i(L1), 20 mOhm", linewidth=1.15)
        ax.plot(x, case["il2"][mask], label="i(L2), 25 mOhm", linewidth=1.15)
        ax.plot(x, case["iout"][mask], label="i(L1)+i(L2)", linewidth=1.0, alpha=0.75)
        ax.set_title(f"{case['label']} DCR-Imbalanced Inductor Currents, Last 240 ns")
        ax.set_ylabel("Current (A)")
        ax.grid(True, alpha=0.25)
        ax.legend(loc="best")
    axes[-1].set_xlabel("Time from window start (us)")
    fig.tight_layout()
    fig.savefig(OUTDIR / "dcr_imbalance_inductor_current_last_240ns.png", dpi=180)
    plt.close(fig)


def plot_share(cases: list[dict[str, object]]) -> None:
    labels = [case["label"] for case in cases]
    il1 = [case["summary"]["il1_share_pct"] for case in cases]
    il2 = [case["summary"]["il2_share_pct"] for case in cases]
    x = np.arange(len(labels))
    width = 0.34
    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.bar(x - width / 2, il1, width, label="L1 / 20 mOhm")
    ax.bar(x + width / 2, il2, width, label="L2 / 25 mOhm")
    ax.axhline(50, color="black", linewidth=0.9, alpha=0.35)
    ax.set_xticks(x, labels)
    ax.set_ylabel("Average Current Share (%)")
    ax.set_title("Average Phase Current Share with 20 mOhm / 25 mOhm DCR")
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(OUTDIR / "dcr_imbalance_current_share.png", dpi=180)
    plt.close(fig)


def plot_vout(cases: list[dict[str, object]]) -> None:
    fig, ax = plt.subplots(figsize=(12, 4.8))
    for case in cases:
        t = case["t"]
        mask = last_mask(t)
        x = (t[mask] - t[mask][0]) * 1e6
        ax.plot(x, case["vout"][mask], label=case["label"], linewidth=1.15)
    ax.set_title("DCR-Imbalanced Output Voltage, Last 240 ns")
    ax.set_xlabel("Time from window start (us)")
    ax.set_ylabel("Vout (V)")
    ax.grid(True, alpha=0.25)
    ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(OUTDIR / "dcr_imbalance_vout_last_240ns.png", dpi=180)
    plt.close(fig)


def plot_flying_caps(cases: list[dict[str, object]]) -> None:
    fig, axes = plt.subplots(len(cases), 1, figsize=(12, 7), sharex=True)
    for ax, case in zip(axes, cases):
        t = case["t"]
        mask = last_mask(t)
        x = (t[mask] - t[mask][0]) * 1e6
        for label, cap in case["vcaps"]:
            ax.plot(x, cap[mask], label=label, linewidth=1.15)
        ax.axhline(6.0, color="black", linewidth=0.8, alpha=0.35)
        ax.set_title(f"{case['label']} DCR-Imbalanced Flying Capacitor Voltages, Last 240 ns")
        ax.set_ylabel("Voltage (V)")
        ax.grid(True, alpha=0.25)
        ax.legend(loc="best")
    axes[-1].set_xlabel("Time from window start (us)")
    fig.tight_layout()
    fig.savefig(OUTDIR / "dcr_imbalance_flying_cap_last_240ns.png", dpi=180)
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
            "vin_v": 3.6,
            "vout_target_v": 0.65,
            "iout_target_a": 4.0,
            "duty": 0.40,
            "rload_ohm": RLOAD,
            "lout_h": 3e-9,
            "coupling_k": 0.70,
            "rl1_ohm": 0.020,
            "rl2_ohm": 0.025,
            "xfly6s_fsw_hz": 100e6,
            "c3l_fsw_hz": 50e6,
            "xfly8s_fsw_hz": 50e6,
        },
        "measure_window": "1.8 us to 2.0 us",
        "cases": summaries,
        "c3l_minus_xfly6s": {
            "vout_avg_mv": (c["vout_avg"] - x["vout_avg"]) * 1e3,
            "phase_current_delta_a": c["phase_current_delta_a"] - x["phase_current_delta_a"],
            "phase_current_delta_pct_of_sum": (
                c["phase_current_delta_pct_of_sum"] - x["phase_current_delta_pct_of_sum"]
            ),
            "inductor_sum_pp_a": c["inductor_sum_pp"] - x["inductor_sum_pp"],
            "flying_cap_avg_delta_v": [
                cval - xval for cval, xval in zip(c["flying_cap_avg"], x["flying_cap_avg"])
            ],
            "flying_cap_pp_delta_v": [
                cval - xval for cval, xval in zip(c["flying_cap_pp"], x["flying_cap_pp"])
            ],
        },
        "xfly8s_minus_xfly6s": {
            "vout_avg_mv": (x8["vout_avg"] - x["vout_avg"]) * 1e3,
            "phase_current_delta_a": x8["phase_current_delta_a"] - x["phase_current_delta_a"],
            "phase_current_delta_pct_of_sum": (
                x8["phase_current_delta_pct_of_sum"] - x["phase_current_delta_pct_of_sum"]
            ),
            "inductor_sum_pp_a": x8["inductor_sum_pp"] - x["inductor_sum_pp"],
            "flying_cap_avg_delta_v": [
                x8val - xval for x8val, xval in zip(x8["flying_cap_avg"], x["flying_cap_avg"])
            ],
            "flying_cap_pp_delta_v": [
                x8val - xval for x8val, xval in zip(x8["flying_cap_pp"], x["flying_cap_pp"])
            ],
        },
        "xfly8s_minus_c3l": {
            "vout_avg_mv": (x8["vout_avg"] - c["vout_avg"]) * 1e3,
            "phase_current_delta_a": x8["phase_current_delta_a"] - c["phase_current_delta_a"],
            "phase_current_delta_pct_of_sum": (
                x8["phase_current_delta_pct_of_sum"] - c["phase_current_delta_pct_of_sum"]
            ),
            "inductor_sum_pp_a": x8["inductor_sum_pp"] - c["inductor_sum_pp"],
            "flying_cap_avg_delta_v": [
                x8val - cval for x8val, cval in zip(x8["flying_cap_avg"], c["flying_cap_avg"])
            ],
            "flying_cap_pp_delta_v": [
                x8val - cval for x8val, cval in zip(x8["flying_cap_pp"], c["flying_cap_pp"])
            ],
        },
    }
    (OUTDIR / "dcr_imbalance_comparison.json").write_text(json.dumps(comparison, indent=2) + "\n")
    plot_currents(cases)
    plot_share(cases)
    plot_vout(cases)
    plot_flying_caps(cases)
    print(json.dumps(comparison, indent=2))


if __name__ == "__main__":
    main()
