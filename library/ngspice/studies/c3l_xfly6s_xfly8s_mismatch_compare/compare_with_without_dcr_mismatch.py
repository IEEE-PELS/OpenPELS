#!/usr/bin/env python3
"""Compare C3L, Xfly6S, and Xfly8S with and without DCR mismatch."""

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


SAME_OP_JSON = Path("output/c3l_xfly6s_same_op_compare/same_operating_point_comparison.json")
DCR_JSON = Path("output/c3l_xfly6s_dcr_imbalance_compare/dcr_imbalance_comparison.json")
OUTDIR = Path("output/c3l_xfly6s_xfly8s_mismatch_compare")

TOPOLOGIES = ["xfly6s", "c3l", "xfly8s"]
LABELS = {"xfly6s": "Xfly6S", "c3l": "C3L", "xfly8s": "Xfly8S"}
COLORS = {"nominal": "#2878b5", "mismatch": "#d07d2c"}


def load_json(path: Path) -> dict:
    with path.open() as f:
        return json.load(f)


def avg(values: list[float]) -> float:
    return float(sum(values) / len(values))


def normalize_case(case: dict, condition: str) -> dict[str, float | str]:
    il1 = float(case["il1_avg"])
    il2 = float(case["il2_avg"])
    isum = (
        float(case["iout_inductor_sum_avg"])
        if "iout_inductor_sum_avg" in case
        else float(case["inductor_sum_avg"])
    )
    load_current = (
        float(case["iout_load_avg"])
        if "iout_load_avg" in case
        else float(case["load_current_avg_from_vout"])
    )
    sum_pp = (
        float(case["iout_inductor_sum_pp"])
        if "iout_inductor_sum_pp" in case
        else float(case["inductor_sum_pp"])
    )
    cap_avg = [float(v) for v in case["flying_cap_avg"]]
    cap_pp = [float(v) for v in case["flying_cap_pp"]]
    phase_delta = il1 - il2
    return {
        "condition": condition,
        "fsw_hz": float(case["fsw_hz"]),
        "vout_avg_v": float(case["vout_avg"]),
        "vout_pp_mv": float(case["vout_pp"]) * 1e3,
        "load_current_a": load_current,
        "inductor_sum_avg_a": isum,
        "il1_avg_a": il1,
        "il2_avg_a": il2,
        "il1_share_pct": 100.0 * il1 / isum,
        "il2_share_pct": 100.0 * il2 / isum,
        "phase_current_delta_a": phase_delta,
        "phase_current_delta_pct": 100.0 * abs(phase_delta) / isum,
        "inductor_sum_pp_a": sum_pp,
        "il1_pp_a": float(case["il1_pp"]),
        "il2_pp_a": float(case["il2_pp"]),
        "flying_cap1_avg_v": cap_avg[0],
        "flying_cap2_avg_v": cap_avg[1],
        "flying_cap_avg_split_mv": abs(cap_avg[0] - cap_avg[1]) * 1e3,
        "flying_cap_avg_offset_from_6v_mv": avg([v - 6.0 for v in cap_avg]) * 1e3,
        "flying_cap1_pp_mv": cap_pp[0] * 1e3,
        "flying_cap2_pp_mv": cap_pp[1] * 1e3,
        "flying_cap_avg_pp_mv": avg(cap_pp) * 1e3,
    }


