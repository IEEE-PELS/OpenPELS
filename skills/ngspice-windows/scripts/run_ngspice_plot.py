#!/usr/bin/env python3
"""Run ngspice decks on Windows, collect CSV/log outputs, and plot CSV data."""

from __future__ import annotations

import argparse
import csv
import math
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path


ERROR_RE = re.compile(
    r"(\berror\b|singular matrix|timestep too small|convergence failed|fatal)",
    re.IGNORECASE,
)


def candidate_ngspice_paths() -> list[Path]:
    candidates: list[Path] = []

    env_path = os.environ.get("NGSPICE_EXE")
    if env_path:
        candidates.append(Path(env_path))

    found = shutil.which("ngspice")
    if found:
        candidates.append(Path(found))

    roots = [
        os.environ.get("LOCALAPPDATA"),
        os.environ.get("ProgramFiles"),
        os.environ.get("ProgramFiles(x86)"),
    ]
    relatives = [
        Path("Programs/ngspice-46/Spice64/bin/ngspice.exe"),
        Path("ngspice-46/Spice64/bin/ngspice.exe"),
        Path("Spice64/bin/ngspice.exe"),
        Path("ngspice/bin/ngspice.exe"),
    ]

    for root in roots:
        if not root:
            continue
        for relative in relatives:
            candidates.append(Path(root) / relative)

    return candidates


def find_ngspice(explicit: str | None) -> Path:
    if explicit:
        path = Path(explicit)
        if path.exists():
            return path
        raise FileNotFoundError(f"ngspice executable not found: {path}")

    for path in candidate_ngspice_paths():
        if path.exists():
            return path

    raise FileNotFoundError("ngspice executable not found. Pass --ngspice or set NGSPICE_EXE.")


def result_csvs(deck_dir: Path) -> dict[Path, float]:
    results_dir = deck_dir / "results"
    if not results_dir.exists():
        return {}
    csvs: dict[Path, float] = {}
    for path in results_dir.glob("*.csv"):
        try:
            csvs[path] = path.stat().st_mtime
        except FileNotFoundError:
            pass
    return csvs


def read_log_error(log_path: Path) -> str:
    if not log_path.exists():
        return ""
    text = log_path.read_text(encoding="utf-8", errors="replace")
    match = ERROR_RE.search(text)
    return match.group(0) if match else ""


def run_deck(deck_path: Path, ngspice: Path, timeout: float) -> dict[str, object]:
    deck_path = deck_path.resolve()
    deck_dir = deck_path.parent
    results_dir = deck_dir / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    log_path = results_dir / f"{deck_path.stem}.log"
    log_arg = str(Path("results") / f"{deck_path.stem}.log")
    before_csvs = result_csvs(deck_dir)
    start = time.time()

    try:
        proc = subprocess.run(
            [str(ngspice), "-b", "-o", log_arg, deck_path.name],
            cwd=deck_dir,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired:
        elapsed = time.time() - start
        return {
            "status": "TIMEOUT",
            "deck": str(deck_path),
            "elapsed_s": f"{elapsed:.2f}",
            "exit_code": "",
            "csv_count": "",
            "new_or_updated_csv": "",
            "log": str(log_path),
            "error": f"exceeded {timeout:g}s limit",
        }

    elapsed = time.time() - start
    after_csvs = result_csvs(deck_dir)
    changed = [
        path for path, mtime in after_csvs.items() if path not in before_csvs or mtime >= start
    ]
    log_error = read_log_error(log_path)

    if proc.returncode != 0:
        status = "FAIL"
        error = f"ngspice exit code {proc.returncode}"
    elif log_error:
        status = "FAIL"
        error = log_error
    elif not changed:
        status = "PASS_NO_CSV"
        error = "no new or updated CSV detected"
    else:
        status = "PASS"
        error = ""

    return {
        "status": status,
        "deck": str(deck_path),
        "elapsed_s": f"{elapsed:.2f}",
        "exit_code": proc.returncode,
        "csv_count": len(changed),
        "new_or_updated_csv": ";".join(str(path) for path in sorted(changed)),
        "log": str(log_path),
        "error": error,
    }


def split_row(line: str) -> list[str]:
    return [part for part in re.split(r"[\s,]+", line.strip()) if part]


def is_numeric(tokens: list[str]) -> bool:
    try:
        [float(token) for token in tokens]
    except ValueError:
        return False
    return True


def read_numeric_csv(csv_path: Path) -> tuple[list[str], list[list[float]]]:
    lines = [
        line.strip()
        for line in csv_path.read_text(encoding="utf-8", errors="replace").splitlines()
        if line.strip()
    ]
    if not lines:
        raise ValueError(f"CSV is empty: {csv_path}")

    first = split_row(lines[0])
    if is_numeric(first):
        headers = [f"col{i}" for i in range(len(first))]
        data_lines = lines
    else:
        headers = first
        data_lines = lines[1:]

    rows: list[list[float]] = []
    for line in data_lines:
        tokens = split_row(line)
        try:
            rows.append([float(token) for token in tokens])
        except ValueError:
            continue

    if not rows:
        raise ValueError(f"No numeric rows found in {csv_path}")

    width = min(len(row) for row in rows)
    rows = [row[:width] for row in rows]
    if len(headers) < width:
        headers.extend(f"col{i}" for i in range(len(headers), width))
    return headers[:width], rows


def choose_signals(headers: list[str], requested: list[str]) -> tuple[int, list[int]]:
    x_index = next(
        (idx for idx, name in enumerate(headers) if name.lower() == "time" or "time" in name.lower()),
        0,
    )

    selected: list[int] = []
    for signal in requested:
        for idx, name in enumerate(headers):
            if idx != x_index and name.lower() == signal.lower() and idx not in selected:
                selected.append(idx)

    priority = ["v(out)", "v(in)", "v(sw)", "i(l1)", "v(duty)", "v(vc)", "i(vdc)"]
    for signal in priority:
        for idx, name in enumerate(headers):
            if (
                idx != x_index
                and "time" not in name.lower()
                and name.lower() == signal
                and idx not in selected
            ):
                selected.append(idx)

    for idx, name in enumerate(headers):
        if idx != x_index and "time" not in name.lower() and idx not in selected:
            selected.append(idx)
        if len(selected) >= 4:
            break

    return x_index, selected[:4]


def plot_csv(csv_path: Path, png_path: Path, signals: list[str]) -> list[str]:
    try:
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise RuntimeError("matplotlib is required. Install it with: python -m pip install matplotlib") from exc

    headers, rows = read_numeric_csv(csv_path)
    x_index, y_indices = choose_signals(headers, signals)
    if not y_indices:
        raise ValueError(f"No plottable signal columns found in {csv_path}")

    x_values = [row[x_index] for row in rows]
    png_path.parent.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(10, 6))
    plotted: list[str] = []

    for y_index in y_indices:
        y_values = [row[y_index] for row in rows]
        if any(math.isfinite(value) for value in y_values):
            plt.plot(x_values, y_values, label=headers[y_index])
            plotted.append(headers[y_index])

    plt.xlabel(headers[x_index])
    plt.ylabel("value")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(png_path, dpi=160)
    plt.close()
    return plotted


