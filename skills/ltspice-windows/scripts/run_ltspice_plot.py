#!/usr/bin/env python3
"""Run LTspice on Windows, export ASCII raw data to CSV, and plot PNG traces."""

from __future__ import annotations

import argparse
import csv
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path


NETLIST_SUFFIXES = {".cir", ".net", ".sp", ".spice"}
SCHEMATIC_SUFFIXES = {".asc"}
RAW_SUFFIXES = {".raw"}


def candidate_ltspice_paths() -> list[Path]:
    candidates: list[Path] = []

    env_path = os.environ.get("LTSPICE_EXE")
    if env_path:
        candidates.append(Path(env_path))

    for name in ("LTspice.exe", "XVIIx64.exe", "XVII.exe", "scad3.exe"):
        found = shutil.which(name)
        if found:
            candidates.append(Path(found))

    program_files = [
        os.environ.get("ProgramFiles"),
        os.environ.get("ProgramFiles(x86)"),
        os.environ.get("LOCALAPPDATA"),
    ]
    relative_paths = [
        Path("ADI/LTspice/LTspice.exe"),
        Path("Analog Devices/LTspice/LTspice.exe"),
        Path("LTC/LTspiceXVII/XVIIx64.exe"),
        Path("LTC/LTspiceXVII/XVII.exe"),
        Path("LTC/LTspiceIV/scad3.exe"),
        Path("Programs/ADI/LTspice/LTspice.exe"),
    ]

    for root in program_files:
        if not root:
            continue
        for relative in relative_paths:
            candidates.append(Path(root) / relative)

    return candidates


def find_ltspice(explicit: str | None) -> Path:
    if explicit:
        path = Path(explicit)
        if path.exists():
            return path
        raise FileNotFoundError(f"LTspice executable not found: {path}")

    for path in candidate_ltspice_paths():
        if path.exists():
            return path

    raise FileNotFoundError(
        "LTspice executable not found. Pass --ltspice or set LTSPICE_EXE."
    )


def run_ltspice(input_path: Path, raw_path: Path, ltspice: Path, timeout: int) -> None:
    suffix = input_path.suffix.lower()
    start_time = time.time()

    if suffix in NETLIST_SUFFIXES:
        command = [str(ltspice), "-b", "-ascii", str(input_path)]
        result = subprocess.run(command, check=False, timeout=timeout)
        if result.returncode != 0:
            raise RuntimeError(f"LTspice exited with code {result.returncode}")
    elif suffix in SCHEMATIC_SUFFIXES:
        command = [str(ltspice), "-ascii", "-Run", str(input_path)]
        subprocess.Popen(command)
        wait_for_raw(raw_path, start_time, timeout)
    else:
        raise ValueError(
            f"Unsupported input suffix '{input_path.suffix}'. Use .asc, .cir, .net, .sp, .spice, or .raw."
        )

    if not raw_path.exists():
        raise FileNotFoundError(f"Expected LTspice raw file was not created: {raw_path}")


def wait_for_raw(raw_path: Path, start_time: float, timeout: int) -> None:
    deadline = start_time + timeout
    last_size = -1
    stable_since: float | None = None

    while time.time() < deadline:
        if raw_path.exists() and raw_path.stat().st_mtime >= start_time:
            size = raw_path.stat().st_size
            if size > 0 and size == last_size:
                if stable_since is None:
                    stable_since = time.time()
                elif time.time() - stable_since >= 2:
                    return
            else:
                stable_since = None
                last_size = size
        time.sleep(0.5)

    raise TimeoutError(f"Timed out waiting for LTspice raw file: {raw_path}")


def parse_value(text: str) -> float:
    value = text.strip()
    if value.startswith("(") and value.endswith(")") and "," in value:
        value = value[1:-1].split(",", 1)[0]
    return float(value)


def read_raw_text(raw_path: Path) -> str:
    data = raw_path.read_bytes()
    if data.startswith(b"\xff\xfe") or data[:200].count(b"\x00") > 20:
        return data.decode("utf-16-le", errors="replace").lstrip("\ufeff")
    return data.decode("utf-8", errors="replace")