def build_summary() -> dict:
    same = load_json(SAME_OP_JSON)
    mismatch = load_json(DCR_JSON)
    conditions = {
        "nominal": {
            "label": "No DCR mismatch",
            "rl1_ohm": 0.020,
            "rl2_ohm": 0.020,
            "measure_window": same["measure_window"],
            "cases": same["cases"],
        },
        "mismatch": {
            "label": "DCR mismatch",
            "rl1_ohm": 0.020,
            "rl2_ohm": 0.025,
            "measure_window": mismatch["measure_window"],
            "cases": mismatch["cases"],
        },
    }

    cases: dict[str, dict[str, dict]] = {}
    deltas: dict[str, dict[str, float]] = {}
    for topo in TOPOLOGIES:
        nominal = normalize_case(conditions["nominal"]["cases"][topo], "nominal")
        skewed = normalize_case(conditions["mismatch"]["cases"][topo], "mismatch")
        cases[topo] = {"nominal": nominal, "mismatch": skewed}
        deltas[topo] = {
            "vout_drop_mv": (skewed["vout_avg_v"] - nominal["vout_avg_v"]) * 1e3,
            "phase_delta_change_a": skewed["phase_current_delta_a"] - nominal["phase_current_delta_a"],
            "phase_delta_pct_change": (
                skewed["phase_current_delta_pct"] - nominal["phase_current_delta_pct"]
            ),
            "sum_ripple_change_a": skewed["inductor_sum_pp_a"] - nominal["inductor_sum_pp_a"],
            "flying_cap_split_change_mv": (
                skewed["flying_cap_avg_split_mv"] - nominal["flying_cap_avg_split_mv"]
            ),
            "flying_cap_avg_pp_change_mv": (
                skewed["flying_cap_avg_pp_mv"] - nominal["flying_cap_avg_pp_mv"]
            ),
        }

    return {
        "sources": {
            "nominal_json": str(SAME_OP_JSON),
            "mismatch_json": str(DCR_JSON),
        },
        "operating_point": {
            "vin_v": 12.0,
            "duty": 0.30,
            "rload_ohm": 0.18,
            "lout_h": 1e-6,
            "coupling_k": 0.70,
            "xfly6s_fsw_hz": 500e3,
            "c3l_fsw_hz": 250e3,
            "xfly8s_fsw_hz": 250e3,
        },
        "conditions": {
            key: {
                "label": value["label"],
                "rl1_ohm": value["rl1_ohm"],
                "rl2_ohm": value["rl2_ohm"],
                "measure_window": value["measure_window"],
            }
            for key, value in conditions.items()
        },
        "cases": cases,
        "mismatch_minus_nominal": deltas,
    }


def pair_values(summary: dict, metric: str) -> tuple[list[float], list[float]]:
    nominal = [summary["cases"][topo]["nominal"][metric] for topo in TOPOLOGIES]
    mismatch = [summary["cases"][topo]["mismatch"][metric] for topo in TOPOLOGIES]
    return nominal, mismatch


def grouped_bars(
    summary: dict,
    metric: str,
    ylabel: str,
    title: str,
    outfile: str,
    *,
    zero_line: bool = False,
) -> None:
    nominal, mismatch = pair_values(summary, metric)
    x = np.arange(len(TOPOLOGIES))
    width = 0.36
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(x - width / 2, nominal, width, label="No mismatch", color=COLORS["nominal"])
    ax.bar(x + width / 2, mismatch, width, label="20 mOhm / 25 mOhm", color=COLORS["mismatch"])
    if zero_line:
        ax.axhline(0, color="black", linewidth=0.9, alpha=0.45)
    ax.set_xticks(x, [LABELS[topo] for topo in TOPOLOGIES])
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(OUTDIR / outfile, dpi=180)
    plt.close(fig)


def plot_summary(summary: dict) -> None:
    grouped_bars(
        summary,
        "vout_avg_v",
        "Vout Average (V)",
        "Output Voltage With and Without Coupled-Inductor DCR Mismatch",
        "vout_avg_with_without_mismatch.png",
    )
    grouped_bars(
        summary,
        "phase_current_delta_a",
        "IL1 - IL2 Average (A)",
        "Average Current Imbalance",
        "phase_current_delta_with_without_mismatch.png",
        zero_line=True,
    )
    grouped_bars(
        summary,
        "phase_current_delta_pct",
        "Absolute Phase Delta (% of Sum Current)",
        "Current-Share Error Magnitude",
        "phase_current_delta_pct_with_without_mismatch.png",
    )
    grouped_bars(
        summary,
        "inductor_sum_pp_a",
        "Peak-to-Peak Current (A)",
        "Summed Inductor-Current Ripple",
        "inductor_sum_ripple_with_without_mismatch.png",
    )
    grouped_bars(
        summary,
        "flying_cap_avg_split_mv",
        "Cap Average Split (mV)",
        "Flying-Cap Average Voltage Split",
        "flying_cap_split_with_without_mismatch.png",
    )
    grouped_bars(
        summary,
        "flying_cap_avg_pp_mv",
        "Average Cap Ripple (mV)",
        "Flying-Cap Ripple",
        "flying_cap_ripple_with_without_mismatch.png",
    )