def write_summary(summary_path: Path, rows: list[dict[str, object]]) -> None:
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "status",
        "deck",
        "elapsed_s",
        "exit_code",
        "csv_count",
        "new_or_updated_csv",
        "log",
        "error",
    ]
    with summary_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def newest_csv_from_result(result: dict[str, object]) -> Path | None:
    value = str(result.get("new_or_updated_csv") or "")
    paths = [Path(part) for part in value.split(";") if part]
    return max(paths, key=lambda path: path.stat().st_mtime) if paths else None


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run ngspice decks on Windows, collect outputs, and plot CSV data."
    )
    parser.add_argument("input", help=".cir deck, folder containing .cir decks, or existing CSV to plot")
    parser.add_argument("--ngspice", help="Path to ngspice.exe. Defaults to NGSPICE_EXE, PATH, or common installs.")
    parser.add_argument("--timeout", type=float, default=5.0, help="Seconds allowed per ngspice deck.")
    parser.add_argument("--summary", help="Summary CSV path for folder runs.")
    parser.add_argument("--signals", nargs="*", default=[], help="Signal names to plot from generated/existing CSV.")
    parser.add_argument("--csv", help="Existing CSV to plot after running a deck.")
    parser.add_argument("--png", help="PNG output path. Defaults to results/<input>_plot.png.")
    parser.add_argument("--plot-all", action="store_true", help="For folder runs, plot each passing deck CSV.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    input_path = Path(args.input).resolve()
    if not input_path.exists():
        print(f"Input not found: {input_path}", file=sys.stderr)
        return 2

    if input_path.suffix.lower() == ".csv":
        csv_path = input_path
        png_path = Path(args.png).resolve() if args.png else csv_path.with_name(f"{csv_path.stem}_plot.png")
        plotted = plot_csv(csv_path, png_path, args.signals)
        print(f"CSV: {csv_path}")
        print(f"PNG: {png_path}")
        print(f"PLOTTED: {', '.join(plotted)}")
        return 0

    ngspice = find_ngspice(args.ngspice)

    if input_path.is_dir():
        decks = sorted(input_path.rglob("*.cir"))
        rows = [run_deck(deck, ngspice, args.timeout) for deck in decks]
        summary_path = (
            Path(args.summary).resolve()
            if args.summary
            else input_path / "results-ngspice-summary.csv"
        )
        write_summary(summary_path, rows)

        if args.plot_all:
            for result in rows:
                if result["status"] != "PASS":
                    continue
                csv_path = newest_csv_from_result(result)
                if not csv_path:
                    continue
                plot_csv(csv_path, csv_path.with_name(f"{csv_path.stem}_plot.png"), args.signals)

        counts: dict[str, int] = {}
        for result in rows:
            counts[str(result["status"])] = counts.get(str(result["status"]), 0) + 1
        print(f"SUMMARY: {summary_path}")
        print(" ".join(f"{key}={value}" for key, value in sorted(counts.items())))
        return 0

    if input_path.suffix.lower() != ".cir":
        print("Input must be a .cir deck, a directory, or a CSV file.", file=sys.stderr)
        return 2

    result = run_deck(input_path, ngspice, args.timeout)
    print(f"STATUS: {result['status']}")
    print(f"LOG: {result['log']}")
    print(f"CSV: {result['new_or_updated_csv']}")
    if result["status"] not in {"PASS", "PASS_NO_CSV"}:
        print(f"ERROR: {result['error']}", file=sys.stderr)
        return 1

    csv_path = Path(args.csv).resolve() if args.csv else newest_csv_from_result(result)
    if csv_path and csv_path.exists():
        png_path = (
            Path(args.png).resolve()
            if args.png
            else csv_path.with_name(f"{csv_path.stem}_plot.png")
        )
        plotted = plot_csv(csv_path, png_path, args.signals)
        print(f"PNG: {png_path}")
        print(f"PLOTTED: {', '.join(plotted)}")

    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"error: {error}", file=sys.stderr)
        raise SystemExit(1)