def parse_ascii_raw(raw_path: Path) -> tuple[list[str], list[list[float]]]:
    lines = read_raw_text(raw_path).splitlines()

    if any(line.startswith("Binary:") for line in lines[:20]):
        raise ValueError(
            f"{raw_path} is a binary LTspice raw file. Rerun with -ascii or use this script to run LTspice."
        )

    try:
        variables_index = lines.index("Variables:")
        values_index = lines.index("Values:")
    except ValueError as exc:
        raise ValueError(f"{raw_path} does not look like an ASCII LTspice raw file") from exc

    variable_lines = [line.strip() for line in lines[variables_index + 1 : values_index]]
    names: list[str] = []
    for line in variable_lines:
        parts = line.split()
        if len(parts) >= 2 and parts[0].isdigit():
            names.append(parts[1])

    if not names:
        raise ValueError(f"No variables found in {raw_path}")

    rows: list[list[float]] = []
    data_lines = [line.strip() for line in lines[values_index + 1 :] if line.strip()]
    i = 0
    while i < len(data_lines):
        first = data_lines[i].split(None, 1)
        if len(first) != 2:
            break

        row = [parse_value(first[1])]
        i += 1
        for _ in range(1, len(names)):
            if i >= len(data_lines):
                raise ValueError(f"Incomplete data point at end of {raw_path}")
            row.append(parse_value(data_lines[i]))
            i += 1
        rows.append(row)

    if not rows:
        raise ValueError(f"No data points found in {raw_path}")

    return names, rows


def write_csv(csv_path: Path, names: list[str], rows: list[list[float]]) -> None:
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(names)
        writer.writerows(rows)


def plot_png(
    png_path: Path,
    names: list[str],
    rows: list[list[float]],
    x_name: str | None,
    signal_names: list[str],
) -> None:
    try:
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise RuntimeError("matplotlib is required. Install it with: python -m pip install matplotlib") from exc

    x_index = names.index(x_name) if x_name else 0
    selected = signal_names or [name for idx, name in enumerate(names) if idx != x_index]

    missing = [name for name in selected if name not in names]
    if missing:
        available = ", ".join(names)
        raise ValueError(f"Signals not found: {', '.join(missing)}. Available signals: {available}")

    x_values = [row[x_index] for row in rows]
    png_path.parent.mkdir(parents=True, exist_ok=True)

    for signal in selected:
        y_index = names.index(signal)
        y_values = [row[y_index] for row in rows]
        plt.plot(x_values, y_values, label=signal)

    plt.xlabel(names[x_index])
    plt.ylabel("value")
    plt.grid(True, which="both", alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(png_path, dpi=160)
    plt.close()


def default_output(input_path: Path, suffix: str) -> Path:
    return input_path.with_suffix(suffix)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run LTspice on Windows, export raw data to CSV, and plot signals to PNG."
    )
    parser.add_argument("input", help="LTspice .asc/.cir/.net/.sp/.spice file, or an existing ASCII .raw file")
    parser.add_argument("--ltspice", help="Path to LTspice executable. Defaults to LTSPICE_EXE, PATH, or common installs.")
    parser.add_argument("--raw", help="Expected or existing .raw path. Defaults to input path with .raw suffix.")
    parser.add_argument("--csv", help="CSV output path. Defaults to raw path with .csv suffix.")
    parser.add_argument("--png", help="PNG output path. Defaults to raw path with .png suffix.")
    parser.add_argument("--x", help="X-axis variable name. Defaults to the first variable in the raw file.")
    parser.add_argument("--signals", nargs="*", default=[], help="Signal names to plot. Defaults to all non-x variables.")
    parser.add_argument("--timeout", type=int, default=300, help="Seconds to wait for LTspice output.")
    parser.add_argument("--no-run", action="store_true", help="Skip LTspice and only parse/plot the raw file.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    input_path = Path(args.input).resolve()
    if not input_path.exists():
        print(f"Input file not found: {input_path}", file=sys.stderr)
        return 2

    raw_path = Path(args.raw).resolve() if args.raw else default_output(input_path, ".raw")
    if input_path.suffix.lower() in RAW_SUFFIXES:
        raw_path = input_path
    elif not args.no_run:
        ltspice = find_ltspice(args.ltspice)
        run_ltspice(input_path, raw_path, ltspice, args.timeout)

    names, rows = parse_ascii_raw(raw_path)
    csv_path = Path(args.csv).resolve() if args.csv else default_output(raw_path, ".csv")
    png_path = Path(args.png).resolve() if args.png else default_output(raw_path, ".png")

    if args.x and args.x not in names:
        print(f"X-axis variable not found: {args.x}", file=sys.stderr)
        print("Available variables: " + ", ".join(names), file=sys.stderr)
        return 2

    write_csv(csv_path, names, rows)
    plot_png(png_path, names, rows, args.x, args.signals)

    print(f"RAW: {raw_path}")
    print(f"CSV: {csv_path}")
    print(f"PNG: {png_path}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"error: {error}", file=sys.stderr)
        raise SystemExit(1)
