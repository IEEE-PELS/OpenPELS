#!/usr/bin/env python3
"""Sweep coupled-inductor K and summarize phase/capacitor balancing."""

from __future__ import annotations

import csv
import json
import os
import re
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path("tmp/matplotlib").resolve()))
os.environ.setdefault("XDG_CACHE_HOME", str(Path("tmp").resolve()))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[4]
OUTDIR = ROOT / "output/coupling_coefficient_sweep"
DECKDIR = ROOT / "library/ngspice/studies/coupling_coefficient_sweep/decks"
PLOTDIR = OUTDIR / "plots"
LOGDIR = OUTDIR / "logs"

K_VALUES = [0.1, 0.3, 0.5, 0.7, 0.9]
MEAS_FROM = "19.8u"
MEAS_TO = "20u"
RLOAD = 0.1625
VHIGH = 1.8
PLOT_FONT = {
    "font.size": 20,
    "axes.titlesize": 22,
    "axes.labelsize": 22,
    "xtick.labelsize": 18,
    "ytick.labelsize": 18,
    "legend.fontsize": 18,
    "figure.titlesize": 28,
}

TOPOLOGIES = {
    "xfly6s": {
        "label": "Xfly6S",
        "source": ROOT
        / "library/ngspice/studies/c3l_xfly6s_dcr_imbalance_compare/xfly6s_scaled_mismatch_long.cir",
        "vcaps": [("vc1", "cfly1_p", "l_sw"), ("vc2", "cfly2_p", "r_sw")],
    },
    "c3l": {
        "label": "C3L",
        "source": ROOT
        / "library/ngspice/studies/c3l_xfly6s_dcr_imbalance_compare/c3l_scaled_mismatch_long.cir",
        "vcaps": [("vc1", "cfly_l_p", "l_bot"), ("vc2", "cfly_r_p", "r_bot")],
    },
    "xfly8s": {
        "label": "Xfly8S",
        "source": ROOT
        / "library/ngspice/studies/c3l_xfly6s_dcr_imbalance_compare/xfly8s_scaled_mismatch_long.cir",
        "vcaps": [("vc1", "cfly1_p", "l_bot"), ("vc2", "cfly2_p", "r_bot")],
    },
}


MEAS_RE = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([-+0-9.eE]+)\b")


def control_block(meta: dict[str, object]) -> str:
    cap_vectors = [
        f"let {name} = v({pos}) - v({neg})" for name, pos, neg in meta["vcaps"]
    ]
    lines = [
        ".control",
        "set filetype=ascii",
        "run",
        *cap_vectors,
        f"meas tran vout_avg AVG v(vout) FROM={MEAS_FROM} TO={MEAS_TO}",
        f"meas tran vout_min MIN v(vout) FROM={MEAS_FROM} TO={MEAS_TO}",
        f"meas tran vout_max MAX v(vout) FROM={MEAS_FROM} TO={MEAS_TO}",
        f"meas tran il1_avg AVG i(L1) FROM={MEAS_FROM} TO={MEAS_TO}",
        f"meas tran il2_avg AVG i(Vl2sense) FROM={MEAS_FROM} TO={MEAS_TO}",
        f"meas tran il1_min MIN i(L1) FROM={MEAS_FROM} TO={MEAS_TO}",
        f"meas tran il1_max MAX i(L1) FROM={MEAS_FROM} TO={MEAS_TO}",
        f"meas tran il2_min MIN i(Vl2sense) FROM={MEAS_FROM} TO={MEAS_TO}",
        f"meas tran il2_max MAX i(Vl2sense) FROM={MEAS_FROM} TO={MEAS_TO}",
    ]
    for name, _, _ in meta["vcaps"]:
        lines.extend(
            [
                f"meas tran {name}_avg AVG {name} FROM={MEAS_FROM} TO={MEAS_TO}",
                f"meas tran {name}_min MIN {name} FROM={MEAS_FROM} TO={MEAS_TO}",
                f"meas tran {name}_max MAX {name} FROM={MEAS_FROM} TO={MEAS_TO}",
            ]
        )
    lines.extend(["quit", ".endc"])
    return "\n".join(lines)


