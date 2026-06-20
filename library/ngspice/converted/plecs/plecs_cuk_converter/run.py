#!/usr/bin/env python3
"""Run and post-process the ngspice Cuk converter example."""

from __future__ import annotations

import argparse
import csv
import math
import re
import shutil
import statistics
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parent
BASE_DECK = ROOT / "plecs_cuk_converter.cir"
RESULTS_DIR = ROOT / "results"
RUNS_DIR = RESULTS_DIR / "_runs"


PARAM_RE = re.compile(r"^(\.param\s+)([A-Za-z_][A-Za-z0-9_]*)(=)(\S+)(.*)$")
WRDATA_RE = re.compile(r"^wrdata\s+\S+\s+(.*)$")


@dataclass(frozen=True)
class RunConfig:
    name: str
    vin: float
    duty: float
    fsw: float
    tstop: float
    tstep: float
    maxstep: float


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vin", type=float, default=10.0, help="input voltage in volts")
    parser.add_argument("--duty", type=float, default=0.6, help="PWM duty ratio, 0 < duty < 1")
    parser.add_argument("--fsw", type=float, default=5000.0, help="switching frequency in Hz")
    parser.add_argument("--tstop", type=float, default=0.01, help="transient stop time in seconds")
    parser.add_argument("--tstep", type=float, default=0.5e-6, help="output time step in seconds")
    parser.add_argument("--maxstep", type=float, default=0.2e-6, help="maximum integration step in seconds")
    parser.add_argument(
        "--sweep-duty",
        nargs=3,
        type=float,
        metavar=("START", "STOP", "COUNT"),
        help="run COUNT linearly spaced duty-ratio cases from START to STOP",
    )
    parser.add_argument("--no-plot", action="store_true", help="skip SVG plot generation")
    parser.add_argument("--keep-decks", action="store_true", help="keep generated run decks")
    return parser.parse_args()


def spice_number(value: float) -> str:
    return f"{value:.12g}"


def case_slug(value: float) -> str:
    return f"{value:.4f}".rstrip("0").rstrip(".").replace(".", "p")


def validate_config(config: RunConfig) -> None:
    if not 0.0 < config.duty < 1.0:
        raise ValueError("duty must be between 0 and 1")
    if config.vin <= 0.0:
        raise ValueError("vin must be positive")
    if config.fsw <= 0.0:
        raise ValueError("fsw must be positive")
    if config.tstop <= 0.0:
        raise ValueError("tstop must be positive")
    if config.tstep <= 0.0 or config.maxstep <= 0.0:
        raise ValueError("tstep and maxstep must be positive")


def build_deck(config: RunConfig, csv_path: Path) -> Path:
    RESULTS_DIR.mkdir(exist_ok=True)
    RUNS_DIR.mkdir(exist_ok=True)

    replacements = {
        "Vin": spice_number(config.vin),
        "Duty": spice_number(config.duty),
        "Fsw": spice_number(config.fsw),
        "Tstop": spice_number(config.tstop),
        "Tstep": spice_number(config.tstep),
        "Maxstep": spice_number(config.maxstep),
    }

    deck_lines: list[str] = []
    for line in BASE_DECK.read_text(encoding="utf-8").splitlines():
        match = PARAM_RE.match(line)
        if match and match.group(2) in replacements:
            line = "".join((match.group(1), match.group(2), match.group(3), replacements[match.group(2)], match.group(5)))
        wrdata = WRDATA_RE.match(line)
        if wrdata:
            rel_csv = csv_path.relative_to(ROOT).as_posix()
            line = f"wrdata {rel_csv} {wrdata.group(1)}"
        deck_lines.append(line)

    deck_path = RUNS_DIR / f"{config.name}.cir"
    deck_path.write_text("\n".join(deck_lines) + "\n", encoding="utf-8")
    return deck_path


