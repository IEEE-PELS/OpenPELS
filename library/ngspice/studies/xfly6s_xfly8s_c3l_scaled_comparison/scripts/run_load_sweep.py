#!/usr/bin/env python3
"""Sweep load current and compare efficiency/loss scaling for three topologies."""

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


ROOT = Path(__file__).resolve().parents[5]
OUTDIR = ROOT / "output/load_sweep_efficiency"
DECKDIR = ROOT / "library/ngspice/studies/load_sweep_efficiency/decks"
LOGDIR = OUTDIR / "logs"
PLOTDIR = OUTDIR / "plots"

LOAD_FRACTIONS = [idx / 10 for idx in range(1, 11)]
VIN = 3.6
VOUT_TARGET = 0.65
IOUT_NOM = 4.0
MEAS_FROM = "19.8u"
MEAS_TO = "20u"

LDCR = 20e-3
ESRFLY = 0.5e-3
ESROUT = 0.5e-3
ESRIN = 1e-3
RLEAK = 1e9
SW_RON = 40e-3
XFLY6S_INTERNAL_SW_RON = 80e-3
SW_OUTPUT_CAP = 40e-12
SW_GATE_CAP = 20e-12
SW_GATE_RES = 1.0
SW_GATE_HIGH = 5.0
GATE_DRIVE_VOLTAGE = 1.8

TOPOLOGIES = {
    "xfly6s": {
        "label": "Xfly6S",
        "source": ROOT / "library/ngspice/studies/xfly6s_transient/xfly6s_long_settling.cir",
        "fsw_hz": 100e6,
        "cap_esr_pairs": [("r_top", "cfly1_p"), ("l_top", "cfly2_p")],
        "leak_nodes": [
            "l_top",
            "l_sw",
            "r_top",
            "r_sw",
            "cfly1_p",
            "cfly2_p",
            "co_int",
            "cin_int",
        ],
        "extra_save_nodes": ["l_top", "r_top", "cfly1_p", "cfly2_p"],
        "switches": [
            ("vin", "gate_a_l", "l_top", SW_RON),
            ("l_top", "gate_b_l", "l_sw", XFLY6S_INTERNAL_SW_RON),
            ("l_sw", "gate_bbar_l", "0", SW_RON),
            ("vin", "gate_b_r", "r_top", SW_RON),
            ("r_top", "gate_a_r", "r_sw", XFLY6S_INTERNAL_SW_RON),
            ("r_sw", "gate_abar_r", "0", SW_RON),
        ],
    },
    "c3l": {
        "label": "C3L",
        "source": ROOT / "library/ngspice/studies/c3l_transient/c3l_long_settling.cir",
        "fsw_hz": 50e6,
        "cap_esr_pairs": [("l_top", "cfly_l_p"), ("r_top", "cfly_r_p")],
        "leak_nodes": [
            "l_top",
            "l_sw",
            "l_bot",
            "r_top",
            "r_sw",
            "r_bot",
            "cfly_l_p",
            "cfly_r_p",
            "co_int",
            "cin_int",
        ],
        "extra_save_nodes": ["l_top", "l_bot", "r_top", "r_bot", "cfly_l_p", "cfly_r_p"],
        "switches": [
            ("vin", "gate_a_l", "l_top", SW_RON),
            ("l_top", "gate_c_l", "l_sw", SW_RON),
            ("l_sw", "gate_cbar_l", "l_bot", SW_RON),
            ("l_bot", "gate_abar_l", "0", SW_RON),
            ("vin", "gate_b_r", "r_top", SW_RON),
            ("r_top", "gate_d_r", "r_sw", SW_RON),
            ("r_sw", "gate_dbar_r", "r_bot", SW_RON),
            ("r_bot", "gate_bbar_r", "0", SW_RON),
        ],
    },
    "xfly8s": {
        "label": "Xfly8S",
        "source": ROOT / "library/ngspice/studies/xfly8s_transient/xfly8s_long_settling.cir",
        "fsw_hz": 50e6,
        "cap_esr_pairs": [("r_top", "cfly1_p"), ("l_top", "cfly2_p")],
        "leak_nodes": [
            "l_top",
            "l_sw",
            "l_bot",
            "r_top",
            "r_sw",
            "r_bot",
            "cfly1_p",
            "cfly2_p",
            "co_int",
            "cin_int",
        ],
        "extra_save_nodes": ["l_top", "l_bot", "r_top", "r_bot", "cfly1_p", "cfly2_p"],
        "switches": [
            ("vin", "gate_a_l", "l_top", SW_RON),
            ("l_top", "gate_c_l", "l_sw", SW_RON),
            ("l_sw", "gate_cbar_l", "l_bot", SW_RON),
            ("l_bot", "gate_bbar_l", "0", SW_RON),
            ("vin", "gate_b_r", "r_top", SW_RON),
            ("r_top", "gate_d_r", "r_sw", SW_RON),
            ("r_sw", "gate_dbar_r", "r_bot", SW_RON),
            ("r_bot", "gate_abar_r", "0", SW_RON),
        ],
    },
}

