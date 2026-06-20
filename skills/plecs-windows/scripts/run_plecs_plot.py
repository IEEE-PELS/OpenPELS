#!/usr/bin/env python3
"""Run PLECS Standalone models through XML-RPC and plot returned outputs."""

from __future__ import annotations

import argparse
import csv
import socket
import sys
import time
import xmlrpc.client
from pathlib import Path
from typing import Any


def parse_value(text: str) -> Any:
    lowered = text.lower()
    if lowered in {"true", "false"}:
        return lowered == "true"
    try:
        return int(text)
    except ValueError:
        pass
    try:
        return float(text)
    except ValueError:
        return text


def parse_model_vars(items: list[str]) -> dict[str, Any]:
    values: dict[str, Any] = {}
    for item in items:
        if "=" not in item:
            raise ValueError(f"Model variable must be name=value, got: {item}")
        name, value = item.split("=", 1)
        values[name] = parse_value(value)
    return values


def output_times(start: float, stop: float, points: int) -> list[float]:
    if points < 2:
        return [start]
    step = (stop - start) / (points - 1)
    return [start + idx * step for idx in range(points)]


def connect(url: str, timeout: float) -> xmlrpc.client.ServerProxy:
    socket.setdefaulttimeout(timeout)
    server = xmlrpc.client.ServerProxy(url, allow_none=True)
    server.system.listMethods()
    return server


def write_csv(csv_path: Path, times: list[float], values: list[list[float]]) -> None:
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["time"] + [f"value_{idx}" for idx in range(len(values))])
        for idx, timestamp in enumerate(times):
            writer.writerow([timestamp] + [series[idx] for series in values])


def plot_result(png_path: Path, times: list[float], values: list[list[float]]) -> None:
    try:
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise RuntimeError("matplotlib is required. Install it with: python -m pip install matplotlib") from exc

    png_path.parent.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(10, 6))
    for idx, series in enumerate(values[:4]):
        plt.plot(times, series, label=f"value_{idx}")
    plt.xlabel("time")
    plt.ylabel("value")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(png_path, dpi=160)
    plt.close()


def close_model(server: xmlrpc.client.ServerProxy, model_name: str) -> None:
    try:
        server.plecs.close(model_name)
    except Exception:
        pass


def run_model(
    model_path: Path,
    server: xmlrpc.client.ServerProxy,
    start: float,
    stop: float,
    points: int,
    model_vars: dict[str, Any],
) -> dict[str, Any]:
    model_path = model_path.resolve()
    model_name = model_path.stem
    results_dir = model_path.parent / "results"
    csv_path = results_dir / f"{model_name}_xmlrpc.csv"
    png_path = results_dir / f"{model_name}_xmlrpc.png"
    started = time.time()

    try:
        server.plecs.load(str(model_path))
        opts: dict[str, Any] = {
            "SolverOpts": {"OutputTimes": output_times(start, stop, points)}
        }
        if model_vars:
            opts["ModelVars"] = model_vars
        result = server.plecs.simulate(model_name, opts)
    finally:
        close_model(server, model_name)

    times = result.get("Time", []) if isinstance(result, dict) else []
    values = result.get("Values", []) if isinstance(result, dict) else []
    elapsed = time.time() - started

    if not times or not values:
        return {
            "status": "NO_DATA",
            "model": str(model_path),
            "elapsed_s": f"{elapsed:.2f}",
            "points": len(times),
            "signals": len(values),
            "csv": "",
            "png": "",
            "error": "simulate returned no Time/Values",
        }

    write_csv(csv_path, times, values)
    plot_result(png_path, times, values)
    return {
        "status": "PASS",
        "model": str(model_path),
        "elapsed_s": f"{elapsed:.2f}",
        "points": len(times),
        "signals": len(values),
        "csv": str(csv_path),
        "png": str(png_path),
        "error": "",
    }


def write_summary(summary_path: Path, rows: list[dict[str, Any]]) -> None:
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["status", "model", "elapsed_s", "points", "signals", "csv", "png", "error"]
    with summary_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run PLECS models through XML-RPC and plot returned Time/Values data."
    )
    parser.add_argument("input", help=".plecs model file or directory containing .plecs models")
    parser.add_argument("--url", default="http://localhost:1080/RPC2", help="PLECS XML-RPC URL")
    parser.add_argument("--timeout", type=float, default=30.0, help="Socket timeout in seconds")
    parser.add_argument("--start", type=float, default=0.0, help="First requested output time")
    parser.add_argument("--stop", type=float, default=0.006, help="Last requested output time")
    parser.add_argument("--points", type=int, default=601, help="Number of requested output samples")
    parser.add_argument("--var", action="append", default=[], help="Model variable override as name=value")
    parser.add_argument("--summary", help="Summary CSV path for directory runs")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    input_path = Path(args.input).resolve()
    if not input_path.exists():
        print(f"Input not found: {input_path}", file=sys.stderr)
        return 2

    server = connect(args.url, args.timeout)
    model_vars = parse_model_vars(args.var)
    models = sorted(input_path.rglob("*.plecs")) if input_path.is_dir() else [input_path]

    rows: list[dict[str, Any]] = []
    for model in models:
        if model.suffix.lower() != ".plecs":
            continue
        try:
            row = run_model(model, server, args.start, args.stop, args.points, model_vars)
        except Exception as exc:
            row = {
                "status": "FAIL",
                "model": str(model),
                "elapsed_s": "",
                "points": "",
                "signals": "",
                "csv": "",
                "png": "",
                "error": str(exc).replace("\n", " ")[:500],
            }
        rows.append(row)
        print(f"{row['status']}: {model}")

    if input_path.is_dir():
        summary_path = (
            Path(args.summary).resolve()
            if args.summary
            else input_path / "results-plecs-xmlrpc" / "summary.csv"
        )
        write_summary(summary_path, rows)
        print(f"SUMMARY: {summary_path}")
    elif rows:
        row = rows[0]
        if row["csv"]:
            print(f"CSV: {row['csv']}")
        if row["png"]:
            print(f"PNG: {row['png']}")
        if row["error"]:
            print(f"ERROR: {row['error']}", file=sys.stderr)

    return 0 if all(row["status"] in {"PASS", "NO_DATA"} for row in rows) else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"error: {error}", file=sys.stderr)
        raise SystemExit(1)