def make_deck(key: str, meta: dict[str, object], k: float) -> Path:
    text = meta["source"].read_text()
    text = re.sub(r"\.param KCOUP=[^\n]+", f".param KCOUP={k:.1f}", text, count=1)
    text = re.sub(
        r"\.control\n.*?\.endc",
        control_block(meta),
        text,
        count=1,
        flags=re.S,
    )
    deck = DECKDIR / f"{key}_k{k:.1f}.cir"
    deck.write_text(text)
    return deck


def parse_measures(log: str) -> dict[str, float]:
    measures: dict[str, float] = {}
    for line in log.splitlines():
        match = MEAS_RE.match(line)
        if match:
            measures[match.group(1)] = float(match.group(2))
    return measures


def run_deck(deck: Path, key: str, k: float) -> dict[str, float]:
    proc = subprocess.run(
        ["ngspice", "-b", str(deck)],
        cwd=ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    log = proc.stdout
    (LOGDIR / f"{key}_k{k:.1f}.log").write_text(log)
    if proc.returncode != 0:
        raise RuntimeError(f"ngspice failed for {deck}; see {LOGDIR / f'{key}_k{k:.1f}.log'}")
    measures = parse_measures(log)
    required = [
        "vout_avg",
        "vout_min",
        "vout_max",
        "il1_avg",
        "il2_avg",
        "il1_min",
        "il1_max",
        "il2_min",
        "il2_max",
        "vc1_avg",
        "vc1_min",
        "vc1_max",
        "vc2_avg",
        "vc2_min",
        "vc2_max",
    ]
    missing = [name for name in required if name not in measures]
    if missing:
        raise RuntimeError(f"Missing measurements for {deck}: {', '.join(missing)}")
    return measures


def summarize(key: str, label: str, k: float, measures: dict[str, float]) -> dict[str, object]:
    il1 = measures["il1_avg"]
    il2 = measures["il2_avg"]
    isum = il1 + il2
    vc1 = measures["vc1_avg"]
    vc2 = measures["vc2_avg"]
    return {
        "topology": key,
        "label": label,
        "k": k,
        "vout_avg_v": measures["vout_avg"],
        "vout_pp_v": measures["vout_max"] - measures["vout_min"],
        "iout_from_vout_a": measures["vout_avg"] / RLOAD,
        "il1_avg_a": il1,
        "il2_avg_a": il2,
        "phase_current_delta_a": abs(il1 - il2),
        "phase_share_error_pct_points": abs(100.0 * il1 / isum - 50.0) if isum else float("nan"),
        "il1_pp_a": measures["il1_max"] - measures["il1_min"],
        "il2_pp_a": measures["il2_max"] - measures["il2_min"],
        "vc1_avg_v": vc1,
        "vc2_avg_v": vc2,
        "flying_cap_avg_mismatch_v": abs(vc1 - vc2),
        "flying_cap_max_error_from_1p8_v": max(abs(vc1 - VHIGH), abs(vc2 - VHIGH)),
        "vc1_pp_v": measures["vc1_max"] - measures["vc1_min"],
        "vc2_pp_v": measures["vc2_max"] - measures["vc2_min"],
        "flying_cap_mean_pp_v": 0.5
        * ((measures["vc1_max"] - measures["vc1_min"]) + (measures["vc2_max"] - measures["vc2_min"])),
    }


def write_csv(rows: list[dict[str, object]]) -> None:
    fields = [
        "topology",
        "label",
        "k",
        "vout_avg_v",
        "vout_pp_v",
        "iout_from_vout_a",
        "il1_avg_a",
        "il2_avg_a",
        "phase_current_delta_a",
        "phase_share_error_pct_points",
        "il1_pp_a",
        "il2_pp_a",
        "vc1_avg_v",
        "vc2_avg_v",
        "flying_cap_avg_mismatch_v",
        "flying_cap_max_error_from_1p8_v",
        "vc1_pp_v",
        "vc2_pp_v",
        "flying_cap_mean_pp_v",
    ]
    with (OUTDIR / "coupling_sweep_summary.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def plot_summary(rows: list[dict[str, object]]) -> None:
    plt.rcParams.update(PLOT_FONT)
    metrics = [
        ("phase_current_delta_a", "Avg Phase-Current Mismatch (A)"),
        ("phase_share_error_pct_points", "Current-Share Error (percentage points)"),
        ("flying_cap_avg_mismatch_v", "Avg Flying-Cap Mismatch (V)"),
        ("flying_cap_mean_pp_v", "Mean Flying-Cap Ripple (Vpp)"),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(17, 12), sharex=True)
    for ax, (field, ylabel) in zip(axes.ravel(), metrics):
        for key, meta in TOPOLOGIES.items():
            subset = [row for row in rows if row["topology"] == key]
            subset.sort(key=lambda row: row["k"])
            ax.plot(
                [row["k"] for row in subset],
                [row[field] for row in subset],
                marker="o",
                markersize=9,
                linewidth=3.0,
                label=meta["label"],
            )
        ax.set_ylabel(ylabel)
        ax.grid(True, alpha=0.25)
        ax.tick_params(axis="both", which="major", labelsize=PLOT_FONT["xtick.labelsize"])
    for ax in axes[-1, :]:
        ax.set_xlabel("Coupling coefficient K")
    axes[0, 0].legend(loc="best", framealpha=0.9)
    fig.suptitle("Coupling-Coefficient Sweep: Balancing Under DCR Mismatch", y=0.985)
    fig.tight_layout()
    outfile = PLOTDIR / "coupling_sweep_balance_metrics.png"
    fig.savefig(outfile, dpi=180)
    plt.close(fig)


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    DECKDIR.mkdir(parents=True, exist_ok=True)
    PLOTDIR.mkdir(parents=True, exist_ok=True)
    LOGDIR.mkdir(parents=True, exist_ok=True)

    if sys.argv[1:] == ["--plot-only"]:
        result = json.loads((OUTDIR / "coupling_sweep_summary.json").read_text())
        plot_summary(result["rows"])
        print(PLOTDIR / "coupling_sweep_balance_metrics.png")
        return

    rows: list[dict[str, object]] = []
    for k in K_VALUES:
        for key, meta in TOPOLOGIES.items():
            deck = make_deck(key, meta, k)
            print(f"running {key} K={k:.1f}")
            measures = run_deck(deck, key, k)
            rows.append(summarize(key, meta["label"], k, measures))

    result = {
        "description": "K sweep using scaled DCR-mismatch long-settling decks with unprecharged flying capacitors.",
        "k_values": K_VALUES,
        "measure_window": f"{MEAS_FROM} to {MEAS_TO}",
        "operating_point": {
            "vin_v": 3.6,
            "vout_target_v": 0.65,
            "iout_target_a": 4.0,
            "rload_ohm": RLOAD,
            "rl1_ohm": 0.020,
            "rl2_ohm": 0.025,
            "xfly6s_fsw_hz": 100e6,
            "c3l_fsw_hz": 50e6,
            "xfly8s_fsw_hz": 50e6,
        },
        "rows": rows,
    }
    (OUTDIR / "coupling_sweep_summary.json").write_text(json.dumps(result, indent=2) + "\n")
    write_csv(rows)
    plot_summary(rows)
    print(json.dumps(result, indent=2))
    print(PLOTDIR / "coupling_sweep_balance_metrics.png")


if __name__ == "__main__":
    main()