MEAS_RE = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([-+0-9.eE]+)\b")
MODEL_RE = re.compile(r"(?m)^\.model NMOS_SW NMOS\(.*\)$")


def square_loss(node_a: str, node_b: str, resistance: float) -> str:
    delta = f"(v({node_a}) - v({node_b}))"
    return f"({delta}*{delta}/{resistance:.12g})"


def square_to_ground(node: str, resistance: float) -> str:
    return f"(v({node})*v({node})/{resistance:.12g})"


def node_voltage(node: str) -> str:
    return "0" if node == "0" else f"v({node})"


def node_delta(node_a: str, node_b: str) -> str:
    return f"({node_voltage(node_a)} - {node_voltage(node_b)})"


def switch_conduction_loss(meta: dict[str, object]) -> str:
    terms = []
    for drain, gate, source, ron in meta["switches"]:
        vds = node_delta(drain, source)
        vgs = node_delta(gate, source)
        on_state = f"({vgs}/{SW_GATE_HIGH:.12g})"
        terms.append(f"({on_state}*{vds}*{vds}/{ron:.12g})")
    return " + ".join(terms)


def gate_drive_loss(meta: dict[str, object]) -> float:
    return len(meta["switches"]) * SW_GATE_CAP * GATE_DRIVE_VOLTAGE * GATE_DRIVE_VOLTAGE * meta["fsw_hz"]


def gate_cap_lines(meta: dict[str, object]) -> str:
    lines = ["* Explicit gate driver resistance and gate-source capacitances."]
    for idx, (_, gate, source, _) in enumerate(meta["switches"], start=1):
        lines.append(f"Rgate_{idx:02d} {gate}_drv {gate} {{RGATE}}")
        lines.append(f"Cgate_{idx:02d} {gate} {source} {{CGATE}}")
    return "\n".join(lines)


def switch_model(name: str, ron: float) -> str:
    series = 0.5 * ron
    return (
        f".model {name} NMOS(Level=1 VTO=1 KP=1000 LAMBDA=0 "
        f"RD={series:.12g} RS={series:.12g} CGSO=0 CGDO=0 CBD=0 CBS=0)"
    )


def apply_switch_device_assumptions(text: str, key: str) -> str:
    meta = TOPOLOGIES[key]
    models = switch_model("NMOS_SW", SW_RON)
    if key == "xfly6s":
        models += "\n" + switch_model("NMOS_SW40", XFLY6S_INTERNAL_SW_RON)
    text = MODEL_RE.sub(models, text, count=1)
    coff_param = f".param COFF={SW_OUTPUT_CAP:.12g}"
    text = re.sub(r"(?m)^\.param COFF=.*$", coff_param, text, count=1)
    text = text.replace(
        f"{coff_param}\n",
        f"{coff_param}\n.param CGATE={SW_GATE_CAP:.12g}\n.param RGATE={SW_GATE_RES:.12g}\n",
        1,
    )
    for _, gate, source, _ in meta["switches"]:
        pattern = rf"(?m)^(Bdrv_\S+\s+){re.escape(gate)}(\s+{re.escape(source)}\s+v=.*)$"
        replacement = rf"\1{gate}_drv\2"
        text, count = re.subn(pattern, replacement, text, count=1)
        if count != 1:
            raise RuntimeError(f"Could not rewire gate driver for {gate} in {key}")
    text = text.replace(
        "* Explicit switch off-capacitances.",
        gate_cap_lines(meta) + "\n\n* Explicit switch off-capacitances.",
        1,
    )

    if key == "xfly6s":
        text = re.sub(r"(?m)^(M_B_L\s+.*\s)NMOS_SW(\s+W=)", r"\1NMOS_SW40\2", text, count=1)
        text = re.sub(r"(?m)^(M_A_R\s+.*\s)NMOS_SW(\s+W=)", r"\1NMOS_SW40\2", text, count=1)
    return text