def fmt(value: float, digits: int = 3) -> str:
    return f"{value:.{digits}f}"


def markdown_table(summary: dict) -> str:
    lines = [
        "# C3L vs Xfly6S vs Xfly8S, With and Without DCR Mismatch",
        "",
        "Nominal case uses `Rl1 = Rl2 = 20 mOhm`. Mismatch case uses `Rl1 = 20 mOhm`, `Rl2 = 25 mOhm`.",
        "",
        "## Main Metrics",
        "",
        "| Topology | Condition | Vout avg (V) | IL1 avg (A) | IL2 avg (A) | IL1-IL2 (A) | Share error (%) | Sum ripple pp (A) | Cfly avg split (mV) | Cfly avg ripple (mV) |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for topo in TOPOLOGIES:
        for condition, label in [("nominal", "No mismatch"), ("mismatch", "20/25 mOhm")]:
            case = summary["cases"][topo][condition]
            lines.append(
                "| "
                + " | ".join(
                    [
                        LABELS[topo],
                        label,
                        fmt(case["vout_avg_v"], 5),
                        fmt(case["il1_avg_a"], 5),
                        fmt(case["il2_avg_a"], 5),
                        fmt(case["phase_current_delta_a"], 5),
                        fmt(case["phase_current_delta_pct"], 3),
                        fmt(case["inductor_sum_pp_a"], 5),
                        fmt(case["flying_cap_avg_split_mv"], 3),
                        fmt(case["flying_cap_avg_pp_mv"], 3),
                    ]
                )
                + " |"
            )

    lines.extend(
        [
            "",
            "## Mismatch Sensitivity",
            "",
            "| Topology | Vout change (mV) | Current-delta change (A) | Share-error change (%) | Sum-ripple change (A) | Cfly split change (mV) | Cfly ripple change (mV) |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for topo in TOPOLOGIES:
        delta = summary["mismatch_minus_nominal"][topo]
        lines.append(
            "| "
            + " | ".join(
                [
                    LABELS[topo],
                    fmt(delta["vout_drop_mv"], 3),
                    fmt(delta["phase_delta_change_a"], 5),
                    fmt(delta["phase_delta_pct_change"], 3),
                    fmt(delta["sum_ripple_change_a"], 5),
                    fmt(delta["flying_cap_split_change_mv"], 3),
                    fmt(delta["flying_cap_avg_pp_change_mv"], 3),
                ]
            )
            + " |"
        )

    lines.extend(
        [
            "",
            "## Reading",
            "",
            "- Xfly6S is very tolerant in average current sharing; the mismatch mainly appears as flying-cap average split.",
            "- C3L is the most sensitive in average current sharing; the lower-DCR phase takes about 0.85 A more current in this open-loop deck.",
            "- Corrected Xfly8S sits between them: much less average current skew than C3L, but higher phase ripple and a noticeable flying-cap voltage shift under mismatch.",
            "",
            "Generated plots are in `output/c3l_xfly6s_xfly8s_mismatch_compare/`.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    summary = build_summary()
    (OUTDIR / "with_without_dcr_mismatch_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n"
    )
    (OUTDIR / "with_without_dcr_mismatch_summary.md").write_text(markdown_table(summary))
    plot_summary(summary)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