def run_ngspice(deck_path: Path, log_path: Path) -> None:
    ngspice = shutil.which("ngspice")
    if ngspice is None:
        raise RuntimeError("ngspice was not found on PATH")

    completed = subprocess.run(
        [ngspice, "-b", deck_path],
        cwd=ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    log_path.write_text(completed.stdout, encoding="utf-8")
    if completed.returncode != 0:
        raise RuntimeError(f"ngspice failed for {deck_path.name}; see {log_path}")


def read_wrdata(path: Path) -> dict[str, list[float]]:
    lines = [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not lines:
        raise RuntimeError(f"{path} is empty")

    header = [name.lower() for name in lines[0].split()]
    data_lines = lines[1:]
    if not header[0].lower().startswith("time"):
        raise RuntimeError(f"{path} does not contain wr_vecnames header")

    columns: dict[str, list[float]] = {}
    active_indices: list[tuple[int, str]] = []
    for index, name in enumerate(header):
        if name in columns:
            continue
        columns[name] = []
        active_indices.append((index, name))

    for line in data_lines:
        values = line.split()
        if len(values) != len(header):
            continue
        for index, name in active_indices:
            value = values[index]
            columns[name].append(float(value))
    return columns


def tail(values: list[float], times: list[float], fraction: float = 0.2) -> list[float]:
    if not values:
        return []
    t_min = times[-1] * (1.0 - fraction)
    return [value for value, time in zip(values, times) if time >= t_min]


def peak_to_peak(values: list[float]) -> float:
    return max(values) - min(values) if values else math.nan


def metrics(config: RunConfig, data: dict[str, list[float]]) -> dict[str, float]:
    times = data["time"]
    final = {
        name: tail(values, times)
        for name, values in data.items()
        if name != "time"
    }
    return {
        "vin": config.vin,
        "duty": config.duty,
        "fsw": config.fsw,
        "vout_expected": -config.duty / (1.0 - config.duty) * config.vin,
        "vc1_expected": config.vin / (1.0 - config.duty),
        "vout_avg": statistics.fmean(final["v(out)"]),
        "vout_pp": peak_to_peak(final["v(out)"]),
        "vc1_avg": statistics.fmean(final["v(sw,xfer)"]),
        "vc1_pp": peak_to_peak(final["v(sw,xfer)"]),
        "il1_avg": statistics.fmean(final["i(l1)"]),
        "il1_pp": peak_to_peak(final["i(l1)"]),
        "il2_avg": statistics.fmean(final["i(l2)"]),
        "il2_pp": peak_to_peak(final["i(l2)"]),
    }


def sample_series(x: list[float], y: list[float], limit: int = 1800) -> tuple[list[float], list[float]]:
    if len(x) <= limit:
        return x, y
    stride = max(1, len(x) // limit)
    return x[::stride], y[::stride]


def render_svg(data: dict[str, list[float]], svg_path: Path, title: str) -> None:
    width = 1000
    height = 620
    margin_left = 72
    margin_right = 24
    panel_gap = 56
    panel_height = 230
    top1 = 58
    top2 = top1 + panel_height + panel_gap
    plot_width = width - margin_left - margin_right

    def panel(series: list[tuple[str, str]], top: int, ylabel: str) -> list[str]:
        times = data["time"]
        ys = [value for _, key in series for value in data[key]]
        y_min = min(ys)
        y_max = max(ys)
        if math.isclose(y_min, y_max):
            y_min -= 1.0
            y_max += 1.0
        pad = 0.08 * (y_max - y_min)
        y_min -= pad
        y_max += pad
        t_min = times[0]
        t_max = times[-1]

        def sx(value: float) -> float:
            return margin_left + (value - t_min) / (t_max - t_min) * plot_width

        def sy(value: float) -> float:
            return top + panel_height - (value - y_min) / (y_max - y_min) * panel_height

        elements = [
            f'<rect x="{margin_left}" y="{top}" width="{plot_width}" height="{panel_height}" fill="#fbfbfb" stroke="#c9c9c9"/>',
            f'<text x="18" y="{top + panel_height / 2}" transform="rotate(-90 18 {top + panel_height / 2})" font-size="13" fill="#444">{ylabel}</text>',
        ]
        for idx in range(6):
            frac = idx / 5
            y_value = y_min + frac * (y_max - y_min)
            y_pos = sy(y_value)
            elements.append(f'<line x1="{margin_left}" y1="{y_pos:.2f}" x2="{width - margin_right}" y2="{y_pos:.2f}" stroke="#ededed"/>')
            elements.append(f'<text x="{margin_left - 8}" y="{y_pos + 4:.2f}" text-anchor="end" font-size="11" fill="#555">{y_value:.3g}</text>')
        colors = ["#1f77b4", "#d62728", "#2ca02c", "#9467bd"]
        for index, (label, key) in enumerate(series):
            xs, values = sample_series(times, data[key])
            points = " ".join(f"{sx(t):.2f},{sy(v):.2f}" for t, v in zip(xs, values))
            color = colors[index % len(colors)]
            elements.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="1.8"/>')
            lx = margin_left + 16 + index * 150
            ly = top + 20
            elements.append(f'<line x1="{lx}" y1="{ly}" x2="{lx + 28}" y2="{ly}" stroke="{color}" stroke-width="2.4"/>')
            elements.append(f'<text x="{lx + 36}" y="{ly + 4}" font-size="12" fill="#333">{label}</text>')
        return elements

    elements = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="620" viewBox="0 0 1000 620">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="{margin_left}" y="32" font-size="20" font-family="Arial, sans-serif" fill="#222">{title}</text>',
        '<g font-family="Arial, sans-serif">',
    ]
    elements.extend(panel([("L1 current", "i(l1)"), ("L2 current", "i(l2)")], top1, "Current / A"))
    elements.extend(panel([("C1 voltage", "v(sw,xfer)"), ("Load voltage", "v(out)")], top2, "Voltage / V"))
    elements.append(f'<text x="{width / 2}" y="{height - 20}" text-anchor="middle" font-size="13" fill="#444">Time / s</text>')
    elements.append("</g>")
    elements.append("</svg>")
    svg_path.write_text("\n".join(elements) + "\n", encoding="utf-8")


def write_summary(path: Path, rows: list[dict[str, float]]) -> None:
    if not rows:
        return
    fieldnames = list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def run_case(config: RunConfig, make_plot: bool) -> dict[str, float]:
    validate_config(config)
    csv_path = RESULTS_DIR / f"{config.name}.csv"
    log_path = RESULTS_DIR / f"{config.name}.log"
    deck_path = build_deck(config, csv_path)
    run_ngspice(deck_path, log_path)
    data = read_wrdata(csv_path)
    result = metrics(config, data)
    if make_plot:
        render_svg(data, RESULTS_DIR / f"{config.name}.svg", f"Cuk converter, D={config.duty:.3g}, Vin={config.vin:.3g} V")
    return result


def format_result(row: dict[str, float]) -> str:
    return (
        f"D={row['duty']:.4g}: "
        f"Vout_avg={row['vout_avg']:.4g} V "
        f"(ideal {row['vout_expected']:.4g} V), "
        f"Vout_pp={row['vout_pp']:.4g} V, "
        f"Vc1_avg={row['vc1_avg']:.4g} V"
    )


def sweep_values(start: float, stop: float, count_float: float) -> list[float]:
    count = int(count_float)
    if count != count_float or count < 2:
        raise ValueError("sweep COUNT must be an integer >= 2")
    return [start + (stop - start) * index / (count - 1) for index in range(count)]


def main() -> int:
    args = parse_args()
    try:
        if args.sweep_duty:
            duties = sweep_values(*args.sweep_duty)
            rows = []
            for duty in duties:
                name = f"plecs_cuk_converter_D{case_slug(duty)}"
                config = RunConfig(name, args.vin, duty, args.fsw, args.tstop, args.tstep, args.maxstep)
                row = run_case(config, make_plot=False)
                rows.append(row)
                print(format_result(row))
            write_summary(RESULTS_DIR / "plecs_duty_sweep_summary.csv", rows)
            print(f"Wrote {RESULTS_DIR / 'plecs_duty_sweep_summary.csv'}")
        else:
            config = RunConfig("plecs_cuk_converter", args.vin, args.duty, args.fsw, args.tstop, args.tstep, args.maxstep)
            row = run_case(config, make_plot=not args.no_plot)
            print(format_result(row))
            if not args.no_plot:
                print(f"Wrote {RESULTS_DIR / 'plecs_cuk_converter.svg'}")

        if not args.keep_decks and RUNS_DIR.exists():
            for path in RUNS_DIR.glob("*.cir"):
                path.unlink()
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