def save_block(meta: dict[str, object]) -> str:
    nodes = [
        "vin",
        "cin_int",
        "vout",
        "co_int",
        "l_sw",
        "l1_in",
        "r_sw",
        "l2_in",
        *meta["extra_save_nodes"],
    ]
    for drain, gate, source, _ in meta["switches"]:
        nodes.extend([drain, gate, source])
    unique_nodes = list(dict.fromkeys(nodes))
    unique_nodes = [node for node in unique_nodes if node != "0"]
    return "\n".join(
        [
            ".save " + " ".join(f"v({node})" for node in unique_nodes),
            ".save i(Vvin) i(L1) i(Vl2sense)",
        ]
    )


def control_block(meta: dict[str, object], rload: float) -> str:
    fly_loss = " + ".join(square_loss(a, b, ESRFLY) for a, b in meta["cap_esr_pairs"])
    leak_loss = " + ".join(square_to_ground(node, RLEAK) for node in meta["leak_nodes"])
    ron_loss = switch_conduction_loss(meta)
    lines = [
        ".control",
        "set filetype=ascii",
        "run",
        "let pin = -v(vin)*i(vvin)",
        f"let pout = v(vout)*v(vout)/{rload:.12g}",
        f"let loss_inductor = {square_loss('l_sw', 'l1_in', LDCR)} + {square_loss('r_sw', 'l2_in', LDCR)}",
        f"let loss_fly_esr = {fly_loss}",
        f"let loss_input_esr = {square_loss('vin', 'cin_int', ESRIN)}",
        f"let loss_output_esr = {square_loss('vout', 'co_int', ESROUT)}",
        f"let loss_leakage = {leak_loss}",
        f"let loss_switch_conduction = {ron_loss}",
        "let loss_passive = loss_inductor + loss_fly_esr + loss_input_esr + loss_output_esr + loss_leakage",
        "let loss_explicit = loss_passive + loss_switch_conduction",
        "let loss_total = pin - pout",
        "let loss_switching = loss_total - loss_explicit",
    ]
    measures = [
        ("pin_avg", "pin"),
        ("pout_avg", "pout"),
        ("vout_avg", "v(vout)"),
        ("vout_min", "v(vout)"),
        ("vout_max", "v(vout)"),
        ("il1_avg", "i(L1)"),
        ("il2_avg", "i(Vl2sense)"),
        ("loss_total_avg", "loss_total"),
        ("loss_inductor_avg", "loss_inductor"),
        ("loss_fly_esr_avg", "loss_fly_esr"),
        ("loss_input_esr_avg", "loss_input_esr"),
        ("loss_output_esr_avg", "loss_output_esr"),
        ("loss_leakage_avg", "loss_leakage"),
        ("loss_passive_avg", "loss_passive"),
        ("loss_switch_conduction_avg", "loss_switch_conduction"),
        ("loss_switching_avg", "loss_switching"),
        ("loss_explicit_avg", "loss_explicit"),
    ]
    for name, vector in measures:
        op = "MIN" if name == "vout_min" else "MAX" if name == "vout_max" else "AVG"
        lines.append(f"meas tran {name} {op} {vector} FROM={MEAS_FROM} TO={MEAS_TO}")
    lines.extend(["quit", ".endc"])
    return "\n".join(lines)


def make_deck(key: str, meta: dict[str, object], load_fraction: float) -> tuple[Path, float, float]:
    target_current = IOUT_NOM * load_fraction
    rload = VOUT_TARGET / target_current
    text = meta["source"].read_text()
    text = apply_switch_device_assumptions(text, key)
    text = re.sub(
        r"\.param RLOAD=\{VOUT_TARGET/IOUT_NOM\}",
        (
            f".param LOAD_FRAC={load_fraction:.1f}\n"
            ".param IOUT_LOAD={IOUT_NOM*LOAD_FRAC}\n"
            ".param RLOAD={VOUT_TARGET/IOUT_LOAD}"
        ),
        text,
        count=1,
    )
    text = re.sub(r"(?m)^\.save .*\n", "", text)
    text = text.replace("\n.tran ", "\n" + save_block(meta) + "\n\n.tran ", 1)
    text = re.sub(
        r"\.control\n.*?\.endc",
        control_block(meta, rload),
        text,
        count=1,
        flags=re.S,
    )
    deck = DECKDIR / f"{key}_load_{int(round(load_fraction * 100)):03d}pct.cir"
    deck.write_text(text)
    return deck, target_current, rload


def parse_measures(log: str) -> dict[str, float]:
    measures: dict[str, float] = {}
    for line in log.splitlines():
        match = MEAS_RE.match(line)
        if match:
            measures[match.group(1)] = float(match.group(2))
    return measures


def run_deck(deck: Path, key: str, load_pct: int) -> dict[str, float]:
    proc = subprocess.run(
        ["ngspice", "-b", str(deck)],
        cwd=ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    log = proc.stdout
    (LOGDIR / f"{key}_load_{load_pct:03d}pct.log").write_text(log)
    if proc.returncode != 0:
        raise RuntimeError(f"ngspice failed for {deck}; see {LOGDIR / f'{key}_load_{load_pct:03d}pct.log'}")
    if "run simulation(s) aborted" in log:
        raise RuntimeError(f"ngspice transient aborted for {deck}; see {LOGDIR / f'{key}_load_{load_pct:03d}pct.log'}")
    measures = parse_measures(log)
    required = [
        "pin_avg",
        "pout_avg",
        "vout_avg",
        "vout_min",
        "vout_max",
        "il1_avg",
        "il2_avg",
        "loss_total_avg",
        "loss_inductor_avg",
        "loss_fly_esr_avg",
        "loss_input_esr_avg",
        "loss_output_esr_avg",
        "loss_leakage_avg",
        "loss_passive_avg",
        "loss_switch_conduction_avg",
        "loss_switching_avg",
        "loss_explicit_avg",
    ]
    missing = [name for name in required if name not in measures]
    if missing:
        raise RuntimeError(f"Missing measurements for {deck}: {', '.join(missing)}")
    return measures


def summarize(
    key: str,
    label: str,
    load_fraction: float,
    target_current: float,
    rload: float,
    measures: dict[str, float],
    gate_loss: float,
) -> dict[str, object]:
    pin = measures["pin_avg"]
    pout = measures["pout_avg"]
    converter_loss = measures["loss_total_avg"]
    total_loss = converter_loss + gate_loss
    pin_plus_gate = pin + gate_loss
    passive_loss = measures["loss_passive_avg"]
    switch_conduction_loss = measures["loss_switch_conduction_avg"]
    switching_loss = measures["loss_switching_avg"]
    return {
        "topology": key,
        "label": label,
        "load_pct": int(round(load_fraction * 100)),
        "target_load_current_a": target_current,
        "rload_ohm": rload,
        "vout_avg_v": measures["vout_avg"],
        "vout_pp_v": measures["vout_max"] - measures["vout_min"],
        "pin_w": pin,
        "gate_drive_loss_w": gate_loss,
        "pin_plus_gate_w": pin_plus_gate,
        "pout_w": pout,
        "main_input_efficiency_pct": 100.0 * pout / pin if pin else float("nan"),
        "efficiency_pct": 100.0 * pout / pin_plus_gate if pin_plus_gate else float("nan"),
        "converter_loss_w": converter_loss,
        "total_loss_w": total_loss,
        "inductor_dcr_loss_w": measures["loss_inductor_avg"],
        "flying_cap_esr_loss_w": measures["loss_fly_esr_avg"],
        "input_esr_loss_w": measures["loss_input_esr_avg"],
        "output_esr_loss_w": measures["loss_output_esr_avg"],
        "leakage_loss_w": measures["loss_leakage_avg"],
        "passive_loss_w": passive_loss,
        "switch_conduction_loss_w": switch_conduction_loss,
        "switching_loss_w": switching_loss,
        "explicit_loss_w": measures["loss_explicit_avg"],
        "il1_avg_a": measures["il1_avg"],
        "il2_avg_a": measures["il2_avg"],
        "phase_current_delta_a": abs(measures["il1_avg"] - measures["il2_avg"]),
        "loss_balance_error_w": converter_loss - (passive_loss + switch_conduction_loss + switching_loss),
        "total_loss_balance_error_w": total_loss
        - (passive_loss + switch_conduction_loss + switching_loss + gate_loss),
    }


def write_csv(rows: list[dict[str, object]]) -> None:
    fields = [
        "topology",
        "label",
        "load_pct",
        "target_load_current_a",
        "rload_ohm",
        "vout_avg_v",
        "vout_pp_v",
        "pin_w",
        "gate_drive_loss_w",
        "pin_plus_gate_w",
        "pout_w",
        "main_input_efficiency_pct",
        "efficiency_pct",
        "converter_loss_w",
        "total_loss_w",
        "inductor_dcr_loss_w",
        "flying_cap_esr_loss_w",
        "input_esr_loss_w",
        "output_esr_loss_w",
        "leakage_loss_w",
        "passive_loss_w",
        "switch_conduction_loss_w",
        "switching_loss_w",
        "explicit_loss_w",
        "il1_avg_a",
        "il2_avg_a",
        "phase_current_delta_a",
        "loss_balance_error_w",
        "total_loss_balance_error_w",
    ]
    with (OUTDIR / "load_sweep_efficiency_summary.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def plot_efficiency(rows: list[dict[str, object]]) -> None:
    fig, ax = plt.subplots(figsize=(8.8, 5.2))
    for key, meta in TOPOLOGIES.items():
        subset = sorted((row for row in rows if row["topology"] == key), key=lambda row: row["load_pct"])
        ax.plot(
            [row["load_pct"] for row in subset],
            [row["efficiency_pct"] for row in subset],
            marker="o",
            linewidth=2.0,
            label=meta["label"],
        )
    ax.set_xlabel("Load (% of 4 A nominal)")
    ax.set_ylabel("Efficiency incl. gate drive (%)")
    ax.set_title(f"Steady-State Efficiency vs Load with {GATE_DRIVE_VOLTAGE:g} V Gate Drive Loss")
    ax.grid(True, alpha=0.25)
    ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(PLOTDIR / "efficiency_vs_load.png", dpi=180)
    plt.close(fig)


def plot_total_loss(rows: list[dict[str, object]]) -> None:
    fig, ax = plt.subplots(figsize=(8.8, 5.2))
    for key, meta in TOPOLOGIES.items():
        subset = sorted((row for row in rows if row["topology"] == key), key=lambda row: row["load_pct"])
        ax.plot(
            [row["load_pct"] for row in subset],
            [row["total_loss_w"] * 1e3 for row in subset],
            marker="o",
            linewidth=2.0,
            label=meta["label"],
        )
    ax.set_xlabel("Load (% of 4 A nominal)")
    ax.set_ylabel("Total loss incl. gate drive (mW)")
    ax.set_title(f"Total Loss Scaling with {GATE_DRIVE_VOLTAGE:g} V Gate Drive Loss")
    ax.grid(True, alpha=0.25)
    ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(PLOTDIR / "total_loss_vs_load.png", dpi=180)
    plt.close(fig)


def plot_loss_breakdown(rows: list[dict[str, object]]) -> None:
    categories = [
        ("inductor_dcr_loss_w", "Inductor DCR"),
        ("switch_conduction_loss_w", "Switch conduction"),
        ("switching_loss_w", "Switching/Coss"),
        ("gate_drive_loss_w", "Gate drive"),
        ("flying_cap_esr_loss_w", "Flying-cap ESR"),
        ("input_esr_loss_w", "Input ESR"),
        ("output_esr_loss_w", "Output ESR"),
        ("leakage_loss_w", "Leakage"),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.9), sharey=True)
    for ax, (key, meta) in zip(axes, TOPOLOGIES.items()):
        subset = sorted((row for row in rows if row["topology"] == key), key=lambda row: row["load_pct"])
        x = [row["load_pct"] for row in subset]
        stacks = [[max(0.0, row[field]) * 1e3 for row in subset] for field, _ in categories]
        ax.stackplot(x, stacks, labels=[label for _, label in categories], alpha=0.9)
        ax.set_title(meta["label"])
        ax.set_xlabel("Load (%)")
        ax.grid(True, alpha=0.22)
    axes[0].set_ylabel("Loss (mW)")
    axes[-1].legend(loc="center left", bbox_to_anchor=(1.02, 0.5), fontsize=8)
    fig.suptitle(f"Loss Breakdown Scaling vs Load, {GATE_DRIVE_VOLTAGE:g} V Gate Drive", y=0.99)
    fig.tight_layout()
    fig.savefig(PLOTDIR / "loss_breakdown_scaling.png", dpi=180)
    plt.close(fig)


def plot_all(rows: list[dict[str, object]]) -> None:
    PLOTDIR.mkdir(parents=True, exist_ok=True)
    plot_efficiency(rows)
    plot_total_loss(rows)
    plot_loss_breakdown(rows)


def apply_gate_drive_loss_to_rows(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    updated_rows = []
    for row in rows:
        updated = dict(row)
        topology = str(updated["topology"])
        gate_loss = gate_drive_loss(TOPOLOGIES[topology])
        pin = float(updated["pin_w"])
        pout = float(updated["pout_w"])
        converter_loss = float(updated.get("converter_loss_w", float(updated["total_loss_w"]) - float(updated.get("gate_drive_loss_w", 0.0))))
        passive_loss = float(updated["passive_loss_w"])
        switch_conduction_loss = float(updated["switch_conduction_loss_w"])
        switching_loss = float(updated["switching_loss_w"])
        total_loss = converter_loss + gate_loss
        pin_plus_gate = pin + gate_loss
        updated["gate_drive_loss_w"] = gate_loss
        updated["pin_plus_gate_w"] = pin_plus_gate
        updated["main_input_efficiency_pct"] = 100.0 * pout / pin if pin else float("nan")
        updated["efficiency_pct"] = 100.0 * pout / pin_plus_gate if pin_plus_gate else float("nan")
        updated["converter_loss_w"] = converter_loss
        updated["total_loss_w"] = total_loss
        updated["loss_balance_error_w"] = converter_loss - (passive_loss + switch_conduction_loss + switching_loss)
        updated["total_loss_balance_error_w"] = total_loss - (
            passive_loss + switch_conduction_loss + switching_loss + gate_loss
        )
        updated_rows.append(updated)
    return updated_rows


def update_loss_model_metadata(result: dict[str, object]) -> None:
    result["description"] = (
        "Load sweep from 10% to 100% of 4 A nominal using existing long-settling measurements; "
        "flying capacitors start unprecharged. Efficiency includes post-processed external gate-driver power."
    )
    loss_model = result.setdefault("loss_model", {})
    loss_model["gate_capacitance_f_each_switch"] = SW_GATE_CAP
    loss_model["gate_resistance_ohm_each_switch"] = SW_GATE_RES
    loss_model["gate_drive_voltage_v"] = GATE_DRIVE_VOLTAGE
    loss_model["gate_drive_loss_note"] = (
        "Gate-drive loss is post-processed without rerunning NGSpice as Nsw*Cgate*Vdrv^2*fsw. "
        "The converter waveforms and switch-conduction extraction remain from the existing simulation."
    )


def postprocess_existing_loss_analysis() -> dict[str, object]:
    result = json.loads((OUTDIR / "load_sweep_efficiency_summary.json").read_text())
    rows = apply_gate_drive_loss_to_rows(result["rows"])
    result["rows"] = rows
    update_loss_model_metadata(result)
    (OUTDIR / "load_sweep_efficiency_summary.json").write_text(json.dumps(result, indent=2) + "\n")
    write_csv(rows)
    plot_all(rows)
    return result


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    DECKDIR.mkdir(parents=True, exist_ok=True)
    LOGDIR.mkdir(parents=True, exist_ok=True)
    PLOTDIR.mkdir(parents=True, exist_ok=True)

    if sys.argv[1:] == ["--plot-only"]:
        result = json.loads((OUTDIR / "load_sweep_efficiency_summary.json").read_text())
        plot_all(result["rows"])
        print(PLOTDIR / "efficiency_vs_load.png")
        print(PLOTDIR / "total_loss_vs_load.png")
        print(PLOTDIR / "loss_breakdown_scaling.png")
        return

    if sys.argv[1:] == ["--loss-analysis-only"]:
        result = postprocess_existing_loss_analysis()
        print(json.dumps(result, indent=2))
        print(PLOTDIR / "efficiency_vs_load.png")
        print(PLOTDIR / "total_loss_vs_load.png")
        print(PLOTDIR / "loss_breakdown_scaling.png")
        return

    rows: list[dict[str, object]] = []
    for load_fraction in LOAD_FRACTIONS:
        load_pct = int(round(load_fraction * 100))
        for key, meta in TOPOLOGIES.items():
            deck, target_current, rload = make_deck(key, meta, load_fraction)
            print(f"running {key} load={load_pct}%")
            measures = run_deck(deck, key, load_pct)
            rows.append(
                summarize(
                    key,
                    meta["label"],
                    load_fraction,
                    target_current,
                    rload,
                    measures,
                    gate_drive_loss(meta),
                )
            )

    result = {
        "description": (
            "Load sweep from 10% to 100% of 4 A nominal using long-settling decks; "
            "flying capacitors start unprecharged. Efficiency includes external gate-driver power."
        ),
        "load_percent_values": [int(round(frac * 100)) for frac in LOAD_FRACTIONS],
        "measure_window": f"{MEAS_FROM} to {MEAS_TO}",
        "operating_point": {
            "vin_v": VIN,
            "vout_target_v": VOUT_TARGET,
            "iout_nominal_a": IOUT_NOM,
            "duty": 0.40,
            "k": 0.70,
            "xfly6s_fsw_hz": 100e6,
            "c3l_fsw_hz": 50e6,
            "xfly8s_fsw_hz": 50e6,
        },
        "loss_model": {
            "inductor_dcr_ohm_each": LDCR,
            "flying_cap_esr_ohm_each": ESRFLY,
            "input_esr_ohm": ESRIN,
            "output_esr_ohm": ESROUT,
            "leakage_ohm_each": RLEAK,
            "switch_ron_ohm_default": SW_RON,
            "xfly6s_internal_switch_ron_ohm": XFLY6S_INTERNAL_SW_RON,
            "switch_output_capacitance_f": SW_OUTPUT_CAP,
            "gate_capacitance_f_each_switch": SW_GATE_CAP,
            "gate_resistance_ohm_each_switch": SW_GATE_RES,
            "simulated_gate_high_voltage_v": SW_GATE_HIGH,
            "gate_drive_voltage_v": GATE_DRIVE_VOLTAGE,
            "gate_drive_loss_note": (
                "Each generated deck includes a gate-source capacitor per switch driven through 1 ohm. "
                "Gate-drive loss is added analytically as Nsw*Cgate*Vdrv^2*fsw and included in "
                "efficiency_pct and total_loss_w."
            ),
            "switch_conduction_loss_note": (
                "Switch conduction loss is estimated as (Vgs/5 V)*Vds^2/Ron for each switch using the "
                "simulated switch terminal voltage and the assigned Ron value."
            ),
            "switching_loss_note": (
                "Switching_loss_w is Pin - Pout - passive_loss_w - switch_conduction_loss_w. With the present "
                "MOS model it mainly represents COFF/Coss charge-discharge loss plus small numerical/model residual."
            ),
        },
        "rows": rows,
    }
    (OUTDIR / "load_sweep_efficiency_summary.json").write_text(json.dumps(result, indent=2) + "\n")
    write_csv(rows)
    plot_all(rows)
    print(json.dumps(result, indent=2))
    print(PLOTDIR / "efficiency_vs_load.png")
    print(PLOTDIR / "total_loss_vs_load.png")
    print(PLOTDIR / "loss_breakdown_scaling.png")


if __name__ == "__main__":
    main()
